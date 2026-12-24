# Phase 2, Step 3 pilot report (C1)

**Pilot question:** after a failed grasp, does an edge-only model add at least 3% items per shift over the best on-robot policy?

- Branch: `phase2-c1-pilot`. Plan: `docs/phase2/preregistration.md` (v0.4 with Addenda 1–8).
- Trials ran from commit `502d0d5`, using trial code `c3afac5`, which is identical to `4864347`.
- The frozen analysis `9f8628b` ran **once**, as committed, on 2026-12-24 from 12:45:02 to 13:00:12 IST, with exit code 0.
  - Command: `python -m scripts.q3_pilot_shift --trials results/q3-pilot/trials --out results/q3-analysis-9f8628b`.
  - Output: `results/q3-analysis-9f8628b/`.
- Sections 1 and 2 are the pre-registered results. Section 3 holds **post hoc, descriptive** checks that the owner asked for after seeing the frozen result. Nothing in section 3 changes the frozen result.
- Step 4 has **not** been started.

Notation:
- **Policies:**
  - H = GR-ConvNet; L = GG-CNN2; Hm20 and Lm20 = the same network with the failed grasp masked (20 mm).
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

### 1.1 Step 3 gate: ceiling model, edge success 0.975 (pre-registered decision)

The gate has 4 tests (2 ways × 2 robots) in one Holm family. A way passes when its Holm-adjusted lower bound is above 3% **and** its conservative check is at least 3%.

| Robot | Way | Estimate | Holm lower | Holm upper | Conservative | Passes |
|---|---|---|---|---|---|---|
| Industrial | (a) E_after vs R | **+14.4%** | +6.2% | +28.5% | +12.7% | **yes** |
| Industrial | (b) E_all vs R | **+33.0%** | +17.9% | +54.5% | +31.1% | **yes** |
| Light | (a) E_after vs R | **+33.7%** | +14.3% | +60.2% | +28.4% | **yes** |
| Light | (b) E_all vs R | **+56.5%** | +32.3% | +85.1% | +50.3% | **yes** |

The v1 "full" bootstrap 95% intervals (B = 2,000; they re-select the policies in each replicate):

| Robot | (a) | (b) |
|---|---|---|
| Industrial | +6.1% to +34.1% | +21.0% to +56.8% |
| Light | +17.4% to +48.3% | +37.3% to +75.3% |

**Decision, by the frozen rule:** "(a) passes for at least one robot: continue to Step 4". Both robots reach Step 4. Per the plan, Step 4 needs the owner's approval of the edge models (§5), and the owner has said not to start it.

**Next to this result, the gate at the measured hand-placed rate.**
- The ceiling of 0.975 comes from Phase 1's hand-placed grasps (117/120).
- In this pilot, the hand-placed grasp succeeded on **232 of 379 post-failure states (0.612)**.
- The plan says that if this rate is below 0.975, the gate is also reported at the measured rate. The frozen analysis did that:

| Robot | Way | Estimate | Holm lower | Holm upper | Conservative | Passes |
|---|---|---|---|---|---|---|
| Industrial | (a) | +8.4% | +0.5% | +19.2% | +6.9% | no |
| Industrial | (b) | −4.0% | −13.3% | +12.0% | −5.4% | no |
| Light | (a) | +26.4% | +6.8% | +50.2% | +21.4% | **yes** |
| Light | (b) | +11.6% | −4.9% | +31.9% | +7.2% | no |

- At the measured rate, only light (a) passes. The overall rule would still say "continue to Step 4", but by the per-robot rule **the industrial robot would be D (inconclusive)**.
- **Post hoc (section 3.1):** this verdict is the same whether the 8 error rows count as failures, are left out, or EGAD G0 is left out.
- Gate (b) was also computed with the edge model's first attempt at the hand-placed rate on the initial scene, **404 of 480 (0.842)**. It passes for both robots: industrial +22.2% (Holm lower +8.4%), light +43.5% (Holm lower +21.3%).

### 1.2 How often failures repeat (H1 and the retry decomposition)

The comparison is the same network, unmasked, from the same saved state after its own failure, against its first attempt.

