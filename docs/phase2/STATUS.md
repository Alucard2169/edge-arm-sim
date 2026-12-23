# Phase 2 Step 3 pilot: status

Updated 2026-12-23 15:25 IST.

- **Stage just finished:** restore check (Addendum 5 item 2), fork method, from commit `4864347` (clean tree), 08:33–14:53 IST. **Passed** on all 60 scenes (seeds 1800–1809 × 6 YCB objects): 2,026 trials per run, 1,246 after a failure, 496 at attempt 3, 728 masked after a failure; 24 scenes had a failure subtree. Every row matched exactly between the two fork runs and between fork and the uninterrupted run (largest pose difference 0 mm, 4×10⁻⁶ degrees); start controller states and object poses matched; 0 error rows. Replay (the fallback) was not needed. Files: `results/q3-pilot/restore_check.json`, `restore_check_rows.jsonl`, `restore_check_fork.log`.
- **Second EGAD screen, 15:03–15:19 IST:** 49 meshes re-prepared with EGAD's rule (longest side 6 cm, smallest at most 4.8 cm; trimesh 5.2.6); screening seeds 1900–1909, hand-placed band search only (no grasp executed). **42 of 49 qualify** (band on ≥ 8 of 10 placements); rejected: C1 (0/10), F0 (1/10), G1, G3, G4, G5 (0/10), G6 (6/10). By Addendum 1, 42 → all 42 plus the 6 YCB objects, K = 48 (no draw needed). Masses of the 42: 20.0–45.7 g, median 22.0 g, 15 at the 20 g floor. Files: `results/q3-pilot/screening.json`, `objects.json`, `egad_eval_meta.json`.
- **Object list frozen** (`results/q3-pilot/objects.json`).
- **Clutter settling gate, 15:20–15:22 IST: passed**, 30 of 30 scenes settled in bin A with the view clear (rule: at least 90%). 41 of the 48 objects appear; 82 of the 90 object slots are EGAD. File: `results/q3-pilot/clutter_gate.json`.
- **Final trial code:** `scripts/q3_pilot_tree.py` and `sim/` are unchanged since `4864347`; the commit that carries this STATUS also holds the frozen object list and the gate results and is the commit the trials will run from.
- **Stage now:** analysis code: running its tests (one process, with the pause), then freezing it and recording its commit.
- *Correction:* the 15:35 update gave the screen's end as 15:30 IST; it ended at 15:19 IST and the update was pushed at 15:20.
- **Pilot trials done:** 0 of 480 scenes. No pilot trial has run.
- **Errors:** none.
- **Temperature:** single-thread load takes Tctl from about 56 °C to 75 °C in about 8 s, so runs pause roughly half the time (75 °C pause, resume below 70 °C).
- **Time left for this stage:** about 15–30 minutes (tests), then the pilot trials: about 36,000 trials, roughly 26–40 hours with the temperature pauses.
- **Questions for the owner:** none.

Next: analysis code frozen → trials (blinded) → analysis → results.

No grasp outcomes are shown here until all trials are finished.
