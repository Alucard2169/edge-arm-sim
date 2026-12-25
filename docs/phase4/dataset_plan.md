# Dataset plan: real-robot picking with labelled hidden faults (plan only; nothing built or recorded)

**Goal:** record the same per-pick signals as simulation step b on a real robot, with the true (hidden) cause of each
fault labelled. The simple alarms (B2) could then be scored on real data. Labels: [S] sourced, [C] calculated,
[A] assumed. Lab access is not confirmed.

## 1. Faults and how to create them by hand
The sizes are the step-b sizes, so real and simulated results line up. The robot software is never told the fault.

| Fault | Sizes | How to make it by hand | Ground truth |
|---|---|---|---|
| Camera shift | 3, 6, 10, 17 mm | Overhead camera on a two-axis manual linear stage, moved after calibration; the stored calibration is kept | Stage scale or dial indicator; check against a fixed calibration board |
| Parking error | 3, 6, 10, 17 mm, 8 directions | Arm base on a dowel plate with offset holes, or the bin-and-camera frame moved as one | Dowel position; board check |
| Weak grip | 10, 5, 2.5, 1 N (normal 20 N [A]) | Lower the supply (a pressure regulator on a pneumatic gripper) or add a spring that resists closing, so the gripper's own force reading stays normal | Force gauge between the fingers |
| Worn fingers | μ 0.7, 0.5, 0.33, 0.2 (normal about 1.0 [A]) | Swap finger-pad sets: new rubber, sanded rubber, rubber with PTFE tape, hard plastic | Tilt test of a reference block on each pad set |
| Bin moved (hard case) | 10 mm, 8 directions | Bin on locating pins with offset holes | Pin position |
| Camera + parking | 5 + 5 and 10 + 10 mm | Both of the above | Both |

- Camera + parking gets two sizes so that a simulated drift has a middle level (the step-c artefact).
- Weak grip is the hardest to hide. On an electric gripper, lowering the force limit shows in its own force reading,
  just as in simulation.

## 2. Signals recorded per pick
- **Overhead RGB-D:** raw depth (16-bit, mm) and RGB, at the perception moment and when the gripper stops above the
  object. These feed the bin-to-camera and arm-to-camera signals, computed offline.
- **Network grasp:** position, yaw, predicted width and quality, as in simulation.
- **Robot:** measured and commanded joint positions and the tool pose, at controller rate, for the whole pick.
- **Gripper:** commanded and measured opening over time, plus the motor current or force reading.
- **Slip during lift:** a side camera tracks a small marker on each object, relative to the fingers.
- **Outcome:** success, not lifted, lost or dropped. The operator enters it, and an image at the drop place checks it.
- **Context:** object id, scene id, session, time and room temperature. No people in images; no operator names.
- **Hidden labels, in a separate file:** fault type, size, direction and the ground-truth measurements.

## 3. Picks per condition and robot hours
- **84 picks per condition** (42 objects × 2 scene poses), as in simulation, so the same pairing and object split can
  be used.
  - With 84 paired picks, the 95% CI of a success drop was about ±8–10 points in simulation [C]. Fewer picks would
    widen it.
- **Conditions:**
  - 3 healthy blocks (start, middle and end of the campaign, to catch real drift);
  - 16 graded fault levels (4 faults × 4 sizes);
  - bin moved;
  - 2 camera + parking levels.
  - In all, 22 blocks × 84 = **1,848 picks** [C].
- **Robot hours** [C from A]: about 42 h, or 10 lab days of 4–5 h with one operator.
  - 60 s per pick, including putting the object back in its scene pose with a jig: 31 h.
  - 20 min to set and measure each of the 19 fault levels: 6 h.
  - 30 min of calibration and checks for each of 10 sessions: 5 h.
- **Order:** fault blocks are randomised within sessions. The operator who sets a fault writes its label only to the
  hidden-label file.

## 4. Equipment
- An arm with a parallel gripper of the simulated type (xArm 6 class) [A].
- The overhead RGB-D camera, 0.495 m above the bin floor, on a two-axis manual stage.
- A bin of 0.30 × 0.30 × 0.15 m inner size, on locating pins.
- A dowel plate, 4 finger-pad sets, a force gauge, a tilt rig and a calibration board.
- A side camera for slip, plus a jig or photo overlay for scene poses.
- 3D-printed copies of the 42 EGAD objects used in simulation.

## 5. File format
- **One folder per session.**
  - `picks.jsonl`: one row per pick, with the field names of `results/phase4/b_signals/rows.jsonl` but without the
    fault fields, so the step-b and step-c code runs unchanged.
  - Per pick: `depth_*.png`, `rgb_*.png`, `robot.csv`, `gripper.csv`, `slip.csv`.
  - `calibration.json`: the stored camera, bin and base poses, as the robot believes them.
- **`hidden_labels.jsonl`:** maps each pick id to its fault, size, direction and ground truth. Only the scoring code
  reads it.
- **README:** protocol, equipment and licence (to be agreed with the lab; ARMBench uses CC BY 4.0 [S]).

## 6. The baseline
- **Methods:** the simple alarms (B2: one CUSUM alarm per signal with a fixed repair), with no detection (B0) and the
  pass/fail alarm (B1) beside them.
- **Setting:** alarms set on healthy picks of half the objects and scored on the other half, at equal false alarms.
- **Reported:**
  - false alarms on new objects, before and after recording their healthy picks;
  - for each fault, the size first seen against the size where picks start failing;
  - picks lost per fault, by resampling picks into drifts as in step c.

## 7. Closest existing datasets (re-checked 2026-12-25; search log rows 62–66)

| Dataset | Robot and data | Labels | Labels the hidden cause? |
|---|---|---|---|
| ARMBench (Mitash et al., ICRA 2023) [S] | Amazon workcell, real picks; multi-view images and videos | Nominal, multi-pick, package defect (open, deconstruction) | No |
| RoboFail (REFLECT, Liu et al., CoRL 2023) [S] | 30 real UR5e failures (teleoperated, 11 tasks) plus 100 in simulation; RGB-D, sound, proprioception | Failure explanations and time ranges; planning vs execution | No hardware or calibration cause found |
| FAILURE (FINO-Net, ITU; arXiv 2011.05817, extension 2305.04639) [S] | Baxter; RGB, depth, audio; 5 actions including pick-and-place | Success or failure, failure types | No |
| FactoryNet / FactoryBench (arXiv 2605.09081, 2605.07675; preprints; workshop acceptance stated by the authors, not verified) [S] | Real UR3 and KUKA KR10; pick-and-place, screwing, peg-in-hole; joint, current and torque time series; no camera images | 27 injected fault types labelled per episode, e.g. gripper activation failure, release during motion, TCP frame misconfiguration, fixture displacement | **Yes, for injected faults.** No camera shift, calibration drift, grip-force loss or pad wear; faults are discrete, not gradual |

- **Corrected claim:** we found no public real-robot picking dataset with camera images that labels hidden
  calibration or gripper-wear causes (camera shift, parking error, weak grip, worn fingers).
- FactoryNet / FactoryBench do label injected faults, so the earlier wording in `plan.md` §9 ("no public real-robot
  dataset that labels the hidden cause") was too broad.
