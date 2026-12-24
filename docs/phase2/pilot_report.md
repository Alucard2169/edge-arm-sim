# Phase 2, Step 3 pilot report (C1)

**Pilot question:** after a failed grasp, does an edge-only model add at least 3% items per shift over the best on-robot policy?

- Branch: `phase2-c1-pilot`. Plan: `docs/phase2/preregistration.md` (v0.4 with Addenda 1–8).
- Trials ran from commit `502d0d5`, using trial code `c3afac5`, which is identical to `4864347`.
- The frozen analysis `9f8628b` ran **once**, as committed, on 2026-12-24 from 12:45:02 to 13:00:12 IST, with exit code 0. **Its result is the main result.**
  - Command: `python -m scripts.q3_pilot_shift --trials results/q3-pilot/trials --out results/q3-analysis-9f8628b`.
  - Output: `results/q3-analysis-9f8628b/`.
- Section 3 holds **post hoc, descriptive** checks in five sets. The owner asked for them after seeing the frozen result. They change nothing in the frozen result.
  - Where a post hoc number appears in sections 1 and 2, it is marked **post hoc**.
- Step 4 has **not** been started.

> **Correction, 2026-12-24 ~21:00 IST: crop and camera view (post hoc; exploratory checks on pilot seeds, `crop_wall_result.md`).**
>
> **Every frozen number in this report is kept. Each one applies to the pilot's perception setup:**
> - camera 0.40 m above the bin; 40° field of view; 300 × 300 depth image; pixels outside the bin set to the floor depth
> - GR-ConvNet (H, Hm, and O offloaded) sees only the central 224 × 224 crop, about ±106 mm at the floor
> - GG-CNN2 (L, Lm) sees the full image, about ±142 mm at the floor and ±135 mm at an object top
> - the walls (±150 mm) are never in view, and no grasp is checked for arm or gripper contact with a wall
>
> **What this changes in reading them:**
> - **Objects near a wall are often partly or wholly out of view.**
>   - Of the 152 post-failure states within 50 mm of a wall, 129 have the object's centre beyond GR-ConvNet's crop, and 145 have part of the object outside the full image.
>   - On the same 152 states, a crop centred on the object, a wall check and a camera raised to 0.495 m together raise GR-ConvNet's success from 0.263 to 0.648 (+0.385 [+0.271, +0.496]).
>   - On 152 states away from the walls, the gain is +0.138 [+0.014, +0.261].
>   - After these fixes, the near-wall drop can't be told from zero: −0.082 [−0.224, +0.076].
> - **Every after-failure rate in this report describes this setup,** not GR-ConvNet or GG-CNN2 in general. That includes:
>   - repeats and retries (1.2, 3.5), switching and masking (3.5)
>   - the hand-placed comparisons after failure (2.1, 3.1, 3.4)
>   - the measured-rate gate versions (1.4, 3.3)
>   - O's rates after failure (3.6–3.11)
>   - the post hoc work built on these rates: `headroom_result.md`, the q5 rule predictions and `wall_effect_result.md`
> - **GG-CNN2 was not re-run with fixes.**
> - **First attempts are much less affected.**
>   - Objects start at least 70 mm from every wall, and no initial centre lies beyond the crop. Part of the object reaches past the crop's edge in 18 of 480 scenes.
>   - With the fixes, first-attempt success is 0.780 against 0.725: +0.055 [−0.051, +0.172], so the data can't tell.
> - **The frozen C1 result is not re-run.** One exploratory pointer only: against the fixed setup, the hand-placed grasp no longer adds items per shift on retries (−1.1% light, −1.0% industrial). Fixing the setup therefore leaves less room for escalating after a failure, not more.

Notation:
- **Policies:**
  - H = GR-ConvNet; L = GG-CNN2; Hm20 and Lm20 = the same network with the failed grasp masked (20 mm; also 10 and 30 mm).
  - O = GR-ConvNet offloaded, on JPEG-20 depth.
  - E = the edge model.
  - A policy name lists its attempts in order. "EaOEE|H-Hm20" means: inside radio coverage, attempt 1 is O and attempts 2–3 are E; outside coverage, it runs H then Hm20 on the robot. "Eall3|H" means E on attempts 1–3 inside coverage, with H as the fallback.
- **The two ways:**
  - (a) E_after: the edge model only after a failure.
  - (b) E_all: the edge model on every attempt.
  - R = the best on-robot policy, chosen on the selection half.
- **Gains** are in items per shift, against R unless stated, on the evaluation half.
- **Intervals:**
  - The gate and H2 bounds are Holm-adjusted and coverage-corrected (read at α/2), as pre-registered.
  - "95%" elsewhere is the cond bootstrap, B = 50,000, unless stated.

---

## 1. Main results

### 1.1 Step 3 gate

**All four gate tests pass only when the edge model is assumed to succeed at 97.5% after failures.**
- That figure is an assumption carried over from Phase 1's hand-placed grasps (117/120).
- In this pilot the hand-placed grasp succeeded **404 of 480 times on initial scenes (0.842)** and **232 of 379 times after failures (0.612)**.
- At those measured rates, fewer tests pass, and which ones depends on how the rates are applied.

Each cell gives the estimate, the [Holm lower, Holm upper] interval and the result:

| Robot | Way | **Assumed 0.975 on every edge attempt** (pre-registered) | 0.842 on first attempts, 0.975 after (frozen secondary) | 0.612 on every edge attempt (frozen secondary; understates (b), see below) | **0.842 on first attempts, 0.612 after** (post hoc, §3.3) |
|---|---|---|---|---|---|
| Industrial | (a) after a failure | +14.4% [+6.2, +28.5] **pass** | +14.4% [+6.2, +28.5] **pass** | +8.4% [+0.5, +19.2] fail | +8.4% [+1.6, +19.7] fail |
| Industrial | (b) every attempt | +33.0% [+17.9, +54.5] **pass** | +22.2% [+8.4, +41.9] **pass** | −4.0% [−13.3, +12.0] fail | +17.5% [+5.0, +36.4] **pass** |
| Light | (a) after a failure | +33.7% [+14.3, +60.2] **pass** | +33.7% [+14.3, +60.2] **pass** | +26.4% [+6.8, +50.2] **pass** | +26.4% [+7.4, +50.2] **pass** |
| Light | (b) every attempt | +56.5% [+32.3, +85.1] **pass** | +43.5% [+21.3, +69.7] **pass** | +11.6% [−4.9, +31.9] fail | +37.6% [+15.7, +62.7] **pass** |
| | Tests passed | **4 of 4** | 4 of 4 | 1 of 4 | 3 of 4 |
| | Per robot (plan §1) | both reach Step 4 | both reach Step 4 | light reaches Step 4; **industrial D** | both reach Step 4; industrial only through (b), so A2 is its best possible outcome |

- A way passes when its Holm lower bound is above 3% **and** its conservative check is at least 3%.
- **The last column is the version with 0.842 on first attempts and 0.612 on attempts 2 and 3**, for (a) and (b) on both robots. It is the version asked for in the owner's third request, item 5. It was added in `e8e004a`, and its full table is in §3.3.
- The conservative checks are in section 3.3 and `report.json`.

**Decision, by the frozen rule at the pre-registered 0.975:** "(a) passes for at least one robot: continue to Step 4". Per the plan, Step 4 needs the owner's approval of the edge models (§5). It has not been started.

**Why the 0.612 column understates (b), confirmed in the code:**
- `sim/scene_tree.py`, `node_rows`: every edge attempt gets the success `edge_e` (`out[is_e] = _edge_row(td, edge_e)`, line 233). Only when `TreeData.edge_first` is set do first attempts get a different rate (lines 234–236).
- The frozen "gate at the measured hand-placed rate" (`scripts/q3_pilot_shift.py`, `main`) calls `analyse_profile(p, td_sel, td_ev, e_m, …)` with `edge_e = 0.612` and leaves `edge_first` unset. So edge first attempts also succeed at 0.612, although the measured first-attempt rate is 0.842. Way (b) uses the edge model on first attempts, so it is understated.
- Way (a) is not affected. E_after policies never use the edge model on attempt 1, which runs on the robot or as O (`e_after_family`). Its estimate is +8.4% in both columns; only its Holm bounds move, because the Holm adjustment depends on the other tests in the family.

The v1 "full" bootstrap 95% intervals at the ceiling (B = 2,000; they re-select the policies in each replicate):

| Robot | (a) | (b) |
|---|---|---|
| Industrial | +6.1% to +34.1% | +21.0% to +56.8% |
| Light | +17.4% to +48.3% | +37.3% to +75.3% |

### 1.2 How often failures repeat

The comparison is the same network, unmasked, from the same saved state after its own failure, against its first attempt and against the rate predicted from scene difficulty alone.

| Network | First attempt (95%)† | After its own failure (95%) | Predicted from scene difficulty alone (95%)† | Effect of the failure itself (95%) | After failure minus first attempt (90%, H1) | H1 equivalent? |
|---|---|---|---|---|---|---|
| GR-ConvNet (H) | 0.731 (0.670 to 0.787) | 0.402 (0.304 to 0.511) | 0.417 (0.333 to 0.507) | **−0.016 (−0.122 to +0.086)** | −0.330 (−0.416 to −0.237) | no (margin ±0.11) |
| GG-CNN2 (L) | 0.652 (0.584 to 0.717) | 0.431 (0.336 to 0.536) | 0.313 (0.244 to 0.394) | **+0.117 (+0.020 to +0.217)** | −0.221 (−0.300 to −0.137) | no (margin ±0.07) |

† These intervals were computed after the frozen run, with the frozen estimator and the frozen bootstrap seeds (**post hoc**, §3.5). The estimates and the other intervals are frozen output.

What this shows:
- **Success after a failure is far below first-attempt success** for both networks, so H1 fails.
- For GR-ConvNet the measured rate **matches** the rate predicted from scene difficulty **on average**. ~~The drop is fully explained by scene difficulty; the failure itself adds nothing measurable.~~
  - **Correction (2026-12-24, post hoc, `wall_effect_result.md` §3):** the match is two effects cancelling, not an absence of effect.
    - Where the failure left the object within 50 mm of a wall, GR-ConvNet did **16 points worse** than predicted (0.244 against 0.407; −30.0 to −3.4).
    - Where it left the object away from the walls, it did **21 points better** (0.518 against 0.308; +7.4 to +34.0).
    - Scene difficulty alone does not explain GR-ConvNet's drop. The failed attempt changes the scene in two opposite directions.
    - The frozen numbers in the table are unchanged.
