"""Empirical scene-tree retry model for the shift simulator (Phase 2, pre-registration §6-§7).

Phase 1's simulator (sim/shift.py) draws every attempt's success from one
probability per path, independently of earlier attempts. Here each item is a
measured scene, and an attempt's outcome depends on the scene and on the
options already tried on that item (the attempt tree of §4.3):

    node (m,)          first attempt with network m (H or L)
    node (m, o2)       attempt 2 with option o2, after m failed
    node (m, o2, o3)   attempt 3 with option o3, after m then o2 failed

Each node gives P(success), P(lost: no retry possible) and the shares of the
retriable failure types (not lifted / dropped in bin A / timeout). Each
outcome type has its own attempt time and arm-moving time (§3 item 4).

Policies (§5), as in the planning model (scripts/q2_power_v2.py):
  R        42 on-robot sequences: first H or L; attempts 2-3 stop/H/L/Hm20/Lm20
  E_after  (k, ee): where the radio map says the link is up, R sequence k's first
           attempt, then the edge model E, then E again if ee; elsewhere R sequence k
  E_all    (k, mode): where the link is up, E at attempts 1..mode; elsewhere R sequence k
  O        R sequence k with every GR-ConvNet attempt offloaded ("O:<opt>") where the
           link is up (owner's decision 3, Addendum 5). An offloaded first attempt takes
           the measured O node (GR-ConvNet on JPEG-20 depth, `p1o`); an offloaded attempt
           2 or 3 takes H's node at that state with success lowered by `o_delta` (the
           pooled first-attempt H - O difference, 0 if O measures better), spread over the
           failure types in proportion to the node's own failure shares; after an
           offloaded attempt fails, the item continues from H's failure state [assumption]
  E_after  also with the first attempt offloaded (O) where the link is up, for R
           sequences that start with H (Addendum 5: "E_after may offload its first attempt")
The edge model E has constant success edge_e; its failures take the pooled
on-robot failure-type mix. An on-robot attempt after an E failure would use
first-attempt rates (no pre-registered family does this in Step 3).

`simulate_tree` follows sim/shift.simulate for time, energy, GPU wake/sleep,
upload timeout and light-local fallback, and the latency histogram, and uses
the same World draws for success, so with independent retries
(`independent_tree`) it reproduces Phase 1 run for run.

Closed form (§7, extends scripts/closed_form.py to sequence policies): per scene
and policy, expected deliveries, time, energy and edge requests per item, mixed
over link-up and link-down stations; items per shift = S x min(T / time, E0 / energy).
Radio terms (link-up share, upload-timeout share, mean upload latency) come from
the World's own draws. GPU terms on gating profiles (share of heavy-local
attempts that wake the GPU, GPU awake share of time) are taken per policy from
the simulator run that gives the point estimate and are held fixed across
bootstrap replicates. Before the bootstrap the closed form must match the
simulator within 0.5% on every reported policy.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

from sim.radio import World
from sim.shift import LAT_BINS, Scenario, make_world

ROBOT_OPTS = ("H", "L", "Hm20", "Lm20", "Hm10", "Lm10", "Hm30", "Lm30", "oracle")
A2 = ("H", "L", "Hm20", "Lm20")
FAIL_TYPES = ("not_lifted", "dropped_in_bin_a", "timeout")
OUT_TYPES = ("lost",) + FAIL_TYPES                 # columns 1..4 of a node row
E_CODE, OFF_BASE, STOP = 9, 20, -1
H_GROUP = (0, 2, 4, 6, 8)                          # GR-ConvNet options (and the hand-placed oracle)
SENS_TO_A2 = {4: 2, 5: 3, 6: 2, 7: 3}              # Hm10/Lm10/Hm30/Lm30 -> Hm20/Lm20 for the attempt-3 lookup


def code(opt):
    if opt is None:
        return STOP
    if opt == "E":
        return E_CODE
    if opt.startswith("O:"):
        return OFF_BASE + ROBOT_OPTS.index(opt[2:])
    return ROBOT_OPTS.index(opt)


def base_code(c):
    c = np.asarray(c)
    return np.where(c >= OFF_BASE, c - OFF_BASE, c)


def net_index(c):
    """0 for GR-ConvNet options, 1 for GG-CNN2 options."""
    return np.where(np.isin(base_code(c), H_GROUP), 0, 1)


@dataclass
class TreeData:
    scenes: list                      # (object, placement_seed)
    p1: np.ndarray                    # (S, 2, 5): [succ, lost, not_lifted, dropped, timeout], m in (H, L)
    p2: np.ndarray                    # (S, 2, 9, 5): attempt 2, option in ROBOT_OPTS
    p3: np.ndarray                    # (S, 2, 4, 4, 5): attempt 3, o2 and o3 in A2
    n1: np.ndarray
    n2: np.ndarray
    n3: np.ndarray
    t_type: dict = field(default_factory=dict)      # outcome type -> attempt time (s); "success" -> 12 s
    mv_type: dict = field(default_factory=dict)     # outcome type -> arm-moving time (s)
    pooled_fail_mix: np.ndarray = None              # (4,) counts of [lost, not_lifted, dropped, timeout]
    o_delta: float = 0.0                            # success penalty of offloaded attempts 2-3 (Addendum 5)
    p1o: np.ndarray = None                          # (S, 5) measured O first attempt; None -> H's row minus o_delta
    n1o: np.ndarray = None                          # (S,) O trials per scene
    edge_first: float = None                        # edge success at attempt 1 if not edge_e (Addendum 5 item 5)

    def subset(self, idx):
        idx = np.asarray(idx)
        return replace(self, scenes=[self.scenes[i] for i in idx], p1=self.p1[idx], p2=self.p2[idx],
                       p3=self.p3[idx], n1=self.n1[idx], n2=self.n2[idx], n3=self.n3[idx],
                       p1o=None if self.p1o is None else self.p1o[idx], n1o=None if self.n1o is None else self.n1o[idx])

    def scene_objects(self):
        objs = sorted({o for o, _ in self.scenes})
        return objs, np.array([objs.index(o) for o, _ in self.scenes])


def independent_tree(p_h: float, p_l: float, p_o: float | None = None, n_scenes: int = 1,
                     motion_s: float = 12.0) -> TreeData:
    """Every node equals its network's first-attempt probability; no losses; every attempt costs the
    full motion time: Phase 1's independent-retry model. p_o: Phase 1 offload success."""
    def row(p):
        return [p, 0.0, 1.0 - p, 0.0, 0.0]
    pm = {"H": p_h, "L": p_l, "o": 0.975}
    p1 = np.array([[row(p_h), row(p_l)]] * n_scenes, float)
    p2 = np.array([[[row(pm[o[0]]) for o in ROBOT_OPTS] for _ in range(2)]] * n_scenes, float)
    p3 = np.array([[[[row(pm[o3[0]]) for o3 in A2] for _ in A2] for _ in range(2)]] * n_scenes, float)
    t = {k: motion_s for k in ("success",) + OUT_TYPES}
    p1o = None if p_o is None else np.array([row(p_o)] * n_scenes, float)
    return TreeData([("iid", i) for i in range(n_scenes)], p1, p2, p3, np.ones(p1.shape[:2]), np.ones(p2.shape[:3]),
                    np.ones(p3.shape[:4]), t, dict(t), np.array([0.0, 1.0, 0.0, 0.0]),
                    0.0 if p_o is None else p_h - p_o, p1o, None if p_o is None else np.ones(n_scenes))


