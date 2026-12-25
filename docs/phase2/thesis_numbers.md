# Every number the thesis will use

Compiled 2026-12-25, after all results were frozen. No number here is new except the post hoc ones, which are labelled.

**Types:**
- **confirmatory:** a pre-registered test, run once from frozen code, with its decision rule.
- **descriptive:** a pre-registered estimate, level or sensitivity without a test, or a plain description of data or setup.
- **post hoc:** chosen or computed after the relevant data were seen. This includes the exploratory checks.

The note column gives the details. Intervals are 95% unless stated. Gains are in items per 8 h shift, and pp means percentage points. The contribution letters (a–d) follow `thesis_outline.md` (proposed).

## 1. Final experiment, confirmatory (`results/q10-final/analysis.json` → `main.tests`; report `final_result.md`)

| # | Number | Value | Type | Note |
|---|---|---|---|---|
| 1 | T1-light, e vs a | **+14.4%**; objects fixed +10.9 to +17.9; objects resampled +6.1 to +23.0 | confirmatory | Holm level 0.0042, lower bound +9.8%, p < 1e-8, passes. Conditional on the 48 objects (chosen after the power calculation, before any trial). The effect of correcting our own setup. (c) |
| 2 | T1-industrial, e vs a | **+14.3%**; objects fixed +11.0 to +17.6; objects resampled +6.3 to +22.7 | confirmatory | Holm level 0.0063, lower bound +10.2%, passes. (c) |
| 3 | T1 abandonment change | −6.5 points on both robots | confirmatory | Guardrail part of the 3% test |
| 4 | T1 Holm-level upper bounds | +19.2% (light), +18.6% (industrial) | confirmatory | |
| 5 | T2-light, O vs e | **+13.0%** (+9.7, +16.2) | confirmatory | Objects resampled; Holm bound +9.3%; abandonment +0.5 points. (a) |
| 6 | T2-light, O vs L | **+16.2%** (+8.0, +24.3) | confirmatory | Holm bound +6.7%; abandonment −5.4 points. T2 p = 5.7e-5 at level 0.0125, passes. (a) |

## 2. Final experiment, descriptive (`results/q10-final/analysis.json`)