- For GG-CNN2, the same network does **better** after its own failure than scene difficulty predicts.

**Switching and masking** (**post hoc**, §3.5). The predicted rate is the option's own network's first-attempt success on the same scenes, weighted by the failing network's failure rate:
- **Switching network** does worse than predicted, by −0.19 (−0.33 to −0.06) after an H failure and −0.21 (−0.32 to −0.10) after an L failure.
  - After an H failure: L 0.385, predicted 0.573.
  - After an L failure: H 0.473, predicted 0.679.
- **Masking** the failed grasp changes nothing against the unmasked same network. The masked post-failure rates stay within 5 points of the unmasked ones. Their effects against the same prediction are −0.06 to +0.00 after H and +0.09 to +0.12 after L.
- **The hand-placed grasp** also does worse after a failure than its initial-scene rate on the same scenes predicts: −0.15 (−0.30 to −0.02) after H and −0.17 (−0.28 to −0.07) after L.

**Movement** (owner, item 5):
- 80.5% of the 11,857 failures with a recorded pose moved the object. The median movement was 46 mm and 72°; the quartiles were 8 mm and 172 mm.
- Only failures that moved the object more than 20 mm reached the pre-set 30 failures needed for a conclusion. Their repeat effect is H +0.029 (−0.082 to +0.136) and L +0.175 (+0.072 to +0.278).
- Failures under 5 mm (5 for H, 5 for L) and from 5 to 20 mm (10 and 12) are too few; no conclusion is drawn.

### 1.3 Best on-robot policy against HHH (H2)

| Robot | Best R (selection half) | R vs HHH | Holm lower | Holm upper | 3% test | Full bootstrap 95% |
|---|---|---|---|---|---|---|
| Industrial | H-L-Hm20 | **−1.4%** | −4.7% | +1.8% | fails | −15.7% to +3.1% |
| Light | L-L-L | **−4.0%** | −17.4% | +10.2% | fails | −11.9% to +8.9% |

- On both robots, the policy that did best on the selection half did **worse** than always-GR-ConvNet on the evaluation half.
- For the industrial robot, the upper bound (+1.8%) is below 3%: on-robot switching and masking do not add 3%.
- For the light robot, the interval is wide and inconclusive.
- **Latency limit:** on the light robot, 18 policies that mix the two networks were excluded by the 1 s 95th-percentile latency limit, because of GPU wake-ups. No industrial policy was excluded.
- **Baseline sensitivity of the R choice:**
  - Industrial: none or H → H; LLL → H-Hm20; HLH → H-L-Hm20.
  - Light: none or H → L-L; LLL → L-L-L; HLH → H-L-Hm20.

### 1.4 Break-even edge success e\*, compared with measured rates

e\* is the constant edge-model success at which the point gain against R reaches the target. For (a) it applies to attempts 2–3; for (b) to every attempt. The 95% intervals come from the cond bootstrap (B = 10,000).

| Robot | Way | e\* for +3% (95%) | e\* for +8% (95%) |
|---|---|---|---|
| Industrial | (a) after a failure | **0.36** (0.28 to 0.63) | **0.57** (0.32 to above 1.0) |
| Industrial | (b) every attempt | **0.67** (0.58 to 0.76) | **0.72** (0.62 to 0.81) |
| Light | (a) after a failure | **0.17 or less** (0.17 to 0.25) | **0.17 or less** (0.17 to 0.40) |
| Light | (b) every attempt | **0.55** (0.53 to 0.64) | **0.58** (0.53 to 0.68) |

Measured rates to compare them with:

| Measured rate | Value (95%) | Compare with |
|---|---|---|
| Hand-placed grasp, initial scene | 0.842 (Wilson 0.806 to 0.872) | e\*(b) |
| GR-ConvNet first attempt | 0.731 (0.670 to 0.787) | e\*(b) |
| O first attempt (GR-ConvNet offloaded) | 0.751 | e\*(b) |
| GG-CNN2 first attempt | 0.652 (0.584 to 0.717) | e\*(b) |
| Hand-placed grasp after a failure | 0.612 (cluster 0.499 to 0.727) | e\*(a) |
| GR-ConvNet after its own failure | 0.402 (0.304 to 0.511) | e\*(a) |
| GR-ConvNet after a GG-CNN2 failure | 0.473 (0.364 to 0.586) | e\*(a) |
| GG-CNN2 after its own failure | 0.431 (0.336 to 0.536) | e\*(a) |
| On-robot attempt 3 (pooled trials, H, L, Hm20, Lm20) | 0.28 to 0.35 | e\*(a) |

Reading the comparison:
- **(a), industrial.** e\* for +3% (0.36) is below every measured post-failure rate, including GR-ConvNet's own (0.40).
  - This is not because an edge model this weak helps after failures. The selected E_after policy also offloads its first attempt, and O alone gives +5.3% (section 2.2).
  - At e = 0.36 the edge attempts do no better than the robot's own retries, and the gain comes from O.
  - e\* for +8% (0.57) is just below the hand-placed post-failure rate (0.612), and its interval runs from 0.32 to above 1.0.
- **(a), light.** e\* is censored at 0.17 or less. O alone gives +21.7%, and below e = 0.17 no E_after policy passes the abandonment guardrail.
- **(b), both robots.** e\* (0.55–0.72) is below the first-attempt rates of GR-ConvNet (0.731), O (0.751) and the hand-placed grasp (0.842).
  - It is above every network option's post-failure rate (0.34–0.50).
  - For the industrial robot (0.67 and 0.72) it is also above the hand-placed post-failure rate (0.612). For the light robot (0.55 and 0.58) it is just below that rate.
  - The model behind e\* holds the edge success **constant on every state**, including states after failures.
  - Every measured method succeeded 22–37 points less after a failure than on its first attempt (sections 1.2, 3.5).
  - So an edge model that meets e\* on first attempts does not meet it after failures, unless, unlike every method measured here, it does not lose success on the scenes that defeat the others.

### 1.5 What depends on what

The conclusions fall into four groups by what they rest on.

**1. Measured directly in the trials.** These need no shift model, no edge model and no power figures:
- How often failures repeat: H1, the scene-difficulty decomposition, switching, masking and movement (1.2, 3.5).
- The hand-placed rates, the 8 error rows, and the finding that the hand-placed grasp is not an upper limit (3.2, 3.4).
- First-attempt rates, including O's (0.751 against H's 0.731), failure types and durations.

**2. Items per shift without the edge model or the light robot's GPU figures.** This is the industrial robot, which has no separately powered GPU:
- Industrial H2, R against HHH: −1.4% (−4.4% to +1.4%).
- Industrial O: +5.3% over R and +3.8% over HHH. Both intervals cover 0 (3.7).
- These still rest on the shift model's battery and power figures. The industrial shift also ends by battery, at 5.9 h of 8 h (3.8).

**3. Light-robot results that depend on its GPU, battery and shift figures:**
- **O against L-L-L: +21.7% (+5.5% to +41.9%).**
  - It hardly moves when any GPU input is halved or doubled (+21.3% to +21.8%), or when battery, base draw or shift length changes (+20.8% to +23.3%) (3.9, 3.10).
  - But L-L-L is the R the rule picks only because running GR-ConvNet on the robot costs GPU power.
  - When that power is low, or the shift ends by time, the rule picks a GR-ConvNet policy as R. **O's gain over that R is then +3.6% to +8.1%**, and two of the three intervals cover 0 (3.9, 3.10).
- **O against HHH: +16.9% (+9.9% to +24.0%).**
  - It ranges from +6.1% to +32.8% across the GPU inputs (3.9).
  - It falls to about +3% whenever every policy's shift ends by time (3.10).
- The light robot's H2 (R against HHH, −4.0%) and its latency exclusions. With the idle timeout halved, HHH itself breaks the 1 s limit (3.9).
- The light robot's gate tests, through R and O.
- **Sources:** the GPU inputs are NVIDIA developer-forum figures (wake time, awake power, sleep power) or assumptions (inference power, idle timeout) (3.9). Recharging during the shift is not modelled (3.8).

**4. Depend on the assumed edge model:**
- **The gate and the Step 4 decision.**
  - All four tests pass only when the edge model is assumed to succeed at 0.975 after failures. With the measured post-failure rate, 1 or 3 of 4 pass (1.1).
  - **Industrial (a) fails in every measured version**, with or without EGAD E0 (3.11).
  - **Light (a) passes in every version computed, but mostly through O.** At the measured rates, +26.4% = O over R (+21.7%) × E_after over O (+3.8%) (3.6). So it also depends on group 3.
  - Under the GPU or battery inputs that change R, light (a) was computed only at the ceiling: +13.8% to +18.6%, with lower bounds +5.9% to +9.6% (3.9, 3.10).
- E_after against O, H5, and the items, energy and edge requests of E policies; the per-object and clutter gains.
- **Break-even e\*.** It assumes the model's form: one constant success on every state the edge model sees. The measured-rate versions in 1.1 assume the same, and no measured method behaves that way (1.2).

---

## 2. Other pre-registered results

### 2.1 Hand-placed grasp

| Where | Success | Rate |
|---|---|---|
| Post-failure states, pilot (frozen; the 8 error rows count as failures) | 232 / 379 | 0.612 |
| — after an H failure, failure-weighted (95%) | | 0.545 (0.380 to 0.733) |
| — after an L failure, failure-weighted (95%) | | 0.591 (0.457 to 0.726) |
| Initial scene, pilot (node 53) | 404 / 480 | 0.842 |
| Post-failure states, clutter | 19 / 25 | 0.76 |
| Initial scene, clutter | 23 / 30 | 0.77 |
| Phase 1, the source of the 0.975 ceiling | 117 / 120 | 0.975 |

- All 8 error rows are hand-placed grasps after a failure (§3.2).
- YCB and EGAD are shown separately, and per object, in §3.4.

### 2.2 The offload path O and the other comparisons (at the ceiling)

**O's first attempt** was **0.751** against H's 0.731 on the same 480 scenes and the same noise seeds. The success penalty for offloaded attempts is therefore 0.

The O-sensitivity versions are O measured, O = H, and O = H − 1.7 points:
- No gate test changes between these versions.
- One 3% test changes: light O vs R, which fails when O = H − 1.7 points.

