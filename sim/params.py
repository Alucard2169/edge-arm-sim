"""Sourced model parameters for the shift simulator (P0-2, P0-3).

Every number here carries a label and a source string:

    cited   taken from a published document (source names it)
    calc    arithmetic on cited values (source shows the arithmetic)
    code    an existing repository default, kept
    choice  a modelling decision with no source; swept in P2-1

`docs/parameters.md` is generated from this module by
`python -m scripts.write_parameter_table`, so the thesis table and the
code cannot drift apart.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any


@dataclass(frozen=True)
class P:
    """A parameter value with its provenance."""

    value: Any
    unit: str
    label: str          # cited | calc | code | choice | observed
    source: str


# ----------------------------------------------------------------- sources

SRC = {
    "rrto": "Sun et al., RRTO, arXiv:2507.21739 (2025), Table II, Jetson Xavier NX robot: "
            "inference 13.35 W, communication 4.25 W, standby 4.04 W (excl. motors)",
    "xarm": "UFactory xArm 6 specification (RobotShop / Weston Robot listings of the "
            "UFactory spec): power consumption min 8.4 W, typical 200 W, max 400 W",
    "mir250": "MiR250 specification: battery 1.63 kWh (34.2 Ah at 47.7 V)",
    "mir250_runtime": "Konica Minolta MiR250 product page: running time 13 hours",
    "mc250": "Konica Minolta MiR MC250 mobile cobot (MiR250 + UR arm) page: "
             "running time up to 4.5 h (100% to 10%)",
    "stretch_batt": "Hello Robot Stretch 3 battery guide: two 12 V AGM batteries, 18 Ah combined; "
                    "Pohland et al. arXiv:2603.18284 Sec. 3.1: about 216 Wh",
    "stretch_runtime": "Hello Robot Stretch 3 product page: 5 hour runtime (light CPU), "
                       "2 hour runtime (high CPU)",
    "orin_idle": "NVIDIA developer forum, 'T5000 Module Power Optimisation': "
                 "Orin AGX 64GB about 7 W idle (user measurement)",
    "orin_sc7": "NVIDIA developer forum, 'power consumption of Orin devkit in idle state': "
                "SC7 module about 350 mW, module + carrier about 1.1 W",
    "orin_wake": "NVIDIA developer forum, 'Jetson Orin Nano 8GB lowest operating power': "
                 "entering and exiting SC7 took about 3-4 s in total",
    "ggcnn": "Morrison, Corke, Leitner, IJRR 39(2-3), 2020: GG-CNN 84% grasp success on "
             "adversarial objects, 94% on household items",
    "grconvnet": "Kumra, Joshi, Sahin, IROS 2020 (arXiv:1909.04810): GR-ConvNet 95.4% "
                 "household, 93% adversarial; about 20 ms inference on a GPU",
    "pohland_rtt": "Pohland et al. arXiv:2603.18284 Sec. 5.2/7.2: ideal RTT to the A100 under "
                   "15 ms; Wi-Fi latency a few ms idle to tens of ms busy",
    "inf": "3GPP TR 38.901 V16.1.0 Table 7.4.1-1 (InF): LOS PL = 31.84 + 21.50 log10 d + "
           "19.00 log10 fc, sigma 4.3 dB; InF-DL NLOS PL = 18.6 + 35.7 log10 d + "
           "20 log10 fc, sigma 7.2 dB, bounded below by LOS",
    "nist_tn1951": "Candell et al., NIST TN 1951 (2017), doi:10.6028/NIST.TN.1951, Table 4.1: measured "
                   "channel gain in three factories, second-segment slope gamma2 and intercept, "
                   "L = 10 log10(d^gamma) + 20 log10(f) - 147.55",
    "inf_corr": "3GPP TR 38.901 V16.1.0 Table 7.5-6 Part-3 (InF): shadow fading correlation "
                "distance 10 m (LOS and NLOS)",
    "gudmundson": "Gudmundson, Electronics Letters 27(23):2145-2146, 1991: exponential "
                  "autocorrelation of shadow fading",
    "vht_sens": "IEEE Std 802.11-2020 Table 21-25 (via MathWorks WLAN Toolbox example): "
                "20 MHz minimum sensitivity MCS0-9 = -82 -79 -77 -74 -70 -66 -65 -64 -59 -57 dBm",
    "vht_rate": "IEEE 802.11ac VHT PHY rates, 20 MHz, 1 spatial stream, 800 ns GI: "
                "6.5 13 19.5 26 39 52 58.5 65 78 Mbps for MCS0-8",
}


def _p(value, unit, label, source_key_or_text):
    src = SRC.get(source_key_or_text, source_key_or_text)
    return P(value, unit, label, src)


# ---------------------------------------------------------------- profiles

@dataclass(frozen=True)
class RobotProfile:
    """Power, battery and compute figures for one robot class."""

    name: str
    description: str
    capacity_j: P                 # usable energy at SoC 1.0
    p_base_w: P                   # base, sensors, main computer, averaged motors
    p_arm_move_w: P               # extra power while the arm moves
    p_arm_idle_w: P               # arm holding still
    p_compute_standby_w: P        # perception computer awake, idle
    p_light_inc_w: P              # increment while running the light model
    p_heavy_inc_w: P              # increment while running the heavy model
    p_radio_inc_w: P              # increment while uploading
    gpu_gating: P                 # heavy GPU can sleep when unused
    p_gpu_idle_w: P               # heavy GPU awake, idle (only if gating)
    p_gpu_sleep_w: P              # heavy GPU asleep (only if gating)
    gpu_wake_s: P                 # wake latency (only if gating)
    gpu_idle_timeout_s: P         # sleep after this long unused
    lat_light_s: P
    lat_heavy_s: P


INDUSTRIAL = RobotProfile(
    name="industrial",
    description="MiR250-class base + xArm 6 + Jetson Xavier NX perception computer",
    capacity_j=_p(0.9 * 1.63e3 * 3600, "J", "calc",
                  "0.9 x 1.63 kWh: MiR250 battery (" + SRC["mir250"] + "), usable 100% to 10% as in "
                  + SRC["mc250"]),
    p_base_w=_p(1.63e3 / 13.0, "W", "calc",
                "1.63 kWh / 13 h = 125 W average base power, from " + SRC["mir250_runtime"]),
    p_arm_move_w=_p(200.0 - 8.4, "W", "calc", "200 W typical - 8.4 W min, " + SRC["xarm"]),
    p_arm_idle_w=_p(8.4, "W", "cited", "xarm"),
    p_compute_standby_w=_p(4.04, "W", "cited", "rrto"),
    p_light_inc_w=_p(2.0, "W", "choice", "CPU-only small CNN on the Xavier NX; no measurement found"),
    p_heavy_inc_w=_p(13.35 - 4.04, "W", "calc", "13.35 W inference - 4.04 W standby, " + SRC["rrto"]),
    p_radio_inc_w=_p(4.25 - 4.04, "W", "calc", "4.25 W communication - 4.04 W standby, " + SRC["rrto"]),
    gpu_gating=_p(False, "", "choice", "GPU is part of the main Xavier NX SoC; no separate gating"),
    p_gpu_idle_w=_p(0.0, "W", "choice", "included in compute standby"),
    p_gpu_sleep_w=_p(0.0, "W", "choice", "not used"),
    gpu_wake_s=_p(0.0, "s", "choice", "not used"),
    gpu_idle_timeout_s=_p(0.0, "s", "choice", "not used"),
    lat_light_s=_p(0.030, "s", "choice",
                   "GG-CNN runs closed-loop up to 50 Hz on a desktop (Morrison et al. 2018); "
                   "30 ms assumed on an embedded CPU"),
    lat_heavy_s=_p(0.100, "s", "choice",
                   "GR-ConvNet about 20 ms on a desktop GPU (" + SRC["grconvnet"] + "); "
                   "5x slower assumed on Xavier NX"),
)

LIGHT = RobotProfile(
    name="light",
    description="Stretch 3-class light mobile manipulator + Jetson AGX Orin add-on for the heavy model",
    capacity_j=_p(216.0 * 3600, "J", "cited", "stretch_batt"),
    p_base_w=_p(216.0 / 5.0, "W", "calc",
                "216 Wh / 5 h = 43.2 W average with light CPU load, " + SRC["stretch_runtime"]),
    p_arm_move_w=_p(0.0, "W", "choice", "arm motors are inside the 43.2 W light-load average"),
    p_arm_idle_w=_p(0.0, "W", "choice", "inside the base average"),
    p_compute_standby_w=_p(0.0, "W", "choice", "main computer (Intel NUC) inside the base average"),
    p_light_inc_w=_p(20.0, "W", "choice",
                     "burst on the NUC CPU; full CPU load adds about 65 W "
                     "(216 Wh / 2 h - 43.2 W, " + SRC["stretch_runtime"] + ")"),
    p_heavy_inc_w=_p(30.0 - 7.0, "W", "choice",
                     "AGX Orin at the 30 W nvpmodel budget minus 7 W idle (" + SRC["orin_idle"] + ")"),
    p_radio_inc_w=_p(4.25 - 4.04, "W", "calc", "4.25 W communication - 4.04 W standby, " + SRC["rrto"]),
    gpu_gating=_p(True, "", "choice", "add-on GPU can be put in SC7 when unused"),
    p_gpu_idle_w=_p(7.0, "W", "cited", "orin_idle"),
    p_gpu_sleep_w=_p(1.1, "W", "cited", "orin_sc7"),
    gpu_wake_s=_p(3.5, "s", "cited", "orin_wake"),
    gpu_idle_timeout_s=_p(30.0, "s", "choice", "sleep after 30 s without a heavy-local call"),
    lat_light_s=_p(0.030, "s", "choice", "as industrial"),
    lat_heavy_s=_p(0.050, "s", "choice",
                   "GR-ConvNet about 20 ms on a desktop GPU (" + SRC["grconvnet"] + "); "
                   "2.5x slower assumed on AGX Orin"),
)

PROFILES = {"industrial": INDUSTRIAL, "light": LIGHT}


# ------------------------------------------------------------- grasp success

@dataclass(frozen=True)
class ObjectSet:
    name: str
    p_light: P
    p_heavy: P
    offload_penalty: P            # success lost by compressing the upload
    # Frame size of the offload upload when it is tied to this set's offload
    # success (P1-2 measured set: jpeg20). None = TaskParams.frame_bits.
    frame_bits: P | None = None


HOUSEHOLD = ObjectSet(
    "household",
    _p(0.94, "", "cited", "ggcnn"),
    _p(0.954, "", "cited", "grconvnet"),
    _p(0.0, "", "choice", "lossless depth upload; Pohland et al. report up to ~20% loss "
                          "for lossy compression, swept in P2-1"),
)
ADVERSARIAL = ObjectSet(
    "adversarial",
    _p(0.84, "", "cited", "ggcnn"),
    _p(0.93, "", "cited", "grconvnet"),
    _p(0.0, "", "choice", "as household"),
)
# P1-2 (session 3): measured in this simulator, six YCB objects that fit the
# 6 cm gripper, 120 trials per condition, camera 0.40 m; rules fixed in
# docs/p1-2_scale_study.md before the run.
_P12 = "results/p1-2-final-ceffbec/success.csv"
MEASURED = ObjectSet(
    "measured",
    _p(0.658, "", "observed", f"GG-CNN2, YCB 79/120 (Wilson 0.570-0.737), {_P12}"),
    _p(0.767, "", "observed", f"GR-ConvNet (centre crop), YCB 92/120 (Wilson 0.683-0.833), {_P12}"),
    _p(0.767 - 0.750, "", "observed",
       f"GR-ConvNet 0.767 - GR-ConvNet on jpeg20 depth 0.750 (90/120); not significant, exact McNemar "
       f"p = 0.75, results/p1-2-final-ceffbec/paired.csv"),
    _p(21_736.0, "bit", "observed", "mean jpeg20 frame, results/p1-2-final-ceffbec/codec_sizes.csv"),
)
OBJECT_SETS = {"household": HOUSEHOLD, "adversarial": ADVERSARIAL, "measured": MEASURED}

# AUC of the light model's predicted quality for grasp success (P1-3 cascade).
MEASURED_LIGHT_AUC = _p(0.554, "", "observed",
                        "GG-CNN2 quality vs success, YCB, bootstrap 95% 0.445-0.659, "
                        "results/p1-2-final-ceffbec/auc.csv")


# ------------------------------------------------------------------- task

@dataclass(frozen=True)
class TaskParams:
    motion_s: P = _p(12.0, "s", "code",
                     "FIXED_MOTION_TIME_S; s8 physics run took 10.9-11.9 s per cycle "
                     "(results/baseline-a1581a4/s8_adaptive_grasp_log.txt)")
    travel_s: P = _p(8.0, "s", "calc", "4 m between pick stations at the 0.5 m/s AGV cruise speed [code]")
    max_attempts: P = _p(3, "", "choice", "docs/objective.md Sec. 1")
    latency_cap_s: P = _p(1.0, "s", "choice", "owner decision 2026-11-28, docs/objective.md Sec. 2")
    latency_jitter: P = _p(0.20, "", "code", "PathConfig.latency_jitter_frac")
    frame_bits: P = _p(400_000.0, "bit", "code", "OffloadConfig.frame_size_bits")
    lat_edge_s: P = _p(0.020, "s", "cited", "grconvnet")
    rtt_s: P = _p(0.010, "s", "choice", "within the range in " + SRC["pohland_rtt"])
    offload_timeout_s: P = _p(1.0, "s", "choice",
                              "abort an upload at the latency cap and fall back to light-local")


# ------------------------------------------------------------------ radio

@dataclass(frozen=True)
class RadioParams:
    fc_ghz: P = _p(5.2, "GHz", "choice", "5 GHz Wi-Fi band")
    tx_dbm: P = _p(17.0, "dBm", "choice", "client uplink transmit power")
    gains_db: P = _p(3.0, "dB", "choice", "3 dBi AP antenna, 0 dBi client")
    ap_offset_m: P = _p(3.0, "m", "choice", "AP 3 m to the side of the aisle")
    height_diff_m: P = _p(2.0, "m", "choice", "AP mounted 2 m above the client antenna")
    pl_model: P = _p("3gpp-inf", "", "choice",
                     "3gpp-inf = 3GPP InF-DL bounded by InF-LOS; nist = log-distance fit from NIST TN 1951")
    pl_gamma: P = _p(3.9, "", "cited", "nist_tn1951")           # used only when pl_model == "nist"
    pl_intercept_db: P = _p(-19.0, "dB", "cited", "nist_tn1951")  # gain at d = 1 m of the fit, at pl_ref_ghz
    pl_ref_ghz: P = _p(5.4, "GHz", "cited", "nist_tn1951")
    sigma_db: P = _p(7.2, "dB", "cited", "inf")
    corr_dist_m: P = _p(10.0, "m", "cited", "inf_corr")
    temporal_share: P = _p(0.3, "", "choice",
                           "share of shadow variance that changes over time (people, forklifts)")
    temporal_tau_s: P = _p(5.0, "s", "choice", "decorrelation time of the temporal component")
    meas_noise_db: P = _p(2.0, "dB", "choice", "error of the link-quality estimate")
    staleness_s: P = _p(0.5, "s", "choice", "age of the link reading at decision time")
    mac_efficiency: P = _p(0.65, "", "choice", "goodput / PHY rate")
    sens_dbm: P = _p((-82, -79, -77, -74, -70, -66, -65, -64, -59), "dBm", "cited", "vht_sens")
    phy_mbps: P = _p((6.5, 13, 19.5, 26, 39, 52, 58.5, 65, 78), "Mbps", "cited", "vht_rate")


# ----------------------------------------------------------- environments

@dataclass(frozen=True)
class Environment:
    name: str
    description: str
    route_len_m: float
    station_spacing_m: float
    ap_x: tuple[float, ...]


ENVIRONMENTS = {
    "end-ap": Environment("end-ap", "100 m aisle, one AP at one end", 100.0, 4.0, (0.0,)),
    "mid-ap": Environment("mid-ap", "100 m aisle, one AP at the middle", 100.0, 4.0, (50.0,)),
    "two-ap": Environment("two-ap", "100 m aisle, APs at both ends", 100.0, 4.0, (0.0, 100.0)),
}


def with_values(obj, **changes):
    """Copy a params dataclass, replacing the value of named P fields."""
    kw = {}
    for k, v in changes.items():
        old = getattr(obj, k)
        kw[k] = replace(old, value=v, label="choice" if old.label != "choice" else old.label,
                        source=old.source + f" [overridden to {v} for a sweep]")
    return replace(obj, **kw)


def describe(obj) -> list[tuple[str, P]]:
    """(field name, P) pairs of a params dataclass, in declaration order."""
    return [(k, getattr(obj, k)) for k in obj.__dataclass_fields__ if isinstance(getattr(obj, k), P)]
