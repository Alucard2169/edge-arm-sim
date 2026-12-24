# Near-wall effect after a failed grasp: reproduction and bin-size analysis

**Status:** EXPLORATORY, 2026-12-24. The analysis is post hoc and uses pilot data only. No trial was run.
- **Scripts:**
  - `scripts/q6_wall_effect.py`: reproduction and alternative explanations
  - `scripts/q6b_wall_curve.py`: the two quantities, cancellation and curve
  - `scripts/q6c_wall_figure.py`: figure
- **Outputs:** `results/q6-wall-effect/`, containing `wall_effect.json`, `wall_curve.json` and `items_vs_near_wall_share.png`.
- **Inputs:** the raw pilot rows (`results/q3-pilot/trials/*.jsonl`, clutter excluded), the frozen report's durations and failure mix (`results/q3-analysis-9f8628b/report.json`), and the object meshes. Frozen code and frozen outputs are unchanged.
- **The 50 mm cut-off** was proposed after the data were seen. Every number here is exploratory.

> **Correction, 2026-12-24 ~21:00 IST (post hoc; exploratory checks on pilot seeds, `crop_wall_result.md`).**
>
> **Most of this near-wall drop comes from the pilot's perception setup, not from the wall itself.**
> - **The camera view:** the camera at 0.40 m never sees the walls, and GR-ConvNet sees only the central 224 × 224 crop.
>   - In 129 of the 152 near-wall states, the object's centre is beyond that crop.
>   - In 145, part of the object is outside the full image, which GG-CNN2 uses.
> - **The fixes, on the same 152 states:** with a crop centred on the object, a wall check and the camera at 0.495 m, GR-ConvNet's near-wall success rises from 0.263 to 0.648 (+0.385 [+0.271, +0.496]).
> - **What remains** can't be told from zero: near-wall minus away is −0.082 [−0.224, +0.076].
>
> **The numbers below are kept.** They describe the pilot's setup. Every remedy figure (push, switch, hand-placed, free relocation) uses that setup's rates. With the fixed setup, the hand-placed grasp on near-wall retries gains −0.7% items per shift, not +2.6% / +2.4%.

## 1. Does the finding hold? Yes.

**Method**
- **State:** for each scene and first method (GR-ConvNet H, GG-CNN2 L), we take the post-failure state that attempt 2 started from. That is the `final_pose` of the **first failing seed**, meaning the lowest repeat (pilot plan §4.3, the same choice as the frozen `parent_moved`).
  - Every failing seed saves its end state. A first version of the script assumed only one did, and stopped on an assertion. It was corrected before any result was read.
- **Distance:** from the object's centre to the nearest inner wall of bin A. The inner floor is 0.30 × 0.30 m, centred at (1.5, 0.0) (`sim/scene.py`).
- **Effect** per (state, attempt-2 option): success after the failure minus the first-attempt success of the option's own method on **the same object's other placements** (leave-one-out).
- **Intervals:** two-stage bootstrap, over objects and then states within objects; 5,000 resamples.

**Main result: the owner's figures reproduce.**

| Final position after the failure | States | Objects | Effect (95%) |
|---|---|---|---|
| Within 50 mm of a wall | 152 of 379 | 42 | **−36.1 points (−41.5 to −30.8)** |
| 50 mm or more from every wall | 227 | 47 | −4.3 (−9.6 to +0.4) |

**By kind of option** (near / away):

| Option | Near (95%) | Away (95%) |
|---|---|---|
| Same network, unmasked | −36.0 (−44.0 to −28.1) | −3.1 (−11.7 to +4.6) |
| Same network, masked | −37.2 (−43.7 to −30.7) | −4.5 (−11.5 to +1.8) |
| Other network, unmasked | −38.6 (−47.6 to −29.4) | −1.2 (−8.7 to +6.0) |
| Other network, masked | −35.9 (−43.6 to −27.9) | −5.0 (−11.2 to +0.8) |
| Hand-placed grasp | −31.1 (−44.0 to −18.4) | −6.3 (−14.5 to +1.4) |

**By first method → option** (near / away):

| | H | L | Hm20 | Lm20 | hand-placed |
|---|---|---|---|---|---|
| After H (74 / 92 states) | −44.7 / −5.7 | −35.7 / −1.6 | −42.7 / −4.9 | −34.0 / −5.6 | −31.8 / −5.2 |
| After L (78 / 135 states) | −41.3 / −0.9 | −27.8 / −1.3 | −38.1 / −2.9 | −27.8 / −4.6 | −30.5 / −7.0 |

