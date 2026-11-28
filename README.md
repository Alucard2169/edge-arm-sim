# edge-arm-sim

Simulation for the M.Tech thesis on where a battery-powered mobile manipulator should run grasp detection before each pick: a light model on the robot's CPU, a heavy model on its GPU, or the heavy model on an edge server over Wi-Fi. The thesis as first proposed is "Rule-Based Adaptive Offloading for Energy- and Network-Aware Robotic Arm Manipulation at the Edge"; `HANDOVER.md` Section A discusses the title.

Start with `HANDOVER.md` and `PROGRESS.md`. The objective, research questions and statistical protocol are fixed in `docs/objective.md`; every model parameter and its source is in `docs/parameters.md`; the results are summarised in `docs/findings.md` and indexed in `results/README.md`.

## What is simulated

Two layers:

1. A PyBullet physics demo (`sim/world.py` ... `sim/grasp.py`, scripts `s1` to `s8`): a kinematic AGV with a UFactory xArm 6 and a parallel-jaw gripper picks objects from bin A and places them in bin B. It shows the control loop with an INFER state; it is not used for the evaluation.
2. A shift simulator (`sim/shift.py`), physics-free and vectorised, used for every result: 8 h shifts of pick attempts with retries, per-state energy accounting (base, arm motion, inference, radio, add-on GPU), a Wi-Fi uplink with 3GPP indoor-factory path loss, Gudmundson-correlated shadowing and an 802.11ac MCS table (`sim/radio.py`), and policies defined as data (`sim/policies.py`): the 81 two-bit rule tables, threshold variants, a pacing battery bit, a radio-map network bit, a modelled confidence cascade, and a Lagrangian oracle.

Two robot profiles (`sim/params.py`): "industrial" (MiR250-class base, xArm 6, Jetson Xavier NX) and "light" (Stretch 3-class robot with a Jetson AGX Orin add-on GPU that can sleep).

`scripts/s9_sweep.py` is the original per-cycle sweep with a 15 J battery. It is kept unchanged so `results/baseline-a1581a4/` stays reproducible; do not use it for results.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt      # or requirements.lock for exact versions
pip install matplotlib scipy         # figures and statistics for the P0/P2 scripts
pytest -q                            # 81 passed, 1 xfailed (legacy W27) at the time of writing
```

Tested with Python 3.13.18 on Linux (pybullet 3.2.7 built from source). `requirements.lock` holds the exact versions of the core packages. Optional YCB objects for the physics scene: `bash scripts/fetch_ycb.sh` (LGPL-2.1 models, about 150 MB, kept out of git).

## Reproducing the results

Each script writes a folder with CSVs, figures (PNG and PDF) and a `manifest.json` recording the commit, arguments and package versions. Run from the repository root.

```bash
python -m scripts.p02_energy_model  --out results/p0-2-<hash>            # energy model, closed form, regimes (~30 s)
python -m scripts.p03_channel       --out results/p0-3-<hash>            # channel model evidence (~10 s)
python -m scripts.p04_policy_search --out results/p0-4-<hash>            # all policies, tuning seeds (~20 min)
python -m scripts.p05_main_eval --p04 results/p0-4-<h> --p02 results/p0-2-<h> --out results/p0-5-<hash>
python -m scripts.p13_cascade   --p04 results/p0-4-<h> --out results/p1-3-<hash>
python -m scripts.p21_sensitivity --out results/p2-1-<hash>              # one-at-a-time sensitivity (~20 min)
python -m scripts.closed_form                                            # closed-form check (P2-2)
python -m scripts.write_parameter_table                                  # regenerate docs/parameters.md
```

Physics demos need a display; on a headless machine use `xvfb-run -a python -m scripts.s8_adaptive_grasp`.

## Layout

```
sim/        physics demo (world, arm, agv, robot, gripper, scene, grasp, multi_cycle)
            shift simulator (params, radio, policies, shift, experiment, plotting)
            legacy per-cycle models (battery, network, paths, decision, metrics, outcome)
scripts/    s1-s8 physics demos; s9 legacy sweep; p02-p21 evaluation pipeline; closed_form
tests/      pytest suite (pytest.ini limits collection to tests/)
docs/       objective, parameters, findings, literature and gap, P1-2 plan
results/    committed result folders with manifests; see results/README.md
```
