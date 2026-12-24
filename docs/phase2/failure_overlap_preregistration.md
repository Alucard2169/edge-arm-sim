# Pre-registration (draft for approval), main study A: shared failures between grasp methods

**Status: DROPPED** (owner, 2026-12-24). It will not be run. It was first put on hold after the near-wall finding, then dropped when the owner made the near-wall study the final experiment (`wall_preregistration.md`). It is kept as a record, and its question is listed under future work in `thesis_outline.md`. No trial was run for it, and nothing third-party was downloaded.

*Original status line:* DRAFT, 2026-12-24.
- **Freezing:** on approval, the methods, measures, tests and analysis code are frozen and committed, with the hash recorded here, before any trial.
- **Closed work:** Step 4 and C1 are closed. C1 is reported as a negative result in `pilot_report.md`.

**Claim to test.** Grasp methods share failures. So a backup model, tried after another model fails, succeeds less often than its first-attempt accuracy suggests. Two causes are separated:
- **The scene was already hard:** the scenes where the first method fails are the ones that defeat the backup too.
- **The failed attempt changed the scene:** for example, it moved the object.

## 1. What is already known (search log: `search_log.md`, 2026-12-24, 8 queries)

**The principle is known.** Coincident failures limit the value of redundancy:
- in N-version programming (Eckhardt & Lee 1985; Knight & Leveson 1986)
- in ensembles (Tumer & Ghosh; Kuncheva & Whitaker 2003)
- in model cascades (arXiv 2204.06271; arXiv 2307.02764)

**Not found for grasping:**
- a measurement of a backup grasp detector's success from the **post-failure state** left by another detector
- that measurement split into scene difficulty and the effect of the failed attempt
- a test of whether first-attempt overlap predicts the backup's real value

**What this study adds:** a measurement of a known principle in a new domain, not a new principle.

**The pilot's exploratory hint** (pilot report §3.5): from the same post-failure state, switching between GR-ConvNet and GG-CNN2 did 19–21 points worse than predicted from scene difficulty, and the hand-placed grasp 15–17 points worse. Each network after its *own* failure matched (GR-ConvNet) or beat (GG-CNN2) its prediction.
- **Correction (2026-12-24, post hoc):** GR-ConvNet's match is an average of −16 points where the failure left the object within 50 mm of a wall and +21 points elsewhere (`wall_effect_result.md` §3).
- **The switching shortfall** is also concentrated near the walls: −38 points near, against −8 away, measured against the scene's own first attempt.

## 2. Methods (all with weights already on disk; nothing downloaded)

