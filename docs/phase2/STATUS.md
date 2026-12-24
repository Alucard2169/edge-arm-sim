# Phase 2 Step 3 pilot: status

Updated 2026-12-24 12:50 IST. All trials are finished. No result has been opened yet, so there are still no grasp outcomes here.

- **Trials finished.** Both stages ran in one process from commit `502d0d5`, using trial code `c3afac5`, which is identical to `4864347`.
  - Pilot stage (`--stage tree`): 2026-12-23 15:40:41 to 2026-12-24 11:03:55 IST; 480 of 480 scenes; exit code 0.
  - Clutter stage (`--stage clutter-tree`): 11:03:55 to 12:42:26 IST; 30 of 30 scenes; exit code 0.
- **Errors:**
  - Scene errors: 0.
  - Error rows: 8, all in the pilot stage. 3 appeared by 08:36; 5 more appeared between 09:40 and 10:29.
  - The pause rule (Addendum 8) was never met, and the run never paused.
  - The error rows are kept and counted as lost. Their record, `results/q3-pilot/error_rows_record.jsonl`, is opened only now, with the results.
- **Temperature:**
  - The trial code paused before trials at Tctl 75 °C and resumed below 70 °C.
  - 15 progress lines, each taken when a scene finished, read above 75 °C during a trial, peaking at 76.9 °C. This will be reported as a deviation.
  - AC power stayed on throughout.
- **Raw results backed up and hashed (owner's point 6) before any was opened:**
  - Files: 49 trial files, the manifest, the progress log, the error record and the trial code's own STATUS file.
  - SHA-256 list: `results/q3-pilot/trials_sha256.txt`.
  - The trial files are now read-only.
  - Backup: a deterministic tar.gz plus a plain copy, outside the repository. Both were checked against the hashes.
  - The tar.gz SHA-256 is `1d9b6008…7373`.
  - All of this is committed and pushed with this update.
- **Inputs hashed again (Addendum 7) at 12:43 IST, before any result was opened:**
  - `scripts.q3_fingerprint_inputs --compare` printed `INPUTS UNCHANGED`.
  - All 234 object files, the 3 weight files and the environment record match, and the EGAD tarball's SHA-256 is unchanged.
  - The new fingerprint is in `results/q3-pilot/inputs_after_trials/`.
  - The trial and analysis code is unchanged since `4864347` and `9f8628b`.
- **Next:**
  - The frozen analysis (`9f8628b`) runs once, as committed: `python -m scripts.q3_pilot_shift --trials results/q3-pilot/trials --out results/q3-analysis-9f8628b`. It is one process, single-threaded, with the 75/70 °C pause.
  - Then comes the report, `docs/phase2/pilot_report.md`.
- **Questions for the owner:** none.