# ------------------------------------------------------------------ policies

@dataclass(frozen=True)
class TreePolicy:
    name: str
    seq: tuple                    # options where the link is down (R: everywhere); None = stop
    up_seq: tuple = None          # options where the radio map says the link is up; None -> seq
    family: str = "R"


def _r_seqs(mask="m20"):
    alt = {"m20": ("Hm20", "Lm20"), "m10": ("Hm10", "Lm10"), "m30": ("Hm30", "Lm30")}[mask]
    opts2 = ("H", "L") + alt
    out = []
    for f in ("H", "L"):
        out.append((f, None, None))
        for o2 in opts2:
            out.append((f, o2, None))
            for o3 in A2:
                out.append((f, o2, o3))
    return out


def seq_name(seq):
    return "-".join(o for o in seq if o is not None)


def r_family(mask="m20"):
    """42 sequences. mask m10/m30: radius sensitivity (secondary); attempt-2 masked options use the
    10/30 mm nodes, and an attempt 3 after them uses the attempt-3 nodes measured after the 20 mm option."""
    fam = "R" if mask == "m20" else f"R_{mask}"
    return [TreePolicy(seq_name(s), s, None, fam) for s in _r_seqs(mask)]


def o_family():
    def off(o):
        return f"O:{o}" if o is not None and code(o) in H_GROUP else o
    return [TreePolicy("O|" + p.name, p.seq, tuple(off(o) for o in p.seq), "O") for p in r_family()]


