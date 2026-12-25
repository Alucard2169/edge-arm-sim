# Stage 2 plan: notice drift during normal picking and repair it before picks are lost

**Tags on every number:** [M] measured in our simulator, [O] owner's outside check, [P] published (`papers.md`), [C] calculated, [A] assumed.

## Change log
- **2026-12-25, first version** (`253d08c`): main goal was choosing tests faster; stop rule was a 30% cut in test time against running every check.
- **2026-12-25, dated change (owner), written before anything was run:**
  - **New main goal:** notice drift during normal picking and repair it before picks are lost. Choosing tests faster is now secondary: it saves only about 78 s per fault (155 s − 77 s, assumed durations [C]).
  - **New main measure:** good picks lost per fault.
  - **New signals:** the ones every normal pick gives, with noise.
  - **New baselines**, and a new go rule (§4) replaces the 30% test-time rule.
  - **New cases:** three drift speeds and the hard cases.
  - **The learning part is deferred** (§8).
  - The one-day check (§5) is approved, with its pass marks fixed here before any run.

- **2026-12-25, second dated change (owner), written before step (b) ran:**
  - **Corrected setup:** camera at 0.495 m (setup e), not the 0.40 m pilot camera, for steps b and c.
    - First check (b0), in the raw image before the bin mask: the inner bottom edges of the bin must be visible, including when an object covers part of them.
  - **Two position signals per pick, arm-to-camera and bin-to-camera:**
    - both shift by the same amount: camera moved;
    - only the arm shifts: parking error;
    - only the bin shifts: bin moved. This is a harmless case and must not trigger a repair.
  - **Time signal:**
    - an offset that stays the same across parking stops suggests the camera; one that changes at every stop suggests parking;
    - **20 picks per stop [A].**
  - **Shared repair for camera or parking:** correct the camera-to-arm position at once, without waiting to know which. Then:
    - for a camera fault, save the correction and flag the mount;
    - for parking, re-measure at every stop.
  - **Accuracy is reported twice:**
    - right repair: camera and parking count as one group. The 3-point rule of §4 applies to this one;
    - right cause: counted separately.
  - **New case:** camera moved and parked off at the same time.
  - **Fallback:** if the bin edges can't be measured reliably, use the time signal alone, then the marker-touch test only if still unclear. Report how often that is needed.
    - "Reliable" [A]: all 4 inner bottom edges found in at least 99% of healthy images, and the healthy bin-to-camera signal has SD ≤ 1.0 mm on each axis.

- **2026-12-25, third dated change (mine), after the first scene of step b and before step c ran:**
  - A moved bin is **not** harmless in setup e. The known-workspace mask is built from the stored camera and bin poses. A 10 mm bin move, or a camera move of 10 mm or more, leaves a strip of wall top unmasked, and GR-ConvNet then grasps the wall (first scene: grasps at x ≈ 1.36 m, the wall is at 1.35 m).
  - The right response to a moved bin is to update the stored bin pose: a software step, 0 s [A]. It needs no camera-to-arm correction and no hardware repair.
  - In step c, the moved bin is scored that way. It stays outside the go-rule mean, as the owner defined it as a non-fault, and is reported separately.

- **2026-12-25, fourth dated change (owner): analysis only, written while step b ran and before any step-b result was read.**
  - **What had been seen:** only the first scene's 20 raw rows (EgadEvalF2), plus the grasp positions of the second scene's two healthy rows and its 3 mm camera row (EgadEvalA3). No rate, d′ or summary had been computed.
  - **Grip force does not count toward the gate.** In simulation it may just report the force limit we lowered. Weak grip must be seen through slip or finger width. Force results are shown beside the gate.
  - **Realistic error on the arm and bin positions [A]** (no published source used):
    - random error per pick of 0, 1, 2 or 5 mm per axis;
    - plus a slow wander of 0, 1 or 2 mm per axis that averaging can't remove. A position shift counts as seen only if it is also at least 3 × the wander;
    - **main setting: 2 mm random + 1 mm wander.**
    - Width and slip noise are also halved and doubled.
  - **Gate counts fault groups:**
    - position group (camera shift, parking error); grip group (weak grip, worn fingers);
    - a group passes if at least one of its faults is seen at a smaller size than the one where picks start failing.
    - At the main setting and without force: both groups pass, continue as planned; one passes, narrow the study to that group; neither passes, stop.
  - **Tolerance:** report how much position error the gate can take before it fails (grid above).
  - **Step c:** run at the main setting without force, with the perfect-signal version beside it as a best case (no added position error, force included). The rival B2 gets the same signals and noise. The wander is AR(1) with a 500-pick correlation time [A].
  - **Limitation:** a real gripper can weaken (worn parts, low air pressure) while still reporting normal force.

