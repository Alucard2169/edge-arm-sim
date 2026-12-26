# Phase 7 Part 1 plan: which parking fix is worth its time? (waiting for approval; no trials run)

Exploratory, outside the thesis. Labels: [S] sourced, [M] measured (frozen runs), [C] calculated, [A] assumed.
Sources and hashes: `sources.md`. Prior work: `related_work.md`.

## 0. Start state
- **Branch and worktree:** branch `phase7-parking` in worktree `/home/gin/phase7-parking`, created 2026-12-26 07:13 IST
  from `phase2-c1-pilot` at `b386214accec3be15bb6078b6fcaad4e215d0e38`.
- **Tree:** clean at creation (0 changed, 0 untracked).
- **Frozen material:** results, scripts, parameters and numbers are untouched. Frozen code will only be imported,
  never edited.
- **Object meshes and network weights (`ext/`)** are untracked data in `/home/gin/edge-arm-sim/ext`. Trials would use
  them through a read-only symlink, which is never `git add`-ed.
- **Other worktrees:** a separate `phase4-parking` worktree (`/home/gin/edge-arm-sim-parking`, same commit) is also
  clean. It has no commits of its own and was not used.

## 1. Parking scripts, camera and what the robot observes
- **Parking scripts:** none in any branch.
  - The only parking code is phase 4's: `scripts/phase4/outside/fault_test.py` replays recorded grasps with the grasp
    point shifted, and `b_signals` does the same.
  - **`parking_test.zip` is needed.** The fix "the existing camera correction" is defined there, and so is what the
    owner's parking test changed.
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
  - **only with a fix:** the marker-relative docking pose (VL-marker), a marker's pose in the station image, or its own
    camera's image.
- **How parking error is modelled** (this replaces phase 4's grasp-point shift):
  - The arm computes its target from the believed base pose, while the true base is displaced by (dx, dy, ψ).
  - The executed grasp is moved by the base error **and rotated by ψ about the base centre**.
  - The lever arm from the base centre to the bin centre is about 0.5–0.6 m, so 1° of yaw moves the grasp about
    9–10 mm [C].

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
- **Yaw shape** [A], within the ±4° bound:
  - zero-mean normal, truncated at ±4°;
  - **main case σψ = 1°.** This is consistent with NIST TN 2108's heading SD of 0.4–1.0° on another AMR (`sources.md`
    §3), but it is not a MiR250 distribution;
  - sweep: σψ = 0.5°, 1°, 2°, and uniform on ±4° as the worst case.

## 4. Fixes: time cost, residual error, hardware

| Fix | Time per station visit | Residual after the fix | Needs at every station | Source or reason |
|---|---|---|---|---|
| F0 none | 0 | the full input error | nothing | — |
| F1 VL-marker docking | **25 s** (dock up to 14 s + undock up to 11 s; spec upper bounds) | uniform within ±3 mm X, ±3 mm Y, ±0.5° yaw, independent of the input error | **a VL-marker at every station** | Time and bounds [S]. Shape inside the bounds [A]. Sensitivity: half the time [A]. |
| F2 marker seen by the station camera | arm moves a marker into view and back, plus detection. Motion time **measured in the sim**; detection [A] 0.05 s | marker pose error, **measured in the sim** by detecting the marker in the rendered image (1.2 mm px, depth noise as frozen) | one marker per robot; the station camera already exists | **Needs an owner decision (§8.2).** As written, a marker on the bin cannot show the parking error, because the bin and camera are both fixed to the station. Proposed: the marker on the arm or gripper. |
| F3 camera on the robot | arm to a view pose and back: **measured in the sim**; capture and perception as frozen; camera power [A] 3.5 W while on | hand-eye calibration error [A]: 1 mm per axis and 0.2° yaw (SD). Kim et al. (2021) report that a residual remains but give no number we could read | a camera on every robot; no station camera needed | The view moves with the base, so the networks see a shifted, rotated bin. Their response is reported separately (claim 2). |
| F4 existing camera correction | from `parking_test.zip` | from `parking_test.zip` | from `parking_test.zip` | **Blocked until the zip arrives** |

- **Time dominates** [C, approximate, light robot, e-e-e with pre-wake]:
  - one started item takes 21.5 s of shift life (17,042 s battery life ÷ 792.8 items started), so each extra second per
    station visit costs about **4.4% of items** (1 s: −4.4%; 2 s: −8.5%);
  - at the full spec upper bounds, VL-marker docking costs about −54% before any grasp gain.
  - **So the measured arm-motion times of F2 and F3 matter as much as their residuals.**
- **Energy:** the extra time is charged at the robot's power in that state (frozen q10b parameters). F3's camera power
  is added on top.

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

