# Results

Each folder holds one run set with its manifests. Every number quoted in the thesis or on the slides must come from a file listed here. Raw CSVs over about 1 MB are stored gzipped (`gzip -n -9`); the `sha256` in each manifest refers to the uncompressed CSV. `pandas.read_csv` and `analyze_sweep --input` read the `.gz` files directly.

## baseline-a1581a4 (P0-0, 2026-11-28)

The model as it stood at `5ac0ea1`, before any P0 change. Commit `a1581a4` adds only tests, a manifest writer, a lock file and a diagnostic script; both sweep CSVs are byte-identical to output from `5ac0ea1` (md5 `fdb7b150...` for quick, `4a1e19a0...` for 30 seeds). Python 3.13.18, Linux, packages in `requirements.lock`.

Treat these numbers as a description of the current model, not as evidence for the rule. The 15 J battery and the missing motion energy produce the battery behaviour (W1, W4, W26).

| File | What it shows |
| --- | --- |
| `pytest.txt` | 56 tests pass, 1 strict xfail (W27 seed pairing). |
| `quick.csv`, `quick.manifest.json`, `quick_analysis.txt` | `s9_sweep --quick`: 8 runs, rule-based and always-heavy only. |
| `seeds30.csv.gz`, `seeds30.manifest.json`, `seeds30_analysis.txt` | `s9_sweep --seeds 30`: 1,920 runs (4 variants x 4 SoCs x 4 base-station positions x 30 seeds), 15,816 cycles, 0.7 s wall-clock. |
| `seeds30_offload_rates.txt` | With base-station distance held fixed, the decision-time rate and the upload rate are uncorrelated (abs r <= 0.17), so the Good reading does not predict the upload (W3). |
| `s8_adaptive_grasp_log.txt` | The physics demo runs 5 cycles headless under Xvfb, 10.9 to 11.9 s per cycle, all delivered; IK tip error is 16 to 70 mm (median 48 mm) on every move (W28). |

Commands, from the repository root at `a1581a4`:

```bash
python -m scripts.s9_sweep --quick --output results/baseline-a1581a4/quick.csv
python -m scripts.s9_sweep --seeds 30 --output results/baseline-a1581a4/seeds30.csv
python -m scripts.analyze_sweep --input results/baseline-a1581a4/seeds30.csv
python -m scripts.diag_offload_rates --input results/baseline-a1581a4/seeds30.csv
xvfb-run -a python -m scripts.s8_adaptive_grasp
```

## check-soc-independence-3b22bff (P0-1, 2026-11-28)

Numerical check of Proposition 1 in `docs/objective.md`. All 81 rule tables run to battery depletion with no time limit, under the current model (15 J battery, inference-only energy), 30 seeds, SoC 1.0, four base-station positions.

| File | What it shows |
| --- | --- |
| `report.txt`, `report.manifest.json` | In every base-station position the table with the highest mean items per charge has identical High and Low rows, so it ignores the battery bit; the thesis rule HHLO ranks 31st to 46th of 81. The rankings reflect the flawed energy model (W1) and are not results about the rule. |

Command, at `3b22bff`: `python -m scripts.check_soc_independence --seeds 30 --output results/check-soc-independence-3b22bff/report.txt` (28 s for 10 seeds).

## p0-2-549393a (P0-2 energy model, 2026-11-28)

Shift simulator with sourced power states (`docs/parameters.md`), 30 tuning seeds.

| File | What it shows |
| --- | --- |
| `energy_breakdown.csv/.png/.pdf` | Inference + radio <= 0.12% of energy per delivered item on both robots; add-on GPU idle is 14% for always-heavy on the light robot. |
| `closed_form_check.csv` | Simulator vs closed form for local fixed policies: max error 0.25%. |
| `break_even.csv` | Arm-motion power at which light and heavy tie: negative for the industrial robot (heavy always cheaper per item); 45-613 W (closed form) for the light robot. Simulator agrees within 0.1-5.4 W except light/household (613 vs 678 W, an ill-conditioned ratio of small differences). |
| `fast_lean_gap.csv` | Regime of each of the 60 scenarios and the fluid bound on what a battery bit can add: 0.00% (industrial), <= 1.60% (light). |

## p0-3-fc833fb (P0-3 channel, 2026-11-28)

| File | What it shows |
| --- | --- |
| `rate_vs_distance.csv/.png/.pdf` | 3GPP InF-DL + 802.11ac goodput vs distance, against the legacy model, which fell below 1 Mbps within about 10 m. |
| `reading_correlation.csv` | Measured correlation of decision-time reading and upload matches the configured value within 0.031 over 36 configurations. |
| `misprediction_switches.csv` | Offload mispredictions 0.2-8% depending on AP layout; a 3 dB hysteresis halves path switches per hour. |

## p0-4-0c8e4f9 (P0-4 policy search, 2026-11-28)