| Robot | O vs R (95%) | E_after vs O (95%) | H5: E_after vs E_all (95%) |
|---|---|---|---|
| Industrial | +5.3% (−1.2% to +12.3%) | +8.7% (+4.1% to +15.2%) | −14.0% (−18.4% to −9.8%) |
| Light | +21.7% (+5.5% to +41.9%) | +9.9% (+4.7% to +17.2%) | −14.5% (−19.1% to −10.1%) |

- **H5 fails on both robots by design:** at the ceiling, using the edge on every attempt beats using it only after failures.
- **Selected policies:**
  - Industrial: R H-L-Hm20, O O\|H-Hm20, E_after EaOEE\|H-Hm20, E_all Eall3\|H. The conservative R is H-H-L.
  - Light: R L-L-L, O O\|H-Hm20, E_after EaOEE\|H-H, E_all Eall2\|L. The conservative R is H-H-H.

**Items per shift, abandonment and energy** (evaluation half, ceiling):

| Robot | HHH | R | O | E_after | E_all |
|---|---|---|---|---|---|
| Industrial: items | 780.0 | 769.0 | 809.4 | 879.5 | 1023.0 |
| Industrial: abandoned | 17.9% | 18.1% | 17.9% | 9.3% | 0.8% |
| Industrial: energy per delivered item | 6,772 J | 6,870 J | 6,526 J | 6,007 J | 5,164 J |
| Light: items | 570.4 | 547.7 | 666.7 | 732.5 | 857.1 |
| Light: abandoned | 18.0% | 22.3% | 18.1% | 9.5% | 1.0% |
| Light: energy per delivered item | 1,364 J | 1,420 J | 1,167 J | 1,062 J | 908 J |

- **Edge requests per delivered item:**
  - E_after: 0.168 (0.109 to 0.235) industrial; 0.169 (0.110 to 0.236) light.
  - E_all: 1.02 on both robots.
- **Latency:** every selected policy's 95th-percentile perception latency is under 0.13 s.

**Option contrasts from the same saved states** (frozen: exact McNemar, and bootstrap 95% of the difference):
- Masking (20, 10 or 30 mm) against the unmasked network: no difference after either network's failure. Every p-value is at least 0.19, and every interval covers 0.
- Switching network: after an L failure, H beat L at the same state, 187 against 147 discordant pairs (p = 0.033). The bootstrap interval for the difference covers 0: +4.3 points (−6.9 to +15.2).
- After an H failure, L against H: 112 against 117 (p = 0.79).

### 2.3 Failure types and measured durations

- **Pilot rows:** 22,955, of which 11,090 succeeded.
- **Failure types:**
  - not lifted: 8,228
  - lost: 2,879
  - dropped in bin A: 325
  - timeout: 425
  - error: 8 (counted as lost)
- **Network options' failures by attempt:**

| Attempt | Not lifted | Lost | Dropped in bin A | Timeout |
|---|---|---|---|---|
| 1 | 770 | 367 | 48 | 0 |
| 2 | 3,397 | 1,337 | 122 | 182 |
| 3 | 3,654 | 927 | 125 | 234 |

- O's failures (same order): 282 / 180 / 17 / 0.
- The hand-placed grasp's failures: 125 / 68 / 13 / 9, plus the 8 errors.

| Outcome | n | Median duration | Median arm-moving time | Cost in the shift model (success = 12 s) | Arm-moving cost |
|---|---|---|---|---|---|
| Success | 11,090 | 4.70 s | 3.10 s | 12.0 s | 12.0 s |
| Not lifted (aborted at the lift) | 8,228 | 3.57 s | 2.73 s | 9.1 s | 7.0 s |
| Dropped in bin A or lost (pooled) | 3,204 | 5.35 s | 3.73 s | 13.7 s | 9.5 s |
| Timeout | 425 | 11.72 s | 2.83 s | 29.9 s | 7.2 s |

### 2.4 Clutter check

- **Trials:** 30 scenes, 1,487 trials, 0 errors.
- **First attempt:** H 0.708, L 0.592, O 0.675.
- **Failures:** not lifted 446, lost 157, dropped in bin A 102, timeout 17.
- **The pilot's selected policies on the clutter scenes, at the ceiling:**

| Robot | (a) E_after vs R | (b) E_all vs R | Direction check |
|---|---|---|---|
| Industrial | +19.3% | +44.2% | passed (estimates ≥ 0) |
| Light | +21.9% | +47.8% | passed (estimates ≥ 0) |

- **Exploratory, with policies re-selected on clutter:**
  - Industrial: R = H-H; R vs HHH +4.0%; (a) +11.9%; (b) +33.8%.
  - Light: R = L-L-L; R vs HHH +7.7%; (a) +21.9%; (b) +47.8%.
- **After an H failure in clutter:**
  - H succeeded 0.431, against 0.314 predicted from scene difficulty.
  - The repeat effect was +0.117, with a 95% interval of −0.210 to +0.395 (30 scenes only).

### 2.5 Secondary sensitivity results (point gains at the ceiling)

| Variant | Industrial: R vs HHH / (a) / (b) | Light: R vs HHH / (a) / (b) |
|---|---|---|
| Main (20 mm mask, measured durations, mid AP, 8 h shift) | −1.4% / +14.4% / +33.0% | −4.0% / +33.7% / +56.5% |
| Mask 10 mm | −1.4% / +14.4% / +33.0% | −4.0% / +33.7% / +56.5% |
| Mask 30 mm | −1.4% / +14.4% / +33.0% | −4.0% / +33.7% / +56.5% |
| Phase 1 durations (every failure 12 s) | +0.1% / +14.9% / +38.6% | −4.8% / +35.4% / +60.2% |
| AP at the end of the line | −1.4% / +11.6% / +26.8% | −4.0% / +24.6% / +46.3% |
| Two APs | −1.4% / +14.5% / +33.4% | −4.0% / +34.2% / +57.2% |
| NIST channels (shop, steam, auto-ext, auto-int) | −1.4% / +14.5% / +33.4–33.5% | −4.0% / +34.1–34.3% / +57.1–57.4% |
| 4.5 h shift | −1.9% / +15.7% / +35.4% | −11.1% / +33.6% / +56.2% |

- The mask variants match the main result because the selected policies use the mask only at attempt 3. By design, attempt 3 always uses the 20 mm trials (`sim/scene_tree.py`, `r_family`).
- With Phase 1 durations, the industrial R becomes H-H-L.

### 2.6 Analysis checks

- **Closed-form check** on the 300 extra shift seeds (Addendum 5): passed on both robots; the largest gap was 0.23%. The bootstrap therefore used the closed form with B = 50,000.
  - For information: the original 30-seed check would have failed on the light robot. The L-L-L gap was −0.81%, against a limit of 0.5%.
- **Reachable nodes without trials:** 4, all attempt-3 nodes of one scene (EGAD B6, placement seed 2004, after L then L). As fixed in the analysis code before any result, they take that scene's first-attempt rates.
- **Warnings during the run:**
  - NumPy warned on infinite values in the break-even percentiles (replicates with no crossing; these are reported as "above 1.0").
  - A division by zero occurred in the per-object gains for EGAD E0, where R delivers no items.

### 2.7 Per-object results

Columns:
- **First:** first-attempt success over 40 trials (4 noise seeds × 10 placements).
- **Hand-placed, initial:** out of 10 placements.
- **Hand-placed, after failure:** successes over post-failure states.
- **Gains:** that object's items per shift against R at the **ceiling**, from `per_object_gains_*.csv`.

Masses are the simulated masses: EGAD shapes at 400 kg/m³, clipped to 20–200 g.

