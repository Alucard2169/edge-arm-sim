"""Wi-Fi uplink model with correlated shadowing (P0-3, W3, W8).

Received power at the robot's uplink AP:

    rx = P_tx + G - PL(d) + X(x, t)

PL is the 3GPP TR 38.901 indoor-factory model (InF-DL, dense clutter,
bounded below by InF-LOS). The shadowing X has a spatial part S(x),
correlated along the aisle with Gudmundson's exponential model and the
3GPP InF correlation distance, and a temporal part T(t), an AR(1)
process standing in for people and vehicles moving. The variance split
between them and the temporal time constant are modelling choices
(`sim/params.py`), swept for RQ1.

The rate is the highest 802.11ac MCS whose minimum sensitivity the
received power meets, times a MAC efficiency. Below MCS0 the link is in
outage (rate 0).

Pairing (W27): a `World` holds every random quantity for one seed as a
function of position, time, item index and attempt index. All policies
run against the same World, so they see the same channel at the same
place and time and the same success and jitter draws for the same
(item, attempt). The decision-time reading and the upload rate are both
read from this World; nothing re-draws a sample.
"""

from __future__ import annotations

import hashlib
import math

import numpy as np
from scipy.signal import lfilter

from sim.params import Environment, RadioParams

N_PATHS = 3            # 0 light-local, 1 heavy-local, 2 offload
X_STEP_M = 0.5
T_STEP_S = 0.5


