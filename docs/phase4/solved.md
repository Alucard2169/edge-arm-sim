# What works in simulation and what does not (phase 4, 2026-12-25)

Scope: PyBullet simulation, setup e (camera 0.495 m above the bin), 84 scenes (42 EGAD objects × 2), with assumed
sensor noise. **Nothing here was tested on a real robot.** Labels: [M] measured in simulation, [C] calculated,
[A] assumed. Details are in `one_day_check.md`.

## Works in simulation, if the robot first records normal picks of the objects it will handle

| Fault | Seen before picks fail? | Picks lost per fault, simple alarms (B2) |
|---|---|---|
| Camera shift, 3–17 mm | Yes. The arm and bin signals see 6 mm (d′ 2.2 / 2.5); picks start failing at 10 mm [C] | Slow drift −1.2; sudden bump 3.2 [C, same data*] |
| Parking error, 3–17 mm | At the edge. The arm signal sees 6 mm, where picks already drop 6 points (CI −2 to +14) [C] | 28.5 [C, same data*] |

- **All position cases together** (camera, parking, camera + parking) [C]:
  - Same data*: B2 loses **16.2 picks per fault**; it picks the right repair first in 0.94 of cases.
  - On new objects (splits 0–3 only; partial, the run was stopped): 16.1 with thresholds re-tuned on the new objects'
    healthy picks, 14.6 with healthy references and thresholds re-tuned. See the table in `one_day_check.md`.
- **No detection (B0)** loses 604 per fault. This assumes nobody notices during the drift or for a full shift after it
  (2,400 picks, 8 h at 12 s per pick [A]).
- **The condition matters.** Without healthy picks of the new objects, B2's false alarms ranged from **0.6 to 316 per
  24,000 picks** (target 1) [C, 8 folds]. The new objects' healthy failure rate and their width and slip spread
  differed from the tuning objects'. Which alarm fired was not recorded.
- **Other limits** [C, A]: slow position wander must stay below 2 mm per axis (1 mm passes the gate, 2 mm fails).
  Random position error up to 5 mm per pick is tolerated. The bin-edge signal was reliable in 168/168 images, also
  with the object against a wall [M].

\* Same data = tuned and scored on the same 84 scenes (post-hoc diagnosis, 100 episodes per cell).

## Does not work, or not shown

- **Weak grip (10 → 1 N):** without the force reading it is seen only at 1 N, but picks fail from 2.5 N [M, C].
  - In simulation the force reading just returns the limit we set.
  - A real gripper can weaken while still reporting normal force.
- **Worn fingers (μ 0.7 → 0.2):** seen at μ 1/3, but picks fail from 0.5 [M, C].
- **Why the grip signals fail:** healthy closing width and slip vary by 14 / 13 mm (SD) from pick to pick, mostly
  within the same object (between scenes and repeat picks). Comparing with the same object's other scene did not help
  (post-hoc check: FAIL) [C]. Grip faults go to future work.
- **Mixed faults:**
  - **Camera + parking (10 + 10 mm):** the combined method failed, losing 43 / 200 / 964 picks per fault at drift
    lengths of 200 / 1,000 / 5,000 picks [C, same data*].
    - B2 caught it only through its pass/fail alarm and "every check", losing 32 / 41 / 68.
    - This was partly a design artefact: the case was measured at one size only, so its signals stay healthy until
      the drift ends.
    - The two causes were not told apart; B2's right-cause rate over all position faults was 0.76.
  - **Bin moved 10 mm:** not harmless; 37/84 picks succeed, with 21 timeouts [M]. The bin signal sees it (d′ 5.1)
    [C]. Its picks lost were not reported, because the run was stopped.
  - **Grip and position faults together:** not tested.
- **The combined method (M): NO-GO.** It lost 49.0 picks per fault against 16.2 for B2, on the same data (tuned and scored on the same 84 scenes), which
  favours M [C]. Step c was stopped for futility; it is not a completed pre-registered test.

## Future work (owner, 2026-12-25)
- How many normal picks of new objects the simple alarms need before their false alarms reach the target.
- Whether alarms on arm and bin position alone avoid the new-object problem.
- Weak grip and worn fingers (not to be retried with width and slip in this form).
