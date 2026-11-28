# HANDOVER: edge-arm-sim / M.Tech thesis

Prepared: 2026-11-28. Updated: 2026-11-28 (session 2: repository cloned, P0-0 done). Project owner: Deepanshu (M.Tech CSE, NIT Silchar, roll no. 2522203; supervisor Shri Umakanta Majhi). Defence planned for May 2027.

Read this file first, then `PROGRESS.md`. This document transfers the research and the code. It records what was verified, what was only claimed, and what remains unknown. Where the repository you are looking at contradicts this file, trust the repository and correct this file.

## 0. How this handover was produced, and its blind spots

The previous conversation could not clone the repository or run any code. It read the copy of `Alucard2169/edge-arm-sim` (branch `main`) synced into a claude.ai Project, through text search over its files. It also read the compiled presentation PDF (`Deepanshu_2522203__Mtech_1stPresentation_-1.pdf`, 22 slides) and the Beamer `.tex` source the owner pasted into the chat.

Verified by reading code: every file path, class name, default value and formula quoted below, unless marked otherwise.

Settled in session 2 (2026-11-28), which cloned the public repository and ran the code:

- Git: branch `main`, remote `origin` = https://github.com/Alucard2169/edge-arm-sim, HEAD on GitHub was `5ac0ea1`. This describes the GitHub copy only; the owner's local clone may hold uncommitted work.
- `configs/` holds only `.gitkeep`. No YAML files exist.
- `tests/` held only `__init__.py`. Session 2 added the tests (P0-0).
- `sim/assets/simple_gripper.urdf` exists, and the s8 demo loads it.
- `scripts/debug_arm_hold.py` exists and was not listed in this file.
- `sim/grasp.py` imports `CycleOutcome` from `sim.outcome`, so `import sim.multi_cycle` works (W21 closed).
- Python 3.13.18 on Linux works. pybullet 3.2.7 builds from source; exact versions are in `requirements.lock`.
- The sweep runs: 1,920 runs (30 seeds) take 0.7 s, not the 30 to 60 s the `s9_sweep.py` docstring estimates. Baseline output is in `results/baseline-a1581a4/`.

Still not verified:

- The contents of `scripts/s2_ik_check.py`, `scripts/s3_agv_patrol.py` and `scripts/s4_mounted.py`.
- Whether the owner has a local `data/sweep_results.csv` and which command made it.
- Whether the presentation source, `logo.png` and the SimpleDarkBlue Beamer theme files exist anywhere in git. They are not in the GitHub repository.
- Hardware availability.

