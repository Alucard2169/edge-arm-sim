# Shift-model check (added after the final experiment was frozen)

**Status:** ADDED AFTER FREEZING. The final experiment was frozen in `c2c621f`. The owner asked for this check on 2026-12-25; the request arrived at about 08:08 IST.
- No new trials.
- The frozen scripts and the main analysis are unchanged. This check only imports them.
- Script: `scripts/q10c_model_check.py`. Outputs: `results/q10-model-check/`.

**Had any final result been seen when the request arrived? No.**
- The run had already finished: main trials at 06:49 IST, timing at 06:55, analysis at 06:59.
- `trials.jsonl`, `timing.json`, `analysis.json` and `analysis.log` were on disk, but none had been opened.
- Only `progress.log` and `chain.log` had been read. They hold scene and error counts (2,160 scenes, 8,640 items, 0 error items), elapsed time and stage markers, but no outcomes.
- This file and the script were committed and pushed before any final result was opened.

**Why this check:** a side agent raised a heads-up. The final experiment's items per shift come from a new, simpler shift model (`q10b_final_analysis.py`), not from the pilot's frozen one. The draft the owner approved (`85295e4`) had said the pilot's model would be reused. The new model's only check so far is against its own Monte Carlo, which tests the code, not agreement with the pilot.

## What the owner asked for (2026-12-25)

1. **Reproduce the frozen pilot results with the new shift model.**
   - Inputs: the pilot's exact evaluation half, its scene-level retry chains, its durations and no extra CPU time.
   - Compare items, abandonment and gains for H-H-H, L-L-L and the pilot's chosen offloading policy, on both robots.
   - **Agreement means items within 3% and gains within 2 percentage points.** These limits are not changed afterwards.
   - An outside check matched offloading (+16.0% against the frozen +16.9% on the light robot) but could not match L-L-L (frozen −4.0% against H-H-H). Find out why.
2. **Whatever step 1 shows, also run the final data through the pilot's frozen shift simulator,** with its 30 s GPU timer and signal map, for a, e, O and L. Report these gains beside the main ones as a sensitivity check, and say that pre-wake exists only in the new model.
3. **The frozen analysis remains the main result.** If the two models disagree on whether a test passes, the summary says so and that result is not claimed as robust.
4. **Correct the pre-registration's description** with a dated note: the shift model is a new, simpler version, not the pilot's, with the differences listed. Done in `final_preregistration.md`.

Abandonment has no agreement limit; it is reported only.

## How the check is done

These choices were fixed before any final result was opened.

### Part A: the new model on the pilot's evaluation half

- **Pilot data:** the frozen evaluation-half tree (placements 2005–2009), built exactly as `q3_pilot_shift.main` builds it: durations from all pilot rows, and the O penalty measured on the evaluation half.
- **Frozen values:** items and abandonment come from `results/q3-analysis-9f8628b/report.json`.
  - L-L-L on the industrial robot is not in the frozen report. It is computed now with the frozen simulator on the same evaluation shift seeds (1000–1029) and labelled as such.
  - Every policy is also recomputed with the frozen simulator, to confirm that the frozen numbers are reproduced exactly.
- **New-model inputs:**
  - **Retry chains:** each chain becomes attempt-1/2/3 rates pooled over scenes. Each scene is weighted by its chance of reaching that attempt on that chain, using the pilot's own node lookup (`sim.scene_tree.node_rows`). For a fixed sequence this pooling is exact.
  - **Durations:** the pilot's. **CPU time:** none. **Frame:** the pilot's 400 kbit at 10 Mbps.
  - **Link:** availability 0.991, mean outage 5 s.
  - **GPU modes:** as in `q10b`. H-H-H keeps the GPU awake, L-L-L keeps it asleep, and O wakes it on demand when the link is down.
- **O|H-Hm20 in the new model:**
  - Link up: O's chain. That is O's first attempt, then GR-ConvNet's node after failure with the 20 mm mask, minus the pilot's penalty.
  - Link down: H, then Hm20, on the robot.
  - The item stops after two attempts.
- **Variants:** each moves one piece at a time, to explain any gap and the outside check's L-L-L.
  - link-up share set to the pilot's map share
  - plain scene average per node (chains ignored)
  - independent retries
  - GPU awake for L-L-L and O
  - GPU on demand for H-H-H
  - no battery limit
  - whole pilot instead of the evaluation half
  - selection half instead
  - whole pilot combined with each retry simplification

### Part B: the final trials through the pilot's frozen simulator

- **Simulator:** `sim.scene_tree.simulate_tree` with the frozen scenario `q3_pilot_shift.scenario(robot)`. That scenario has:
  - the signal map along the route
  - a 1 s upload timeout, falling back to GG-CNN2 on the robot
  - the 30 s GPU idle timer
  - no CPU-time term