def e_after_family(mask="m20"):
    """R sequence k's first attempt (on the robot), then E, then E again if ee; and, for sequences that start
    with H, the same with the first attempt offloaded (O) where the link is up (Addendum 5)."""
    out = []
    for p in r_family(mask):
        for ee in (False, True):
            tail = ("E", "E" if ee else None)
            out.append(TreePolicy(f"Ea{'EE' if ee else 'E'}|{p.name}", p.seq, (p.seq[0],) + tail, "E_after"))
            if p.seq[0] == "H":
                out.append(TreePolicy(f"EaO{'EE' if ee else 'E'}|{p.name}", p.seq, ("O:H",) + tail, "E_after"))
    return out


def uses_offload_after_first(p) -> bool:
    """True if the policy can offload an attempt after the first (its value then depends on o_delta)."""
    return any(o is not None and o.startswith("O:") for o in (p.up_seq or p.seq)[1:])


def e_all_family():
    return [TreePolicy(f"Eall{mode}|{p.name}", p.seq,
                       ("E", "E" if mode >= 2 else None, "E" if mode >= 3 else None), "E_all")
            for p in r_family() for mode in (1, 2, 3)]


def find(policies, name):
    return next(i for i, p in enumerate(policies) if p.name == name)


# ------------------------------------------------------------------ node lookup

def _edge_row(td: TreeData, edge_e: float) -> np.ndarray:
    mix = np.asarray(td.pooled_fail_mix, float)
    mix = mix / mix.sum() if mix.sum() > 0 else np.array([0.0, 1.0, 0.0, 0.0])
    return np.concatenate([[edge_e], (1 - edge_e) * mix])


def node_rows(td: TreeData, scene, at, h0, h1, used, edge_e):
    """Rows (n, 5) for runs at attempt index `at` with history base codes h0, h1 (E_CODE for the
    edge model, STOP if none) and the option code used now (offload codes allowed)."""
    used = np.asarray(used)
    n = len(used)
    scene = np.broadcast_to(scene, (n,))
    at = np.broadcast_to(at, (n,))
    h0 = np.broadcast_to(h0, (n,))
    h1 = np.broadcast_to(h1, (n,))
    out = np.zeros((n, 5))
    b = base_code(used)
    is_e = b == E_CODE
    m_now = net_index(b)
    first = (at == 0) | ((at >= 1) & (h0 == E_CODE)) | ((at >= 2) & (h1 == E_CODE))
    i = np.nonzero(first & ~is_e)[0]
    out[i] = td.p1[scene[i], m_now[i]]
    i = np.nonzero((at == 1) & ~first & ~is_e)[0]
    if i.size:
        out[i] = td.p2[scene[i], net_index(h0[i]), b[i]]
    i = np.nonzero((at == 2) & ~first & ~is_e)[0]
    if i.size:
        a2 = {0: 0, 1: 1, 2: 2, 3: 3, **SENS_TO_A2}
        h1i = np.array([a2[int(c)] for c in h1[i]])
        bi = np.array([a2[int(c)] for c in b[i]])
        out[i] = td.p3[scene[i], net_index(h0[i]), h1i, bi]
    out[is_e] = _edge_row(td, edge_e)
    if td.edge_first is not None:
        i = is_e & (at == 0)
        out[i] = _edge_row(td, td.edge_first)
    off = used >= OFF_BASE
    if off.any():
        i = np.nonzero(off & first)[0]                 # offloaded first attempt: measured O
        if i.size:
            out[i] = td.p1o[scene[i]] if td.p1o is not None else shift_success(out[i], td.o_delta, td.pooled_fail_mix)
        i = np.nonzero(off & ~first)[0]                # offloaded attempts 2-3: H's node shifted by o_delta
        if i.size and td.o_delta != 0:
            out[i] = shift_success(out[i], td.o_delta, td.pooled_fail_mix)
    return out