- **±3% cannot be reached with 24 scoring objects** if the between-object spread is like O against e.
  - It would need σ_b ≤ 5.0 at 90 placements, or about 48 scoring objects (96 in all) at 45 placements.
  - Only the 49 EGAD evaluation meshes are prepared (q10 uses 48). More objects would mean bringing in EGAD training
    meshes, which is a new data step.
- **Design proposed:**
  - tuning: 24 objects × 15 placements;
  - scoring: 24 objects × 45 placements (seeds 2530–2574, as in q10);
  - expected half-width ±4.4%.
- **Budget** [C; 3.18 s per item run, measured in q10 stage 0; F3 assumed +30% for its extra perception]:

| Block | Runs | Hours |
|---|---|---|
| Stage 0: zero-error runs must reproduce q10 e and L outcomes exactly (20 scenes); view checks | about 100 | 0.1 |
| Tuning: both networks, F0–F4 at the main error, 24 × 15 | 3,600 | 3.4 |
| Scoring: GR-ConvNet, F0–F4, 24 × 45 | 5,400 | 5.0 |
| Scoring: GG-CNN2, F0–F4, 24 × 20 | 2,400 | 2.2 |
| Sensitivities: GR-ConvNet; 10 mm, 50 mm, yaw 0.5°/2°/±4°, fixed-direction offset; input-dependent fixes only; 24 × 5 | about 2,200 | 2.1 |
| **Total** | | **≈ 12.8 h (< 15 h)**, plus thermal pauses |

- **Runs and robots:** one job at a time, single-threaded, pausing at Tctl ≥ 75 °C until it is below 70 °C. The light
  and industrial robots use the same trials, with different shift models.

## 6. Fixed before any run
- **Object split:** half to tune, half to score, by the frozen q10 object order.
  - The tuning half (24 objects, 15 placements) is used only to choose fix settings, the best fix and the runner-up.
  - Intervals resample objects (B = 50,000, percentile; placements stay with their object).
- **Shift model:** the q10b model with pre-wake. GR-ConvNet runs e-e-e with pre-wake; GG-CNN2 runs L-L-L as in q10b
  (GPU asleep). The fix's time and energy are added per station visit. Light and industrial robots.
- **Abandonment cap:** a fix is eligible only if its abandoned-item share on the tuning objects is at most e-e-e's
  frozen share there + 1 point. For GG-CNN2, see §8.3.
- **Main case:**
  - the sourced error (σ = 21.1 mm per axis, random direction at each stop, yaw σψ = 1°);
  - GR-ConvNet on the light robot;
  - candidates: F0–F4, so "none" can be the runner-up.
- **Main results**, both on scoring objects:
  1. the best fix against no correction (reported with its interval; no decision);
  2. **the best fix against the runner-up, which decides.**

## 7. Decision rule (fixed now; not to be changed after results)
Δ = items per shift (best) ÷ items per shift (runner-up) − 1. The scoring objects are paired by scene, and the
interval resamples objects.
- **GO:** the 95% lower limit of Δ is above 0. The best fix gives more items per shift than the runner-up.
- **NO DIFFERENCE:** not GO, and the 90% interval lies inside ±6%. The two are equivalent within 6% of items per shift
  (TOST, 5% each side).
- **INCONCLUSIVE:** anything else. There is no extra batch.
- **Why 6%:** with the expected ±4.4% half-width [C]:
  - GO is reached with probability 0.78 if the true advantage is 6%, 0.43 at 4% and 0.02 at 0;
  - NO DIFFERENCE is reached with probability 0.74 if the true difference is 0. At 5% that falls to 0.48, which is
    too low.
- **Secondary (same rule, reported, not part of the decision):** GG-CNN2 on the light robot; both networks on the
  industrial robot; all sensitivities.
- **The robot-camera network response** (claim 2) is reported separately as first-attempt and item success against the
  input error.

## 8. Needed from the owner before any trial
1. **`parking_test.zip`**, which defines F4 and the owner's existing parking test.
2. **F2 wording.** "A marker on the bin seen by the station camera" cannot measure parking, because both are fixed to
   the station. Is the marker on the robot's arm or gripper (proposed), or on the bin, seen by a robot camera (that is
   F3 plus a marker)?
3. **Abandonment cap for GG-CNN2.** L-L-L already abandons 19.5% at zero error, above e-e-e + 1 = 14.7%, so no
   GG-CNN2 fix could be eligible. Proposed: L-L-L's own zero-error share + 1 point.
4. **The ±3% target.** It is out of reach with 24 scoring objects. Accept ±4.4% with δ = 6% (proposed), or add EGAD
   training meshes to reach about 48 scoring objects?
5. **Main yaw σψ = 1°** [A]. Confirm, or name another value.