- Every near-wall interval excludes 0.
- Every away interval includes 0.
- `wall_effect.json` has the intervals.

**By object:**
- 42 objects have both near and away states. In **39** of them, the near states are worse.
- 5 objects never ended near a wall: EGAD C6 and F2, and the YCB clamp, scissors and strawberry.

**Other cut-offs, measured from the centre**

| Cut-off | Near states | Near (95%) | Away (95%) |
|---|---|---|---|
| 30 mm | 36 | −50.3 (−58.8 to −41.8) | −13.6 (−18.7 to −8.9) |
| 40 mm | 114 | −42.1 (−47.9 to −36.3) | −6.3 (−11.3 to −1.7) |
| **50 mm** | 152 | **−36.1** (−41.5 to −30.8) | −4.3 (−9.6 to +0.4) |
| 60 mm | 175 | −34.1 (−39.1 to −29.1) | −2.5 (−7.7 to +2.2) |
| 75 mm | 234 | −26.5 (−31.7 to −21.2) | −1.9 (−7.7 to +3.0) |
| 100 mm | 312 | −20.3 (−25.3 to −15.5) | −2.1 (−9.5 to +4.1) |

**Cut-offs on the edge distance** (centre distance minus half the longest side):

| Edge cut-off | Near (95%) | Away (95%) |
|---|---|---|
| 0 mm | −17.6 (−47.4 to +5.7), only 19 states | −17.1 |
| 10 mm | −35.8 (−45.5 to −25.8) | −9.6 |
| 20 mm | −35.3 (−43.0 to −27.0) | −4.6 |
| 30 mm | −32.5 (−39.6 to −25.0) | −3.4 |
| 50 mm | −25.0 (−30.6 to −19.3) | −1.8 |

**Continuous version: effect by distance band**

| Centre distance | Effect (95%) |
|---|---|
| 20–30 mm | −50.3 (−59.3 to −41.7) |
| 30–40 mm | −38.4 (−44.9 to −31.1) |
| 40–50 mm | −18.2 (−26.1 to −11.2) |
| 50–60 mm | **−20.7** (−32.2 to −9.9) |
| 60–70 mm | −5.7 (−21.8 to +8.9) |
| 70–80 mm | −0.7 |
| 80–100 mm | −2.2 |
| 100–130 mm | −1.4 |
| 130–200 mm | −4.7 |

- **No state** has its centre within 20 mm of a wall; the object's own half-width prevents it.
- **Linear fit up to 100 mm:** −55.3 points at 0 mm (−61.9 to −48.2), rising by +59.8 per 100 mm (+50.6 to +68.4). The 0 mm value is extrapolated.
- **Where it fades:** the effect fades between about 50 and 70 mm. The 50–60 mm band still shows −21 points, so a 50 mm cut-off slightly understates the region affected.

**Other explanations checked** (near / away at 50 mm)

| Check | Result | Explains it? |
|---|---|---|
| **Corner** (two walls within 50 mm) | 14 states: −57.8 (−67.9 to −47.2). One wall only: −33.9 (−39.6 to −28.2) | No. Corners are worse, but one wall alone gives −34 |
| **Final tilt** < 20° / 20–60° / ≥ 60° | near −40.2 / −39.4 / −29.3; away −1.9 / −9.7 / −5.9 | No |
| **Failure type**: not lifted / dropped | near −36.0 (144 states) / −38.1 (8); away −4.9 / +1.4 | No |
| **Distance moved** 20–100 mm / ≥ 100 mm | near −35.8 / −37.8; away −4.3 / −7.8 | No |
| **Rotation** < 30° / 30–90° / ≥ 90° | near −37.0 / −37.0 / −35.5 | No |
| **Regression on all of these at once** | near-wall −28.7 (−35.1 to −22.4); corner a further −24.0 (−34.6 to −13.0); every other term's interval includes 0 | No |
| **Object baseline** | Near states come from objects whose other placements are easier (first-attempt success 0.651 against 0.574). Measured against the **same scene's own first attempt**, the near-minus-away gap is −25.5 points (§2) instead of −32 | Partly: about 7 of the 32 points |
| **Initial scene difficulty** | The scene's own first-attempt success is the same whether the failure ended near or away (0.606 against 0.605) | No |

**Initial placements are never near a wall.** We reconstructed the spawn positions with `random.Random(seed)` and the spawn margin. The centre always starts at least **70.2 mm** from every wall (5th percentile 72.1 mm, median 85.1 mm, 470 scenes). Every near-wall state was produced by a failed grasp.

