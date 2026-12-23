# Phase 2 Step 3 pilot: status

Updated 2026-12-23 15:00 IST.

- **Stage just finished:** restore check (Addendum 5 item 2), fork method, from commit `4864347` (clean tree), 08:33–14:53 IST. **Passed** on all 60 scenes (seeds 1800–1809 × 6 YCB objects): 2,026 trials per run, 1,246 after a failure, 496 at attempt 3, 728 masked after a failure; 24 scenes had a failure subtree. Every row matched exactly between the two fork runs and between fork and the uninterrupted run (largest pose difference 0 mm, 4×10⁻⁶ degrees); start controller states and object poses matched; 0 error rows. Replay (the fallback) was not needed. Files: `results/q3-pilot/restore_check.json`, `restore_check_rows.jsonl`, `restore_check_fork.log`.
- **Stage now:** second EGAD screen (EGAD's rule for the 6 cm gripper, seeds 1900–1909): re-preparing the 49 meshes, then screening.
- **Pilot trials done:** 0 of 480 scenes. No pilot trial has run.
- **Errors:** none.
- **Temperature:** single-thread load takes Tctl from about 56 °C to 75 °C in about 8 s, so runs pause roughly half the time (75 °C pause, resume below 70 °C).
- **Time left for this stage:** about 1.5–3 hours (screen), then the clutter gate.
- **Questions for the owner:** none.

Next: object list → clutter gate → final trial code → analysis code frozen → trials.

No grasp outcomes are shown here until all trials are finished.
