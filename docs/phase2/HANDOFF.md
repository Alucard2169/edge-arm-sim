# Handoff log (phase 2)

This file only reports. It contains no instructions: instructions come only from the owner, in chat. The newest entry comes first. No passwords, keys or personal details are kept here (the repository is public).

---

## 2026-12-25 13:31 IST. Status: waiting for decision (phase 3 literature study; branch `phase3-p2p-fleet`)

**Latest commit:** `a84bae5` on `phase3-p2p-fleet`. This entry is committed on top of it and copied to `phase2-c1-pilot`.

**Done:** literature only, with no simulation or trials. Thesis files, frozen results and frozen scripts are unchanged.
- **Deliverables** in `docs/phase3/`:
  - `carry_over.md`
  - `review.md` (3,400 words)
  - `papers.md`
  - `search_log.md` (395 queries)
  - `gap.md`
  - `headroom_plan.md` (not run)
  - `reading_guide.md`
- **Notes:** `research_notes/P2P fleet task reallocation/`.

**Main findings:**
1. **Measured failure numbers:**
   - Wi-Fi drops, one car plant: 0.13 per AGV per day, about 4.7 s each.
   - AGV breakdown rates and controller outages: we found no published measurement.
2. **Peer-to-peer against a fair central controller:** it rarely wins. In the fairest comparison central was better on average; peer-to-peer won only when urgent, dynamic and large demand occurred together.
3. **We found no published paper that:**
   - tests breakdowns, order spikes and link loss together
   - compares peer-to-peer reallocation with a backup controller, an offline task queue, better coverage or a spare robot
4. **Learning and LLM dispatch** beat only weak or untuned rules.

**Problems:**
- Several papers were read only as abstracts or snippets, because ScienceDirect, Springer and IEEE Xplore were blocked or unreachable. De Ryck 2022's numbers were not extracted.
- The two Wi-Fi papers probably share one dataset.
- The research was interrupted once by the usage limit and resumed; no work was lost.

**Recommendation (`gap.md`):** no gap is strong yet. The best candidate is a controller failure compared against a fair simple fix, but only through the headroom check. A rough bound, on assumed values: a controller up 99% of the time costs at most about 1%, under the 5% stop threshold. So the check would likely stop the follow-on.

**Decisions needed:**
1. Run the one-day headroom check (`headroom_plan.md`), or close the follow-on now?
2. If it runs: are the plausible set and the 5% threshold acceptable as written?

**Update 13:39 IST (owner):** `headroom_plan.md` is not run on this branch, because the `phase3-headroom` session covers it; the literature stage is closed, with no further searches.

---

## 2026-12-25 08:55 IST. Status: finished (T1 split added; wording corrected; results frozen)

**Latest commit:** `1cb59e0`. This entry is committed on top of it.

**Owner's instructions:** split T1, separate the diagnosis from the benefit, and correct the pre-registration claim. Existing data only; no new trials. All five items are done.

**1. Split of T1 (e vs a), post hoc.**
- Method: e's rates (and CPU work) are swapped into a's policy, with the GPU awake, in the frozen shift model. B = 50,000, with the main analysis's weights.
- Script `scripts/q10d_posthoc_tables.py --split-only`; output `results/q10-posthoc/posthoc_t1_split.json`.

| Robot | First attempt only | Retries only | Both (= T1) |
|---|---|---|---|
| Light | +12.3%; objects fixed +9.1 to +15.6; objects resampled +4.6 to +20.4 | +3.5%; +1.4 to +5.6; −0.1 to +8.1 | +14.4%; +10.9 to +17.9; +6.1 to +23.0 |
| Industrial | +12.3%; +9.2 to +15.5; +4.7 to +20.3 | +3.4%; +1.4 to +5.3; +0.0 to +7.7 | +14.3%; +11.0 to +17.6; +6.3 to +22.7 |

- **First grasps account for about 81% of the gain,** averaged over both swap orders:
  - light 80.8% (objects fixed 70.0–91.9%; objects resampled 58.2–100.8%)
  - industrial 81.3% (71.1–91.6%; 60.1–99.7%)
- These match the outside check.
- Abandonment change: −5.4 points (first only), −1.9 (retries only), −6.5 (both).
- **The parts add to more than the total.** With better first grasps, fewer items need a retry, so better retries matter less.
- **The retry part mixes better perception with different leftover states,** because each setup retries from its own failures. This is stated wherever the split appears.

**2. Two separate findings,** in contribution (c), the guide summary, `final_result.md`, `STATUS.md` and the outline's abstract, results and conclusions:
- **Diagnosis (exploratory):** the pilot's near-wall retry drop came mostly from the camera view and crop.
- **Benefit (T1):** about 14% more items on these 48 objects, mostly from better first grasps (success 0.71 → 0.80), with a smaller part from retries.
- No document now says or implies that the 14% came from fixing retries near walls. The outline says explicitly that the benefit is not a near-wall retry fix.

**3. Stated everywhere the benefit appears:** the final experiment changed the crop, camera height and wall check together, so it can't show which of them improved first grasps.
- Added to `final_result.md` §9 (limits) and to the outline's discussion.

**4. The pre-registration claim is corrected** in the guide summary, the outline's abstract and contribution (d):
- The pilot and the final experiment were pre-registered.
- The crop, camera and wall checks were exploratory, with dated plan changes.
- **Phase 1, only as the repository records it:**
  - `docs/objective.md` was written before any P0-2 to P0-5 result.
  - The P1-2 grasp measurement and the P2-2b bound validation had protocols committed before their runs. H2c itself was added after earlier results.
  - No advance protocol is recorded for the P3 studies. The deployment rule's first step was added after a first run.

**5. `thesis_numbers.md`:** rows 54c–54f, all post hoc.
- **Guide summary length:** about 670 words, compacted to fit one page (limits and chapters run as single paragraphs).

**Heads-up:** none new. The `.gitignore` change is still not committed.

**Status: finished.** Results are frozen, and no new direction is proposed.

**Decisions needed:** none. The outline waits for the guide.

---

## 2026-12-25 08:40 IST. Status: finished (writing stage done; results frozen)