| Object | Mass (g) | Trials | First H | First L | First O | Hand-placed, initial | Hand-placed, after failure | Error rows | Industrial (a) | Industrial (b) | Light (a) | Light (b) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EGAD A0 | 35.5 | 277 | 0.93 | 0.78 | 0.90 | 6/10 | 1/3 | 0 | -1% | +13% | +34% | +54% |
| EGAD A1 | 32.6 | 628 | 0.57 | 0.70 | 0.62 | 9/10 | 8/10 | 0 | +61% | +132% | -10% | +31% |
| EGAD A2 | 27.0 | 334 | 0.88 | 0.78 | 0.85 | 10/10 | 1/4 | 0 | +23% | +21% | +69% | +66% |
| EGAD A3 | 30.6 | 319 | 0.80 | 0.80 | 0.85 | 10/10 | 4/5 | 0 | +15% | +25% | +4% | +14% |
| EGAD A4 | 23.0 | 409 | 0.70 | 0.75 | 0.57 | 10/10 | 4/7 | 0 | +6% | +36% | -10% | +15% |
| EGAD A5 | 20.0 | 376 | 0.78 | 0.62 | 0.88 | 9/10 | 3/6 | 0 | +7% | +6% | +164% | +159% |
| EGAD A6 | 29.1 | 442 | 0.55 | 0.82 | 0.75 | 10/10 | 4/8 | 0 | +29% | +44% | -5% | +7% |
| EGAD B0 | 37.0 | 783 | 0.50 | 0.42 | 0.45 | 3/10 | 8/13 | 0 | +88% | +196% | +91% | +206% |
| EGAD B1 | 20.0 | 392 | 0.72 | 0.88 | 0.68 | 8/10 | 4/6 | 0 | +8% | +31% | -19% | -2% |
| EGAD B2 | 26.8 | 237 | 0.93 | 0.88 | 0.95 | 10/10 | 3/3 | 0 | -2% | -2% | +6% | +7% |
| EGAD B3 | 20.0 | 499 | 0.88 | 0.62 | 0.88 | 10/10 | 9/9 | 0 | -0% | +1% | +52% | +52% |
| EGAD B4 | 41.3 | 311 | 0.95 | 0.75 | 0.95 | 10/10 | 5/5 | 0 | -0% | -2% | +118% | +114% |
| EGAD B5 | 28.9 | 500 | 0.70 | 0.53 | 0.68 | 9/10 | 7/10 | 0 | +21% | +38% | +45% | +65% |
| EGAD B6 | 21.1 | 499 | 0.72 | 0.55 | 0.72 | 9/10 | 8/9 | 0 | +8% | +30% | +82% | +122% |
| EGAD C0 | 45.7 | 408 | 0.88 | 0.72 | 0.88 | 10/10 | 5/6 | 0 | -7% | -2% | +25% | +31% |
| EGAD C2 | 20.0 | 490 | 0.65 | 0.90 | 0.68 | 8/10 | 2/8 | 0 | +47% | +58% | -2% | +5% |
| EGAD C3 | 20.5 | 361 | 0.78 | 0.75 | 0.75 | 8/10 | 7/7 | 0 | +4% | +33% | -10% | +18% |
| EGAD C4 | 25.3 | 392 | 0.90 | 0.50 | 0.97 | 10/10 | 4/6 | 0 | +18% | +21% | +84% | +91% |
| EGAD C5 | 31.3 | 506 | 0.82 | 0.70 | 0.78 | 10/10 | 7/8 | 0 | -12% | +6% | +8% | +30% |
| EGAD C6 | 21.6 | 204 | 0.93 | 0.90 | 0.93 | 9/10 | 1/2 | 0 | +0% | +9% | -10% | -2% |
| EGAD D0 | 29.3 | 737 | 0.38 | 0.40 | 0.60 | 6/10 | 3/15 | 0 | +56% | +98% | +141% | +199% |
| EGAD D1 | 32.3 | 490 | 0.72 | 0.85 | 0.78 | 9/10 | 7/8 | 0 | +11% | +62% | -22% | +18% |
| EGAD D2 | 32.5 | 482 | 0.70 | 0.85 | 0.68 | 10/10 | 6/8 | 0 | +1% | +13% | +11% | +23% |
| EGAD D3 | 20.0 | 555 | 0.50 | 0.72 | 0.72 | 7/10 | 5/9 | 0 | +51% | +77% | +60% | +89% |
| EGAD D4 | 23.5 | 474 | 0.80 | 0.78 | 0.72 | 10/10 | 8/8 | 0 | -0% | +22% | +3% | +25% |
| EGAD D5 | 20.0 | 516 | 0.68 | 0.68 | 0.68 | 10/10 | 3/10 | 0 | +10% | +27% | +9% | +25% |
| EGAD D6 | 20.6 | 287 | 0.85 | 0.85 | 0.88 | 10/10 | 4/5 | 0 | +0% | +9% | -6% | +4% |
| EGAD E0 | 22.1 | 1270 | 0.00 | 0.00 | 0.03 | 0/10 | 0/20 | 0 | +1048% | +1598% | +∞ | +∞ |
| EGAD E1 | 23.8 | 318 | 0.85 | 0.75 | 0.80 | 7/10 | 4/4 | 0 | +13% | +45% | -5% | +23% |
| EGAD E2 | 20.0 | 327 | 0.68 | 0.55 | 0.80 | 4/10 | 5/5 | 0 | +20% | +46% | +24% | +55% |
| EGAD E3 | 20.0 | 628 | 0.82 | 0.62 | 0.80 | 10/10 | 7/10 | 0 | +16% | +36% | +112% | +146% |
| EGAD E4 | 20.0 | 474 | 0.65 | 0.33 | 0.70 | 7/10 | 5/8 | 0 | +25% | +35% | +127% | +147% |
| EGAD E5 | 22.7 | 678 | 0.65 | 0.65 | 0.68 | 10/10 | 9/12 | 0 | +12% | +42% | +7% | +37% |
| EGAD E6 | 21.8 | 458 | 0.80 | 0.75 | 0.72 | 9/10 | 4/8 | 0 | -17% | +6% | -9% | +19% |
| EGAD F1 | 26.3 | 532 | 0.75 | 0.55 | 0.80 | 10/10 | 9/10 | 0 | +4% | +26% | +13% | +41% |
| EGAD F2 | 20.0 | 230 | 0.90 | 0.95 | 0.97 | 9/10 | 2/4 | 0 | +8% | +9% | -0% | +1% |
| EGAD F3 | 21.5 | 580 | 0.80 | 0.55 | 0.82 | 9/10 | 8/10 | 0 | +11% | +21% | +69% | +83% |
| EGAD F4 | 20.0 | 433 | 0.78 | 0.70 | 0.80 | 10/10 | 6/7 | 0 | +8% | +15% | +9% | +16% |
| EGAD F5 | 20.0 | 573 | 0.60 | 0.50 | 0.70 | 8/10 | 7/11 | 1 | +8% | +31% | +47% | +84% |
| EGAD F6 | 20.0 | 1068 | 0.30 | 0.17 | 0.33 | 1/10 | 1/18 | 0 | +60% | +152% | +138% | +277% |
| EGAD G0 | 20.0 | 864 | 0.55 | 0.25 | 0.57 | 8/10 | 5/14 | 5 | +47% | +84% | +492% | +630% |
| EGAD G2 | 20.0 | 621 | 0.55 | 0.38 | 0.53 | 4/10 | 3/11 | 0 | +22% | +91% | +63% | +161% |
| YCB Banana | 66.0 | 130 | 0.97 | 0.93 | 0.97 | 9/10 | – | 0 | +0% | +3% | -6% | -2% |
| YCB FoamBrick | 28.0 | 718 | 0.62 | 0.47 | 0.65 | 9/10 | 11/12 | 0 | +5% | +9% | +75% | +80% |
| YCB GelatinBox | 97.0 | 302 | 0.97 | 0.75 | 0.97 | 10/10 | 2/4 | 2 | +0% | -2% | +54% | +51% |
| YCB MediumClamp | 59.0 | 171 | 1.00 | 0.90 | 1.00 | 10/10 | 1/1 | 0 | +0% | -2% | +12% | +10% |
| YCB Scissors | 82.0 | 517 | 0.82 | 0.25 | 0.78 | 10/10 | 11/11 | 0 | +1% | +48% | +128% | +245% |
| YCB Strawberry | 18.0 | 155 | 0.85 | 0.80 | 0.85 | 10/10 | 1/1 | 0 | +0% | -2% | +12% | +10% |

Notes:
- **EGAD E0 was never grasped:**
  - 0 of 40 first attempts by H and 0 of 40 by L; O succeeded 1 of 40.
  - The hand-placed grasp succeeded 0 of 10 times on the initial scene and 0 of 20 after failures.
  - It passed the screen because the hand-placed band search found a band, and screening executes no grasp.
  - Under the ceiling, the edge model succeeds at 0.975 on E0's post-failure states, so E0's per-object gain is very large: industrial (a) +1,048%, and infinite on the light robot.
  - **Its share of the pooled gain is small.** Without E0, the ceiling gains fall by only 1.8–3.4 points, and no gate verdict changes (**post hoc**, §3.11). An earlier version of this report said E0 contributes a large share; that was wrong.
- **Large gains on other objects:** large per-object gains also appear where first-attempt success is low. Examples: EGAD G0 on the light robot, (a) +492%, where L's first attempt succeeded 0.25; and EGAD B0 on the industrial robot, (a) +88%, first H 0.50.
- **Only 2 of EGAD's 7 hardest-to-grasp shapes (row G) qualified:** G0 and G2. G1 and G3–G6 had a band on fewer than 8 of 10 screening placements.
- **Error rows** are on EGAD G0 (5), YCB gelatin box (2) and EGAD F5 (1).
- **Saved states** per object and per attempt are in `per_object.csv`.

---

## 3. Post hoc, descriptive checks (owner, 2026-12-24)

The owner asked for these after the frozen result was seen. They are descriptive and not pre-registered, and the frozen result in sections 1 and 2 stays the main one.
- Every script imports the frozen analysis functions unchanged, and they ran one at a time under the 75/70 °C pause.
- The only addition to the frozen comparisons is O against HHH. It is added at run time, and every frozen interval is reproduced alongside it (checked).

| Set | Sections | Script → output | Time (IST) |
|---|---|---|---|
| First | 3.1, 3.2 | `scripts/q3_posthoc_hand_placed.py` → `results/q3-posthoc-hand-placed/` | 13:00:50 to 13:04:02 |
| Second | 3.3–3.5 | `scripts/q3_posthoc_measured_rates.py` → `results/q3-posthoc-measured-rates/` | 13:18:56 to 13:20:12 |
| Third | 3.6–3.9, 3.11 | `scripts/q3_posthoc_offload_e0.py` → `results/q3-posthoc-offload-e0/` | 13:39:13 to 13:45:02 |
| Fourth | 3.10 | `scripts/q3_posthoc_light_battery.py` → `results/q3-posthoc-light-battery/` | 13:45:17 to 13:47:07 |
| Fifth | 3.9, 3.10 (re-selected R) | `scripts/q3_posthoc_gpu_reselected.py` → `results/q3-posthoc-gpu-reselected/` | 13:48:15 to 13:48:57 |

### 3.1 Hand-placed success after failures, three ways

The table gives two 95% intervals:
- Wilson: a binomial interval that ignores the clustering of states within scenes and objects.
- Cluster: percentile, resampling objects then scenes, the frozen two-stage scheme, B = 20,000.

| Version | Success / states | Rate | Wilson 95% | Cluster 95% | Gate with 0.612-type rate on every edge attempt: industrial (a), (b); light (a), (b) |
|---|---|---|---|---|---|
| As frozen (8 error rows count as failures) | 232 / 379 | 0.612 | 0.562 to 0.660 | 0.499 to 0.727 | no, no; **yes**, no |
| The 8 error rows excluded | 232 / 371 | 0.625 | 0.575 to 0.673 | 0.509 to 0.741 | no, no; **yes**, no |
| EGAD G0 excluded (with its 5 error rows; the other 3 still count as failures) | 227 / 365 | 0.622 | 0.571 to 0.670 | 0.504 to 0.739 | no, no; **yes**, no |

**The gate at this rate does not change between the versions.**
- For the two new versions, the gate was recomputed with the frozen functions and settings: edge success changed, trees frozen.
- Industrial (a) estimate +8.4%, +8.7% and +8.7%, with Holm lower bounds +0.5%, +0.8% and +0.7%: never above 3%.
- Light (a) estimate +26.4%, +26.7% and +26.6%, with Holm lower bounds +6.8%, +7.1% and +7.0%: always passes.
- Industrial (b) and light (b) fail in every version.
- These versions apply the post-failure rate to first attempts too, which understates (b) (1.1). Section 3.3 fixes that.

### 3.2 The 8 error rows

Each error row is a hand-placed grasp that raised `RuntimeError('no graspable band found for <object>')`.
- Node 10 is the hand-placed grasp after an H first attempt failed; node 19 is after an L first attempt failed.
- "Network options" are H, L, Hm20, Lm20, Hm10, Lm10, Hm30 and Lm30 from the same fork-restored state. That state is the same scene after the same failed first attempt.

