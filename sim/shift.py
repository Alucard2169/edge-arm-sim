"""Shift simulator: power states, retries, 8 h shifts (P0-2, W1, W4, W25, W26).

Replaces the physics-free per-cycle loop of `scripts/s9_sweep.py` for
the evaluation. `s9_sweep.py` stays unchanged as the frozen legacy
baseline that `results/baseline-a1581a4/` was produced with.

One call to `simulate()` runs a batch of policies x seeds through one
scenario, vectorised over runs. Per attempt:

    sense    battery bit (SoC threshold or pacing), network bit (live
             reading, possibly stale and noisy, or a radio map)
    decide   table lookup, or the oracle
    perceive light-local, heavy-local (waking the GPU if it sleeps), or
             offload (upload at the true current rate; if it would not
             finish within the timeout, abort and fall back to light)
    act      12 s arm motion; success drawn from the World
    retry    up to K attempts per item, then skip
    travel   to the next pick station after each finished item

Energy is charged per power state over time (docs/objective.md M2):

    baseline   (base + arm idle + perception computer standby) x time
    motion     arm motion increment x motion time
    inference  model increment x compute time
    radio      radio increment x upload time
    gpu        add-on GPU idle or sleep power x time (gating profiles)

A run ends at the shift limit or when the usable battery is empty. An
attempt during which the battery empties delivers nothing.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

from sim.params import (
    ENVIRONMENTS, OBJECT_SETS, PROFILES, Environment, ObjectSet, RadioParams,
    RobotProfile, TaskParams,
)
from sim.policies import PATH_NAMES, Policy
from sim.radio import World, rate_mbps_from_rx

ENERGY_COMPONENTS = ("baseline", "motion", "inference", "radio", "gpu")
LAT_BINS = np.logspace(-3, 2, 101)  # 1 ms .. 100 s
END_REASONS = ("running", "shift_end", "depleted", "items_exhausted")


@dataclass(frozen=True)
class Scenario:
    profile: RobotProfile
    objects: ObjectSet
    env: Environment
    shift_s: float
    soc0: float
    task: TaskParams = field(default_factory=TaskParams)
    radio: RadioParams = field(default_factory=RadioParams)

    @property
    def scenario_id(self) -> str:
        return (f"{self.profile.name}/{self.env.name}/{self.objects.name}/"
                f"T{self.shift_s / 3600:g}h/s0={self.soc0:g}")

    @property
    def energy_budget_j(self) -> float:
        return self.soc0 * self.profile.capacity_j.value

    def n_items(self) -> int:
        tk = self.task
        return int(math.ceil(self.shift_s / (tk.motion_s.value + tk.travel_s.value))) + 50


def make_scenario(profile="industrial", env="mid-ap", objects="household",
                  shift_h=8.0, soc0=1.0, task=None, radio=None) -> Scenario:
    ob = OBJECT_SETS[objects]
    task = task or TaskParams()
    if ob.frame_bits is not None:      # P1-2 measured set: offload success holds for its codec's frame size
        task = replace(task, frame_bits=ob.frame_bits)
    return Scenario(PROFILES[profile], ob, ENVIRONMENTS[env],
                    shift_h * 3600.0, soc0, task, radio or RadioParams())


def make_world(scn: Scenario, seeds, tag: str = "") -> World:
    return World(scn.env, scn.radio, seeds, scn.shift_s + 600.0, scn.n_items(),
                 int(scn.task.max_attempts.value), tag=tag)


@dataclass
class ShiftResult:
    scenario: Scenario
    policies: list[Policy]
    seeds: list[int]
    runs: dict[str, np.ndarray]
    lat_hist: np.ndarray                  # (B, len(LAT_BINS) + 1)
    attempts_log: pd.DataFrame | None = None

    def runs_frame(self) -> pd.DataFrame:
        df = pd.DataFrame(self.runs)
        df.insert(0, "policy_id", [self.policies[i].policy_id for i in df.policy_index])
        df.insert(0, "scenario_id", self.scenario.scenario_id)
        df["end_reason"] = [END_REASONS[i] for i in df.end_reason_code]
        return df.drop(columns=["end_reason_code"])

    def pooled_exceed_share(self) -> np.ndarray:
        """Per policy: share of attempts over the latency cap, pooled over seeds."""
        P = len(self.policies)
        ex = np.bincount(self.runs["policy_index"], self.runs["n_over_cap"], minlength=P)
        at = np.bincount(self.runs["policy_index"], self.runs["n_attempts"], minlength=P)
        return ex / np.maximum(at, 1)

    def pooled_latency_quantile(self, q: float) -> np.ndarray:
        P = len(self.policies)
        out = np.zeros(P)
        for k in range(P):
            h = self.lat_hist[self.runs["policy_index"] == k].sum(axis=0)
            c = np.cumsum(h) / max(h.sum(), 1)
            j = int(np.searchsorted(c, q))
            edges = np.concatenate([[0.0], LAT_BINS, [np.inf]])
            out[k] = edges[min(j + 1, len(edges) - 1)]
        return out


def simulate(scn: Scenario, policies: list[Policy], seeds: list[int],
             world: World | None = None, log_policies: set[int] | None = None,
             log_seeds: set[int] | None = None) -> ShiftResult:
    """Run every policy on every seed of one scenario."""
    pr, ob, tk, rd = scn.profile, scn.objects, scn.task, scn.radio
    world = world or make_world(scn, seeds)
    assert list(world.seeds) == list(seeds), "world was built for other seeds"

    P_, S_ = len(policies), len(seeds)
    B = P_ * S_
    pol_i = np.repeat(np.arange(P_), S_)
    seed_i = np.tile(np.arange(S_), P_)

    table = np.array([p.table for p in policies], dtype=np.int64)[pol_i]
    bmode = np.array([{"none": 0, "soc": 1, "pacing": 2}[p.battery] for p in policies])[pol_i]
    theta = np.array([p.theta for p in policies])[pol_i]
    nmode = np.array([{"none": 0, "reading": 1, "map": 2}[p.network] for p in policies])[pol_i]
    thr = np.array([p.rate_thr_mbps for p in policies])[pol_i]
    hyst = np.array([p.hysteresis for p in policies])[pol_i]
    _sens = np.asarray(scn.radio.sens_dbm.value, dtype=float)
    _rates = np.asarray(scn.radio.phy_mbps.value, dtype=float) * scn.radio.mac_efficiency.value

    def _rx_required(thr_mbps):
        ok = np.nonzero(_rates >= thr_mbps)[0]
        return _sens[ok[0]] if ok.size else np.inf

    rx_thr = np.array([_rx_required(p.rate_thr_mbps) for p in policies])[pol_i]
    is_or = np.array([p.kind == "oracle" for p in policies])[pol_i]
    mu = np.array([p.mu for p in policies])[pol_i]
    is_cas = np.array([p.kind == "cascade" for p in policies])[pol_i]
    tau_c = np.array([p.tau for p in policies])[pol_i]
    from scipy.stats import norm as _norm
    dprime = np.array([math.sqrt(2.0) * _norm.ppf(min(max(p.auc, 1e-6), 1 - 1e-6)) for p in policies])[pol_i]
    nu = np.array([p.nu for p in policies])[pol_i]

    # ------------------------------------------------------- constants
    T, E0, C = scn.shift_s, scn.energy_budget_j, pr.capacity_j.value
    motion, travel = tk.motion_s.value, tk.travel_s.value
    K = int(tk.max_attempts.value)
    cap, J = tk.latency_cap_s.value, tk.latency_jitter.value
    bits, L_edge, rtt, t_out = tk.frame_bits.value, tk.lat_edge_s.value, tk.rtt_s.value, tk.offload_timeout_s.value
    P_bg = pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value
    P_mv = pr.p_arm_move_w.value
    inc_l, inc_h, inc_r = pr.p_light_inc_w.value, pr.p_heavy_inc_w.value, pr.p_radio_inc_w.value
    gating = bool(pr.gpu_gating.value)
    P_gi, P_gs = pr.p_gpu_idle_w.value, pr.p_gpu_sleep_w.value
    wake_s, g_to = pr.gpu_wake_s.value, pr.gpu_idle_timeout_s.value
    L_l, L_h = pr.lat_light_s.value, pr.lat_heavy_s.value
    p_l, p_h = ob.p_light.value, ob.p_heavy.value
    p_o = p_h - ob.offload_penalty.value
    stale, noise = rd.staleness_s.value, rd.meas_noise_db.value
    e_ref = (P_bg + (P_gi if gating else 0.0)) * (motion + travel) + P_mv * motion
    t_ref = motion + travel

    # ---------------------------------------------------------- state
    t = np.zeros(B)
    E = np.zeros(B)
    item = np.zeros(B, dtype=np.int64)
    att = np.zeros(B, dtype=np.int64)
    done = np.zeros(B, dtype=bool)
    reason = np.zeros(B, dtype=np.int64)
    delivered = np.zeros(B, dtype=np.int64)
    n_att = np.zeros(B, dtype=np.int64)
    skipped = np.zeros(B, dtype=np.int64)
    switches = np.zeros(B, dtype=np.int64)
    prev_path = np.full(B, -1, dtype=np.int64)
    prev_good = np.zeros(B, dtype=bool)
    over_cap = np.zeros(B, dtype=np.int64)
    n_path = np.zeros((B, 3), dtype=np.int64)
    mispred = np.zeros(B, dtype=np.int64)
    fallback = np.zeros(B, dtype=np.int64)
    n_low = np.zeros(B, dtype=np.int64)
    n_good = np.zeros(B, dtype=np.int64)
    n_escal = np.zeros(B, dtype=np.int64)
    comp = np.zeros((B, len(ENERGY_COMPONENTS)))
    hist = np.zeros((B, len(LAT_BINS) + 1), dtype=np.int64)
    last_use_end = np.full(B, -1e18)
    arrival = np.zeros(B)
    prev_x = np.full(B, world.item_x[0])
    p_ewma = np.full(B, P_bg + P_mv * motion / (motion + travel) + (P_gs if gating else 0.0))
    t_end = np.zeros(B)

    log_rows = []
    log_mask = np.zeros(B, dtype=bool)
    if log_policies is not None:
        log_mask = np.isin(pol_i, list(log_policies))
        if log_seeds is not None:                      # seed values, not indices
            log_mask &= np.isin(np.asarray(seeds)[seed_i], list(log_seeds))

    def gpu_energy(idx, t0, dt):
        if not gating:
            return np.zeros(len(idx))
        awake = np.clip(last_use_end[idx] + g_to - t0, 0.0, dt)
        return P_gi * awake + P_gs * (dt - awake)

    while True:
        act = ~done
        m = act & (t >= T)
        reason[m], done[m], t_end[m] = 1, True, t[m]
        m = ~done & (E >= E0)
        reason[m], done[m], t_end[m] = 2, True, t[m]
        m = ~done & (item >= world.n_items)
        reason[m], done[m], t_end[m] = 3, True, t[m]
        idx = np.nonzero(~done)[0]
        if idx.size == 0:
            break
        si, it, at, tt = seed_i[idx], item[idx], att[idx], t[idx]
        x = world.item_x[it]

        # ---------------------------------------------- battery signal
        e_rem = E0 - E[idx]
        bm = bmode[idx]
        low = np.zeros(idx.size, dtype=bool)
        low = np.where(bm == 1, e_rem / C < theta[idx], low)
        low = np.where(bm == 2, e_rem < p_ewma[idx] * (T - tt), low)

        # ---------------------------------------------- network signal
        x_read = np.where(tt - arrival[idx] >= stale, x, prev_x[idx])
        rx_read = world.rx_dbm(si, x_read, tt - stale) + noise * world.z_meas[si, it, at]
        rx_map = world.rx_dbm(si, x, tt, include_temporal=False)
        nm = nmode[idx]
        rx_sig = np.where(nm == 2, rx_map, rx_read)
        rsig = rate_mbps_from_rx(rx_sig, rd)
        th, hy, pg = thr[idx], hyst[idx], prev_good[idx]
        # Hysteresis is a band in dB around the received power the rate threshold
        # requires: rates are quantised by the MCS table, so a band in Mbps would
        # never change a decision.
        rx_req = rx_thr[idx]
        good = np.where(pg, rx_sig >= rx_req - hy, rx_sig >= rx_req + hy) & (nm != 0)
        rate_up = world.rate_mbps(si, x, tt)

        # ---------------------------------------- candidate outcomes
        jit = 1.0 + J * (2.0 * world.u_jit[si, it, at, :] - 1.0)
        lat_l, lat_h, lat_e = L_l * jit[:, 0], L_h * jit[:, 1], L_edge * jit[:, 2]
        if gating:
            gpu_awake = tt < last_use_end[idx] + g_to
            wake = np.where(gpu_awake, 0.0, wake_s)
        else:
            wake = np.zeros(idx.size)
        with np.errstate(divide="ignore"):
            tx = np.where(rate_up > 0, bits / (rate_up * 1e6), np.inf)
        off_ok = (lat_e + tx + rtt) <= t_out
        lat_o = np.where(off_ok, lat_e + tx + rtt, t_out + lat_l)
        tx_on = np.where(off_ok, tx, t_out)
        lat3 = np.stack([lat_l, lat_h + wake, lat_o], axis=1)
        u = world.u_succ[si, it, at, :]
        succ3 = np.stack([u[:, 0] < p_l, u[:, 1] < p_h,
                          np.where(off_ok, u[:, 2] < p_o, u[:, 0] < p_l)], axis=1)
        einf3 = np.stack([inc_l * lat_l, inc_h * lat_h, np.where(off_ok, 0.0, inc_l * lat_l)], axis=1)
        erad3 = np.stack([np.zeros(idx.size), np.zeros(idx.size), inc_r * tx_on], axis=1)

        # ----------------------------------------------------- decide
        cell = 2 * low.astype(np.int64) + good.astype(np.int64)
        path = table[idx, cell]
        orc = is_or[idx]
        if orc.any():
            o = np.nonzero(orc)[0]
            psucc = np.stack([np.full(o.size, p_l), np.full(o.size, p_h),
                              np.where(off_ok[o], p_o, p_l)], axis=1)
            dt3 = lat3[o] + motion
            gpu_extra = np.zeros((o.size, 3))
            if gating:
                gpu_extra[:, 1] = (P_gi - P_gs) * np.where(wake[o] > 0, wake[o] + lat_h[o] + g_to, lat_h[o])
            e3 = P_bg * dt3 + P_mv * motion + einf3[o] + erad3[o] + gpu_extra
            score = psucc - mu[idx][o, None] * e3 / e_ref - nu[idx][o, None] * dt3 / t_ref
            score = score - 10.0 * (lat3[o] > cap)
            path[o] = np.argmax(score, axis=1)

        rows = np.arange(idx.size)
        lat = lat3[rows, path]
        succ = succ3[rows, path]
        einf_sel = einf3[rows, path]
        erad_sel = erad3[rows, path]
        cas = is_cas[idx]
        escal = np.zeros(idx.size, dtype=bool)
        if cas.any():
            c = np.nonzero(cas)[0]
            ok_l = succ3[c, 0]
            score = np.where(ok_l, 0.5, -0.5) * dprime[idx][c] + world.z_conf[si[c], it[c], at[c]]
            esc = score < tau_c[idx][c]
            second = np.where(good[c], 2, 1)
            escal[c] = esc
            path[c] = np.where(esc, second, 0)
            lat[c] = np.where(esc, lat_l[c] + lat3[c, second], lat_l[c])
            succ[c] = np.where(esc, succ3[c, second], ok_l)
            einf_sel[c] = np.where(esc, inc_l * lat_l[c] + einf3[c, second], einf3[c, 0])
            erad_sel[c] = np.where(esc, erad3[c, second], 0.0)
        dt = lat + motion
        heavy = path == 1
        if gating:
            last_use_end[idx] = np.where(heavy, tt + wake + lat_h + np.where(escal, lat_l, 0.0), last_use_end[idx])
        e_gpu = gpu_energy(idx, tt, dt)
        e_parts = np.stack([P_bg * dt, np.full(idx.size, P_mv * motion),
                            einf_sel, erad_sel, e_gpu], axis=1)
        e_step = e_parts.sum(axis=1)

        if log_mask[idx].any():
            lm = log_mask[idx]
            log_rows.append(pd.DataFrame({
                "run": idx[lm], "policy_index": pol_i[idx[lm]], "seed": np.asarray(seeds)[si[lm]],
                "item_index": it[lm], "attempt_index": at[lm], "started_at_s": tt[lm],
                "path": np.asarray(PATH_NAMES)[path[lm]], "battery_low": low[lm], "network_good": good[lm],
                "soc_at_decision": (e_rem / C)[lm], "data_rate_mbps": rsig[lm],
                "upload_rate_mbps": np.where(path[lm] == 2, rate_up[lm], np.nan),
                "perception_latency_s": lat[lm], "attempt_duration_s": dt[lm],
                **{f"energy_{c}_j": e_parts[lm, k] for k, c in enumerate(ENERGY_COMPONENTS)},
                "energy_j": e_step[lm], "predicted_success": succ[lm],
                "offload_fallback": (path[lm] == 2) & ~off_ok[lm],
            }))

        # ----------------------------------------------------- update
        t[idx] = tt + dt
        E[idx] += e_step
        comp[idx] += e_parts
        n_att[idx] += 1
        over_cap[idx] += lat > cap
        np.add.at(hist, (idx, np.digitize(lat, LAT_BINS)), 1)
        switches[idx] += (prev_path[idx] >= 0) & (path != prev_path[idx])
        prev_path[idx] = path
        prev_good[idx] = good
        n_path[idx, path] += 1
        n_low[idx] += low
        n_good[idx] += good
        n_escal[idx] += escal
        off = path == 2
        mispred[idx] += off & (rate_up < th)
        fallback[idx] += off & ~off_ok

        ok = E[idx] <= E0
        delivered[idx] += succ & ok
        finished = succ | (at + 1 >= K)
        skipped[idx] += finished & ~succ & ok
        att[idx] = np.where(finished, 0, at + 1)

        trv = finished & ok
        j = idx[trv]
        if j.size:
            e_tr = P_bg * travel + gpu_energy(j, t[j], np.full(j.size, travel))
            comp[j, 0] += P_bg * travel
            comp[j, 4] += e_tr - P_bg * travel
            E[j] += e_tr
            prev_x[j] = world.item_x[item[j]]
            t[j] += travel
            arrival[j] = t[j]
        item[idx] = np.where(finished, it + 1, it)
        e_tot = e_step + np.where(trv, P_bg * travel, 0.0)
        p_ewma[idx] = 0.9 * p_ewma[idx] + 0.1 * e_tot / (dt + np.where(trv, travel, 0.0))

    runs = {
        "policy_index": pol_i, "seed": np.asarray(seeds)[seed_i],
        "n_delivered": delivered, "n_attempts": n_att, "n_skipped": skipped,
        "energy_total_j": E, "end_reason_code": reason, "end_time_s": t_end,
        "n_switches": switches, "n_over_cap": over_cap,
        "n_light": n_path[:, 0], "n_heavy": n_path[:, 1], "n_offload": n_path[:, 2],
        "n_mispredict": mispred, "n_fallback": fallback, "n_low": n_low, "n_good": n_good,
        "n_escalated": n_escal,
        **{f"energy_{c}_j": comp[:, k] for k, c in enumerate(ENERGY_COMPONENTS)},
    }
    logs = pd.concat(log_rows, ignore_index=True) if log_rows else None
    if logs is not None:
        logs.insert(1, "policy_id", [policies[i].policy_id for i in logs.policy_index])
        logs.insert(0, "scenario_id", scn.scenario_id)
    return ShiftResult(scn, list(policies), list(seeds), runs, hist, logs)
