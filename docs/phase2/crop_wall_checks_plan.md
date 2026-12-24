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

**2026-12-24 17:59 IST: clarification of step 3 (owner), recorded before any step-3 result.**
- **What had been seen:** no step-3 result; the step-3 stage had not started. Stage fix was at about 700 rows.
- **Unchanged:** the test and the go/no-go rule. No near-wall trials are added.

**1. What step 3 measures.** Room for a better grasp choice on **first attempts**, where objects start at least 70 mm from every wall. It says nothing about learning near walls.

**2. Why it is not extended to near walls.** We checked the owner's figures against the pilot shift model: the renewal-reward model of `scripts/q6b_wall_curve.py`, 8 h, primary GR-ConvNet, at the pilot's 40.1% near-wall share. Gains in items per shift over retrying GR-ConvNet:

| Hand-placed grasp used on | Light | Industrial |
|---|---|---|
| Retries only | +5.0% | +4.6% |
| Near-wall retries only | +2.6% | +2.4% |
| Every attempt | **+17.0%** | **+15.9%** |
| The first attempt only | +13.7% | +12.9% |

- **The owner's figures hold:** about 5% on retries against about 16% on every attempt. Near-wall retries are about half of the 5%.
- **Assumptions:**
  - The hand-placed first attempt uses 404/480 = 0.842, with its lost share pooled over all hand-placed failures (76/223).
  - Its attempt 3 reuses the attempt-2 rates.
  - After a hand-placed failure, the near-wall share is the same as after a GR-ConvNet failure.
- **The hand-placed grasp is a reference, not a strict upper limit.** *(Corrected 2026-12-24: the first version of this line said "the networks succeeded in 116 of the 147 states where it failed". That compared any success in 24 network tries with 1 hand-placed try.)*
  - **Per try:** where its single try failed, the networks succeeded on 1,050 of 3,528 tries (0.30) after failure.
  - **Over all post-failure states:** it succeeds 0.612 per try, against the networks' 0.34–0.50 (pilot report §3.4).

**2026-12-24 18:10 IST: additions from the owner (no new trials).**

**1. The "116 of 147" claim** is replaced by per-try rates, as above, in the pilot report, the decision note and the thesis outline.

**2. Items-per-shift room after the fix stage.** The room for a better grasp (hand-placed reference) is computed on the first attempt, on retries, on near-wall retries and on every attempt.
- It is computed against **both** the pilot setup (a) and the best fixed setup.
- Also reported: the gain from the fixes alone, in items per shift on both robots, with 95% intervals (two-stage bootstrap over objects) and the abandonment limit (pilot HHH + 1 point).
- **Code:** `scripts/q8b_crop_wall_analysis.py`, section "items".
- **Assumptions [A]:**
  - attempt 3 reuses each setup's attempt-2 rates
  - the pilot's near-wall share (0.401), durations and power figures are used for every setup

**3. Compute times.** The literature-review agents share the CPU with the trials. So **no inference or compute time recorded during this run** (`infer_s`, wall-check time) is used for any speed or energy figure.
- The fixes' perception time is taken as equal to the pilot's [A], and stated as such.

**3. If no-go:** the learning work stops. The report says: "we found too little room on first attempts; learning near walls was not tested". This goes under future work.

**4. If go:** in the step-5 plan, the scorer handles grasp choice and the fixed wall check handles walls.
- The wall-distance inputs are removed from the scorer.
- No claim is made that learning helps near walls.
- The same wall check is applied to every method compared.

**5. Near-wall results** are reported only from the fix stage: how much of the drop the crop, the camera and the wall check recover, and what remains.

**2026-12-24 18:21 IST: main measure changed (owner). Analysis only, no new trials.**

**Interim counts seen before this change** (all from stage fix, setups b, c, d only):

| When | Near-wall success | Away success |
|---|---|---|
| ~70 rows | b 0.42 (12 trials), c 0.50 (10), d 0.60 (10) | b 0.62 (8), c 0.25 (8), d 0.62 (8) |
| 261 rows | b 0.39 (36), c 0.31 (36), d 0.56 (36) | b 0.59 (34), c 0.45 (33), d 0.61 (33) |
| 423 rows | b 0.41 (70), c 0.33 (70), d 0.47 (70) | b 0.63 (43), c 0.51 (43), d 0.60 (43) |

- **Wall check on unchecked (b) grasps, at 261 rows:**
  - near: flagged 5/19 (0.26) against not flagged 9/17 (0.53)
  - away: flagged 0/3 against not flagged 20/31
- **Also seen:** the 12-trial smoke run (scratchpad) and the 3-state checks of a–d.
- **Not seen:** no paired comparison with (a), no result for (e), no first-attempt result and no step-3 result.

**New main measure:**

**1. Near-wall change.** For each fix, the paired change in near-wall success on the same 152 states, with a 95% interval: b − a, c − a, d − a and e − a.

**2. Away change, always beside it.** The same paired change on the 152 away states.
- If a fix lowers away success, the report says so plainly.
- If the interval is wide, it says the data can't tell.

**3. The split into parts uses changes in near-wall success, not changes in the gap:**
- crop: b − a and d − c
- wall check: c − a and d − b
- camera: e − d

The gap version (near minus away) is kept as a secondary table.

**4. Share of the drop recovered.** The gain in near-wall success divided by the original drop of (a), which is a's away success minus a's near-wall success. A fix gets no credit for lowering away success.

**5. Gap left.** The near-wall gap that remains, measured against a's original away success, with the hand-placed grasp as reference.

**6. Unchanged:** the rule for choosing the step-3 setup. It already uses near-wall and away success separately.

**Code:** `scripts/q8b_crop_wall_analysis.py`. It runs automatically after the fix and first-attempt stages.

**2026-12-24 ~20:50 IST: post hoc additions after the step-3 result was seen. Analysis only; no trials; the decision is unchanged.**
- **Robustness of the go** (`step3_robustness_post_hoc` in `analysis.json`):
  - net runs won by the picker
  - leave-one-object-out gap
  - object-weighted gap
  - first runs against new runs
- **Items per shift, picker against top-ranked on the first attempt** (`step3_items_post_hoc`): setup e on retries, same model as above.
- **The hand-placed grasp's first-attempt success** on the 100 step-3 scenes: 0.89, one try each.
- **Results:** `crop_wall_result.md`. Step-5 draft: `scorer_plan_draft.md`.

