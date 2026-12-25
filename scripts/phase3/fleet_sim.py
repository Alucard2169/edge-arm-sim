"""Phase 3 headroom check: a small discrete-event fleet simulator (CPU only). See docs/phase3-headroom/stop_rule.md.

One warehouse floor, n mobile picking robots, orders arriving at random (or always waiting at full load).
Picks use setup e of the final experiment (results/q10-final, read only). Not modelled: traffic jams, blocking,
battery charging, travel through a dead Wi-Fi zone (connectivity is checked only where a robot needs a new task).

Policies (all use the same first-come-first-served assignment, nearest idle robot on ties, when connected):
  C0 central only; C1 + preloaded queue of Q orders; C2 + backup controller after tau s; C3 = C1 + C2;
  C4 + one spare robot; PERFECT = full information always (comm outages removed), breakdowns still detected after 30 s.
"""
from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass, field

import numpy as np

# ----------------------------------------------------------------------------------------------- constants
T_SHIFT = 8 * 3600.0
SPEED = 0.5                     # m/s, repository AGV cruise speed (sim/params.py)
X_MAX, Y_MIN, Y_MAX = 40.0, 2.0, 20.0
STATIONS_X = (5.0, 15.0, 25.0, 35.0)   # pack stations on the front edge (y = 0), one per 10 m zone
SPARE_XY = (20.0, 0.0)
N_ZONES = 4
ITEM_GAP_S = 8.0                # travel between consecutive items of one order (repository travel_s)
UNLOAD_S = 10.0
MEAN_EXTRA_ITEMS = 1.5          # items per order = 1 + Poisson(1.5)
DETECT_S = 30.0                 # breakdown becomes known after 30 s in every policy
N_EPISODES = 4                  # pre-drawn pick episodes per order (an order is re-picked after a breakdown)

# Setup e (results/q10-final/trials.jsonl, arm "e", kind "final"; 'error' counted as 'lost' as in the frozen
# analysis). Outcome order: success, not_lifted, dropped_in_bin_a, lost, timeout. Verified by checks.py.
E_COUNTS = (
    (1737, 192, 26, 204, 1),    # attempt 1, n = 2160
    (115, 65, 5, 34, 0),        # attempt 2, n = 219
    (13, 44, 1, 10, 2),         # attempt 3, n = 70
)
# Durations by outcome (frozen analysis.json 'durations.t_type', medians scaled so that a success takes 12 s).
E_DUR = (12.0, 9.12857142857143, 13.55892857142858, 13.55892857142858, 30.10714285714286)
E_P = tuple(tuple(c / sum(row) for c in row) for row in E_COUNTS)

# event kinds
_END, _BREAK, _REPAIR, _DETECT, _CDOWN, _CUP, _BACKUP, _ZDOWN, _ZUP, _ADOWN, _AUP = range(11)
# robot states
IDLE, BUSY, DOWN, INACTIVE = 0, 1, 2, 3
# order states
NOT_ARRIVED, WAITING, ASSIGNED, LEASED, DELIVERED = 0, 1, 2, 3, 4


