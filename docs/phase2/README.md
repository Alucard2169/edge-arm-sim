# Phase 2 (C1 headroom pilot) — working documents

Status 2026-12-22: Step 1 (corrections) is done. The pre-registration is at v0.3: approved by the owner subject to the v0.3 changes, and committed. The pilot (Steps 3–4) has **not** been run and waits for the owner's "go".

| File | Content |
|---|---|
| `search_log.md` | Every literature query (2 rounds), sources, counts, round-2 screening decisions, gap wording |
| `lit_table.md` | Comparison table of the closest papers, with access level and peer-review status |
| `retry_calc.md` | Corrected retry calculation (+26% / −29% explained; equal-cap switching +17%), the equivalence margin, and the battery-limited version for both robots |
| `preregistration.md` | Hypotheses, policies, sample sizes, seeds, thresholds and analysis for the pilot |

| Script | Output |
|---|---|
| `scripts/q0_litsearch.py` (round 2; round-1 as-run copies in `results/q0-litsearch/round1/as_run_scripts/`) | `results/q0-litsearch/` |
| `scripts/q1_retry_calc.py` | `results/q1-retry-calc/` |
| `scripts/q2_power.py` (v1, superseded) | `results/q2-power/` |
| `scripts/q2_power_v2.py`, `scripts/q2_power_v2_table.py` (power recheck, pre-registration v0.2) | `results/q2-power-v2/` |
| `scripts/q2_power_v3.py`, `scripts/q2_power_v3_table.py` (two-way gate, Step 4 families, coverage and its correction; v0.3) | `results/q2-power-v3/` |

Labels used in all files: [measured] simulation run in this repository; [calc] computed from measured or sourced values; [source] taken from a cited paper or datasheet; [choice] decision fixed in the pre-registration.
