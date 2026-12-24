# Crop, camera and wall checks: results (exploratory, pilot seeds only)

**Status:** EXPLORATORY, 2026-12-24. Every trial uses pilot seeds. The frozen pilot analysis `9f8628b` and its outputs are unchanged.
- **Plan and every dated change:** `crop_wall_checks_plan.md`. The go/no-go rule was replaced (17:53 IST) and step 3 clarified (17:59 IST) before any step-3 result existed. The main measure was changed at 18:21 IST, with the interim counts seen listed there.
- **Code:** `scripts/q8_crop_wall_trials.py` (trials), `scripts/q8a_crop_flaw.py` (geometry), `scripts/q8b_crop_wall_analysis.py` (analysis), `scripts/q8_run_all.sh` and `scripts/q8_run_confirm.sh` (stage chains).
- **Raw data:** `results/q8-crop-wall/`: `fix_trials.jsonl`, `fixe_trials.jsonl`, `first_trials.jsonl`, `cand_trials.jsonl`, `confirm_trials.jsonl`. Geometry: `crop_flaw.json`, `footprint.json`. Every number below is in `analysis.json`.
- **Intervals:** 95%, two-stage bootstrap over objects, then states or scenes within objects.

**Trials against the limits**

| Budget | Limit | Grasp trials | Plus state replays | Total |
|---|---|---|---|---|
| Steps 2–3 (b, c, d, (a) check, d first attempts, step-3 candidates) | 4,000 | 3,588 | 305 | 3,893 |
| Fix (e) (near, away, first attempts) | 1,000 | 656 | 304 | 960 |
| Step-3 confirmation | 800 | 488 | — | 488 |

- A state replay rebuilds a pilot post-failure state in physics and checks it against the recorded pose (0.1 mm, 0.1°).
- **Run window:** 16:48–20:42 IST, including the stop when the laptop was unplugged (`crop_wall_checks_plan.md`, 17:40).
- **Checks:** 0 error rows and 0 replay mismatches in all 5,341 rows. Setup (a) re-run on 20 states gave the pilot's outcome in 20 of 20. In step 3, all 100 scenes' candidates were rebuilt identically for the confirmation runs.

## Setups (GR-ConvNet; same network, depth image and noise seed)

| | Setup |
|---|---|
| a | The pilot's: camera 0.40 m above the bin, central 224 × 224 crop |
| b | Crop centred on the object, found from the depth image |
| c | (a) plus a wall check: a grasp is rejected if any arm link or gripper part comes within 3 mm of a wall, tested exactly in a kinematic copy of the arm, gripper and walls |
| d | (b) and (c) together |
| e | (d) with the camera at 0.495 m, so the image covers the inner bin plus 10 mm at a typical object top |
| hand-placed | The pilot's hand-placed grasp, one try per state. A reference, not a strict upper limit |

When no candidate passes the wall check, the setup falls back to the unrestricted best grasp. That happened in 23 of 456 trials (5%) each for d and e.

## 1. Step 1: the crop flaw is confirmed

**What the pilot's networks saw** (camera 0.40 m, 40° field of view, 300 × 300 image):
- GR-ConvNet used the central 224 × 224 crop. It reaches about ±106 mm at the floor. Its grasps never landed beyond 106 mm on either axis.
- GG-CNN2 used the full image: about ±142 mm at the floor and ±135 mm at an object top.
- The inner walls are at ±150 mm, so neither network ever saw a wall. Pixels outside the bin are set to the floor depth.

**Near-wall states (152, within 50 mm of a wall after the failure):**
- 129 have the object's centre beyond the crop's edge.
- **145 have part of the object outside the full 300 × 300 image.** On average about 21% of the object's mesh vertices fall outside.
- **Away states (227):** 17 have part of the object outside the image.
- **GG-CNN2 is affected too.** Its pilot retry success was 0.31 per try near a wall and 0.53 away.
- **GR-ConvNet:** 0.23 per try where the centre is beyond the crop, against 0.40 for the 23 near-wall states inside it.

