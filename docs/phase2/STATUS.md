# Phase 2: status

Updated 2026-12-25 ~08:55 IST: **writing stage.** The latest addition is the post hoc split of T1: about 81% of the gain comes from first grasps. Diagnosis and benefit are now stated separately. Results are frozen; no new trials, rules or directions. The owner's writing requests are done:
- `thesis_outline.md`: rewritten around contributions a–d, **proposed** until the guide approves it.
- `guide_summary.md`: one page for the guide.
- `thesis_numbers.md`: every number, with its source and type.
- Post hoc tables (labelled): `results/q10-posthoc/`.
- The rule result is stated in `final_result.md`'s summary.

Earlier the same day, ~08:30 IST: **FINISHED. The final experiment is done, and all results are frozen. No new direction is proposed.** The latest report is `HANDOFF.md`, newest entry first.

**Final experiment** (`final_result.md`; frozen code `c2c621f`; 2,160 scenes × 4 arms, 0 error items):
- **T1, e vs a** (the effect of correcting our own setup, not a new method; conditional on the 48 objects):
  - light +14.4% (objects fixed +10.9 to +17.9; objects resampled +6.1 to +23.0)
  - industrial +14.3% (+11.0 to +17.6; objects resampled +6.3 to +22.7)
  - Both pass.
  - **Mostly from better first grasps:** success 0.71 → 0.80; about 81% of the gain (post hoc split). A smaller part comes from retries.
  - The crop, camera and wall check were changed together.
  - This gain is separate from the diagnosis that the pilot's near-wall retry drop came mostly from its camera view and crop.
- **T2-light** passes: O vs e +13.0% (+9.7, +16.2) and O vs L +16.2% (+8.0, +24.3).
  - **Beside it: O vs e with pre-wake +2.6% (−0.4, +5.5).** Offloading's gain depends on the on-robot GPU staying awake.
- **T2-industrial** (descriptive): O vs e +0.2% (−2.4, +2.7).
- **Shift-model check** (`model_check.md`, added after the freeze):
  - The new model reproduces the frozen pilot results within the owner's limits.
  - The pilot's frozen simulator gives the same pass/fail on all three tests.

*Entry of 2026-12-24 ~21:45 IST, kept as a record:*

Updated 2026-12-24 ~21:45 IST. **Work has stopped for the owner's approval of the final experiment.** The latest report is `HANDOFF.md`, newest entry first. No trial has been run since the step-3 confirmation.

