# Step 5 (draft for the owner's decision): a small CPU-trainable grasp scorer

**SUPERSEDED, 2026-12-24 ~21:45 IST.**
- **Owner's decision:** step 5 was not approved. An offline screen was run instead.
- **Result: no-go** (`scorer_offline_check.md`): "a small screen did not show enough gain to justify a full test".
- **What follows:** this plan will not be run. Learning is listed under future work. The file is kept as a record.

**Status:** DRAFT, 2026-12-24 ~21:00 IST. Written because step 3 was a go by the owner's rule (`crop_wall_result.md` §4). **Nothing has been run for it, and it is not approved or frozen.** Every size and threshold below is a proposal.

## 1. Question

On first attempts, does a small scorer re-ranking GR-ConvNet's own candidates raise success and items per shift on objects it was not trained on?
- **Baseline:** the best simple fix, setup e, with its top-ranked grasp.
- **Scorer:** learned from local depth patches, trainable on the laptop's CPU.

**What step 3 showed:** on 100 first-attempt scenes, the picker's choice among 10 candidates (chosen on 2 physics runs each) beat the top-ranked grasp by +10.3 points [+4.2, +17.4] on new runs.
- In items per shift: +10.3% (light) and +9.5% (industrial).
- **What it does not show:** that a scorer working from images can capture this. The picker used physics outcomes.
- **How fragile the ≥ 10-point part is:** it passed by one run (`crop_wall_result.md` §4).

**Not in scope** (owner, 17:59 IST): walls, retries, other networks.
- The scorer handles the grasp choice; the fixed wall check handles the walls.
- No claim is made that learning helps near walls.

## 2. Fixed for every method

- **Perception setup e:** camera at 0.495 m, crop centred on the object, GR-ConvNet unchanged.
- **The same wall check for every method**, including the hand-placed reference: exact kinematic test, 3 mm clearance.
- **Candidates:** as in step 3. Ten from e's quality map, on the object and wall-feasible, NMS separation 12 → 8 → 5 px.
- **Perturbations, noise and physics** as in step 3.

## 3. The scorer

**Inputs per candidate:**
- a 64 × 64 depth patch, centred on the candidate and rotated to its grasp angle. Its depth is relative to the candidate's surface depth, so the patch is about 68 mm across at a typical object top
- GR-ConvNet's quality value at the candidate

**Not given to the scorer:**
- wall distance
- the candidate's or the object's position in the bin or the image
- any camera or wall geometry

Outside-bin pixels are set to the floor depth before the network sees them, as in the pilot. A patch therefore holds no wall pixels.

**Model, fixed before any trial:**
- **Network:** 3 convolution layers (16, 32, 32 channels), global average pooling, the quality value appended, then 2 dense layers. About 30,000 parameters.
- **Loss:** binary cross-entropy on each run's outcome.
- **Training:** Adam, learning rate 10⁻³, 30 epochs, fixed seed, single thread.
- **Early stopping:** on one held-out fold of the training objects, never on test objects.
- **Choice:** the candidate with the highest score, ties broken by the network's ranking.

## 4. Objects, folds and seeds

**Objects:** the same 48 (42 EGAD evaluation objects and 6 YCB objects).
- **Folds:** 4 folds of 12 objects, stratified on EGAD's difficulty letter, with the YCB objects spread over the folds. The assignment is drawn with a fixed seed before any trial.
- **Testing:** each test object is scored by a model trained on the other 36. **No object is ever tested by a model that saw it.**

**Placements (new seeds).** The last two digits enter the pilot's noise formula, so they differ from every seed run so far: 2000–2009, 1700–1705, 1800–1809, 3000–3029. They also avoid the on-hold wall study's 2300–2343.
- **Training labels:** seeds **2470–2475**, 6 per object. Ten candidates × 2 runs, as in step 3.
- **Test:** seeds **2480–2483** (option A, 4 per object, 192 scenes) or **2480–2489** (option B, 10 per object, 480 scenes). Never used for training.
- **Optional:** step 3's 2,000 first runs (pilot seeds) can be added as training data only. *Owner decision.*

## 5. Test runs

For each test scene:
- **Top-ranked grasp (e) and the scorer's choice:** 4 runs each, with changes shared by both. If they are the same grasp, one run counts for both.
- **Hand-placed reference:** 1 try per scene; it is deterministic, as in the pilot.
  - It passes through the same wall check.
  - If it is rejected, the scene is flagged and reported both ways.