def shift_success(rows, delta: float, pooled_mix=None) -> np.ndarray:
    """Lower success by delta (raise it if delta < 0), within [0, 1]; the amount moves to or from the
    failure types in proportion to each row's own failure shares (the pooled mix if a row has none)."""
    rows = np.array(rows, float, copy=True)
    f = rows[:, 1:]
    fs = f.sum(1)
    mix = np.asarray(pooled_mix if pooled_mix is not None else [0.0, 1.0, 0.0, 0.0], float)
    mix = mix / mix.sum() if mix.sum() > 0 else np.array([0.0, 1.0, 0.0, 0.0])
    share = np.where(fs[:, None] > 0, f / np.maximum(fs[:, None], 1e-300), mix[None, :])
    d = np.minimum(rows[:, 0], delta) if delta >= 0 else -np.minimum(fs, -delta)
    rows[:, 0] -= d
    rows[:, 1:] += d[:, None] * share if delta >= 0 else d[:, None] * share
    return rows


# ------------------------------------------------------------------ simulator

def simulate_tree(scn: Scenario, td: TreeData, policies, seeds, edge_e: float = 0.975,
                  world: World | None = None, scene_weights=None, scene_seed_offset: int = 7_000_003,
                  scene_rng=None):
    """Shift simulation with the scene tree, vectorised over policy x seed runs.
    scene_weights: optional (S,) probabilities for the per-item scene draw (bootstrap fallback);
    scene_rng: optional Generator for that draw (otherwise fixed per shift seed)."""
    pr, tk, rd = scn.profile, scn.task, scn.radio
    world = world or make_world(scn, seeds)
    P_, S_ = len(policies), len(seeds)
    B = P_ * S_
    pol_i = np.repeat(np.arange(P_), S_)
    seed_i = np.tile(np.arange(S_), P_)
    K = int(tk.max_attempts.value)
    assert all(len(p.seq) == K and len(p.up_seq or p.seq) == K for p in policies), "sequences must have K options"
    seq_c = np.array([[code(o) for o in p.seq] for p in policies])[pol_i]
    up_c = np.array([[code(o) for o in (p.up_seq or p.seq)] for p in policies])[pol_i]
    T, E0 = scn.shift_s, scn.energy_budget_j
    motion, travel = tk.motion_s.value, tk.travel_s.value
    cap, J = tk.latency_cap_s.value, tk.latency_jitter.value
    bits, L_edge, rtt, t_out = tk.frame_bits.value, tk.lat_edge_s.value, tk.rtt_s.value, tk.offload_timeout_s.value
    P_bg = pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value
    P_mv = pr.p_arm_move_w.value
    inc_l, inc_h, inc_r = pr.p_light_inc_w.value, pr.p_heavy_inc_w.value, pr.p_radio_inc_w.value
    gating = bool(pr.gpu_gating.value)
    P_gi, P_gs = pr.p_gpu_idle_w.value, pr.p_gpu_sleep_w.value
    wake_s, g_to = pr.gpu_wake_s.value, pr.gpu_idle_timeout_s.value
    L_l, L_h = pr.lat_light_s.value, pr.lat_heavy_s.value
    rx_up = np.asarray(rd.sens_dbm.value, float)[0]
    S_sc = len(td.scenes)
    N = world.n_items
    if scene_weights is None and scene_rng is None:
        scene_of = np.stack([np.random.default_rng(scene_seed_offset + int(s)).integers(0, S_sc, N) for s in seeds])
    else:
        g = scene_rng or np.random.default_rng(scene_seed_offset)
        w = None if scene_weights is None else np.asarray(scene_weights, float) / np.sum(scene_weights)
        scene_of = g.choice(S_sc, size=(S_, N), p=w)
    u_lost = np.stack([np.random.default_rng(scene_seed_offset + 1 + int(s)).random((N, K)) for s in seeds])
    u_type = np.stack([np.random.default_rng(scene_seed_offset + 2 + int(s)).random((N, K)) for s in seeds])
    t_type = np.array([td.t_type.get(k, motion) for k in OUT_TYPES])
    mv_type = np.array([td.mv_type.get(k, motion) for k in OUT_TYPES])
    t_succ, mv_succ = td.t_type.get("success", motion), td.mv_type.get("success", motion)

    t = np.zeros(B)
    E = np.zeros(B)
    item = np.zeros(B, dtype=np.int64)
    att = np.zeros(B, dtype=np.int64)
    done = np.zeros(B, dtype=bool)
    delivered = np.zeros(B, dtype=np.int64)
    abandoned = np.zeros(B, dtype=np.int64)
    n_att = np.zeros(B, dtype=np.int64)
    n_edge = np.zeros(B, dtype=np.int64)
    n_off = np.zeros(B, dtype=np.int64)
    n_fb = np.zeros(B, dtype=np.int64)
    n_heavy = np.zeros(B, dtype=np.int64)
    n_wake = np.zeros(B, dtype=np.int64)
    awake_s = np.zeros(B)
    over_cap = np.zeros(B, dtype=np.int64)
    hist = np.zeros((B, len(LAT_BINS) + 1), dtype=np.int64)
    last_use_end = np.full(B, -1e18)
    h0 = np.full(B, STOP)
    h1 = np.full(B, STOP)

    def gpu_energy(i, t0, dt):
        if not gating:
            return np.zeros(len(i))
        awake = np.clip(last_use_end[i] + g_to - t0, 0.0, dt)
        awake_s[i] += awake
        return P_gi * awake + P_gs * (dt - awake)

    while True:
        done |= (t >= T) | (E >= E0) | (item >= N)
        idx = np.nonzero(~done)[0]
        if idx.size == 0:
            break
        si, it, at, tt = seed_i[idx], item[idx], att[idx], t[idx]
        x = world.item_x[it]
        up = world.rx_dbm(si, x, tt, include_temporal=False) >= rx_up
        opt = np.where(up, up_c[idx, at], seq_c[idx, at])
        stop = opt == STOP
        j = idx[stop]
        if j.size:                                  # give up on the item without an attempt, then travel
            abandoned[j] += 1
            E[j] += P_bg * travel + gpu_energy(j, t[j], np.full(j.size, travel))
            t[j] += travel
            item[j] += 1
            att[j] = 0
            h0[j] = STOP
            h1[j] = STOP
        g = ~stop
        if not g.any():
            continue
        idx, si, it, at, tt, opt = idx[g], si[g], it[g], at[g], tt[g], opt[g]
        x = world.item_x[it]
        rate_up = world.rate_mbps(si, x, tt)
        jit = 1.0 + J * (2.0 * world.u_jit[si, it, at, :] - 1.0)
        lat_l, lat_h, lat_e = L_l * jit[:, 0], L_h * jit[:, 1], L_edge * jit[:, 2]
        wake = np.where(tt < last_use_end[idx] + g_to, 0.0, wake_s) if gating else np.zeros(idx.size)
        with np.errstate(divide="ignore"):
            tx = np.where(rate_up > 0, bits / (rate_up * 1e6), np.inf)
        off_ok = (lat_e + tx + rtt) <= t_out
        remote = (opt == E_CODE) | (opt >= OFF_BASE)
        fb = remote & ~off_ok                         # Phase 1: upload would miss the timeout -> light-local
        used = np.where(fb, code("L"), opt)
        heavy_local = ~remote & np.isin(base_code(used), H_GROUP)
        light_local = (~remote & ~heavy_local) | fb
        lat = np.where(remote & off_ok, lat_e + tx + rtt,
                       np.where(fb, t_out + lat_l, np.where(heavy_local, lat_h + wake, lat_l)))
        einf = np.where(heavy_local, inc_h * lat_h, np.where(light_local, inc_l * lat_l, 0.0))
        erad = np.where(remote, inc_r * np.where(off_ok, tx, t_out), 0.0)
        col = np.where(remote & off_ok, 2, np.where(heavy_local, 1, 0))
        u = world.u_succ[si, it, at, col]
        rows = node_rows(td, scene_of[si, it], at, h0[idx], h1[idx], used, edge_e)
        succ = u < rows[:, 0]
        fail_p = rows[:, 1:]
        tot = np.maximum(fail_p.sum(1), 1e-12)
        lost = ~succ & (u_lost[si, it, at] < fail_p[:, 0] / tot)
        retri = fail_p[:, 1:]
        cum = np.cumsum(retri, 1) / np.maximum(retri.sum(1, keepdims=True), 1e-12)
        ftype = np.minimum((u_type[si, it, at][:, None] >= cum).sum(1), 2)
        typ = np.where(lost, 0, 1 + ftype)
        mot = np.where(succ, t_succ, t_type[typ])
        mov = np.where(succ, mv_succ, mv_type[typ])
        dt = lat + mot
        if gating:
            n_wake[idx] += heavy_local & (wake > 0)
            last_use_end[idx] = np.where(heavy_local, tt + wake + lat_h, last_use_end[idx])
        e_step = P_bg * dt + P_mv * mov + einf + erad + gpu_energy(idx, tt, dt)
        t[idx] = tt + dt
        E[idx] += e_step
        n_att[idx] += 1
        n_heavy[idx] += heavy_local
        n_edge[idx] += opt == E_CODE                  # edge requests sent (uploads started)
        n_off[idx] += opt >= OFF_BASE                 # offloaded GR-ConvNet uploads started (O)
        n_fb[idx] += fb
        over_cap[idx] += lat > cap
        np.add.at(hist, (idx, np.digitize(lat, LAT_BINS)), 1)
        ok = E[idx] <= E0
        delivered[idx] += succ & ok
        finished = succ | lost | (at + 1 >= K)
        abandoned[idx] += finished & ~succ & ok
        jt = idx[finished & ok]
        if jt.size:
            E[jt] += P_bg * travel + gpu_energy(jt, t[jt], np.full(jt.size, travel))
            t[jt] += travel
        hb = base_code(used)
        h0[idx] = np.where(finished, STOP, np.where(at == 0, hb, h0[idx]))
        h1[idx] = np.where(finished, STOP, np.where(at == 1, hb, h1[idx]))
        item[idx] = np.where(finished, it + 1, it)
        att[idx] = np.where(finished, 0, at + 1)
    return {"policy_index": pol_i, "seed": np.asarray(seeds)[seed_i], "n_delivered": delivered,
            "n_abandoned": abandoned, "n_attempts": n_att, "n_edge_requests": n_edge, "n_offload_requests": n_off, "n_fallback": n_fb,
            "n_heavy_local": n_heavy, "n_wake": n_wake, "gpu_awake_s": awake_s, "n_over_cap": over_cap,
            "energy_j": E, "end_time_s": t, "lat_hist": hist}


