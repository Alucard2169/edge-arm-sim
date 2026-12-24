# Phase 2 Step 3 pilot: status

Updated 2026-12-24, after the report's second revision. **Step 3 is finished, and work has stopped for the owner. Step 4 has not been started.**

- **Trials.** All are finished. The last trial ended at 12:42:26 IST.
  - Pilot: 480 scenes, 22,955 trials.
  - Clutter: 30 scenes, 1,487 trials.
  - 0 scene errors and 8 error rows, which are counted as lost.
- **Before any result was opened:**
  - The raw files were backed up and their SHA-256 recorded, in `results/q3-pilot/trials_sha256.txt` (pushed in `8586553`).
  - The inputs were hashed again: unchanged.
- **Frozen analysis `9f8628b`** (the main result). It ran once, from 12:45:02 to 13:00:12 IST, with exit code 0. Output: `results/q3-analysis-9f8628b/`.
- **Report:** `docs/phase2/pilot_report.md`.
  - All four gate tests pass only when the edge model is assumed to succeed at 97.5% after failures.
  - At the measured hand-placed rates (0.842 first attempts, 0.612 after failures; post hoc), 3 of 4 pass, and industrial (a) fails.
- **Post hoc checks** (owner's requests, after the frozen result): report section 3.
  - `results/q3-posthoc-hand-placed/`
  - `results/q3-posthoc-measured-rates/`
- **Questions for the owner:** none open. Whether and how to go to Step 4 is the owner's decision.