def zone_of(x: float) -> int:
    z = int(x // 10.0)
    return 0 if z < 0 else (N_ZONES - 1 if z >= N_ZONES else z)


def pick_chain_moments():
    """Exact mean time per item and item success of the setup e chain (no simulation)."""
    p_reach, e_time, p_succ = 1.0, 0.0, 0.0
    for k in range(3):
        p = E_P[k]
        e_time += p_reach * sum(pi * ti for pi, ti in zip(p, E_DUR))
        p_succ += p_reach * p[0]
        p_reach *= (p[1] + p[2] + p[4]) if k < 2 else 0.0
    return e_time, p_succ


E_PICK_S, P_ITEM = pick_chain_moments()


# ------------------------------------------------------------------------------------------------ orders
@dataclass
class Orders:
    """Orders sorted by arrival; oid = arrival rank. Lists (not arrays) for fast scalar access."""
    arr: list
    px: list
    py: list
    dsx: list
    m: list
    svc: list          # svc[o][ep]: pick time of all items + gaps + unload (no travel)
    ok: list           # ok[o][ep]: items picked successfully
    key: list          # base index (>= 0) or -(1 + spike index), to match orders across scenarios
    full_load: bool = False

    @property
    def n(self):
        return len(self.arr)


def _draw_items(rng, n_items):
    """Setup e chain for n_items items: returns (time per item, success per item)."""
    t = np.zeros(n_items)
    ok = np.zeros(n_items, dtype=bool)
    alive = np.ones(n_items, dtype=bool)
    for k in range(3):
        idx = np.flatnonzero(alive)
        if idx.size == 0:
            break
        out = rng.choice(5, size=idx.size, p=E_P[k])
        t[idx] += np.asarray(E_DUR)[out]
        ok[idx[out == 0]] = True
        cont = (out == 1) | (out == 2) | (out == 4)
        alive[:] = False
        if k < 2:
            alive[idx[cont]] = True
    return t, ok


def draw_orders(rng, arrivals):
    """Locations, sizes and pick episodes for orders with the given arrival times (in the given order)."""
    n = len(arrivals)
    px = rng.uniform(0.0, X_MAX, n)
    py = rng.uniform(Y_MIN, Y_MAX, n)
    ds = rng.integers(0, len(STATIONS_X), n)
    m = 1 + rng.poisson(MEAN_EXTRA_ITEMS, n)
    tot = int(m.sum())
    owner = np.repeat(np.arange(n), m)
    svc = np.empty((n, N_EPISODES))
    ok = np.empty((n, N_EPISODES), dtype=np.int64)
    for e in range(N_EPISODES):
        t, s = _draw_items(rng, tot)
        svc[:, e] = np.bincount(owner, weights=t, minlength=n) + ITEM_GAP_S * (m - 1) + UNLOAD_S
        ok[:, e] = np.bincount(owner, weights=s.astype(float), minlength=n).astype(np.int64)
    return dict(arr=np.asarray(arrivals, float), px=px, py=py, dsx=np.asarray(STATIONS_X)[ds], m=m, svc=svc, ok=ok)


def stream(seed_parts):
    return np.random.default_rng(np.random.SeedSequence([int(x) for x in seed_parts]))


def make_base(seed, n_idx, load_idx, lam, full_load_n=None):
    """Base order stream: Poisson(lam) over the shift, or (full load) a backlog of full_load_n orders at t = 0."""
    rng = stream([seed, n_idx, load_idx, 0])
    if full_load_n is not None:
        arrivals = np.zeros(full_load_n)
    else:
        k = rng.poisson(lam * T_SHIFT)
        arrivals = np.sort(rng.uniform(0.0, T_SHIFT, k))
    return draw_orders(rng, arrivals)


def make_spike(seed, n_idx, load_idx, lam, mult, start, length=1800.0):
    """Extra orders at rate (mult - 1) * lam during [start, start + length)."""
    rng = stream([seed, n_idx, load_idx, 1, mult])
    k = rng.poisson((mult - 1) * lam * length)
    arrivals = np.sort(rng.uniform(start, start + length, k))
    return draw_orders(rng, arrivals)


def merge(base, spike=None, full_load=False):
    parts = [(base, np.arange(len(base["arr"])))]
    if spike is not None and len(spike["arr"]):
        parts.append((spike, -(1 + np.arange(len(spike["arr"])))))
    cat = {k: np.concatenate([p[k] for p, _ in parts]) for k in base}
    key = np.concatenate([kk for _, kk in parts])
    order = np.argsort(cat["arr"], kind="stable")
    return Orders(arr=cat["arr"][order].tolist(), px=cat["px"][order].tolist(), py=cat["py"][order].tolist(),
                  dsx=cat["dsx"][order].tolist(), m=cat["m"][order].tolist(), svc=cat["svc"][order].tolist(),
                  ok=cat["ok"][order].tolist(), key=key[order].tolist(), full_load=full_load)


# ---------------------------------------------------------------------------------------------- policies
@dataclass(frozen=True)
class Policy:
    name: str
    queue: int = 0             # preloaded orders per robot (C1, C3)
    backup: float | None = None  # backup takeover delay in s (C2, C3)
    spare: bool = False        # one standby robot (C4)
    perfect: bool = False      # full information always (PERFECT)
    local: bool = False        # LOCAL: as PERFECT, but orders arriving during a whole-floor Wi-Fi outage wait for it


def policy(name, q=0, tau=None):
    if name == "C0":
        return Policy("C0")
    if name == "C1":
        return Policy(f"C1q{q}", queue=q)
    if name == "C2":
        return Policy(f"C2t{int(tau)}", backup=float(tau))
    if name == "C3":
        return Policy(f"C3q{q}t{int(tau)}", queue=q, backup=float(tau))
    if name == "C4":
        return Policy("C4", spare=True)
    if name == "PERFECT":
        return Policy("PERFECT", perfect=True)
    if name == "LOCAL":
        return Policy("LOCAL", perfect=True, local=True)
    raise ValueError(name)


# ------------------------------------------------------------------------------------------- simulation
@dataclass
class Result:
    items: int
    delivered: int
    arrived: int
    deliv_t: np.ndarray        # per oid, inf if not delivered by the shift end
    restarts: int
    stats: dict = field(default_factory=dict)


class SimError(AssertionError):
    pass


def simulate(od: Orders, n: int, events, pol: Policy, check=True) -> Result:
    """events: list of (kind, start, end, arg) with kind in 'B' (arg robot), 'K', 'WP' (arg zone), 'WA'.
    Spikes are already in the order stream."""
    # LOCAL: orders that arrive during a whole-floor Wi-Fi outage become known when it ends (lateness from arrival)
    rel = od.arr
    if pol.local and not od.full_load:
        wa = sorted((e[1], e[2]) for e in events if e[0] == "WA")
        if wa:
            rel = list(od.arr)
            j = 0
            for o, a0 in enumerate(rel):
                while j < len(wa) and a0 >= wa[j][1]:
                    j += 1
                if j < len(wa) and wa[j][0] <= a0 < wa[j][1]:
                    rel[o] = wa[j][1]
            if any(rel[i] > rel[i + 1] for i in range(len(rel) - 1)):
                raise SimError("release times not in arrival order (overlapping WA windows?)")
    if pol.perfect:  # full information always: communication outages do not exist for coordination
        events = [e for e in events if e[0] == "B"]
    Q = pol.queue
    N = od.n
    arr, px, py, dsx, svc, okk, mm = od.arr, od.px, od.py, od.dsx, od.svc, od.ok, od.m
    status = [NOT_ARRIVED] * N
    ep = [0] * N
    deliv = [float("inf")] * N
    nr = n + (1 if pol.spare else 0)
    rx = [STATIONS_X[i % 4] for i in range(n)] + ([SPARE_XY[0]] if pol.spare else [])
    ry = [0.0] * nr
    st = [IDLE] * n + ([INACTIVE] if pol.spare else [])
    conn = [True] * nr
    cur = [-1] * nr
    tend = [0.0] * nr
    tbreak = [0.0] * nr
    ver = [0] * nr
    lease = [None] * nr          # None while connected; a deque of locked oids while unreachable
    known = [False] * nr         # breakdown known (orders handed out)
    pend_det = set()             # robots whose detection time passed while no coordinator was up
    spare_retire = [False]
    n_known_down = [0]
    heap = []
    seq = [0]

    def push(t, kind, a=0, b=0):
        seq[0] += 1
        heapq.heappush(heap, (t, seq[0], kind, a, b))

    ctrl_down = [0]
    backup_on = [False]
    k_id = [0]
    wa_down = [0]
    wz_down = [0] * N_ZONES
    fp = [0]                      # fresh pointer: oids >= fp never assigned yet (unless status says otherwise)
    ret = []                      # min-heap of returned oids (< fp)
    na = [0]
    items = [0]
    ndel = [0]
    restarts = [0]

    for kind, s, e, a in events:
        if kind == "B":
            push(s, _BREAK, a)
            push(e, _REPAIR, a)
        elif kind == "K":
            push(s, _CDOWN)
            push(e, _CUP)
        elif kind == "WP":
            push(s, _ZDOWN, a)
            push(e, _ZUP, a)
        elif kind == "WA":
            push(s, _ADOWN)
            push(e, _AUP)
        else:
            raise ValueError(kind)

    def coord_up():
        return pol.perfect or ctrl_down[0] == 0 or backup_on[0]

    def reach(r):
        if pol.perfect:
            return True
        if not (ctrl_down[0] == 0 or backup_on[0]) or wa_down[0]:
            return False
        if st[r] == IDLE and wz_down[zone_of(rx[r])]:
            return False
        return True

    # ---- waiting set
    def restore(o):
        status[o] = WAITING
        if o < fp[0]:
            heapq.heappush(ret, o)

    def oldest():
        f = fp[0]
        lim = na[0]
        while f < lim and status[f] != WAITING:
            f += 1
        fp[0] = f
        while ret and status[ret[0]] != WAITING:
            heapq.heappop(ret)
        a = ret[0] if ret else N
        b = f if f < lim else N
        return min(a, b)

    def take(o):
        # remove o from the waiting set (it is the oldest)
        if ret and ret[0] == o:
            heapq.heappop(ret)

    def first_waiting(k):
        out = []
        rv = sorted({o for o in ret if status[o] == WAITING})
        i = 0
        f = fp[0]
        lim = na[0]
        while len(out) < k:
            while f < lim and status[f] != WAITING:
                f += 1
            a = rv[i] if i < len(rv) else N
            b = f if f < lim else N
            if a == N and b == N:
                break
            if a < b:
                out.append(a)
                i += 1
            else:
                out.append(b)
                f += 1
        return out

    def travel(x0, y0, x1, y1):
        return (abs(x0 - x1) + abs(y0 - y1)) / SPEED

    def assign(r, o, t):
        status[o] = ASSIGNED
        e = ep[o] if ep[o] < N_EPISODES else ep[o] % N_EPISODES
        d = travel(rx[r], ry[r], px[o], py[o]) + svc[o][e] + travel(px[o], py[o], dsx[o], 0.0)
        cur[r] = o
        st[r] = BUSY
        tend[r] = t + d
        ver[r] += 1
        push(t + d, _END, r, ver[r])
        # a robot leaving its spot is no longer in a dead zone: reconnect if possible
        if not conn[r] and reach(r):
            set_conn(r, t)

    def release(r):
        L = lease[r]
        lease[r] = None
        if L:
            for o in L:
                if status[o] != LEASED:
                    raise SimError("lease holds a non-leased order")
                restore(o)

    def set_conn(r, t):
        conn[r] = True
        release(r)

    def exp_dur(x, y, o):
        return travel(x, y, px[o], py[o]) + mm[o] * E_PICK_S + ITEM_GAP_S * (mm[o] - 1) + UNLOAD_S \
            + travel(px[o], py[o], dsx[o], 0.0)

    def snapshot(t, lose):
        """Fix the queues of robots that just became unreachable (C1/C3): the first Q orders the same
        first-come rule would give each of them, projected with expected durations."""
        for r in lose:
            lease[r] = deque()
        if Q == 0 or not lose:
            return
        loses = set(lose)
        parts = [r for r in range(nr) if st[r] in (IDLE, BUSY) and (conn[r] or r in loses)
                 and (lease[r] is None or r in loses)]
        W = first_waiting(Q * len(parts))
        if not W:
            return
        h = []
        loc = {}
        for r in parts:
            if st[r] == IDLE:
                h.append((t, r))
                loc[r] = (rx[r], ry[r])
            else:
                h.append((tend[r], r))
                loc[r] = (dsx[cur[r]], 0.0)
        heapq.heapify(h)
        cnt = {r: 0 for r in parts}
        for o in W:
            if not h:
                break
            f0, r0 = heapq.heappop(h)
            ties = [(f0, r0)]
            while h and h[0][0] <= f0 + 1e-9:
                ties.append(heapq.heappop(h))
            if len(ties) > 1:
                best = min(ties, key=lambda fr: (travel(loc[fr[1]][0], loc[fr[1]][1], px[o], py[o]), fr[1]))
                for fr in ties:
                    if fr is not best:
                        heapq.heappush(h, fr)
                f0, r0 = best
            if r0 in loses:
                lease[r0].append(o)
                status[o] = LEASED
                if o < fp[0]:
                    pass  # stays in ret as a stale entry; skipped by status
            cnt[r0] += 1
            f1 = f0 + exp_dur(loc[r0][0], loc[r0][1], o)
            loc[r0] = (dsx[o], 0.0)
            if cnt[r0] < Q:
                heapq.heappush(h, (f1, r0))

    def dispatch_all(t):
        while True:
            idle = [r for r in range(nr) if st[r] == IDLE and conn[r]]
            if not idle:
                return
            o = oldest()
            if o >= N:
                return
            if len(idle) == 1:
                r = idle[0]
            else:
                r = min(idle, key=lambda q: (travel(rx[q], ry[q], px[o], py[o]), q))
            take(o)
            assign(r, o, t)

    def offline_next(r, t):
        """Robot r is idle and unreachable: take its next preloaded order, else wait."""
        L = lease[r]
        if L:
            o = L.popleft()
            assign(r, o, t)

    def gain_loss(t):
        """Re-evaluate every live robot after a global connectivity change."""
        lost = []
        for r in range(nr):
            if st[r] not in (IDLE, BUSY):
                continue
            now = reach(r)
            if now and not conn[r]:
                set_conn(r, t)
            elif not now and conn[r]:
                conn[r] = False
                lost.append(r)
        if lost:
            snapshot(t, lost)
            for r in lost:
                if st[r] == IDLE:
                    offline_next(r, t)
        dispatch_all(t)

    def handle_detect(r, t):
        if r in pend_det:
            pend_det.discard(r)
        known[r] = True
        n_known_down[0] += 1
        if cur[r] >= 0:
            o = cur[r]
            cur[r] = -1
            ep[o] += 1
            restarts[0] += 1
            restore(o)
        release(r)
        lease[r] = deque()
        if pol.spare:
            s = nr - 1
            spare_retire[0] = False
            if st[s] == INACTIVE:
                st[s] = IDLE
                rx[s], ry[s] = SPARE_XY
                conn[s] = reach(s)
                lease[s] = None if conn[s] else deque()
        dispatch_all(t)

    def spare_check(t):
        s = nr - 1
        if pol.spare and spare_retire[0] and st[s] == IDLE:
            release(s)
            lease[s] = None
            st[s] = INACTIVE
            conn[s] = True
            spare_retire[0] = False

    # ---- start
    if od.full_load:
        for o in range(N):
            status[o] = WAITING
        na[0] = N
    dispatch_all(0.0)

    INF = float("inf")
    while True:
        t_ev = heap[0][0] if heap else INF
        t_ar = rel[na[0]] if na[0] < N else INF
        t = t_ev if t_ev < t_ar else t_ar
        if t > T_SHIFT:
            break
        if t_ar <= t_ev:
            o = na[0]
            na[0] += 1
            status[o] = WAITING
            dispatch_all(t)
            continue
        _, _, kind, a, b = heapq.heappop(heap)
        if kind == _END:
            r = a
            if b != ver[r] or st[r] != BUSY:
                continue
            o = cur[r]
            if status[o] != ASSIGNED:
                raise SimError("delivering an order that is not assigned")
            status[o] = DELIVERED
            deliv[o] = t
            e = ep[o] if ep[o] < N_EPISODES else ep[o] % N_EPISODES
            items[0] += okk[o][e]
            ndel[0] += 1
            cur[r] = -1
            rx[r], ry[r] = dsx[o], 0.0
            st[r] = IDLE
            if pol.spare and r == nr - 1 and spare_retire[0]:
                spare_check(t)
                dispatch_all(t)
                continue
            now = reach(r)
            if now:
                if not conn[r]:
                    set_conn(r, t)
                dispatch_all(t)
            else:
                if conn[r]:
                    conn[r] = False
                    snapshot(t, [r])
                offline_next(r, t)
        elif kind == _BREAK:
            r = a
            if st[r] == DOWN:
                raise SimError("overlapping breakdowns of one robot")
            if st[r] not in (IDLE, BUSY):
                raise SimError("breakdown of a robot that is not working")
            if st[r] == BUSY:
                ver[r] += 1  # cancel the pending task end
            tbreak[r] = t
            if conn[r]:
                # the robot can no longer acknowledge: its projected queue is locked until the failure is known
                conn[r] = False
                snapshot(t, [r])
            elif lease[r] is None:
                lease[r] = deque()
            st[r] = DOWN
            push(t + DETECT_S, _DETECT, r, ver[r])
        elif kind == _DETECT:
            r = a
            if st[r] != DOWN or b != ver[r] or known[r]:
                continue
            if coord_up():
                handle_detect(r, t)
            else:
                pend_det.add(r)
        elif kind == _REPAIR:
            r = a
            if st[r] != DOWN:
                raise SimError("repair of a robot that is not down")
            pend_det.discard(r)
            if not known[r]:
                # repaired before the failure was known: resume
                ver[r] += 1
                if cur[r] >= 0:
                    st[r] = BUSY
                    tend[r] = t + (tend[r] - tbreak[r])
                    push(tend[r], _END, r, ver[r])
                else:
                    st[r] = IDLE
                if reach(r):
                    set_conn(r, t)
                else:
                    if lease[r] is None:
                        lease[r] = deque()
                    if st[r] == IDLE:
                        offline_next(r, t)
                dispatch_all(t)
            else:
                known[r] = False
                n_known_down[0] -= 1
                ver[r] += 1
                st[r] = IDLE
                lease[r] = None
                conn[r] = reach(r)
                if not conn[r]:
                    lease[r] = deque()
                if pol.spare and n_known_down[0] == 0:
                    spare_retire[0] = True
                    spare_check(t)
                dispatch_all(t)
        elif kind == _CDOWN:
            ctrl_down[0] += 1
            k_id[0] += 1
            backup_on[0] = False
            if pol.backup is not None:
                push(t + pol.backup, _BACKUP, k_id[0])
            gain_loss(t)
        elif kind == _CUP:
            ctrl_down[0] -= 1
            if ctrl_down[0] == 0:
                backup_on[0] = False
                for r in sorted(pend_det):
                    if st[r] == DOWN and not known[r]:
                        handle_detect(r, t)
                pend_det.clear()
            gain_loss(t)
        elif kind == _BACKUP:
            if ctrl_down[0] > 0 and a == k_id[0]:
                backup_on[0] = True
                for r in sorted(pend_det):
                    if st[r] == DOWN and not known[r]:
                        handle_detect(r, t)
                pend_det.clear()
                gain_loss(t)
        elif kind == _ZDOWN:
            wz_down[a] += 1
            gain_loss(t)
        elif kind == _ZUP:
            wz_down[a] -= 1
            gain_loss(t)
        elif kind == _ADOWN:
            wa_down[0] += 1
            gain_loss(t)
        elif kind == _AUP:
            wa_down[0] -= 1
            gain_loss(t)

    res = Result(items=items[0], delivered=ndel[0], arrived=na[0], deliv_t=np.asarray(deliv), restarts=restarts[0])
    if od.full_load and oldest() >= N:
        raise SimError("full-load backlog ran out; draw more orders")
    if check:
        _check_invariants(status, cur, lease, ret, fp[0], na[0], ndel[0], nr, N)
    return res


def _check_invariants(status, cur, lease, ret, fp, na, ndel, nr, N):
    """No lost or duplicated orders: every arrived order is in exactly one place."""
    for o in range(na, N):
        if status[o] != NOT_ARRIVED:
            raise SimError("an order changed state before it arrived")
    ass = [cur[r] for r in range(nr) if cur[r] >= 0]
    if len(ass) != len(set(ass)):
        raise SimError("an order is held by two robots")
    leased = [o for r in range(nr) if lease[r] for o in lease[r]]
    if len(leased) != len(set(leased)) or set(leased) & set(ass):
        raise SimError("an order is queued twice")
    s_ass = {o for o in range(na) if status[o] == ASSIGNED}
    s_lea = {o for o in range(na) if status[o] == LEASED}
    if s_ass != set(ass):
        raise SimError("assigned orders do not match the robots' current orders")
    if s_lea != set(leased):
        raise SimError("leased orders do not match the robots' queues")
    retset = {o for o in ret if status[o] == WAITING}
    for o in range(na):
        s = status[o]
        if s == WAITING and o < fp and o not in retset:
            raise SimError(f"waiting order {o} is unreachable by the dispatcher (lost)")
    if sum(1 for o in range(na) if status[o] == DELIVERED) != ndel:
        raise SimError("delivered count mismatch (duplicate delivery?)")
    if any(status[o] == NOT_ARRIVED for o in range(na)):
        raise SimError("an arrived order has no state")