def policy_means(res, P_):
    pi = res["policy_index"]
    keys = ("n_delivered", "n_abandoned", "n_attempts", "n_edge_requests", "n_offload_requests", "n_fallback", "n_heavy_local",
            "n_wake", "gpu_awake_s", "end_time_s", "energy_j")
    return {k: np.array([res[k][pi == p].mean() for p in range(P_)]) for k in keys}


def abandonment(m):
    return m["n_abandoned"] / np.maximum(1, m["n_abandoned"] + m["n_delivered"])


def latency_p95(res, P_):
    """Pooled 95th-percentile perception latency per policy (upper edge of the histogram bin)."""
    out = []
    edges = np.concatenate([[0.0], LAT_BINS, [np.inf]])
    for p in range(P_):
        h = res["lat_hist"][res["policy_index"] == p].sum(0)
        c = np.cumsum(h) / max(1, h.sum())
        out.append(float(edges[min(int(np.searchsorted(c, 0.95)) + 1, len(edges) - 1)]))
    return np.array(out)


# ------------------------------------------------------------------ closed form

@dataclass
class RadioSummary:
    u_frac: float          # share of visited stations where the radio map says the link is up
    p_fb: float            # share of remote attempts at link-up stations whose upload misses the timeout
    lat_ok: float          # mean remote latency when the upload is in time
    tx_ok: float           # mean upload time when in time


