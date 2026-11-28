"""Closed-form expected values for stationary local policies (P2-2, W1, W4).

For a constant local path with success probability p, mean latency L,
at most K attempts per item:

    deliveries per item   D = 1 - (1-p)^K
    attempts per item     A = (1 - (1-p)^K) / p
    energy per attempt    e = P_bg (L + m) + P_move m + P_inc L + P_gpu (L + m)
    energy per item       A e + (P_bg + P_gpu) travel
    energy per delivered  (A e + (P_bg + P_gpu) travel) / D
    time per item         A (L + m) + travel

with m the motion time. P_gpu is the add-on GPU's idle power if the
path keeps it awake (heavy-local on a gating profile), its sleep power
otherwise. Offload depends on the channel distribution and is checked
by simulation only.

The break-even arm-motion power between light-local and heavy-local
(W4) is the P_move at which their energy per delivered item is equal;
energy per delivered is linear in P_move, so it has a closed form.

Usage:
    python -m scripts.closed_form            # prints both profiles
"""

from __future__ import annotations

from sim.shift import Scenario, make_scenario


def _terms(scn: Scenario, path: str):
    pr, ob, tk = scn.profile, scn.objects, scn.task
    K = int(tk.max_attempts.value)
    m, trv = tk.motion_s.value, tk.travel_s.value
    if path == "L":
        p, L, inc = ob.p_light.value, pr.lat_light_s.value, pr.p_light_inc_w.value
    elif path == "H":
        p, L, inc = ob.p_heavy.value, pr.lat_heavy_s.value, pr.p_heavy_inc_w.value
    else:
        raise ValueError("closed form covers local paths only")
    gpu = 0.0
    if pr.gpu_gating.value:
        gpu = pr.p_gpu_idle_w.value if path == "H" else pr.p_gpu_sleep_w.value
    P_bg = pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value
    D = 1.0 - (1.0 - p) ** K
    A = D / p
    return dict(p=p, L=L, inc=inc, gpu=gpu, P_bg=P_bg, m=m, trv=trv, D=D, A=A)


def expected_constant_policy(scn: Scenario, path: str, p_move: float | None = None) -> dict:
    t = _terms(scn, path)
    P_mv = scn.profile.p_arm_move_w.value if p_move is None else p_move
    e_att = (t["P_bg"] + t["gpu"]) * (t["L"] + t["m"]) + P_mv * t["m"] + t["inc"] * t["L"]
    e_item = t["A"] * e_att + (t["P_bg"] + t["gpu"]) * t["trv"]
    t_item = t["A"] * (t["L"] + t["m"]) + t["trv"]
    return {
        "path": path, "p": t["p"], "attempts_per_item": t["A"], "deliveries_per_item": t["D"],
        "energy_per_attempt_j": e_att, "energy_per_item_j": e_item,
        "energy_per_delivered_j": e_item / t["D"], "time_per_item_s": t_item,
        "deliveries_per_hour": 3600.0 * t["D"] / t_item,
        "deliveries_per_kj": 1000.0 * t["D"] / e_item,
    }


def break_even_motion_power(scn: Scenario) -> float:
    """P_move at which light-local and heavy-local cost the same per delivered item."""
    a0 = expected_constant_policy(scn, "L", 0.0)["energy_per_delivered_j"]
    a1 = expected_constant_policy(scn, "L", 1.0)["energy_per_delivered_j"] - a0
    b0 = expected_constant_policy(scn, "H", 0.0)["energy_per_delivered_j"]
    b1 = expected_constant_policy(scn, "H", 1.0)["energy_per_delivered_j"] - b0
    if abs(a1 - b1) < 1e-12:
        return float("nan")
    return (b0 - a0) / (a1 - b1)


def main() -> None:
    for prof in ("industrial", "light"):
        for obj in ("household", "adversarial"):
            scn = make_scenario(prof, "mid-ap", obj)
            print(f"{prof:10s} {obj:11s}", end="")
            for path in "LH":
                r = expected_constant_policy(scn, path)
                print(f"  {path}: {r['energy_per_delivered_j']:8.1f} J/item {r['deliveries_per_hour']:6.1f}/h", end="")
            print(f"  break-even P_move = {break_even_motion_power(scn):8.2f} W")


if __name__ == "__main__":
    main()
