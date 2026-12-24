# Offline scorer screen (DEVELOPMENT; no new trials)

> **Changes, 2026-12-24 ~21:20 IST (owner), recorded before any scorer result existed or was seen.** These replace the "Go rule" and "Measures" sections below wherever they differ.
>
> **What had happened before this change:**
> - The patches were rendered: 100 of 100 scenes reproduced, 1,000 candidates.
> - Two dry runs printed only shapes and time.
> - **Training was started twice and stopped twice, before it reached the evaluation step.**
>   - 21:12 IST: stopped because the CPU was at 83 °C and the script did not pace. A pause between epochs was then added (75/70 °C rule). It does not change the computation.
>   - 21:16 IST: stopped for this change.
> - Neither run wrote a result file or printed anything except the PyBullet version line. **No scorer result has been seen.**
>
> **1. A screen, not a test.** Part A only decides whether the scorer gets an arm in the final experiment. It supports no claim that learning works or does not work.
>
> **2. Less noise from existing data.**
> - **The top-ranked grasp** is scored on all 6 of its runs: the 2 first runs and the 4 confirmation runs.
> - **Any other candidate** is scored on its 2 first runs only, because the picker's extra runs were chosen by result.
> - **If the scorer picks the top-ranked grasp,** that scene's difference is exactly 0.
> - **Training uses first runs only.**
>
> **3. Decision.**
> - **Go** if the mean gain over the 5 splits, at 100% training, is at least 3 points. Otherwise **no-go**.
> - The interval (objects, then scenes) is reported but not used for the decision.
> - There is no "inconclusive" option and no second attempt.
>
> **4. Error chances**, from the run noise in these data (`noise_chances` in the script, fixed now):
> - **Two chances are reported:** that a scorer with no real gain passes, and that a scorer with a true 5-point gain fails.
> - **They depend on k,** the number of scenes (out of 100) where the scorer picks something other than the top-ranked grasp. They are given for k = 10, 20, 30, 50, 75 and 100, and at the observed k.
> - **Method:**
>   - Each scene's true top-ranked success is its 6-run rate, shrunk to (s + 1) / (n + 2).
>   - **No real gain:** the chosen candidate's true success equals the top-ranked grasp's.
>   - **True 5-point gain:** the uplift is spread over the k scenes, capped at 1, so that it adds 5 points over all 100 scenes.
>   - Each repeat draws 2 runs for the chosen candidate and 6 for the top-ranked grasp. There are 20,000 repeats.
> - **Averaging over the 5 splits reuses the same runs,** so it does not reduce this noise, and the method leaves it out.
>
> **5. If go:** the scorer counts as useful in the final experiment only if all three hold on fresh scenes:
> - the lower 95% bound is above 0
> - the gain is at least 3% items per shift on both robots, after compute is charged
> - abandonment stays within the limit
>
> **6. If no-go,** the report says: "a small screen did not show enough gain to justify a full test". It does not say "learning does not help".

*Original text (settings fixed in `20817f7` at 21:09 IST):*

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

## Result (2026-12-24 ~21:45 IST): NO-GO

**A small screen did not show enough gain to justify a full test.** The scorer gets no arm in the final experiment. Learning stops here and is listed under future work.
- **What the screen is:** it only decides whether the scorer gets an arm. It supports no claim that learning works or does not work.
- **Development label:** this is development on pilot seeds, using the same runs that decided step 3.
- **The run:** once, as fixed above.
  - Code: `scripts/q9_scorer_offline.py`.
  - Output: `results/q9-scorer-offline/scorer_offline.json`, with per-object gains; logs `patches.log` and `train.log`.

**Scoring:**
- **Top-ranked grasp:** scored on its 6 runs.
- **Other candidates:** scored on their 2 first runs.
- **A scene where the scorer picks the top-ranked grasp** counts as 0.
- **Test objects** were never seen in training or validation.

| Training objects | Mean gain over 5 splits (decision) | Per split | Interval over objects, then scenes (reported, not used) | Scorer picks something other than the top-ranked grasp |
|---|---|---|---|---|
| 9 (25%) | −9.1 points | −9.2, −15.7, −7.8, −7.5, −5.3 | [−14.5, −4.0] | 51% of scenes |
| 18 (50%) | −5.2 | −11.7, −3.5, −4.5, +1.0, −7.3 | [−9.9, −1.1] | 42% |
| **36 (100%)** | **−2.1** | +0.2, −6.3, −0.8, −3.8, +0.5 | [−5.2, +0.9] | 33% |

**Decision:** go needed at least +3.0 points at 100%. The result was −2.1, so **no-go**.

**Context, at 100% training:**
- **Success of the chosen grasp:** top-ranked grasp 0.787 (6 runs per scene); the scorer's choice 0.766; a random candidate 0.620.
- **Test loss:** the scorer predicts each candidate's success better than a constant does (0.634 against 0.668). But its choices do worse than GR-ConvNet's own top-ranked grasp.
- **Per object:** the scorer's choice gains on 11 objects, loses on 19 and ties on 18 (it picked the top-ranked grasp every time on those). The range runs from −40 points (EGAD F6) to +27 (EGAD D0).
- **Training curve:** the gain rises with more training objects (−9.1, −5.2, −2.1) and stays below 0 at 36. No extrapolation beyond 36 objects is made.
- **Outside reference (owner):** ridge, random forest and boosted trees gave +0.8, −3.0 and −1.2 points. They were not re-run here.

**Error chances of this screen** (fixed before the run; run noise only; 20,000 repeats). *k* is the number of the 100 scenes where the scorer picks something other than the top-ranked grasp.

| k | A scorer with no real gain passes | A scorer with a true 5-point gain fails |
|---|---|---|
| 10 | 0.1% | 0.8% |
| 20 | 1.4% | 1.5% |
| 30 | 3.8% | 5.5% |
| **33 (observed)** | **4.2%** | **6.9%** |
| 50 | 8.2% | 14.1% |
| 75 | 13.2% | 19.9% |
| 100 | 15.9% | 24.2% |

- **At the observed k,** a scorer with no real gain would pass about 4% of the time, and one with a true 5-point gain would fail about 7% of the time.
- **Limits of these chances:** they cover the run-outcome noise only. They leave out the variation between objects and between splits.
- **For k = 10,** the 5-point case is possible only in draws where 10 scenes have enough room, so that figure is conditional on those draws.

**Time** (laptop, single thread; run times, not figures for the robots):
- re-rendering: 234 s
- training and evaluating the 60 models: 1,193 s, including temperature pauses
