# Research gaps for the P2P fleet reallocation question

**Branch:** `phase3-p2p-fleet`. **Date:** 2026-12-25. **Stage:** literature only.

**Sources.** Everything here comes from the eight researcher notes. The full evidence is in `reports/P2P fleet task reallocation.md` and [papers.md](papers.md).

**Labels:**
- **[real]**: measured on real robots or in a real plant.
- **[sim]**: simulation.
- **[assumption]**: an input someone chose.
- **our arithmetic**: values derived here from published or assumed numbers.

**Working question.** When the central controller or its Wi-Fi link fails, how much work does an AGV/AMR fleet lose? Can peer-to-peer (P2P) reallocation recover it better than a simple backup plan?

## Bottom line

**None of the three gaps is strong enough yet to justify building a P2P scheme.**

- **Gap 2 is already answered by measured numbers.** Its loss is tiny.
- **Gap 3 is broad and rests almost entirely on assumed inputs.**
- **Gap 1 is the one worth testing.** It is the most open, and it sits closest to the working question. But its deciding input, how often and how long fleet controllers go down, has no published measurement.

**Recommendation: Gap 1, gated by the one-day headroom check in [headroom_plan.md](headroom_plan.md).** If a perfect reallocator gains less than 5% over the best simple fix across the plausible set, stop.

## Gap 1: work lost when the fleet controller goes down, against a fair simple fix

**Closest papers**

| Paper | What it did | Why it falls short |
|---|---|---|
| Mansournia 2026, IEEE Access (full text) | Killed the fleet manager at 8 s. Central control recovered 0 of 10 times; rule-based P2P failover recovered 10 of 10, mean 25.16 s [sim]. | 2 robots only. The central side had no backup. Robots finished their in-flight goals but had no queue. |
| Dias et al. 2004, ICRA (full text, pre-2015) | Argues that losing the link to the central task holder while a robot dies "can result in the task … remaining incomplete". | Untested. Proposes replicating the task list on every robot, also untested. |
| Bapat et al. 2022, IEEE Access (full text) | A pre-agreed offline "playbook" beats consensus allocators when messages almost never arrive [sim]. | Not tested against a controller failure. |
| Matos et al. 2021, Robotics (full text) | Robots in a dead zone keep following their last path. | Central design only; no throughput numbers [sim]. |
| Schmidt et al. 2020 (full text) | Calls industry's hot or warm standby controllers "costly". | Gives no takeover times. |

**Why it is still open.** We found no published paper that does any of the following:
- fails the controller in a fleet of more than 2 robots;
- gives the central side a hot standby or a preloaded task queue;
- reports the work lost over a shift.

The central baselines that exist are "do nothing" (Mansournia) or static routing (Boccella et al. 2020).

**Simple fixes that could make it pointless**

- **A short preloaded task queue on each robot (F1 in the headroom plan) plus a hot-standby controller (F2).**
  - Robots already finish in-flight goals without the manager (Mansournia). Under VDA 5050, a disconnected vehicle finishes its released "base" (grey literature).
  - Each robot could therefore ride out an outage about as long as its queue. With q = 3 items of roughly 20 s each, that is about one minute. The 20 s is 12 s per successful pick plus 8 s of travel: own physics-simulation data plus an assumption (our arithmetic).
  - A standby with a 30 s failover shortens a 10-minute outage to a gap that queue covers.
  - Together these could remove almost all controller-outage loss.

**Numbers needed**

| Quantity | Published measured value? |
|---|---|
| Controller outage frequency and duration | **None found.** Only qualitative "single point of failure" statements (De Ryck et al. 2020; Schmidt et al. 2020). Vendor targets such as 99.9% are grey literature and unverified. |
| Standby failover time | **None found.** |
| How many tasks a robot may hold locally | No peer-reviewed value. VDA 5050 defines the "base" but gives no depth (grey literature). |
| Detection timeout | **No fleet-manager measurement.** Values in use: 3 s [assumption] (Mansournia); a 1 s heartbeat stop in a real plant design (Arendt et al. 2025); 300 ms (vendor paper, Sathya et al. 2026). |
| Per-task service time | Own physics-simulation data (carry-over), not real robots. |

## Gap 2: per-vehicle Wi-Fi drops, mesh relay or P2P handover vs better roaming or offline continuation

**Closest papers**

| Paper | What it measured |
|---|---|
| Bang, Shin & Paek 2025 (full text) | 1,164 drops of 3 s or more over 108 days, >80 AGVs, 5,489 s in total, 0.00082% of logged time; 27% of all drops and up to 81% of drops over 6 s tied to roaming [real]. |
| Bae, Shin & Paek 2025 (full text) | 1,131 drops of 3 s or more, 181 over 6 s; mean 3.0–9.3 s, max 30 s [real]. |
| Arendt et al. 2025 (full text) | A 1 s heartbeat stop in a central design [real plant]. |
| Fink et al. 2022 (full text) | Two Wi-Fi radios with duplication roughly halve tail latency [real lab]. |
| Segura et al. 2024 (full text) | Wi-Fi plus 5G duplication gave 0 loss [real lab]. |
| Haxhibeqiri et al. 2018 (full text) | A mesh relay cut robot-to-robot latency maxima to ~10 ms [real testbed]. |

**Why it is still open.**
- We found no published paper that measures the tasks or time lost per drop, including the stop-and-restart cost.
- We found none that compares a mesh relay or P2P handover with better roaming, dual links, or letting the robot finish its current task offline.

**Simple fixes that could make it pointless**

