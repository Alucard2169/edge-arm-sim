# One-day check: results (plan.md section 5)

Labels: [M] measured in simulation, [C] calculated from measured values, [A] assumed, [S] sourced. All runs are in the
corrected setup e (camera 0.495 m above bin A). Scenes are the 84 outside-check scenes (42 EGAD objects × 2).

## Step a: reproduce the outside check. PASS
- `scripts/phase4/a_reproduce.py` (fault_test.py with paths changed): 84/84 rows and 588/588 outcome cells are
  identical to `scripts/phase4/outside/fault_test_results.jsonl` [M]. All 7 rates differ by 0.000 [C].

## Step b0: bin edges in the raw image. Reliable
- Healthy: all 4 walls were found in 168/168 images, with 120 lines each [M]. The bin-to-camera SD is 0.056 / 0.064 mm
  (x / y) [M], with a fixed offset of (0.570, −0.567) mm [M] that is zeroed on healthy means.
- Camera moved 10 mm: the absolute error is 0.81 mm median, 0.90 mm p95 and 0.92 mm max [M], mostly that offset.
- Object pushed against a random wall (b0b): all 4 walls were found in 168/168 images. The covered wall had 102 lines
  at minimum (median 120). The shift against the healthy mean was 0.071 mm median and 0.176 mm max [M].

## Step b: signals against fault size. Gate: NARROW TO POSITION
**Run.** 20 conditions × 84 scenes gave 1,680 rows: 0 errors, 0 signal errors, and the perception output matched the
record in 84/84 healthy k = 0 rows [M]. Healthy success was 63/84 (k = 0, the same as the outside check) and 64/84
(k = 1), pooled 0.756 [M]. Statistics were first read at 16:54 on 2026-12-25 with `b_analysis.py` as committed in
`a32f292` (4th change). The gate uses all 84 scenes, not a split (owner, 5th change).

**Main setting** (position error 2 mm random + 1 mm wander per axis [A], base width and slip noise [A], no force).
"Seen" means |d′| ≥ 0.5 on an allowed signal and, for arm and bin, a paired shift ≥ 3 × the wander. "Fails" means a
success drop ≥ 5 points against the paired healthy pick (point estimate) [plan]. Drops are [C] from [M] outcomes,
with 95% bootstrap CIs.

| Fault | Size | Success | Drop [CI] | Seen by |
|---|---|---|---|---|
| Camera | 3 / 6 / 10 / 17 mm | .762 / .774 / .440 / .167 | −.01 / −.02 / **+.31** [.18,.44] / +.58 | – / **arm, bin** / arm, bin, width / arm, bin, slip |
| Parking | 3 / 6 / 10 / 17 mm | .738 / .690 / .679 / .417 | +.01 / **+.06** [−.02,.14] / +.07 / +.33 | – / **arm** / arm / arm, width, slip |
| Weak grip | 10 / 5 / 2.5 / 1 N | .857 / .786 / .667 / .464 | −.11 / −.04 / **+.08** [−.01,.18] / +.29 | – / – / – / **slip** |
| Worn fingers | μ 0.7 / 0.5 / 0.33 / 0.2 | .726 / .595 / .536 / .321 | +.02 / **+.15** [.05,.26] / +.21 / +.43 | – / – / **width, slip** / width, slip |
| Bin moved | 10 mm | .440 | +.31 [.17,.45] | bin, width, slip |
| Camera + parking | 10 + 10 mm | .381 | +.37 [.24,.50] | arm, bin, width, slip |

- **Position group passes**: the camera is seen at 6 mm (arm and bin), before picks start failing at 10 mm. Parking is
  seen at 6 mm, but its point drop at 6 mm is already 6 points (CI includes 0), so it does not pass on its own.
- **Grip group fails**: weak grip is seen only at 1 N (slip) but fails at 2.5 N. Worn fingers are seen at μ 1/3 but
  fail at 0.5. Without the force signal, neither grip fault is seen before picks are lost.
  - The cause is the large spread of healthy picks: closing width SD 14.0 mm and slip SD 13.4 mm [M], against 0.5 mm
    and 1 mm of added sensor noise [A]. Sensor noise is not the cause.
  - Most of the spread is within the same object, not between objects (post-hoc check below).
- Grip faults move to future work (owner's pass mark, below). Where the gate is concerned, the result stands.
- **Owner's gate: narrow the study to the position group** (camera shift, parking error; with camera + parking and
  bin moved as hard cases). Step c runs with `--group position`. M and B2 keep their grip hypotheses and alarms,
  so they can still raise wrong grip alarms.
- With force allowed, the gate would be "continue" (force d′ −2.25 at 10 N). With perfect signals plus force, also
  "continue", and camera and parking are both seen at 3 mm [C]. These are reported beside the gate only.

