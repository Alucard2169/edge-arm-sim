# Pre-registration: fleet reformulation and the degeneracy gate (P4-1)

Status: DRAFT, 2026-12-16. Values marked [owner] need the owner's confirmation before any fleet result is computed. Once confirmed, this file is frozen; later changes go in the change log at the bottom with a date and the reason, and any analysis decided after results are seen is labelled post hoc.

## Why this file exists

The single-robot study tested a decision that could not move the binding resource: placement changed at most 0.12% of energy and 0.6% of time per item (`docs/findings.md`, F1 and C1). That was visible from Propositions 1-2 before any simulation. The fleet reformulation could have the same flaw. With 2D grasp networks at about 20 ms per request and one request every 18 s or so per robot, an edge GPU would not reach 80% load until several hundred robots. So the first experiment checks whether any scheduler can do much better than simple ones, and the rest of the thesis is planned from its outcome.

## Problem

N AGV-mounted arms work the aisle model of the single-robot study and share one Wi-Fi cell and one edge GPU server. Each pick attempt needs one grasp prediction. For each request the system chooses:

- the model: light (GG-CNN2 class) or heavy;
- the site: on the robot or on the edge server;
- the order in which the edge server serves queued requests.

Objective: fleet items delivered per shift. Constraint: per robot and per run, the 95th percentile of attempt cycle time is at most 13 s (computed per run, not pooled across seeds). Reported alongside: Jain fairness of items per robot, edge utilisation, P99 cycle time, and energy per item (logged for continuity, not optimised).

## Factors (every factor has a reason)

| Factor | Levels | Reason |
|---|---|---|
| Fleet size N | 1, 2, 4, 8, 16, 32, 64 [owner] | Contention is the mechanism under study; N = 1 reproduces the old result |
| Edge service time per heavy request | S1 0.02 s (2D grasp CNN on a desktop GPU, cited GR-ConvNet v2 figure); S2 0.28 s (6-DoF grasping, cited Contact-GraspNet figure, hardware unstated); S3 1.1 s (open-vocabulary detection, cited Grounding DINO on Jetson AGX Orin) | Perception cost decides whether contention exists at realistic N |
| Heavy model on the robot | 3x and 10x the edge time [owner; choice, no hardware] | Decides whether local execution is a real alternative to a congested edge |
| Light model | 0.03 s on the robot (choice, as before) | Unchanged from the single-robot study |
| Grasp success | per object, from `results/p1-2-final-ceffbec/trials.csv`; object drawn per item; retries on the same object | Fixes the independent-retry shortcut found in the audit (`docs/findings.md`, C3) |
| Wireless | existing 3GPP InF model, plus airtime shared among robots in the cell | Uploads compete for the same cell |
| Access-point layout | end-AP, mid-AP, two-AP | Unchanged; held-out layout used for generalisation later |
| Shift | 4 h primary (ends on the clock for both robots, C1), 8 h secondary | Keeps the battery from confounding the contention result |

Robot profiles: industrial and light, as in `docs/parameters.md`.

## The degeneracy check (H0)

For each cell (N, S, on-robot multiplier, robot, layout):

- Simple set: always heavy on robot; always heavy on edge served first-come-first-served; greedy earliest-finish site choice per request; earliest-deadline-first on the edge. Thresholds tuned on tuning seeds 0-29.
- Upper reference: for N <= 8, an offline clairvoyant CP-SAT schedule over a 30-minute window (an upper bound on any online policy over that window); for all N, a fluid bound with an edge-capacity constraint, extending Propositions 1-2.
- Gap G = (upper reference - best simple) / best simple, in items per shift, on evaluation seeds 30-59 with common random numbers.

A cell is non-degenerate if G >= 3% and the lower end of its paired 95% CI is above 1% [owner: both thresholds].

Decision rule, applied on 31 January 2027:

- GO: at least one perception regime has non-degenerate cells at some N <= 32. The thesis studies scheduling in those regimes, and says plainly that S1-type perception does not need it, if that is the outcome.
- NARROW GO: only S3, or only N = 64. The thesis is scoped to heavy perception or large fleets, and the scope is stated in the title page abstract.
- NO-GO: no non-degenerate cell. The thesis reports the single-robot result (with corrections C1-C4) and the fleet result as two negative results, with the bound as the diagnostic that predicts both.

## After a GO (registered now, run later)

- H1. A plan-aware least-slack scheduler (using each robot's known motion and travel times) closes at least half of G in the non-degenerate cells.
- H2. Learning is evaluated only where the best heuristic leaves at least 3% to the upper reference. The ladder is: predictor plus heuristic, then a LinUCB contextual bandit, then one masked-PPO agent. Each rung must beat the previous one on held-out seeds to justify its cost.
- H3. Rankings found on two layouts hold on the third (held out), and on fleet sizes not used for tuning.

## Statistics

- Seeds: tuning 0-29, evaluation 30-59, common random numbers for every policy.
- Per cell: paired difference with a t-interval, plus a bootstrap interval over seeds.
- Tail metrics computed per run, then summarised across runs.
- Multiple testing: Holm within each hypothesis family (H0, H1, H2, H3 separately), declared here in advance. This answers correction C2.
- Sensitivity: every cited latency swept across its stated range, with policies selected on tuning seeds and scored on evaluation seeds (the session-3 sensitivity study selected and scored on the same seeds).

## Validation of the new simulator

With N = 1, per-path Bernoulli success and an uncontended edge, the fleet simulator must reproduce `results/p0-5-e5c2dd8/` items per shift for the three fixed paths within 0.5%, on the same seeds. This is a test in `tests/`.

## What this file does not claim

No improvement is expected or promised. The outcome of H0 is open, and a NO-GO is a complete result.

## Change log

- 2026-12-16: draft written (P4-1). Awaiting owner confirmation of the values marked [owner].
