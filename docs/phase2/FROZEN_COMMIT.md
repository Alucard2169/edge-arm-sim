# Frozen commit of the pre-registration

- v0.3: `31baa947ce72ea1e41ef994b0cf31074fe6b432a`
- v0.4: `f0e5f7859841dceae83e948194775ea4d86a9346` (committed 2026-12-22, before any pilot trial; Step 3 approved, Step 4 not approved)

The pilot's manifest records the commit it ran from. Changes after this point go into the addenda of `preregistration.md`.

## Final experiment (owner-approved 2026-12-24)

- Pre-registration: `docs/phase2/final_preregistration.md`; trial script `scripts/q10_final_trials.py`; analysis `scripts/q10b_final_analysis.py`.
- Frozen at commit: `c2c621fa3032316de5ccb3739b73ed80221c82f1` (recorded before any trial on placement seeds 2530–2574).
- Pre-run checks: stage 0 `results/q10-final/stage0.json`; made-up-data analysis `results/q10-final-fake/analysis.json`.
- Run: main trials 2026-12-24 22:31 to 2026-12-25 06:49 IST; timing at 06:55; analysis (once) at 06:59. All from the frozen code above; 0 error items.
- Added after the freeze, at the owner's request: the shift-model check `scripts/q10c_model_check.py` (`docs/phase2/model_check.md`), pushed in `91f3bdb` before any final result was opened, plus a dated correction to the pre-registration's §4. Neither changes a frozen script or the main analysis.
- **Results frozen** with `final_result.md` (2026-12-25).