**Position-error tolerance** [C, grid sr {0,1,2,5} × sw {0,1,2} mm × width/slip noise ×{0.5,1,2}]:
- The position group passes for any random error up to 5 mm per pick when the slow wander is ≤ 1 mm per axis.
- At 2 mm wander the gate is "stop": the 3 × wander floor (6 mm) is not cleared until 10 mm, where picks already fail.
  So the tolerance is wander < 2 mm per axis (1 mm passes; nothing was tested between 1 and 2 mm).
- The width and slip noise grid (×0.5, ×1, ×2) could not test the grip result, so it is not a robustness check. The
  added noise (0.25–2 mm) is tiny next to the healthy spread (14.0 / 13.4 mm), so the grid gives the same gate at
  every noise level. The position-error part of the grid is a real test: there the added noise does change the gate.

**Post-hoc check: does knowing the object rescue the grip signals? FAIL** (owner, 2026-12-25; run after the gate was
read; no effect on the gate or step c; `scripts/phase4/b_grip_object_ref.py`, `results/phase4/b_signals/grip_object_ref.json`)
- Assumption [A]: the robot knows which object it is picking and has picked it before.
- Limit: only 2 scenes per object, so this is a hint, not a result.
- Pass mark, set before the run: at least one grip fault is seen before picks start failing. Otherwise grip faults go
  to future work and are not tried again.

Healthy spread split into parts [C, nested moment estimates over 41 complete objects × 2 scenes × 2 repeats, raw
values]. A "repeat" is the same scene again with only the depth-image noise changed, so the network can choose a
different grasp.

| Signal | Total SD | Between objects | Between scenes | Repeat |
|---|---|---|---|---|
| Closing width | 14.2 mm | 6.8 mm (23%) | 8.2 mm (33%) | 9.3 mm (43%) |
| Slip | 13.6 mm | 5.4 mm (16%) | 3.4 mm (6%) | 12.0 mm (78%) |

- Each pick was compared with the healthy value of the same object from its other scene, never the same scene.
- The healthy residual SD is larger than the plain spread (width 16.3 mm, slip 15.4 mm [C]): the reference adds its
  own between-scene and repeat spread, and the object part it removes is small.
- d′ falls slightly at every level (for example worn fingers μ 1/3: width −0.61 → −0.52, slip +0.86 → +0.75; weak grip
  1 N: slip +0.91 → +0.79) [C].
- The first sizes seen do not change: weak grip 1 N (fails at 2.5 N), worn fingers μ 1/3 (fails at 0.5).
- Neither fault is seen before failing, so the result is **FAIL**. Grip faults go to future work.

**Other measured findings**
- **A moved bin is not harmless in setup e.** Bin moved 10 mm: 37/84 succeed, with 21 timeouts [M]. Camera 10 mm:
  37/84 timeouts; 17 mm: 57/84 [M]. The cause is the mask built from stored poses, which lets grasps land on the wall
  (3rd change).
- **The arm signal is missing** when the gripper shows < 20 pixels: camera 10 mm 20/84, camera + parking 22/84, bin
  moved 15/84, camera 17 mm 2/84 [M]. Step c treats these picks as giving no evidence.
- **A weaker grip helped at 10 N**: 72/84 against 63/84 paired healthy, drop −0.107 [−0.18, −0.05] [M, C]. The cause
  was not studied.
- 156 rows have no closing record and 161 have no slip (attempts that never closed or never lifted) [M].

## Step c: picks lost per fault (position group). STOPPED FOR FUTILITY
The owner stopped step c on 2026-12-25 before the 20 splits and the BEST setting were run. **This is not a completed
pre-registered test.**

**Verdict: NO-GO for the combined method (M).**
- On the same data (tuned and scored on the same 84 scenes, which favours M), M lost 49.0 picks per fault. The simple
  alarms (B2) lost 16.2 and the pass/fail alarm (B1) lost 22.0 [C].
- Without camera + parking (post-hoc diagnosis, same data), M lost 11.4 against B2's 12.2: 7% fewer, not 30% [C].
- Camera + parking was partly a design artefact (see below).
- What was seen: 4 splits (v1, splits 0–3). The changed re-tune (v2) was not used for the verdict.
- **The simple alarms (B2) are kept as the method.**
- No detection (B0) loses 604 picks per fault. This assumes nobody notices the fault during the drift or for a full
  shift after it (2,400 picks, 8 h at 12 s per pick [A]).

