# Crop, camera and wall checks: plan and dated changes (exploratory, pilot seeds only)

The owner's request (2026-12-24, after the near-wall pre-registration was put on hold) has five parts:
1. verify the crop flaw
2. test simple fixes, no learning
3. measure room for learning
4. a go/no-go decision
5. a step-5 plan only if go

**Limits:**
- 4,000 trials, plus up to 1,000 for fix (e) and up to 800 for the step-3 confirmation runs.
- Pilot seeds only. Everything is labelled exploratory.
- The 4-hour limit was waived by the owner on 2026-12-24 ("Run all, ~8.5 h").

**Code:**
- `scripts/q8_crop_wall_trials.py`: trials
- `scripts/q8a_crop_flaw.py`: crop and view geometry from pilot rows
- `scripts/q8b_crop_wall_analysis.py`: analysis
- `scripts/q8_run_all.sh` and `scripts/q8_run_confirm.sh`: stage chains
- **Output:** `results/q8-crop-wall/`

## Setups compared (GR-ConvNet, same network, depth image and noise seed)

| | Setup |
|---|---|
| a | As in the pilot: camera at 0.40 m, central 224 × 224 crop |
| b | Crop centred on the object, found from the depth image (padded with the known floor depth beyond the frame) |
| c | As (a), rejecting grasps where any arm link (wrist included) or gripper part would come within 3 mm of a bin wall. Exact test in a kinematic copy of the arm, gripper and walls |
| d | (b) and (c) together |
| e | (d) with the camera raised to **0.495 m**: the 300 × 300 image then covers the inner bin plus 10 mm (±160 mm) at the median object top, z = 55.4 mm. Physics unchanged |

**Rule for the setup used in step 3**, fixed before the step-2 results were read:
- **Candidates:** among the setups measured on first attempts (a, d, e).
- **Choice:** the one with the most expected successes per item over attempts 1 and 2.
- **Formula:** S = p1 + (1 − 0.731) × (0.401 × near + 0.599 × away).

## Dated changes

**2026-12-24 ~17:40 IST: pacing (owner).**
- **Old rule:** the run waited for AC power and stopped at 423 rows when the laptop was unplugged.
- **New rule:** pause only while on battery below 50%. The temperature rule (75/70 °C) is unchanged, now polled every 1 s.
- **Resume:** stage fix was resumed from its recorded rows. No trial was repeated.

**2026-12-24 17:53 IST: go/no-go rule for step 3 replaced (owner), before any step-3 trial was run or seen.**
- **What had been seen:** no step-3 result. The step-3 stage (`cands`) had not started; stage fix was at 514 rows.
- **Old rule, withdrawn:** go if "perfect picker (any of 10 candidates good, both runs succeeding)" minus "top-ranked" ≥ 10 points.
- **Why it was withdrawn:** with 10 noisy candidates, "any of 10" is high by luck alone.

**New rule:**
1. **First runs, used only to choose a grasp.** The current runs stay: 10 candidates per scene, 2 runs each.
   - **Picker's choice:** the candidate with the most successes out of 2, ties broken by the network's ranking.
   - **Baseline:** the network's top-ranked grasp.
2. **New runs.** Both grasps are run 4 more times per scene, with new small position and angle changes. The changes are the same for both grasps in a given run.
   - If the picker's choice is the top-ranked grasp, it runs once per change and the result counts for both.
   - At most 800 extra trials for 100 scenes.
3. **Scoring:** only the new runs count, as plain success per run.
   - Reported: the picker, the baseline and the gap.
   - Interval: 95%, resampled over objects and then scenes.
   - Results are also given per object.
4. **Go** only if the gap on the new runs is at least 10 points **and** its lower 95% bound is above 0. Otherwise no-go, with no further test.
5. **Other figures:**
   - **Random-choice reference:** the average success of all 10 candidates in the first runs.
   - **The old "any of 10" number:** reported only as an example of the luck effect, never as room for learning.
6. **The picker is not perfect.** With 2 runs per candidate it sometimes chooses wrongly, so the true room for learning could be larger. That is not used to overturn a no-go.