1,474 policies (81 tables x thresholds, pacing, radio map, oracle grid) x 60 scenarios x tuning seeds 0-29. `policy_scores.csv.gz` has one row per scenario and policy; `selections.json` holds the policies chosen for evaluation. See `manifest_note.json` about the dirty flag.

## p0-5-f31f3cf (P0-5 main evaluation, 2026-11-28)

Selected policies on evaluation seeds 30-59. `scenario_summary.csv` (per scenario, per role, mean, CI and paired difference to the best battery-blind table), `rule_rank.csv`, `hypotheses.csv` (Holm-corrected), `rq1.csv`, `h3_capture.csv`, `eval_runs.csv.gz` (per-run rows), `attempts_seed30.csv.gz` (per-attempt rows for the rule and the best table, seed 30), figures `fig_policies_vs_blind`, `fig_rq1`. One-line results are in `summary.txt` and `docs/findings.md`.

## p1-0-706f58b, p1-1-706f58b (physics fixes, 2026-11-28)

`p1-0`: s8 headless after the IK fix: 30 moves, tip error 0.4-1.9 mm (median 0.7 mm, was 48 mm), 5/5 delivered. `p1-1`: five YCB objects settled in bin A, overhead RGB and depth render.

## p1-2-calib-9c37c08 (P1-2 step 4.3, gripper calibration, 2026-11-28)

Hand-placed grasps with a friction-only hold (no weld), 9 objects x 20 placements x finger friction {0.5, 1.0} x force {10, 20 N}. With friction 1.0 and 20 N, 174/180 delivered (96.7%, Wilson 92.9-98.5%); with the PyBullet default 0.5, 82-86%. `calibration_trials.csv`, `calibration_summary.csv`; protocol and the simulator changes it needed in the folder's `README.md`.

## p1-2-7f879c5 (P1-2 step 4.4, measured grasp success, 2026-11-28)

1,260 friction-hold trials: 9 objects x 20 placements x {oracle, GG-CNN2, GR-ConvNet, GR-ConvNet on png16/jpeg90/50/20 depth}. GG-CNN2 74.4% (YCB 65.0%), GR-ConvNet 57.2% (YCB 45.0%), paired McNemar p = 0.0002; oracle 96.7%. Compression has no detectable effect (jpeg20 = 21 kbit per frame). AUC of predicted quality for success: GG-CNN2 0.47 (0.38-0.57), GR-ConvNet 0.33. `trials.csv`, `success.csv`, `auc.csv`, `paired.csv`, `codec_sizes.csv`, `timing.csv`; protocol, diagnosis and limits in the folder's `README.md`.

## p1-2-posthoc-a91519c (P1-2 post-hoc sensitivity, 2026-11-28)

Post-hoc, chosen after seeing p1-2-7f879c5. GR-ConvNet on a centre crop instead of a resize: 89.4% (YCB 84.2%), against 57.2% (45.0%) in the main run, p < 0.0001; AUC 0.76. So the main run's network ranking reflects input scale. Restricting grasps to predicted widths that fit the gripper is harmful (GG-CNN2 8.9%): the width output is unreliable at this scale. See the folder's `README.md`.

## p1-2-scale-d60df91 (P1-2 scale study, stage 1, 2026-11-28)

Protocol fixed in advance (`docs/p1-2_scale_study.md`). Both networks at camera heights 0.80/0.60/0.48/0.40 m on selection seeds 200-219; both select 0.40 m (YCB 89/120 GG-CNN2, 100/120 GR-ConvNet). GG-CNN2 still rising at the closest height tested. Folder `README.md`.

## p1-2-final-ceffbec (P1-2 scale study, stage 2: the measured values, 2026-11-28)

Fresh seeds 300-319, camera 0.40 m for both networks (selected in stage 1). YCB: GG-CNN2 65.8%, GR-ConvNet 76.7% (paired p = 0.041), GR-ConvNet on jpeg20 75.0% (no codec significantly worse), oracle 97.5%. jpeg20 frame 21.7 kbit. GG-CNN2 quality AUC 0.55 (0.45-0.66); GR-ConvNet's 0.82. These feed `sim/params.py`. Folder `README.md`.

## p1-2-w19-24eb308 (W19 check, 2026-11-28)

s8's modules with network grasps per path, weld vs friction hold, 4 decisions x 20 cycles. Weld 79/80 delivered whatever the path (13 cycles delivered only because of the weld, p = 0.002); friction 67/80, heavy 90%, light 80%, offload 80% (not significant at n = 20; see p1-2-final). Folder `README.md`.

## Session-3 reruns with the measured object set (P1-2 step 4.5, 2026-11-28)

Code at `e5c2dd8` (`sim/params.py` MEASURED, from `p1-2-final-ceffbec`). Every cited-set number reproduces the session-2 folders (P0-2 within 9.4e-15, P0-4 selections identical and scores within 7e-18, P2-1 exactly), so those folders stay the reference for the cited sets.

