# Handoff log (phase 2)

This file only reports. It contains no instructions: instructions come only from the owner, in chat. The newest entry comes first. No passwords, keys or personal details are kept here (the repository is public).

---

## 2026-12-24 19:20 IST. Status: running (step 2 finished; step 3 started with setup e)

**Latest commit before this entry:** `2b291ff` (this entry is committed on top of it).

**Finished:**
- **Setup e:** 760 rows (`fixe_trials.jsonl`).
- **First attempts with d and e:** 400 trials (`first_trials.jsonl`).
- **Crop and view geometry:** `crop_flaw.json`.
- **Analysis:** `analysis.json` and `analysis_step2.log`.
- **Checks:**
  - 0 error rows and 0 replay mismatches.
  - Determinism 20 of 20.
  - The raised camera saw no robot body in the bin on any of the 304 states.
- **Wall check without a feasible grasp:** 23 of 456 trials each for d and e (5%). The setup then fell back to the unrestricted best grasp, as specified.

**Results** (exploratory; pilot seeds; 95% intervals from a two-stage bootstrap over objects, then states or scenes).

**1. Paired change in success against the pilot setup (a), on the same 152 near-wall and 152 away states (main measure):**

| Setup | Near-wall success | Near-wall change vs a | Away success | Away change vs a |
|---|---|---|---|---|
| a, pilot (central crop, camera 0.40 m) | 0.263 | — | 0.592 | — |
| b, crop centred on the object | 0.428 | **+0.164 [+0.053, +0.282]** | 0.592 | 0.000 [−0.119, +0.112]: can't tell |
| c, central crop + wall check | 0.237 | −0.026 [−0.085, +0.032]: can't tell | 0.572 | −0.020 [−0.055, +0.000]: can't tell |
| d, b + c | 0.520 | **+0.257 [+0.146, +0.377]** | 0.612 | +0.020 [−0.107, +0.136]: can't tell |
| e, d + camera at 0.495 m | **0.648** | **+0.385 [+0.271, +0.496]** | **0.730** | **+0.138 [+0.014, +0.261]** |
| hand-placed (reference; no camera) | 0.493 | — | 0.678 | — |

**2. Split by changes in near-wall success:**

| Part | Near-wall change | Away change |
|---|---|---|
| Crop, b − a | +0.164 [+0.053, +0.282] | 0.000 |
| Crop, d − c | +0.283 [+0.177, +0.390] | +0.039 |
| Wall check, c − a | −0.026 [−0.085, +0.032] | −0.020 |
| Wall check, d − b | +0.092 [−0.003, +0.188] | +0.020 |
| Camera, e − d | +0.128 [+0.013, +0.244] | **+0.118 [+0.007, +0.248]** |

- **The parts overlap and cannot be separated cleanly.**
  - The crop's gain is larger with the wall check (+0.283) than without it (+0.164).
  - The wall check helps only with the centred crop (+0.092; its interval just touches 0) and not with the pilot's crop (−0.026).
- **The camera's gain is not specific to walls.** It raises near-wall and away success by about the same amount.
- **Share of a's near-wall drop (0.329) recovered**, by near-wall gain only:
  - b: 50%
  - c: −8%
  - d: 78%
  - e: 117%
- **Gap left against a's away success (0.592):**
  - d: +0.072 [−0.072, +0.221]
  - e: −0.056 [−0.192, +0.083]
  - hand-placed: +0.099 [−0.065, +0.272]
- **Remainder after all fixes.** Under e, near-wall minus away is −0.082 [−0.224, +0.076]: what remains can't be told from zero. That remainder includes any wrist or gripper contact with the walls. The gap version of the split is in `analysis.json` as a secondary table.

**3. First attempts (100 scenes, 2 noise repeats each):**

| Setup | Success | Change vs a |
|---|---|---|
| a | 0.725 | — |
| d | 0.765 | +0.040 [−0.054, +0.134] |
| e | 0.780 | +0.055 [−0.051, +0.172] |

