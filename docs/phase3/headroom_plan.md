# Headroom check: perfect reallocator against the best simple fix (plan only; NOT run)

**Status:** plan, 2026-12-25, branch `phase3-p2p-fleet`. Nothing has been run, and nothing is run without the owner's approval.
- **Budget:** one working day or less, laptop only, no physics and no trials.
- **Stop rule, fixed here in advance:** stop the follow-on if a perfect reallocator gains less than 5% over the best simple fix. The full rule is in §6.

## 1. Question

When the fleet controller, a robot's Wi-Fi link or a vehicle fails, or orders spike, how many more items per shift could **perfect** peer-to-peer reallocation deliver than the **best simple fix**?

If even a perfect reallocator gains less than 5%, a real peer-to-peer scheme cannot be worth a study. This follows the lesson of the thesis: compute the ceiling against the strongest simple policy first. In the thesis, adaptive rules added less than 3% over the best fixed rule, and a simple fix (GPU sleep) explained most of the offloading gain.

## 2. Model: a fleet layer over our single-robot model

**Script:** `scripts/p3a_fleet_headroom.py`, a new file. Thesis files and frozen scripts are not changed; they are only imported.

**Per robot (reused):** the frozen renewal–reward model of `scripts/q10b_final_analysis.py`, which gives each robot's delivery rate and power while it works.
- Setup e, three attempts on the robot, GPU awake.
- The pick durations and outcome rates come from the final experiment (physics simulation).
- 8 s of travel between stations [A].
- Battery limit from `sim/params.py`. Both robot profiles are run.

**Fleet:** N robots share one order pool.
- An order is one item, served by one robot.
- **Arrivals:** Poisson at load ρ times the fleet's capacity.
- **Order spike:** the rate is multiplied by k for 30 min in the middle of the shift [A].

**Failures.** All are two-state up/down processes in time, the same form as our link model:

| Failure | Values | Source |
|---|---|---|
| Robot Wi-Fi link | Disconnections over 3 s: about 0.13 per robot per day, mean about 4.7 s. Pessimistic version: ×10 the rate | Measured in a car plant (Bang, Shin & Paek 2025; our arithmetic from their totals) |
| Controller (fleet-wide) | Availability 0.999, 0.99 or 0.95; mean outage 60 s or 10 min | [A]. **We found no published measurement of controller outages** |
| Vehicle | MTBF 8 h, 24 h or 100 h; MTTR 10 min or 60 min | [A]. Field ground-robot MTBF is 6–20 h (Carlson & Murphy 2005, not AGVs). Simulation studies assume 97.5–99.5% availability with about 3 min MTTR |

**What a robot does when its link or the controller is down** (central baseline): it stops at the end of its current item.
- This is softer than the 1 s heartbeat stop in a real plant (Arendt et al. 2025).
- It is harder than VDA 5050, under which a robot finishes its released route (grey literature).

## 3. Policies compared (all with the same N robots, unless stated)

| Policy | Controller outage | Link outage | Breakdown | Spike |
|---|---|---|---|---|
| **C0** central, no fix | All robots stop after the current item | That robot stops after its item | The controller reassigns the broken robot's queue when it is up | Central dispatch, nearest idle robot |
| **F1** preloaded queue, q = 1, 2 or 3 tasks per robot | Robots finish their queue offline | Same | As C0 | As C0 |
| **F2** hot-standby controller, failover 5, 30 or 60 s | Outage shortened to the failover time | No help | As C0 | As C0 |
| **F3** better coverage | No help | Outages cut by the roaming-related share: 27%, or 81% of those over 6 s (Bang et al. 2025) | As C0 | As C0 |
| **F4** one spare robot (N + 1, the spare idle until needed) | As C0 | As C0 | The spare replaces the broken robot after a 5 min swap [A] | The spare helps only if idle |
| **F1 + F2** | Combined | Combined | As C0 | As C0 |
| **P\*** perfect reallocator (upper bound; N robots) | No loss: work goes on as if the controller never failed | No loss | The broken robot's orders go instantly to the best idle robot | Optimal assignment, no message cost, no duplicates |

- **Best simple fix,** chosen per scenario: the highest items per shift among F1 (q = 3), F2 (30 s), F3, F4 and F1 + F2.
- **F4 adds a robot.** It is therefore also reported at equal robot count: P\* with N + 1 robots against F4.
- **P\* is a ceiling.** It removes every coordination and communication loss, which no peer-to-peer scheme can do.

## 4. Measures

- **Items delivered per 8 h shift** (main).
- **Orders still waiting at the shift's end.**
- **95th-percentile order wait,** during and after the spike.
- **Items lost per failure type,** C0 against P\*. This is the "how much work does the fleet lose" number.

## 5. Scenario grid (fixed in advance)

**Grid:**
- N = 5, 10, 20
- ρ = 0.7, 0.9
- spike k = 1 (none) or 2
- controller availability 0.999 / 0.99 / 0.95 × mean outage 60 s / 10 min
- link: measured or ×10
- MTBF 8 / 24 / 100 h × MTTR 10 / 60 min
- the two robot profiles

That is 3 × 2 × 2 × 6 × 2 × 6 × 2 = 1,728 scenarios.

**Plausible set,** defined now before any result:
- controller availability ≥ 0.99
- link outages as measured, or ×10
- MTBF ≥ 24 h
- all N, ρ and k

The rest of the grid is reported as sensitivity only.

## 6. Stop rule (fixed in advance)

For each scenario: G = items(P\*) / items(best simple fix) − 1.

- **Stop the follow-on if G < 5% in every scenario of the plausible set.** Report "even perfect reallocation gains less than 5% over the best simple fix", with the largest G and where it occurs.
- **If G ≥ 5% in some plausible scenarios:** report which ones and why (failure type, N, ρ, spike), then stop for the owner's decision. Nothing peer-to-peer is built without approval.
- **The 5% threshold and the plausible set are not changed after the results are seen.**

## 7. Checks and run order (one day)

1. **Write the fleet layer:** a discrete-event simulation with fixed seeds, about 3 h.
2. **Two checks:**
   - With no failures and no spike, each robot's items per shift must match q10b's closed form within 1%.
   - P\* must never deliver fewer items than any simple fix in any scenario.
3. **Run the grid:** 30 shift seeds per scenario. Single thread, `nice -n 19`, the usual temperature pacing. Expected run time under 2 h.
4. **Report:** `docs/phase3/headroom_result.md`, labelled exploratory, about 2 h.

## 8. Limits known now

- **No traffic or congestion.** Robots do not block each other, so the check omits one way peer-to-peer coordination could help, and one way it could hurt.
- **Controller-outage and vehicle-breakdown values are assumptions.** We found no published measurement for factory AGV fleets. Only the Wi-Fi disconnection numbers are measured, in one plant.
- **The orders are single items with no deadlines.**
- **Pick times and success rates come from our simulation,** not real robots.