| # | Method | Input | Training data | Weights on disk | In our code | Closely related to |
|---|---|---|---|---|---|---|
| M1 | GR-ConvNet (ch32) | depth | Jacquard | `ext/robotic-grasping/trained-models/jacquard-d-grconvnet3-drop0-ch32/epoch_50_iou_0.94` (pilot's H) | yes (`sim/grasp_nets.py`) | M2 (same network and data) |
| M2 | GR-ConvNet (ch32) | RGB-D | Jacquard | `…/jacquard-rgbd-grconvnet3-drop0-ch32/epoch_48_iou_0.93` | yes (4 input channels) | M1 |
| M3 | GR-ConvNet (ch32) | RGB-D | Cornell | `…/cornell-randsplit-rgbd-grconvnet3-drop1-ch32/epoch_19_iou_0.98` | yes | M2 (same input); M1, M2 (same network) |
| M4 | GG-CNN2 | depth | Cornell | `ext/ggcnn_weights/ggcnn2_weights_cornell/epoch_50_cornell_statedict.pt` (pilot's L) | yes | M5 (same authors, data and output form) |
| M5 | GG-CNN | depth | Cornell | `ext/ggcnn_weights/ggcnn_weights_cornell/ggcnn_epoch_23_cornell_statedict.pt` | **no**: about 30 lines to copy into `sim/grasp_nets.py` from `ext/ggcnn/models/ggcnn.py`, already on disk (BSD-3); needs your approval | M4 |
| M6 | Geometric (no learning) | depth | none | none | **no**: about 60 lines to write | none |

- **Depth-only learned methods:** only M1, M4 and M5. Only one depth-only GR-ConvNet is on disk.
- **RGB-D methods (M2, M3):** they need the simulator's RGB image. The EGAD shapes are untextured, so RGB carries little information there; the YCB objects are textured. Their results are reported separately for EGAD and YCB.
- **Left out as near-duplicates:** the Cornell ch16 checkpoint (M3 at half width) and O (M1 on JPEG-20 depth). O is used only in study B.
- **M6, fixed now:**
  - **Segment:** pixels more than 5 mm above the bin floor; take the largest connected region.
  - **Centre:** its centroid.
  - **Angle:** the direction, in 10° steps over 0–180°, along which the region is narrowest, i.e. its minimum-width projection.
  - **Width:** that projected width + 1 cm, clipped to the 6 cm gripper.
  - **Height:** the median top-surface depth within 1 cm of the centre, minus 1.5 cm.
  - Depth noise is the only randomness.
- **Same treatment for every method:** the same crop, camera and execution as the pilot. Masking is not used.

## 3. Design

**Objects and placements.**
- **Objects:** the 48 pilot objects, hash-checked. The EGAD training set was unreachable on 2026-12-24 (15:27 IST); if it becomes reachable before the freeze, a second set is added (rule in `confirm_preregistration.md` §4).
- **Placements:** new seeds **2140–2155**, 16 per object, so **768 scenes**. No selection is needed, so all scenes are used for estimation.

**Trial tree, per scene.** Fork restore as in the pilot.
- **Attempt 1:** every method M1–M6 on the initial scene, with R0 = 4 depth-noise seeds (shared across methods, as in the pilot).
- **Attempt 2:** from the post-failure state of each method's first failing seed, every method M1–M6, with R1 = 2 seeds.
- **Recorded for every failure:** the object's movement (mm and degrees) and the failure type.

**Run.** One process, single-threaded, nice 19, the 75/70 °C pause, AC power. The run is blinded as in the pilot: the progress log shows scenes and errors only.

**Before the run** (development seeds 1700–1799 only, which are excluded from results):
- an inference check for each method on 20 scenes, for crop, scale and output form
- no method is dropped on its outcomes

## 4. Measures

For an ordered pair (i, j), i.e. method j used after method i failed:

| Measure | Definition |
|---|---|
| **p_j** | j's first-attempt success: the mean over scenes |
| **pred_j\|i** | j's first-attempt success on the same scenes, weighted by i's estimated failure probability per scene. For i = j, the unbiased within-method prediction of the pilot plan §6 |
| **r_j\|i** | j's success from i's post-failure state, failure-weighted as in the pilot plan §6 |

| Quantity | Formula | Meaning |
|---|---|---|
| **Main measure** | **Δ_j\|i = r_j\|i − pred_j\|i** | Success after another method's failure, minus that method's expected success on the same scenes. This is the effect of the failed attempt itself |
| **Total gap** | r_j\|i − p_j | How much less the backup helps than its first-attempt accuracy suggests |
| **Decomposition** | (pred_j\|i − p_j) **[scene already hard]** + Δ_j\|i **[failed attempt changed the scene]** | Each with a 95% interval |

- **Movement split:** Δ_j|i for failures that moved the object more than 20 mm against less than 5 mm (the pilot's bins). It is only estimated where there are at least 30 failure states.
- **Does first-attempt overlap alone predict a backup's value?** For each primary i, rank the backups j by pred_j|i, which uses first-attempt data only, and by r_j|i, their real value. The study reports, with intervals:
  - the mean of (r − pred) over pairs
  - the slope of r on pred over the 30 cross pairs
  - Kendall τ between the two rankings for each primary
  - whether the best backup under each ranking is the same
- **Shift-level value:** the items-per-shift effect of each backup (light robot, shift model of `scripts/q4_headroom.py`, link up, 8 h) computed with r_j|i, against computing it with pred_j|i.

## 5. Tests, predictions and corrections

All intervals use the two-stage cond bootstrap over objects and then placements, B = 10,000.

| Test | Hypothesis | Test and correction | Prediction (pilot-based) |
|---|---|---|---|
| **S1 (primary)** | Over the 30 ordered cross pairs (i ≠ j), the mean Δ_j\|i < 0: the failed attempt makes the scene harder for other methods | One-sided 95% upper bound below 0 | −0.15 (range −0.25 to −0.05) |
| **S2** | Total gap r_j\|i − p_j < 0 for each cross pair: a backup helps less than its first-attempt accuracy suggests | Holm over 30 pairs, one-sided α = 0.05 | Every pair negative, −0.20 to −0.40 |
| **S3** | First-attempt overlap alone mis-predicts the backup's value: \|mean(r − pred)\| > 0.05 | Two one-sided tests against ±0.05; "predicts" if the 90% interval lies inside ±0.05 | It does not predict; the mean is outside ±0.05 |
| **S4** | Closely related pairs (M1–M2, M4–M5) share more failures than unrelated pairs: (pred_j\|i − p_j) lower | Difference with 95% interval | Related pairs more negative by 0.05–0.15 |
| Descriptive | Same-method Δ_i\|i for each method; movement split; Kendall τ; shift-level value | 95% intervals, no test | M1 ≈ 0; M4 > 0 (pilot +0.12) |

## 6. Sample size, power and run time

**Precision.**
- **Per pair:** the pilot's switching effect had a 95% half-width of about 0.13 (166–213 states, 4 seeds), so SE ≈ 0.065. With 768 scenes (1.6×) and R1 = 2, the expected SE per pair is about 0.06.
- **Pooled over 30 pairs:** SE about 0.02–0.03; the pairs are correlated.

**Power.**
- **S1:** about 1.0 at Δ = −0.15, and about 0.9 at Δ = −0.05.
- **S2, per pair:** with Holm over 30 pairs (z ≈ 3.2), about 0.9 at a gap of −0.30 and about 0.5 at −0.19.
- **S3:** about 0.9 if the mean gap is −0.15 or beyond.

**Run time.**
- **Trials:** 24 at attempt 1 + about 6 × 0.6 × 12 ≈ 43 at attempt 2, so about 67 per scene and **about 51,000 trials** in all.
- **Time:** about **44 h** at the pilot's paced 3.1 s per trial. CPU inference for six networks adds well under 0.1 s per trial; RGB rendering for M2 and M3 adds about 10–20%. **About 2 days in all.**

## 7. Exploratory or confirmatory

**Exploratory:**
- the pilot's switching, masking and hand-placed findings (pilot report §3.5)
- the prediction ranges in §5
- the method list's "closely related" judgement

**Confirmatory:** S1–S4 on new placements, with these methods, measures and corrections fixed before any trial.

**It would not show:**
- real-robot behaviour
- anything about 6-DoF or large models
- why methods share failures beyond the two causes separated here
