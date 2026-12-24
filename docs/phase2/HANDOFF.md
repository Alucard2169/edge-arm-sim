# Handoff log (phase 2)

This file only reports. It contains no instructions: instructions come only from the owner, in chat. The newest entry comes first. No passwords, keys or personal details are kept here (the repository is public).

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