| Object | Placement seed | Node | First attempt that failed | Did any network option succeed from the same state? |
|---|---|---|---|---|
| EGAD F5 | 2002 | 19 | L | **yes**, all 8 options: H 4/4, Hm20 4/4, Hm10 2/2, Hm30 2/2, Lm20 2/4, L 1/4, Lm10 1/2, Lm30 1/2 |
| EGAD G0 | 2000 | 10 | H | **yes**: H 1/4, Hm20 2/4 |
| EGAD G0 | 2001 | 10 | H | **yes**: H 2/4, L 1/4, Hm10 1/2, Hm30 1/2 |
| EGAD G0 | 2002 | 10 | H | no, 0 of 28 |
| EGAD G0 | 2007 | 19 | L | no, 0 of 28 |
| EGAD G0 | 2009 | 19 | L | **yes**: H 2/4, Hm20 2/4, Hm30 1/2 |
| YCB gelatin box | 2002 | 10 | H | no, 0 of 28 |
| YCB gelatin box | 2007 | 19 | L | no, 0 of 28 |

The error times (UTC): the YCB rows on 2026-12-23 at 10:57 and 11:09, and the EGAD rows on 2026-12-24 between 03:06 and 04:58.

### 3.3 Gate with the edge model at both measured rates

This is the version with 0.842 on first attempts and 0.612 on attempts 2 and 3, asked for in the owner's third request, item 5. It was first added in `e8e004a`.

This version uses 0.842 on edge first attempts (404/480) and 0.612 on edge attempts 2–3 (232/379).
- It uses the frozen functions and settings: cond bootstrap B = 50,000, full bootstrap B = 2,000, and the closed-form check on 300 extra seeds, which passed on both robots.
- It sets `edge_first = 0.842` and `edge_e = 0.612`, the same mechanism as the frozen "0.842 first, 0.975 after" version.
- Policies are re-selected on the selection half at these rates, as in every frozen version.

| Robot | Way | Policy vs R | Estimate | 95% (corrected) | Full bootstrap 95% | Holm lower | Holm upper | Conservative | Passes |
|---|---|---|---|---|---|---|---|---|---|
| Industrial | (a) | EaOEE\|H vs H-L-Hm20 | +8.4% | +1.6% to +17.2% | +1.6% to +27.4% | +1.6% | +19.7% | +6.9% | no |
| Industrial | (b) | Eall2\|H vs H-L-Hm20 | +17.5% | +6.1% to +32.8% | +6.7% to +38.2% | +5.0% | +36.4% | +15.8% | **yes** |
| Light | (a) | EaOEE\|H-L vs L-L-L | +26.4% | +10.0% to +47.7% | +8.4% to +39.1% | +7.4% | +50.2% | +21.4% | **yes** |
| Light | (b) | Eall3\|L vs L-L-L | +37.6% | +19.2% to +62.7% | +20.5% to +53.8% | +15.7% | +62.7% | +32.1% | **yes** |

- **Decision by the frozen rule at these rates:** both robots reach Step 4. The industrial robot gets there only through (b), so A2 is its best possible outcome.
- **At these rates:**
  - E_after vs O: industrial +3.0% (+0.2% to +7.1%); light +3.8% (+0.6% to +8.6%).
  - H5, E_after vs E_all: industrial −7.7% (−13.9% to −1.6%); light −8.1% (−14.5% to −1.9%).
- **Same assumption as before:** like every edge version, this one applies one pooled rate to every scene, so an attempt-3 edge call after an edge failure also succeeds at 0.612 (1.4, 1.5).

### 3.4 The hand-placed grasp is not a true upper limit

The hand-placed grasp is compared with the networks from the same states:
- **Initial scenes:** the hand-placed grasp (node 53) against the first attempts of H, L and O, 12 trials per scene.
- **Post-failure states:** the hand-placed grasp (nodes 10/19) against the 8 network options from the same fork-restored state, 24 trials per state.

| Group | States | Hand-placed success (Wilson 95%; cluster 95%) | States where hand-placed failed | …of which a network succeeded (Wilson 95%) | Network success at those states (trials) |
|---|---|---|---|---|---|
| **Initial, YCB** | 60 | 58 (0.967; 0.886 to 0.991; 0.900 to 1.000) | 2 | 2 (1.00; 0.34 to 1.00) | 23 / 24 |
| **Initial, EGAD** | 420 | 346 (0.824; 0.784 to 0.857; 0.738 to 0.898) | 74 | 63 (0.85; 0.75 to 0.91) | 443 / 888 |
| Initial, all | 480 | 404 (0.842; 0.806 to 0.872) | 76 | 65 (0.86; 0.76 to 0.92) | 466 / 912 |
| **After failure, YCB** | 29 | 26 (0.897; 0.736 to 0.964; 0.625 to 1.000) | 3 (2 errors) | 1 (0.33; 0.06 to 0.79) | 8 / 72 |
| **After failure, EGAD** | 350 | 206 (0.589; 0.536 to 0.639; 0.471 to 0.708) | 144 (6 errors) | 115 (0.80; 0.73 to 0.86) | 1,042 / 3,456 |
| After failure, all | 379 | 232 (0.612; 0.562 to 0.660; 0.499 to 0.727) | 147 (8 errors) | 116 (0.79; 0.72 to 0.85) | 1,050 / 3,528 |

**The hand-placed grasp is not a true upper limit on grasp success.**
- ~~Where it failed, a network often succeeded from the same state: on 65 of 76 initial scenes and 116 of 147 post-failure states.~~
  - **Correction (2026-12-24, post hoc): per try, not per state (corrected 2026-12-24): the hand-placed grasp had 1 try per state (it is computed from the noise-free view, so one try gives its outcome); the networks had 24 tries per post-failure state (8 options × 4 or 2 noise repeats) and 12 per initial scene. Where the hand-placed grasp failed, the networks succeeded on 1,050 of 3,528 tries (0.30 per try) at the 147 post-failure states and 466 of 912 (0.51 per try) at the 76 initial scenes. Over all 379 post-failure states the hand-placed grasp succeeds 0.612 per try, the networks 0.34–0.50 per try (frozen §6 estimates). So it is better per try on average, but a state where it fails is not ungraspable: it is a reference, not a strict upper limit. The earlier "116 of 147 states" counted any success in 24 tries against 1, and is withdrawn.** The table's "…of which a network succeeded" column has the same problem and is kept only as frozen post hoc output.
- So its measured rates (0.842 and 0.612) do not bound what a stronger edge model could reach. They do not show that 0.975 is reachable either.
- On YCB objects the hand-placed grasp is close to Phase 1's level on initial scenes (0.967, against 117/120). On EGAD shapes it is much lower, especially after failures (0.589).

Per object:

| Object | Initial: hand-placed | Initial: hand-placed failed, a network succeeded | After failure: hand-placed | After failure: hand-placed failed, a network succeeded |
|---|---|---|---|---|
| YCB Banana | 9/10 | 1 of 1 | – | – |
| YCB FoamBrick | 9/10 | 1 of 1 | 11/12 | 1 of 1 |
| YCB GelatinBox | 10/10 | – | 2/4 | 0 of 2 (2 errors) |
| YCB MediumClamp | 10/10 | – | 1/1 | – |
| YCB Scissors | 10/10 | – | 11/11 | – |
| YCB Strawberry | 10/10 | – | 1/1 | – |
| EGAD A0 | 6/10 | 4 of 4 | 1/3 | 2 of 2 |
| EGAD A1 | 9/10 | 1 of 1 | 8/10 | 1 of 2 |
| EGAD A2 | 10/10 | – | 1/4 | 3 of 3 |
| EGAD A3 | 10/10 | – | 4/5 | 1 of 1 |
| EGAD A4 | 10/10 | – | 4/7 | 2 of 3 |
| EGAD A5 | 9/10 | 1 of 1 | 3/6 | 1 of 3 |
| EGAD A6 | 10/10 | – | 4/8 | 3 of 4 |
| EGAD B0 | 3/10 | 7 of 7 | 8/13 | 5 of 5 |
| EGAD B1 | 8/10 | 2 of 2 | 4/6 | 2 of 2 |
| EGAD B2 | 10/10 | – | 3/3 | – |
| EGAD B3 | 10/10 | – | 9/9 | – |
| EGAD B4 | 10/10 | – | 5/5 | – |
| EGAD B5 | 9/10 | 1 of 1 | 7/10 | 3 of 3 |
| EGAD B6 | 9/10 | 1 of 1 | 8/9 | 1 of 1 |
| EGAD C0 | 10/10 | – | 5/6 | 1 of 1 |
| EGAD C2 | 8/10 | 2 of 2 | 2/8 | 6 of 6 |
| EGAD C3 | 8/10 | 2 of 2 | 7/7 | – |
| EGAD C4 | 10/10 | – | 4/6 | 2 of 2 |
| EGAD C5 | 10/10 | – | 7/8 | 1 of 1 |
| EGAD C6 | 9/10 | 1 of 1 | 1/2 | 1 of 1 |
| EGAD D0 | 6/10 | 4 of 4 | 3/15 | 12 of 12 |
| EGAD D1 | 9/10 | 1 of 1 | 7/8 | 1 of 1 |
| EGAD D2 | 10/10 | – | 6/8 | 0 of 2 |
| EGAD D3 | 7/10 | 3 of 3 | 5/9 | 4 of 4 |
| EGAD D4 | 10/10 | – | 8/8 | – |
| EGAD D5 | 10/10 | – | 3/10 | 7 of 7 |
| EGAD D6 | 10/10 | – | 4/5 | 1 of 1 |
| EGAD E0 | 0/10 | 1 of 10 | 0/20 | 6 of 20 |
| EGAD E1 | 7/10 | 3 of 3 | 4/4 | – |
| EGAD E2 | 4/10 | 6 of 6 | 5/5 | – |
| EGAD E3 | 10/10 | – | 7/10 | 1 of 3 |
| EGAD E4 | 7/10 | 3 of 3 | 5/8 | 2 of 3 |
| EGAD E5 | 10/10 | – | 9/12 | 3 of 3 |
| EGAD E6 | 9/10 | 1 of 1 | 4/8 | 4 of 4 |
| EGAD F1 | 10/10 | – | 9/10 | 1 of 1 |
| EGAD F2 | 9/10 | 1 of 1 | 2/4 | 2 of 2 |
| EGAD F3 | 9/10 | 1 of 1 | 8/10 | 2 of 2 |
| EGAD F4 | 10/10 | – | 6/7 | 1 of 1 |
| EGAD F5 | 8/10 | 2 of 2 | 7/11 | 4 of 4 (1 error) |
| EGAD F6 | 1/10 | 7 of 9 | 1/18 | 17 of 17 |
| EGAD G0 | 8/10 | 2 of 2 | 5/14 | 5 of 9 (5 errors) |
| EGAD G2 | 4/10 | 6 of 6 | 3/11 | 7 of 8 |

