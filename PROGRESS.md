# PROGRESS: weakness-resolution tracker

Companion to HANDOVER.md. Update this file after every task. A task is Validated only when its completion criteria in HANDOVER.md Section C are met, with evidence recorded below.

Status values: Not started, In progress, Implemented (not validated), Validated, Blocked, Deferred.

Last updated: 2026-11-28 (session 2: P0-0 and P0-1 validated; commits local, not yet pushed).

## Repository state at handover

| Item | Value |
| --- | --- |
| Remote | `origin` = https://github.com/Alucard2169/edge-arm-sim (checked with `git remote -v` on a fresh clone) |
| Branch | main |
| Last commit hash on GitHub at session 2 start | `5ac0ea1` (feat(analysis): seed-aware analyze_sweep with mean ± 95% CI) |
| Session 2 commits | `ef02619`, `4d42962`, `ed30b9f`, `a1581a4`, plus the results/docs commit; delivered as a patch series because the session had no push access |
| Uncommitted changes | none in the GitHub copy; the owner's local clone was not inspected |
| Python / package versions | Python 3.13.18, Linux x86_64; see `requirements.lock` |
| Tests passing | 56 passed, 1 xfailed (strict, W27) |
| Observed results | baseline of the unchanged model, `results/baseline-a1581a4/` |

## Tasks (in execution order)

| Task | Fixes | Priority | Status | Depends on | Evidence when done |
| --- | --- | --- | --- | --- | --- |
| P0-0 Baseline snapshot, tests, manifest, lock file | W16, W17, W18, W21 | P0 | Validated 2026-11-28 (push pending) | none | `results/baseline-a1581a4/` (pytest.txt, manifests, analyses) |
| P0-1 Objective, RQs, oracle definitions | W5 | P0 | Validated 2026-11-28 (push pending) | P0-0 | `docs/objective.md`; `results/check-soc-independence-3b22bff/`; schema changes listed below |
| P0-2 Power-state model, motion energy, retries, 8 h shifts | W1, W4, W25, W26 | P0 | Not started | P0-1 | energy breakdown figure; closed-form check within 1% |
| P0-3 Correlated channel, AGV route, sample reuse, pairing, hysteresis | W3, W8, W23, W27 | P0 | Not started | P0-0 | correlation test; pairing test; rate-against-distance figure |
| P0-4 Table policies (all 81), clairvoyant oracle, threshold sweep | W2, W5, W10, W22 | P0 | Not started | P0-2, P0-3 | ranked policy chart with CIs; oracle gap |
| P0-5 Main evaluation, results README | W6 | P0 | Not started | P0-4 (P1-2 preferred) | committed summaries, figures, manifest |
| P1-0 IK tool-centre-point offset | W28 | P1 | Not started | P0-0 | s8 log with median tip error < 5 mm |
| P1-1 YCB objects in scene | W15 | P1 | Not started | P0-0 | scene test; screenshot |
| P1-2 Measured grasp success (light, heavy, compression) | W7, W19 | P1 | Not started | P1-0, P1-1 | success table in `results/` |
| P1-3 Confidence cascade baseline | W11 | P1 | Not started | P1-2 | cascade in P0-5 results |
| P1-4 Literature and gap revision, citation check | W9, W12 | P1 | Not started | none | revised gap sentence; citation checklist below |
| P2-1 Sensitivity and cell-flip ablations | W14 | P2 | Not started | P0-5 | tornado chart + CSV |
| P2-2 Closed-form validator | supports W1, W4 | P2 | Not started | P0-2 | comparison table |
| P2-3 Hardware or trace validation | W1, W8 | P2 | Not started (needs hardware decision) | P0-2, P0-3 | measured power per path; tc/netem runs |
| P2-4 Multi-robot contention | limitation | P2 | Deferred (optional) | P0-5 | contention sweep |
| P3-1 README rewrite, docs | W20 | P3 | Not started | P0-5 | README runs end to end for a new user |
| P3-2 Presentation rebuild and compile | W6, W13, W24 | P3 | Not started | P0-5, P1-4, P2-1 | `presentation/main.pdf`; per-slide check |

