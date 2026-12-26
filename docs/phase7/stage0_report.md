# Phase 7 Stage 0 report (tuning objects, zero parking error; no tuning or scoring trial run)

Exploratory, outside the thesis. Labels: [S] sourced, [M] measured, [C] calculated, [A] assumed. Plan: `plan.md` §7.
Data: `results/phase7/stage0/` (`stage0.json`, `stage0_scenes.json`, `stage0_rows.jsonl`, `view_diag.json`). Code:
`scripts/phase7/stage0.py`, `scripts/phase7/stage0_viewdiag.py`.

## Result
- **The time checkpoint is not triggered.** From time and its energy alone, the predicted gap is Δ = items (F2) ÷
  items (F3) − 1 = **−0.2% on the light robot at both 1× and 2.571×** [C]. On the industrial robot it is −4.1% (1×)
  and −5.1% (2.571×). No value exceeds 10%, so there is no pause for review.
- **The Stage 0 pass flag is False, for one reason only.** The view check as written requires exact equality, and one
  pixel failed it.
  - The cause is the object's own creep. The arm's motion has no effect (§1).
  - Every other check passes.
  - **The owner decides whether this counts as a pass.**
- **Scenes:** 20 tuning scenes, run in 275 s at Tctl up to 75 °C. No error rows.

## 1. Checks

| Check | Result |
|---|---|
| Reproduction of frozen q10 rows by the phase 7 harness | **e: 20/20 items identical; L: 20/20.** Outcome, grasp pose, final object pose and duration match for every attempt [M]. |
| Shift-model wrapper with no extra time | Reproduces the frozen 684.47 items (light, e-e-e with pre-wake) exactly. |
| No robot body in the F3 view | **No robot body in the bin footprint** (3/3 scenes), and no robot pixel anywhere in the image. |
| F3 view equals the station view (as written: exact) | **Failed in 1 of 3 scenes.** One edge pixel of 77,281 differs by 35.5 mm, and the largest difference in the other two is 0.016 mm. |
| Why it failed (`view_diag.json`) | Over the 0.23 s the arm takes to reach the view pose, the object creeps 0.2–1.5 µm and 0.001–0.003°. The arm holding still for the same 0.23 s gives identical numbers, the same pixel included, so the arm has no effect on the image. |
| Displaced-camera geometry (10 mm in x; 1° of yaw) | The believed object centroid matches the expected one within 0.0001 mm. The world centroid is within 0.35 mm of nominal. |
| F2 marker | 4/4 corners in the image and in line of sight, in 20/20 scenes. Plate centre at (1.504, 0.000, 0.325) m. The flange is within 5.9 mm of its commanded pose, with a 0.85° tilt. |
| F3 view pose | Flange within 6.8 mm of commanded, with 0.0° orientation error. The robot is assumed to know its camera pose from its joint angles, so this adds no error [A]. |
| Wall clearance | Every sampled configuration on the F2 and F3 paths, and on the frozen retract, is at least 50 mm from the bin walls (the 50 mm search radius). |

## 2. Measured arm times (simulated seconds, 20 scenes) [M]

