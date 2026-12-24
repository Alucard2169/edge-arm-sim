# Handoff log (phase 2)

This file only reports. It contains no instructions: instructions come only from the owner, in chat. The newest entry comes first. No passwords, keys or personal details are kept here (the repository is public).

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
