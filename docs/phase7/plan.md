# Phase 7 Part 1 plan: which parking fix is worth its time? (approved 2026-12-26 with three changes; Stage 0 done, see stage0_report.md; no tuning run)

Exploratory, outside the thesis. Labels: [S] sourced, [M] measured (frozen runs or Stage 0), [C] calculated,
[A] assumed. Sources and hashes: `sources.md`. Prior work: `related_work.md`. The owner's answers are in §9.

## 0. Start state
- **Branch and worktree:** branch `phase7-parking` in worktree `/home/gin/phase7-parking`, created 2026-12-26 07:13 IST
  from `phase2-c1-pilot` at `b386214accec3be15bb6078b6fcaad4e215d0e38`.
- **Tree:** clean at creation (0 changed, 0 untracked).
- **Frozen material:** results, scripts, parameters and numbers are untouched. Frozen code will only be imported,
  never edited. Phase 7 code subclasses or wraps it in new files under `scripts/phase7/`.
- **Object meshes and network weights (`ext/`)** are untracked data in `/home/gin/edge-arm-sim/ext`. Trials would use
  them through a read-only symlink, which is never `git add`-ed.
- **Other worktrees:** a separate `phase4-parking` worktree (`/home/gin/edge-arm-sim-parking`, same commit) is also
  clean. It has no commits of its own and was not used.

## 1. Parking scripts, camera and what the robot observes
- **Parking scripts:** none in any branch.
  - The only parking code is phase 4's: `scripts/phase4/outside/fault_test.py` replays recorded grasps with the grasp
    point shifted, and `b_signals` does the same.
  - **`parking_test.zip` is still needed.** It defines F4, "the existing camera correction". **Until it arrives, F4 is
    defined as nothing and is not run** (owner, 2026-12-26).
- **The camera is station-fixed (confirmed in code).**
  - `OverheadCamera` (`sim/grasp_perception.py`) builds its view from fixed world coordinates over bin A:
    `computeViewMatrix([cx, cy, height], [cx, cy, 0], ...)`. Nothing ties it to the AGV.
  - Corrected setup (q10 arm e): height 0.495 m, 40° field of view, 300 × 300 px. It covers about 0.36 m at the floor,
    about 1.2 mm per pixel [C].
  - The AGV's front face (x ≈ 1.30 m) lies just outside the view (x ≈ 1.32–1.68 m) [C].
- **What the robot can observe in the simulation:**
  - its believed base pose, which equals the commanded parking pose. The parking error itself is **not** observed
    without a fix;
  - its arm joint angles, which give the exact arm pose relative to its own base;
  - the station camera's depth and RGB image of the bin, in the station frame;
  - grasp feedback: closing width, finger force, lift and slip;
  - **only with a fix:** the marker-relative docking pose (VL-marker), the pose of its arm-mounted marker in the station
    image, or its own camera's image.