**Verdict:** the finding holds. The drop after a failure is concentrated where the failure leaves the object within about 50–60 mm of a wall. Corners, tilt, failure type, the size of the move and initial scene difficulty do not explain it. Part of the gap in the original metric (about 7 of 32 points) comes from which objects end near walls.

*Later check (2026-12-24, `crop_wall_result.md`): the pilot's crop and camera view, which were not among the explanations tested here, do account for most of it. See the correction at the top.*

## 2. Two quantities, reported separately

### 2a. How much success drops near a wall

Here success after the failure is measured against the **same scene's own first-attempt success**. For the same method this is k/(n−1), which excludes the failing seed, as in the frozen §6 estimator.

| Option after the failure | Near: own scene → after failure | Away: own scene → after failure | Wall effect, near minus away (95%) |
|---|---|---|---|
| All options | 0.606 → 0.330 | 0.605 → 0.585 | **−25.5 (−34.3 to −16.5)** |
| Same network | 0.465 → 0.296 | 0.473 → 0.535 | −23.1 (−36.0 to −10.1) |
| Other network | 0.658 → 0.282 | 0.657 → 0.581 | −30.0 (−43.4 to −17.0) |
| Hand-placed grasp | 0.783 → 0.493 | 0.767 → 0.692 | −21.5 (−36.9 to −5.5) |

The drop depends on the gripper near a wall: a parallel jaw with 60 mm maximum opening and 25 mm finger width, against a vertical bin wall. It was measured only in this bin.

### 2b. How often failures end near a wall

| Failures | Near a wall (95%) | States |
|---|---|---|
| All first failures | **40.1% (32.6 to 47.5)** | 152 of 379 |
| After GR-ConvNet | 44.6% (33.9 to 55.9) | 74 of 166 |
| After GG-CNN2 | 36.6% (27.8 to 46.4) | 78 of 213 |
| After a second failure by the same network | 57.9% | 132 of 228 |

After a second failure:
- 82.9% of near states stay near.
- 36.6% of away states move near.

**This share depends on the bin and on how far failed grasps move the object.** It is a property of this bin, these objects and this gripper, not of grasping in general.
- **Bin size relative to object size:**
  - The inner bin is 300 × 300 mm.
  - 75% of the objects have a longest side of 48–60 mm; the largest is 205 mm.
  - The spawn rule keeps the centre at least half the longest side + 40 mm from every wall, in practice at least 70 mm (median 85 mm). Objects therefore start only about 20–35 mm outside the 50 mm band.
- **Distance moved by failed grasps:** median 60 mm, interquartile 42–92 mm, 90th percentile 122 mm. In this bin, a typical failed grasp's push is enough to reach the band.
- **What changes it:** a larger bin, smaller objects or gentler failures would lower the share. Smaller bins or larger objects would raise it.

## 3. GR-ConvNet's rate after its own failure: two effects cancel

Pilot report §1.2 said GR-ConvNet's drop is "fully explained by scene difficulty". That holds **only on average**. Split by where the failure left the object, two opposite effects appear. This uses the frozen §6 estimator (prediction k/(n−1), weighted by 1 − k/n), on the scenes that have an attempt-2 retry, with the bootstrap as above:

| | States | Measured | Predicted from scene difficulty | Difference (95%) |
|---|---|---|---|---|
| H after H, all | 166 | 0.402 | 0.350 | +5.2 (−5.9 to +15.4) |
| H after H, near a wall | 74 | 0.244 | 0.407 | **−16.2 (−30.0 to −3.4)** |
| H after H, away | 92 | 0.518 | 0.308 | **+21.0 (+7.4 to +34.0)** |
| L after L, all | 213 | 0.431 | 0.261 | +16.9 (+7.4 to +26.8) |
| L after L, near a wall | 78 | 0.327 | 0.238 | +9.0 (−4.2 to +22.4) |
| L after L, away | 135 | 0.496 | 0.277 | +22.0 (+10.1 to +33.8) |

- **The two effects:**
  - A failure that leaves the object away from the walls gives it a new pose, and that pose is easier than the scene that failed: +21 points.
  - A failure that leaves it near a wall makes it harder: −16 points.