The handover request mentions `audit_exploratory` and `audit_report`. No files with those names exist in the synced copy. The audit findings below come from two sources: a critical review written in the previous conversation, and a code audit done for this handover. The review is a claude.ai Doc titled "Critical review: Rule-Based Adaptive Offloading (M.Tech Sem 3)" (https://claude.ai/artifact/Mw73rwcNpGBqs8MCcR2DBn). If audit files with those names exist somewhere else, merge their findings into Section C.

Two statements in that review were later found to be wrong and have been corrected there. First, the review said the sweep uses the 360 kJ default battery; `scripts/s9_sweep.py` actually uses 15 J. Second, it said the PyBullet scene contains YCB objects; `sim/scene.py` spawns five primitive shapes, and YCB is a TODO.

Number labels used in this file:

- [code] means a default or constant read from source.
- [calc] means arithmetic on [code] values, not program output.
- [cited] means a figure from a paper.
- [observed] means real program output, with the file it came from. The first observed results are in `results/baseline-a1581a4/`.

---

## Status after session 2 (2026-11-28)

Session 2 cloned the public repository, ran the code and worked through the whole roadmap. Status per task and weakness is in `PROGRESS.md`. The commits are in a git bundle; nothing was pushed (read-only access).

- Done and validated: P0-0 to P0-3, P0-5, P1-0, P1-1, P1-4, P2-1, P2-2, P3-1, P3-2. P0-4 is implemented, but its oracle criterion is not met: the Lagrangian oracle is a reference, not a bound.
- Blocked: P1-2 (no PyTorch in the session environment; plan in `docs/p1-2_grasp_measurement_plan.md`), P2-3 (no hardware). P1-3 is modelled with an assumed AUC. P2-4 is deferred.
- Main finding (`docs/findings.md`): inference is at most 0.12% of energy per item on both robot classes. A battery bit adds nothing on the industrial robot, and at most about 1.6% on the light robot, in a narrow band of energy budgets; that gain is not significant after Holm correction. The thesis rule HHLO is near-best on the industrial robot and up to 8% worse on the light robot. A live link reading adds nothing over a radio map. The reframing decision (Section B, open decision 2) is now due; `docs/findings.md` ends with a proposal.
- New code paths: the evaluation uses `sim/params.py`, `sim/radio.py`, `sim/policies.py`, `sim/shift.py`, `sim/experiment.py` and `scripts/p02_*` to `scripts/p32_*`. `scripts/s9_sweep.py` and `sim/battery.py`, `sim/network.py`, `sim/paths.py`, `sim/decision.py` are legacy, kept for the baseline.
- Sections A to F below describe the state at handover and are kept for history. Where they conflict with this section or with `PROGRESS.md`, those win.

## A. Research overview

### Title

Current title, on the slides and in the README: "Rule-Based Adaptive Offloading for Energy- and Network-Aware Robotic Arm Manipulation at the Edge". Only the placement of grasp detection adapts, so the title overstates the scope (W13). Suggested: "Battery- and Network-Aware Placement of Grasp Detection for Mobile Manipulators".

### Domain and application

Computation offloading and edge computing for mobile robots. The application is warehouse bin picking: an AGV (mobile base) carrying a UFactory xArm 6 arm and a camera, with an edge GPU server reached over Wi-Fi.

### Real-world problem

Before every pick, the robot runs a grasp-detection CNN on a camera image to get a grasp point and gripper width. It can run that model in three places:

1. Heavy-local: a large CNN on the robot's onboard GPU.
2. Light-local: a small CNN (GG-CNN, Morrison et al. 2020) on the robot's CPU.
3. Offload: send the image over Wi-Fi to a large CNN on an edge server.

Battery charge falls during a shift, and Wi-Fi quality varies along the aisles. Each fixed choice fails somewhere. Onboard GPU use drains the battery, the small model fails more grasps, and offloading over a weak link stalls the arm.

### Motivation

The robot should switch placement per pick, using a rule that people can inspect.

### Research gap

As claimed on the slides: no existing work lets a mobile, battery-powered robot choose where to run its vision before every pick, using remaining battery and network state together, with a simple, explainable rule.

That claim is too strong. Mao, Zhang and Letaief (IEEE JSAC 34(12), 2016) already used battery energy level in online, training-free offloading. Pohland et al. (arXiv:2603.18284, 2026) measured onboard, edge and cloud inference for mobile manipulation. A narrower gap can be defended (W9): battery-aware offloading exists for phones and energy-harvesting IoT devices, and robot offloading work either ignores battery or learns opaque policies. This thesis tests whether a per-pick placement rule that uses state of charge changes energy per delivered item on a mobile manipulator, under measured power profiles.

### Objectives (from the slides)

1. Simulate: an AGV-mounted arm bin-picking with a draining battery and a changing Wi-Fi link.
2. Design: a rule-based framework that picks heavy-local, light-local or offload before every grasp, from battery and network state only.
3. Evaluate: compare against always-heavy, always-light and always-offload on battery life, response time and pick success.

### Proposed method

Per pick: sense (image, battery state of charge, link quality); classify battery as High or Low against a threshold, and network as Good or Bad against a threshold; look up a 2x2 rule table; run the chosen path; act.

Rule table [code] (`sim/decision.py::_default_rule_table`, keys are `(battery_low, network_good)`):

| Battery | Network | Path |
| --- | --- | --- |
| High | Good | heavy-local |
| High | Bad | heavy-local |
| Low | Good | offload |
| Low | Bad | light-local |

Thresholds: battery Low below 30% [code] (`BatteryConfig.soc_low_threshold`); the slides say 25%. Network Good at or above 2 Mbps [code] (`NetworkConfig.good_threshold_bps`).

### Objective (decided 2026-11-28, `docs/objective.md`)

Maximise items delivered per 8 h shift, subject to a 95th-percentile perception latency of at most 1.0 s (13 s cycle time at the current 12 s motion time). Items per charge, the handover's first proposal, is a secondary metric only: Proposition 1 in `docs/objective.md` shows that under items per charge the best table never uses the battery bit, and `results/check-soc-independence-3b22bff/` confirms this numerically for all 81 tables. Proposition 2 shows a battery bit can only help when both time and energy are binding (the "marginal" regime). RQ1 to RQ3, hypotheses with falsification criteria, the oracles O1 to O3 and the statistical protocol are in that file.

### Expected contribution (as claimed)

An interpretable, training-free per-pick placement rule for battery-powered mobile manipulators that beats fixed strategies. No experiment has shown this yet.

### Target scenario

One robot, one access point and one edge server, in a warehouse. The arm stays parked at the bin while the image is processed.

### Important assumptions in the current code

- Only inference draws from the battery. Arm motion, driving, sensors and idle GPU power are not charged.
- Grasp success is a fixed Bernoulli probability per path: light 0.85, heavy 0.95, offload 0.95.
- Channel shadowing is independent and identically distributed on every call, with no spatial or temporal correlation.
- The AGV and arm are kinematic: poses are set directly, with no dynamics. Grasped objects are held by a fixed constraint.
- The evaluation sweep runs without physics.

---

## B. Current research status

### Proposed, implemented, verified

| Component | Proposed (slides/README) | Implemented (code exists) | Verified by experiment |
| --- | --- | --- | --- |
| PyBullet world with a tick scheduler | yes | yes, `sim/world.py` | no recorded output |
| xArm 6 with IK and kinematic control | yes | yes, `sim/arm.py` | no recorded output |
| Kinematic AGV patrolling waypoints | yes | yes, `sim/agv.py`, `sim/robot.py` | no recorded output |
| Parallel-jaw gripper | yes | yes, `sim/gripper.py` (+ URDF, not verified) | no recorded output |
| Bins and objects | "YCB objects" (README) | 5 primitive shapes, `sim/scene.py`; YCB is a TODO | no |
| Pick-and-place FSM with INFER state | yes | yes, `sim/grasp.py::GraspCycle` | no recorded output |
| Multi-cycle runner | yes | yes, `sim/multi_cycle.py` | no |
| Battery model | yes | drain-only energy counter, `sim/battery.py` | no |
| Wi-Fi channel model | yes | path loss + i.i.d. log-normal shadowing + Shannon rate, `sim/network.py` | no |
| Three execution paths | yes | stubs returning sampled latency/energy/success, `sim/paths.py` | no |
| Rule table + 3 fixed baselines | yes | yes, `sim/decision.py` | `scripts/debug_decision.py` prints a check; not a test |
| Physics-free sweep | yes | yes, `scripts/s9_sweep.py` | runs; baseline in `results/baseline-a1581a4/` (describes the model, not evidence for the rule) |
| Sweep analysis | yes | yes, `scripts/analyze_sweep.py` (7 sections) | runs; output in `results/baseline-a1581a4/` |
| Physics demo with D(t) | yes | yes, `scripts/s8_adaptive_grasp.py` | runs headless under Xvfb, 5/5 delivered, `results/baseline-a1581a4/s8_adaptive_grasp_log.txt` |
| Oracle policy | yes (slide 16) | no | no |
| 6 robot profiles, 6 environments | yes (slide 16) | no | no |
| 7 policies (slide lists 5) | yes | 4 variants | no |
| 1,000 paired seeds, 252,000 runs | yes (slides 16, 17) | `--seeds` default 1 | no |
| Retry after a failed grasp | yes (slide 16) | no | no |
| "Picks per battery charge" | yes | partly (cycles completed, section 2) | no |
| "Path switches per hour" | yes | no | no |
| Real grasp CNNs | implied | no; docstring in `sim/paths.py` plans this for "phase 6" | no |
| Containerised models with tc/netem shaping | planned (phase 6) | no | no |
| Unit tests | README lists `tests/` | 56 characterisation tests + 1 strict xfail (W27), added in P0-0 | `pytest -q` passes |

### Decisions already made (in code or slides)

- Kinematic arm, AGV and gripper, with the rationale in the `sim/arm.py`, `sim/agv.py` and `sim/gripper.py` docstrings: the research question is about placement decisions, not joint dynamics.
- The evaluation sweep runs without physics (`scripts/s9_sweep.py` docstring: headless PyBullet saturated the CPU).
- In the sweep, "delivered" equals the path's sampled success.
- Paired seeding across variants (`_stable_seed` in `s9_sweep.py`). Pairing breaks after the first offload; see W27.
- Normal-approximation 95% confidence intervals across seeds (`analyze_sweep.py::ci95`).
- The rule-table cells and both thresholds listed in Section A.
- A 15 J battery in the sweep and in the s8 demo.

### Decisions still open

1. Decided 2026-11-28: the objective and oracle definitions are in `docs/objective.md`. Oracle implementation is P0-4.
2. Whether the thesis keeps the per-pick framing or moves to GPU power management or the accuracy-versus-stall trade-off. That choice depends on the result of P0-2 (W1). `docs/objective.md` Section 3 makes the test concrete: any battery effect is bounded by the gap in items per shift between the throughput-best and energy-best policies, which P0-2 must compute first.
3. Which battery threshold is canonical (25% or 30%).
4. Which heavy grasp model to use. GR-ConvNet (Kumra et al., IROS 2020) is a candidate; check the reference.
5. The channel model: correlated shadowing parameters, an 802.11 rate table or traces.
6. Whether any hardware is available (a Jetson for power measurement).
7. The final thesis title.

---

## C. Weaknesses and audit findings

W1 to W14 come from the critical review. W15 to W27 come from the code audit done for this handover. W28 was found in session 2 by running the code. Priorities match the roadmap in Section 1: P0 is research validity, P1 is methodology, P2 is validation, P3 is quality and presentation.

### W1. The battery mechanism is not modelled

| Field | Value |
| --- | --- |
| Description | Only active-inference energy is charged: heavy 0.40 s x 5 W = 2 J, light 0.08 s x 0.4 W = 0.032 J, offload 0.1 W x upload time [code]. Nothing is charged for idle GPU, sensors, arm or base. Against the 360 kJ default battery, heavy-only needs about 126,000 picks (about 430 h at 12.4 s per cycle) to reach Low [calc]. The sweep instead uses `capacity_j=15.0`, 24,000 times smaller [code], so one heavy pick uses 13% of the charge [calc]. |
| Why it matters | The thesis says battery is "the main factor". At realistic scale, inference cannot change battery state within a shift. At the sweep's scale, the battery dynamics are an artefact. |
| Evidence | `sim/paths.py`, `sim/battery.py`, `scripts/s9_sweep.py::run_one` (`BatteryConfig(capacity_j=15.0, ...)`), the `scripts/s8_adaptive_grasp.py` comment about "milli-joules". |
| Correction | Add a power-state model: baseline (sensors and compute), GPU awake but idle, GPU inferring, radio active, arm power, drive power. Use measured or cited watts. Charge energy over time for each state and run full 8 h shifts with a realistic capacity. Remove the 15 J scaling. |
| Priority | P0 |
| Dependencies | W5 (the objective decides which metric to report) |
| Completion criteria | A per-pick energy breakdown by component exists for each path, every wattage has a source, a full-shift run with realistic capacity completes, and the 15 J battery is gone from the sweep. |

### W2. The High/Good cell picks a dominated action

| Field | Value |
| --- | --- |
| Description | At a link of 2 Mbps, offload takes 0.03 + 0.20 + 0.01 = 0.24 s, uses 0.02 J and succeeds 95% of the time. Heavy-local takes 0.40 s, uses 2 J and also succeeds 95% of the time [calc]. Offload is also faster than heavy-local for any rate above about 1.1 Mbps [calc]. The docstring's reason for heavy-local ("avoid tx energy cost") is wrong by a factor of 100. |
| Why it matters | The model contradicts the rule. An examiner can show this with a calculator. |
| Evidence | `sim/decision.py` docstring and `_default_rule_table`; `sim/paths.py` defaults. |
| Correction | Let the exhaustive policy search (W5) decide the cell. Either model the cost that would justify heavy-local (edge queueing, outage risk) or change the cell. |
| Priority | P0 |
| Dependencies | W1, W3, W5 |
| Completion criteria | The cell's action is backed by the 81-policy result under the revised model, and the rationale in the docstring and on the slides matches that result. |

### W3. The network reading carries no information about the upload

| Field | Value |
| --- | --- |
| Description | `NetworkChannel` draws a fresh, independent shadowing sample on every call. The policy samples C(t), then `Offload.execute()` calls `network.sample()` again. The sweep fixes the AGV at `DECISION_AGV_XY = (1.0, 0.0)`. So the upload rate is independent of the reading that triggered the offload. No hysteresis is applied. |
| Why it matters | Network awareness is half the title. As built, the network bit tells the policy only which base-station distance the run has, which it could know from position alone. [observed] in `results/baseline-a1581a4/seeds30_offload_rates.txt`: at a fixed distance the decision-time and upload rates are uncorrelated (abs r <= 0.17). At base station (0,10), rule-based offloads after a median decision-time reading of 3.5 Mbps, and its uploads then run at a median 0.39 Mbps, with 90% below 2 Mbps. At (0,5), 29.8% of rule-based uploads run below 2 Mbps, against 29.4% for always-offload. |
| Evidence | `sim/network.py::channel_gain`, `sim/paths.py::Offload.execute`, `scripts/s9_sweep.py` (`DECISION_AGV_XY`). |
| Correction | Add spatially correlated shadowing (for example the Gudmundson exponential model; check the reference) and temporal correlation. Move the AGV along a route. Pass the decision-time sample to the upload, or model estimation delay explicitly. Add hysteresis or a moving average. |
| Priority | P0 |
| Dependencies | none (W27 is related) |
| Completion criteria | A test shows the decision-time and upload-time rates are correlated as configured. The misprediction rate is reported. Switches per hour are reported with and without hysteresis. |

### W4. Light-local uses more energy per delivered item, and retries are missing

| Field | Value |
| --- | --- |
| Description | With a 12 s motion cycle (`FIXED_MOTION_TIME_S`) at motion power P, energy per delivered item is (2 + 12P)/0.95 for heavy and (0.032 + 12P)/0.85 for light. The two are equal at P of about 1.4 W [calc], and real motion power is far above that. The sweep has no retries (`physically_delivered=result.success`), although slide 16 says "Retry if the grasp fails". |
| Why it matters | The Low/Bad cell may work against the thesis's own goal. |
| Evidence | `scripts/s9_sweep.py::simulate_cycle`. |
| Correction | Implement retries. Charge motion energy per attempt. Make energy per delivered item the main metric. |
| Priority | P0 |
| Dependencies | W1 |
| Completion criteria | The sweep logs attempts per item, and the break-even motion power is computed by the simulator and matches the closed-form value. |

### W5. No objective, no oracle, no research questions (objective, RQs and oracle definitions done in P0-1; oracle implementation pending in P0-4)

| Field | Value |
| --- | --- |
| Description | Nothing states what the rule optimises. "Oracle (perfect info)" appears on slide 16 but is undefined and not implemented. |
| Why it matters | Without an objective, no claim about the rule can be tested. |
| Evidence | Slides 12 to 16; `sim/decision.py` has no oracle class. |
| Correction | Write the objective: maximise delivered items per charge, subject to a P95 cycle-time limit. Define two oracles: a clairvoyant one that knows each pick's realised rate, and the best stationary policy found by enumerating all 3^4 = 81 tables. Write RQ1 to RQ3. |
| Priority | P0 (first task after P0-0) |
| Dependencies | none |
| Completion criteria | `docs/objective.md` (or a thesis section) states the objective, constraints, oracle definitions and RQs. Both oracles are implemented and tested. |

### W6. The deck describes a sweep the code does not run

| Field | Value |
| --- | --- |
| Description | The slides say 6 robots x 6 environments x 7 policies x 1,000 seeds = 252,000 runs, and that the sweep has run. The code has 4 variants x 4 initial SoCs (1.0, 0.5, 0.35, 0.20) x 4 base-station positions ((0,2), (0,5), (0,10), (0,20)) x `--seeds` (default 1), with 10 cycles per run by default [code]. No results appear on any slide. |
| Why it matters | Credibility. An examiner who checks the code will find the mismatch. |
| Evidence | `scripts/s9_sweep.py::main`; slides 16 and 17. |
| Correction | Make the slides describe exactly what ran, with the commit hash, and add a results slide. |
| Priority | P0 (presentation honesty), done during P3-2 |
| Dependencies | P0-5 results |
| Completion criteria | Every number on the slides traces to a file in `results/` and a commit. |

### W7. Grasp success is assumed, not measured

| Field | Value |
| --- | --- |
| Description | 0.85 comes from a "conservative reading" of a TinyML survey about microcontrollers. 0.95 is "typical". Offload equals heavy regardless of compression. None of these depends on the object. |
| Why it matters | The success gap drives the whole trade-off. Pohland et al. report that compression cut accuracy by nearly 20% on some tasks [cited]. |
| Evidence | `sim/paths.py` config comments. |
| Correction | Add YCB meshes to the scene (W15). Run GG-CNN and a heavier model on rendered depth images. Measure success per object and at several JPEG quality levels. |
| Priority | P1 |
| Dependencies | W15 |
| Completion criteria | A measured success table, per model, object class and compression level, is stored in `results/` and loaded by `sim/paths.py` configs. |

### W8. Radio parameters are inconsistent

| Field | Value |
| --- | --- |
| Description | `g0 = 5e-8` means -73 dB at 1 m, against about -40 dB for free space at 2.4 GHz. The median rate at AGV (1,0) [calc]: about 40 Mbps with the base station at (0,2), 4.5 Mbps at (0,5), 0.44 Mbps at (0,10) and 0.04 Mbps at (0,20). The last means an upload of about 10 s. The 2 Mbps comment says "640x480 at ~30 Hz", but 400 kbit x 30 = 12 Mbps, and a pick needs one frame. `tx_power_w = 0.1` is the 20 dBm RF output, not electrical draw. The slide cites Rappaport; the code says its values come from an LDROA reproduction. |
| Why it matters | "Bad" occurs far more often than on a real indoor Wi-Fi link, which inflates the network's role. |
| Evidence | `sim/network.py::NetworkConfig`, `sim/paths.py::OffloadConfig`. |
| Correction | Derive R* = frame bits / (deadline - edge compute time - RTT). Use an 802.11 MCS rate table or traces, and calibrate against a published indoor measurement. Cite a measured radio power increment (RRTO, arXiv:2507.21739, reports 4.25 W communicating against 4.04 W standby [cited]). |
| Priority | P0 (part of P0-3) |
| Dependencies | W3 |
| Completion criteria | Each channel parameter has a source, and a rate-against-distance figure is compared with a reference. |

### W9. The research gap is overstated

| Field | Value |
| --- | --- |
| Description | Mao et al. 2016 and Pohland et al. 2026 are missing. The gap table's columns favour this work, and it ticks "Robot" for a simulation-only study. |
| Why it matters | One examiner who knows Mao et al. defeats the "no existing work" claim. |
| Evidence | Slides 5 to 10. |
| Correction | Narrow the gap statement (Section A). Add both papers. Add "Task success modelled" and "Real hardware" columns. |
| Priority | P1 |
| Dependencies | none |
| Completion criteria | The literature table and gap slide are revised, each new citation was checked against the source, and the gap sentence names what is new relative to Mao et al. and Pohland et al. |

### W10. The interpretability and "no training" arguments are weak

| Field | Value |
| --- | --- |
| Description | Rudin 2019 concerns high-stakes decisions. A learned policy over the same two bits is also a four-cell table. "No training" hides hand-set thresholds. |
| Why it matters | An examiner can turn the argument around. |
| Correction | Make the claim about the state space: two bits are enough. Quantify the gap to the clairvoyant oracle, to a continuous-threshold policy and to a depth-2 decision tree. |
| Priority | P1 |
| Dependencies | W5 |
| Completion criteria | A chart of policy class against the objective, with confidence intervals. |

### W11. The rule ignores model confidence

| Field | Value |
| --- | --- |
| Description | There is no confidence cascade: run light-local first and escalate when the grasp-quality score is low. |
| Correction | Add the cascade as a baseline, or as a third input bit. |
| Priority | P1 |
| Dependencies | W7 (needs a real model that outputs quality) |
| Completion criteria | The cascade is evaluated in the same sweep as the other policies. |

### W12. Some citations do not support their claims

| Field | Value |
| --- | --- |
| Description | DVFO is cited for "battery runs out mid-shift". The TinyML survey is the basis for a Cortex-A72 model and its 0.85 success rate. DVFO is credited in code for 400 ms grasp-network latency, which needs checking against the paper. "5 h to 2 h" on slide 12 has no source. |
| Correction | Replace each with a source that states the claim, or with a measurement. |
| Priority | P1 |
| Dependencies | none |
| Completion criteria | Every number on the slides and in code comments has a checked source or a measurement. |

### W13. The title and objectives overclaim

| Field | Value |
| --- | --- |
| Description | "Robotic Arm Manipulation" is in the title, but only perception placement adapts. Slide 16 says "robot moves", but the sweep fixes the AGV's position. Objective 1 cites PyBullet, but the evaluation is physics-free. |
| Correction | Retitle, and state plainly which parts use physics. |
| Priority | P3 |
| Dependencies | none |
| Completion criteria | The slides and README match what the code does. |

### W14. No sensitivity analysis or ablation

| Field | Value |
| --- | --- |
| Description | Nothing varies the thresholds, success gap, battery capacity, motion time, frame size or contention. `DecisionConfig(rule_table=...)` already supports flipping cells (`scripts/debug_decision.py` shows how). |
| Correction | One-at-a-time sweeps plus cell-flip ablations, with a tornado chart. |
| Priority | P2 |
| Dependencies | W1, W3, W5 |
| Completion criteria | A results file and figure exist showing which parameters change the policy ranking. |

### W15. The scene uses primitive shapes, not YCB objects

| Field | Value |
| --- | --- |
| Description | `sim/scene.py` spawns 5 primitives (2 boxes, 2 cylinders, 1 sphere) and leaves YCB meshes as a TODO. The README says "two bins + YCB objects". |
| Why it matters | Grasp success cannot be measured on meaningful objects, and the README is inaccurate. |
| Correction | Add YCB meshes through `_spawn_object`, keeping primitives as an option. |
| Priority | P1 |
| Dependencies | none |
| Completion criteria | `s5_scene.py` runs with YCB objects that settle in bin A, and the README is accurate. |

### W16. Dependencies are incomplete and unpinned

| Field | Value |
| --- | --- |
| Description | `requirements.txt` lists `pybullet>=3.2.5`, `numpy>=1.24`, `pyyaml>=6.0` and `pytest>=7.4`. `scripts/analyze_sweep.py` imports `pandas`, which is not listed. Nothing is pinned, and no Python version is stated. |
| Correction | Add pandas. Record exact versions in `requirements.lock` (from `pip freeze`) and state the Python version in the README. |
| Priority | P1 (done in P0-0, because nothing runs without it) |
| Dependencies | none |
| Completion criteria | A fresh virtual environment installs from the files and runs `analyze_sweep`. |

### W17. No automated tests

| Field | Value |
| --- | --- |
| Description | No test files were found. The `scripts/debug_*.py` scripts print results instead of asserting them. |
| Correction | Add pytest tests for the decision table validation, battery drain and threshold, path energy formulas, channel rate formula, and seed determinism. |
| Priority | P0 (P0-0, before any model change) |
| Dependencies | W16 |
| Completion criteria | `pytest` passes, and the tests fail if a default value covered by them changes. |

### W18. Results are not versioned

| Field | Value |
| --- | --- |
| Description | `data/` and `outputs/` are in `.gitignore`. There is no run manifest recording commit, arguments and time. |
| Correction | Write small summary results to `results/<run-id>/` with `manifest.json` (git hash, arguments, Python and package versions, start time) and commit them. Keep large raw CSVs out of git, or use Git LFS. |
| Priority | P3 (start it in P0-0) |
| Dependencies | none |
| Completion criteria | Every figure in the thesis and slides traces to a committed manifest. |

### W19. Predicted success never affects the physics

| Field | Value |
| --- | --- |
| Description | In `GraspCycle`, the path's success draw is logged, but the arm grasps the same way regardless. The object is held by a fixed constraint during CLOSE (`sim/arm.py` comment). `physically_delivered` comes from `object_in_bin_b()`. In the sweep, delivered equals the predicted success. |
| Why it matters | The physics demo (s8) cannot show an accuracy effect. |
| Correction | On a predicted failure, perturb the grasp pose or skip the constraint so the physical attempt fails, then retry. Or state plainly that physics is only a control-loop demonstration. |
| Priority | P1 |
| Dependencies | W4 |
| Completion criteria | In s8, the physical delivery rate depends on the path chosen, as configured. |

### W20. The README is out of date

| Field | Value |
| --- | --- |
| Description | It describes "Phase 4 scope" and lists the battery, network, decision and paths as out of scope, but they now exist. It documents only `s2_ik_check`. |
| Correction | Rewrite it after the P0 tasks, covering layout, setup, commands and results. |
| Priority | P3 |
| Dependencies | the P0 tasks |
| Completion criteria | A new user can run the sweep and analysis from the README alone. |

### W21. Possible import inconsistency for `CycleOutcome` (closed in session 2: not a bug)

`sim/grasp.py` line 49 imports `CycleOutcome` from `sim.outcome`, so the import in `sim/multi_cycle.py` resolves. `python -c "import sim.multi_cycle"` succeeds and `s8_adaptive_grasp` runs to completion. No code change was needed. The original entry follows.

| Field | Value |
| --- | --- |
| Description | `sim/multi_cycle.py` has `from sim.grasp import CycleOutcome, GraspCycle, GraspState`, but a comment in `sim/grasp.py` says `CycleOutcome` "now lives in sim.outcome". This works only if `grasp.py` imports it. |
| Correction | Run `python -c "import sim.multi_cycle"`. If it fails, import from `sim.outcome`. |
| Priority | P0 (checked in P0-0) |
| Dependencies | none |
| Completion criteria | The import succeeds and `s8_adaptive_grasp` starts. |

### W22. The rule table is duplicated

| Field | Value |
| --- | --- |
| Description | `scripts/analyze_sweep.py::EXPECTED_PATH` copies the table in `sim/decision.py`. The comment refers to a `configs/decision_default` that was not found. |
| Why it matters | The 81-policy work will break the adherence check silently. |
| Correction | Log the rule table used in each run (in the manifest), and check adherence against that. |
| Priority | P1 (before P0-5 lands, or as part of it) |
| Dependencies | W18 |
| Completion criteria | The adherence check works for any table. |

### W23. The analysis text states an expectation that holds for the wrong reason

Corrected in session 2. The original entry said the expectation "cannot" hold. It does hold in aggregate [observed]: rule-based averages 28.4 Mbps at decision time and 26.8 Mbps at upload on its offload cycles, against 15.5 and 15.2 Mbps for always-offload. The gap comes from where rule-based offloads: 77.6% of its picks offload when the base station is at (0,2), and 0.2% at (0,20). Within one distance there is no gap (W3). Section 7 therefore shows a distance-mix effect, and its printed interpretation ("it only picks offload when C(t) is good") credits the shadowing reading, which carries no information. `scripts/diag_offload_rates.py` prints the per-distance breakdown. The correction below still stands. The original description follows.

| Field | Value |
| --- | --- |
| Description | Section 7 of `analyze_sweep.py` prints "Rule-based should have HIGHER mean rate than always-offload". Under W3 it cannot, and it measures the decision-time sample, not the upload rate. |
| Correction | Log the decision-time rate and the upload rate separately, compare both, and remove the assertion text. |
| Priority | P0 (part of P0-3) |
| Dependencies | W3 |
| Completion criteria | Both rates are logged and the output's interpretation is correct. |

### W24. Presentation inconsistencies

| Field | Value |
| --- | --- |
| Description | The battery threshold is 25% on the slides and 30% in code. The delay ratings on slide 4 give heavy-local 1 dot, but the code makes it the slowest path (400 ms, against 80 ms for light and about 240 ms for offload at 2 Mbps [calc]). The block diagram says "grip force", but GG-CNN outputs quality, angle and width. "7 policies" is shown with 5 listed. The Timeline's "Today" marker is hard-coded near 21 October. The footer uses `\today`. The subtitle "M.Tech 3rd End-Semester" is missing "Semester". |
| Correction | Fix each in the `.tex` during P3-2. |
| Priority | P3 |
| Dependencies | W6 |
| Completion criteria | The compiled PDF is checked slide by slide against the code and results. |

### W25. The sweep does not model motion or movement

| Field | Value |
| --- | --- |
| Description | `FIXED_MOTION_TIME_S = 12.0` adds time only. The AGV position is fixed, so network variation comes only from moving the base station between runs. |
| Correction | Covered by W1 (motion energy) and W3 (route). |
| Priority | P0 (inside P0-2 and P0-3) |
| Completion criteria | As for W1 and W3. |

### W26. The sweep is too short to show battery dynamics

| Field | Value |
| --- | --- |
| Description | The default is 10 cycles per run (`--cycles 10`), only meaningful with the 15 J battery. |
| Correction | Run time-limited full shifts (8 h of simulated time) at realistic capacity. |
| Priority | P0 (inside P0-2) |
| Completion criteria | Runs end on the shift time limit or on battery depletion, not on a cycle cap. |

### W27. Seed pairing breaks after the first offload

| Field | Value |
| --- | --- |
| Description | `Offload.execute` draws from the shared `NetworkChannel` RNG a second time. Variants that offload use two network draws per offload cycle, and the others use one. From the first offload on, variants see different shadowing sequences, so the "paired" comparison stops being paired. Path success streams are paired per call, not per cycle (stated in the `s9_sweep.py` docstring). |
| Why it matters | Confidence intervals and paired comparisons are less valid than the docstring claims. |
| Correction | Precompute a per-cycle channel trace for each seed, shared by all variants, and draw per-cycle success values in advance for every path, so that every variant sees the same world each cycle. |
| Priority | P0 (inside P0-3) |
| Dependencies | W3 |
| Completion criteria | A test shows two variants see identical channel and success values on every cycle with the same seed. |

### W28. IK leaves the gripper tip 16 to 70 mm off target (found in session 2)

| Field | Value |
| --- | --- |
| Description | Every arm move in s8 logs a tip error between the IK target and the predicted tip: 30 moves, min 16 mm, median 48 mm, max 70 mm [observed]. The error is mostly a constant offset of about 40 to 45 mm in x and 55 mm in z (for example target (-1.5, 0, 0.33), tip (-1.455, 0.003, 0.276)), which suggests a tool-centre-point offset between the IK end-effector link and the gripper fingertips rather than solver failure. Not yet diagnosed. |
| Why it matters | Delivery is 5/5 only because the object is welded to the gripper by a fixed constraint during CLOSE. P1-2 removes that shortcut, and a 5 cm error will then fail real grasps for reasons unrelated to the perception path. |
| Evidence | `results/baseline-a1581a4/s8_adaptive_grasp_log.txt` (IK lines); `sim/arm.py` IK and the gripper attachment in `sim/gripper.py`. |
| Correction | Check which link `Arm` passes to `calculateInverseKinematics` and where the gripper URDF puts its fingertips. Add the tool offset to the IK target, or solve IK for a fingertip frame. |
| Priority | P1 (before P1-2) |
| Dependencies | none |
| Completion criteria | Median tip error under 5 mm across an s8 run, logged in `results/`. |

---

## D. Repository and architecture

### Layout (verified files unless marked)

```
edge-arm-sim/
  README.md              outdated (W20)
  requirements.txt       pybullet, numpy, pyyaml, pytest (pandas missing)
  .gitignore             ignores data/, outputs/, logs/, recordings/, *.mp4, *.log, venvs
  sim/
    world.py             World: PyBullet client, 240 Hz fixed step, rate-scheduled callbacks
    arm.py               Arm: xArm 6 from pybullet_data/xarm/xarm6_robot.urdf, IK, kinematic control
    gripper.py           Gripper: sim/assets/simple_gripper.urdf (exists), teleported to arm ee
    agv.py               AGV: kinematic box, waypoint patrol, cruise 0.5 m/s
    robot.py             Robot: AGV + mounted arm + gripper, one step_callback per tick
    scene.py             Scene: bin A (1.5,0), bin B (-1.5,0), 5 primitive objects, seed 42
    grasp.py             GraspCycle FSM (+ INFER state when phase-5 modules are passed)
    multi_cycle.py       MultiCycleGraspRunner: chains cycles, stops on empty bin / battery / max_cycles
    outcome.py           CycleOutcome dataclass (pybullet-free)
    metrics.py           CSV writer (fixed schema, 21 columns) + summarize()
    battery.py           Battery, BatteryConfig (360 kJ default, 30% Low)
    network.py           NetworkChannel, NetworkConfig (BS (0,5), g0 5e-8, gamma 3.5, sigma 6 dB, 20 MHz, 2 Mbps)
    paths.py             LightLocal / HeavyLocal / Offload stubs, PathResult
    decision.py          Decision (rule table), DecisionConfig, AlwaysLocalLight/Heavy, AlwaysOffload
  scripts/
    s1_world_check.py    GUI: world + 1 Hz heartbeat
    s1b_arm_check.py     GUI: arm holds home pose
    s2_ik_check.py       listed in README, not opened
    s3_agv_patrol.py     listed in README, not opened
    s4_mounted.py        listed in README, not opened
    s5_scene.py          GUI: bins, objects, gripper open/close
    s6_static_grasp.py   GUI: one pick-and-place with AGV teleport
    s7_patrol_grasp.py   GUI: one pick-and-place with AGV driving (phase 4 deliverable)
    s8_adaptive_grasp.py GUI: multi-cycle with D(t), 15 J battery at 50% SoC
    s9_sweep.py          headless: physics-free sweep -> data/sweep_results.csv
    analyze_sweep.py     reads the CSV, prints 7 analysis sections (needs pandas)
    debug_decision.py    prints rule table, config validation, history
    debug_paths.py       prints mean latency/energy/success per path, offload near/far
    debug_battery_network.py  prints rate along patrol path, battery drain over 100 fake cycles
    debug_arm_hold.py    not opened
    diag_offload_rates.py  decision-time vs upload rate per distance (session 2, W3/W23)
  configs/               only .gitkeep
  tests/                 test_decision, test_battery, test_network, test_paths, test_sweep (session 2)
  results/               committed run summaries + manifests; see results/README.md
  requirements.lock      pip freeze, Python 3.13.18, Linux
  data/                  output only, gitignored
```

The presentation source is not in the repository as far as search shows. The owner has `main.tex` (Beamer, `\usetheme{SimpleDarkBlue}`, TikZ diagrams) and `logo.png` locally. Commit them under `presentation/` (Section 5).

### Key classes and interfaces

- `World.register_callback(rate_hz, fn)` schedules `fn(sim_time_s)` on the 240 Hz physics step. `World.run(duration_s, should_stop)` needs `duration_s` when headless.
- `Decision.decide(cycle, battery_low, network_good) -> str` returns one of `"light-local" | "heavy-local" | "offload"`. `DecisionConfig.rule_table` must cover all 4 keys with legal path names. The baselines subclass `_FixedDecision`.
- `Path.execute(agv_xy, network) -> PathResult(path_name, latency_s, energy_j, success, compute_latency_s, tx_latency_s, data_rate_bps)`. Latency is drawn uniformly from base x (1 ± 0.20).
- `NetworkChannel.sample(agv_xy) -> (rate_bps, is_good)`, with rate = B log2(1 + P_tx G0 d^-gamma X / N).
- `Battery.consume(j)`, `.is_low()`, `.is_depleted()`, `.state_of_charge()`.
- `GraspCycle(world, robot, scene, cfg, battery, network, decision, paths)`. Without the last four it runs the phase-4 FSM with no INFER state.

### Architecture

```mermaid
flowchart LR
  subgraph Physics["Physics demo (PyBullet, GUI)"]
    W[World<br/>sim/world.py] --> R[Robot<br/>sim/robot.py]
    R --> AGV[AGV<br/>sim/agv.py]
    R --> ARM[Arm<br/>sim/arm.py]
    ARM --> GR[Gripper<br/>sim/gripper.py]
    W --> SC[Scene<br/>sim/scene.py]
    GC[GraspCycle FSM<br/>sim/grasp.py] --> R
    GC --> SC
    MC[MultiCycleGraspRunner<br/>sim/multi_cycle.py] --> GC
  end
  subgraph Policy["Decision layer (pure Python)"]
    BAT[Battery<br/>sim/battery.py]
    NET[NetworkChannel<br/>sim/network.py]
    DEC[Decision + baselines<br/>sim/decision.py]
    PATHS[LightLocal / HeavyLocal / Offload<br/>sim/paths.py]
  end
  GC -- INFER state --> BAT
  GC -- INFER state --> NET
  GC -- INFER state --> DEC
  GC -- INFER state --> PATHS
  PATHS -- Offload re-samples --> NET
  SW[s9_sweep.py<br/>physics-free] --> BAT
  SW --> NET
  SW --> DEC
  SW --> PATHS
  SW --> OUT[CycleOutcome<br/>sim/outcome.py]
  MC --> OUT
  OUT --> MET[metrics.py<br/>CSV writer]
  MET --> CSV[(data/sweep_results.csv)]
  CSV --> AN[analyze_sweep.py]
```

### Per-cycle flow in the sweep (`scripts/s9_sweep.py::simulate_cycle`)

```mermaid
flowchart TD
  A[Start cycle t] --> B{battery.is_depleted?}
  B -- yes --> Z[Stop run]
  B -- no --> C[battery_low = battery.is_low]
  C --> D[rate, network_good = network.sample at AGV 1,0]
  D --> E[path = decision.decide]
  E --> F[result = path.execute]
  F -- offload only --> F2[second network.sample for upload time]
  F --> G[battery.consume result.energy_j]
  F2 --> G
  G --> H[finished = started + 12 s + latency]
  H --> I[CycleOutcome: delivered = result.success, no retry]
  I --> J[Append CSV row]
  J --> K{more cycles left?}
  K -- yes --> A
  K -- no --> Z
```

### Physics FSM states (`sim/grasp.py::GraspState`)

IDLE, APPROACH, INFER (phase 5 only), DESCEND, CLOSE, LIFT, TRANSIT, APPROACH_DROP, DESCEND_DROP, OPEN, LIFT_AWAY, RETURN_HOME, DONE. Any state goes to FAILED on timeout (10 s, or 20 s for driving states, or latency + 10 s for INFER).

---

## E. Environment and reproduction

### Setup

```bash
git clone https://github.com/Alucard2169/edge-arm-sim.git   # or use your existing clone
cd edge-arm-sim
python3 --version            # 3.13.18 is tested; record yours if different
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements.lock   # exact versions (optional; pandas is now in requirements.txt)
```

Known environment issues:

- `pip install pybullet` builds from source when no wheel exists for your Python version and OS. That needs a C++ compiler and takes several minutes. If it fails, try Python 3.10, or conda-forge's `pybullet`.
- Scripts `s1` to `s8` open a GUI window (`WorldConfig(gui=True)`). On a headless server, use `xvfb-run -a python -m scripts.s8_adaptive_grasp`, or set `gui=False` and pass `duration_s` to `World.run`.
- Run everything from the repository root with `python -m scripts.<name>`, so that `sim` imports resolve.

### Commands

```bash
# Diagnostics (headless, print only)
python -m scripts.debug_decision
python -m scripts.debug_paths
python -m scripts.debug_battery_network

# Import check (W21)
python -c "import sim.multi_cycle; print('ok')"

# Physics demos (GUI)
python -m scripts.s1_world_check
python -m scripts.s7_patrol_grasp
python -m scripts.s8_adaptive_grasp

# Sweep (headless)
python -m scripts.s9_sweep --quick                                   # smoke test: 8 runs per seed
python -m scripts.s9_sweep --seeds 30 --cycles 10 --output data/sweep_results.csv
python -m scripts.analyze_sweep --input data/sweep_results.csv

# Tests (expect: 56 passed, 1 xfailed at a1581a4)
pytest -q

# Offload rate diagnostic (W3, W23)
python -m scripts.diag_offload_rates --input data/sweep_results.csv
```

Measured: 30 seeds of the 64-run grid take 0.7 s. Every sweep now writes `<output stem>.manifest.json` beside its CSV (commit, dirty flag, arguments, versions, output sha256, model constants, rule tables).

### Presentation

```bash
cd presentation
latexmk -pdf main.tex        # or run pdflatex main.tex twice (contents and frame totals need two passes)
pdftoppm -png -r 60 main.pdf page   # render pages to check layout by eye
```

Requirements: a TeX Live installation with beamer, tikz (libraries positioning, arrows.meta, calc, shapes.geometric, shapes.arrows, decorations.pathmorphing), pifont, booktabs, tabularx, colortbl, ragged2e, lmodern and hyperref. The SimpleDarkBlue theme is not, to my knowledge, in standard TeX Live; it ships as `beamertheme*.sty` files with an Overleaf template. Keep those files and `logo.png` next to `main.tex`.

---

## F. Experimental status

### Experiments conducted

Baseline only (session 2), in `results/baseline-a1581a4/`: `s9_sweep --quick`, `s9_sweep --seeds 30`, their analyses, the offload-rate diagnostic and one s8 physics run. These describe the unchanged model and are not evidence for the rule.

The slides' "first sweep run (252,000 runs over 6 robots and 6 environments)" is still unsupported: the code cannot produce that grid (W6). Ask the owner whether a local `data/sweep_results.csv` exists and how it was made.

### Configurations defined in code

| Item | Value [code] |
| --- | --- |
| Variants | rule-based, always-light, always-heavy, always-offload |
| Initial SoC | 1.0, 0.5, 0.35, 0.20 |
| Base station | (0,2), (0,5), (0,10), (0,20); AGV fixed at (1,0) |
| Battery in sweep | 15 J, Low below 30% |
| Cycles per run | 10 (`--cycles`) |
| Seeds | 1 (`--seeds`) |
| Motion time per cycle | 12 s, no energy |
| Quick mode | SoC 0.5 and 0.2; base station (0,5) and (0,20); rule-based and always-heavy |

### Metrics implemented (`analyze_sweep.py`)

1. Cycles, total energy, mean latency and delivery % per variant.
2. Cycles completed as a share of the maximum.
3. Rule adherence per cell.
4. Path mix against initial SoC.
5. Path mix against base-station distance.
6. p50, p95 and max latency.
7. Mean decision-time rate on offload cycles.

All are reported as mean ± 1.96 SEM across seeds.

### Expected behaviour from the code [calc]: not observed results

| Quantity | Value |
| --- | --- |
| Light-local per pick | 80 ms, 32 mJ, p = 0.85 |
| Heavy-local per pick | 400 ms, 2.0 J, p = 0.95 |
| Offload per pick | 40 ms + 0.4 Mbit / rate, 0.1 W x upload time, p = 0.95 |
| Median rate, base station at (0,2), (0,5), (0,10), (0,20) | about 40, 4.5, 0.44, 0.04 Mbps |
| P(Good) at those distances | about 1.00, 0.73, 0.13, 0.002 |
| Always-heavy from 15 J at SoC 1.0 | about 8 cycles before depletion |
| Rule-based from 15 J at SoC 1.0 | heavy for about 6 cycles, then light or offload, completes 10 |

Checked against the baseline [observed], `results/baseline-a1581a4/seeds30.csv.gz`: always-heavy from SoC 1.0 lasts 8.1 cycles on average (range 7 to 9); rule-based from SoC 1.0 runs heavy for 5.8 cycles (range 5 to 7) and completes all 10; P(Good) at decision time is 0.997, 0.725, 0.124 and 0.001 at the four distances. Inference-only energy per delivered item: always-light 0.037 J, always-offload 0.42 J, rule-based 0.51 J, always-heavy 2.09 J. The s8 physics run spends 10.9 to 11.9 s per cycle, consistent with `FIXED_MOTION_TIME_S = 12`.

Rule-based does outlast always-heavy (section 2: 100% against 43% of the cycle cap). The 15 J battery and the missing motion energy cause that result (W1, W4). It is not evidence for the rule.

### Pending

All results: the objective metric, the oracle comparison, the 81-policy ranking, sensitivity analysis and measured grasp success.

### Reproducibility concerns

Fixed in P0-0: dependencies pinned (W16), tests added (W17), run manifests written (W18). Still open: seed pairing broken by the extra network draw (W27, a strict xfail in `tests/test_sweep.py`), and `--seeds 1` by default.

---

## 1. Weakness-resolution roadmap

Work in this order. Each task lists what changes, why, which files, the expected implementation, how to test it, and the evidence that it is done. Do one task at a time, and commit after each validated task.

```mermaid
flowchart LR
  P00[P0-0 Baseline + tests] --> P01[P0-1 Objective + RQs]
  P01 --> P02[P0-2 Energy model + retries]
  P00 --> P03[P0-3 Channel + pairing]
  P02 --> P04[P0-4 Oracles + 81-policy search]
  P03 --> P04
  P04 --> P05[P0-5 Main sweep + results]
  P05 --> P21[P2-1 Sensitivity]
  P11[P1-1 YCB scene] --> P12[P1-2 Measured success]
  P12 --> P13[P1-3 Cascade baseline]
  P12 --> P05
  P14[P1-4 Literature + gap] --> P32[P3-2 Presentation]
  P05 --> P32
  P21 --> P32
```

P1-2 feeds P0-5. If measured success is not ready in time, run P0-5 with the cited placeholders labelled as such, and rerun it when P1-2 lands.

### P0: research validity

P0-0. Baseline snapshot and test harness (W16, W17, W18, W21)

- Change: add pandas to `requirements.txt`; write `requirements.lock`; add `tests/` with pytest tests for the current behaviour; add a run manifest writer.
- Why: you need a fixed reference before changing any model.
- Files: `requirements.txt`, `tests/test_decision.py`, `tests/test_battery.py`, `tests/test_paths.py`, `tests/test_network.py`, `sim/metrics.py` (manifest), `scripts/s9_sweep.py` (call the manifest writer).
- Implementation: tests check rule-table validation errors, the 30% threshold, energy = latency x power for local paths, the Shannon formula against a hand value, and that seeded runs are deterministic. Run the existing sweep with `--quick` and with `--seeds 30`, and save the outputs under `results/baseline-<hash>/` with the manifest.
- Test: `pytest -q` passes. The W21 import check passes.
- Evidence: test output, baseline results plus manifest committed, and the baseline numbers copied into PROGRESS.md marked [observed].

P0-1. Objective, research questions and oracle definitions (W5)

- Change: write `docs/objective.md`, covering the objective (delivered items per charge, with a P95 cycle-time limit), metrics, RQ1 to RQ3, and the two oracles.
- Why: every later result is judged against it.
- Files: `docs/objective.md`.
- Test: review against Section C. Each metric must be computable from the CSV schema, or the schema change must be listed.
- Evidence: the document is committed, and any schema changes are listed in PROGRESS.md.

P0-2. Power-state energy model, motion energy, retries, full shifts (W1, W4, W25, W26)

- Change: add a `PowerModel` (new `sim/power.py`) with state powers and sources. Charge baseline and motion energy per cycle, and GPU idle power if the GPU is kept awake. Add retries in `simulate_cycle` (and in `GraspCycle`, W19), and run until a simulated 8 h shift ends or the battery is depleted. Use a realistic capacity, and record its source.
- Files: `sim/power.py` (new), `sim/battery.py`, `sim/paths.py`, `scripts/s9_sweep.py`, `sim/metrics.py` (attempts, energy breakdown), tests.
- Test: unit tests for energy accounting. A closed-form check of energy per delivered item for each fixed policy against the simulator (within 1%), and of the break-even motion power.
- Evidence: an energy-breakdown figure and the closed-form check output. If inference turns out to be under 1% of energy per item, record that in PROGRESS.md and raise the reframing decision with the owner (Section B, open decision 2) before going on.

P0-3. Channel model, decision-time sample reuse, seed pairing (W3, W8, W23, W27)

- Change: correlated shadowing along the path (spatial) and over time; an AGV route in the sweep; a per-seed precomputed channel trace; offload uses the decision-time sample, or a delayed one if delay is modelled; hysteresis option; channel parameters with sources; log both decision-time and upload rates.
- Files: `sim/network.py`, `sim/paths.py`, `scripts/s9_sweep.py`, `scripts/analyze_sweep.py`, `sim/metrics.py`, tests.
- Test: trace correlation matches the configured decorrelation distance; all variants see identical per-cycle channel values for the same seed; a rate-against-distance plot against a reference.
- Evidence: test output, the comparison figure, and the misprediction rate.

P0-4. Oracles and exhaustive policy search (W2, W5, W10)

- Change: a `TablePolicy` built from any 4-cell table; generate all 81; add a clairvoyant oracle; sweep both thresholds.
- Files: `sim/decision.py`, `scripts/s10_policy_search.py` (new), `scripts/analyze_sweep.py` (adherence from the manifest, W22).
- Test: the oracle is at least as good as every table on every seed; the four existing variants reproduce their P0-0 behaviour when the model is held fixed.
- Evidence: a ranked chart of the 81 policies with confidence intervals, the original rule marked, and the gap to the oracle.

P0-5. Main evaluation and honest results (W6)

- Change: run the final grid with at least 30 seeds; save results with a manifest; write `results/README.md` summarising each result in one sentence with its file path.
- Test: rerunning with the same commit and seeds gives identical summaries.
- Evidence: committed summaries, figures and manifest.

### P1: methodology and implementation

P1-0. IK tool-centre-point offset (W28). Files: `sim/arm.py`, `sim/gripper.py`, a new `tests/test_ik.py` (headless PyBullet, `gui=False`). Test: median tip error under 5 mm over the s8 targets. Evidence: an s8 log in `results/`. Do this before P1-2.

P1-1. YCB objects in the scene (W15). Files: `sim/scene.py`, `scripts/s5_scene.py`, README. Test: objects spawn, settle and stay in bin A. Evidence: a screenshot and a passing scene test.

P1-2. Measured grasp success (W7, W19). Render depth images from the PyBullet camera, run GG-CNN (light) and a heavier model, and execute the predicted grasps physically, without the fixed-constraint shortcut, or with it applied only on success. Measure success per object and per JPEG quality. Files: `sim/perception.py` (new), `sim/grasp.py`, `sim/paths.py` configs. Evidence: a success table in `results/`, with the configs loading from it.

P1-3. Confidence cascade baseline (W11). Files: `sim/decision.py`, `scripts/s9_sweep.py`. Evidence: the cascade appears in the P0-5 results.

P1-4. Literature and gap revision (W9, W12). Read Mao et al. 2016, Pohland et al. 2026 and RRTO in full. Check every citation used for a number. Files: the thesis bibliography and slides 5 to 12. Evidence: the revised gap sentence and a citation check list in PROGRESS.md.

P1-5. Rule-table single source of truth (W22). Done inside P0-4.

### P2: validation

P2-1. Sensitivity and ablations (W14): one parameter at a time, plus cell flips. Evidence: a tornado chart and a CSV.

P2-2. Closed-form validator: `scripts/closed_form.py` computes expected values for stationary policies, and the sweep must match within its confidence interval. Evidence: the comparison table.

P2-3. Hardware or trace validation (optional, depends on access): measure per-path power on a Jetson, and shape the link with tc/netem. If no hardware is available, use published traces and state the limitation.

P2-4. Multi-robot contention (optional): several robots sharing one access point and one edge GPU queue.

### P3: code quality, documentation, presentation

P3-1. Rewrite the README (W20), keep `results/README.md` current, and add docstrings for new modules.

P3-2. Rebuild the presentation (W6, W13, W24) following Section 6. This task starts only after P0-5.

---

## 2. Instructions for the next conversation

Work in two roles at once.

As academic researcher:

- Before each change, ask whether it makes the research more correct or only makes it look stronger. Reject the second kind.
- After P0-2 and P0-4, recheck that the gap and the claims still hold. If the per-pick framing does not survive measurement, say so and propose the reframing (GPU power-gating, accuracy against stall risk, or fleet contention). Do not invent a different source of novelty to save it.
- Read the primary sources for any literature claim. Never cite from memory without marking it.
- Label every number as [code], [calc], [cited] or [observed].

As software engineer:

- Read the actual file before editing it, and trust the file over this handover.
- Keep the existing interfaces (`Decision.decide`, `Path.execute`, `NetworkChannel.sample`, the CSV schema) unless a task requires a change. Document schema changes.
- Make small commits, each with a test, and run the tests and the affected script after every change.
- Do not refactor code that a task does not touch.
- Every code change needs a research reason that refers to a W-number. Every methodology change needs code, or a written reason for not implementing it.

## 3. One-weakness-at-a-time protocol

For each task in PROGRESS.md:

1. Read the matching W-entries in Section C.
2. Inspect the affected files.
3. Restate the problem in your own words, with evidence from the code.
4. Propose the correction and its expected research effect. If the owner is present, confirm the approach for P0 tasks.
5. Implement it.
6. Run the tests and the relevant script.
7. Compare the outcome with the completion criteria.
8. Update PROGRESS.md (status, evidence path, date) and this file if facts changed.
9. Mark the task Validated only when every criterion is met with evidence. Code that has been written but not run is "Implemented, not validated".

If a fix fails, record why in PROGRESS.md and write down the next approach. If new evidence shows a better solution than this roadmap, follow the evidence and record the change.

## 4. Git procedure

The previous conversation had no access to the repository. Run these yourself, or have the owner run them:

```bash
cd edge-arm-sim
git status                      # uncommitted changes? stop and ask before touching them
git branch --show-current       # the synced copy was on main; confirm
git remote -v                   # confirm the remote name and URL
git log --oneline -15           # record the last commit hash in PROGRESS.md
git fetch && git status         # check whether local is behind
```

To add the handover files and the presentation source:

```bash
cp /path/to/HANDOVER.md /path/to/PROGRESS.md .
mkdir -p presentation
cp /path/to/main.tex /path/to/logo.png presentation/
cp /path/to/beamertheme*.sty presentation/     # SimpleDarkBlue theme files, if local
git add HANDOVER.md PROGRESS.md presentation/main.tex presentation/logo.png
git add presentation/beamertheme*.sty           # only if copied
git status                                      # review what is staged
git diff --cached --stat
git commit -m "Add research handover, weakness tracker and presentation source"
git push <remote> <branch>                      # use the names shown by git remote -v and git branch
```

Rules: never use `git reset --hard`, force pushes or blanket cleanup commands. Never commit `.venv/`, credentials or large raw CSVs. Commit summaries under `results/`. Do not claim a push worked without seeing its output.

## 5. Presentation rebuild (P3-2)

Start from the existing `main.tex`. Keep its colours (navy, lightblue, pathheavy, pathedge, pathlight, donegreen, nowblue, warnred) and its TikZ styles (`box`, `path`, `card`, `chip`, the battery, Wi-Fi, server and target pics), along with the hand-drawn title page and footer. Fix the issues in W24.

Planned narrative, one idea per slide, diagram first, little text:

1. Setting (keep the existing scene drawing; fix "grip force").
2. The decision and why fixed choices fail (keep it, with corrected delay ratings).
3. Related work (fewer rows, with Mao et al. and Pohland et al. added).
4. The narrowed gap.
5. Objective and RQs (new: one sentence plus a small diagram).
6. System architecture (new: from the Mermaid diagram in Section D, redrawn in TikZ).
7. Power and channel model (new: an energy-breakdown bar chart with pgfplots, from results).
8. Decision layer (the rule table, plus the 81-policy idea as a 4-cell grid).
9. Simulation setup (the true grid, commit hash, seed count).
10. Results: energy per delivered item by policy (bar chart with CIs).
11. Results: policy ranking and gap to the oracle.
12. Sensitivity (tornado chart).
13. Key findings, including negative or inconclusive ones.
14. Limitations (simulation only, single robot, assumptions) and future work.
15. Timeline, with the marker set to the presentation date.

Integrity rules: every number on a slide traces to a committed file in `results/`. Mark placeholder or cited values as such. Do not show unimplemented components as finished. Compile, render each page to PNG, and check every slide by eye for overflow, overlapping labels and broken references.

## 6. Continuity rules

At the start of every session:

1. Read this file and PROGRESS.md.
2. Run the git inspection commands.
3. Run `pytest -q`.
4. Pick the first task in PROGRESS.md that is not Validated and whose dependencies are Validated.

Update both files as you go. Do not redo validated tasks. If something here is wrong, fix the file and note the correction in PROGRESS.md's change log.

## 7. Deliverables

Handover phase (this conversation):

- HANDOVER.md (this file)
- PROGRESS.md
- Environment and run instructions (Section E)
- Roadmap (Section 1)
- Git commands (Section 4)
- Unresolved issues (Section C and the list below)

Implementation phase (next conversations):

- Corrected methodology (`docs/objective.md`)
- Tested code
- A pinned environment
- Validated results with manifests
- An updated README
- Revised `presentation/main.tex` and a compiled PDF
- Grouped commits

## 8. Unresolved issues at handover

1. Only baseline results of the unchanged model exist (`results/baseline-a1581a4/`). The slides claim a sweep that the code cannot produce.
2. The battery mechanism is not modelled at realistic scale; the sweep's 15 J battery causes the battery behaviour it shows.
3. The rule's High/Good cell is dominated under its own model.
4. Network awareness is ineffective: independent shadowing, a second sample for the upload, a fixed AGV position.
5. No retries, no motion energy, and success rates set by hand.
6. Objective, RQs and oracle definitions now exist (`docs/objective.md`); the oracles are not implemented yet (P0-4).
7. The gap misses Mao et al. 2016 and Pohland et al. 2026.
8. Seed pairing breaks after the first offload (W27). Tests, pinned dependencies and run manifests now exist (P0-0).
9. The scene uses primitive shapes, not YCB objects; the README says otherwise.
10. Open decision: whether the per-pick framing survives P0-2, or the thesis needs reframing. Under the chosen objective a battery effect can exist only in the marginal regime (`docs/objective.md` Proposition 2).
11. Unknown: the owner's local git state and result files, the location of the presentation source, and hardware availability.
12. IK tip error of 16 to 70 mm on every arm move (W28). Harmless while grasps use a fixed constraint; it blocks P1-2.