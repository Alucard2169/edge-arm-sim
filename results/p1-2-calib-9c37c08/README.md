# P1-2 gripper calibration (step 4.3), commit 9c37c08

Purpose: before measuring the networks, check that a known good grasp, held by friction only (`GraspConfig(hold_mode="friction")`, no weld), is delivered nearly every time. Otherwise the success rates in step 4.4 would measure PyBullet contact, not the networks.

Command: `python -m scripts.p12_gripper_calibration --out results/p1-2-calib-9c37c08 --seeds 20 --frictions default,1.0 --forces 10,20` (167 s on 12 CPUs).

## Protocol

- One object per trial in bin A, placement seeds 0-19, objects spawned at least half their largest size plus 4 cm from the walls (`TrialConfig.wall_clearance_m`).
- Grasp ("oracle", hand-placed) from the clean overhead depth: the narrowest finger-width (2.5 cm) band whose width matches at both finger edges (rejects corners and tapers), centred within 2.5 cm of the object's centre of mass in the top view (widened in 1.5 cm steps if none qualifies), no wider than 5.5 cm. Fingertips 2 cm below the band's top surface, at least 5 mm above the floor; gripper fully open (6 cm).
- Full cycle: approach, straight-line descent, close, lift, AGV turn (90 deg/s) and drive (0.5 m/s), release over bin B. Success = object resting in bin B [observed].
- Objects: three primitives (box 3x3x3 cm, box 5x2.5x4 cm, cylinder 3 cm diameter x 6 cm) and the six YCB objects with a symmetric band of 5 cm or less (clamp, scissors, banana, gelatin box, strawberry, foam brick). The pear is excluded: its body is 6.4-6.5 cm across, wider than the 6 cm opening, and its narrow neck is a taper.

## Result [observed, `calibration_summary.csv`]

| Finger friction | Finger force | Delivered | Rate | Wilson 95% |
| --- | --- | --- | --- | --- |
| 0.5 (PyBullet default) | 10 N | 155/180 | 86.1% | 80.3-90.4% |
| 0.5 | 20 N | 148/180 | 82.2% | 76.0-87.1% |
| **1.0** | 10 N | 174/180 | 96.7% | 92.9-98.5% |
| **1.0** | **20 N** | **174/180** | **96.7%** | **92.9-98.5%** |

Chosen: finger friction 1.0 [choice, calibrated], finger force 20 N (unchanged from s8). PyBullet multiplies the two friction coefficients, so with the YCB objects' own values (0.3-0.8) the effective friction is 0.3-0.8. At 1.0 / 20 N every object reaches at least 18/20. The six failures: a clamp stuck between the fingers after release; a gelatin box and a foam brick landing on bin B's wall rim; a strawberry slipping out early; one strawberry and one foam brick never lifted.

## Changes this calibration needed (all opt-in, defaults unchanged)

Found while getting known good grasps to work, in this order:

1. The gripper base was teleported every tick, so friction could never carry an object: `GripperConfig(drive="constraint")`.
2. The overhead camera saw the gripper at its home pose: the trial first moves the arm to a camera-clear pose and checks by segmentation that no robot pixel is inside the bin footprint.
3. The AGV snapped its heading 180 degrees in one tick, flinging held objects: `AGVConfig.max_yaw_rate_rps` (90 deg/s).
4. At 30 Hz robot updates the drive target jumped about 3 cm per tick during the turn: the robot is stepped at the physics rate (240 Hz, `ArmConfig.control_hz` keeps joint speeds).
5. Joint-space descent swung the tool up to 4 cm and 44 degrees into the bin wall: straight Cartesian lines for vertical moves.
6. A vertical tool could not reach the far corners of the bin from the s8 parking spot (fingertip error up to 44 mm); parking closer would overlap bin A's wall, so the arm is mounted 0.10 m forward on the AGV (max error 2.0 mm over 360 targets).
7. Oracle grasps across corners, far from the centre of mass, and near walls failed: the oracle rules and wall clearance above.

Each of these is a property of the simulated cell, not of the grasp networks, and applies identically to every condition in step 4.4.