**Latest** (owner's instructions, 2026-12-24 ~21:00 and ~21:15 IST):
- **Offline scorer screen (development; no trials):** no-go. The mean gain was −2.1 points over 5 splits, against the needed +3 (`scorer_offline_check.md`). A small screen did not show enough gain to justify a full test, and learning is listed under future work.
- **Final experiment drafted:** `final_preregistration.md`, not approved and not run.
  - **Arms:** a, e, O and L on complete items, 45 fresh placements per object, about 12.6 h.
  - **Main tests:** e vs a, and O vs the best on-robot arm, on both robots.
  - **Power:** see §6 of the draft.
- **The near-wall study is dropped permanently.** The final experiment is the one above; afterwards every result is frozen.

*Entry of ~21:00 IST, kept as a record:*

**Since the entry below** (exploratory, pilot seeds only):
- **Wall experiment on hold.** The owner put the near-wall final experiment (`wall_preregistration.md`) on hold, after finding the pilot's crop and camera limits.
- **Checks run.** The crop, camera and wall checks were run: 5,341 rows, within the authorised limits. Results are in `crop_wall_result.md`; plan and dated changes in `crop_wall_checks_plan.md`.
- **The fixes.** A crop centred on the object, a wall check and a camera at 0.495 m remove most of the near-wall drop for GR-ConvNet. The remainder can't be told from zero.
- **Step 3: go by the owner's rule, by one run.** On first attempts, a better choice among GR-ConvNet's candidates gains +10.3 points [+4.2, +17.4]. The 10-point threshold needed 40 net runs of 400; the picker won 41.
- **Step 5.** A scorer plan is drafted (`scorer_plan_draft.md`). It is not run.
- **Corrections, dated, with the frozen numbers kept:** `pilot_report.md` (crop and camera view), `wall_effect_result.md` and `thesis_outline.md`.

*Earlier status (kept as a record):* updated 2026-12-24 after the near-wall analysis. Work had stopped for the owner's approval of the final experiment, and no trial had been run since the pilot.

**Pilot and frozen analysis (unchanged)**
- **Trials:** finished. The last trial ended at 12:42:26 IST; there were 0 scene errors, and the 8 error rows are counted as lost.
- **Frozen analysis `9f8628b`:** the main result. It ran once, 12:45:02–13:00:12 IST. Output: `results/q3-analysis-9f8628b/`.
- **Report:** `pilot_report.md`. C1 is a negative result. The post hoc checks are in section 3.
- **Decision note:** `decision_note.md`.
- **Headroom check:** `headroom_result.md`.
- **Rule predictions** (exploratory): `results/q5-rule-predictions/`.

**Owner's decisions, 2026-12-24**
- Studies A (`failure_overlap_preregistration.md`) and B (`confirm_preregistration.md`) are **dropped**, not on hold. Both files are kept as records.
- **The near-wall study is the final experiment.** After it, every result is frozen and no new direction is proposed. Other ideas are under future work in `thesis_outline.md`.
- No second bin and no extra trials beyond the final experiment's plan.

**Near-wall finding (exploratory, pilot data, no trials): `wall_effect_result.md`**
- **It reproduces from the raw trials.** Using the first failing seed's final pose:
  - within 50 mm of a wall: −36.1 points (−41.5 to −30.8), 152 of 379 states
  - elsewhere: −4.3 (−9.6 to +0.4)
- **Other explanations do not account for it:**
  - Corners are worse (−58), but one wall alone gives −34.
  - Tilt, failure type, distance moved and initial scene difficulty do not explain it.
  - The effect fades between 50 and 70 mm.
- **Two quantities, reported separately:**
  - the drop: −25.5 points against the scene's own first attempt
  - the share of failures that end near a wall: 40.1%, which depends on the bin and the objects
- **GR-ConvNet:** its match to scene difficulty is −16 near a wall cancelling +21 away. The text is corrected in the pilot report (§1.2, §3.5), the decision note (item 4), study A's draft and the thesis outline.
- **Items per shift** against the near-wall share (0–60%):
  - Free relocation gains 3% only at a share of 44% (light) or 48% (industrial). At this bin's 40%, it gains +2.7% / +2.5%.
  - A push costing 4 s or more never gains 3%; it breaks even at 6.8 s / 4.7 s.
  - The hand-placed stand-in gains +5.0% / +4.6%.
- **60 × 40 cm bin:** an ESTIMATED share of 16–20%. No gain is claimed for other bins.
- **Literature:** 11 queries, in `search_log.md`. Pushing away from walls is known (Danielczuk et al., CASE 2018). No work was found that chooses between push, model switch and server after a failure.

**Draft for approval: `wall_preregistration.md`** (final experiment; no trial has been run)
- **Cause:** fresh near-wall placements against fresh centre placements (C1), and against post-failure near-wall states (C2, ±15 points).
- **Remedy:** retry, switch, hand-placed, a push executed in physics with its time and energy charged, and free relocation.
- **Main result:** items per shift on both robots with the abandonment cap, as a curve over the near-wall share.
- **Size:** about 13,500 trials, about 11.9 h. This includes a push development stage on pilot states only (≤ 400 pushes) before freezing.
- **How the offloading rule combines** with pushing, offloading and giving up: §10.

**Questions for the owner**
- Approval of `wall_preregistration.md`, including stage 0 (push development on pilot states) and the C2 margin of ±15 points.
- **EGAD training set:** unreachable (QUT server timed out on 2026-12-24 at 15:27 IST). The final experiment does not need it.