## Weakness index

| ID | Short description | Priority | Status | Resolved by |
| --- | --- | --- | --- | --- |
| W1 | Battery mechanism not modelled; sweep uses a 15 J battery | P0 | Not started | P0-2 |
| W2 | High/Good cell dominated by offload | P0 | Not started | P0-4 |
| W3 | Network reading uninformative (i.i.d. shadowing, resample, fixed AGV); confirmed [observed] | P0 | Not started | P0-3 |
| W4 | Light-local worse per delivered item; no retries | P0 | Not started | P0-2 |
| W5 | No objective, oracle or RQs | P0 | In progress (definitions done; oracles in P0-4) | P0-1, P0-4 |
| W6 | Deck sweep not in code; no results shown | P0 | Not started | P0-5, P3-2 |
| W7 | Grasp success assumed | P1 | Not started | P1-2 |
| W8 | Radio parameters inconsistent | P0 | Not started | P0-3 |
| W9 | Gap overstated (Mao 2016, Pohland 2026 missing) | P1 | Not started | P1-4 |
| W10 | Interpretability argument weak | P1 | Not started | P0-4 |
| W11 | No confidence cascade | P1 | Not started | P1-3 |
| W12 | Misattached citations | P1 | Not started | P1-4 |
| W13 | Title and objectives overclaim | P3 | Not started | P3-2 |
| W14 | No sensitivity analysis | P2 | Not started | P2-1 |
| W15 | Primitive objects, not YCB; README wrong | P1 | Not started | P1-1 |
| W16 | pandas missing; nothing pinned | P1 | Validated 2026-11-28 | P0-0 |
| W17 | No automated tests | P0 | Validated 2026-11-28 | P0-0 |
| W18 | Results not versioned | P3 | In progress (manifest writer done; criterion needs thesis figures) | P0-0, P0-5 |
| W19 | Predicted success never affects physics | P1 | Not started | P1-2 |
| W20 | README outdated | P3 | Not started | P3-1 |
| W21 | Possible `CycleOutcome` import error in `sim/multi_cycle.py` | P0 | Validated 2026-11-28 (not a bug) | P0-0 |
| W22 | Rule table duplicated in `analyze_sweep.py` | P1 | Not started | P0-4 |
| W23 | Analysis section 7 holds only through distance mix (description corrected) | P0 | Not started | P0-3 |
| W24 | Presentation inconsistencies (25% vs 30%, delay dots, grip force, 7 vs 5, Today marker, subtitle) | P3 | Not started | P3-2 |
| W25 | No motion energy, fixed AGV position | P0 | Not started | P0-2, P0-3 |
| W26 | 10-cycle runs too short | P0 | Not started | P0-2 |
| W27 | Seed pairing breaks after first offload (strict xfail test exists) | P0 | Not started | P0-3 |
| W28 | IK tip error 16 to 70 mm, median 48 mm | P1 | Not started | P1-0 |

## Open decisions (owner input needed)

| Decision | Needed by | Status |
| --- | --- | --- |
| Objective function and P95 latency limit | P0-1 | Decided 2026-11-28: items per shift, P95 perception latency ≤ 1.0 s (13 s cycle) |
| Keep the per-pick framing or reframe (GPU power-gating, accuracy against stall, fleet) | after P0-2 | Open; decide from the throughput-best vs energy-best gap (`docs/objective.md` Section 3) |
| Canonical battery threshold (25% or 30%) | P0-4 (threshold sweep may settle it) | Open |
| Heavy grasp model | P1-2 | Open |
| Hardware availability (Jetson, router for tc/netem) | P2-3 | Open |
| Final thesis title | P3-2 | Open |

## Baseline record (fill in during P0-0)

