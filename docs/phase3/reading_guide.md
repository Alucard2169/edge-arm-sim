# Reading guide: P2P fleet task reallocation

**Branch:** `phase3-p2p-fleet`. **Date:** 2026-12-25. These are the ten papers worth reading yourself, in this order.

The order runs from framing, to measured failure data, to the one controller-crash test, to behaviour under bad links, to how to run a fair comparison. Each entry notes what the researchers could open; full records are in [papers.md](papers.md).

## Ten papers, in reading order

**1. De Ryck, Versteyhe & Debrouwere 2020, "Automated guided vehicle systems, state-of-the-art control algorithms and techniques", J. Manuf. Syst. 54:152–173, DOI 10.1016/j.jmsy.2019.12.002.** Full text (author manuscript, KU Leuven Lirias).
- *Why:* it is the standard map of AGV control. It splits AGV control into five core tasks, says industry is "almost all" central, and names the central unit as a single point of failure.
- *Take from it:* the vocabulary, the argument for SSI auctions plus consensus, and the idea that a rotating auctioneer removes the single point of failure. Note that its central-vs-decentral table has no numbers.

**2. Gerkey & Matarić 2004, formal analysis and taxonomy of multi-robot task allocation, IJRR 23(9):939–954, DOI 10.1177/0278364904045564.** Full text (author copy). Pre-2015, foundational.
- *Why:* it gives the MRTA taxonomy and the worst-case bounds: greedy is 2-competitive and online greedy is 3-competitive. It also gives message counts: O(m) per auction against n² for central.
- *Take from it:* its own advice that central assignment is likely better below about 200 robots. A P2P scheme has to beat that.

**3. Bang, Shin & Paek 2025, "Anomaly Detection of AGV Communication Failures in Factory Wi-Fi Network", IEEE ICTC, pp. 667–670, DOI 10.1109/ICTC66702.2025.11387901.** Full text. Read its companion, Bae, Shin & Paek 2025, DOI 10.1109/ICTC66702.2025.11389080, at the same time.
- *Why:* these are the only measured Wi-Fi outage counts from a production AGV fleet: 1,164 drops of 3 s or longer over 108 days, more than 80 AGVs, 5,489 s in total. They are also the only measured inputs in the headroom plan.
- *Take from it:* outages are per-vehicle, short (3–30 s) and mostly roaming-related. Check how the 4.7 s mean and the 0.13 drops per AGV-day are derived from the paper's totals.