No first-attempt loss from objects looking smaller under the raised camera can be detected. A gain can't be told from zero either.

**4. Setup for step 3 (rule fixed in advance): e.** Expected successes per item over attempts 1 and 2:

| Setup | Score |
|---|---|
| a | 0.849 |
| d | 0.920 |
| e | 0.967 |

**5. Objects outside the picture** (camera 0.40 m; collision-mesh vertices projected; `crop_flaw.json`):
- **Near-wall states (152):**
  - 129 have the object's centre beyond the 224 crop's edge (±106 mm at the floor).
  - **145 have part of the object outside the full 300 × 300 picture**; on average about 21% of the object's vertices fall outside.
- **Away states (227):** 17 have part of the object outside the picture.
- **This affects GG-CNN2 too.** In the pilot, its near-wall retry success was 0.31 per try, against 0.53 away. GR-ConvNet's was 0.23 for states whose centre is beyond the crop, against 0.40 for the 23 near-wall states inside it.
- **Initial placements:** no centre is beyond the crop; the largest centre offset is 80 mm. In 18 of 480 scenes, part of the object reaches past the crop's edge.

**6. Items per 8 h shift.** Same model as before, with the pilot's durations and power. No compute time from this run is used.
- **Assumptions [A]:** attempt 3 reuses each setup's attempt-2 rates; the near-wall share is the pilot's 0.401.
- **Pilot setup a:** 576 items (light robot) and 784 (industrial). Abandonment is 15.0%, so the cap is 16.0%.

**What the fixes alone gain:**

| Fix | Light | Industrial | Abandoned (cap 16.0%) |
|---|---|---|---|
| e on retries only | **+6.5% [+3.0, +11.6]** | **+6.0% [+2.8, +10.7]** | 10.7% |
| d on retries only | +3.4% [+0.7, +7.1] | +3.1% [+0.6, +6.5] | 12.5% |
| e everywhere | +9.5% [−3.6, +24.3] | +10.0% [−2.5, +24.1] | 14.0% |
| d everywhere | +6.9% [−4.3, +18.0] | +7.0% [−3.6, +17.7] | 13.0% |

All of these meet the cap.

**Room for a better grasp** (hand-placed reference):

| Hand-placed grasp used on | vs a, light | vs a, industrial | vs e, light | vs e, industrial |
|---|---|---|---|---|
| First attempt only | +19.8% [+6.5, +35.9] | +19.5% | **+11.5% [+2.7, +21.6]** | +10.4% [+2.2, +19.6] |
| Retries only | +4.1% [+1.2, +8.1] | +3.8% | −1.1% [−2.9, +0.1] | −1.0% |
| Near-wall retries only | +2.8% [+0.9, +5.3] | +2.5% | −0.7% [−1.6, −0.1] | −0.7% |
| Every attempt | +21.2% [+8.2, +36.8] | +20.7% | +10.7% [+1.4, +20.9] | +9.7% [+1.2, +19.1] |

- **Against setup e, the room is on the first attempt.** On retries, e already matches or beats the hand-placed grasp.

**Heads-ups:**
1. **The pilot results apply to its own setup.** Every pilot number for GR-ConvNet's retries and masks comes from the central-crop, 0.40 m setup. That includes the retry, switch and mask results, offloading's assumed retry rates, the q5 rule and the q6 wall curve. With setup e, the near-wall drop is gone within the noise. A dated correction to the pilot report will be written at the end, keeping the frozen numbers.
2. **The camera fix is not specific to walls**, and its first-attempt effect can't be told from zero. It was chosen for step 3 by the rule fixed in advance.
3. **The wall check found no feasible grasp in 5% of d and e trials**, so those trials used the fallback grasp.

**Running now:**
- the step-3 candidate test with setup e: 2,000 trials, about 1.5–2 h
- then the confirmation: up to 800 trials

**Decisions needed now:** none. The next decision is step 3's go or no-go.

---

## 2026-12-24 18:35 IST. Status: running (fix stage finished)

**Latest commit before this entry:** `c3bb81a` (this entry is committed on top of it).