- **2026-12-25, fifth dated change (owner): step c only, written before step c ran (no step-c result seen).**
  - **Split.** The 42 objects are split into halves of 21 with a fixed seed; both scenes of an object stay together.
    - Built from one half: M's fingerprints, the noise estimates and position references, and the alarm thresholds of all methods. Scored on the other half, then the halves are swapped and the two averaged.
    - 20 random splits (seeds 1000–1019).
  - **The simple rivals get the same advantage** from the tuning half's fault data. B1's failure-rate shift is set from the faults' success drops. B2's CUSUM reference per signal is set to half the largest fault shift in its direction.
  - **False alarms:** all methods are tuned to the same rate on the tuning half. The actual rate is reported on the scoring half. If the rates differ by more than 20%, all thresholds are re-tuned on the scoring half's healthy picks only, and this is recorded.
  - **Go rule:** over the splits, M loses at least 30% fewer picks than the best rival on average, and fewer in at least 18 of 20 splits, with right-repair accuracy within 3 points. The best rival is chosen on the tuning half.
  - **Same-data scores** (tune and score on all 84 scenes) are reported beside it, to show the head start.
  - **Step b's gate uses all 84 scenes,** because it fits no method.

- **2026-12-25, owner: step c STOPPED FOR FUTILITY** (not a completed pre-registered test; recorded after the same-data result and 4 splits were seen).
  - NO-GO for the combined method M: on the same data (tuned and scored on the same 84 scenes) it lost 49.0 picks per fault, against 16.2 for B2 and 22.0 for B1. Splits 0–3 on new objects (partial, mean of 8 folds): B2 16.1 / M 64.1 with thresholds re-tuned on healthy picks, B2 14.6 / M 53.5 with healthy references also re-tuned (not used); without re-tuning, false alarms on new objects ran 0.6–316 per 24,000 picks for B2 (target 1); see `one_day_check.md`.
  - The simple alarms (B2) are kept as the method. They work in simulation only if the robot first records normal picks of the objects it will handle.
  - Grip faults (weak grip, worn fingers) move to future work. The re-tune change `2981080` was not used.
  - Results: `one_day_check.md`, `solved.md`. Real-data plan: `dataset_plan.md`.

## 1. Goal and measures
- **Main measure: good picks lost per fault**, from the start of the fault until recovery (repair done and confirmed).
  - Count: Σ over picks of (healthy success − actual success), plus all downtime converted to picks as (downtime s ÷ 12 s) × healthy success.
  - The 12 s per pick is [M] from `final_result.md`.
  - A fault never repaired counts its losses up to the horizon: full severity plus 2,400 picks, one 8 h shift [A].
- **Also reported:**
  - correct cause (top-1; for a fault the robot has never seen, the correct answer is "unknown, call a person");
  - false alarms per 2,400 healthy picks.

## 2. Signals from every normal pick (no extra motion)

| Signal | How measured in simulation | Added noise | Mainly moved by |
|---|---|---|---|
| Arm position in the camera image | At the end of the approach, the gripper's visible points in the depth image (sim depth noise, deprojected with the stored camera pose), minus the same points rendered at the pose the robot believes. Result: \|residual\| in mm | sim depth noise (1 mm white + 1 mm correlated) | camera shift, parking error |
| Bin position in the camera image | In the perception image (raw, before the bin mask), the inner bottom edges of the 4 walls, deprojected with the stored camera pose. Bin centre minus the stored bin centre, in mm | sim depth noise | camera shift, bin moved |
| Finger closing width | Opening after closing, minus the object width the network estimated | 0.5 mm [A] | off-centre grasps |
| Grip force | Finger joint force after closing | 0.5 N [A] | weak grip |
| Slip during lift | Object movement relative to the finger tips during the lift, capped at 50 mm | 1 mm [A] | weak grip, worn fingers |
| Pick outcome | success or failure | — | all faults |