| # | Number | Value | Type | Note |
|---|---|---|---|---|
| 7 | O vs e with pre-wake, light | **+2.6%** (−0.4, +5.5); objects fixed +0.6 to +4.6 | descriptive | Pre-registered to sit beside T2-light, not tested. Wording rule: "offloading's gain depends on the on-robot GPU staying awake". (a) |
| 8 | T2-industrial, O vs e | +0.2% (−2.4, +2.7) | descriptive | Moved out of the tests by the owner. (a) |
| 9 | T2-industrial, O vs L | +17.3% (+9.3, +25.2) | descriptive | |
| 10 | Items per shift, light: a / e / e pre-wake / L / O | 543 / 621 / 685 / 604 / 702 | descriptive | Intervals in `main.levels`. |
| 11 | Items per shift, industrial: a / e / L / O | 741 / 847 / 723 / 848 | descriptive | |
| 12 | Abandoned: a / e / L / O | 20.1% / 13.7% / 19.5% / 14.1% | descriptive | Same on both robots. |
| 13 | O's share of attempts over 1 s, light | 0.9% | descriptive | Link-down GPU wake. The limit is 5%. |
| 14 | Attempt-1 success: a / e / O / L | 0.709 / 0.804 / 0.808 / 0.661 | descriptive | n = 2,160 each; `rates`. The main source of T1 (#54e). |
| 15 | Attempt-2 success: a / e / O / L | 0.373 (402) / 0.525 (219) / 0.492 (189) / 0.477 (535) | descriptive | n in brackets. |
| 16 | Attempt-3 success: a / e / O / L | 0.226 (190) / 0.186 (70) / 0.198 (81) / 0.251 (227) | descriptive | |
| 17 | Item success, mean of 48 objects: a / e / O / L | 0.799 / 0.863 / 0.859 / 0.805 | descriptive | `per_object`. |
| 18 | Objects where e beats a / loses / ties | 35 / 9 / 4 | descriptive | Largest losses: scissors 0.91 → 0.60, EGAD G0 0.76 → 0.51, EGAD G2 0.67 → 0.42. |
| 19 | Objects where O beats e / loses / ties | 19 / 18 / 11 | descriptive | |
| 20 | Near-wall share of retriable failures: a / e / O / L | 48% / 35% / 40% / 55% | descriptive | Object within 50 mm of a wall. |
| 21 | Mean wall checks per attempt: e / O / L | 3.6 / 3.3 / 3.9 | descriptive | |
| 22 | Mean JPEG-20 frame | 2,394 bytes | descriptive | |
| 23 | Durations: success / not lifted / dropped or lost / timeout | 12.0 / 9.1 / 13.6 / 30.1 s (arm moving 12.0 / 7.0 / 9.3 / 7.9 s) | descriptive | Median by type, scaled so a success takes 12 s (scale 2.57). |
| 24 | GPU grid, O vs e (light) | +1.9% (4 W, 3 W) to +21.4% (10 W, 0.5 W) | descriptive | Pre-registered sensitivity; `sensitivity.gpu`. (a) |
| 25 | GPU grid, O vs e with pre-wake | +0.2% to +4.4%; reaches 3% with an interval above 0 only at 10 W awake, 0.5–1.1 W asleep | descriptive | (a) |
| 26 | Sleep entry 0 / 0.5 / 2 s, O vs e with pre-wake | +2.2% / +2.6% / +3.6% | descriptive | `sensitivity.sleep_entry`. |
| 27 | Timing factor ×1 / ×5 / ×10, e vs a (light) | +14.4% / +14.2% / +14.0% | descriptive | `sensitivity.timing_factor`. |
| 28 | Rule θ | undefined on both robots | descriptive | Pre-registered secondary; `rule`. (b) |
| 29 | Rule vs best fixed, light, 8 h, availability 0.5 / 0.75 / 0.95 | −8.7% (−12.2, −5.7) / −8.1% (−12.2, −4.5) / −7.6% (−12.4, −3.4) | descriptive | Evaluation half; best fixed = on-robot e-L with pre-wake. (b) |
| 30 | Rule vs e-e-e with pre-wake, light, 8 h, same availabilities | −8.1% (−9.9, −6.3) / −7.5% (−10.3, −4.8) / −7.0% (−10.6, −3.7) | descriptive | (b) |
| 31 | Rule vs best fixed, industrial, 8 h, same availabilities | +0.6% (−3.0, +3.6) / +1.2% (−3.0, +4.9) / +1.8% (−3.1, +6.1) | descriptive | Best fixed = on-robot e-L, GPU awake. (b) |
| 32 | Rule vs best fixed, light, 4 h | +0.1% to +1.9% | descriptive | No intervals pre-registered. |
| 33 | Abandoned, evaluation half: rule / best fixed / e-e-e | 12.6–13.7% / 15.3% / 14.1% | descriptive | The rule's value depends on availability. (b) |
| 34 | Closed form vs Monte Carlo | 18 of 18 within 0.5% (largest 0.09%) | descriptive | `mc_check`. (d) |
| 35 | Quiet-CPU timing: crops a / e / L | 0.17 / 0.76 / 0.11 ms | descriptive | `results/q10-final/timing.json`. |
| 36 | Post-processing: GR-ConvNet / GG-CNN2; JPEG-20 encode | 2.2 / 3.5 ms; 0.39 ms | descriptive | |
| 37 | Wall check: e and O / L | 0.35 + 1.09 ms per check / 0.42 + 1.17 ms per check | descriptive | |
| 38 | Network forward pass on the CPU: GR-ConvNet / GG-CNN2 | 207 / 58 ms | descriptive | Reported only; not charged. |
| 39 | Run size | 2,160 scenes (48 objects × 45 placements), 8,640 items, 0 error items, 8.31 h of trials | descriptive | `progress.log`. (d) |
| 40 | Stage 0 | reproduction 20/20 ×3; determinism 46/46; camera clear 10/10 | descriptive | `results/q10-final/stage0.json`. (d) |

## 3. Shift-model check (`docs/phase2/model_check.md`; `results/q10-model-check/`)

| # | Number | Value | Type | Note |
|---|---|---|---|---|
| 41 | New model vs frozen pilot: items | within 0.8% for all 6 values (limit 3%) | post hoc | Added after the freeze, before final results were seen; uses pilot data. Part A. (d) |
| 42 | New model vs frozen pilot: gains | within 1.0 point for all 6 (limit 2); light L-L-L vs H-H-H −4.5% vs −4.0%; O vs H-H-H +17.1% vs +16.9% | post hoc | (d) |
| 43 | L-L-L vs H-H-H under input choices (light) | −4.5% (evaluation half) to +10.4% (selection half); +2.6% whole pilot; +5% to +7.5% without scene-level chains | post hoc | Explains the outside check. |
| 44 | Pilot simulator on the final data: e vs a | +15.6% light, +15.0% industrial (pilot closed form +14.4% / +14.4%) | post hoc | Part B. |
| 45 | Pilot simulator: O vs e / O vs L (light); O vs e (industrial) | +12.4% / +15.7%; −0.4% | post hoc | |
| 46 | Tests whose result differs between the models | 0 of 3 | post hoc | Part C. |

## 4. Post hoc tables (`results/q10-posthoc/posthoc_tables.json`; `scripts/q10d_posthoc_tables.py`)

| # | Number | Value | Type | Note |
|---|---|---|---|---|
| 47 | e with pre-wake vs e awake, light | **+10.2%** (+10.1, +10.3) | post hoc | Shift-model result; assumes each perception is predicted 3.5 s ahead. (a) |
| 48 | Same, GPU grid | +1.7% (4 W, 3 W) to +16.3% (10 W, 0.5 W); main +10.2% | post hoc | (a) |
| 49 | Same, sleep entry 0 / 0.5 / 2 s | +10.5% / +10.2% / +9.1% | post hoc | |
| 50 | Ideal rule vs e with pre-wake, all scenes, 50 / 75 / 95 / 99.1% | +1.3% (−0.2, +2.8) / +2.1% (−0.2, +4.2) / +2.6% (−0.3, +5.4) / +2.7% (−0.3, +5.6) | post hoc | Reference, **not a proposed method**. (a, b) |
| 51 | Ideal rule vs e with pre-wake, evaluation half | +2.7% (+0.6, +4.8) / +4.1% (+1.0, +7.3) / +5.3% (+1.2, +9.3) / +5.5% (+1.3, +9.7) | post hoc | Secondary panel. The all-scene panel (#50) is primary. |
| 52 | Rule vs e awake / vs e with pre-wake, all scenes | −0.1% / −9.3% at every availability | post hoc | The reason for the rule's loss. (b) |
| 53 | Offloading with on-demand wake vs e with pre-wake, 50 / 75 / 95 / 99.1% | −7.1% / −2.4% / +1.7% / +2.6% | post hoc | Breaks the latency limit at 50% (49.9% of attempts over 1 s) and 75% (24.9%). |
| 54 | Items per shift in table P1 | rule 621; e awake 621; e pre-wake 685; ideal 694–703; O on-demand 636–702 | post hoc | |
| 54b | Why θ is undefined: selection-half abandonment, e-e-e / O with e fallback / the battery-limited branch (O up, L down) | 13.2% / 15.7% / 15.8–17.5%; the threshold needed ≤ 13.2% | post hoc | `results/q10-posthoc/posthoc_theta.json` (`--theta-only`). (b) |
| 54c | T1 split, light: first attempt only / retries only / both | +12.3% (fixed +9.1, +15.6; objects +4.6, +20.4) / +3.5% (+1.4, +5.6; −0.1, +8.1) / +14.4% (+10.9, +17.9; +6.1, +23.0) | post hoc | `results/q10-posthoc/posthoc_t1_split.json` (`--split-only`); e's rates swapped into a's policy; the retry part mixes better perception with different leftover states. (c2) |
| 54d | T1 split, industrial: first only / retries only / both | +12.3% (+9.2, +15.5; +4.7, +20.3) / +3.4% (+1.4, +5.3; +0.0, +7.7) / +14.3% (+11.0, +17.6; +6.3, +22.7) | post hoc | same. (c2) |
| 54e | Share of T1 from first attempts (mean over both swap orders) | light 80.8% (fixed 70.0–91.9; objects 58.2–100.8); industrial 81.3% (71.1–91.6; 60.1–99.7) | post hoc | "mostly from better first grasps". The crop, camera and wall check were changed together, so which one helped can't be told. (c2) |
| 54f | Abandonment change in the split: first only / retries only / both | −5.4 / −1.9 / −6.5 points (both robots) | post hoc | (c2) |

## 5. Pilot, frozen analysis (`results/q3-analysis-9f8628b/report.json`; report `pilot_report.md`)

All pilot after-failure numbers apply only to the pilot's perception setup (camera 0.40 m, central crop, no wall check).

| # | Number | Value | Type | Note |
|---|---|---|---|---|
| 55 | Pilot rows | 22,955 (8 error rows counted as lost) | descriptive | (d) |
| 56 | Gate, assumed edge 0.975: industrial (a) / (b), light (a) / (b) | +14.4% [+6.2, +28.5] / +33.0% [+17.9, +54.5] / +33.7% [+14.3, +60.2] / +56.5% [+32.3, +85.1]; 4 of 4 pass | confirmatory | Holm, coverage-corrected. (c, C1) |
| 57 | Gate at measured rates (0.842 first, 0.612 after) | 3 of 4 pass; industrial (a) +8.4% [+1.6, +19.7] fails | post hoc | `pilot_report.md` §3.3. |
| 58 | H2, best on-robot vs H-H-H | industrial −1.4% [−4.7, +1.8]; light −4.0% [−17.4, +10.2]; both fail the 3% test | confirmatory | |
| 59 | H1, GR-ConvNet: first / after failure / d | 0.731 / 0.402 / −0.330 (90% −0.416 to −0.237); not equivalent (margin 0.11) | confirmatory | (c) |
| 60 | H1, GG-CNN2: first / after failure / d | 0.652 / 0.431 / −0.221 (90% −0.300 to −0.137) | confirmatory | Secondary network, margin 0.07. |
| 61 | Hand-placed grasp: initial / after failure | 404/480 = 0.842 / 232/379 = 0.612 | descriptive | |
| 62 | O first attempt vs H | 0.751 vs 0.731 (480 scenes) | descriptive | |
| 63 | Pilot items per shift: light H-H-H / L-L-L / O\|H-Hm20; industrial H-H-H / O | 570 / 548 / 667; 780 / 809 | descriptive | |
| 64 | Light O vs R (L-L-L) | +21.7% [+5.5, +41.9] | descriptive | Pre-registered secondary. |
| 65 | Light offloading gain once every shift ends by time | about +3% | post hoc | `pilot_report.md` §3.10. (a) |

## 6. Pilot exploratory checks (post hoc)

| # | Number | Value | Type | Source |
|---|---|---|---|---|
| 66 | Drop after a failure: within 50 mm of a wall / away | −36.1 points (−41.5, −30.8) in 152 of 379 states / −4.3 (−9.6, +0.4) | post hoc | `wall_effect_result.md`; `results/q6-wall-effect/wall_effect.json`. (c) |
| 67 | GR-ConvNet after its own failure, near / away | −16.2 (−30.0, −3.4) / +21.0 (+7.4, +34.0) | post hoc | `wall_effect_result.md`. |
| 68 | Crop flaw: near-wall states with centre beyond the crop / part outside the image | 129 / 145 of 152 | post hoc | `crop_wall_result.md`; `results/q8-crop-wall/crop_flaw.json`. (c) |
| 69 | Near-wall success with the fixes (a → e) | 0.263 → 0.648, +0.385 (+0.271, +0.496) | post hoc | `results/q8-crop-wall/analysis.json`. Setups fixed before the trials; main measure changed after interim counts. (c) |
| 70 | Away success with the fixes | +0.138 (+0.014, +0.261) | post hoc | |
| 71 | Remaining near-wall drop under e | −0.082 (−0.224, +0.076) | post hoc | |
| 72 | First attempts, e vs a (pilot seeds) | +0.055 (−0.051, +0.172) | post hoc | |
| 73 | Items per shift, e on retries vs a | +6.5% (+3.0, +11.6) light; +6.0% (+2.8, +10.7) industrial | post hoc | |
| 74 | Hand-placed grasp on retries vs e | −1.1% light; −1.0% industrial | post hoc | |
| 75 | Step 3 grasp-choice gap (first attempts) | +10.3 points (+4.2, +17.4); 41 net runs of 400 (needed 40) | post hoc | Development check. Its go/no-go rule was fixed before its trials. `crop_wall_result.md` §3–4. |
| 76 | Scorer screen | −2.1 points (needed +3): no-go | post hoc | Development screen; rule fixed before. `scorer_offline_check.md`. |
| 77 | Headroom: adaptive over best fixed where the link is up ≥ 50% | < 3% (at most +2.2%, median +0.2%; 72 of 96 scenarios) | post hoc | `headroom_result.md`; `results/q4-headroom/summary.csv`. (b) |
| 78 | Pilot-setup rule predictions vs H-H-H, 75% / 95% | +11.4% [+6.2, +16.4] / +15.2% [+10.4, +19.7] (θ = 0.75) | post hoc | `confirm_preregistration.md` §3; `results/q5-rule-predictions/`. Did not carry over (#28). (b) |

## 7. Phase 1 (`docs/findings.md`; result folders named there)

| # | Number | Value | Type | Source |
|---|---|---|---|---|
| 79 | F1: inference plus radio energy | ≤ 0.12% of energy per item | descriptive | `results/p0-2-549393a/energy_breakdown.csv`. (a) |
| 80 | F1: add-on GPU kept awake | 14% of energy per item (light, always on-robot GR-ConvNet) | descriptive | same. (a) |
| 81 | F2: best battery-aware gain | +2.17% (±0.71); 0 of 8 and 0 of 82 survive Holm | confirmatory | `results/p0-5-e5c2dd8/hypotheses.csv` (H2a, H2b) |
| 82 | F4: live link reading vs radio map | −0.48% to +0.14% (0 of 48 reach 1%) | confirmatory | `results/p0-5-f31f3cf/rq1.csv` (H1) |
| 83 | F7: grasp success, GR-ConvNet / GG-CNN2 / GR-ConvNet on JPEG-20 / hand-placed | 76.7% / 65.8% / 75.0% / 97.5%; gap +10.8 pp, p = 0.041 | descriptive | `results/p1-2-final-ceffbec/success.csv`; scale and rules fixed before the run |
| 84 | F8: fluid bound as predictor | Spearman 0.92 (136 variants), 0.87 (56 fresh scenarios) | post hoc | `results/p2-2b-c6d0eff/h2c.json`; H2c added after results, tested out of sample |
| 85 | F10: bound at each robot's own battery | 0.0% in 24 of 24 cases | descriptive | `results/p3-3-robots-44247f4/chart.csv` |
| 86 | F11: deployment rule vs always light, industrial / light | +12.3% / +9.9% (medians); vs best table +0.0% / +0.0% | post hoc | `results/p3-5b-rule2-fresh-44247f4/`; step 1 added after a first run; fresh seeds |
| 87 | F12: ceiling over the best table | ≤ +0.02% industrial; ≤ +0.34% light (mid-AP or two APs, 6–8 h) | descriptive | `results/p3-4-dpbound-44247f4/headroom.csv` |

## 8. Fixed inputs quoted in the thesis (`sim/params.py`)

| # | Number | Value | Type | Source |
|---|---|---|---|---|
| 88 | Light robot GPU: awake / asleep / wake time | 7.0 W / 1.1 W / 3.5 s | descriptive | Forum posts (`orin_idle`, `orin_sc7`, `orin_wake`); varied 4–10 W and 0.5–3 W |
| 89 | Light robot base power; battery | 43.2 W; 216 Wh | descriptive | `sim/params.py` sources |
| 90 | Sleep entry (pre-wake) | 0.5 s at awake power [A]; varied 0–2 s | descriptive | `final_preregistration.md` |
| 91 | Link (final): availability / mean outage / goodput | 0.991 / 5 s / 10 Mbps [A] | descriptive | `final_preregistration.md` §4 |
| 92 | Shift; travel between items; success duration | 8 h; 8 s; 12 s | descriptive | pilot duration model |
| 93 | Abandonment guardrail; latency limit | comparator + 1 point; at most 5% of attempts over 1 s (pilot: 95th percentile ≤ 1 s) | descriptive | pre-registrations |