**The simple alarms work only if the robot first records normal picks of the objects it will handle.**
- **Same data:** B2's 16.2 picks per fault was tuned and scored on the same 84 scenes.
- **New objects, no re-tune:** alarms set on one half of the objects and used on the other half gave false alarms of
  0.57 to 316 per 24,000 picks for B2 (target 1), 0 to 129 for B1 and 0.39 to 178 for M [C, 8 folds, splits 0–3].
- **Re-tuning on the new objects' healthy picks** brought the rates back near 1. The table gives picks lost after
  each kind of re-tune. Partial: only 4 of 20 splits ran.
- **Which alarm caused the false alarms was not recorded.** The files store only each method's total false-alarm rate.
  - B1 has only the pass/fail alarm, so its false alarms came from pick outcomes.
  - For B2 and M the files do not say which alarm fired.
  - Indirect hint only (`results/phase4/c_picks_lost/fa_cause_splits2_3.txt`, post hoc): the arm and bin references
    were the same in both halves (2.79 / 2.80 mm). The healthy failure rate, width and slip differed (failure 0.19–0.30,
    slip SD 11–15 mm). This points to the outcome, width and slip alarms, but it is not a record.

Splits 0–3 at MAIN, per fold (tune on one half, score on the other) [C].
- FA = false alarms per 24,000 healthy picks, measured on the scoring half; the target is 1.
- "Lost" = picks lost per fault, the mean over the position cases.
- v1 = thresholds re-tuned on the scoring half's healthy picks (the pre-registered rule).
- v2 = healthy references and thresholds re-tuned (the changed re-tune; not used for the verdict).

| Split.fold | FA before re-tune B1 / B2 / M | v1 FA after | v1 lost B1 / B2 / M | v2 FA after | v2 lost B1 / B2 / M |
|---|---|---|---|---|---|
| 0.1 | 0.33 / 5.02 / 4.28 | 0.84 / 1.19 / 1.07 | 8.4 / 9.3 / 45.3 | 0.86 / 1.20 / 1.09 | 7.3 / 9.1 / 42.9 |
| 0.2 | 2.35 / 1.93 / 0.55 | 1.05 / 1.10 / 0.93 | 29.7 / 23.1 / 56.2 | 1.10 / 1.18 / 1.01 | 31.6 / 32.6 / 61.4 |
| 1.1 | 0.00 / 6.50 / 2.61 | 0.85 / 0.89 / 0.94 | −9.6 / 8.3 / 39.0 | 1.00 / 0.87 / 0.96 | −21.0 / 2.3 / 41.4 |
| 1.2 | 86.0 / 66.7 / 5.66 | 0.88 / 0.77 / 0.73 | 78.8 / 24.9 / 90.1 | 0.90 / 0.85 / 0.71 | 23.7 / 18.9 / 65.5 |
| 2.1 | 0.00 / 6.46 / 0.43 | 1.13 / 1.09 / 1.20 | −8.2 / 17.2 / 55.2 | 1.01 / 1.06 / 1.20 | −22.9 / 14.5 / 68.7 |
| 2.2 | 92.3 / 316 / 178 | 1.04 / **87.8** / **29.2** | 72.2 / 12.3 / 104.6 | 0.91 / 0.90 / 0.89 | 29.4 / 12.8 / 39.6 |
| 3.1 | 129 / 106 / 89.1 | 0.96 / 1.56 / **6.49** | 104.3 / 28.3 / 82.4 | 1.07 / 1.10 / 1.11 | 31.3 / 19.8 / 56.3 |
| 3.2 | 0.00 / 0.57 / 0.39 | 0.99 / 0.78 / 0.97 | −16.9 / 5.4 / 39.9 | 0.94 / 0.74 / 0.99 | −34.9 / 6.4 / 51.8 |
| Mean of 8 folds | | | **32.3 / 16.1 / 64.1** | | **5.6 / 14.6 / 53.5** |

- In bold: v1 folds where false alarms stayed unequal after re-tuning (B2 at 87.8 had a hair trigger, which favoured it).
- **Negative values:** small camera shifts (3–6 mm) had slightly higher measured success than healthy picks (0.762 and
  0.774 against 0.756, within noise). A method that never acts on them "gains" picks over the long horizon. B1 does
  not act on them, which favours B1 and B0.

**Before the run.** A bug was found by reading the code before any step-c run and fixed in `1d51e0c`: p0 must be the
healthy failure rate, but `healthy_stats` returned the success rate, which gave B1's outcome CUSUM and M's outcome
term the wrong probabilities. A timed smoke test (one fold at MAIN) printed only timing and checks: 137 s per fold,
0 non-finite values. Its numbers went to a scratch file and were not read.