- **Special tests only when the cause is unclear.** Arm position cannot tell a camera shift from a parking error: both move the arm in the image by the same amount. The world-fixed touch test T3 (30 s [A]) separates them.
- **One repair may fix both:** re-estimating the camera-to-robot pose from arm views corrects the pick offset of either fault.

## 3. Faults and cases
- **Single faults:**
  - camera shift (a real camera move: the rendered camera moves while perception keeps the stored pose);
  - parking error (the arm reaches the same base-relative pose from a base displaced by ε; modelled as moving the grasp target by ε);
  - weak grip (finger force 20 N lowered);
  - worn fingers (finger friction 1.0 lowered).
- **Fault sizes are assumptions and are swept**, because no published drift sizes were found (`papers.md`).
- **Drift speed:** full severity after 200, 1,000 or 5,000 picks.
- **Hard cases (main study):**
  - two faults at once;
  - a bumped camera (sudden: full severity at once);
  - harder objects with no fault (more EGAD grasp-difficulty letters F–G);
  - a fault the robot has never seen. Candidate: a bent finger or a depth-scale error, chosen before the run. There the right answer is "unknown, call a person".

## 4. Methods and the go rule
- **Baselines:**
  - **B0, no detection.**
  - **B1, pass/fail alarm plus every check:** a CUSUM on pick outcome, then T1–T6 run in full (155 s [A]), then repair.
  - **B2, the key rival:** one tuned CUSUM per signal, with a fixed repair per signal:
    - arm position → re-estimate the camera-to-robot pose;
    - grip force → restore force;
    - slip → replace pads;
    - width or outcome → run every check.
- **Method M:** one detector that adds up the evidence from all signals for each fault (a per-fault CUSUM on summed log-likelihood ratios, from measured signal distributions). It names the most likely cause and runs a special test only when two causes stay close (e.g., T3 for camera against parking). It answers "unknown" when no fault model fits. Then it repairs and confirms on 20 picks.
- **Equal false alarms:** every alarm set is tuned to 1 false alarm per 24,000 healthy picks (10 shifts) [A] on tuning seeds, and evaluated on separate seeds.
- **Go rule (replaces the 30% test-time rule):** go only if M loses at least 30% fewer picks than the best baseline, at equal false alarms, with accuracy within 3 points of that baseline. **If the simple alarms (B2) win, they become the method, and we say so.**

## 5. One-day check (approved; in this order; stop at the first failure)
**a) Reproduce, then separate the camera model.**
- Rerun `scripts/phase4/outside/fault_test.py` with only its paths changed (copy in `scripts/phase4/a_reproduce.py`). **Pass:** every one of the 7 rates is within ±0.09 of the committed values [C, set earlier]. Row-by-row agreement is also reported.
- Then add the real camera move. Sanity check: at 0 mm, perception must give exactly the recorded grasps of arm e.

**b) Each signal against fault size, healthy noise included.**
- **Scenes:** the 84 outside-check scenes, with 2 healthy repeats (two depth-noise seeds).
- **Sizes [A]:**
  - camera shift 3, 6, 10, 17 mm;
  - parking error 3, 6, 10, 17 mm (random direction per scene);
  - grip force 10, 5, 2.5, 1 N;
  - friction 0.7, 0.5, 0.33, 0.2.
- That makes 1,512 attempts, about 1.5 h [C].
- **Seen at size s:** some signal other than outcome shifts by at least 0.5 healthy standard deviations per pick, d′ ≥ 0.5. That is roughly 80 picks to alarm at 1 false alarm per 24,000 picks [C, CUSUM approximation 2·ln(24,000)/d′²].
- **Picks start failing at size s:** success drops by at least 5 points against the paired healthy pick (point estimate) [A].
- **Continue only if at least two faults fail within the tested range and are seen at a smaller size.**

**c) Picks lost for each method, then rule §4.**
- This is a calculation from the tables of b; there are no closed-loop physics runs.
- Severity ramps linearly over 200, 1,000 or 5,000 picks; the camera bump is sudden. Each pick draws signals from the nearest measured size at or below the current severity, and success is interpolated linearly [A].
- Each method's thresholds are tuned to equal false alarms on healthy draws.
- Downtime and repair times are as in the first version [A]: checks 155 s; camera 60 s; re-dock 60 s; force or pads 600 s. Special test T3 takes 30 s.
- **B1's checks are assumed always correct.** This favours the baseline.
- **Not in the one-day check:** pairs, harder objects and the unseen fault. They need the main study.