- **For GR-ConvNet** the two nearly cancel, so the average matches the prediction.
- **For GG-CNN2** the near-wall loss does not offset the gain.
- **Why the frozen table's prediction differs:** it reads 0.417, because it is taken over all scenes with a first-attempt failure, including those where the failure lost the object. Here the prediction is taken on the scenes with a retry. Both versions match the measured 0.402 on average.
- **Corrected text:** the pilot report (§1.2, §3.5), the decision note (item 4), the thesis outline, and study A's draft (now dropped).

## 4. Items per shift against the near-wall share

**Model.** The renewal-reward model per item, with primary GR-ConvNet:
- **Item cycle:** attempt 1, then up to two more attempts with the chosen option; the item is abandoned if the object is lost.
- **Shift:** 8 h, ending by battery or time, with no recharging.
- **Durations and failure mix:** from the frozen report.
- **Robots:**
  - Light: base 43.2 W + GPU 7 W, 216 Wh.
  - Industrial: 137.8 W + 191.6 W while moving, 0.9 × 1.63 kWh.

**Rates.**
- Attempt-2 and attempt-3 success and loss shares are measured per option, split near and away, after a GR-ConvNet failure.
- The hand-placed grasp has no attempt-3 trials, so its attempt-2 rates are reused [A].

**Options.**
- (a) retry GR-ConvNet
- (b) switch to GG-CNN2
- (c) the hand-placed grasp, standing in for a stronger model
- (d) push to the centre, then retry. Assumptions [A]: the push always leaves the object away from the walls, and costs 4, 8 or 16 s of arm motion.
- (e) best case: relocate to the centre at no cost, then retry

**Abandonment cap:** at most retry + 1 point at the same share.

**Figure:** `results/q6-wall-effect/items_vs_near_wall_share.png`

![items per shift against near-wall share](../../results/q6-wall-effect/items_vs_near_wall_share.png)

**At the measured share of the 30 × 30 cm bin** (40.1%; 8 h; gain against the better of retry and switch):

| Option | Light: items | Light: gain | Industrial: items | Industrial: gain | Abandoned |
|---|---|---|---|---|---|
| (a) Retry | 570 | 0.0% | 781 | 0.0% | 17.5% |
| (b) Switch | 563 | −1.3% | 770 | −1.3% | 17.7% |
| (c) Hand-placed grasp | 599 | **+5.0%** | 817 | **+4.6%** | 14.0% |
| (d) Push, 4 s | 577 | +1.1% | 784 | +0.4% | 15.5% |
| (d) Push, 8 s | 568 | −0.5% | 768 | −1.7% | 15.5% |
| (d) Push, 16 s | 551 | −3.5% | 738 | −5.5% | 15.5% |
| (e) Best case, free relocation | 586 | **+2.7%** | 800 | **+2.5%** | 15.5% |

**Over the 0–60% range** (full curve in `wall_curve.json`):

| Share | Light: retry / push 8 s / free | Light: free gain | Industrial: retry / push 8 s / free | Industrial: free gain |
|---|---|---|---|---|
| 0% | 586 / 586 / 586 | 0.0% | 800 / 800 / 800 | 0.0% |
| 20% | 578 / 577 / 586 | +1.3% | 790 / 783 / 800 | +1.2% |
| 40% | 570 / 568 / 586 | +2.7% | 781 / 768 / 800 | +2.5% |
| 60% | 563 / 559 / 586 | +4.2% | 771 / 752 / 800 | +3.8% |

**The share at which pushing gains 3%:**
- **Best case, free relocation:** 43.9% on the light robot and 48.1% on the industrial robot. Both lie inside or just above the measured interval for this bin (32.6–47.5%).
- **A push costing 4, 8 or 16 s:** **never**, at any share up to 100%.
- **Break-even push time** (gain 0) at 40.1%: **6.8 s** on the light robot and **4.7 s** on the industrial robot.

**Abandonment:**
- Retry rises from 15.5% at 0% to 18.6% at 60%.
- Push and free relocation stay at 15.5%, because the push is assumed always to relocate the object.
- Switch exceeds the cap at 0% (16.6% against 16.5%).
- The hand-placed grasp ranges from 13.0% to 14.5%.

**Reading.**
- **Pushing:** even free relocation gives less than 3% in this bin. A push that costs time gains about 1% at best.
- **A stronger grasp model** (the hand-placed stand-in) gains 3.5–5.7% at every share, including 0%. It is a better grasp everywhere, not a remedy specific to walls.

## 5. Geometric estimate for a 60 × 40 cm bin: ESTIMATE, NOT A RESULT