**4. Arendt et al. 2025, private 5G vs Wi-Fi 6 for AGVs in a Miele plant, IEEE WFCS, DOI 10.1109/WFCS63373.2025.11077629.** Full text (authors' version).
- *Why:* it documents a real central design in which an AGV stops if a heartbeat is missing for 1 s. That is the true "central, no fix" baseline.
- *Take from it:* what the robot does offline is a design choice that sets the loss. Compare it with VDA 5050 (grey literature), where a vehicle finishes its released base.

**5. Mansournia 2026, IEEE Access, DOI 10.1109/ACCESS.2026.3761400.** Full text.
- *Why:* it is the only published experiment that kills a fleet manager. Central recovered 0 of 10 times; rule-based P2P recovered 10 of 10 in 25.16 s on average; an LLM decider recovered 3 of 10. All simulation.
- *Take from it:* how weak its central baseline is. There are 2 robots, no standby and no queue, and in-flight goals still finish. This is what the headroom plan's C0, F1 and F2 arms are designed to correct.

**6. Dias, Zinck, Zlot & Stentz 2004, "Robust multirobot coordination in dynamic environments", ICRA, pp. 3435–3442, DOI 10.1109/ROBOT.2004.1308785.** Full text (CMU pre-final copy). Pre-2015, foundational.
- *Why:* it has real-robot numbers for an auction team under 20–100% message loss and robot death. Cost rose 16–34%, lost acknowledgements duplicated tasks, and 100% loss sometimes beat 60%.
- *Take from it:* the untested failure case closest to ours, loss of the central task holder plus a robot death. Also its cheap fix: replicate the task list on every robot.

**7. Otte, Kuhlman & Sofge 2020, "Auctions for multi-robot task allocation in communication limited environments", Autonomous Robots 44:547–584, DOI 10.1007/s10514-019-09828-5.** Full text (authors' manuscript).
- *Why:* it shows how six auctions degrade under Bernoulli and Gilbert–Elliott loss. It also gives the closed form for duplicated tasks, which scales with p(1−p).
- *Take from it:* partial loss can be worse than total loss. "The auctioneer keeps every unacknowledged task" works as a built-in simple backup.

**8. Bapat, Bora, Herrmann, Azarm, Xu & Otte 2022, "Distributed task allocation algorithms for multi-agent systems with very low communication", IEEE Access 10:124083–124102, DOI 10.1109/ACCESS.2022.3224146.** Full text.
- *Why:* its pre-agreed "playbook" (fixed shares, then sweep the others' shares) beats four consensus allocators when messages almost never arrive.
- *Take from it:* the closest published analogue to the "robots keep working offline" fix. It also shows where P2P negotiation stops paying: it wins only when links are not near zero.

**9. Van Lon & Holvoet 2017, central OptaPlanner solver vs a dynamic contract-net multi-agent system for dynamic pickup and delivery, JAAMAS, DOI 10.1007/s10458-017-9371-y.** Full text (author copy).
- *Why:* it is the fairest central-vs-decentral comparison we found: same solver, same CPU budget, both arms tuned. Central cost was 94.2% of the multi-agent system's on average, but 112.3% when problems were urgent, dynamic and large at once (sim).
- *Take from it:* the comparison protocol, to copy for any later study. Note also that decentral wins only when all three conditions hold together.

**10. Lienert, Stigler & Fottner 2019, failure-handling strategies in a robotic mobile fulfilment system, ECMS, pp. 199–205, DOI 10.7148/2019-0199.** Full text (post-review manuscript).
- *Why:* it is the clearest fleet-level loss result under robot failures. At 99.5% availability the best strategy stays near the 0.5% availability bound. Loss grows to above 2% at 60 robots, and up to about 11% at 97.5% availability (sim, assumed failure rates). Pausing the whole fleet is far worse.
- *Take from it:* the idea of comparing loss against the availability lower bound, which is also how to read the headroom check. Note too that fleet size matters.

**If time allows:** Choi, Brunet & How 2009 (CBBA, DOI 10.1109/TRO.2009.2022423), Nayak et al. 2020 (DOI 10.1109/LRA.2019.2963646) and Olaizola-Arregui et al. 2025 (disruption review, DOI 10.1109/ACCESS.2025.3578757).

## Glossary

**Fleets and failures**

| Term | Meaning |
|---|---|
| AGV / AMR | Automated guided vehicle: follows fixed paths and is usually centrally controlled. Autonomous mobile robot: navigates freely and can make more decisions itself. |
| Fleet manager / master control | The central server that assigns tasks, plans routes, manages traffic and handles charging for all vehicles. VDA 5050 calls it "master control". |
| Single point of failure | One component whose failure stops the whole system, such as a central fleet manager with no backup. |
| Hot / warm standby | A backup controller that is already running and in sync (hot), or started and loaded with state when needed (warm). The takeover delay is the "failover time". |
| Heartbeat / timeout | A periodic "I am alive" message. Missing it for longer than the timeout (e.g. 1 s, 3 s) is treated as a failure. A heartbeat cannot tell a dead robot from a lost link. |
| MTBF / MTTR | Mean time between failures, and mean time to repair. |
| Availability | The fraction of time up, MTBF / (MTBF + MTTR). For example, 99% up means about 4.8 min down per 8 h shift. |
| Dead zone | An area with no network coverage, or an area isolated after a fault so the rest of the fleet keeps working. |
| Spare robot | An extra vehicle kept idle to replace a broken one (fix F4 in the headroom plan). |
| Preloaded / offline task queue | A few tasks given to a robot in advance so it can keep working while the controller is unreachable (fix F1). |
| VDA 5050 | German automotive-industry interface standard between AGVs and master control (grey literature, not peer-reviewed). On connection loss a vehicle completes the order up to the last released node (its "base") and then stops. |
| Open-RMF | Open-source middleware for coordinating mixed robot fleets through fleet adapters. |

**Task allocation methods**

| Term | Meaning |
|---|---|
| MRTA | Multi-robot task allocation: deciding which robot does which task. Gerkey & Matarić classify problems as ST/MT (single-task or multi-task robots), SR/MR (single-robot or multi-robot tasks) and IA/TA (instantaneous or time-extended assignment). |
| Central / decentralised / hybrid control | One computer decides for all, the robots decide among themselves, or a mix (e.g. central allocation with local motion control). |
| Heterarchical / holonic | Manufacturing-control terms for peer-level (non-hierarchical) control, and for architectures of autonomous cooperating units (e.g. PROSA). |
| Hungarian algorithm | Exact method for one-to-one assignment, polynomial time. A distributed version exists (DHBA, Chopra et al.). |
| Greedy / competitive ratio | Greedy assigns the best robot–task pair repeatedly. A k-competitive method is guaranteed at least 1/k of the optimum in the worst case. |
| Contract net (CNET) | A manager announces a task, robots bid, the manager awards it, and the winner acknowledges. Handshake versions block if one message is lost. DynCNET is a dynamic variant that allows reassignment. |
| Auction; SSI auction | Robots bid their cost for tasks. A sequential single-item (SSI) auction awards one task per round to the lowest bid; its travel cost is within 2× of optimal. A parallel auction awards all tasks at once and can be arbitrarily bad. |
| G-Prim | An auction variant (Otte et al.) that did relatively well when communication was poor. |
| Auctioneer | The node that collects bids and awards tasks. It can be central, a fixed robot, or a role rotated among robots. |
| CBBA / CBAA | Consensus-based bundle algorithm and its single-task version, the consensus-based auction algorithm. Each robot builds a bundle of tasks greedily, then robots agree by consensus on who wins each task. Peer-to-peer, it matches the central sequential greedy result and is guaranteed at least 50% of optimum when scores have diminishing returns. |
| ACBBA / PI / HIPC / DHBA | Variants: asynchronous CBBA; performance impact; a hybrid information and plan consensus method; distributed Hungarian. Nayak et al. compare all four. |
| Token passing (TP) | Only the robot holding a shared "token" may pick a task and plan, then it passes the token on. In Ma et al. the token is shared memory held by a central system. TPTS adds task swaps. |
| MAPD | Multi-agent pickup and delivery. Robots repeatedly take pickup-delivery tasks and must plan collision-free paths. "Lifelong" means tasks keep arriving. |
| Playbook | A pre-agreed, deterministic split of the work (Bapat et al.) that robots execute with no messages, sweeping each other's shares at the end. |
| Duplicated / orphaned task | A task done by two robots (often after a lost acknowledgement or a network split), or a task nobody owns after a failure. |

**Networks and communication**

| Term | Meaning |
|---|---|
| Message loss models | Bernoulli: each message is dropped independently with a fixed probability. Gilbert–Elliott: a two-state good/bad channel that gives bursty loss. Rayleigh: loss from signal fading with distance. |
| Network partition | The fleet splits into groups that can talk within each group but not to each other. Each group may allocate the same tasks, and conflicts are settled when the groups reconnect. |
| Roaming / handover | A moving robot switching from one Wi-Fi access point (or 5G cell) to the next. 802.11r/k/v are Wi-Fi standards that speed it up. A failed roam can turn into a multi-second disconnection. |
| Mesh / ad hoc network | Robots relay messages for each other directly, without access points. 802.11s is the Wi-Fi mesh standard. |
| Multi-connectivity / duplication | Sending each packet over two radios (two Wi-Fi links, or Wi-Fi plus 5G) so one loss does not matter. |
| Private 5G; sidelink | A 5G network owned by the plant. Sidelink is 5G or LTE device-to-device communication without the base station. |
| 99.9th / 99.99th percentile latency | The delay exceeded by only 0.1% or 0.01% of packets. This "tail" is what triggers heartbeat stops. |
| RSSI | Received signal strength indicator, used to decide when to roam. |

**Orders and spikes**

| Term | Meaning |
|---|---|
| RMFS | Robotic mobile fulfilment system: Kiva-style warehouses where robots bring shelves to pickers. |
| NVF / FCFS / EDD | Nearest vehicle first; first come, first served; earliest due date. These are simple dispatching rules. |
| Order spike; peak-to-mean ratio | A temporary jump in order arrivals, and the peak rate divided by the average rate. We found no measured AGV/AMR value; all values in the literature are assumed. |
| MMPP | Markov-modulated Poisson process: arrivals switch between a low-rate and a high-rate phase. One way to model spikes. |
| Load ρ (utilisation) | Arrival rate divided by fleet capacity. Near 1, any lost capacity becomes backlog that is hard to clear. |

**Learning, LLMs and study design**

| Term | Meaning |
|---|---|
| MARL / GNN | Multi-agent reinforcement learning, and graph neural networks (used to let each robot reason over nearby robots). |
| LLM agent | A large language model used to plan or allocate tasks, either alone or as a front end that writes constraints for a classical solver. |
| OOD test | Out-of-distribution test: evaluating on layouts, fleet sizes or failures not seen in training. |
| Headroom check; P\*; G | P\* is a perfect reallocator: no communication or coordination loss, instant optimal reassignment. G = items(P\*) / items(best simple fix) − 1. The planned check stops the follow-on if G < 5% everywhere in the plausible set ([headroom_plan.md](headroom_plan.md)). |