def radio_summary(scn: Scenario, world: World, n_items: int, item_time_s: float) -> RadioSummary:
    tk, rd = scn.task, scn.radio
    n = min(int(n_items), world.n_items)
    S = len(world.seeds)
    si = np.repeat(np.arange(S), n)
    it = np.tile(np.arange(n), S)
    x = world.item_x[it]
    tt = it * float(item_time_s)
    up = world.rx_dbm(si, x, tt, include_temporal=False) >= np.asarray(rd.sens_dbm.value, float)[0]
    rate = world.rate_mbps(si, x, tt)
    jit = 1.0 + tk.latency_jitter.value * (2.0 * world.u_jit[si, it, 0, 2] - 1.0)
    with np.errstate(divide="ignore"):
        tx = np.where(rate > 0, tk.frame_bits.value / (rate * 1e6), np.inf)
    lat = tk.lat_edge_s.value * jit + tx + tk.rtt_s.value
    ok = lat <= tk.offload_timeout_s.value
    u = float(up.mean())
    m = up & ok
    return RadioSummary(u, float((up & ~ok).sum() / max(1, up.sum())),
                        float(lat[m].mean()) if m.any() else 0.0, float(tx[m].mean()) if m.any() else 0.0)


def _costs(scn: Scenario, td: TreeData, rs: RadioSummary):
    pr, tk = scn.profile, scn.task
    m = tk.motion_s.value
    return {"lat": {"H": pr.lat_heavy_s.value, "L": pr.lat_light_s.value, "R_ok": rs.lat_ok,
                    "R_fb": tk.offload_timeout_s.value + pr.lat_light_s.value},
            "einf": {"H": pr.p_heavy_inc_w.value * pr.lat_heavy_s.value, "L": pr.p_light_inc_w.value * pr.lat_light_s.value,
                     "R_ok": pr.p_radio_inc_w.value * rs.tx_ok,
                     "R_fb": pr.p_radio_inc_w.value * tk.offload_timeout_s.value + pr.p_light_inc_w.value * pr.lat_light_s.value},
            "t_s": td.t_type.get("success", m), "mv_s": td.mv_type.get("success", m),
            "P_bg": pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value, "P_mv": pr.p_arm_move_w.value,
            "t_f": np.array([td.t_type.get(k, m) for k in OUT_TYPES]),
            "mv_f": np.array([td.mv_type.get(k, m) for k in OUT_TYPES]), "p_fb": rs.p_fb}