**Method.**
- **Start:** the object's centre is uniform in the spawn region (the same margin rule).
- **Displacement:** a failed grasp moves it by a displacement drawn from the 379 measured ones, in a uniform random direction.
- **Walls:** the move stops 20 mm from a wall, the closest any measured state came.
- **Near:** the centre ends within 50 mm of a wall.

| Bin | Simple estimate | Calibrated estimate | Measured |
|---|---|---|---|
| 30 × 30 cm | 30.7% | (the reference) | 40.1% |
| **60 × 40 cm** | **15.6%** | **20.4%** | not measured |

- **Calibration:** the calibrated value multiplies by the ratio measured / estimated in the 30 × 30 bin, which is 1.31.
- **Shortfall of the simple estimate:** in the 30 × 30 bin it gives 31% against the measured 40%, so it misses something. Likely causes: displacements that are not random in direction, or a push towards the wall by the closing fingers.
- **Assumptions:**
  - Displacements were measured in the small bin, where walls cut long moves short.
  - The direction is uniform.
  - There is one object per bin.
  - The objects and the spawn rule are unchanged.
- **Status:** an estimate of the share only. The near-wall success rates, the push and every gain in §4 were measured or assumed **only for the 30 × 30 cm bin**. **No gain is claimed for any other bin.**

## 6. Limitations

1. **One bin size.** A 30 × 30 cm inner bin, one object at a time. The 40% near-wall share belongs to this bin and these objects. The items-per-shift gains do not transfer to other bins, and none is claimed.
2. **Objects never start near a wall.** Every initial centre is at least 70 mm from the walls, so near-wall states exist only after a failure.
   - Whether the wall alone causes the drop, or the failure that put the object there, is untested. That is the cause part of the final experiment.
   - A bin where objects can start near a wall would have a different first-attempt rate as well as a different share.
3. **Choices made after seeing the data.** The 50 mm cut-off and every split here were chosen after the data were seen.
4. **The push was not executed.** Its time, energy and success at relocating the object are assumptions here.
5. **The hand-placed grasp is a stand-in**, not a model that exists. Decision note §3: no candidate edge model met every criterion.
6. **Narrow setting.** Simulation only, one parallel-jaw gripper, one camera, pilot objects.

## 7. Literature: what is known

The queries are in `search_log.md` ("2026-12-24: near-wall grasping, pushing, recovery choice"); there are 11 web searches. **IEEE Xplore and Google Scholar were not searched directly.**

**Known**
- **Parallel-jaw grasps near bin walls fail.** One finger hits the wall. In industrial bin picking, failures concentrate near the side walls.
  - Töper et al.: *Picking Bins Empty*, IROS 2026 (accepted; arXiv:2608.28175).
  - Corner-Grasp, arXiv:2504.01861 (preprint), where suction or a multi-mode gripper is the remedy.
- **Pushing objects away from walls and corners** to make them graspable is an established idea.
  - Danielczuk et al.: *Linear push policies to increase grasp access for robot bin picking*, IEEE CASE 2018. Peer-reviewed, foundational, pre-2021. It reports more than 15% higher grasp success on scenes Dex-Net could not grasp, and +24% grasp quality on a physical YuMi. *(Corrected 2026-12-24 after a full-text read: this is an absolute gain of 0.24 in grasp-confidence units, not a 24% rise in grasp success.)*
  - Push–grasp synergies in clutter: Zeng et al., IROS 2018.
  - Patents describe sweeping or pinching items away from bin walls (USPTO 12115677).
- **Using the wall instead:** pushing an object *against* a wall to expose a grasp. Zhou & Held, CoRL 2022 (PMLR 205), 78% success.
- **Repeated failure when the bin is unchanged:** Sanders et al., IEEE CASE 2020; already in `lit_table.md`.

**Not found**
- A measurement of grasp success against distance to a wall, for learned grasp detectors after a failure.
- **A decision, after a failure, between moving the object, switching model and asking a server**, with time and energy charged. The closest related work is below.
  - Tiered recovery: replay, then regrasp, then a larger model. DiMuRe, arXiv:2611.04226, preprint.
  - Allocating remote human help across a fleet: Fleet-DAgger, CoRL 2022.
  - Offloading under network conditions, with no failure-triggered choice: Chinchali et al., Auton. Robots 2021.

**Plainly:** that walls hurt parallel-jaw grasps and that pushes restore grasp access are both known. Our contribution would be:
- the size of the effect after a failure, for learned detectors
- its cause, the wall alone or the failure
- what a push, a model switch or a stronger model is worth in items per shift on battery-limited robots