- **Shift seeds:** the pilot's evaluation seeds, 1000–1029.
- **Policies:** a = H-H-H with a's chain; e = H-H-H with e's chain; L = L-L-L; O = O's chain when the link is up and e when it is down, as in the main analysis.
- **Retry chains:** each scene keeps its own measured chain. There is one item per arm per scene, so a scene's node is its observed outcome.
  - A node that a scene never reached on that arm takes the arm's pooled rate at that attempt [A].
  - Such nodes are used only by mixed items: O's link-down attempts and upload timeouts.
  - O's attempts 2–3 use O's own measured chain. It is stored in the tree's Hm20 slots and called as `O:Hm20`, so the frozen lookup reaches it unchanged.
  - An upload that misses the timeout falls back to L, the pilot's rule.
- **Intervals, done as in the pilot:**
  - Closed form (scene values, GPU terms from the simulator) after the pilot's 0.5% check on 300 extra shift seeds (5000–5299).
  - Draws are centred on the simulator estimate, with the shift-seed SE added.
  - Bootstrap weights are the same as the main analysis: seed 20261224 conditional, 20261225 objects resampled, B = 50,000.
  - Same Holm family of 3 and the same 3% test rules as the main analysis.
- **Pre-wake** exists only in the new model, so it has no pilot-simulator value.

### Part C: side by side

- The main analysis's tests and gains are shown next to the pilot simulator's.
- A test whose pass/fail or Holm rejection differs between the two models is flagged.

## Results

**Run:** 2026-12-25, 08:18–08:23 IST, after this file and the script were pushed in `91f3bdb`.
- Outputs in `results/q10-model-check/`:
  - Part A: `part_a_pilot_reproduction.json`
  - Part B: `part_b_final_in_pilot_simulator.json`
  - Part C: `part_c_side_by_side.json`
  - log: `run.log`
- **Change after the push (Part A only, pilot data):** before running, three variants were added to the L-L-L question: the selection half alone, and the whole pilot with each retry simplification. They change no rule and no agreement figure.

**In short:**
1. **The new model reproduces the frozen pilot results** on both robots, within the owner's limits.
   - Items are within 0.8%; the limit is 3%.
   - Gains are within 1.0 point; the limit is 2 points.
2. **Run through the pilot's frozen simulator, the final data give the same pass/fail for all three tests,** and gains within 1.2 points of the main analysis.
3. **No test changes between the two models.**

### Part A: the new model on the pilot's evaluation half

The frozen simulator, rerun now, reproduces every frozen number exactly.

| Robot | Policy | Items, new model | Items, frozen | Difference | Abandoned, new / frozen |
|---|---|---|---|---|---|
| Light | H-H-H | 569.1 | 570.4 | −0.2% | 18.3% / 18.0% |
| Light | L-L-L | 543.3 | 547.7 | −0.8% | 22.7% / 22.3% |
| Light | O\|H-Hm20 | 666.6 | 666.7 | −0.0% | 18.0% / 18.1% |
| Industrial | H-H-H | 776.5 | 780.0 | −0.5% | 18.3% / 17.9% |
| Industrial | L-L-L | 658.4 | 660.2* | −0.3% | 22.7% / 22.5%* |
| Industrial | O\|H-Hm20 | 807.6 | 809.4 | −0.2% | 18.0% / 17.9% |

\* Not in the frozen report. Computed now with the frozen simulator on the same evaluation shift seeds.

| Robot | Gain | New model | Frozen | Difference |
|---|---|---|---|---|
| Light | L-L-L vs H-H-H | −4.5% | −4.0% | −0.6 points |
| Light | O vs H-H-H | +17.1% | +16.9% | +0.2 points |
| Light | O vs L-L-L | +22.7% | +21.7% | +1.0 point |
| Industrial | L-L-L vs H-H-H | −15.2% | −15.4% | +0.2 points |
| Industrial | O vs H-H-H | +4.0% | +3.8% | +0.2 points |
| Industrial | O vs L-L-L | +22.6% | +22.6% | +0.0 points |

**Agreement: all 6 item values and all 6 gains are within the limits.**

#### Why the outside check could not match L-L-L

Light robot, new model; the variants move one input at a time.

| Variant | L-L-L vs H-H-H | O vs H-H-H | Abandoned (H-H-H / L-L-L) |
|---|---|---|---|
| **Frozen pilot** | **−4.0%** | **+16.9%** | 18.0% / 22.3% |
| New model, evaluation half, scene-level chains (main) | −4.5% | +17.1% | 18.3% / 22.7% |
| Link-up share set to the pilot's map share | −4.5% | +17.1% | same |
| Chains ignored (plain scene average per node) | +5.3% | +14.9% | 13.4% / 12.4% |
| Independent retries (attempt-1 rates at every attempt) | +5.0% | +15.0% | 13.2% / 12.5% |
| Whole pilot instead of the evaluation half | +2.6% | +19.1% | 18.8% / 21.3% |
| Selection half instead | +10.4% | +21.2% | 19.4% / 20.0% |
| Whole pilot, chains ignored | +7.5% | +14.6% | 12.9% / 13.3% |
| Whole pilot, independent retries | +6.7% | +14.7% | 12.6% / 13.6% |
| GPU awake for L-L-L and O | −15.7% | +3.6% | as main |
| GPU on demand for H-H-H | +2.8% | +26.1% | as main |
| No battery limit (time only) | −15.8% | +3.3% | as main |