- **Let robots finish their current task through a drop**, which is VDA 5050-style continuation.
- **Fix roaming**: roaming failures account for 27% of all drops and up to 81% of the long ones.
- **Add a second radio.**

**Numbers needed**

| Quantity | Published measured value? |
|---|---|
| Drop rate and duration | **Measured, one plant.** About 0.13 drops of 3 s or more per AGV-day with a mean of ~4.7 s, i.e. about 0.6 s of outage per AGV per day (our arithmetic on [real] totals; an upper bound per AGV). |
| Restart cost per drop | **None found.** |
| Throughput lost per drop | **None found.** |

**Verdict.** The measured numbers already settle this gap. Even ×10 the measured rate, with an assumed 1-minute restart penalty per drop, the loss is about 13 s per AGV-day, under 0.05% of an 8 h shift (our arithmetic; the restart penalty is an assumption).

## Gap 3: breakdowns, order spikes and communication loss together, with duplicated and orphaned tasks counted

**Closest papers**

| Paper | What it did |
|---|---|
| Olaizola-Arregui et al. 2025 (full text) | 23 of 26 disruption studies handle a single disruption type [review]. |
| Dias et al. 2004 (full text, pre-2015) | Robot death and message loss on 3 real robots, deliberately tested separately. |
| Webb et al. 2026 (abstract only) | AMR breakdown and demand change. |
| Hu et al. 2023 (full text, arXiv) | Breakdowns plus new tasks; no communication model. |
| Lienert et al. 2019 (full text) | Breakdown loss vs fleet size: up to ~11% at 97.5% availability [sim]. |
| Otte et al. 2020 (full text, author copy) | Duplicates scale with p(1−p) [theory]. |
| Verma et al. 2025 (full text) | Rejected tasks +34% to +74% under restricted communication [sim]. |

**Why it is still open.**
- We found no published paper that injects all three disruptions in the same runs.
- Detection delay is almost always zero in models.
- Duplicated and orphaned tasks are rarely counted.
- We found no published paper that counts them across a network split and merge.

**Simple fixes that could make it pointless**

- **A spare robot (F4) for breakdowns.**
  - A perfect reallocator with N robots cannot restore capacity lost to a broken robot, but a spare can.
  - Lienert's best strategy already stayed near the availability lower bound in small fleets [sim].
- **Nearest-idle dispatch with a waiting-time threshold for spikes.** Distance-based rules are competitive at high utilisation (Le-Anh et al. 2010; De Koster et al. 2004, snippet).
- **A preloaded queue for communication loss.**

**Numbers needed**

| Quantity | Published measured value? |
|---|---|
| Industrial AGV MTBF/MTTR | **None found.** The only field data are military and rescue ground robots from 2004–05: MTBF 6–24 h, 54% availability [real, not AGVs]. Simulation inputs range from an MTBF of 3 min to 97.5–99.5% availability [assumption]. |
| Intra-day peak-to-mean ratio | **None found** for AGV/AMR fleets. Scenario values only: 2× [assumption]; 4× and 7× in a non-peer-reviewed thesis. |
| Communication loss | Measured in one plant (Gap 2). |
| Failure-detection delay | **None found.** |

**Verdict.** Publishable as a simulation sweep. But every driver except link drops is assumed, so the result would be a sensitivity map, not an estimate. It is also wider than the working question.

## Recommendation and link to the headroom plan

**Pursue Gap 1, and only through the headroom check in [headroom_plan.md](headroom_plan.md).**

The plan was written for exactly this gap. It compares a perfect reallocator (P\*) with the best simple fix:
- F1: a preloaded queue, q = 1–3;
- F2: a hot standby with 5/30/60 s failover;
- F3: better coverage, calibrated on Bang et al.;
- F4: one spare robot;
- F1 + F2 combined.

It sweeps controller availability (0.999 / 0.99 / 0.95) and mean outage length (60 s / 10 min), because no measured value exists. Its stop rule is fixed in advance: stop if P\* gains less than 5% in every scenario of the plausible set (controller availability ≥ 0.99, measured or ×10 link drops, MTBF ≥ 24 h).

**What the literature predicts for that check** (our arithmetic on the plan's assumed values, not a result):

| Channel | Why the gain over the best simple fix should be small |
|---|---|
| Controller outage | Capacity lost cannot exceed 1 − A: 1% at A = 0.99, 0.1% at A = 0.999. F1 + F2 should recover most of even that. |
| Link drops | About 0.001% of fleet time (Bang et al., real). |
| Breakdowns | P\* and the central baseline both reassign a broken robot's queue whenever the controller is up. They differ only during controller downtime. |
| Spikes | The plan uses a fixed 8 s travel time [assumption], so which robot takes an order matters little. |

So **the most likely outcome is G < 5% everywhere in the plausible set**. That would stop the follow-on, with the literature finding as the reportable result: we found no published fair comparison and no measured controller-outage data.

**Two things to watch when the check runs.** These are observations only; the plan is not changed here.

1. **The stop rule counts items per shift.** At load ρ = 0.7, capacity lost in an outage can be made up later in the shift. The loss then appears as waiting time, not as missing items. The plan already reports the 95th-percentile wait, which is where any P2P benefit at moderate load would show.
2. **The plan omits traffic and congestion.** In Lienert et al., losses grew with fleet size beyond the availability bound: above 2% at 60 robots, and up to about 11% at 97.5% availability [sim]. If G stays small, fleet-level routing effects of this kind are the one mechanism the check cannot rule out.
