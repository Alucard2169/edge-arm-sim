# Stage 2 plan: a picking robot that notices failing, tests itself and repairs (PLAN ONLY, nothing built or run)

**Tags on every number:** [M] measured in our simulator (frozen phase-2 results), [O] owner's outside check, not yet reproduced, [P] published (source in `papers.md`), [C] calculated, [A] assumed.

## 0. First step: reproduce the outside check
- `scripts/phase4/outside/fault_test.py` has hard-coded `/tmp/w` paths. Replace them with arguments (repo root, object root, output path); change nothing else. Rerun all 84 scenes × 7 conditions = 588 attempts, about 0.5 h at 2.8 s per attempt [C; assumes the 8.31 h main run of `final_result.md` was a single process].
- **Reproduced** if every rate is within ±0.09 of the outside value [C: about 1.96 × the standard error of a difference of two 84-scene rates near 0.6]. Outside values: healthy 0.750, camera 0.429, parking 0.417, force/8 0.667, force/20 0.464, fric/3 0.524, fric/5 0.321 [O].
- **Then fix the fault model.** The outside check moves the grasp point, not the camera, so camera shift and parking error are the same fault there (`scripts/phase4/outside/README.md`). In the study, a camera shift moves the rendered camera while perception keeps its stored pose.

## 1. Faults, tests and repairs
Onset is gradual: severity ramps from 0 to its level over 200 picks, then holds [A]. Each fault has 3 severities. We also test the 6 pairs at middle severity, and "no fault, harder objects": the object mix shifts toward EGAD grasp-difficulty letters F–G.

| Fault | How simulated | Severities, and source for size | Test that reveals it | Repair |
|---|---|---|---|---|
| Camera shift | Move `OverheadCamera` 5, 10, 17 mm (plus a small tilt); perception uses the old pose | [A]. **We found no published measurement of camera-mount drift in mm.** 17 mm is from the outside check [O] | T1: a fiducial on the bin rim, checked in every pick image (free). T2: render the arm at 3 poses and compare with the depth image | Re-estimate the camera pose from arm views (EasyHeC-style: 0.206 cm after 5 views on a synthetic xArm [P]) |
| Parking error | Offset the AGV park pose (x, y, yaw) by 3, 8, 17 mm | 3 and 8 mm near KMR iiwa repeatability (about 2.5 mm in practice, under 7 mm [P, snippet only]); 17 mm [A] | T3: touch the rim fiducial with the finger tip (robot-to-bin). Also: T2 changed but T1 unchanged | Re-dock, or apply the measured offset to arm targets |
| Weak grip | `finger_force_n` 20 N → 10, 2.5, 1 N | 20 N is the code default; /8 and /20 are from the outside check [O]. **No published force-loss data found** | T4: squeeze a reference block and read the finger joint force | Restore force (service) |
| Worn fingers | `finger_friction` 1.0 → 0.7, 0.5, 0.33 | [A]. In non-robot studies dust roughly halves dry rubber friction [P]; no gripper-pad measurement found | T5: lift a reference object and tilt or shake it until it slips; needs T4 to separate it from weak grip | Replace the pads (plus more force as a stop-gap) |
| Harder objects (no fault) | Object mix shifted to EGAD F–G | — | T6: 5 picks of reference objects with known healthy success | None; flag it and stop |

**Test noise:** every test runs 20 times per condition in simulation; the results become likelihood tables [M, to be measured]. **Durations** [A]: T1 0 s, T2 20 s, T3 30 s, T4 15 s, T5 30 s, T6 60 s (5 × 12 s). A successful pick takes 12 s [M]. Repairs [A]: camera 60 s, re-dock 60 s, force or pads 600 s.

## 2. Method and comparisons
**Detection, shared by all methods except scheduled recalibration:** a Bernoulli CUSUM on pick success, tuned to at most 1 false alarm per 8 h shift on healthy runs [A].

**Method (M):** a belief over causes (single, pairs, none) updated from signals each pick already gives (outcome type, gripper closure width) and from the tests. Next test = the largest expected drop in cost (misrepair + picks lost) per second of test. M stops testing when acting now is expected to cost less than one more test. It then repairs and checks the next 20 picks; if picking has not recovered, it keeps diagnosing.

