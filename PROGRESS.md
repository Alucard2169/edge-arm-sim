# PROGRESS: weakness-resolution tracker

Companion to HANDOVER.md. Update this file after every task. A task is Validated only when its completion criteria in HANDOVER.md Section C are met, with evidence recorded below.

Status values: Not started, In progress, Implemented (not validated), Validated, Blocked, Deferred.

Last updated: 2026-12-16 (session 4: P4-0 record check; thesis reformulated around a robot fleet sharing an edge server, owner decision 2026-12-16; P4-1 pre-registration drafted).

## Repository state

| Item | Value |
| --- | --- |
| Remote | `origin` = https://github.com/Alucard2169/edge-arm-sim |
| Branch | main |
| GitHub HEAD at session 2 start | `5ac0ea1` |
| Session 2 commits | `ef02619` .. HEAD of the bundle `edge-arm-sim-session2.bundle` (the session had read-only access, so nothing is pushed) |
| Uncommitted changes | none in the session-2 clone; the owner's local clone was not inspected |
| Python / package versions | Session 2: Python 3.13.18, `requirements.lock`. Session 3 (owner's machine): Python 3.11.8, PyTorch 2.15.0+cpu, OpenCV, scikit-image (optional deps in `requirements.txt`); cited-set results reproduce to 9.4e-15 |
| Tests passing | 118 passed, 1 xfailed (strict; legacy W27 in `s9_sweep.py`) |
| Observed results | `results/` (index in `results/README.md`, summary in `docs/findings.md`) |

## Tasks (in execution order)

| Task | Fixes | Priority | Status | Depends on | Evidence |
| --- | --- | --- | --- | --- | --- |
| P0-0 Baseline snapshot, tests, manifest, lock file | W16, W17, W18, W21 | P0 | Validated 2026-11-28 | none | `results/baseline-a1581a4/` |
| P0-1 Objective, RQs, oracle definitions | W5 | P0 | Validated 2026-11-28 | P0-0 | `docs/objective.md`; `results/check-soc-independence-3b22bff/` |
| P0-2 Power-state model, motion energy, retries, 8 h shifts | W1, W4, W25, W26 | P0 | Validated 2026-11-28 | P0-1 | `results/p0-2-549393a/` (breakdown figure; closed form within 0.25%; break-even within 0.1-5.4 W except light/household, see results/README.md); `tests/test_shift.py` |
| P0-3 Correlated channel, route, sample reuse, pairing, hysteresis | W3, W8, W23, W27 | P0 | Validated 2026-11-28 | P0-0 | `results/p0-3-fc833fb/`; pairing and correlation tests in `tests/test_shift.py` |
| P0-4 Table policies (all 81), oracle, threshold sweep | W2, W5, W10, W22 | P0 | Implemented; oracle criterion not met | P0-2, P0-3 | `results/p0-4-0c8e4f9/`; the Lagrangian oracle does not dominate the tables, so "oracle >= every table" fails; a DP oracle is not implemented |
| P0-5 Main evaluation, results README | W6 | P0 | Validated 2026-11-28 | P0-4 | `results/p0-5-f31f3cf/`, `results/README.md`, `docs/findings.md` |
| P1-0 IK tool-centre-point offset | W28 | P1 | Validated 2026-11-28 | P0-0 | `results/p1-0-706f58b/` (median 0.7 mm, max 1.9 mm, 5/5 delivered); `tests/test_ik.py` |
| P1-1 YCB objects in scene | W15 | P1 | Validated 2026-11-28 | P0-0 | `results/p1-1-706f58b/` (render); `tests/test_scene_ycb.py` (skips without `scripts/fetch_ycb.sh`) |
| P1-2 Measured grasp success (light, heavy, compression) | W7, W19 | P1 | Validated 2026-11-28 (session 3, Path A) | P1-0, P1-1 | `results/p1-2-final-ceffbec/` (success, AUC, codec sizes; protocol `docs/p1-2_scale_study.md`); calibration `results/p1-2-calib-9c37c08/`; main and post-hoc runs `p1-2-7f879c5`, `p1-2-posthoc-a91519c`; W19 `p1-2-w19-24eb308`; wired into `sim/params.py` MEASURED; dependent reruns `*-e5c2dd8` |
| P1-3 Confidence cascade baseline | W11 | P1 | Validated 2026-11-28: not useful at the measured AUC (0.554); loses 1.0-6.4% to the best table | P1-2 | `results/p1-3-e5c2dd8/` |
| P1-4 Literature and gap revision, citation check | W9, W12 | P1 | Validated 2026-11-28 (two 2026 papers listed as not read in full) | none | `docs/literature_gap.md` |
| P2-1 Sensitivity and cell-flip ablations | W14 | P2 | Validated 2026-11-28 (cell flips covered by the 81-table search) | P0-5 | `results/p2-1-a8db1db/` |
| P2-2 Closed-form validator | supports W1, W4 | P2 | Validated 2026-11-28 (local paths; offload by simulation only) | P0-2 | `scripts/closed_form.py`; `results/p0-2-549393a/closed_form_check.csv` |
| P2-2b Fluid bound as an a-priori predictor (H2c) | W5, W14 | P2 | Validated 2026-11-28 (H2c added to RQ2 after the results, at the owner's request; tested out of sample) | P0-2, P0-5, P2-1 | `docs/p22_bound_validation.md`, `results/p2-2b-c6d0eff/` (0 failures in 136 variants and 56 sweep scenarios) |
| P2-3 Hardware or trace validation | W1, W8 | P2 | Blocked (no hardware in the session; owner's answer pending, published figures used as the default) | P0-2, P0-3 | limitation stated in `docs/findings.md` |
| P2-4 Multi-robot contention | limitation | P2 | Deferred (optional) | P0-5 | none |
| P3-1 README rewrite, docs | W20 | P3 | Validated 2026-11-28 | P0-5 | `README.md` |
| P3-2 Presentation rebuild and compile | W6, W13, W24 | P3 | Validated 2026-11-28 (new deck; original main.tex not in repo) | P0-5, P1-4, P2-1 | `presentation/main.tex`, `presentation/main.pdf`, `results/p3-2-8633c3d/` |
| P4-0 Record check before the fleet reformulation | C1-C4 | P0 | Validated 2026-12-16 (main evaluation reproduced byte for byte; slide source corrected, PDF not rebuilt: no TeX here) | P0-5, P1-2 | `results/p4-0-3209777/`, `scripts/p40_record_check.py`, `docs/findings.md` Corrections |
| P4-1 Fleet pre-registration and degeneracy gate | redirection | P0 | Draft 2026-12-16; owner to confirm the [owner] values | P4-0 | `docs/fleet_preregistration.md` |
| P4-2 Fleet discrete-event simulator, N = 1 regression | P2-4 | P0 | Not started | P4-1 | none |
| P4-3 Degeneracy check (H0), go/no-go 2027-01-31 | redirection | P0 | Not started | P4-2 | none |

## Weakness index

| ID | Short description | Priority | Status | Resolved by |
| --- | --- | --- | --- | --- |
| W1 | Battery mechanism not modelled; sweep uses a 15 J battery | P0 | Resolved: sourced power states, realistic capacity, 8 h shifts | P0-2 |
| W2 | High/Good cell dominated by offload | P0 | Resolved: decided by search; the difference is within noise on the industrial robot, offload or light wins on the light robot (docs/findings.md F3) | P0-4 |
| W3 | Network reading uninformative | P0 | Resolved in the model (correlated shadowing, no resample); finding: a radio map is as good as a live reading (F4) | P0-3 |
| W4 | Light-local worse per delivered item; no retries | P0 | Resolved: retries; break-even computed (true for the industrial robot, false for the light robot) | P0-2 |
| W5 | No objective, oracle or RQs | P0 | Partly resolved: objective, RQs, O1 and O3 done; O2 is a Lagrangian reference, not a bound | P0-1, P0-4 |
| W6 | Deck sweep not in code; no results shown | P0 | Resolved: new deck shows only committed results | P0-5, P3-2 |
| W7 | Grasp success assumed | P1 | Resolved: measured in the simulator (GG-CNN2 65.8%, GR-ConvNet 76.7%, YCB) and used as the `measured` set; cited sets kept | P1-2 |
| W8 | Radio parameters inconsistent | P0 | Resolved: 3GPP InF, 802.11 MCS, sources in docs/parameters.md | P0-3 |
| W9 | Gap overstated | P1 | Resolved: narrowed gap in docs/literature_gap.md | P1-4 |
| W10 | Interpretability argument weak | P1 | Answered by data: on the industrial robot every 2-bit table is within about 1% | P0-4, P0-5 |
| W11 | No confidence cascade | P1 | Resolved: cascade evaluated at the measured AUC 0.554 and found not useful; prior work (Chinchali et al.) | P1-3 |
| W12 | Misattached citations | P1 | Resolved for every number used; see checklist | P1-4 |
| W13 | Title and objectives overclaim | P3 | Resolved in the new deck title; final title open | P3-2 |
| W14 | No sensitivity analysis | P2 | Resolved | P2-1 |
| W15 | Primitive objects, not YCB; README wrong | P1 | Resolved (optional YCB scene) | P1-1 |
| W16 | pandas missing; nothing pinned | P1 | Resolved | P0-0 |
| W17 | No automated tests | P0 | Resolved (81 tests) | P0-0 |
| W18 | Results not versioned | P3 | Resolved: every result folder has a manifest; git state captured at run start | P0-0 .. P0-5 |
| W19 | Predicted success never affects physics | P1 | Resolved: friction hold (opt-in) with network grasps per path; the weld delivered 13 cycles the fingers did not hold (`results/p1-2-w19-24eb308/`); path dependence measured in `results/p1-2-final-ceffbec/` | P1-2 |
| W20 | README outdated | P3 | Resolved | P3-1 |
| W21 | `CycleOutcome` import | P0 | Not a bug | P0-0 |
| W22 | Rule table duplicated in `analyze_sweep.py` | P1 | Resolved for the new pipeline (policy_id logged per run); legacy analyze_sweep unchanged | P0-4 |
| W23 | Analysis section 7 expectation | P0 | Resolved: upload rate logged separately; legacy script unchanged | P0-3 |
| W24 | Presentation inconsistencies | P3 | Resolved in the new deck (threshold, delay, grip force, policy count, timeline marker, subtitle) | P3-2 |
| W25 | No motion energy, fixed AGV position | P0 | Resolved: arm motion energy, 25 stations along a 100 m aisle | P0-2, P0-3 |
| W26 | 10-cycle runs too short | P0 | Resolved: 8 h shifts, end on time or depletion | P0-2 |
| W27 | Seed pairing breaks after first offload | P0 | Resolved in the new simulator (shared World); legacy s9 keeps the defect (strict xfail) | P0-3 |
| W28 | IK tip error 16-70 mm | P1 | Resolved (median 0.7 mm) | P1-0 |

## Open decisions (owner input needed)

| Decision | Needed by | Status |
| --- | --- | --- |
| Objective function and P95 latency limit | P0-1 | Decided 2026-11-28: items per shift, P95 perception latency <= 1.0 s |
| Keep the per-pick framing or reframe | now | Decided 2026-12-16: reformulate (fleet sharing one edge server and Wi-Fi cell), see `docs/fleet_preregistration.md`. Earlier evidence: the battery bit adds nothing on the industrial robot and at most about 1.6% (not significant after correction) on the light robot; see `docs/findings.md`, "What the thesis can claim" |
| Canonical battery threshold (25% or 30%) | P0-4 | Answered by search: on the industrial robot it does not matter; in the one light scenario where a battery bit helps, 50% wins |
| Heavy grasp model | P1-2 | GR-ConvNet used for the cited figures |
| Camera for P1-2 | P1-2 | Decided 2026-11-28: fixed overhead camera over bin A |
| Gripper for P1-2 | P1-2 | Decided 2026-11-28: keep the 6 cm gripper; use objects with a graspable dimension of 5 cm or less |
| Hardware availability (Jetson, router for tc/netem) | P2-3 | Answered 2026-12-16: none. Cited latency ranges, swept in sensitivity analysis |
| Final thesis title | P3-2 | Open; deck uses "Battery- and Network-Aware Placement of Grasp Detection for Mobile Manipulators" |

## Baseline record (fill in during P0-0)

| Item | Value |
| --- | --- |
| Commit hash | `a1581a4` (model identical to `5ac0ea1`: both sweep CSVs have the same md5 as output from `5ac0ea1`) |
| Python version | 3.13.18 |
| `pip freeze` saved to | `requirements.lock`; a fresh venv from it passes `pytest` and reproduces `seeds30_analysis.txt` |
| `--quick` sweep output path | `results/baseline-a1581a4/quick.csv` (+ manifest) |
| `--seeds 30` sweep output path | `results/baseline-a1581a4/seeds30.csv.gz` (+ manifest), 1,920 runs, 15,816 cycles |
| analyze_sweep section 1 summary [observed] | cycles per seed (cap 160): rule-based 159.9, always-light 160.0, always-heavy 69.1, always-offload 138.2. Energy per seed: 74.8, 5.1, 137.8, 55.3 J. Mean latency: 0.260, 0.080, 0.399, 4.056 s. Delivery: 91.4%, 85.4%, 95.5%, 94.9%. All ± 95% CI in `seeds30_analysis.txt`. |
| Other [observed] | always-offload p95 latency 16.9 s, max 148 s (far base stations). Offload-rate diagnostic: no within-distance correlation between decision-time and upload rate (W3). s8: 5/5 delivered, 10.9 to 11.9 s per cycle, IK tip error median 48 mm (W28). |

## Planned schema changes (from `docs/objective.md` Section 7)

Implement in P0-2 (energy, retries, runs file) and P0-3 (upload rate). Mark each row done with its commit.

| Change | Task | Done |
| --- | --- | --- |
| Per-attempt rows with `item_index`, `attempt_index` | P0-2 | done in `sim/shift.py` (attempt log) and `ShiftResult.runs_frame()` |
| `latency_s` renamed `perception_latency_s`; new `attempt_duration_s` | P0-2 | done in `sim/shift.py` (attempt log) and `ShiftResult.runs_frame()` |
| Energy breakdown columns; `energy_j` becomes the attempt total | P0-2 | done in `sim/shift.py` (attempt log) and `ShiftResult.runs_frame()` |
| `soc_after`, `policy_id`, `scenario_id` | P0-2 | done in `sim/shift.py` (attempt log) and `ShiftResult.runs_frame()` |
| `runs.csv` per-run summary (delivered, attempts, skipped, energy, end reason, end time, switches) | P0-2 | done in `sim/shift.py` (attempt log) and `ShiftResult.runs_frame()` |
| `upload_rate_mbps` separate from decision-time `data_rate_mbps` | P0-3 | done (`upload_rate_mbps` in the attempt log) |

## Citation checklist (P1-4)

| Claim | Where used | Source to check | Checked |
| --- | --- | --- | --- |
| Battery level used in online offloading | gap slide | Mao, Zhang, Letaief, IEEE JSAC 34(12), 2016 | yes |
| Onboard GPU shortens mobile manipulator runtime by hours | motivation | Pohland et al., arXiv:2603.18284 | yes |
| Robot power: inference 13.35 W, comms 4.25 W, standby 4.04 W | power model | RRTO, arXiv:2507.21739 | yes (Table II) |
| 400 ms grasp-network latency on Jetson | `sim/paths.py` | DVFO (Zhang et al. 2024) | abstract only: not supported; removed |
| 0.85 light-model success | `sim/paths.py` | TinyML survey (Schizas et al. 2022) | not supported; replaced by GG-CNN figures |
| "5 h to 2 h" runtime | slide 12 | Hello Robot Stretch 3 page | yes |
| GR-ConvNet as heavy model | plan | Kumra et al., IROS 2020 | yes |
| Correlated shadowing model | plan | Gudmundson, Electronics Letters 27(23), 1991; 3GPP TR 38.901 | yes |

## Change log

| Date | Change |
| --- | --- |
| 2026-11-28 | Handover created from the synced repository copy and the critical review. Two review errors were corrected: the sweep battery is 15 J, not 360 kJ, and the scene has primitive shapes, not YCB objects. |
| 2026-11-28 | Session 2: cloned the public repository and ran the code. P0-0 validated: pandas added, `requirements.lock`, 56 tests + 1 strict xfail (W27), run manifest writer, baseline in `results/baseline-a1581a4/`, `scripts/diag_offload_rates.py`. HANDOVER corrections: W21 is not a bug; W23's expectation does hold in aggregate, through distance mix; W3 confirmed [observed]; unknowns in Section 0 settled; added W28 (IK tip error) and task P1-0. Next task: P0-1, which needs the owner's decision on the objective. |
| 2026-11-28 | Session 2, P0-1: owner chose the objective and the 13 s cap. `docs/objective.md` written with items per shift as the primary metric instead of items per charge, because under items per charge the best table provably ignores the battery bit (Proposition 1, checked in `results/check-soc-independence-3b22bff/`). Next task: P0-2 (energy model), then P0-3; both are now unblocked. |
| 2026-11-28 | Session 2, P0-2 .. P3-2: sourced power model and shift simulator, 3GPP channel model, 81-table search, evaluation on fresh seeds, sensitivity, IK fix, YCB scene, modelled cascade, literature revision, README, new deck. Main finding: the battery bit adds nothing on the industrial robot and at most about 1.6% (not significant after Holm) on the light robot; see docs/findings.md. P1-2 blocked (no PyTorch), P2-3 blocked (no hardware), P2-4 deferred. Corrections: break-even motion power for light/household differs between simulator and closed form (ill-conditioned); a full pytest run had collected a third-party test file under ext/ (it tried to open a GUI and exited), fixed by pytest.ini. |
| 2026-11-28 | Session 3 (owner's machine), P1-2 step 4.1: Path A. PyTorch 2.15.0+cpu in `.venv`, Python 3.11.8 (not the lock's 3.13); owner reports `scripts.p02_energy_model` reproduces `results/p0-2-549393a` to relative difference 9.4e-15, not byte for byte. Added `sim/grasp_nets.py`: GG-CNN2 (@0c50aa76) and GR-ConvNet3 (@183c6f68) classes copied as text; GG-CNN2 loaded with `torch.load(weights_only=True)` from the state dict, GR-ConvNet Jacquard-depth (`epoch_50_iou_0.94`, full pickled module only) through `sim/torchfree.py`, both `strict=True`. Check [observed]: on a synthetic 5 cm bar both networks put the quality peak on the bar, across it (within 5 degrees) in both orientations. CPU time for one forward pass, this laptop, not a Jetson: about 45 ms (GG-CNN2) and 67 ms (GR-ConvNet), single run, not yet a benchmark. 86 passed, 1 xfailed. |
| 2026-11-28 | Session 3, P1-2 step 4.2. `sim/grasp_perception.py`: fixed camera over bin A (owner's choice), f = 412.1 px [calc], deprojection within 2 mm of rendered spheres and a box [observed, tests]. Preprocessing follows each network's training code; correction to the handover: GR-ConvNet's `camera_data.py` divides depth by 255 (8-bit path), but its Jacquard training loader uses `DepthImage.normalise()` on metric depth and resizes the whole image to 224, which is what is used. Known-workspace mask [choice]: without it GG-CNN2 grasps the 15 cm bin walls (centre 18-21 cm from a test box); with it both networks grasp the box. Depth noise model is a [choice] (1 mm white + 1 mm correlated + 0.5% dropout), not taken from Morrison et al. Two defects found: (1) `World.run(duration_s)` is absolute sim time since reset, so a second call does nothing; no existing caller calls it twice, so no result changes; added `World.run_for()` and documented `run()`. (2) The fixed 4 cm spawn margin lets large YCB objects spawn overlapping a wall and rest on top of it; added `SceneConfig.spawn_margin` (default 0.04, unchanged). Objects that fit the 6 cm gripper [observed, narrowest finger-width band from the top view, 6 seeded placements, median]: clamp 1.0, scissors 1.1, banana 1.5, gelatin box 2.7, pear 3.6, strawberry 4.2, foam brick 4.9 cm; excluded: tennis ball 6.1, cans 6.3-6.6, cracker box 5.1, hammer (does not fit the bin), mustard and drill (stand 19 cm, 0.6-0.9 kg). 100 passed, 1 xfailed. |
| 2026-11-28 | Session 3, P1-2 step 4.3 (code `9c37c08`). Friction hold (`GraspConfig.hold_mode="friction"`, `GraspTarget`), constraint-driven gripper, AGV turn-rate limit, robot stepped at 240 Hz, straight-line vertical moves, arm mounted 0.10 m forward (an AGV parked closer would overlap bin A's wall), camera-clear arm pose, wall clearance 4 cm; all opt-in, defaults unchanged (s8 motion and IK identical to `results/p1-0-706f58b`; its path draws differ between runs because `sim/paths.py` is unseeded, legacy). Calibration [observed, `results/p1-2-calib-9c37c08/`]: hand-placed grasps 174/180 delivered (96.7%, Wilson 92.9-98.5%) with finger friction 1.0 and 20 N; 82-86% with the default 0.5. Pear dropped from the object set (6.4-6.5 cm body). W19 not yet resolved: needs network grasps in s8 (step 4.4). 108 passed, 1 xfailed. |
| 2026-11-28 | Session 3, P1-2 step 4.4. Main protocol (`results/p1-2-7f879c5/`, seeds 100-119): GG-CNN2 YCB 65.0%, GR-ConvNet 45.0% (p = 0.0015), compression no effect, GG-CNN2 AUC 0.47. Post-hoc (owner agreed; `results/p1-2-posthoc-a91519c/`): GR-ConvNet on its repository's centre crop 84.2% YCB, so the main ranking reflected input scale; a gripper-fit filter is harmful. Owner chose a scale study fixed in advance (`docs/p1-2_scale_study.md`, committed before running): both networks select camera 0.40 m on seeds 200-219 (`results/p1-2-scale-d60df91/`); evaluation on seeds 300-319 (`results/p1-2-final-ceffbec/`): YCB GG-CNN2 65.8%, GR-ConvNet 76.7% (p = 0.041), GR-ConvNet on jpeg20 75.0% at 21.7 kbit per frame, oracle 97.5%, GG-CNN2 AUC 0.55 (0.45-0.66). These are the values for step 4.5. Inference on the laptop CPU (not Jetson): GG-CNN2 about 33 ms, GR-ConvNet about 67 ms. W19 s8 demo still to do. |
| 2026-11-28 | Session 3, W19 check (`results/p1-2-w19-24eb308/`): `GraspCycle(grasp_planner=...)` lets the chosen path's network supply the grasp. s8 modules, 4 decisions x 20 cycles: weld 79/80 delivered whatever the path, friction 67/80 (heavy 90%, light 80%, offload 80%); 13 cycles delivered only because of the weld (p = 0.002); under friction the stub's success draw no longer decides delivery. Path differences not significant at n = 20; the 120-trial comparison is p = 0.041. W19 resolved. |
| 2026-11-28 | Session 3, P1-2 step 4.5. `sim/params.py` MEASURED (observed: light 0.658, heavy 0.767, offload penalty 0.017, jpeg20 frame 21,736 bit; AUC 0.554), `docs/parameters.md` regenerated; P0-2, P0-4, P0-5, P1-3, P2-1 rerun at `e5c2dd8` (cited sets reproduce the session-2 folders). Measured set: about 15% fewer items per shift; industrial battery bit 0.00-0.05%, HHHH best; light best battery-aware +2.17% (unadjusted p = 0.001, not Holm-significant), fragile to 20% changes in base power or capacity; cascade loses at the measured AUC. `docs/findings.md` F2, F3, F5, F6 updated, F7 added. `lat_light_s` / `lat_heavy_s` unchanged (laptop CPU timings are not Jetson latencies). P0-2 was rerun because P0-5 needs its regimes for the new scenarios. |
| 2026-11-28 | Session 3, slides: `presentation/main.tex` updated (measured success on the costs slide, new P1-2 slide, measured columns in the battery-bit table, sensitivity note, key findings, limitations, timeline). Not compiled: no TeX engine on the owner's machine, so `presentation/main.pdf` is the session-2 build and the pages were not checked by eye. Next: `latexmk -pdf` and a page-by-page check. |
| 2026-11-28 | Session 3, P2-2b. Owner keeps title and problem statement; problem statement (`docs/literature_gap.md`) and RQ2 (`docs/objective.md`) gain a prediction clause and H2c, disclosed as added after the results. Protocol `docs/p22_bound_validation.md` committed before the runs (amended once before the main run: in-zone sweep points). H2c holds (`results/p2-2b-c6d0eff/`): 136 P2-1 variants and 56 sweep scenarios, 0 failures, Spearman 0.92 / 0.87. Industrial robot: bound 0 at any battery size and compute power (with measured success the heavy path is fastest and cheapest per item). `docs/findings.md` F8 and claim updated. |