def seed_int(*parts) -> int:
    """Process-independent 32-bit seed from any printable parts."""
    return int(hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def path_loss_db(d_m, fc_ghz: float):
    """3GPP TR 38.901 InF-DL NLOS, bounded below by InF LOS (dB)."""
    d = np.maximum(np.asarray(d_m, dtype=float), 1.0)
    pl_los = 31.84 + 21.50 * np.log10(d) + 19.00 * math.log10(fc_ghz)
    pl_dl = 18.6 + 35.7 * np.log10(d) + 20.0 * math.log10(fc_ghz)
    return np.maximum(pl_los, pl_dl)


# NIST TN 1951 Table 4.1, 5.4 GHz rows (gamma2, intercept dB): measured factory channel gain.
NIST_SITES_5G = {
    "nist-shop": (1.6, -55.1),            # machine shop, Gaithersburg
    "nist-steam": (2.8, -40.5),           # steam generation plant, Boulder
    "nist-auto-ext": (3.9, -19.0),        # transmission assembly plant, external route
    "nist-auto-int": (5.8, 15.4),         # transmission assembly plant, internal route
}


def fspl_db(d_m, fc_ghz: float):
    d = np.maximum(np.asarray(d_m, dtype=float), 1.0)
    return 20.0 * np.log10(d) + 20.0 * math.log10(fc_ghz) + 32.45


def path_loss_for(d_m, radio: RadioParams):
    """Path loss for the model selected in `radio.pl_model` (dB).

    "nist": the second-segment least-squares fit of NIST TN 1951 Table 4.1,
    PL = -intercept + 10 gamma log10 d, moved from the fit frequency to
    fc with 20 log10(fc / f_ref), and never below free space (the fit's
    first segment, near the transmitter, is close to free space in the
    report's gain plots; extrapolating the second segment inwards would
    give a loss below it).
    """
    if radio.pl_model.value == "3gpp-inf":
        return path_loss_db(d_m, radio.fc_ghz.value)
    if radio.pl_model.value == "nist":
        d = np.maximum(np.asarray(d_m, dtype=float), 1.0)
        pl = (-radio.pl_intercept_db.value + 10.0 * radio.pl_gamma.value * np.log10(d)
              + 20.0 * math.log10(radio.fc_ghz.value / radio.pl_ref_ghz.value))
        return np.maximum(pl, fspl_db(d, radio.fc_ghz.value))
    raise ValueError(radio.pl_model.value)


def rate_mbps_from_rx(rx_dbm, radio: RadioParams):
    """802.11ac 20 MHz 1SS goodput for a received power (0 = outage)."""
    sens = np.asarray(radio.sens_dbm.value, dtype=float)      # ascending with MCS
    phy = np.asarray(radio.phy_mbps.value, dtype=float)
    k = np.searchsorted(sens, np.asarray(rx_dbm, dtype=float), side="right")  # thresholds met
    rate = np.where(k > 0, phy[np.clip(k - 1, 0, len(phy) - 1)], 0.0)
    return rate * radio.mac_efficiency.value


def _ar1(rng, shape_prefix, n, rho):
    """Stationary unit-variance AR(1) sequences along the last axis."""
    w = rng.standard_normal(tuple(shape_prefix) + (n,))
    w[..., 0] /= math.sqrt(1.0 - rho * rho)
    return lfilter([math.sqrt(1.0 - rho * rho)], [1.0, -rho], w, axis=-1)


class World:
    """All randomness for a batch of seeds in one environment."""

    def __init__(self, env: Environment, radio: RadioParams, seeds: list[int],
                 t_max_s: float, n_items: int, max_attempts: int, tag: str = "") -> None:
        self.env, self.radio, self.seeds = env, radio, list(seeds)
        n_seed, n_ap = len(seeds), len(env.ap_x)
        self.n_items, self.max_attempts = n_items, max_attempts
        self.nx = int(round(env.route_len_m / X_STEP_M)) + 1
        self.nt = int(math.ceil(t_max_s / T_STEP_S)) + 2

        rho_x = math.exp(-X_STEP_M / radio.corr_dist_m.value)
        rho_t = math.exp(-T_STEP_S / radio.temporal_tau_s.value)
        self.S = np.empty((n_seed, n_ap, self.nx), dtype=np.float32)
        self.T = np.empty((n_seed, n_ap, self.nt), dtype=np.float32)
        self.u_succ = np.empty((n_seed, n_items, max_attempts, N_PATHS), dtype=np.float32)
        self.u_jit = np.empty((n_seed, n_items, max_attempts, N_PATHS), dtype=np.float32)
        self.z_meas = np.empty((n_seed, n_items, max_attempts), dtype=np.float32)
        self.z_conf = np.empty((n_seed, n_items, max_attempts), dtype=np.float32)
        for i, s in enumerate(seeds):
            # Separate streams so changing one component (e.g. tau) leaves the others fixed.
            r_space = np.random.default_rng(seed_int("space", env.name, s, tag))
            r_time = np.random.default_rng(seed_int("time", env.name, s, tag))
            r_draw = np.random.default_rng(seed_int("draws", s, tag))
            self.S[i] = _ar1(r_space, (n_ap,), self.nx, rho_x)
            self.T[i] = _ar1(r_time, (n_ap,), self.nt, rho_t)
            self.u_succ[i] = r_draw.random((n_items, max_attempts, N_PATHS))
            self.u_jit[i] = r_draw.random((n_items, max_attempts, N_PATHS))
            self.z_meas[i] = r_draw.standard_normal((n_items, max_attempts))
            self.z_conf[i] = r_draw.standard_normal((n_items, max_attempts))   # cascade confidence noise

        # Station x for each item: ping-pong along the aisle.
        n_st = int(env.route_len_m // env.station_spacing_m)
        st = env.station_spacing_m / 2 + env.station_spacing_m * np.arange(n_st)
        cycle = np.concatenate([st, st[::-1]])
        self.item_x = cycle[np.arange(n_items) % len(cycle)].astype(np.float64)

        a = radio.temporal_share.value
        self._ws, self._wt = math.sqrt(1.0 - a), math.sqrt(a)
        self._ap_x = np.asarray(env.ap_x, dtype=float)

    # ------------------------------------------------------------ queries

    def _distance(self, x):
        dx = x[..., None] - self._ap_x
        return np.sqrt(dx * dx + self.radio.ap_offset_m.value ** 2 + self.radio.height_diff_m.value ** 2)

    def rx_dbm(self, seed_idx, x, t, include_temporal=True):
        """Best-AP received power for runs at positions x and times t."""
        r = self.radio
        xi = np.clip(np.rint(x / X_STEP_M).astype(np.int64), 0, self.nx - 1)
        shadow = self._ws * self.S[seed_idx[:, None], np.arange(len(self._ap_x))[None, :], xi[:, None]]
        if include_temporal:
            ti = np.clip(np.rint(np.maximum(t, 0.0) / T_STEP_S).astype(np.int64), 0, self.nt - 1)
            shadow = shadow + self._wt * self.T[seed_idx[:, None], np.arange(len(self._ap_x))[None, :], ti[:, None]]
        rx = (r.tx_dbm.value + r.gains_db.value - path_loss_for(self._distance(x), r)
              + r.sigma_db.value * shadow)
        return rx.max(axis=-1)

    def rate_mbps(self, seed_idx, x, t, include_temporal=True):
        return rate_mbps_from_rx(self.rx_dbm(seed_idx, x, t, include_temporal), self.radio)

    def median_rate_mbps(self, x):
        """Rate with zero shadowing (for figures)."""
        r = self.radio
        rx = (r.tx_dbm.value + r.gains_db.value
              - path_loss_for(self._distance(np.asarray(x, dtype=float)), r)).max(axis=-1)
        return rate_mbps_from_rx(rx, r)