**Initial placements:** no centre lies beyond the crop; the largest offset is 80 mm. In 18 of 480 scenes, part of the object reaches past the crop's edge.

## 2. Step 2: simple fixes

### 2.1 Main measure: paired change in near-wall success against (a)

Same 152 near-wall and 152 away states for every setup. Near-wall states have 2 repeats per setup, away states 1.

| Setup | Near-wall success | Near-wall change vs a | Away success | Away change vs a |
|---|---|---|---|---|
| a | 0.263 | — | 0.592 | — |
| b | 0.428 | **+0.164 [+0.053, +0.282]** | 0.592 | 0.000 [−0.119, +0.112]: can't tell |
| c | 0.237 | −0.026 [−0.085, +0.032]: can't tell | 0.572 | −0.020 [−0.055, +0.000]: can't tell |
| d | 0.520 | **+0.257 [+0.146, +0.377]** | 0.612 | +0.020 [−0.107, +0.136]: can't tell |
| e | **0.648** | **+0.385 [+0.271, +0.496]** | **0.730** | **+0.138 [+0.014, +0.261]** |
| hand-placed | 0.493 | — | 0.678 | — |

- **No fix lowers away success detectably.** The wall check alone (c) has a point estimate of −0.020, with an interval from −0.055 to 0.000.

### 2.2 Split into parts, by changes in near-wall success

| Part | Near-wall change | Away change |
|---|---|---|
| Crop, b − a | +0.164 [+0.053, +0.282] | 0.000 |
| Crop, d − c | +0.283 [+0.177, +0.390] | +0.039 |
| Wall check, c − a | −0.026 [−0.085, +0.032] | −0.020 |
| Wall check, d − b | +0.092 [−0.003, +0.188] | +0.020 |
| Camera, e − d | +0.128 [+0.013, +0.244] | **+0.118 [+0.007, +0.248]** |

- **The parts overlap and cannot be separated cleanly.** The crop gains more with the wall check (+0.283) than without it (+0.164). The wall check helps only with the centred crop (+0.092; its interval just touches 0), and not with the pilot's crop.
- **The camera's gain is not specific to walls.** It raises near-wall and away success by about the same amount.
- **The gap version** of the split (near minus away) is in `analysis.json` (`decomposition`) as a secondary table.

### 2.3 Share recovered and gap left

- **Share of a's near-wall drop (0.592 − 0.263 = 0.329) recovered**, counting near-wall gains only: b 50%, c −8%, d 78%, e 117%.
- **Gap left against a's away success (0.592):** d +0.072 [−0.072, +0.221]; e −0.056 [−0.192, +0.083]; hand-placed +0.099 [−0.065, +0.272].
- **Remainder after all fixes.** Under e, near-wall minus away success is −0.082 [−0.224, +0.076]. What remains can't be told from zero. It would include any wrist or gripper contact with the walls.

### 2.4 First attempts (100 scenes, 2 noise repeats per setup)

| Setup | Success | Change vs a |
|---|---|---|
| a | 0.725 | — |
| d | 0.765 | +0.040 [−0.054, +0.134] |
| e | 0.780 | +0.055 [−0.051, +0.172] |

Objects look about 20–22% smaller to the raised camera. No first-attempt loss from that can be detected, and no gain can be told from zero.

### 2.5 Setup chosen for step 3: e

The rule was fixed before step 2's results were read: the most expected successes per item over attempts 1 and 2, S = p1 + (1 − 0.731) × (0.401 × near + 0.599 × away). Scores: a 0.849, d 0.920, **e 0.967**.

### 2.6 Items per 8 h shift