## 6. Measures and a proposed pass rule

**Primary measure:** the paired change in first-attempt success, scorer minus top-ranked, on the test objects. 95% two-stage bootstrap over objects, then scenes.

**Also reported:**
- each method's success, with the hand-placed reference (descriptive, not paired)
- how often the scorer chooses a grasp other than the top-ranked one
- per-object results
- the share of step 3's room the scorer reaches (descriptive; different scenes)

**Items per 8 h shift, on both robots:**
- **Model:** the scorer on the first attempt; setup e's top-ranked grasp on retries, because retries are not tested with the scorer.
- **Settings:** near-wall share 0.401; the pilot's durations, power and failure mix; abandonment cap of pilot HHH + 1 point (16.0%).
- **Compute** is charged as in §7.

**Proposed pass rule (owner to confirm or change):** the scorer counts as useful only if all three hold:
1. the lower 95% bound of the success change is above 0
2. the gain is at least 3% items per shift on both robots, after compute is charged (the thesis's C1 threshold)
3. abandonment stays within the cap

Otherwise it is reported as a negative result.

## 7. Compute time, energy and training time

**A separate timing run**, after all trials:
- **Conditions:** nothing else on the CPU (no literature agents), single thread, on AC power, temperature rule as usual.
- **Repeats:** 200, reporting the median and 95th percentile of each step:
  - GR-ConvNet on e's crop
  - the crop itself
  - the wall check for up to 150 candidates
  - the scorer on 10 patches

**No time recorded during trials is used**, neither this run's nor earlier ones.

**Conversion to the robots** [A], *owner decision*. *Corrected 2026-12-24 ~21:40 IST: the first version had the two robots' computers swapped.* In `sim/params.py`, the light robot's main computer is an Intel NUC (with an AGX Orin add-on GPU), and the industrial robot's is a Jetson Xavier NX.
- **Light robot (NUC CPU):** × 1 is proposed for CPU work.
- **Industrial robot (Xavier NX CPU):** × 5, the pilot's own factor for GR-ConvNet on the Xavier NX against a desktop (`lat_heavy_s`).
- The time is charged at each robot's compute power from `sim/params.py`.

**The wall check and the crop** are charged to every method alike. For the items-per-shift figures, this replaces step 2's assumption that the fixes take the pilot's perception time.

**Training time** for the 4 fold models: wall-clock, single thread, reported. So is the total run time.

## 8. Size and run time (estimates)

**Time per trial,** from this run: about 2.0 s (step-3 candidates) and 2.8 s (confirmation, which includes rebuilding the candidates).

| Stage | Option A | Option B |
|---|---|---|
| Training labels (48 × 6 × 10 × 2) | 5,760 trials, ~3.2 h | 5,760 trials, ~3.2 h |
| Test, top-ranked and scorer (≤ 4 runs × 2) | ≤ 1,536 trials, ~1.2 h | ≤ 3,840 trials, ~3.0 h |
| Test, hand-placed | 192 trials | 480 trials |
| Training, 4 fold models | to be measured; expected minutes per model | same |
| Timing run | ~15 min | ~15 min |
| **Total** | **≤ 7,500 trials, ~5 h** | **≤ 10,100 trials, ~7 h** |

**Precision,** assuming the scorer's per-scene results vary like the picker's in step 3:
- Step 3's gap interval was about ±6.6 points with 100 scenes.
- **Option A (192 scenes):** about ±4.8 points.
- **Option B (480 scenes):** about ±3.0 points.

**Detectable gain:** about 1 point of first-attempt success is about 1% items per shift. In step 3, +10.25 points gave +10.3% (light) and +9.5% (industrial).
- **Option A** can detect a gain of about 5 points.
- **Option B** can detect about 3 points, the size of the 3% threshold.

## 9. Order of work

0. **Owner approves.** Also decided then: options, seeds, pass rule, and whether this becomes the final experiment.
1. **Write the scorer and training code.** Check that it runs on step 3's existing first runs (pilot seeds), as development only. No result is reported from this check.
2. **Freeze** the trial, training and analysis code. Record the commit here before any trial on the new seeds.
3. Training-label trials.
4. Train the 4 fold models.
5. Test trials.
6. Timing run.
7. **Analysis, once.**

## 10. What it will not claim

- Anything about walls, retries, other networks, other cameras or bins, or a real robot.
- That the scorer is better than the hand-placed grasp. The hand-placed grasp is a reference, not a strict upper limit.