- **How parking error is modelled** (this replaces phase 4's grasp-point shift):
  - The robot plans its grasp in its believed frame. The executed grasp is that grasp moved by the base error
    (dx, dy) **and rotated by ψ about the base centre**.
  - The lever arm from the base centre to the bin centre is about 0.5–0.6 m, so 1° of yaw moves the grasp about
    9–10 mm [C].
  - **F3:** the robot camera's true pose is its nominal pose moved by the same base error, plus the hand-eye error. The
    image is rendered from that true pose, but deprojected and masked with the nominal pose, which is what the robot
    believes. The base error then cancels in the grasp, apart from the hand-eye error, while the networks see a
    shifted, rotated image with the bin mask misplaced.

## 2. MiR250 specification
Done: `sources.md` §1.
- **Newest sheet reachable:** 2025-04-14, ©2025 MiR A/S. Its values match the official web page and the owner's 2023
  copy, so nothing changed.
- **Where it comes from:** MiR's site has no PDF, and its support portal needs sign-in. The sheet used is a
  distributor-hosted copy, identified by link and SHA-256.

## 3. Parking error inputs
- **Bounds** [S, spec, "controlled conditions"]: ±60 mm X, ±85 mm Y, ±4° yaw. Every draw is clipped to these.
- **Position, main case** [S, preprint, fitted]:
  - Each stop's offset is isotropic Gaussian with σ = 21.1 mm per axis, so the magnitude is Rayleigh. This matches the
    MiR250 table:
    - median 24.9 mm (fit 24.9 by construction);
    - mean 25.6 (fit 26.5);
    - 95th percentile 48.8 (fit 51.8).
  - The direction is random at each stop.
- **Position, two readings of "consistently offset"** (the preprint does not say whether the direction is fixed):
  - main case: random direction at each stop;
  - sensitivity: one fixed direction per shift.
- **Other position levels:** median 10 mm (a better base) and 50 mm, same shape [A].
- **Yaw shape** [A]: zero-mean normal, truncated at the sourced ±4° bound.
  - **Main case σψ = 1.3°** [C, the owner's calculation]. The ±4° limit is taken as about 3 SD, matching how the
    position limits compare with the measured median: 60 mm and 85 mm are 2.4 and 3.4 times 24.9 mm [C]. At this σψ,
    truncation removes 0.2% of draws [C].
  - **Sweep:** σψ = 0.5°, 1.0°, 2.0° and 2.5°.
  - **For context:** NIST TN 2108 reports a heading SD of 0.4–1.0° on another AMR (`sources.md` §3). That is not a
    MiR250 distribution.

## 4. Fixes: time cost, residual error, hardware

| Fix | Time per station visit | Residual after the fix | Needs at every station | Source or reason |
|---|---|---|---|---|
| F0 none | 0 | the full input error | nothing | — |
| F1 VL-marker docking | **swept, 5–25 s** for dock plus undock. The sheet gives only maxima (up to 14 + 11 s). **Reported only,** at each time and as a break-even time (§8; owner-approved). | uniform within ±3 mm X, ±3 mm Y, ±0.5° yaw, independent of the input error | **a VL-marker at every station** | Maxima and bounds [S]. Shape inside the bounds [A]. Sweep range set by the owner. |
| F2 arm-mounted marker, seen by the station camera | The arm holds the marker at a fixed pose over the bin, the station camera captures it, and the arm moves to the camera-clear pose before the grasp image. Arm time **measured in the sim** (Stage 0); capture [A] 1/30 s; detection [A] 0.05 s | marker pose noise [A], **swept**. Main: 1 mm per axis and 0.5° yaw (SD), with the yaw rotating about the marker point. Sweep: 0.5×, 2× and 4× both values | **nothing extra.** One marker per robot; the station camera already exists | The owner's definition (2026-12-26). Reason for the noise values below. |
| F3 camera on the robot | The arm holds the camera at the view pose. **The robot camera's image there is the grasp image, followed directly by the grasp; there is no move back** (owner, 2026-12-26). After a failed attempt the gripper opens and the arm goes straight back to the view pose for the next image. Path **measured in the sim** (Stage 0); perception as frozen; camera power [A] 3.5 W during each attempt | hand-eye calibration error [A], **swept**. Main: 1 mm per axis and 0.2° yaw (SD). Sweep: 0.5×, 2× and 4× both values. Kim et al. (2021) report that a residual remains but give no number we could read | a camera on every robot; no station camera needed | The view moves with the base, so the networks see a shifted, rotated bin. Their response is reported separately (claim 2). |
| F4 existing camera correction | **defined as nothing; not run** until `parking_test.zip` arrives | — | — | Owner, 2026-12-26 |

- **Arrival pose** (the frozen convention, applied to F2 and F3 alike):
  - the frozen model does not charge the arm's move from its last pose to the camera-clear pose, because that move
    happens during the 8 s travel;
  - so F3 arrives with the arm at its view pose, and F2 arrives holding the marker at its pose. Neither adds a step the
    fix would not need;
  - **variant (reported beside it):** each item also pays the move from the camera-clear pose to the F2 or F3 pose.
- **Sim time to model time** (owner, 2026-12-26, recorded before any Stage 0 number was read):
  - The frozen stretch of 2.571 applies to F2's and F3's **arm motion only**, the same as all other arm motion. The
    stretch is 12 s ÷ the median simulated success [C from M].
  - **Not stretched:** camera capture, marker detection and perception times.
  - **Capture** [A]: one frame at 30 fps (1/30 s) for F2's extra marker image. F3 adds no capture, because its image
    replaces the station camera's. The frozen model charges no capture time for any grasp image.
  - **Reporting:** each fix's extra time per visit is reported both unscaled and scaled, broken into arm motion, capture
    and detection.
  - **Where the 12 s comes from: it is assumed, not sourced.**
    - `sim/params.py` `TaskParams.motion_s` (`FIXED_MOTION_TIME_S`) is labelled "code". Its note cites an earlier
      simulated cycle, "s8 physics run took 10.9–11.9 s per cycle" (`results/baseline-a1581a4/s8_adaptive_grasp_log.txt`).
    - That logged cycle includes two 4 s AGV legs (transit 3.07→7.07 s, return 8.37→12.37 s), while q10b uses 12 s for
      the arm cycle alone and adds 8 s of travel separately.
    - So every checkpoint prediction is reported at both **1×** (every arm motion, frozen and new, at simulated speed)
      and **2.571×** (every arm motion stretched, as frozen).
- **F2 marker mount and pose** [A], checked in Stage 0:
  - **Marker:** a 50 mm plate, face up, on a bracket 0.10 m from the tool axis (+x of the gripper at yaw 0), at flange
    height.
  - **Marker pose:** the tool points down at yaw 0, with the plate centre over the bin centre (1.50, 0) m and the tool
    tip at 0.25 m, above the 0.16 m wall tops [C].
  - **Why the main noise is 1 mm and 0.5°** [C, rough, then A]:
    - a 50 mm marker spans about 40 px at 1.2 mm per pixel;
    - with a corner error of 0.5 px, a four-corner pose fit has about 0.3 mm of position error and 0.5° of yaw error
      from detection alone [C];
    - the 1 mm adds margin for the marker mount and the arm's own error [A].
  - **What cancels:** camera-to-station calibration error, because the marker image and the grasp image come from the
    same camera.
  - **Why yaw noise matters little here:** it rotates about the marker point, not the base centre, so 0.5° moves a
    grasp at the bin edge (about 0.15 m away) by about 1.3 mm [C].
- **F3 camera mount and view pose** [A], checked in Stage 0:
  - **Mount:** the camera is on a bracket 0.10 m from the tool axis (+x at yaw 0), at flange height, looking straight
    down. It has the corrected setup's optics (40°, 300 × 300 px).
  - **View pose:** the camera sits at the station camera's nominal pose, (1.50, 0, 0.495) m with the same image axes,
    computed in the believed base frame. The tool tip is then at (1.40, 0, 0.425) m.
- **Time dominates** [C, approximate, light robot, e-e-e with pre-wake]:
  - one started item takes 21.5 s of shift life (17,042 s battery life ÷ 792.8 items started). This assumes the added
    time draws the robot's average power;
  - extra time per station visit costs the following share of items:

| Extra time per visit | 1 s | 2 s | 5 s | 10 s | 15 s | 20 s | 25 s |
|---|---|---|---|---|---|---|---|
| Change in items per shift [C] | −4.4% | −8.5% | −18.9% | −31.7% | −41.1% | −48.2% | −53.8% |

  - **So the measured arm times of F2 and F3 matter as much as their residuals,** and docking pays off only with a
    large grasp gain.
- **Energy:** extra time is charged as the frozen q10b model charges travel and arm motion. Background power (with the
  GPU state as frozen) applies to all extra time, and arm-motion power applies while the arm moves. F3's camera power is
  added on top.

## 5. Power check and run budget
- **Variance proxy** [C], from the closest frozen paired contrast with near-identical grasps, O against e on the light
  robot (48 objects × 45 placements):
  - its object-resampled half-width is ±2.93% and its conditional half-width ±2.02%;
  - so the between-object SD is σ_b = 7.5 points and the within-scene SD σ_w = 48.0 points;
  - **check:** phase 4's 0 against 3 mm offset flips the first grasp in 13% of scenes, which gives a per-scene SD of
    the same size.
- **Half-width of the 95% interval with the 24 scoring objects** (the object split leaves 24 of the 48) [C]:

| Placements per object | 15 | 30 | 45 | 90 | unlimited |
|---|---|---|---|---|---|
| Half-width (objects resampled) | ±6.1% | ±4.9% | **±4.4%** | ±3.8% | ±3.2% |

- **±3% cannot be reached with 24 scoring objects.** It would need about 48 scoring objects at 45 placements. **The
  owner accepted ±4.4% with δ = 6%** (2026-12-26), with no EGAD training meshes.
- **Design:**
  - tuning: 24 objects × 15 placements (seeds 2530–2544);
  - scoring: 24 objects × 45 placements (seeds 2530–2574, as in q10);
  - expected half-width ±4.4%.
- **Budget** [C; 3.18 s per run, measured in q10 stage 0; F3 assumed +30% for its extra rendering and perception]:

| Block | Runs | Hours |
|---|---|---|
| Stage 0 (§7) | about 100 | 0.1 |
| Tuning: both networks, F0–F3 at the main error, 24 × 15 | 2,880 | 2.7 |
| Scoring: GR-ConvNet, F0–F3, 24 × 45 | 4,320 | 4.1 |
| Scoring: GG-CNN2, F0–F3, 24 × 20 | 1,920 | 1.8 |
| Input-error sensitivities, GR-ConvNet, F0 and F3 only (F1's and F2's residuals do not depend on the input error): 10 mm, 50 mm, σψ 0.5°/1.0°/2.0°/2.5°, fixed-direction offset; 24 × 5 | 1,680 | 1.7 |
| F2 marker-noise sweep, GR-ConvNet, three extra levels, 24 × 15 | 1,080 | 1.0 |
| **F3 calibration-error sweep, GR-ConvNet, three extra levels, 24 × 15** (owner, 2026-12-26) | 1,080 | 1.2 |
| F1 docking-time sweep, 5–25 s | 0 (shift model only; F1's grasp outcomes do not depend on its time) | 0 |
| **Total** | **≈ 13,100** | **≈ 12.7 h (< 15 h)**, plus thermal pauses |

- **Runs and robots:** one job at a time, single-threaded, pausing at Tctl ≥ 75 °C until it is below 70 °C. No trial
  runs while another experiment runs. The light and industrial robots use the same trials, with different shift models.

## 6. Fixed before any run
- **Object split:** the frozen q10 object order (the 48 objects sorted by name), alternating. Positions 0, 2, 4, …
  go to tuning, and positions 1, 3, 5, … go to scoring. This spreads the EGAD difficulty letters over both halves.
  - **Tuning (24):** A0 A2 A4 A6 B1 B3 B5 C0 C3 C5 D0 D2 D4 D6 E1 E3 E5 F1 F3 F5 G0 (EgadEval), YcbBanana,
    YcbGelatinBox, YcbScissors.
  - **Scoring (24):** A1 A3 A5 B0 B2 B4 B6 C2 C4 C6 D1 D3 D5 E0 E2 E4 E6 F2 F4 F6 G2 (EgadEval), YcbFoamBrick,
    YcbMediumClamp, YcbStrawberry.
  - The tuning half (24 objects, 15 placements) is used only to check the abandonment cap and to choose the best fix
    and the runner-up. Fix settings (the F2 marker pose and the F3 view pose) are set in Stage 0, before any tuning
    trial.
  - Intervals resample objects (B = 50,000, percentile; placements stay with their object).
- **Seeds:** noise seeds as in q10 (`nseed`). Parking-error draws come from their own seeded stream per scene and
  attempt, so every fix sees the same input error in the same scene.
- **Shift model:** the q10b model with pre-wake. GR-ConvNet runs e-e-e with pre-wake; GG-CNN2 runs L-L-L as in q10b
  (GPU asleep). The fix's time and energy are added per station visit (F2) or per attempt (F3). Light and industrial
  robots.
- **Abandonment cap:**
  - **GR-ConvNet (main decision):** a fix is eligible only if its abandoned-item share on the tuning objects is at most
    e-e-e's frozen share there + 1 point.
  - **GG-CNN2 (secondary):** its own zero-error three-try (L-L-L) abandoned share on the tuning objects + 1 point.
  - **Fixes are not compared across the two networks.**
- **Main case:**
  - the sourced position error (σ = 21.1 mm per axis, random direction at each stop) with yaw σψ = 1.3°;
  - GR-ConvNet on the light robot;
  - F2 marker noise at 1 mm and 0.5°; F3 hand-eye error at 1 mm and 0.2°;
  - deciding candidates: F0, F2 and F3, so "none" can be the runner-up. F1 is reported by break-even time (§8). F4 is
    not run.
- **Main results**, all on scoring objects:
  1. the best fix against no correction (reported with its interval; no decision);
  2. **the best fix against the runner-up, which decides;**
  3. docking (F1) at each swept time and its break-even time (reported).

## 7. Stage 0 and the time checkpoint (before any tuning trial)
**Scenes:** the first 20 tuning scenes (tuning objects, seeds 2530–2544) in the frozen q10 main order
(`ORDER_SEED` 20261225). Only tuning objects are used, so no scoring outcome is seen.

**Checks (all must pass):**
1. **Reproduction:** at zero error, the phase 7 harness reproduces the frozen q10 rows for arms e and L on these scenes
   exactly: the outcome, grasp pose and final object pose of every attempt.
2. **Shift model:** the phase 7 wrapper with no extra time reproduces the frozen 684.47 items (light, e-e-e with
   pre-wake).
3. **Views:**
   - F3 at zero error: inside the bin footprint, the robot camera's image equals the station image, so no robot body
     is in view;
   - displaced views: a known base offset (10 mm in x; 1° of yaw) moves the deprojected bin centre by the expected
     amount, within 0.5 mm;
   - F2: the four marker corners are inside the station image and in its line of sight.
4. **Paths:** the arm and gripper stay at least 3 mm from the bin walls along the F2 and F3 paths.

**Measurements** [M in the sim; reported unscaled and with the arm-motion stretch, §4]:
- **F2:** the arm time from the marker pose to the camera-clear pose. Variant: the time from the clear pose to the
  marker pose.
- **F3** (GR-ConvNet, zero error, full F3 items on the same scenes):
  - APPROACH time from the view pose against that from the clear pose (attempt-0 pairs, same grasp);
  - retract time from each scene's lift pose to the view pose, against that to the clear pose;
  - variant: the move from the clear pose to the view pose at the start of each item.

**Checkpoint** (owner, 2026-12-26). It is committed before Stage 0 and reported before any tuning trial:
- the measured extra time per station visit for F2 and F3, unscaled and scaled, broken into arm motion, capture and
  detection. F3's per-attempt terms are weighted by the frozen e-e-e zero-error attempt counts [C from M];
- **the predicted Δ = items per shift (F2) ÷ items per shift (F3) − 1, from time and the energy it draws alone.** It
  assumes zero-error grasp success for both (the frozen e-e-e outcomes, light robot, pre-wake) [C]. It is given at
  1× and 2.571× (§4), with the industrial robot beside it;
- **if |Δ| > 10% either way, pause for the owner's review before tuning.** The pause does not stop the study
  (owner, 2026-12-26). This round the owner asked for Stage 0 only, so the run ends after Stage 0 in any case.

## 8. Decision rule (fixed now; not to be changed after results)
Δ = items per shift (best) ÷ items per shift (runner-up) − 1, among the eligible fixes of F0, F2 and F3, both chosen on
the tuning objects. The scoring objects are paired by scene, and the interval resamples objects.
- **GO:** the 95% lower limit of Δ is above 0. The best fix gives more items per shift than the runner-up.
- **NO DIFFERENCE:** not GO, and the 90% interval lies inside ±6%. The two are equivalent within 6% of items per shift
  (TOST, 5% each side).
- **INCONCLUSIVE:** anything else. There is no extra batch.
- **Edge cases:**
  - if only one fix is eligible, it is the best. The runner-up is the next fix by items per shift on the tuning
    objects, whatever its abandonment, and the report says that it failed the cap;
  - if none is eligible, the result is INCONCLUSIVE, and the report says that no fix met the cap.
- **Why 6%:** with the expected ±4.4% half-width [C]:
  - GO is reached with probability 0.78 if the true advantage is 6%, 0.43 at 4% and 0.02 at 0;
  - NO DIFFERENCE is reached with probability 0.74 if the true difference is 0. At 5% that falls to 0.48, which is
    too low.
- **Docking (F1), reported only** (owner-approved, 2026-12-26):
  - **Δ_F1(t)** = items per shift (F1 at dock-plus-undock time t) ÷ items per shift (the best of F0, F2 and F3) − 1. It
    is reported at t = 5, 10, 15, 20 and 25 s, with 95% intervals.
  - **Break-even time t\*:** the time at which Δ_F1(t) = 0. Items fall steadily as t grows, so there is one root. Its
    95% interval uses the same object resampling. Values outside 5–25 s are reported as "below 5 s" or "above 25 s".
  - **How to read it:**
    - if the interval lies above 25 s, docking beats the best other fix at every time the sheet allows;
    - if it lies below 5 s, docking loses across the whole sweep;
    - otherwise the answer depends on the robot's real docking time, which the sheet does not give.
  - **The cap applies to F1 too.** If F1 fails it, F1 is still reported, with a flag.
- **Secondary (same rule, reported, not part of the decision):**
  - GG-CNN2 on the light robot, with its own cap;
  - both networks on the industrial robot;
  - all sensitivities. The F2 marker-noise and F3 calibration-error sweeps are reported side by side.
- **The robot-camera network response** (claim 2) is reported separately as first-attempt and item success against the
  input error.

## 9. Owner answers (recorded before any trial)

**Round 1 (2026-12-26):**

| # | Question | Owner's answer | Applied in |
|---|---|---|---|
| 1 | `parking_test.zip` | The owner will provide it. Until then, F4 is defined as nothing and is not run. | §1, §4, §6 |
| 2 | F2 marker | A marker on the arm, shown to the station camera at a fixed pose before the grasp image. Its arm time is measured in the sim. Marker pose noise is assumed and swept. | §4, §5 |
| 3 | Abandonment cap | The main decision uses GR-ConvNet only, with the e-e-e + 1 point cap. GG-CNN2 is secondary, with its own zero-error three-try share + 1 point. Fixes are not compared across the networks. | §6, §8 |
| 4 | Precision | Accept ±4.4% with δ = 6% and the 90%-interval equivalence rule. No EGAD training meshes. | §5, §8 |
| 5 | Yaw | σψ = 1.3° for the main case [C]; sweep 0.5–2.5°. | §3, §5 |
| — | Docking time | Sweep dock plus undock from 5 to 25 s and report the break-even time against the best other fix. 25 s is not the main case. | §4, §8 |
| — | Núñez-Calvo et al. (2025) | List it as not read. Try an author copy, or ask the owner to get it through the institute. | `related_work.md` §2 |

**Round 2 (2026-12-26): approved, with three changes:**

| # | Change | Applied in |
|---|---|---|
| 1 | F1 is approved as reported only, by break-even time. | §4, §8 |
| 2 | F3 has no move back after the view pose. The robot camera's image there is the grasp image, followed directly by the grasp. The path is measured in Stage 0, with no steps F3 would not need. | §4, §7 |
| 3 | F3's calibration error is swept at 0.5×, 2× and 4× like F2's marker noise (GR-ConvNet, 24 × 15) and reported beside F2's sweep. | §4, §5, §8 |
| + | A checkpoint after Stage 0, before tuning: F2 and F3 extra time per visit and their predicted Δ from time alone. If it exceeds 10% either way, stop and show the owner. Committed first. Then Stage 0 only. | §7 |

**Round 3 (2026-12-26): scaling, recorded before any Stage 0 number was read:**

| # | Rule | Applied in |
|---|---|---|
| 1 | The frozen 2.571 stretch applies to F2's and F3's arm motion only, as to all other arm motion. Camera capture, marker detection and perception are not stretched. | §4 |
| 2 | Each fix's extra time per visit is reported unscaled and scaled, broken into arm motion, capture and detection. | §4, §7 |
| 3 | State the source of the 12 s. It is assumed (§4), so the checkpoint is reported at 1× and 2.571×. | §4, §7 |
| 4 | The 10% checkpoint only pauses for the owner's review; it does not stop the study. | §7 |

**What had been seen when these rules arrived:**
- The full Stage 0 run had started (09:47 IST) and was still running. None of its numbers had been read.
- A one-scene fail-fast test of the harness had been read before the rules arrived (scratch output, not kept). It gave
  raw simulated arm times: marker to clear pose 0.39 s, clear pose to view pose 0.23 s, and retract to the view pose
  0.36 s longer than to the clear pose. These rules were not changed in response to it.

**Added here to make Stage 0 runnable** (not owner decisions; open to change before tuning): the alternating object
split, the Stage 0 scenes, the arrival-pose rule for F2 and F3, the sim-to-model time scale, and the F2 and F3 mounts
and poses.

**Still open:**
1. **`parking_test.zip`.**
   - If it arrives before tuning starts, F4 is added to this plan and shown to the owner first.
   - If it arrives later, F4 is run as a separate, reported-only comparison.
2. **Núñez-Calvo et al. (2025):** no author copy was found (`related_work.md` §2). The full text is needed through the
   institute.