**Model:** the renewal-reward model of `scripts/q6b_wall_curve.py`, with the pilot's durations, power and failure mix.
- **Assumptions [A]:** attempt 3 reuses each setup's attempt-2 rates; the pilot's near-wall share of 0.401 holds for every setup; the fixes take the pilot's perception time.
- **No compute time recorded in this run is used:** the CPU was shared with other work.
- **Pilot setup a:** 576 items (light robot), 784 (industrial). Abandonment 15.0%, so the cap is 16.0%.

**What the fixes alone gain:**

| Fix | Light | Industrial | Abandoned (cap 16.0%) |
|---|---|---|---|
| e on retries only | **+6.5% [+3.0, +11.6]** | **+6.0% [+2.8, +10.7]** | 10.7% |
| d on retries only | +3.4% [+0.7, +7.1] | +3.1% [+0.6, +6.5] | 12.5% |
| e everywhere | +9.5% [−3.6, +24.3] | +10.0% [−2.5, +24.1] | 14.0% |
| d everywhere | +6.9% [−4.3, +18.0] | +7.0% [−3.6, +17.7] | 13.0% |

**Room for a better grasp** (hand-placed reference):

| Hand-placed grasp used on | vs a, light | vs a, industrial | vs e, light | vs e, industrial |
|---|---|---|---|---|
| First attempt only | +19.8% [+6.5, +35.9] | +19.5% | **+11.5% [+2.7, +21.6]** | +10.4% [+2.2, +19.6] |
| Retries only | +4.1% [+1.2, +8.1] | +3.8% | −1.1% [−2.9, +0.1] | −1.0% |
| Near-wall retries only | +2.8% [+0.9, +5.3] | +2.5% | −0.7% [−1.6, −0.1] | −0.7% |
| Every attempt | +21.2% [+8.2, +36.8] | +20.7% | +10.7% [+1.4, +20.9] | +9.7% [+1.2, +19.1] |

Against setup e, the room is on the first attempt. On retries, e already matches or beats the hand-placed grasp.

## 3. Step 3: room for a better grasp choice on first attempts

**Scope:** first attempts only, where objects start at least 70 mm from every wall. Setup e throughout, wall check included. It says nothing about learning near walls.

**Design** (rule fixed at 17:53 IST, before any step-3 trial):
- **First runs:** 100 scenes, 10 candidates per scene from e's quality map, 2 runs each with small position and angle changes. 2,000 trials. They are used only to choose a grasp.
- **Picker:** the candidate with the most successes out of 2, ties broken by the network's ranking. **Baseline:** the network's top-ranked grasp.
- **New runs:** 4 per scene, with new changes shared by both grasps. In 78 scenes the picker chose the top-ranked grasp, so one run counted for both. 488 trials.

**Result (new runs only):**

| | Success per run (95%) |
|---|---|
| Baseline: top-ranked grasp | 0.778 [0.682, 0.868] |
| Picker's choice | 0.880 [0.804, 0.944] |
| **Gap** | **+0.103 [+0.042, +0.174]** |