def seq_values(td: TreeData, seq, edge_e: float, c: dict) -> np.ndarray:
    """Per scene (S, 6): expected deliveries, attempt time, energy without GPU and travel, edge requests,
    heavy-local attempts, attempts per item, for one option sequence (upload timeouts branch to light-local)."""
    S = len(td.scenes)
    sc = np.arange(S)
    out = np.zeros((S, 6))

    def walk(at, h, alive):
        if at >= len(seq) or seq[at] is None:
            return
        o = seq[at]
        cd = code(o)
        remote = cd == E_CODE or cd >= OFF_BASE
        if remote:
            branches = [(cd, 1.0 - c["p_fb"], "R_ok"), (code("L"), c["p_fb"], "R_fb")]
        else:
            branches = [(cd, 1.0, "H" if cd in H_GROUP else "L")]
        for used, w, kind in branches:
            if w <= 0:
                continue
            a = alive * w
            rows = node_rows(td, sc, at, h[0], h[1], np.full(S, used), edge_e)
            ps, pf = rows[:, 0], rows[:, 1:]
            t_att = c["lat"][kind] + ps * c["t_s"] + pf @ c["t_f"]
            mv = ps * c["mv_s"] + pf @ c["mv_f"]
            out[:, 0] += a * ps
            out[:, 1] += a * t_att
            out[:, 2] += a * (c["P_bg"] * t_att + c["P_mv"] * mv + c["einf"][kind])
            out[:, 3] += a * (o == "E")
            out[:, 4] += a * (kind == "H")
            out[:, 5] += a
            hb = int(base_code(used))
            nh = (hb, h[1]) if at == 0 else ((h[0], hb) if at == 1 else h)
            walk(at + 1, nh, a * pf[:, 1:].sum(1))

    walk(0, (STOP, STOP), np.ones(S))
    return out