| Network | First attempt | Same network after failure | Difference (90% CI) | Equivalent? | Drop predicted by scene difficulty (95%) | Effect of the failure itself (95%) |
|---|---|---|---|---|---|---|
| GR-ConvNet (H) | 0.731 | 0.402 | −0.330 (−0.416 to −0.237) | no (margin ±0.11) | −0.314 (−0.377 to −0.247) | **−0.016 (−0.122 to +0.086)** |
| GG-CNN2 (L) | 0.652 | 0.431 | −0.221 (−0.300 to −0.137) | no (margin ±0.07) | −0.338 (−0.401 to −0.272) | **+0.117 (+0.020 to +0.217)** |

What this shows:
- **H1 fails for both networks.** Success after a failure is far below first-attempt success.
- For GR-ConvNet, the whole drop is explained by **scene difficulty**: scenes that fail once are hard scenes. The failed attempt itself adds nothing measurable.
- For GG-CNN2, the same network does **better** after its own failure than scene difficulty predicts, by +11.7 points. The failed attempt changes the scene in a way that helps.
- **Movement** (owner, item 5): 80.5% of the 11,857 failures with a recorded pose moved the object. The median movement was 46 mm and 72°; the quartiles were 8 mm and 172 mm.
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

### 1.4 Break-even edge success e\* (the edge success needed for a gain)

e\* is the constant edge-model success at which the point gain against R reaches the target. Its 95% interval comes from the cond bootstrap (B = 10,000).

| Robot | Way | e\* for +3% (95%) | e\* for +8% (95%) |
|---|---|---|---|
| Industrial | (a) after a failure | **0.36** (0.28 to 0.63) | **0.57** (0.32 to above 1.0) |
| Industrial | (b) every attempt | **0.67** (0.58 to 0.76) | **0.72** (0.62 to 0.81) |
| Light | (a) after a failure | **0.17 or less** (0.17 to 0.25) | **0.17 or less** (0.17 to 0.40) |
| Light | (b) every attempt | **0.55** (0.53 to 0.64) | **0.58** (0.53 to 0.68) |

Reading the table:
- **Light (a) is censored at the bottom.**
  - Below e = 0.17, no E_after policy passes the abandonment guardrail. At 0.17 the gain is already +13.3%.
  - That gain comes from the **offloaded first attempt (O)**, not from the edge model's success after failures. Offloading GR-ConvNet avoids the light robot's GPU wake-up. O alone beats R by +21.7% (95% +5.5% to +41.9%; section 2.2).
- **Industrial (a):** the upper end for +8% is above 1.0 because 3.4% of replicates never reach +8%. For +3%, 21.4% of replicates are censored at 0.28.
- **For comparison, the measured rates:**
  - After a failure, the hand-placed grasp succeeded at 0.612, H at 0.40 and L at 0.43.
  - The hand-placed grasp on the initial scene succeeded at 0.842.
  - The first attempt succeeded at 0.73 for H, 0.65 for L and 0.75 for O.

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

All 8 error rows are hand-placed grasps after a failure; they are listed in section 3.2. Counts with intervals for the three versions asked for are in section 3.1.

### 2.2 The offload path O and the other comparisons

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

**Option contrasts from the same saved states** (exact McNemar; bootstrap 95% of the difference):
- Masking (20, 10 or 30 mm) against the unmasked network: no difference after either network's failure. Every p-value is at least 0.19, and every interval covers 0.
- Switching network: after an L failure, H beat L at the same state, 187 against 147 discordant pairs (p = 0.033). The bootstrap interval for the difference covers 0: +4.3 points (−6.9 to +15.2).

### 2.3 Failure types and measured durations

- **Pilot rows:** 22,955, of which 11,090 succeeded.
- **Failure types:**
  - not lifted: 8,228
  - lost: 2,879
  - dropped in bin A: 325
  - timeout: 425
  - error: 8 (counted as lost)
- **Network options' failures by attempt** (not lifted / lost / dropped in bin A / timeout):

| Attempt | Not lifted | Lost | Dropped in bin A | Timeout |
|---|---|---|---|---|
| 1 | 770 | 367 | 48 | 0 |
| 2 | 3,397 | 1,337 | 122 | 182 |
| 3 | 3,654 | 927 | 125 | 234 |

- O's failures: 282 / 180 / 17 / 0.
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
- **The pilot's selected policies on the clutter scenes:**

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
- **Gains:** that object's items per shift against R at the ceiling, from `per_object_gains_*.csv`.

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
  - Under the ceiling, the edge model succeeds at 0.975 on E0's post-failure states, so E0 contributes a large share of the ceiling gains: industrial (a) +1,048%, and infinite on the light robot.
  - I have not run any analysis without E0. That would be another post hoc choice, and it is the owner's to make.