**Latest commit:** `602385d`. This entry is committed on top of it.

**Owner's instructions (writing only):** no new trials, rules or directions. All six items are done.

**1. The rule result is stated as a main finding.** It is in `final_result.md`'s summary and §5, and in `thesis_outline.md`'s abstract, results and conclusions.
- θ was undefined on both robots, so the rule never switched plans.
- **Light robot, 8 h:** against the best fixed policy (on-robot e-L with pre-wake), every interval is below 0:

  | Availability | Rule vs best fixed |
  |---|---|
  | 0.5 | −8.7% (−12.2, −5.7) |
  | 0.75 | −8.1% (−12.2, −4.5) |
  | 0.95 | −7.6% (−12.4, −3.4) |

- **Industrial robot:** +0.6% to +1.8%, all intervals including 0.
- **Abandonment** is beside each comparison: rule 12.6–13.3%, best fixed 15.3%, e-e-e 14.1% (evaluation half).
- **The reason:** it kept the GPU awake while offloading.
- **Why θ is undefined** (post hoc explanation): on the selection half the battery-limited branch abandons 15.8–17.5%; it needed ≤ 13.2% (e-e-e). Source: `results/q10-posthoc/posthoc_theta.json`.

**2. Post hoc table P1** (light robot; all scenes; B = 10,000). Script `scripts/q10d_posthoc_tables.py`; output `results/q10-posthoc/posthoc_tables.json`. Tables in `thesis_outline.md` and `final_result.md` §10.

| Comparison | 50% | 75% | 95% | 99.1% |
|---|---|---|---|---|
| Ideal rule vs e with pre-wake | +1.3% (−0.2, +2.8) | +2.1% (−0.2, +4.2) | +2.6% (−0.3, +5.4) | +2.7% (−0.3, +5.6) |
| Rule vs e awake | −0.1% | −0.1% | −0.1% | −0.1% |
| Rule vs e with pre-wake | −9.3% | −9.3% | −9.3% | −9.3% |
| Offloading with on-demand wake vs e with pre-wake | −7.1% | −2.4% | +1.7% | +2.6% |

- The ideal-rule intervals all include 0, matching the outside check. It is described as a reference, not a proposed method.
- Offloading with on-demand wake breaks the latency limit at 50% (49.9% of attempts over 1 s) and at 75% (24.9%).

**3. e with pre-wake vs e awake** (light robot; post hoc; a shift-model result, assuming each perception is predicted 3.5 s ahead):
- **+10.2% (+10.1, +10.3).**
- GPU grid: +1.7% (4 W, 3 W) to +16.3% (10 W, 0.5 W).
- Sleep entry 0 / 0.5 / 2 s: +10.5% / +10.2% / +9.1%.

**4. `thesis_outline.md`** is rewritten around contributions a–d, with RQ1–RQ3, a draft abstract, a results summary, draft conclusions and 10 proposed chapters.
- The title is kept.
- It is marked **proposed** until the guide approves it.

**5. `guide_summary.md`:** one page in plain language.

**6. `thesis_numbers.md`:** 94 entries, each with its source file and type (confirmatory, descriptive or post hoc).

**Heads-up, in full:**
- **On the evaluation half only, the ideal rule's intervals exclude 0:**

  | Availability | Ideal rule vs e with pre-wake, evaluation half |
  |---|---|
  | 50% | +2.7% (+0.6, +4.8) |
  | 75% | +4.1% (+1.0, +7.3) |
  | 95% | +5.3% (+1.2, +9.3) |
  | 99.1% | +5.5% (+1.3, +9.7) |

  - On all scenes the intervals include 0. All scenes is the primary post hoc panel, because it has twice the data and matches the main analysis. Both panels are reported.
  - The difference shows how uncertain this 1–5% margin is. Nothing here is a test.
- **Correction to my earlier wording** (`final_result.md` §5, `thesis_outline.md`): θ was undefined because the battery-limited branch (offload when up, GG-CNN2 when down) abandons too much on the selection half. It was not L-L-L's own 19.5% that mattered. Corrected in both files; no number changed.
- **Not committed:** the user's `.gitignore` change.

**Status: finished.** Results are frozen, and no new direction is proposed.

**Decisions needed:** none. The outline waits for the guide.

---

## 2026-12-25 08:30 IST. Status: finished (final experiment done; results frozen)

**Latest commit:** `d9de674` (raw data, report and model check). This entry is committed on top of it.

**Run:** from the frozen code `c2c621f`, with nothing changed.

| Stage | Time (IST) | Details |
|---|---|---|
| Main trials | 22:31–06:49 | 8.31 h. 2,160 scenes × 4 arms = 8,640 complete items. **0 error items.** |
| Timing | 06:55 | Quiet CPU, after all trials |
| Analysis | 06:59 | Run once |

The total is about 8.5 h, within the 15 h limit. Outcomes were not looked at during the run.

**Main result** (`docs/phase2/final_result.md`):
- Analysis: `results/q10-final/analysis.json`.
- Raw data: `results/q10-final/trials.jsonl` and `timing.json`.

**T1, e vs a:** the effect of correcting our own perception setup, not a new method.
- Inference is conditional on the 48 objects, and the claim is limited to them. This was chosen after the power calculation and before any trial.

| Robot | Gain | 95%, objects fixed | 95%, objects resampled | Abandonment change | 3% test |
|---|---|---|---|---|---|
| Light | +14.4% | +10.9% to +17.9% | +6.1% to +23.0% | −6.5 points | passes |
| Industrial | +14.3% | +11.0% to +17.6% | +6.3% to +22.7% | −6.5 points | passes |

**T2-light** (objects resampled) **passes**, with O vs e with pre-wake beside it:

| Comparison (light robot) | Gain | 95% interval |
|---|---|---|
| O vs e | +13.0% | +9.7% to +16.2% |
| O vs L | +16.2% | +8.0% to +24.3% |
| **O vs e with pre-wake** | **+2.6%** | **−0.4% to +5.5%** |