**1. The new model is not why the outside check missed L-L-L.** Given the pilot's evaluation-half scene-level chains, it gives −4.5% against the frozen −4.0%.

**2. L-L-L vs H-H-H is the pilot number that depends most on which data are used and how retries enter.**
- With the GPU settings held fixed, it ranges from −4.5% to +10.4% across the data and retry choices above, a 15-point spread.
- O vs H-H-H stays within +14.6% to +21.2% over the same choices.

**3. The halves differ.**
- L-L-L was selected as R on the selection half, where it scores +10.4%. On the evaluation half it scores −4.5% (240 scenes per half: selection plus noise).
- A check on the whole pilot gets about +2.6%.

**4. Retries without the scene-level chains are overstated, and more so for L.**
- Ignoring the chains, or treating retries as independent, cuts abandonment from about 23% to about 12% and moves L-L-L to about +5%.
- O vs H-H-H moves less, because after its first attempt an O item continues on GR-ConvNet's own retry chain. The retry treatment then largely cancels in the ratio.

**5. On the light robot, L-L-L also depends on the GPU assumption.** With the GPU charged as awake, it falls to −15.7%.

**What the outside check did is not known here.**
- Its O figure, +16.0%, lies within the range of the simplified variants (+14.6% to +19.1%).
- Every data or retry variant that differs from the frozen inputs gives a positive L-L-L (+2.6% to +10.4%).
- The most likely cause is therefore that it did not use the pilot's evaluation-half scene-level chains: it used the whole pilot or simplified retries. **This is an inference, not confirmed.**

### Part B: the final data through the pilot's frozen simulator

| Robot | Comparison | **Main analysis (new model)** | Pilot simulator (30 shift seeds) | Pilot closed form |
|---|---|---|---|---|
| Light | e vs a (T1) | **+14.4%**; objects fixed +10.9 to +17.9; objects resampled +6.1 to +23.0 | +15.6%; objects fixed +12.0 to +19.3; objects resampled +7.2 to +24.3 | +14.4% |
| Light | O vs e (T2) | **+13.0%** (+9.7, +16.2) | +12.4% (+9.1, +15.7) | +12.8% |
| Light | O vs L (T2) | **+16.2%** (+8.0, +24.3) | +15.7% (+7.5, +23.8) | +15.9% |
| Light | **O vs e with pre-wake** | **+2.6% (−0.4, +5.5)** | not available: pre-wake exists only in the new model | — |
| Industrial | e vs a (T1) | **+14.3%**; objects fixed +11.0 to +17.6; objects resampled +6.3 to +22.7 | +15.0%; objects fixed +11.6 to +18.4; objects resampled +6.9 to +23.4 | +14.4% |
| Industrial | O vs e (descriptive) | **+0.2%** (−2.4, +2.7) | −0.4% (−3.0, +2.2) | −0.1% |
| Industrial | O vs L (descriptive) | **+17.3%** (+9.3, +25.2) | +16.6% (+8.6, +24.5) | +17.0% |

Intervals are 95%, objects resampled unless marked otherwise.

**Items per shift in the pilot simulator:**

| Robot | a | e | L | O |
|---|---|---|---|---|
| Light | 539 | 624 | 606 | 701 |
| Industrial | 739 | 849 | 725 | 846 |

The main analysis gives 543 / 621 / 604 / 702 (light) and 741 / 847 / 723 / 848 (industrial).

**Abandonment in the pilot simulator:** a 20.5%, e 13.5%, L 19.4%, O 14.1%. The main analysis gives 20.1%, 13.7%, 19.5% and 14.1%.

**Why T1 differs by 1.2 points:**
- The pilot simulator's T1 estimate is 1.2 points above the main analysis on the light robot.
- The pilot's own closed form gives +14.4%, the same as the new model.
- So the gap is the Monte Carlo noise of the pilot's 30-seed simulator estimate (shift-seed SE 0.6 points), not a model difference.

**Pilot-simulator checks:**
- Its closed form matches the simulator within 0.5% on 300 extra shift seeds; the largest gap is 0.22%.
- The 95th-percentile latency is at most 0.13 s.
- The link is up at 99.07% of stations.
- 0.91% of uploads miss the 1 s timeout and fall back to GG-CNN2 on the robot.
- O's link-down attempts wake the GPU (wake share 0.38 of its on-robot attempts; GPU awake 1.1% of the time).
- a and e keep the GPU awake 99.97% of the time under the 30 s timer.

### Part C: do the models agree on the tests?

| Test | Main analysis | Pilot simulator | Same result? |
|---|---|---|---|
| T1-light | passes (Holm lower bound +9.8%) | passes (+10.8%) | yes |
| T1-industrial | passes (+10.2%) | passes (+10.7%) | yes |
| T2-light (O vs e and O vs L) | passes (+9.3% / +6.7%) | passes (+8.6% / +6.2%) | yes |
| O vs e with pre-wake (beside T2-light) | +2.6% (−0.4, +5.5): "offloading's gain depends on the on-robot GPU staying awake" | not available (new model only) | — |

**No test changes pass/fail or Holm rejection between the two models.** The frozen analysis remains the main result.