| Item | Value |
| --- | --- |
| Commit hash | `a1581a4` (model identical to `5ac0ea1`: both sweep CSVs have the same md5 as output from `5ac0ea1`) |
| Python version | 3.13.18 |
| `pip freeze` saved to | `requirements.lock`; a fresh venv from it passes `pytest` and reproduces `seeds30_analysis.txt` |
| `--quick` sweep output path | `results/baseline-a1581a4/quick.csv` (+ manifest) |
| `--seeds 30` sweep output path | `results/baseline-a1581a4/seeds30.csv.gz` (+ manifest), 1,920 runs, 15,816 cycles |
| analyze_sweep section 1 summary [observed] | cycles per seed (cap 160): rule-based 159.9, always-light 160.0, always-heavy 69.1, always-offload 138.2. Energy per seed: 74.8, 5.1, 137.8, 55.3 J. Mean latency: 0.260, 0.080, 0.399, 4.056 s. Delivery: 91.4%, 85.4%, 95.5%, 94.9%. All ± 95% CI in `seeds30_analysis.txt`. |
| Other [observed] | always-offload p95 latency 16.9 s, max 148 s (far base stations). Offload-rate diagnostic: no within-distance correlation between decision-time and upload rate (W3). s8: 5/5 delivered, 10.9 to 11.9 s per cycle, IK tip error median 48 mm (W28). |

## Planned schema changes (from `docs/objective.md` Section 7)

Implement in P0-2 (energy, retries, runs file) and P0-3 (upload rate). Mark each row done with its commit.

| Change | Task | Done |
| --- | --- | --- |
| Per-attempt rows with `item_index`, `attempt_index` | P0-2 | no |
| `latency_s` renamed `perception_latency_s`; new `attempt_duration_s` | P0-2 | no |
| Energy breakdown columns; `energy_j` becomes the attempt total | P0-2 | no |
| `soc_after`, `policy_id`, `scenario_id` | P0-2 | no |
| `runs.csv` per-run summary (delivered, attempts, skipped, energy, end reason, end time, switches) | P0-2 | no |
| `upload_rate_mbps` separate from decision-time `data_rate_mbps` | P0-3 | no |

## Citation checklist (P1-4)

| Claim | Where used | Source to check | Checked |
| --- | --- | --- | --- |
| Battery level used in online offloading | gap slide | Mao, Zhang, Letaief, IEEE JSAC 34(12), 2016 | no |
| Onboard GPU shortens mobile manipulator runtime by hours | motivation | Pohland et al., arXiv:2603.18284 | no |
| Robot power: inference 13.35 W, comms 4.25 W, standby 4.04 W | power model | RRTO, arXiv:2507.21739 | no |
| 400 ms grasp-network latency on Jetson | `sim/paths.py` | DVFO (Zhang et al. 2024): confirm the table exists | no |
| 0.85 light-model success | `sim/paths.py` | TinyML survey (Schizas et al. 2022): likely does not support it | no |
| "5 h to 2 h" runtime | slide 12 | no source given | no |
| GR-ConvNet as heavy model | plan | Kumra et al., IROS 2020 | no |
| Correlated shadowing model | plan | Gudmundson (cited from memory) | no |

## Change log

| Date | Change |
| --- | --- |
| 2026-11-28 | Handover created from the synced repository copy and the critical review. Two review errors were corrected: the sweep battery is 15 J, not 360 kJ, and the scene has primitive shapes, not YCB objects. |
| 2026-11-28 | Session 2: cloned the public repository and ran the code. P0-0 validated: pandas added, `requirements.lock`, 56 tests + 1 strict xfail (W27), run manifest writer, baseline in `results/baseline-a1581a4/`, `scripts/diag_offload_rates.py`. HANDOVER corrections: W21 is not a bug; W23's expectation does hold in aggregate, through distance mix; W3 confirmed [observed]; unknowns in Section 0 settled; added W28 (IK tip error) and task P1-0. Next task: P0-1, which needs the owner's decision on the objective. |
| 2026-11-28 | Session 2, P0-1: owner chose the objective and the 13 s cap. `docs/objective.md` written with items per shift as the primary metric instead of items per charge, because under items per charge the best table provably ignores the battery bit (Proposition 1, checked in `results/check-soc-independence-3b22bff/`). Next task: P0-2 (energy model), then P0-3; both are now unblocked. |