The pre-wake gain is below 3% and its interval includes 0, so by the wording rule: **offloading's gain depends on the on-robot GPU staying awake.**

**T2-industrial** (descriptive): O vs e +0.2% (−2.4% to +2.7%); O vs L +17.3% (+9.3% to +25.2%).

**Sensitivity:**
- **GPU grid:** O vs e ranges from +1.9% (4 W awake, 3 W asleep) to +21.4% (10 W, 0.5 W). O vs e with pre-wake reaches 3% with an interval above 0 only at 10 W awake with 0.5–1.1 W asleep.
- **Sleep entry:** 0 / 0.5 / 2 s gives O vs pre-wake +2.2% / +2.6% / +3.6%.
- **Timing factors** ×1, ×5 and ×10 change nothing that matters (the CPU work is a few ms per attempt).

**Rule recompute (secondary):**
- θ is undefined on both robots: L's abandonment is too high for the cap.
- On the light robot, 8 h, the rule loses about 8% to on-robot e-L with pre-wake (for example −8.1% (−12.2, −4.5) at availability 0.75).
- On the industrial robot it is within −0.1% to +1.8% of the best fixed policy, with intervals including 0.

**Checks:**
- The closed form matches the Monte Carlo within 0.5% for 18 of 18 cases.
- Near-wall share of retriable failures: a 48%, e 35%, O 40%, L 55%.
- The pilot's after-failure results apply only to the pilot's setup. This is stated in the report.

**Shift-model check:** added after the freeze, at the owner's request. Details in `docs/phase2/model_check.md`; outputs in `results/q10-model-check/`.
- **Had any final result been seen?** No. The request arrived at about 08:08 IST, after the chain had finished at 06:59.
  - No outcome file had been opened; only `progress.log` and `chain.log` counts had been read.
  - The script and plan were pushed in `91f3bdb` (08:18) before any result was read. No new trials.

1. **Reproduction of the frozen pilot with the new model** (evaluation half, scene-level chains, pilot durations, no CPU time): **agreement on both robots.**

   | Robot | Gain | New model | Frozen |
   |---|---|---|---|
   | Light | L-L-L vs H-H-H | −4.5% | −4.0% |
   | Light | O vs H-H-H | +17.1% | +16.9% |
   | Industrial | L-L-L vs H-H-H | −15.2% | −15.4% |
   | Industrial | O vs H-H-H | +4.0% | +3.8% |

   - Items agree within 0.8% (limit 3%). Gains agree within 1.0 point (limit 2 points).
   - **Why the outside check missed L-L-L:** L-L-L vs H-H-H is the pilot figure most sensitive to its inputs.
     - On the selection half it is +10.4%; on the whole pilot +2.6%; with retries that ignore the scene-level chains, +5% to +7.5%.
     - Over the same choices, O vs H-H-H stays within +14.6% to +21.2%.
     - The likely cause is that the outside check did not use the evaluation-half scene-level chains. This is an inference, not confirmed.
2. **Final data through the pilot's frozen simulator** (signal map, 30 s GPU timer):

   | Comparison | Pilot simulator | Main analysis |
   |---|---|---|
   | e vs a, light | +15.6% | +14.4% |
   | e vs a, industrial | +15.0% | +14.3% |
   | O vs e, light | +12.4% | +13.0% |
   | O vs L, light | +15.7% | +16.2% |
   | O vs e, industrial | −0.4% | +0.2% |

   - The pilot's own closed form gives +14.4% for T1-light. The gap there is the noise of its 30-seed estimate.
   - Pre-wake exists only in the new model.
3. **No test changes pass/fail or Holm rejection between the two models.** The frozen analysis remains the main result.
4. **Dated correction** in `final_preregistration.md` §4: the shift model is new and simpler, not the pilot's. Nine differences are listed.

**Heads-up, in full:**
- **The light robot's offloading gain is about the GPU's sleep policy, not about offloading's perception.** O and e have nearly the same success rates (item success 0.859 vs 0.863). Against e with pre-wake, O's gain is +2.6% (−0.4, +5.5).
- **The GPU figures (7 W, 1.1 W, 3.5 s) come from forum posts.** O vs e on the light robot spans +1.9% to +21.4% over the varied grid.
- **T1 is conditional on these 48 objects.** Its object-resampled intervals are wide: +6.1% to +23.0% on the light robot.
- e is worse than a on 9 of the 48 objects (for example, scissors 0.91 → 0.60, EGAD G0 0.76 → 0.51).
- **Not committed:** the user's `.gitignore` change.

**Status: finished.** All results are frozen. No new direction is proposed. The thesis outline stays "proposed" until the owner's guide has seen it.

**Decisions needed now:** none.

---

## 2026-12-24 22:35 IST. Status: running (final experiment frozen; main run starting)

**Frozen commit:** `c2c621f`, recorded in `FROZEN_COMMIT.md` before any trial on seeds 2530–2574. This entry is committed on top of it.

**Approval (owner, ~21:50 IST)** with these changes, all in `docs/phase2/final_preregistration.md`:
1. **T1** (e vs a) is conditional on the 48 objects. The claim is limited to them, and the object-resampled interval is reported beside it.
   - This was chosen after seeing the power calculation and before any trial.
   - T1 is described as the effect of correcting our own setup, not as a new method.
2. **T2-industrial** is descriptive. The Holm family is now 3 tests: T1-light, T1-industrial and T2-light.
3. **e with pre-wake,** in the shift model, is a stronger on-robot baseline.
   - It is reported next to T2-light everywhere, with the wording rule.
   - It is included in the rule comparison.
   - Sleep entry [A] is 0.5 s at awake power, varied over 0, 0.5 and 2 s.
4. **The GPU figures are varied:** awake 4, 7 and 10 W × asleep 0.5, 1.1 and 3 W. The 7 W, 1.1 W and 3.5 s values come from forum posts.
5. **Accepted as proposed:** 45 placements, O's wall check on the robot, e on the robot when the link is down, and timing factors × 1 and × 5 with sensitivity.