### 3.5 Repeat effect, switching and masking, with intervals for every term

**Estimators** (§6 for the same network; the extension to other options was defined after the results were seen):
- **Post-failure success** r_o is the frozen failure-weighted estimator.
- **Same network** (H after H, L after L, and their masked variants): the frozen unbiased scene-difficulty prediction.
- **Switching** (the other network, and its masked variants): the other network's first-attempt success on the same scenes, weighted by the failing network's estimated failure probability.
- **Hand-placed:** its initial-scene success, weighted the same way.
- **Intervals:** the frozen two-stage bootstrap with the frozen retry seeds, B = 50,000. The post-failure intervals equal the frozen `per_option_ci95`; the script checks this.

**After a GR-ConvNet (H) failure** (166 states):

| Option | Kind | First attempt of its network (95%) | After the failure (95%) | Predicted from scene difficulty (95%) | Effect of the failure (95%) |
|---|---|---|---|---|---|
| H | same network | 0.731 (0.670 to 0.787) | 0.402 (0.304 to 0.511) | 0.417 (0.333 to 0.507) | −0.016 (−0.122 to +0.086) |
| Hm20 | same, masked 20 mm | 0.731 | 0.421 (0.324 to 0.522) | 0.417 | +0.003 (−0.098 to +0.098) |
| Hm10 | same, masked 10 mm | 0.731 | 0.359 (0.262 to 0.468) | 0.417 | −0.059 (−0.155 to +0.033) |
| Hm30 | same, masked 30 mm | 0.731 | 0.375 (0.271 to 0.490) | 0.417 | −0.043 (−0.154 to +0.065) |
| L | switch | 0.652 (0.584 to 0.717) | 0.385 (0.266 to 0.516) | 0.573 (0.433 to 0.723) | **−0.189 (−0.331 to −0.060)** |
| Lm20 | switch, masked 20 mm | 0.652 | 0.372 (0.258 to 0.500) | 0.573 | −0.201 (−0.334 to −0.085) |
| Lm10 | switch, masked 10 mm | 0.652 | 0.340 (0.230 to 0.464) | 0.573 | −0.233 (−0.379 to −0.103) |
| Lm30 | switch, masked 30 mm | 0.652 | 0.359 (0.246 to 0.482) | 0.573 | −0.214 (−0.358 to −0.088) |
| Hand-placed | — | 0.842 (0.765 to 0.908) | 0.545 (0.380 to 0.733) | 0.698 (0.525 to 0.875) | −0.152 (−0.297 to −0.017) |

**After a GG-CNN2 (L) failure** (213 states):

| Option | Kind | First attempt of its network (95%) | After the failure (95%) | Predicted from scene difficulty (95%) | Effect of the failure (95%) |
|---|---|---|---|---|---|
| L | same network | 0.652 (0.584 to 0.717) | 0.431 (0.336 to 0.536) | 0.313 (0.244 to 0.394) | +0.117 (+0.020 to +0.217) |
| Lm20 | same, masked 20 mm | 0.652 | 0.411 (0.325 to 0.506) | 0.313 | +0.098 (+0.005 to +0.190) |
| Lm10 | same, masked 10 mm | 0.652 | 0.429 (0.324 to 0.541) | 0.313 | +0.115 (+0.013 to +0.220) |
| Lm30 | same, masked 30 mm | 0.652 | 0.403 (0.301 to 0.515) | 0.313 | +0.090 (−0.014 to +0.197) |
| H | switch | 0.731 (0.670 to 0.788) | 0.473 (0.364 to 0.586) | 0.679 (0.555 to 0.794) | **−0.205 (−0.319 to −0.101)** |
| Hm20 | switch, masked 20 mm | 0.731 | 0.480 (0.374 to 0.587) | 0.679 | −0.199 (−0.307 to −0.099) |
| Hm10 | switch, masked 10 mm | 0.731 | 0.498 (0.389 to 0.610) | 0.679 | −0.180 (−0.286 to −0.084) |
| Hm30 | switch, masked 30 mm | 0.731 | 0.460 (0.351 to 0.574) | 0.679 | −0.219 (−0.341 to −0.108) |
| Hand-placed | — | 0.842 (0.765 to 0.908) | 0.591 (0.457 to 0.726) | 0.762 (0.613 to 0.900) | −0.170 (−0.278 to −0.070) |

Intervals on the masked rows' first-attempt and predicted columns are those of the unmasked row above.

What this shows, descriptively:
- **The network that just failed** does as well as scene difficulty predicts (H) or better (L), masked or not, **on average**.
  - **Correction (2026-12-24, post hoc):** for H this average hides −16 points near a wall and +21 points away from the walls (`wall_effect_result.md` §3).
- **Every other option** does worse at the post-failure state than its success on the same scenes' initial state predicts, by about 15–23 points. That holds for the other network, masked or not, and for the hand-placed grasp.
- **A possible reading:** the failed attempt changes the scene (80.5% of failures moved the object), and what made another method succeed on the initial scene often does not survive that change.
  - **Update (2026-12-24, post hoc):** the change that matters is mostly **where the object ends**. Within 50 mm of a wall (40% of states), every option does 31–39 points worse than on the object's other placements. Away from the walls, every option does 1–7 points worse (`wall_effect_result.md` §1). This pattern was not pre-registered, and the switching prediction is an estimator chosen after the results were seen.

### 3.6 The light robot's gain at the measured rates, split (third request, item 1)

The rates here are 0.842 on first attempts and 0.612 after failures (3.3). Gain (a) splits into two factors, which multiply (1.217 × 1.038 = 1.263):
- **Offloading alone:** O against R. This does not involve the edge model.
- **The edge model after failures:** E_after against O.

Intervals are 95% (corrected), from the cond bootstrap.

| Robot | (a) E_after vs R | = O vs R (offloading alone) | × E_after vs O (edge model after failures) |
|---|---|---|---|
| Light | +26.4% (+10.0% to +47.7%) | +21.7% (+5.5% to +41.9%) | +3.8% (+0.6% to +8.6%) |
| Industrial | +8.4% (+1.6% to +17.2%) | +5.3% (−1.2% to +12.3%) | +3.0% (+0.2% to +7.1%) |

**Most of the light robot's pass comes from offloading GR-ConvNet's first attempt (O), not from the edge model after failures.**
- The edge model adds +3.8% on top of O.
- O's own gain over R comes mostly from GR-ConvNet's higher grasp success compared with GG-CNN2. Offloading makes that success affordable on this robot (3.8).

### 3.7 O against HHH as well as against R (third request, item 2)

The selected R did worse than HHH on both robots (1.3), so O is also compared with HHH. O|H-H-H offloads exactly HHH's sequence.

| Robot | O vs R | O vs HHH | O\|H-H-H vs HHH (same sequence) |
|---|---|---|---|
| Industrial | +5.3% (−1.2% to +12.3%) | +3.8% (−2.0% to +9.8%) | +2.3% (point estimate) |
| Light | +21.7% (+5.5% to +41.9%) | **+16.9% (+9.9% to +24.0%)** | +15.8% (+9.5% to +22.1%) |

- O is O|H-Hm20 on both robots. R is H-L-Hm20 on the industrial robot and L-L-L on the light robot.
- Intervals are 95% (corrected), from the frozen cond bootstrap.
- O vs HHH was added to the frozen comparison list at run time. Every frozen interval was reproduced exactly alongside it (checked in the script).

### 3.8 O's gain by cause (third request, item 4)

**Both robots' shifts end because the battery runs out**: the industrial robot's at 5.9 h and the light robot's at 4.3–4.9 h of the 8 h shift.

**Recharging during the shift is not modelled.**
- A run ends when the shift time is up or the one battery charge is used: `sim/scene_tree.py:335`.
- The closed form uses min(T / time, E0 / energy): line 562.
- So "items per shift" here are items per battery charge, and energy per delivered item decides them.

Method:
- Policies are held at the frozen selection.
- Simulator point estimates on the 30 evaluation shift seeds.
- Causes are switched off one at a time, cumulatively:
  1. O's grasp success set to H's.
  2. GPU wake time set to 0.
  3. GPU power set to 0: awake 7 W, sleep 1.1 W, inference 23 W.
- Swapping steps 2 and 3 changes no result by more than 0.1 point.

**Light robot:**

| Step | O vs HHH | O vs L-L-L |
|---|---|---|
| As measured | +16.9% | +21.7% |
| O's grasp success set to H's | +14.5% (−2.4) | +19.2% (−2.5) |
| + GPU wake time 0 | +14.5% (0.0) | +19.3% (+0.1) |
| + GPU power 0 | **+1.2% (−13.3)** | **+19.6% (+0.3)** |

- **Against HHH, the gain is mostly GPU power: 13.3 of 16.9 points.**
  - Under HHH the GPU is used every few seconds, so it never reaches the 30 s idle timeout. It stays awake for the whole 4.30 h, with one wake per shift, drawing 7 W idle plus 23 W per inference.
  - Under O it is awake for 0.06 h.
  - So HHH's battery runs out at 4.30 h against 4.87 h for O. Energy per delivered item is 1,364 J against 1,167 J.
  - **Wake-up time contributes nothing:** HHH wakes the GPU once per shift and O about 3 times.
  - O's slightly better measured grasp success (first attempt 0.751 against 0.731) gives 2.4 points.
  - The last 1.2 points are mostly the retry sequence, since O|H-Hm20 stops after 2 attempts. Offloading HHH's own sequence (O|H-H-H) leaves +0.5% at the last step.
- **Against L-L-L, the gain is mostly grasp success.**
  - With GPU costs removed it is still +19.6%. GPU power hardly matters here, because neither policy keeps the GPU awake.
  - At that step, GR-ConvNet on the robot (HHH) beats L-L-L by +18.2%, and O|H-H-H beats it by +18.8%. That is the difference between GR-ConvNet and GG-CNN2.
  - As measured, O needs 1.41 attempts per delivered item against L-L-L's 1.88, and abandons 18.1% of items against 22.3%.
  - O's own success advantage over on-robot GR-ConvNet adds 2.5 points.