- `p0-2-e5c2dd8`: energy model and regimes, 90 scenarios. Measured set: bound on the battery bit's value 0.00% industrial, at most 2.59% light (end-AP 4.5 h).
- `p0-4-e5c2dd8`: policy search on tuning seeds, 90 scenarios.
- `p0-5-e5c2dd8`: main evaluation on seeds 30-59. Measured set: about 15% fewer items per shift; industrial HHHH best fixed path everywhere, battery bit at most +0.05%, rule HHLO -0.59%; light best battery-aware +2.17% (end-AP 4.5 h, unadjusted p = 0.001, not Holm-significant).
- `p1-3-e5c2dd8`: cascade including the measured AUC 0.554: loses -1.0% to -6.4% (measured) and -0.3% to -4.5% (adversarial).
- `p2-1-e5c2dd8`: sensitivity with two measured bases: industrial battery value 0.00%; light 2.87% at base, 0.00% when base power or capacity moves 20%.

## p2-2b-c6d0eff (H2c: the fluid bound predicts the battery bit's value, 2026-11-28)

Protocol `docs/p22_bound_validation.md`, fixed before running. H2c holds: 0 failures in 136 P2-1 variants (Spearman 0.92) and in a 56-scenario sweep through the balanced zone on fresh seeds (Spearman 0.87; peak bound 2.92%, observed 2.95%). Industrial robot: bound 0 at every battery size and compute power. Figures `fig_part1` to `fig_part3`; folder `README.md`.

## p1-3-a8db1db (P1-3 modelled cascade, 2026-11-28)

`cascade.csv`, `fig_cascade`: cascade vs best table on adversarial objects, as a function of the assumed AUC of the light model's confidence: <= 0 at AUC <= 0.7, +0.3% to +2.2% at AUC 0.9. Conditional on an unmeasured AUC.

## p2-1-a8db1db (P2-1 sensitivity, 2026-11-28)

`sensitivity.csv`, `tornado_battery_value`, `tornado_rule_gap`, `tornado_network_value`: 17 parameters one at a time, two base scenarios, 20 seeds (policies picked and scored on the same seeds). The light robot's battery-bit value (1.43% at base) falls to 0.00% when base power or capacity moves 20%.

## p3-1-nist-44247f4 (P3-1, 2026-12-12)

Channel model checked against measured factory data: NIST TN 1951 Table 4.1 (5.4 GHz, four routes in three factories) in place of the 3GPP path loss. Code at `44247f4` plus the uncommitted `pl_model` option in `sim/params.py` and `sim/radio.py` and the new `scripts/p31_nist_channel.py` (manifest records the dirty state). Findings: `docs/findings.md` F9.

| File | What it shows |
| --- | --- |
| `path_loss.csv`, `fig_path_loss.png/pdf` | Path loss vs distance, 3GPP vs each NIST fit. |
| `outage.csv` | Outage and below-2-Mbps share along the aisle, per channel and AP layout (10 seeds). |
| `network_results.csv`, `fig_network_gains.png/pdf` | Per channel x robot x AP layout x object set: RQ1 (reading vs map) and network-aware vs network-blind, tuned on seeds 0-29, compared on 30-59. |
| `summary.txt`, `manifest.json` | Summary and run manifest. |

```bash
python -m scripts.p31_nist_channel --out results/p3-1-nist-<hash> --workers 8
```

## p3-3-robots-44247f4 (P3-3, 2026-12-12)

Design chart: the F8 bound for six mobile manipulators with official post-2015 specs, two compute options each. `robots.csv` (inputs and sources), `chart.csv`, `curves.csv`, `fig_design_chart.png/pdf`, `summary.txt`. Findings: F10. Command: `python -m scripts.p33_robot_chart --out results/p3-3-robots-<hash> --workers 4`.

## p3-4-dpbound-44247f4 (P3-4, 2026-12-12)

Upper bound for any policy (`sim/dp_oracle.py`, uncommitted at run time): `validity.csv` (fixed-path bound vs simulation), `headroom.csv` (30 measured-success scenarios, bound vs best table of `p0-5-e5c2dd8`), `fig_headroom.png/pdf`. Findings: F12. Command: `python -m scripts.p34_dp_bound --out results/p3-4-dpbound-<hash> --workers 4` (about 1 h at 10 workers; CPU-heavy).

## p3-5-practice-44247f4 and p3-5b-rule2-fresh-44247f4 (P3-5, 2026-12-12)

Deployment rule vs today's practice, 150 scenarios (2 robots x 3 AP layouts x 5 budgets x 5 channels), measured success. `p3-5-practice`: rule v1, seeds 30-59. `p3-5b-rule2-fresh`: rule v2 (shift-start battery check added after v1), seeds 60-89, used by no earlier run. `practice.csv`, `fig_practice.png/pdf`, `summary.txt`. Findings: F11, F12. Commands: `python -m scripts.p35_practice --out ... --workers 2` and `... --rule v2 --seed-start 60`.