**Pre-run checks: all passed.**
- **Stage 0** (`results/q10-final/stage0.json`; development seeds only):
  - reproduction of the pilot's GR-ConvNet grasp, the pilot's GG-CNN2 grasp and the JPEG-20 roundtrip: 20 of 20 each
  - determinism: 46 of 46 attempt rows identical, 0 errors
  - raised camera clear: 10 of 10
  - **projected total: 8.5 h**
- **Full analysis on made-up data** (`results/q10-final-fake/analysis.json`): it ran in 3.2 min with B = 50,000, and the Monte Carlo check of the closed form agreed within 0.5% in 18 of 18 cases.
- **Committed and pushed:** all scripts and the pre-registration.

**Running now:** `scripts/q10_run.sh` runs, in order:
1. the main trials: 2,160 scenes × 4 arms
2. the timing run on a quiet CPU
3. the analysis, once

**Outcomes are not looked at during the run.** Only `results/q10-final/progress.log` is read, and it holds scene and error counts, elapsed time and the projection.

**Decisions needed now:** none.

---

## 2026-12-24 21:45 IST. Status: waiting for decision (scorer screen no-go; final experiment drafted; near-wall study dropped)

**Latest commit before this entry:** `85295e4` (this entry is committed on top of it).

**No trials were run.** No grasp was executed: the screen re-rendered the step-3 scenes for depth patches only.

**A. Offline scorer screen (DEVELOPMENT): NO-GO.**
- **Full record:** `docs/phase2/scorer_offline_check.md`. Data: `results/q9-scorer-offline/scorer_offline.json`.
- **Order of events:**
  - **21:09 IST:** the settings and the 3-point rule were committed (`20817f7`), before any patch or model existed.
  - **21:18 IST:** after the side agent's note, your changes were recorded (`c6b1d37`). Before that, training had been started and stopped twice, before it reached the evaluation step:
    - once because the CPU was at 83 °C and the script did not pace (a 75/70 °C pause was then added)
    - once for your change
  - **No scorer result existed or was seen** before `c6b1d37`.
- **Reproduction:** all 100 scenes' candidates were rebuilt exactly, 1,000 patches.
- **Scoring (your rule):**
  - **Top-ranked grasp:** its 6 runs.
  - **Other candidates:** their 2 first runs.
  - **Scenes where the scorer picks the top-ranked grasp:** 0.
  - **Training:** first runs only.
  - **Test objects:** never seen.

| Training objects | Mean gain over 5 splits | Interval (objects, then scenes; not used) |
|---|---|---|
| 9 | −9.1 points | [−14.5, −4.0] |
| 18 | −5.2 | [−9.9, −1.1] |
| **36** | **−2.1** (needed ≥ +3.0) | [−5.2, +0.9] |

- **Wording, as instructed:** "a small screen did not show enough gain to justify a full test". Learning stops and is listed under future work in `thesis_outline.md`, item 10.
- **Context at 100% training:**
  - **Success of the chosen grasp:** top-ranked 0.787, scorer's choice 0.766, random candidate 0.620.
  - **How often the scorer departs from the top-ranked grasp:** in 33% of scenes.
  - **Test loss:** the scorer beats a constant predictor (0.634 against 0.668), but its choices are worse than GR-ConvNet's top-ranked grasp.
- **Error chances at the observed k = 33,** from run noise only:
  - a scorer with no real gain passes **4.2%** of the time
  - one with a true 5-point gain fails **6.9%** of the time
  - The table for k = 10–100 is in the file.

**B. Final experiment drafted: `docs/phase2/final_preregistration.md`** (draft; not approved; nothing run).
- **Arms:**
  - **a:** the pilot setup
  - **e:** the fixed setup
  - **O:** e offloaded on JPEG-20 depth
  - **L:** GG-CNN2 with the raised camera and the wall check
  - **No scorer arm** (no-go).
- **Complete items:** up to 3 attempts, each retry from that arm's own failure.
- **Placements and size:** 45 fresh placements per object (seeds 2530–2574), 2,160 scenes × 4 arms, about **12.6 h** in all.
- **Main tests:** 4 tests, one Holm family, with the pilot's coverage correction, the 3% test and the 1-point abandonment guardrail.
  - **T1:** e vs a, on both robots.
  - **T2:** O vs the best on-robot arm, on both robots. It is an intersection–union test: O must pass against both e and L.
- **Also in the draft:**
  - §7: the rule recomputed across link availability
  - §8: perception timing on a quiet CPU, including the crop and wall check, charged in time and energy
  - §0: a clear statement that the pilot's after-failure results apply only to its own setup

**Power** (planning only; existing data; `results/q9-final-power/power.json`):

| Test, at 45 placements per object | Planning effect | Power: pessimistic / optimistic / objects fixed | Detectable gain at 80% |
|---|---|---|---|
| T1-light, e vs a | +10.1% | 0.43 / 0.58 / 1.00 | 14.1% / 12.2% / 5.8% |
| T1-industrial, e vs a | +10.2% | 0.49 / 0.65 / 1.00 | 13.5% / 11.6% / 5.5% |
| T2-light, O vs e and O vs L | +13.3% and +18.4% [A] | about 0.80–0.96 for both parts together | |
| T2-industrial, O vs e | 0% [A] | expected to fail | |

**Heads-ups:**
1. **T1 is underpowered if objects are resampled,** as in the pilot. The spread between objects of e − a (SD about 18 points, from thin data) dominates the interval, and more placements barely help.
   - With objects resampled, T1 has about **43–65%** power at the planning +10%.
   - Conditional on the 48 objects, it has about **100%** power, but the claim then covers these objects only.
   - This needs your decision.
2. **T2-industrial is expected to fail.** With equal success, the industrial robot gains nothing from offloading in this model, and "no gain of 3%" is also unlikely to be shown.
   - The light robot's expected gain comes from the add-on GPU sleeping. That uses the forum-sourced GPU figures.
