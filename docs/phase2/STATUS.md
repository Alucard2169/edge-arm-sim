# Phase 2 Step 3 pilot: status

Updated 2026-12-24, after the report was written. **Step 3 is finished, and work has stopped for the owner. Step 4 has not been started.**

- **Trials.** All are finished. The last trial ended at 12:42:26 IST.
  - Pilot: 480 scenes, 22,955 trials.
  - Clutter: 30 scenes, 1,487 trials.
  - 0 scene errors and 8 error rows, which are counted as lost.
- **Before any result was opened:**
  - The raw files were backed up and their SHA-256 recorded, in `results/q3-pilot/trials_sha256.txt` (pushed in `8586553`).
  - The inputs were hashed again: unchanged.
  - (The previous STATUS said "12:50"; it was committed at 12:44.)
- **Frozen analysis `9f8628b`.** It ran once, from 12:45:02 to 13:00:12 IST, with exit code 0. Output: `results/q3-analysis-9f8628b/`.
- **Report:** `docs/phase2/pilot_report.md`.
  - Gate at the ceiling (0.975): passes for both robots, both ways.
  - Gate at the measured hand-placed rate (0.612): only light (a) passes.
  - Post hoc checks, asked for by the owner, are in section 3; output in `results/q3-posthoc-hand-placed/`.
- **Questions for the owner:** none open. Whether and how to go to Step 4 is the owner's decision.