- **Large gains on other objects:** large per-object gains also appear where first-attempt success is low. Examples: EGAD G0 on the light robot, (a) +492%, where L's first attempt succeeded 0.25; and EGAD B0 on the industrial robot, (a) +88%, first H 0.50.
- **Only 2 of EGAD's 7 hardest-to-grasp shapes (row G) qualified:** G0 and G2. G1 and G3–G6 had a band on fewer than 8 of 10 screening placements.
- **Error rows** are on EGAD G0 (5), YCB gelatin box (2) and EGAD F5 (1).
- **Saved states** per object and per attempt are in `per_object.csv`.

---

## 3. Post hoc, descriptive checks (owner, 2026-12-24)

These checks were asked for after the frozen result was seen. They are descriptive and not pre-registered, and the frozen result in sections 1 and 2 stays the main one.
- Code: `scripts/q3_posthoc_hand_placed.py`. It imports the frozen analysis functions unchanged.
- Output: `results/q3-posthoc-hand-placed/posthoc.json`.
- Run: 13:00:50 to 13:04:02 IST, after the frozen analysis had finished.

### 3.1 Hand-placed success after failures, three ways

The table gives two 95% intervals:
- Wilson: a binomial interval that ignores the clustering of states within scenes and objects.
- Cluster: percentile, resampling objects then scenes, the frozen two-stage scheme, B = 20,000.

| Version | Success / states | Rate | Wilson 95% | Cluster 95% | Gate at this rate: industrial (a), (b); light (a), (b) |
|---|---|---|---|---|---|
| As frozen (8 error rows count as failures) | 232 / 379 | 0.612 | 0.562 to 0.660 | 0.499 to 0.727 | no, no; **yes**, no |
| The 8 error rows excluded | 232 / 371 | 0.625 | 0.575 to 0.673 | 0.509 to 0.741 | no, no; **yes**, no |
| EGAD G0 excluded (with its 5 error rows; the other 3 still count as failures) | 227 / 365 | 0.622 | 0.571 to 0.670 | 0.504 to 0.739 | no, no; **yes**, no |

**The gate at the measured rate does not change between these versions.**
- For the two new versions, the gate was recomputed with the frozen functions and settings (B = 50,000, full bootstrap 2,000, closed-form check on 300 extra seeds). Only the edge success changed; the trees are the frozen ones.
- Industrial (a) estimate +8.4%, +8.7% and +8.7%, with Holm lower bounds +0.5%, +0.8% and +0.7%: never above 3%.
- Light (a) estimate +26.4%, +26.7% and +26.6%, with Holm lower bounds +6.8%, +7.1% and +7.0%: always passes.
- Industrial (b) and light (b) fail in every version.
- The decision is unchanged: at the measured rate, light reaches Step 4 and industrial is D.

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

**In 4 of the 8 error states, a network option succeeded where the hand-placed method found no band.** Across all 147 post-failure states where the hand-placed grasp did not succeed, a network option succeeded from the same state in 116.

**So the hand-placed method is not a true upper limit on grasp success.** Its measured rate (0.612) is not a ceiling for what a stronger edge model could reach. The pre-registered 0.975 ceiling is also hypothetical, as the plan says (§10).

### 3.3 Readings above 75 °C

These are reported as a deviation in section 4, item 8.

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
   - The draw was not affected; no draw was needed, since exactly 42 qualified.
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
| Post hoc checks | 13:00:50 → 13:04:02 IST |

## 6. Limitations

- **The ceiling model is hypothetical** (§10).
  - The measured hand-placed rates (0.612 after failures, 0.842 on initial scenes) are well below its 0.975.
  - The hand-placed method is itself not an upper limit (section 3.2).
- **One object no method ever grasped** (EGAD E0) drives a large part of the ceiling gains (section 2.7).
- **The object set under-represents hard shapes:** only 2 of EGAD's 7 hardest-to-grasp shapes are in it.
- **What the simulation cannot show** (§10): PyBullet contact, rigid objects, synthetic depth noise, one gripper and one overhead camera. Absolute items per shift and energy rest on datasheet figures.