3. **The planning rates for L are the pilot's GG-CNN2 rates [A].** No data exist for GG-CNN2 under the fixed setup. O's rates are taken as e's [A].
4. **Correction to the earlier step-5 draft:** the robots' computers were swapped there. In `sim/params.py` the light robot's main computer is an Intel NUC (with an AGX Orin add-on GPU), and the industrial robot's is a Xavier NX. Fixed in `scorer_plan_draft.md`; the final draft uses × 1 for the light robot (NUC) and × 5 for the industrial robot (NX) [A].
5. **The power script was revised once** after its first run. The first version redrew every object's true rates from wide posteriors, which is pessimistic. The optimistic and objects-fixed modes were added, and all three are reported.

**C. The near-wall experiment is dropped permanently.** `wall_preregistration.md` is marked so.
- **Final experiment:** the one in B.
- **Thesis outline:** its scope, RQ3, contribution 3 and chapter 7 are rewritten to match and marked as **proposed** for your approval. Future work now includes the near-wall study (item 9) and the learned scorer (item 10).
- **Also updated:** `STATUS.md`, `crop_wall_result.md` (pointer to the screen) and `scorer_plan_draft.md` (marked superseded).

**Decisions needed from the owner:**
1. **Approve, change or reject** `final_preregistration.md`: its arms, the 4-test family and the intersection–union form of T2.
2. **Inference target for the main tests:**
   - objects resampled, as in the pilot, with T1 at about 43–65% power
   - or conditional on the 48 objects, with T1 at about 100% power, claims limited to these objects
   - With objects resampled, placements could drop to 30 per object (about 8.8 h) at little cost.
3. **Where O's wall check runs:** on the robot, as proposed and conservative, or on the edge.
4. **O's fallback when the link is down:** e on the robot, as proposed.
5. **Timing factors [A]:** × 1 for the light robot (NUC), × 5 for the industrial robot (Xavier NX).
6. **Approval of the revised thesis-outline scope, RQ3, contribution 3 and chapter 7.**

---

## 2026-12-24 20:55 IST. Status: waiting for decision (steps 1–4 finished; step 3 is a go by the rule, by one run)

**Latest commit before this entry:** `4ebf147` (this entry is committed on top of it).

**Finished:** every authorised stage. No trial is running and none will start without the owner.
- **Step-3 first runs:** 2,000 trials (`results/q8-crop-wall/cand_trials.jsonl`).
- **Confirmation:** 488 trials (`confirm_trials.jsonl`). In 78 of 100 scenes the picker chose the top-ranked grasp, so one run counted for both.
- **Checks:**
  - 0 error rows.
  - Candidates rebuilt identically in all 100 scenes.
  - The picker's choices and the shared perturbations were re-checked independently from the raw rows. The gap matches.
- **Trials against the limits:**
  - steps 2–3: 3,588 grasp trials + 305 state replays, against 4,000
  - fix (e): 656 + 304, against 1,000
  - confirmation: 488, against 800
- **Full report:** `docs/phase2/crop_wall_result.md`. All numbers: `results/q8-crop-wall/analysis.json`. Log: `analysis_final.log` (local; logs are not committed).

**Step 3: room for a better grasp choice on first attempts** (setup e, 100 scenes, scored on the 4 new runs only; 95% intervals over objects, then scenes):

| | Success per run |
|---|---|
| Top-ranked grasp (baseline) | 0.778 [0.682, 0.868] |
| Picker's choice | 0.880 [0.804, 0.944] |
| **Gap** | **+0.103 [+0.042, +0.174]** |

