# One-day check: results (plan.md section 5)

Labels: [M] measured in simulation, [C] calculated from measured values, [A] assumed, [S] sourced. All runs are in the
corrected setup e (camera 0.495 m above bin A). Scenes are the 84 outside-check scenes (42 EGAD objects × 2).

## Step a: reproduce the outside check. PASS
- `scripts/phase4/a_reproduce.py` (fault_test.py with paths changed): 84/84 rows and 588/588 outcome cells are
  identical to `scripts/phase4/outside/fault_test_results.jsonl` [M]. All 7 rates differ by 0.000 [C].

## Step b0: bin edges in the raw image. Reliable
- Healthy: all 4 walls were found in 168/168 images, with 120 lines each [M]. The bin-to-camera SD is 0.056 / 0.064 mm
  (x / y) [M], with a fixed offset of (0.570, −0.567) mm [M] that is zeroed on healthy means.
- Camera moved 10 mm: the absolute error is 0.81 mm median, 0.90 mm p95 and 0.92 mm max [M], mostly that offset.
- Object pushed against a random wall (b0b): all 4 walls were found in 168/168 images. The covered wall had 102 lines
  at minimum (median 120). The shift against the healthy mean was 0.071 mm median and 0.176 mm max [M].

## Step b: signals against fault size. Gate: NARROW TO POSITION
**Run.** 20 conditions × 84 scenes gave 1,680 rows: 0 errors, 0 signal errors, and the perception output matched the
record in 84/84 healthy k = 0 rows [M]. Healthy success was 63/84 (k = 0, the same as the outside check) and 64/84
(k = 1), pooled 0.756 [M]. Statistics were first read at 16:54 on 2026-12-25 with `b_analysis.py` as committed in
`a32f292` (4th change). The gate uses all 84 scenes, not a split (owner, 5th change).

**Main setting** (position error 2 mm random + 1 mm wander per axis [A], base width and slip noise [A], no force).
"Seen" means |d′| ≥ 0.5 on an allowed signal and, for arm and bin, a paired shift ≥ 3 × the wander. "Fails" means a
success drop ≥ 5 points against the paired healthy pick (point estimate) [plan]. Drops are [C] from [M] outcomes,
with 95% bootstrap CIs.

| Fault | Size | Success | Drop [CI] | Seen by |
|---|---|---|---|---|
| Camera | 3 / 6 / 10 / 17 mm | .762 / .774 / .440 / .167 | −.01 / −.02 / **+.31** [.18,.44] / +.58 | – / **arm, bin** / arm, bin, width / arm, bin, slip |
| Parking | 3 / 6 / 10 / 17 mm | .738 / .690 / .679 / .417 | +.01 / **+.06** [−.02,.14] / +.07 / +.33 | – / **arm** / arm / arm, width, slip |
| Weak grip | 10 / 5 / 2.5 / 1 N | .857 / .786 / .667 / .464 | −.11 / −.04 / **+.08** [−.01,.18] / +.29 | – / – / – / **slip** |
| Worn fingers | μ 0.7 / 0.5 / 0.33 / 0.2 | .726 / .595 / .536 / .321 | +.02 / **+.15** [.05,.26] / +.21 / +.43 | – / – / **width, slip** / width, slip |
| Bin moved | 10 mm | .440 | +.31 [.17,.45] | bin, width, slip |
| Camera + parking | 10 + 10 mm | .381 | +.37 [.24,.50] | arm, bin, width, slip |

- **Position group passes**: the camera is seen at 6 mm (arm and bin), before picks start failing at 10 mm. Parking is
  seen at 6 mm, but its point drop at 6 mm is already 6 points (CI includes 0), so it does not pass on its own.
- **Grip group fails**: weak grip is seen only at 1 N (slip) but fails at 2.5 N. Worn fingers are seen at μ 1/3 but
  fail at 0.5. Without the force signal, neither grip fault is seen before picks are lost.
- **Owner's gate: narrow the study to the position group** (camera shift, parking error; with camera + parking and
  bin moved as hard cases). Step c runs with `--group position`. M and B2 keep their grip hypotheses and alarms,
  so they can still raise wrong grip alarms.
- With force allowed, the gate would be "continue" (force d′ −2.25 at 10 N). With perfect signals plus force, also
  "continue", and camera and parking are both seen at 3 mm [C]. These are reported beside the gate only.

**Position-error tolerance** [C, grid sr {0,1,2,5} × sw {0,1,2} mm × width/slip noise ×{0.5,1,2}]:
- The position group passes for any random error up to 5 mm per pick when the slow wander is ≤ 1 mm per axis.
- At 2 mm wander the gate is "stop": the 3 × wander floor (6 mm) is not cleared until 10 mm, where picks already fail.
  So the tolerance is wander < 2 mm per axis (1 mm passes; nothing was tested between 1 and 2 mm).
- Halving or doubling width and slip noise changes no gate: the healthy object-to-object spread (width 14.0 mm SD,
  slip 13.4 mm SD [C]) is far larger than the added noise (0.25–2 mm) [A].

**Other measured findings**
- **A moved bin is not harmless in setup e.** Bin moved 10 mm: 37/84 succeed, with 21 timeouts [M]. Camera 10 mm:
  37/84 timeouts; 17 mm: 57/84 [M]. The cause is the mask built from stored poses, which lets grasps land on the wall
  (3rd change).
- **The arm signal is missing** when the gripper shows < 20 pixels: camera 10 mm 20/84, camera + parking 22/84, bin
  moved 15/84, camera 17 mm 2/84 [M]. Step c treats these picks as giving no evidence.
- **A weaker grip helped at 10 N**: 72/84 against 63/84 paired healthy, drop −0.107 [−0.18, −0.05] [M, C]. The cause
  was not studied.
- 156 rows have no closing record and 161 have no slip (attempts that never closed or never lifted) [M].

## Step c: picks lost per fault
(to be filled after the run)

## Limitations
- Force in simulation reads back the limit we set, so it was excluded from the gate. A real gripper can weaken while
  still reporting normal force; force evidence from simulation would overstate a real robot.
- Position noise and wander are assumed [A]; no published size for camera-mount drift was found.
- One camera direction ((−1, −1)/√2); no tilt; parking is modelled as a target shift (the robot believes ε = 0).
- 84 scenes from one object set (EGAD); one bin; one camera height.
- The "fails" rule uses a point estimate on 84 paired picks; the CI of a 5-point drop is about ±8 points.
