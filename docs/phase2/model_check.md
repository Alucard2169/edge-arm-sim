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

*(added after the runs)*
