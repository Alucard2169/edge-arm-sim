# Offline scorer check (DEVELOPMENT; no new trials)

**Status:** settings fixed 2026-12-24 ~21:15 IST, before any patch was rendered or any model trained. This file is committed and pushed before the run, and the settings below are not changed after it.
- **Owner's instruction (2026-12-24):** step 5 is not approved. Use only the 2,000 step-3 first runs. Label everything development. Fix the network and settings before looking at results, and do no tuning afterwards.
- **Data:** `results/q8-crop-wall/cand_trials.jsonl`: 100 scenes on pilot seeds, 10 candidates per scene, 2 runs each.
  - These runs also decided step 3's go. So this check is **development**, not evidence for any claim.
- **No grasp is executed.** The scenes are rebuilt and rendered from the recorded seeds only, to get the depth patches.
- **Code:** `scripts/q9_scorer_offline.py`. **Output:** `results/q9-scorer-offline/`.

## Go rule (owner; not to be changed afterwards)

**Go only if the mean gain is at least 3 points.** Otherwise learning stops and goes under future work.
- **The gain:** the success of the scorer's chosen candidate minus the top-ranked grasp's.
- **"Mean gain":** the mean over the 5 splits, training on 100% of the training objects.

## Patches (re-rendered)

**Re-rendering:** for each scene, the step-3 code path rebuilds the world (`PilotWorld`, recorded object and placement seed) and renders the raised-camera depth with the recorded noise seed. It then rebuilds the 10 candidates with `Perceiver.candidates(..., "e")`.
- **Check:** each rebuilt candidate's pixel must match the recorded row and column. A scene that does not match is reported and left out.

**Patch per candidate:**
- **Source:** the 224 × 224 depth crop GR-ConvNet saw (setup e), padded with the floor depth.
- **Sampling:** 64 × 64 px, bilinear, centred on the candidate pixel and rotated so that the grasp axis lies along the patch's first axis. About 68 mm across at a typical object top.
- **Values:** depth minus the depth at the candidate pixel (m), clipped to ±0.05 m and multiplied by 20, so they run from −1 to 1.

**Other input:** GR-ConvNet's quality at the candidate, standardised with the training objects' mean and SD.

**Not used:** wall distance, any position (pixel, image or bin), width, height, the camera or the wall geometry. Outside-bin pixels were already set to the floor depth, so a patch holds no wall pixels.

**Labels:** the candidate's successes out of its 2 first runs, as a soft target (0, 0.5 or 1).

## Network and training (fixed)

**Network:**

| Layer | Setting |
|---|---|
| Convolution 1 | 1 → 16 channels, 5 × 5, stride 2, padding 2, ReLU |
| Convolution 2 | 16 → 32, 5 × 5, stride 2, padding 2, ReLU |
| Convolution 3 | 32 → 32, 3 × 3, stride 2, padding 1, ReLU |
| Then | global average pooling, the quality value appended, dense 33 → 32 with ReLU, dense 32 → 1 (logit) |

- **Size:** 23,617 parameters. The step-5 draft's "about 30,000" was an estimate.

**Training:**
- **Loss:** binary cross-entropy with the soft target.
- **Optimiser:** Adam, learning rate 10⁻³, batch 64, 30 epochs, no weight decay, no augmentation.
- **Threads:** single thread (`torch.set_num_threads(1)`).
- **Seed:** a fixed seed per split, fold and training fraction.

**Early stopping:**
- **Validation objects:** 25% of that model's training objects (rounded, at least 2) are held out.
- **Choice of weights:** those of the epoch with the lowest validation loss.
- **Test objects** are never used.

**Choice:** the candidate with the highest score, ties broken by the network's ranking.

## Splits and training fractions

**Splits:** 5 random splits (seeds 0–4) of the 48 objects into 4 folds of 12.
- **Stratification:** by group (EGAD letter A–G; the 6 YCB objects as one group). Each group is shuffled with the split's seed, and the groups are dealt in turn over the folds.
- **Testing:** each fold is the test fold once, with a model trained on the other 36 objects. **Test objects are never seen in training or validation.**

**Training fractions:** 25%, 50% and 100% of the 36 training objects, that is 9, 18 and 36 objects. The subsets are nested and drawn with a fixed seed per split and fold.

Models: 5 splits × 4 folds × 3 fractions = **60**.

## Measures (fixed)

**Per test scene:**
- **Gain:** the chosen candidate's mean first-run success minus the top-ranked candidate's (candidate 0).
- **Why the first runs can be used:** the scorer never saw these outcomes, because the object is a test object. So there is no luck effect from choosing on them.

**Reported for each training fraction:**
1. **The mean gain over the 5 splits**, plus each split's own mean.
2. **An interval over objects.** Each scene's gain is averaged over the 5 splits, then a two-stage bootstrap is run over objects and then scenes within objects (B = 2,000, seed 7).
3. **Context:**
   - the top-ranked grasp's success
   - the scorer's success
   - the random-choice reference
   - the share of scenes where the scorer picks a candidate other than the top-ranked one
4. **Diagnostics,** not used for the decision:
   - test loss for the scorer, against a constant predictor (the training mean)
   - per-object gains, averaged over the splits
5. **Time:** wall-clock time for re-rendering and for training, single thread. These are run times, not figures for the robot.

**Outside reference** (owner): in an outside check, ridge, random forest and boosted trees on width, quality, height and position gave +0.8, −3.0 and −1.2 points. Not re-run here.