**Fix stage finished at 18:30 IST.**
- **Size:** 1,693 rows: 304 state replays plus the trials of setups b, c and d. 1,270 of them were run after the resume.
- **Checks:**
  - 0 errors and 0 replay mismatches.
  - Determinism: (a) was re-run on 20 states and gave the same outcome as the pilot in **20 of 20**.
- **Raw data:** `results/q8-crop-wall/fix_trials.jsonl`
- **The setup-(e) check passed.**
  - At 0.495 m, no robot body is visible inside the bin.
  - Objects cover about 2,000–2,200 pixels.
  - Raised-camera grasps land 6–13 mm from the object centre on the checked states.

**Fix-stage point estimates** (exploratory; pilot seeds; the 95% intervals come from the full analysis after the first-attempt stage):

Success on the 152 near-wall states and the 152 away states:

| Setup | Near-wall | Paired change vs a, near | Away | Paired change vs a, away |
|---|---|---|---|---|
| a, pilot (central crop) | 0.263 | — | 0.592 | — |
| b, crop centred on the object | 0.428 | **+0.164** | 0.592 | 0.000 |
| c, central crop + wall check | 0.237 | −0.026 | 0.572 | −0.020 |
| d, b + c | **0.520** | **+0.257** | 0.612 | +0.020 |
| hand-placed grasp (reference; no camera) | 0.493 | — | 0.678 | — |

- **Share of a's original drop recovered.** The drop is 0.592 − 0.263 = 0.329.
  - b: 50%
  - c: about −8%
  - d: 78%
- **The wall check needs the centred crop.**
  - With the pilot's central crop, the wall check alone does not help near the walls (c − a = −0.026).
  - With the centred crop it adds +0.092 (d − b).
  - Reading: it can only steer grasps the network can see.
- **Setup c on away states.** The early hint that it lowers away success (0.51 at 43 trials) has not held up: the point estimate is −0.020. Whether this is distinguishable from 0 awaits the interval.
- **d against the hand-placed grasp.** d's near-wall point estimate (0.520) is at the hand-placed grasp's level (0.493). Away from the walls the hand-placed grasp is still higher (0.678 against 0.612).
- **These are interim.** The camera part (e − d), the first-attempt cost of each setup and every interval are still to come.

**Running now:** setup e on the same states (about 760 rows), then first attempts with d and e (400 trials), the analysis, the step-3 candidates and the step-3 confirmation.

**Literature review delivered:** `reports/Edge offloading and grasp recovery.md`. Six strands; notes in `research_notes/Edge offloading and grasp recovery/`.
- **Coverage:** 136 citations, each with its access label, and about 117 web searches, including 25 pre-2015 checks.
- **Rules applied:**
  - Gaps are stated as "not found in these searches", and none rests on a preprint alone.
  - No new directions are proposed.
  - No speed or energy figure from this run is used.
- **Corrections it surfaced, now applied:**
  - Danielczuk et al. (CASE 2018): the "24%" is an absolute gain of 0.24 in grasp confidence, not a 24% rise in success. Corrected in `lit_table.md`, `search_log.md` and `wall_effect_result.md`.
  - Raising the camera from 0.40 m to 0.495 m makes objects about 20% (floor) to 22% (object top) smaller in pixels. My first estimate, 16%, was wrong; it appeared in no committed document.

**Heads-ups:**
1. **Analysis main measure changed by the owner (18:21 IST).** It is now the paired change in near-wall success, always reported beside the paired change on away states. The near-minus-away gap is secondary. The interim counts seen before the change are listed in `crop_wall_checks_plan.md`.
2. **"116 of 147" withdrawn.** It compared any success in 24 network tries with 1 hand-placed try. Replaced by per-try rates: 0.30 per try where the hand-placed grasp failed; 0.612 against 0.34–0.50 overall.
3. **Untested analysis code.** The two analysis scripts have not yet been run, to keep one CPU job at a time. If either fails, the chain stops before step 3, and I restart from that point.

**Decisions needed now:** none. The next decision is step 3's go or no-go.

