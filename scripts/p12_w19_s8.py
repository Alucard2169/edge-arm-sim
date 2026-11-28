"""P1-2 / W19: does the chosen perception path change physical delivery?

s8's phase-5 modules (demo battery 15 J at 50%, NetworkChannel seed 42,
Decision rule table, path stubs) drive the grasp FSM in the P1-2 cell
(sim/grasp_trial.py, camera 0.40 m). INFER picks the path, and that
path's network supplies the grasp (GraspCycle(grasp_planner=...)):
light-local -> GG-CNN2, heavy-local -> GR-ConvNet (centre crop),
offload -> GR-ConvNet on jpeg20 depth, as measured in
results/p1-2-final-ceffbec/.

Two hold modes on identical cycles:
- constraint: s8's weld on CLOSE (the behaviour W19 describes);
- friction: no weld; the object stays only if the fingers hold it.

Decisions: always-light, always-heavy, always-offload, and s8's rule.
Each run is 20 single-object cycles over the six YCB objects, placement
seeds 400-419 (fresh). The battery and the channel persist across a
run's cycles, as in s8. The path stubs are seeded (their configs' seed
field), so runs are reproducible; sim/paths.py itself is unchanged.

Usage:
    python -m scripts.p12_w19_s8 --out results/p1-2-w19-<hash>
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import io
import itertools
import os
from multiprocessing import Pool

import pandas as pd

from sim.experiment import wilson_ci
from sim.metrics import git_state, write_manifest
from scripts.p12_gripper_calibration import YCB_FIT

SEEDS = tuple(range(400, 420))
MODES = ("constraint", "friction")
DECISIONS = ("always-light", "always-heavy", "always-offload", "rule")
CAMERA_HEIGHT = 0.40
PATH_NETS = {"light-local": ("ggcnn2", None), "heavy-local": ("grconvnet", None), "offload": ("grconvnet", "jpeg20")}


def run(args) -> list[dict]:
    mode, dec_name = args
    import torch
    torch.set_num_threads(1)
    from sim.battery import Battery, BatteryConfig
    from sim.decision import AlwaysLocalHeavy, AlwaysLocalLight, AlwaysOffload, Decision
    from sim.grasp import GraspConfig, GraspCycle
    from sim.grasp_nets import load_ggcnn2, load_grconvnet
    from sim.grasp_trial import Trial, TrialConfig
    from sim.network import NetworkChannel, NetworkConfig
    from sim.paths import HeavyLocal, HeavyLocalConfig, LightLocal, LightLocalConfig, Offload, OffloadConfig

    nets = {"ggcnn2": load_ggcnn2(), "grconvnet": load_grconvnet()}
    battery = Battery(BatteryConfig(capacity_j=15.0, soc_initial=0.5, soc_low_threshold=0.30))
    network = NetworkChannel(NetworkConfig(seed=42))
    decision = {"always-light": AlwaysLocalLight, "always-heavy": AlwaysLocalHeavy,
                "always-offload": AlwaysOffload, "rule": Decision}[dec_name]()
    paths = {"light-local": LightLocal(LightLocalConfig(seed=1)), "heavy-local": HeavyLocal(HeavyLocalConfig(seed=2)),
             "offload": Offload(OffloadConfig(seed=3))}
    rows = []
    for i, seed in enumerate(SEEDS):
        obj = YCB_FIT[i % len(YCB_FIT)]
        info = {}
        with contextlib.redirect_stdout(io.StringIO()):
            t = Trial(obj, seed, TrialConfig(camera_height=CAMERA_HEIGHT))

            def planner(path_name):
                model, codec = PATH_NETS[path_name]
                g, inf = t.network_grasp(model, nets[model], t.sensed_depth(seed), codec,
                                         input_mode="crop" if model == "grconvnet" else "resize")
                info.update(inf)
                return g

            c = GraspCycle(t.world, t.robot, t.scene, GraspConfig(hold_mode=mode), battery=battery,
                           network=network, decision=decision, paths=paths, grasp_planner=planner)
            t.world.register_callback(rate_hz=30.0, fn=c.tick)
            c.start(t.object_id, cycle_index=i)
            t.world.run_for(t.cfg.timeout_s, should_stop=c.is_done)
            o = c.outcome()
            t.close()
        rows.append({"hold_mode": mode, "decision": dec_name, "cycle": i, "object": obj, "placement_seed": seed,
                     "path": o.path_name, "network": PATH_NETS[o.path_name][0] if o.path_name else "",
                     "compression": PATH_NETS[o.path_name][1] or "none" if o.path_name else "",
                     "stub_success": bool(o.path_result.success) if o.path_result else None,
                     "physically_delivered": bool(o.physically_delivered), "final_state": o.final_state,
                     "lifted": c.lifted, "soc_at_decision": o.battery_soc_at_decision,
                     "network_good": o.network_good, "quality": info.get("quality")})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    git0 = git_state()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)
    with Pool(len(MODES) * len(DECISIONS)) as pool:
        df = pd.DataFrame([r for rows in pool.map(run, list(itertools.product(MODES, DECISIONS))) for r in rows])
    cycles = f"{args.out}/cycles.csv"
    df.to_csv(cycles, index=False)
    rows = []
    for keys, g in list(df.groupby(["hold_mode", "decision"])) + list(df.groupby(["hold_mode", "path"])):
        n, k = len(g), int(g.physically_delivered.sum())
        lo, hi = wilson_ci(k, n)
        rows.append({"hold_mode": keys[0], "group": keys[1], "by": "decision" if keys[1] in DECISIONS else "path",
                     "cycles": n, "delivered": k, "rate": k / n, "wilson_low": lo, "wilson_high": hi,
                     "stub_successes": int(g.stub_success.sum())})
    summ = pd.DataFrame(rows)
    summary = f"{args.out}/summary.csv"
    summ.to_csv(summary, index=False)
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=[cycles, summary],
                   git_at_start=git0, extra={"seeds": SEEDS, "objects": YCB_FIT, "camera_height": CAMERA_HEIGHT,
                                             "path_networks": PATH_NETS,
                                             "battery": "BatteryConfig(capacity_j=15, soc_initial=0.5, soc_low_threshold=0.30) as s8",
                                             "network": "NetworkConfig(seed=42) as s8",
                                             "path_stub_seeds": {"light-local": 1, "heavy-local": 2, "offload": 3}})
    print(summ.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