def scene_values(scn: Scenario, td: TreeData, policies, edge_e: float, rs: RadioSummary) -> np.ndarray:
    """(S, P, 6) per-scene expectations, mixing link-up and link-down sequences by the link-up share."""
    c = _costs(scn, td, rs)
    out = np.zeros((len(td.scenes), len(policies), 6))
    cache = {}
    for j, p in enumerate(policies):
        for s in {p.seq, p.up_seq or p.seq}:
            if s not in cache:
                cache[s] = seq_values(td, s, edge_e, c)
        out[:, j] = rs.u_frac * cache[p.up_seq or p.seq] + (1 - rs.u_frac) * cache[p.seq]
    return out


@dataclass
class GpuTerms:
    p_wake: np.ndarray     # (P,) share of heavy-local attempts that wake the GPU
    awake: np.ndarray      # (P,) GPU awake share of shift time


def gpu_terms_from_sim(m: dict) -> GpuTerms:
    return GpuTerms(m["n_wake"] / np.maximum(1, m["n_heavy_local"]), m["gpu_awake_s"] / np.maximum(1e-9, m["end_time_s"]))


def items_from_means(scn: Scenario, M: np.ndarray, gpu: GpuTerms | None = None):
    """M (..., P, 6) scene-averaged values -> (items per shift, abandonment, edge requests per delivered item)."""
    pr, tk = scn.profile, scn.task
    S, tm, en, req, hv = (M[..., k] for k in range(5))
    P_bg = pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value
    tm = tm + tk.travel_s.value
    en = en + P_bg * tk.travel_s.value
    if pr.gpu_gating.value:
        if gpu is None:
            raise ValueError("gating profile: GPU terms are required")
        wake_t = hv * gpu.p_wake * pr.gpu_wake_s.value
        tm = tm + wake_t
        en = en + P_bg * wake_t + tm * (gpu.awake * pr.p_gpu_idle_w.value + (1 - gpu.awake) * pr.p_gpu_sleep_w.value)
    items = S * np.minimum(scn.shift_s / tm, scn.energy_budget_j / en)
    with np.errstate(divide="ignore", invalid="ignore"):
        rpd = np.where(S > 0, req / S, np.nan)
    return items, 1 - S, rpd
