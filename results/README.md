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