- **Random-choice reference** (mean of all candidates' first runs): 0.622 [0.554, 0.688].
- **The old "any of 10" number, given only as a luck example:** 0.94. If all candidates were equally good, luck alone would give 0.905. It is not room for learning.
- **The picker is not perfect:** with 2 runs per candidate it sometimes chooses wrongly, so the true room could be larger. This is not used to change the decision.
- **Per object:** in `analysis.json` (`step3.per_object`).
  - 15 of 48 objects have a positive gap and 2 a negative one (EGAD E6 and F3, −0.125 each). 31 show no gap.
  - In the 22 scenes where the picker chose another grasp, it did better in 16, worse in 2 and tied in 4.

**Step 4: GO by the owner's rule** (gap ≥ 10 points and lower 95% bound > 0): gap +10.25 points, lower bound +4.2.

**Heads-up: the go is fragile on the 10-point part.** These checks are post hoc, added after the result was seen, and do not change the decision.
1. **It passed by one run.** The picker won 41 more of the 400 new runs than the baseline; 10 points needed 40.
2. **Leaving out one object:** removing any one of 12 objects would put the gap below 10 points. The lowest is 8.7 without EGAD G0; the highest is 10.7.
   - **Object-weighted gap:** 10.4 points.
3. **The lower-bound part is clear** (+4.2). So there is room for a better choice among GR-ConvNet's own candidates, but whether it is above or below 10 points can't be told.
4. **The luck effect is visible.** The picker's choices succeeded 0.96 in the first runs that chose them, and 0.88 in the new runs.
5. **The picker is a reference, not a method:** it used 2 physics runs per candidate. Step 3 does not show that a scorer working from images can capture the room.
6. **Scope: first attempts only.** Objects start at least 70 mm from every wall. Learning near walls was not tested, and no claim about walls is made.

**In items per shift** (post hoc, not part of the rule; setup e on retries; pilot durations and power; no compute time from this run):

| First attempt | Light | Industrial | Abandoned (cap 16.0%) |
|---|---|---|---|
| Top-ranked (e) | 632 | 862 | 12.8% |
| Picker's choice | 697 | 945 | 5.9% |
| **Gain** | **+10.3% [+4.2, +18.3]** | **+9.5% [+3.7, +17.3]** | |

- **Compared with the hand-placed grasp:** the gain is close to the hand-placed grasp's on the first attempt, +11.5% / +10.4% against e.
- **The hand-placed grasp on the same 100 scenes:** 0.89, one try each.

**Step 5: a draft only** (`docs/phase2/scorer_plan_draft.md`; nothing run, nothing frozen).
- **What it is:** a small CNN of about 30,000 parameters that re-ranks GR-ConvNet's 10 wall-feasible candidates.
  - **Inputs:** 64 × 64 local depth patches plus the network's quality value.
  - **Not given:** wall distance or any position.
- **Fixed for every method:** setup e and the same wall check.
- **Objects:** 4 object folds, so test objects are never seen in training.
- **Seeds:** new, 2470–2475 for training and 2480–2483 or 2480–2489 for testing.
- **Compared:** against e's top-ranked grasp and the hand-placed reference, in success and items per shift on both robots.
- **Timing:** compute is charged from a separate clean timing run. Training time and run time are reported.
- **Size:**
  - **Option A:** ≤ 7,500 trials, about 5 h. Detects a gain of about 5 points.
  - **Option B:** ≤ 10,100 trials, about 7 h. Detects about 3 points, which is about 3% items per shift.

**Also done:**
- **Dated crop and camera corrections, with the frozen numbers kept** and stated to apply to the pilot's setup (camera 0.40 m, GR-ConvNet's central crop, GG-CNN2's full image, no wall check). They are in `pilot_report.md` (header and §6), `wall_effect_result.md` and `thesis_outline.md` (rows marked †).
- **Updated:** `STATUS.md`, and the plan's dated log (20:50 IST, post hoc additions).

**Other heads-ups:**
- **Every after-failure result in the pilot describes the pilot's perception setup.** That covers retries, switching, masks, hand-placed after failure, offloading's after-failure rates, q5 and q6.
  - **C1 is not re-run.** One exploratory pointer only: against setup e, the hand-placed grasp adds nothing on retries (−1.1% / −1.0%). That points to less room for escalating after a failure, not more.
- **GG-CNN2 was not re-run with fixes.**
- **The wall check's fallback** was used in 5% of d and e trials in the fix stage.
- **The near-wall experiment's premise is mostly gone under setup e:** the remaining near-wall drop is −0.082 [−0.224, +0.076]. Its pre-registration stays ON HOLD.

**Decisions needed from the owner:**
1. **Step 5:** run the scorer plan, change it, or stop here. The rule says go, but by one run.
2. **If run:**
   - option A or B
   - the proposed pass rule: lower bound > 0, and ≥ 3% items per shift on both robots after compute, within the cap
   - the seeds
   - whether step 3's 2,000 first runs may be added as training data
   - the laptop-to-robot timing factors (×5 light, ×1 industrial)
3. **The near-wall experiment** (`wall_preregistration.md`): drop it, revise it under setup e, or keep it on hold.
4. **Which experiment is the thesis's final experiment** (the scorer, a revised wall study, or none), and how RQ3, contribution 3 and chapter 7 of `thesis_outline.md` change.

---

## 2026-12-24 19:20 IST. Status: running (step 2 finished; step 3 started with setup e)

**Latest commit before this entry:** `2b291ff` (this entry is committed on top of it).

**Finished:**
- **Setup e:** 760 rows (`fixe_trials.jsonl`).
- **First attempts with d and e:** 400 trials (`first_trials.jsonl`).
- **Crop and view geometry:** `crop_flaw.json`.
- **Analysis:** `analysis.json` and `analysis_step2.log`.
- **Checks:**
  - 0 error rows and 0 replay mismatches.
  - Determinism 20 of 20.
  - The raised camera saw no robot body in the bin on any of the 304 states.
- **Wall check without a feasible grasp:** 23 of 456 trials each for d and e (5%). The setup then fell back to the unrestricted best grasp, as specified.

**Results** (exploratory; pilot seeds; 95% intervals from a two-stage bootstrap over objects, then states or scenes).

**1. Paired change in success against the pilot setup (a), on the same 152 near-wall and 152 away states (main measure):**

| Setup | Near-wall success | Near-wall change vs a | Away success | Away change vs a |
|---|---|---|---|---|
| a, pilot (central crop, camera 0.40 m) | 0.263 | — | 0.592 | — |
| b, crop centred on the object | 0.428 | **+0.164 [+0.053, +0.282]** | 0.592 | 0.000 [−0.119, +0.112]: can't tell |
| c, central crop + wall check | 0.237 | −0.026 [−0.085, +0.032]: can't tell | 0.572 | −0.020 [−0.055, +0.000]: can't tell |
| d, b + c | 0.520 | **+0.257 [+0.146, +0.377]** | 0.612 | +0.020 [−0.107, +0.136]: can't tell |
| e, d + camera at 0.495 m | **0.648** | **+0.385 [+0.271, +0.496]** | **0.730** | **+0.138 [+0.014, +0.261]** |
| hand-placed (reference; no camera) | 0.493 | — | 0.678 | — |

**2. Split by changes in near-wall success:**

| Part | Near-wall change | Away change |
|---|---|---|
| Crop, b − a | +0.164 [+0.053, +0.282] | 0.000 |
| Crop, d − c | +0.283 [+0.177, +0.390] | +0.039 |
| Wall check, c − a | −0.026 [−0.085, +0.032] | −0.020 |
| Wall check, d − b | +0.092 [−0.003, +0.188] | +0.020 |
| Camera, e − d | +0.128 [+0.013, +0.244] | **+0.118 [+0.007, +0.248]** |

- **The parts overlap and cannot be separated cleanly.**
  - The crop's gain is larger with the wall check (+0.283) than without it (+0.164).
  - The wall check helps only with the centred crop (+0.092; its interval just touches 0) and not with the pilot's crop (−0.026).
- **The camera's gain is not specific to walls.** It raises near-wall and away success by about the same amount.
- **Share of a's near-wall drop (0.329) recovered**, by near-wall gain only:
  - b: 50%
  - c: −8%
  - d: 78%
  - e: 117%
- **Gap left against a's away success (0.592):**
  - d: +0.072 [−0.072, +0.221]
  - e: −0.056 [−0.192, +0.083]
  - hand-placed: +0.099 [−0.065, +0.272]
- **Remainder after all fixes.** Under e, near-wall minus away is −0.082 [−0.224, +0.076]: what remains can't be told from zero. That remainder includes any wrist or gripper contact with the walls. The gap version of the split is in `analysis.json` as a secondary table.

**3. First attempts (100 scenes, 2 noise repeats each):**

| Setup | Success | Change vs a |
|---|---|---|
| a | 0.725 | — |
| d | 0.765 | +0.040 [−0.054, +0.134] |
| e | 0.780 | +0.055 [−0.051, +0.172] |

No first-attempt loss from objects looking smaller under the raised camera can be detected. A gain can't be told from zero either.

**4. Setup for step 3 (rule fixed in advance): e.** Expected successes per item over attempts 1 and 2:

| Setup | Score |
|---|---|
| a | 0.849 |
| d | 0.920 |
| e | 0.967 |

**5. Objects outside the picture** (camera 0.40 m; collision-mesh vertices projected; `crop_flaw.json`):
- **Near-wall states (152):**
  - 129 have the object's centre beyond the 224 crop's edge (±106 mm at the floor).
  - **145 have part of the object outside the full 300 × 300 picture**; on average about 21% of the object's vertices fall outside.
- **Away states (227):** 17 have part of the object outside the picture.
- **This affects GG-CNN2 too.** In the pilot, its near-wall retry success was 0.31 per try, against 0.53 away. GR-ConvNet's was 0.23 for states whose centre is beyond the crop, against 0.40 for the 23 near-wall states inside it.
- **Initial placements:** no centre is beyond the crop; the largest centre offset is 80 mm. In 18 of 480 scenes, part of the object reaches past the crop's edge.

**6. Items per 8 h shift.** Same model as before, with the pilot's durations and power. No compute time from this run is used.
- **Assumptions [A]:** attempt 3 reuses each setup's attempt-2 rates; the near-wall share is the pilot's 0.401.
- **Pilot setup a:** 576 items (light robot) and 784 (industrial). Abandonment is 15.0%, so the cap is 16.0%.

**What the fixes alone gain:**

| Fix | Light | Industrial | Abandoned (cap 16.0%) |
|---|---|---|---|
| e on retries only | **+6.5% [+3.0, +11.6]** | **+6.0% [+2.8, +10.7]** | 10.7% |
| d on retries only | +3.4% [+0.7, +7.1] | +3.1% [+0.6, +6.5] | 12.5% |
| e everywhere | +9.5% [−3.6, +24.3] | +10.0% [−2.5, +24.1] | 14.0% |
| d everywhere | +6.9% [−4.3, +18.0] | +7.0% [−3.6, +17.7] | 13.0% |

All of these meet the cap.

**Room for a better grasp** (hand-placed reference):

| Hand-placed grasp used on | vs a, light | vs a, industrial | vs e, light | vs e, industrial |
|---|---|---|---|---|
| First attempt only | +19.8% [+6.5, +35.9] | +19.5% | **+11.5% [+2.7, +21.6]** | +10.4% [+2.2, +19.6] |
| Retries only | +4.1% [+1.2, +8.1] | +3.8% | −1.1% [−2.9, +0.1] | −1.0% |
| Near-wall retries only | +2.8% [+0.9, +5.3] | +2.5% | −0.7% [−1.6, −0.1] | −0.7% |
| Every attempt | +21.2% [+8.2, +36.8] | +20.7% | +10.7% [+1.4, +20.9] | +9.7% [+1.2, +19.1] |

- **Against setup e, the room is on the first attempt.** On retries, e already matches or beats the hand-placed grasp.

**Heads-ups:**
1. **The pilot results apply to its own setup.** Every pilot number for GR-ConvNet's retries and masks comes from the central-crop, 0.40 m setup. That includes the retry, switch and mask results, offloading's assumed retry rates, the q5 rule and the q6 wall curve. With setup e, the near-wall drop is gone within the noise. A dated correction to the pilot report will be written at the end, keeping the frozen numbers.
2. **The camera fix is not specific to walls**, and its first-attempt effect can't be told from zero. It was chosen for step 3 by the rule fixed in advance.
3. **The wall check found no feasible grasp in 5% of d and e trials**, so those trials used the fallback grasp.

**Running now:**
- the step-3 candidate test with setup e: 2,000 trials, about 1.5–2 h
- then the confirmation: up to 800 trials

**Decisions needed now:** none. The next decision is step 3's go or no-go.

---

## 2026-12-24 18:35 IST. Status: running (fix stage finished)

**Latest commit before this entry:** `c3bb81a` (this entry is committed on top of it).

**Fix stage finished at 18:30 IST.**
- **Size:** 1,693 rows: 304 state replays plus the trials of setups b, c and d. 1,270 of them were run after the resume.
- **Checks:**
  - 0 errors and 0 replay mismatches.
  - Determinism: (a) was re-run on 20 states and gave the same outcome as the pilot in **20 of 20**.
- **Raw data:** `results/q8-crop-wall/fix_trials.jsonl`
- **The setup-(e) check passed.**
  - At 0.495 m, no robot body is visible inside the bin.
  - Objects cover about 2,000–2,200 pixels.
  - Raised-camera grasps land 6–13 mm from the object centre on the checked states.

**Fix-stage point estimates** (exploratory; pilot seeds; the 95% intervals come from the full analysis after the first-attempt stage):

Success on the 152 near-wall states and the 152 away states:

| Setup | Near-wall | Paired change vs a, near | Away | Paired change vs a, away |
|---|---|---|---|---|
| a, pilot (central crop) | 0.263 | — | 0.592 | — |
| b, crop centred on the object | 0.428 | **+0.164** | 0.592 | 0.000 |
| c, central crop + wall check | 0.237 | −0.026 | 0.572 | −0.020 |
| d, b + c | **0.520** | **+0.257** | 0.612 | +0.020 |
| hand-placed grasp (reference; no camera) | 0.493 | — | 0.678 | — |

- **Share of a's original drop recovered.** The drop is 0.592 − 0.263 = 0.329.
  - b: 50%
  - c: about −8%
  - d: 78%
- **The wall check needs the centred crop.**
  - With the pilot's central crop, the wall check alone does not help near the walls (c − a = −0.026).
  - With the centred crop it adds +0.092 (d − b).
  - Reading: it can only steer grasps the network can see.
- **Setup c on away states.** The early hint that it lowers away success (0.51 at 43 trials) has not held up: the point estimate is −0.020. Whether this is distinguishable from 0 awaits the interval.
- **d against the hand-placed grasp.** d's near-wall point estimate (0.520) is at the hand-placed grasp's level (0.493). Away from the walls the hand-placed grasp is still higher (0.678 against 0.612).
- **These are interim.** The camera part (e − d), the first-attempt cost of each setup and every interval are still to come.

**Running now:** setup e on the same states (about 760 rows), then first attempts with d and e (400 trials), the analysis, the step-3 candidates and the step-3 confirmation.

**Literature review delivered:** `reports/Edge offloading and grasp recovery.md`. Six strands; notes in `research_notes/Edge offloading and grasp recovery/`.
- **Coverage:** 136 citations, each with its access label, and about 117 web searches, including 25 pre-2015 checks.
- **Rules applied:**
  - Gaps are stated as "not found in these searches", and none rests on a preprint alone.
  - No new directions are proposed.
  - No speed or energy figure from this run is used.
- **Corrections it surfaced, now applied:**
  - Danielczuk et al. (CASE 2018): the "24%" is an absolute gain of 0.24 in grasp confidence, not a 24% rise in success. Corrected in `lit_table.md`, `search_log.md` and `wall_effect_result.md`.
  - Raising the camera from 0.40 m to 0.495 m makes objects about 20% (floor) to 22% (object top) smaller in pixels. My first estimate, 16%, was wrong; it appeared in no committed document.

**Heads-ups:**
1. **Analysis main measure changed by the owner (18:21 IST).** It is now the paired change in near-wall success, always reported beside the paired change on away states. The near-minus-away gap is secondary. The interim counts seen before the change are listed in `crop_wall_checks_plan.md`.
2. **"116 of 147" withdrawn.** It compared any success in 24 network tries with 1 hand-placed try. Replaced by per-try rates: 0.30 per try where the hand-placed grasp failed; 0.612 against 0.34–0.50 overall.
3. **Untested analysis code.** The two analysis scripts have not yet been run, to keep one CPU job at a time. If either fails, the chain stops before step 3, and I restart from that point.

**Decisions needed now:** none. The next decision is step 3's go or no-go.

---

## 2026-12-24 17:56 IST. Status: running

**Latest commit before this entry:** `778763d` (this entry is committed on top of it).

**What is running:** the exploratory crop, camera and wall checks, on pilot seeds only.
- **Plan and dated changes:** `docs/phase2/crop_wall_checks_plan.md`
- **Raw data:** `results/q8-crop-wall/*.jsonl`
- **Stage logs:** `results/q8-crop-wall/run_all.log` and `confirm.log`
- **Stage order:**

| # | Stage | Size |
|---|---|---|
| 1 | Fix stage: setups b, c, d on 152 near-wall and 152 away post-failure states | 1,692 rows including replays |
| 2 | A check of setup e | — |
| 3 | Setup e on the same states | about 760 trials |
| 4 | First attempts with d and e on 100 scenes | 400 trials |
| 5 | Crop and view geometry (`q8a`), then analysis (`q8b`), which picks the step-3 setup by the rule in the plan | — |
| 6 | Step-3 candidates | 2,000 trials |
| 7 | Step-3 confirmation under the owner's replaced go/no-go rule | ≤ 800 trials |
| 8 | Analysis | — |

**Progress:** the fix stage is at 591 of about 1,692 rows, with 0 errors and 0 replay mismatches. All other stages are queued.

**Main findings so far** (exploratory):

**1. Crop flaw: confirmed.**
- **The code:** in `scripts/q3_pilot_tree.py`, GR-ConvNet sees only the central 224 × 224 crop (pixels 38–261). The camera sits at 0.40 m, so this reaches about ±106 mm at the floor and about ±100 mm at a typical object's top.
- **The raw trials:** GR-ConvNet's grasps never go beyond 106 mm from the bin centre on either axis, and its pixel rows and columns span exactly 38–261. GG-CNN2 uses the full frame and reaches 124 mm.

**2. Camera limit.**
- The full 300 × 300 frame covers only about ±142 mm at the floor and about ±135 mm at a typical object's top. The walls are at ±150 mm.
- No network ever sees a wall, and part of an object lying against a wall can be outside the picture. This affects GG-CNN2 too.

**3. Wall check.** An exact collision test of the arm, wrist and gripper against the walls, in a separate kinematic copy.
- Grasps it would reject still succeed 26% of the time near a wall when run anyway. Grasps it allows succeed 53% of the time (fix-stage rows so far).

**4. Setup e camera height: 0.495 m.** At that height the frame covers the inner bin plus 10 mm (±160 mm) at the median object top (z = 55.4 mm).

The full numbers (the split of the near-wall drop, first-attempt loss, step 3, go/no-go) come when the stages finish. Interim counts are not results.

**Heads-ups**

**1. Run time.**
- Each trial briefly pushes the CPU past 75 °C.
- With the pilot's 15 s temperature poll, the run averaged about 8.5 s per trial. The owner then approved running past the 4 h limit ("Run all, ~8.5 h").
- Since about 17:40 IST, the temperature is polled every 1 s (same 75/70 °C rule), and the run makes about 20 rows per minute.

**2. Pacing changed by the owner.**
- **New rule:** pause only while on battery below 50%, instead of waiting for AC power.
- **What happened:** the run had stopped at 423 rows when the laptop was unplugged.
- **How it continued:** it was resumed from its recorded rows. No trial was repeated, and no duplicates were found.

**3. The battery will reach 50% at about 19:30 IST.** It is at 69% and discharging at about 0.2% per minute. The run will then pause until the charger is connected or the charge is back to 50% or more.

**4. The go/no-go rule was replaced by the owner at 17:53 IST** (`778763d`), before any step-3 trial was run or seen.
- **Why:** "any of 10 candidates good" is high by luck alone.
- **New rule:** confirm the picker's choice against the top-ranked grasp on 4 new runs per scene.

**5. The wall pre-registration is on hold** (`docs/phase2/wall_preregistration.md`).

**Decisions needed now:** none. Plug in the charger before about 19:30 IST if the run should not pause.