## 6. Main study and run times
- **Outcome and signal tables:** all single faults × sizes, 6 pairs, harder objects and one unseen fault. The 84 scenes become 480, about 15–20 h of CPU over 2–3 nights [C, at about 3.5 s per attempt including fork and rendering].
- **Episodes** resample the tables (minutes of CPU).
- Tuning and evaluation seeds are separate; 95% intervals; Holm correction across the pre-registered comparisons.
- One job at a time, single thread, pausing above 75 °C.

## 7. Side-by-side demo
- Two PyBullet GUI windows on the display, started together with the same seed and the same hidden fault (camera shift ramping to 10 mm from pick 50) [A].
- **Left, no detection:** success falls and stays down.
- **Right, M:** the alarm fires during normal picks, it shows the arm-in-image residual and the named cause, repairs, and recovers.
- On-screen counters: picks lost, rolling success, cause probabilities.
- About 200 picks at about 3 s each, so about 10 min [C]. Each window is recorded with PyBullet's MP4 logger, and the two are joined with ffmpeg.

## 8. Deferred: learning on the job (owner, 2026-12-25)
The learning part of the first version (`253d08c`, former §5) is saved for later and is unchanged there. It may return once §4 is settled.

## 9. Where the data comes from

| Number | Value | Type |
|---|---|---|
| Healthy and fault success rates | 0.750 / 0.429 / 0.417 / 0.667 / 0.464 / 0.524 / 0.321 | [O] simulated by the owner; raw rows committed, not yet rerun |
| Arm-view check: grasp error 37 → 0.6 mm median | — | [O] owner's outside check; **no files in the repo**; assumed a perfectly known camera and arm |
| Pick time 12 s; 2.8 s of CPU per simulated attempt | — | [M] frozen results / [C] |
| Default grip force 20 N, friction 1.0 | — | code defaults (simulated) |
| Camera-shift sizes 5/10/17 mm | — | [A] (17 from [O]); no published drift data found |
| Parking 3/8 mm | — | [P] snippet only (Hifi et al. 2025); 17 mm [A] |
| Force /2, /8, /20; friction 0.7/0.5/0.33 | — | [A] and [O]; dust halving friction [P, non-robot] |
| Test and repair durations, ramp lengths, false-alarm target, sensor noise added to width, force and slip, fault sizes | — | [A] |
| Signal shifts, success per size, picks lost | — | to be simulated [M] and calculated [C] (§5) |
| EasyHeC repair accuracy 0.206 cm | — | [P] |

**Public real-robot datasets with grasp failures** (checked 2026-12-25):

| Dataset | Real robot, size | Failure labels | Hidden cause labelled? |
|---|---|---|---|
| ARMBench (Mitash et al., ICRA 2023; CC BY 4.0) | Amazon workcell, vacuum gripper; 235K+ picks; 19,303 defect images and 4,070 defect videos | nominal, multi-pick, package defect (open, deconstruction) | **No** |
| RoboFail (REFLECT, CoRL 2023) | UR5e, 30 real failures (plus 100 in simulation) | free-text explanations | **No** hardware or calibration cause seen |
| FAILURE (FINO-Net line; arXiv 2305.04639) | Baxter, 324 executions (pick and place 47) | Success, Collision, Miss, Overflow, Spill, Overturn | **No** |
| Supermarket-6DoF (arXiv 2502.16311, preprint) | 1,500 real grasps | binary success | **No** |

**We found no public real-robot dataset that labels the hidden cause of a grasp failure,** so cause labels must come from simulation, where they are known by construction, or from a hand-made real test.
- **Correction (2026-12-25, dataset re-check, search log rows 62–66):** that sentence was too broad. FactoryNet / FactoryBench (arXiv 2605.09081, 2605.07675; preprints) label injected, discrete faults on real UR3 and KUKA arms, with time series only. We found no public real-robot picking dataset with camera images that labels hidden calibration or gripper-wear causes (camera shift, parking error, weak grip, worn fingers). See `dataset_plan.md`.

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
