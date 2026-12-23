# Phase 2 Step 3 pilot: status

Updated 2026-12-23 15:35 IST.

- **Stage just finished:** restore check (Addendum 5 item 2), fork method, from commit `4864347` (clean tree), 08:33–14:53 IST. **Passed** on all 60 scenes (seeds 1800–1809 × 6 YCB objects): 2,026 trials per run, 1,246 after a failure, 496 at attempt 3, 728 masked after a failure; 24 scenes had a failure subtree. Every row matched exactly between the two fork runs and between fork and the uninterrupted run (largest pose difference 0 mm, 4×10⁻⁶ degrees); start controller states and object poses matched; 0 error rows. Replay (the fallback) was not needed. Files: `results/q3-pilot/restore_check.json`, `restore_check_rows.jsonl`, `restore_check_fork.log`.
- **Second EGAD screen, finished 15:30 IST:** 49 meshes re-prepared with EGAD's rule (longest side 6 cm, smallest at most 4.8 cm; trimesh 5.2.6); screening seeds 1900–1909, hand-placed band search only (no grasp executed). **42 of 49 qualify** (band on ≥ 8 of 10 placements); rejected: C1 (0/10), F0 (1/10), G1, G3, G4, G5 (0/10), G6 (6/10). By Addendum 1, 42 → all 42 plus the 6 YCB objects, K = 48 (no draw needed). Masses of the 42: 20.0–45.7 g, median 22.0 g, 15 at the 20 g floor. Files: `results/q3-pilot/screening.json`, `objects.json`, `egad_eval_meta.json`.
- **Object list frozen** (`results/q3-pilot/objects.json`).
- **Stage now:** clutter settling gate (30 scenes, seeds 3000–3029).
- **Pilot trials done:** 0 of 480 scenes. No pilot trial has run.
- **Errors:** none.
- **Temperature:** single-thread load takes Tctl from about 56 °C to 75 °C in about 8 s, so runs pause roughly half the time (75 °C pause, resume below 70 °C).
- **Time left for this stage:** under 30 minutes.
- **Questions for the owner:** none.

Next: clutter gate → final trial code → analysis code frozen → trials.

No grasp outcomes are shown here until all trials are finished.