**Comparisons:**
- **B1 guess from failure logs:** naive Bayes on outcome types; repair the most likely cause; no tests.
- **B2 run every check in a fixed order** (T1–T6), then repair every cause flagged.
- **B2′ fixed order that stops at the first positive** (added; see the warning below).
- **B3 recalibrate on a schedule:** camera and re-dock every 8 h, gripper service every 40 h [A]; no detection.
- **B4 simple probability:** next test = the largest entropy drop, every test costed equally, perfect sensing assumed. This is close to Habering 2021.

**Measures per 8 h shift** (2,400 picks at 12 s [C]): correct cause (for pairs, both); false alarms per shift; downtime (test plus repair time); picks lost against a healthy run with the same seed; success over 50 picks after repair against healthy.

**Stop rule (owner's):** continue only if M's downtime is at most 0.70 × B2's, with accuracy no worse: the lower 95% bound of the accuracy difference must be at least −3 points [A: margin to confirm].

**Warning, a decision for you:** the 30% cut against B2 is almost free. On the assumed durations with error-free tests, B2 costs 155 s of testing. Simply stopping at the first positive (B2′) averages 77 s over the five single causes, a 50% cut [C]. So passing this rule shows little. Recommendation: keep it, and also pre-register M against B2′ and B4, the comparisons that test the idea itself.

## 3. One-day check: is the 30% possible at all?
1. Reproduce the outside check (§0): about 0.5 h [C].
2. Add the real camera-shift model and tests T1–T6 (code; about half a day [A]).
3. Measure test noise: 6 tests × 14 conditions (healthy, harder objects, 12 single faults) × 20 repeats = 1,680 runs. At 1–5 attempt-equivalents per run: 1.3–6.6 h [C].
4. Compute expected downtime and accuracy exactly for B2, B2′, B4 and M from these tables (minutes; no closed-loop runs).
5. **Go** if M ≤ 0.70 × B2 at equal accuracy, and M beats B2′ and B4 by a margin you set before step 4. Otherwise stop.

## 4. Main study and run times
- **Outcome tables:** 20 conditions (healthy, harder objects, 12 single, 6 pairs) × 480 scenes = 9,600 attempts, about 7.6 h [C]. Episodes then resample from these tables and the test tables. A ramp between severities uses the nearest measured level [A].
- **Episodes:** 30 seeds × 20 conditions × 6 methods run in seconds to minutes of Python. Tuning and evaluation seeds are separate; 95% intervals; Holm correction across the pre-registered comparisons.
- **Total:** about 10–15 h of CPU over 2 nights. One job at a time, single thread, with pauses above 75 °C.

## 5. Learning on the job (plan only)
1. **What is learned, per robot:** how often each fault occurs (Dirichlet counts), how reliable each test is (Beta per test and cause), and which test to run next. **Feedback:** only whether picking recovers over 20 picks after a repair. A repair that recovers picking marks its cause as the episode's soft label; one that does not rules its cause out. The true cause is used only for scoring. Precedent: Heckerman 1995 and Chen et al. (UAI 2017), both outside robotics [P].
2. **Method:** Bayesian updating plus Thompson sampling: sample a model from the posterior, then pick the test that is cheapest in expectation under that sample. Deep learning is considered only if, at fault 50, the gap between the learner and the oracle is still at least 10% of the no-learning downtime [A].
3. **Main chart:** downtime per fault against faults seen (1 to 50), averaged over 200 simulated robots, each with a fault mix drawn from Dirichlet(0.5) [A], with 95% bands.
4. **Lines:** learner; the same method with fixed probabilities (no learning); B2; an oracle that knows the true fault frequencies from the start (best possible).
5. **Stress tests:** wrong feedback (the recovery verdict flipped 10% and 20% of the time [A]); a fault mix redrawn at fault 25 (learner with and without forgetting); equally common faults, where learning the order should help little. This is a negative control: if the learner gains much there, something is wrong.
6. **Stop rule (owner's):** keep learning only if, at fault 20, it cuts downtime by at least 15% against no learning. Otherwise keep M without it. **Expected size** [C, from the assumed durations]: when one fault dominates (e.g., worn fingers), knowing it first cuts isolation time from 95 s to 45 s (−53%). With equal frequencies the cut is about 0. So the 15% bar depends on how skewed real fault mixes are, and **we found no published fault-frequency data for picking cells.**
7. **Cost:** episodes resample the existing tables, so there are no extra physics runs.

## 6. Side-by-side demo
Two PyBullet GUI windows on the display (not under `xvfb-run`), started together with the same seed and the same hidden fault (camera shift ramping to 10 mm from pick 50) [A]. Left: no method; success falls and stays down. Right: CUSUM alarm, visible test motions (arm-in-view poses, rim touch), repair, recovery. On-screen text: picks, rolling success, belief bars, downtime clock. About 200 picks at about 3 s each, so about 10 min [C]. Each window is recorded with PyBullet's MP4 logger and the two are joined side by side with ffmpeg.

## 7. Where the data comes from

| Number | Value | Type |
|---|---|---|
| Healthy and fault success rates | 0.750 / 0.429 / 0.417 / 0.667 / 0.464 / 0.524 / 0.321 | [O] simulated by the owner; raw rows committed, not yet rerun |
| Arm-view check: grasp error 37 → 0.6 mm median | — | [O] owner's outside check; **no files in the repo**; assumed a perfectly known camera and arm |
| Pick time 12 s; 2.8 s of CPU per simulated attempt | — | [M] frozen results / [C] |
| Default grip force 20 N, friction 1.0 | — | code defaults (simulated) |
| Camera-shift sizes 5/10/17 mm | — | [A] (17 from [O]); no published drift data found |
| Parking 3/8 mm | — | [P] snippet only (Hifi et al. 2025); 17 mm [A] |
| Force /2, /8, /20; friction 0.7/0.5/0.33 | — | [A] and [O]; dust halving friction [P, non-robot] |
| Test and repair durations, ramp length, CUSUM false-alarm target, schedule periods, Dirichlet(0.5), feedback error rates | — | [A] |
| Test noise, downtime, accuracy, picks lost | — | to be simulated [M] |
| EasyHeC repair accuracy 0.206 cm | — | [P] |

**Public real-robot datasets with grasp failures** (checked 2026-12-25):

| Dataset | Real robot, size | Failure labels | Hidden cause labelled? |
|---|---|---|---|
| ARMBench (Mitash et al., ICRA 2023; CC BY 4.0) | Amazon workcell, vacuum gripper; 235K+ picks; 19,303 defect images and 4,070 defect videos | nominal, multi-pick, package defect (open, deconstruction) | **No** |
| RoboFail (REFLECT, CoRL 2023) | UR5e, 30 real failures (plus 100 in simulation) | free-text explanations | **No** hardware or calibration cause seen |
| FAILURE (FINO-Net line; arXiv 2305.04639) | Baxter, 324 executions (pick and place 47) | Success, Collision, Miss, Overflow, Spill, Overturn | **No** |
| Supermarket-6DoF (arXiv 2502.16311, preprint) | 1,500 real grasps | binary success | **No** |

**We found no public real-robot dataset that labels the hidden cause of a grasp failure,** so cause labels must come from simulation, where they are known by construction, or from a hand-made real test.

**Optional real-robot test** (outside the sim-only rule; needs lab access, not confirmed):
- **Faults made by hand:**
  - camera shifted 5, 10 or 17 mm on a slotted mount, measured with calipers;
  - base (or bin-and-camera table) offset by spacer blocks;
  - grip force lowered in the gripper settings, if the gripper allows it;
  - finger pads covered with PTFE tape or dusted with talc, with friction checked by a spring-scale pull test.
- **Picks:** 32 per condition [C: detects 0.75 vs 0.45 at one-sided 5% with 80% power]. Healthy plus 4 faults at one severity = 160 picks, plus 6 tests × 5 repeats × 5 conditions = 150 test runs. At about 30 s per real pick [A], about one lab day.
- **Equipment:**
  - arm with a parallel gripper and adjustable force
  - overhead RGB-D camera on a rigid, slotted mount
  - calipers, spacer blocks (3–20 mm), AprilTag fiducial
  - PTFE tape or talc
  - spring scale or force gauge (0–50 N)
  - 10 rigid test objects