| Segment | Mean | Range | n |
|---|---|---|---|
| F2: marker pose → camera-clear pose | 0.392 | the same in all scenes | 20 |
| F2 variant: clear pose → marker pose | 0.408 | the same in all scenes | 20 |
| F3: approach from the view pose − approach from the clear pose | −0.017 | −0.129 to +0.038 | 14 (pairs with the same grasp) |
| F3: retract to the view pose − retract to the clear pose (from each scene's lift pose) | +0.036 | −0.092 to +0.358 | 20 |
| F3 variant: clear pose → view pose | 0.229 | the same in all scenes | 20 |

## 3. Extra time per station visit [C from M]
Per item, e-e-e at zero error averages 1.134 attempts and 0.270 failed attempts (frozen). The stretch applies to arm
motion only. Capture is [A] one frame at 30 fps, and detection is [A] 0.05 s.

| Fix | Stretch | Arm motion (s) | Capture (s) | Detection (s) | Total (s) |
|---|---|---|---|---|---|
| F2 | 1× | 0.392 | 0.033 | 0.050 | **0.475** |
| F2 | 2.571× | 1.007 | 0.033 | 0.050 | **1.090** |
| F2 variant (also charge clear → marker) | 1× / 2.571× | 0.800 / 2.057 | 0.033 | 0.050 | 0.883 / 2.140 |
| F3 | 1× | −0.010 | 0 | 0 | **−0.010** |
| F3 | 2.571× | −0.025 | 0 | 0 | **−0.025** |
| F3 variant (also charge clear → view) | 1× / 2.571× | 0.219 / 0.564 | 0 | 0 | 0.219 / 0.564 |

## 4. Checkpoint: items per shift from time and its energy alone [C]
Both fixes are assumed to keep zero-error grasp success (the frozen e-e-e outcomes). The 12 s is assumed (`plan.md` §4),
so both stretches are given.

| Robot | Quantity | 1× | 2.571× (frozen) |
|---|---|---|---|
| Light (pre-wake) | F0 | 1,049.3 | 684.5 |
| | F2 | 1,015.9 (−3.2%) | 652.3 (−4.7%) |
| | F3 | 1,017.8 (−3.0%) | 653.8 (−4.5%) |
| | **Δ F2 vs F3** | **−0.2%** | **−0.2%** |
| | Δ, variant | −1.2% | −1.9% |
| Industrial | F0 | 1,639.7 | 847.0 |
| | F2 | 1,563.4 (−4.7%) | 798.0 (−5.8%) |
| | F3 | 1,630.4 (−0.6%) | 840.8 (−0.7%) |
| | **Δ F2 vs F3** | **−4.1%** | **−5.1%** |
| | Δ, variant | −6.0% | −7.5% |

## 5. Findings that matter for tuning
1. **F3 costs almost no time.** Its arm path is no longer than F0's. On the light robot, nearly all of its −4.5% comes
   from the assumed 3.5 W camera running during attempts [A]: the robot is battery-limited at about 45 W. So on time
   alone, F2 against F3 on the light robot rests on an assumed number. On the industrial robot, with its higher base
   power, F3 costs −0.7%.
2. **F2 costs about 1.1 s per visit at 2.571×,** about −4.7% on the light robot. Almost all of it is the arm's move
   from the marker pose to the camera-clear pose. On the industrial robot, arm motion also draws 191.6 W, so F2 costs
   −5.8%.
3. **When F3's image is taken changes the grasp.**
   - In Stage 0, F3's image came 0.23 s after F0's, because the sim world starts with the arm at the clear pose.
   - In that time the object's micro-creep changed the chosen grasp angle in 6 of 20 scenes, by 0.02° to 32°. The
     pixel was the same in 5 of the 6 and one pixel away in the sixth.
   - **Proposed for tuning (needs the owner's approval):** render F3's image at the item's start time. This matches the
     arrival-pose rule (the arm is already at the view pose on arrival), and the diagnostic shows the arm does not
     affect the image.
4. **Outcomes depend on the arm's path.**
   - With the same grasp, F3's different approach start changed the first-attempt outcome in 3 of 14 scenes, all from
     success to not lifted.
   - Over the 20 scenes there is no consistent direction: first-attempt success was 15 for F0 against 13 for F3, but
     item success was 16 against 19. This is the same kind of sensitivity as phase 4's 13% of first-grasp flips at a
     3 mm offset.
   - It is part of F3's measured result and stays in.
5. **The 12 s is assumed, not sourced.** It is a code constant from a simulated cycle that included two 4 s AGV legs
   (`plan.md` §4). The F2-against-F3 gap is about the same at either stretch.

## 6. Status
Stage 0 only, as asked. **No tuning or scoring trial has run.** Waiting for the owner on:
- whether the view check counts as passed (§1);
- the proposal on F3's image time (§5.3);
- whether 3.5 W stays as F3's camera power, since it now decides the time-only F2-against-F3 gap on the light robot
  (§5.1).