- **The owner's expectation holds:** against HHH, mostly GPU power; against L-L-L, mostly grasp success.
  - One qualification: L-L-L is R only because GPU power makes on-robot GR-ConvNet expensive.
  - When that is cheap, or the shift ends by time, the rule picks a GR-ConvNet R, and O's gain falls to +3.6% to +8.1% (3.9, 3.10).

**Industrial robot** (no separately powered GPU):
- O vs HHH is +3.8% and O vs R is +5.3%.
- O's grasp success accounts for 2.2 points of each. Wake time and GPU power account for nothing.
- The rest (+1.6% and +3.1%) comes from the retry sequences: O|H-H-H vs HHH is +0.5% once grasp success is equalised.

### 3.9 Light robot: GPU inputs (third request, item 3)

Inputs and their sources, from `sim/params.py`:

| Input | Value | Source |
|---|---|---|
| Wake time | 3.5 s | **NVIDIA developer forum post** about the Jetson Orin *Nano*: entering and leaving SC7 took about 3–4 s. Applying it to the AGX Orin is an assumption |
| Awake (idle) power | 7 W | **NVIDIA developer forum**: one user's measurement of an AGX Orin 64 GB |
| Sleep power | 1.1 W | **NVIDIA developer forum**: Orin devkit in SC7, module plus carrier |
| Inference power | 23 W | **assumption**: the 30 W power-mode budget minus the forum's 7 W idle figure |
| Idle timeout | 30 s | **assumption** |
| The GPU can sleep at all (gating) | yes | **assumption** |
| GR-ConvNet latency on the Orin | 0.05 s | **assumption** (2.5× a desktop GPU); not varied |

Method:
- Each input was set to half and to double its value.
- Policies were held at the frozen selection, plus O|H-H-H. Selection was not rerun because, with the idle timeout halved, the frozen selection code cannot pick a conservative R (§4, item 15).
- Intervals are 95% (corrected), from the frozen cond bootstrap rebuilt for the fixed policies. At the base values it reproduces the frozen O-vs-R interval exactly.
- "R the rule would pick" comes from the tuning half under the same inputs.
- "Least favourable" takes, for each input, whichever of half or double gave the smaller gain in the one-at-a-time runs.

| Run | O vs L-L-L | O vs HHH | HHH's battery runs out at | HHH 95th-percentile latency | R the rule would pick |
|---|---|---|---|---|---|
| Base values | +21.7% (+5.5 to +41.9) | +16.9% (+9.9 to +24.0) | 4.30 h | 0.06 s | L-L-L |
| Wake time ×0.5 / ×2 | +21.8% / +21.7% | +16.9% / +16.8% | 4.30 h | 0.06 s | L-L-L |
| Idle timeout ×0.5 (15 s) | +21.7% (+5.4 to +41.9) | **+31.9% (+23.9 to +40.3)** | 4.40 h | **3.98 s** (617 wakes) | L-L-L |
| Idle timeout ×2 (60 s) | +21.7% | +16.8% | 4.30 h | 0.06 s | L-L-L |
| Awake power ×0.5 (3.5 W) | +21.8% (+5.6 to +42.1) | **+8.8% (+2.3 to +15.3)** | 4.62 h | 0.06 s | L-L-L |
| Awake power ×2 (14 W) | +21.5% (+5.2 to +41.7) | **+32.8% (+24.8 to +40.9)** | 3.77 h | 0.06 s | L-L-L |
| Sleep power ×0.5 / ×2 | +21.8% / +21.7% | +18.4% / +14.1% | 4.30 h | 0.06 s | L-L-L |
| Inference power ×0.5 / ×2 | +21.7% / +21.7% | +16.8% / +17.1% | 4.30 h | 0.06 s | L-L-L |
| All least favourable to O vs L-L-L (every input ×2) | +21.3% (+5.1 to +41.4) | +29.6% (+21.8 to +37.5) | 3.77 h | 0.06 s | L-L-L |
| **All least favourable to O vs HHH** (wake ×2, timeout ×2, awake ×0.5, sleep ×2, inference ×0.5) | +21.8% (+5.5 to +42.0) | **+6.1% (−0.3 to +12.5)** | 4.62 h | 0.06 s | **H-L-Hm20** |

- **O against L-L-L hardly depends on the GPU inputs** (+21.3% to +21.8%), because neither policy keeps the GPU awake.
- **O against HHH depends mainly on the awake power and the idle timeout.**
  - The awake power is one forum user's measurement. Across its range here the gain runs from +8.8% to +32.8%.
  - The idle timeout is an assumption. Halved, it makes HHH's GPU sleep between attempts and wake 617 times a shift, which breaks the 1 s latency limit.
- **Where R changes** (last row), the frozen procedure was run again at those inputs (fifth set, `results/q3-posthoc-gpu-reselected/`):
  - R = H-L-Hm20.
  - **O vs R: +8.1% (+0.9% to +15.8%).** O vs HHH: +6.1% (−0.3% to +12.5%).
  - Light (a) at the ceiling: +18.6% (+9.6% to +30.8%). E_after vs O: +9.8%.

### 3.10 Light robot: base draw, battery, shift length and the GG-CNN2 burst (fourth request)

Sources:
- **Base draw 43.2 W:** calculated as 216 Wh / 5 h, from the Stretch 3 product page's 5 h runtime under light CPU load.
- **Battery 216 Wh:** the Stretch 3 battery guide (two 12 V AGM batteries, 18 Ah), as cited in an arXiv paper.
- **GG-CNN2 burst 20 W:** an assumption (a CPU burst on the NUC).
- **Shift length 8 h:** the scenario's choice.
- **Recharging during the shift is not modelled.**

Method:
- Each input was set to half and to double its value, with policies held at the frozen selection. Intervals are as in 3.9.
- "Ends by" says, for O / L-L-L / HHH, whether every evaluation shift ended because the battery was empty or because the shift time was up. Times in brackets are when the battery ran out.

| Run | O vs L-L-L | O vs HHH | Ends by (O / L-L-L / HHH) | R the rule would pick |
|---|---|---|---|---|
| Base values | +21.7% (+5.5 to +41.9) | +16.9% (+9.9 to +24.0) | battery / battery / battery (4.87, 4.87, 4.30 h) | L-L-L |
| Base draw ×0.5 (21.6 W) | +22.7% (+6.5 to +42.9) | +9.6% (+3.1 to +16.2) | time / time / battery (7.54 h) | L-L-L |
| Base draw ×2 (86.4 W) | +21.5% (+5.1 to +41.8) | +9.8% (+3.1 to +16.5) | battery / battery / battery (2.47, 2.47, 2.31 h) | L-L-L |
| Battery ×0.5 (108 Wh) | +21.5% (+5.1 to +41.8) | +16.7% (+9.6 to +23.9) | battery / battery / battery (2.44, 2.44, 2.15 h) | L-L-L |
| Battery ×2 (432 Wh) | +22.7% (+6.5 to +42.9) | **+3.3% (−2.8 to +9.5)** | time / time / time | **H-H-L** |
| Shift ×0.5 (4 h) | +21.4% (+5.1 to +41.7) | **+2.8% (−3.4 to +9.1)** | time / time / time | **H-L-Hm20** |
| Shift ×2 (16 h) | +21.8% (+5.5 to +41.9) | +16.9% (+9.9 to +24.0) | battery / battery / battery (as base) | L-L-L |
| GG-CNN2 burst ×0.5 / ×2 (10 / 40 W) | +21.7% / +21.8% | +16.9% / +16.9% | battery (as base) | L-L-L |

- **The GG-CNN2 burst has no effect, as the owner expected.** It lasts 0.03 s per attempt.
- **Where R changes**, the frozen procedure was run again (fifth set):
  - 4 h shift: R = H-L-Hm20, and **O vs R is +5.4% (−1.6% to +12.9%)**.
  - 432 Wh battery: R = H-H-L, and **O vs R is +3.6% (−2.5% to +9.7%)**.
  - Light (a) at the ceiling: +15.9% (+7.1% to +27.8%) and +13.8% (+5.9% to +24.4%).

**Where O's gain crosses 3%.** Each input was varied over a grid with policies held fixed, using simulator point estimates; where the gain crossed 3%, 8 bisection steps located the crossing. Details are in `posthoc4.json`, part B.

| Varied | Range | O vs L-L-L | O vs HHH |
|---|---|---|---|
| Base draw | 5–400 W | +20.8% to +23.0%; never below 3% | **Never below 3%.** Lowest +3.3%, at 15 W or less, where every shift ends by time. It jumps to +22% at 25 W, once HHH starts to end by battery, then falls slowly as the GPU's share of power shrinks (+4.1% at 400 W) |
| Battery | 25–2,000 Wh | +21.1% to +22.7%; never below 3% | **Never below 3%.** +16.4% to +17.5% up to 350 Wh, where all end by battery. +3.9% at 400 Wh, where O ends by time and HHH just by battery, at 7.96 h. +3.3% from 500 Wh up, where all end by time |
| Shift length | 0.5–24 h | +21.2% to +23.3%; never below 3% | +16.9% from 5 h up, where all end by battery. +8.1% at 4.5 h and +14.2% at 4.75 h, where HHH ends by battery and O by time. **+2.4% to +3.6% at 4.25 h and below**, where all end by time |

Reading:
- **O's gain over HHH is about 3% whenever every policy's shift ends by time.** It is large only while HHH's battery runs out before the shift ends.
- With base values, that boundary is a shift of about 4.25 h. The bisection put the drop below 3% at 4.23 h, just under HHH's 4.30 h battery life.
- The other two 3% crossings it found, at 0.72 h and 2.0 h, are noise: for shorter shifts the gain stays near 3% (+2.4% to +3.6%) throughout.
- **O's gain over L-L-L never falls below 3%,** but L-L-L is not the R the rule picks once the shift ends by time (above).

### 3.11 The main comparisons without EGAD E0 (third request, item 6)

EGAD E0, which was never grasped, was removed from every row in both halves, leaving 47 objects and 21,685 rows. Everything was rerun with the frozen functions:
- Policies were re-selected.
- The time model was rebuilt from the remaining rows.
- The hand-placed rates were recomputed: 404/470 = 0.860 on first attempts and 232/359 = 0.646 after failures.

Cells give the estimate, the [Holm lower, Holm upper] interval and the result:

| Robot | Way | Ceiling, all 48 | Ceiling, without E0 | Measured rates, all 48 (0.842 / 0.612) | Measured rates, without E0 (0.860 / 0.646) |
|---|---|---|---|---|---|
| Industrial | (a) | +14.4% [+6.2, +28.5] pass | +12.6% [+6.0, +22.9] pass | +8.4% [+1.6, +19.7] fail | +8.0% [+2.1, +16.9] fail |
| Industrial | (b) | +33.0% [+17.9, +54.5] pass | +30.2% [+17.5, +46.5] pass | +17.5% [+5.0, +36.4] pass | +17.2% [+6.1, +31.8] pass |
| Light | (a) | +33.7% [+14.3, +60.2] pass | +31.4% [+12.7, +55.3] pass | +26.4% [+7.4, +50.2] pass | +25.8% [+8.7, +48.6] pass |
| Light | (b) | +56.5% [+32.3, +85.1] pass | +53.1% [+32.2, +77.7] pass | +37.6% [+15.7, +62.7] pass | +37.2% [+17.1, +59.2] pass |

Other comparisons without E0, at the ceiling (95% corrected) unless stated:

| Comparison | Industrial | Light |
|---|---|---|
| H2, R vs HHH | −2.0% (−5.2 to +1.1); R becomes H-L-L | −4.7% (−18.0 to +9.5) |
| O vs R | +5.1% (−0.9 to +11.6) | +20.7% (+5.5 to +39.5); O becomes O\|H-L-Hm20 |
| O vs HHH | +3.1% (−2.4 to +8.6) | +15.0% (+8.5 to +21.8) |
| E_after vs O, ceiling | +7.1% | +8.9% |
| E_after vs O, measured rates | +2.8% (+0.4 to +6.1) | +4.3% (+0.6 to +9.0) |
| Break-even (a): +3% / +8% | 0.40 (0.32 to 0.67) / 0.66 | 0.19 or less / 0.19 or less |
| Break-even (b): +3% / +8% | 0.70 (0.62 to 0.78) / 0.75 | 0.575 (0.56 to 0.67) / 0.61 |

Repeat effect without E0:

| Network | First attempt | After its own failure | Effect of the failure itself (95%) |
|---|---|---|---|
| H | 0.747 | 0.429 | −0.023 (−0.135 to +0.085) |
| L | 0.665 | 0.457 | +0.124 (+0.020 to +0.227) |

**Correction.** An earlier version of section 2.7, and the third request, said E0 adds a large share of the ceiling gain. The numbers say otherwise:
- Removing E0 lowers the ceiling gains by only 1.8–3.4 points.
- No gate verdict changes, at the ceiling or at the measured rates.
- E0's per-object gain is huge (+1,048%) because R delivers almost none of its items. But E0 is 1 of 48 objects, so its share of the pooled gain is small.

---

## 4. Deviations from the plan

1. **Restore method.** `pybullet.saveState`/`restoreState` failed the restore check (Addendum 2). On the owner's decision it was replaced by `os.fork()` (Addendum 5). The fork method passed the check on 60 scenes, matching every row exactly (Addendum 6).
2. **EGAD source.** The QUT server was unreachable, so the meshes came from the copy in neugraspnet (Addendum 1). The licence statement was corrected to BSD 3-Clause (Addendum 5). The statement about not redistributing the meshes was corrected, and the 42 prepared objects are committed with the licence (Addendum 7).
3. **Object scale.** The pre-registered 8 cm rule qualified only 6 of 49 shapes (Addendum 3).
   - On the owner's decision, EGAD's own rule for this gripper was used, and screening seeds 1900–1909 were reused for a second screen (Addendum 5). That rule sets the longest side to 6 cm and the smallest side to at most 4.8 cm, at 400 kg/m³ with a 20 g floor.
   - 42 of 49 qualified.
   - The first screen was interrupted by me after 25 objects to inspect the meshes; the rerun reproduced those counts exactly (Addendum 3).
4. **EGAD labels.** I first read the letter as shape complexity. The owner corrected this: the letter is grasp difficulty and the number is complexity (Addendum 6).
   - A comment in `scripts/q3_prepare_egad.py:227` still says "complexity letter". It was left unchanged because the code is frozen.
   - No draw was needed, since exactly 42 qualified.
   - Limitation: only 2 of the 7 hardest-to-grasp shapes qualified.
5. **Measurements added before any trial, by the owner's decisions** (Addendum 5):
   - O measured as node 52, also run on the clutter scenes.
   - The hand-placed grasp on each initial scene as node 53.
   - Movement bins.
   - The closed-form check on 300 extra shift seeds instead of the 30 evaluation seeds. The 30-seed check would have failed on the light robot (section 2.6).
6. **Compute estimate.** It was corrected in v0.4 from 0.33 to 1.76 s per trial, and the wall time was estimated at 2–4 days. The actual time was 21 h 2 min for all 24,442 trials, under the 75/70 °C duty cycle.
7. **Results folder.** §11 names `results/q3-pilot-<hash>/`. The run used `results/q3-pilot/` and `results/q3-analysis-9f8628b/`, as set in Addendum 6; the manifest records the commits.
8. **Temperature.**
   - A first test run, before the pause existed, reached 85.2 °C (Addendum 4).
   - During the pilot, **15 progress readings were above 75 °C, peaking at 76.9 °C**. They are taken when a scene finishes. The trial code checks the 75 °C limit only before each trial, so a trial that is already running can push past it.
   - AC power stayed on throughout.
9. **Outcomes seen before the pilot**, all excluded from results: development seeds 1700–1799 and the failed restore check (Addendum 5).
10. **Environment.** trimesh 5.2.6 was installed for mesh preparation (Addendum 7).
11. **Pause rule.** The watcher's pause rule was changed after the trials started, by the owner's instruction, while no outcome had been seen (Addendum 8).
    - The rule was never met, and the run never paused.
    - The 8 error rows were kept and counted as lost.
12. **Clutter manifest.** The clutter stage's manifest line records commit `f09d3d2`. That was the branch head then: a commit that changed only STATUS after `502d0d5`. The trial code is identical, and `code_dirty` is false.
13. **Timestamps.**
    - STATUS once gave the screen's end as 15:30 and the update as 15:35; the true times were 15:19 and 15:20 (Addendum 6).
    - The headers of Addenda 6 and 7 said 15:45 instead of 15:40 (corrected in `d82cd0d`).
    - The STATUS pushed at the end of the trials said "12:50"; it was committed at 12:44.
14. **Reachable nodes without trials:** 4 (section 2.6). The plan expected none.
15. **Post hoc analyses.** Five sets of post hoc checks were added after the frozen result was seen, at the owner's request (section 3). They are labelled as such and change nothing in the frozen result. Two runs of the third set stopped before completing:
    - The first stopped because, with the GPU idle timeout halved, the frozen selection code finds no on-robot policy within the latency limit and cannot pick a conservative R. The GPU part was changed to hold policies fixed.
    - The second stopped on its own check: the rebuilt bootstrap matched the frozen O-vs-R interval only to within 0.0001. The cause was that the closed form's radio summary depends on which policies are simulated; the fix was to simulate the same set.
    - The fifth set's first run covered one case and was rerun with three.

## 5. Run record

| Item | Value |
|---|---|
| Trials (pilot stage) | 2026-12-23 15:40:41 → 2026-12-24 11:03:55 IST; 480 scenes; 22,955 trials; exit 0 |
| Trials (clutter stage) | 11:03:55 → **12:42:26 IST** (last trial); 30 scenes; 1,487 trials; exit 0 |
| Trials per pilot scene | median 46 (13 to 127) |
| Scene errors / error rows | 0 / 8 |
| Raw files | SHA-256 in `results/q3-pilot/trials_sha256.txt`, recorded 12:43 before any result was opened; read-only; backed up outside the repository (tar.gz `1d9b6008…7373`); pushed in `8586553` before the analysis ran |
| Inputs | re-hashed at 12:43 with `--compare`: **unchanged** (234 object files, 3 weight files, environment, EGAD tarball); `results/q3-pilot/inputs_after_trials/` |
| Code | trial code identical to `4864347`; analysis code identical to `9f8628b` |
| Frozen analysis | 12:45:02 → 13:00:12 IST, run once, exit 0 |
| Post hoc, first set | 13:00:50 → 13:04:02 IST |
| Post hoc, second set | 13:18:56 → 13:20:12 IST |
| Post hoc, third set | 13:39:13 → 13:45:02 IST (the runs that stopped early, at 13:35 and 13:38, are described in §4, item 15) |
| Post hoc, fourth set | 13:45:17 → 13:47:07 IST |
| Post hoc, fifth set | 13:48:15 → 13:48:57 IST (a first, one-case run at 13:47 was superseded) |

## 6. Limitations

- **The ceiling model is hypothetical** (§10).
  - All four gate tests pass only with its assumed 0.975 after failures.
  - The measured hand-placed rates (0.842 on initial scenes, 0.612 after failures) are well below it, and the hand-placed grasp is not an upper limit (3.4).
- **Every edge version assumes one constant success** for the edge model on every state, regardless of scene difficulty. That includes the break-even analysis and the measured-rate versions. No measured method behaves that way (1.2, 3.5).
- **EGAD E0, which no method ever grasped, is in the object set.** Removing it lowers the ceiling gains by only 1.8–3.4 points (3.11).
- **Both robots' shifts end because the battery runs out**, in the frozen scenario, and recharging during the shift is not modelled (3.8).
- **The light robot's offloading gains depend on its GPU and battery figures** (3.8–3.10). The GPU figures are forum posts or assumptions.
- **The object set under-represents hard shapes:** only 2 of EGAD's 7 hardest-to-grasp shapes are in it.
- **The switching and hand-placed predictions** in 3.5 come from an estimator defined after the results were seen.
- **What the simulation cannot show** (§10): PyBullet contact, rigid objects, synthetic depth noise, one gripper and one overhead camera. Absolute items per shift and energy rest on datasheet figures.
- **The perception setup limits every after-failure result** *(added 2026-12-24, post hoc; see the correction at the top and `crop_wall_result.md`).*
  - **The camera view:** the camera at 0.40 m never sees the walls, and GR-ConvNet sees only the central 224 × 224 crop.
  - **The effect:** objects that end near a wall are often partly out of view.
  - **What fixing it does:** fixing the crop and the camera view, and adding a wall check, removes most of the near-wall drop for GR-ConvNet.