**Pre-registered same-data result at MAIN** (tuned and scored on the same 84 scenes; seen at about 17:05) [C]:
- Picks lost per fault: B0 604.2, B1 22.0, B2 16.2, M 49.0.
- Right repair: B1 0.70, B2 0.94, M 0.70. Right cause: B1 0.70, B2 0.76, M 0.74. Rival chosen: B2.
- The run was then stopped to check for a bug (owner's fail-fast rule) and resumed with no code change.

**Post-hoc diagnosis** (`scripts/phase4/c_diagnose.py`, `results/phase4/c_picks_lost/diagnose_same_data_MAIN.txt`;
written after the result above was seen; not part of the go rule; tuned and scored on the same 84 scenes) [C]:
- **No bug was found.** The code does what the plan says.
- **Camera alone and parking alone:** M and B2 are about equal. Picks lost per fault: camera ramps M −1.6 vs B2 −1.2;
  camera bump 4.1 vs 3.2; parking 26.8 vs 28.5. Over all cases except camera + parking: M 11.4 vs B2 12.2, which is
  7% fewer, not the 30% the go rule needs.
- **The whole gap is camera + parking:** M 43 / 200 / 964 vs B2 32 / 41 / 68 at ramps 200 / 1,000 / 5,000.
  - The cause is a design artefact. Camera + parking was measured at one size only (10 + 10 mm). Under the plan's
    rule (signals come from the most severe measured level not beyond the current severity), the signals stay
    healthy until the ramp ends, while success falls along the ramp.
  - Only outcome evidence exists until then. B2's outcome alarm runs every check, so it fixes the fault. M sends
    outcome evidence to the hypotheses whose fingerprints fail most (weak grip, bin moved), and their repairs do not
    fix the fault. M fixes it only at the end of the ramp, when the signals appear.
- **A real weakness of M:** it has no "unexplained failures, run every check" action.
- M often labels a camera shift "bin moved" (0 s, no fix) before labelling it right. The arm residual reads about
  0.93 × the camera move against 1.0 for the bin. This costs few picks here, because the camera does not fail
  before 10 mm.

**Second stop; re-tune change made but not used** (after the same-data result and splits 0–3 of v1 had been seen;
v1 is kept in `results_position_stopped_v1.json`).
- **What went wrong.** The two halves differ in healthy picks: failure rate 0.20 vs 0.29 in split 2, slip SD 11 vs
  15 mm [C]. Alarms standardized on the tuning half drift upward on the scoring half, and re-tuning thresholds alone
  could not equalize false alarms. In split 2, fold 2, after the re-tune: B1 1.0, B2 88, M 29 per 24,000 picks [C].
- **The change** (`2981080`): re-estimate the healthy references (means, SDs, healthy failure rate) from the scoring
  half's healthy picks, then re-tune the thresholds. The rival is chosen before the re-tune.
  - A check on the worst folds with no episodes (`scripts/phase4/c_fa_check.py`) [C]: 92 / 316 / 178 became
    0.91 / 0.89 / 0.89, and 129 / 106 / 89 became 1.07 / 1.10 / 1.11.
  - One fold ended at 0.90 / 0.86 / 0.72, outside 20%.
- **The v2 rerun** with this change was stopped by the owner after 12 MAIN splits.
  - At the time, only the v2 same-data line (tuned and scored on the same 84 scenes: M 48.6, B2 16.2) and the log lines for splits 0 and 9 were seen.
  - Splits 0–3 were then read from the file at the owner's request (table above).
  - Splits 4–11 were not read. They are kept in `results_position_stopped_v2_retune_not_used.json`.
- The change is **not used** for the verdict.

## Limitations
- Force in simulation reads back the limit we set, so it was excluded from the gate. A real gripper can weaken while
  still reporting normal force; force evidence from simulation would overstate a real robot.
- Position noise and wander are assumed [A]; no published size for camera-mount drift was found.
- One camera direction ((−1, −1)/√2); no tilt; parking is modelled as a target shift (the robot believes ε = 0).
- 84 scenes from one object set (EGAD); one bin; one camera height.
- The "fails" rule uses a point estimate on 84 paired picks; the CI of a 5-point drop is about ±8 points.
- Step c numbers by fault kind come from a post-hoc diagnosis on the same data (100 episodes per cell), not from splits.
- "Picks lost" can be negative when a fault does not hurt; never acting on such faults is rewarded (see the table).
- No detection (B0, 604 per fault) assumes nobody notices for a full shift.

## Future work (owner, 2026-12-25)
- Weak grip and worn fingers: with width and slip, neither is seen before picks start failing, and a same-object
  reference did not help. Not to be tried again in this form.
- How many normal picks of new objects the simple alarms need before their false alarms reach the target.
- Whether alarms on arm and bin position alone avoid the new-object problem.