**Other figures:**
- **Random-choice reference** (mean of all candidates' first runs): 0.622 [0.554, 0.688]. The network's ranking is worth about 16 points over a random candidate.
- **"Any of 10 succeeded twice", shown only as an example of the luck effect:** 0.94. If all 10 candidates were equally good, luck alone would give 0.905. This number is not room for learning.
- **The picker's own luck effect:** its choices succeeded 0.96 in the first runs that chose them and 0.88 in the new runs. The top-ranked grasp went from 0.805 to 0.778.
- **The picker is not perfect.** With 2 runs per candidate it sometimes chooses wrongly, so the true room could be larger. This is not used to change the decision.
- **The hand-placed grasp on the same 100 scenes:** 0.89 in its one try per scene. It is not paired with the new runs.

**Per object:** in `analysis.json` (`step3.per_object`). Of the 22 scenes where the picker chose another grasp, it did better in 16, worse in 2 and tied in 4. 15 of 48 objects have a positive gap, 2 a negative one (EGAD E6, F3, both −0.125), 31 none.

## 4. Step 4: go/no-go

**Rule** (owner, 17:53 IST): go only if the gap on the new runs is at least 10 points **and** its lower 95% bound is above 0.

**Result: GO by the rule.** Gap +10.25 points; lower bound +4.2.

**Heads-up: the ≥10-point part passed by one run.** These checks were added after the result was seen (post hoc, `step3_robustness_post_hoc`). They do not change the decision.
- The picker won 41 more of the 400 new runs than the baseline; 10 points needed 40.
- **Leaving out one object:** removing any one of 12 objects would put the gap below 10 points. The lowest is 8.7 points, without EGAD G0 (gap +0.875 on its 2 scenes). The highest is 10.7.
- **Object-weighted gap:** 10.4 points.
- **The lower-bound part is clear:** +4.2 points.
- **Reading:** there is room for a better choice among GR-ConvNet's own candidates on first attempts. Its size is uncertain, between about 4 and 17 points. Whether it is above or below 10 cannot be told from these data.

**In items per shift** (post hoc; not part of the rule; `step3_items_post_hoc`). Setup e on retries, as in §2.6:

| First attempt | Light | Industrial | Abandoned (cap 16.0%) |
|---|---|---|---|
| Top-ranked grasp (e) | 632 items | 862 items | 12.8% |
| Picker's choice | 697 items | 945 items | 5.9% |
| **Gain** | **+10.3% [+4.2, +18.3]** | **+9.5% [+3.7, +17.3]** | |

- **This is a reference, not a method:** the picker needs 2 physics runs per candidate.
- It is close to the hand-placed grasp on the first attempt (§2.6: +11.5% / +10.4% vs e).
- The step-5 plan (`scorer_plan_draft.md`) was not approved. *Later (2026-12-24 ~21:45 IST):* the owner's offline screen of the planned scorer, on these 2,000 first runs, was a **no-go**: −2.1 points against the needed +3 (`scorer_offline_check.md`). So a small screen did not show enough gain to justify a full test.

## 5. What this changes for the pilot's results

**The frozen numbers stay.** They apply to the pilot's perception setup:
- camera 0.40 m above the bin
- GR-ConvNet (H, Hm, and O offloaded) on the central 224 × 224 crop
- GG-CNN2 (L, Lm) on the full 300 × 300 image
- no wall check
- walls never in view

A dated correction is in `pilot_report.md` (header and §6) and `wall_effect_result.md`.

**After-failure results describe that setup, not GR-ConvNet or GG-CNN2 in general.** This covers:
- the retry and repeat results, switching and masking
- the hand-placed comparisons after failure
- the measured-rate gate versions
- the q5 rule predictions and the q6 near-wall analysis

**The near-wall drop after a failure is mostly the perception setup:**
- With all three fixes, the remainder can't be told from zero.
- GG-CNN2 was not re-run with fixes.

**First attempts are much less affected:** e − a = +0.055 [−0.051, +0.172].

**C1 (RQ1) is not re-run.** One exploratory pointer: against setup e, the hand-placed grasp adds nothing on retries (−1.1% / −1.0%). So fixing the perception setup leaves less room for escalating after a failure, not more.

## 6. Limits of these checks

- **Pilot seeds only, and post hoc.** The setups, the step-3 setup rule and the go/no-go rule were fixed before their results were read. The main measure was changed after interim counts of b, c and d had been seen (listed in the plan).
- **One network re-run.** GR-ConvNet only; GG-CNN2 was not re-run with fixes.
- **The camera fix is not specific to walls.** It changes the view everywhere, and its first-attempt effect can't be told from zero.
- **The wall check's fallback** was used in 5% of d and e trials.
- **The split's parts overlap** (§2.2).
- **Items per shift** use the pilot's near-wall share, durations and power, and assume the fixes take the pilot's perception time. No compute time from this run is used.
- **Step 3 covers first attempts only.** Learning near walls was not tested.
- **Simulation only:** PyBullet contact, rigid objects, synthetic depth noise, one gripper, one overhead camera.