---

## 2026-12-24 17:56 IST. Status: running

**Latest commit before this entry:** `778763d` (this entry is committed on top of it).

**What is running:** the exploratory crop, camera and wall checks, on pilot seeds only.
- **Plan and dated changes:** `docs/phase2/crop_wall_checks_plan.md`
- **Raw data:** `results/q8-crop-wall/*.jsonl`
- **Stage logs:** `results/q8-crop-wall/run_all.log` and `confirm.log`
- **Stage order:**

| # | Stage | Size |
|---|---|---|
| 1 | Fix stage: setups b, c, d on 152 near-wall and 152 away post-failure states | 1,692 rows including replays |
| 2 | A check of setup e | — |
| 3 | Setup e on the same states | about 760 trials |
| 4 | First attempts with d and e on 100 scenes | 400 trials |
| 5 | Crop and view geometry (`q8a`), then analysis (`q8b`), which picks the step-3 setup by the rule in the plan | — |
| 6 | Step-3 candidates | 2,000 trials |
| 7 | Step-3 confirmation under the owner's replaced go/no-go rule | ≤ 800 trials |
| 8 | Analysis | — |

**Progress:** the fix stage is at 591 of about 1,692 rows, with 0 errors and 0 replay mismatches. All other stages are queued.

**Main findings so far** (exploratory):

**1. Crop flaw: confirmed.**
- **The code:** in `scripts/q3_pilot_tree.py`, GR-ConvNet sees only the central 224 × 224 crop (pixels 38–261). The camera sits at 0.40 m, so this reaches about ±106 mm at the floor and about ±100 mm at a typical object's top.
- **The raw trials:** GR-ConvNet's grasps never go beyond 106 mm from the bin centre on either axis, and its pixel rows and columns span exactly 38–261. GG-CNN2 uses the full frame and reaches 124 mm.

**2. Camera limit.**
- The full 300 × 300 frame covers only about ±142 mm at the floor and about ±135 mm at a typical object's top. The walls are at ±150 mm.
- No network ever sees a wall, and part of an object lying against a wall can be outside the picture. This affects GG-CNN2 too.

**3. Wall check.** An exact collision test of the arm, wrist and gripper against the walls, in a separate kinematic copy.
- Grasps it would reject still succeed 26% of the time near a wall when run anyway. Grasps it allows succeed 53% of the time (fix-stage rows so far).

**4. Setup e camera height: 0.495 m.** At that height the frame covers the inner bin plus 10 mm (±160 mm) at the median object top (z = 55.4 mm).

The full numbers (the split of the near-wall drop, first-attempt loss, step 3, go/no-go) come when the stages finish. Interim counts are not results.

**Heads-ups**

**1. Run time.**
- Each trial briefly pushes the CPU past 75 °C.
- With the pilot's 15 s temperature poll, the run averaged about 8.5 s per trial. The owner then approved running past the 4 h limit ("Run all, ~8.5 h").
- Since about 17:40 IST, the temperature is polled every 1 s (same 75/70 °C rule), and the run makes about 20 rows per minute.

**2. Pacing changed by the owner.**
- **New rule:** pause only while on battery below 50%, instead of waiting for AC power.
- **What happened:** the run had stopped at 423 rows when the laptop was unplugged.
- **How it continued:** it was resumed from its recorded rows. No trial was repeated, and no duplicates were found.

**3. The battery will reach 50% at about 19:30 IST.** It is at 69% and discharging at about 0.2% per minute. The run will then pause until the charger is connected or the charge is back to 50% or more.

**4. The go/no-go rule was replaced by the owner at 17:53 IST** (`778763d`), before any step-3 trial was run or seen.
- **Why:** "any of 10 candidates good" is high by luck alone.
- **New rule:** confirm the picker's choice against the top-ranked grasp on 4 new runs per scene.

**5. The wall pre-registration is on hold** (`docs/phase2/wall_preregistration.md`).

**Decisions needed now:** none. Plug in the charger before about 19:30 IST if the run should not pause.
