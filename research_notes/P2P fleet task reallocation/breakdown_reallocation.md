# Task reallocation after AGV/AMR breakdown, and whether breakdowns + order spikes + communication loss have been tested together

Compiled 2026-12-25. This is literature only: no simulation and no code. It feeds the follow-on question: "When the central controller or its Wi-Fi link fails, how much work does the fleet lose, and can peer-to-peer reallocation recover it better than a simple backup plan?"

Conventions used throughout:
- **Access level:** [FULL] = I read the full text (publisher copy, accepted manuscript or repository copy). [ABS] = abstract only. [SNIP] = search snippet or secondary summary only.
- **Number type:** (REAL) = measured on real robots or a real deployment. (SIM) = simulation output. (ASSUMED) = a parameter the authors chose, not a measurement.
- **Pre-2015 papers are flagged FOUNDATIONAL.** The user's rule is sources from 2015 onward, with peer-reviewed 2021-2026 first. The older papers are kept because the later work builds on them.
- **Retraction check:** I queried every DOI listed below in OpenAlex (`is_retracted`) on 2026-12-25 and none is flagged as retracted. For the first ~20 DOIs I also checked Crossref records, which showed no `update-to` notices. Crossref stopped responding later in the session, so the last few DOIs were checked in OpenAlex only.

---

## Q1. Which methods reallocate tasks after an AGV/AMR breakdown, and what recovery do they show?

### Takeaway
Six families of methods reallocate work after a vehicle fails:
- behaviour-based (ALLIANCE)
- market/auction re-trading (TraderBots, repeated auctions)
- field-based assignment
- central metaheuristic or RL rescheduling
- routing-level failure handling
- MDP/digital-twin planning

Recovery is rarely reported as "work lost vs. work recovered". Most papers report relative improvement against other rescheduling methods (e.g., -18.59% makespan), or graceful-degradation curves. The clearest fleet-level loss numbers are (SIM) throughput losses of about 0.5-11% as robot availability falls from 99.5% to 97.5% in a robotic mobile fulfilment system ([Lienert et al. 2019](https://mediatum.ub.tum.de/doc/1510085/706495.pdf)). The only real-robot reallocation numbers come from 3-robot lab teams (FOUNDATIONAL).

### Cited Findings
**Behaviour-based (ALLIANCE, FOUNDATIONAL 1998)**
- ALLIANCE is fully distributed. "Impatience" makes a robot take over a task a teammate is not progressing on. "Acquiescence" makes a robot give up a task it is failing at. Robots broadcast their current activity at rate rho_i. A robot declares a teammate dead after tau_i without hearing from it. Its stated design assumptions include "The communications medium is not guaranteed to be available", "If a robot fails, it cannot necessarily communicate its failure to its teammates" and "A centralized store of complete world knowledge is not available." [FULL] — [Parker 1998, author manuscript](https://www.eng.auburn.edu/~troppel/cooperative_robotics/Alliance_TRA.pdf); [DOI 10.1109/70.681242](https://doi.org/10.1109/70.681242)
- Experiments used teams of three R-2 real robots in a lab hazardous-waste cleanup task. There were >60 logged physical runs of the cleanup and >30 of box pushing (REAL). The experimenter removed robots (BLUE, then GOLD) mid-mission and the survivors took over their tasks. No time or throughput loss is quantified in the paper. For communication breakdown the paper says only that "performance in terms of time and energy may deteriorate", while the mission still completes. [FULL] — [Parker 1998](https://www.eng.auburn.edu/~troppel/cooperative_robotics/Alliance_TRA.pdf)

**Market-based re-trading (TraderBots, FOUNDATIONAL 2004)**
- Setup: 3 Pioneer II DX robots on 802.11b ad-hoc Wi-Fi (REAL), doing distributed sensing framed as a multi-depot TSP path problem.
- Results, mean cost in m (sd) / tasks succeeded / tasks failed, averaged over 3 runs (REAL):

  | Condition | Cost (sd) | Succeeded | Failed |
  |---|---|---|---|
  | Nominal | 121 (12) | 21.0 | 2.0 |
  | Partial failure | 140 (5) | 22.0 | 1.0 |
  | 20% message loss | 140 (5) | 24.0 | 0.3 |
  | 40% message loss | 153 (3) | 24.7 | 2.0 |
  | 60% message loss | 162 (9) | 25.3 | 0.7 |
  | 100% message loss | 159 (5) | 21.0 | 2.0 |

- Counts can exceed the 23 assigned tasks because tasks get duplicated when acknowledgements are lost.
- Robot-death tests (3 robots, 7 tasks): the tasks of killed robots were completed by the survivors after a visible detection delay. The delay is shown in figures but not given as a number. [FULL] — [Dias, Zinck, Zlot, Stentz 2004](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/dias_m_bernardine_2004_3/dias_m_bernardine_2004_3.pdf); [DOI 10.1109/ROBOT.2004.1308785](https://doi.org/10.1109/ROBOT.2004.1308785)

**Repeated auctions (FOUNDATIONAL 2010)**
- Unfinished tasks are re-offered for bids every time a robot completes a task. This is said to give robustness to robot malfunctions, delays and communication loss, evaluated in simulation and on real robots. I saw no numbers. [SNIP] — [Nanjanath & Gini 2010, RAS 58:900-909](https://doi.org/10.1016/j.robot.2010.03.011) (snippet via [UMN conservancy record](https://conservancy.umn.edu/items/0a561546-980b-4efa-9f40-02ba0b835642))

**Field-based vs. contract-net assignment for industrial AGVs (FOUNDATIONAL 2008)**
- Setting: an Egemin-derived simulated AGV transport system with 14 AGVs (SIM).
- The field-based method (FiTA) and DynCNET both beat standard CNET. In a stress test, CNET "requires about 2.5 times more time to complete the 45 transports" (SIM).
- FiTA degrades gracefully as message drop rises over 0/2/5/10/20% (ASSUMED levels). "Even with 20% message loss, FiTA performs still better as CNET without message loss" (SIM).
- DynCNET was not tested under loss because its message sequence blocks when a message is lost.
- AGV breakdowns were not tested in this paper. [FULL] — [Weyns, Boucké, Holvoet 2008, JAAMAS 17:288-319](https://lirias.kuleuven.be/retrieve/44560); [DOI 10.1007/s10458-008-9037-x](https://doi.org/10.1007/s10458-008-9037-x)
- Industrial context: Egemin AGV systems were "directly controlled by a central server" that plans and polls the vehicles. The decentralized agent architecture was built on real AGVs and tested in industrial simulations between 2004 and 2007. [FULL, partial read] — [Weyns & Holvoet, OOPSLA 2008 experience report](https://lirias.kuleuven.be/retrieve/44536)

**Central metaheuristic/RL rescheduling with AGV failures (2023-2026)**
- **DLSHFSP-AGV** (hybrid flow shop with concurrent machine and AGV failures):
  - Event-driven partial rescheduling. Tasks are grouped as retained / continued / reconstructed.
  - A stranded delivery stays with the failed AGV if its repair time is shorter than the nearest healthy AGV's travel time to the failure point. Otherwise that AGV takes it over.
  - Against 18 composite rules, NSGA-II and DDQN, over 27 instances x 20 runs: average improvements of 18.59% makespan, 41.05% machine idle time and 4.26% AGV travel distance (SIM).
  - There is no communication model and no "no-reschedule" reference. [FULL] — [Tang et al. 2026, IJIEC 17:295-316, doi 10.5267/j.ijiec.2025.9.003](https://www.growingscience.com/ijiec/Vol17/IJIEC_2025_65.pdf)
- **Dynamic material handling with constrained RL (RCPOM):**
  - "Unknown new tasks and unexpected vehicle breakdowns" are both dynamic events in the problem.
  - On training instances the normalised makespan/tardiness was 0.97/0.89 with the tardiness constraint met on 75% of instances. Comparisons: SAC 0.82/0.83 (62%), EDD 0.66/0.91 (86%), Random 0.02/0.00 (12%) (SIM).
  - The fleet size and breakdown parameters are not given in the text I read. [FULL via arXiv copy of the IJCNN 2023 paper] — [Hu et al. 2023](https://arxiv.org/abs/2305.13824); [ar5iv HTML](https://ar5iv.labs.arxiv.org/html/2305.13824)
- **Digital twin for an AMR shop floor:**
  - A bounded-time NSGA-II surrogate reschedules in 3-10 s, with MAPE ≤1.03% (makespan) and ≤0.94% (energy) against a high-fidelity Simulink twin (SIM).
  - Single-fidelity response latencies of 230-410 s "lead to unrecoverable congestion equivalent to 4-7 continuously waiting jobs" (SIM).
  - Scenarios: machine breakdown, AMR breakdown and demand change. [ABS] — [Webb, Tokhi, Alkan 2026, IJAMT](https://doi.org/10.1007/s00170-026-18802-2)
- **IoT/DES-coupled GA for an FMS with AGV transport:**
  - The tested disruption is a machine shutdown (from 4000 s, lasting 2400 s). AGV breakdown was not tested.
  - The DES vs. shop-floor completion-time gap was up to 7.1% (REAL vs. SIM). One GA optimisation took about 11 ± 3 min.
  - Tardiness was "significantly better" than FIFO and SPT rules under breakdown. The table values were not extractable. [FULL, first 100k characters] — [Yao, Alkan, Ahmad, Harrison 2020, Sensors 20(21):6333](https://www.mdpi.com/1424-8220/20/21/6333)

**Routing-level failure handling in a robotic mobile fulfilment system (2019)**
- Four strategies were compared: Ignore, Pause (whole fleet waits out the MTTR), Restart (re-route all robots) and Reroute (re-route only affected robots). Orders already assigned to robots "are not modified", so no task reallocation happens.
- Setup: 4-60 robots, 336 storage locations, 72 h simulated, 5 replications (SIM).
- Pause throughput "peaks at just 20 robots, and then starts decreasing". Reroute is best (SIM).
- With Reroute, the throughput loss vs. no downtime stays close to the 0.5% lower bound at 99.5% availability, rises above 2% at 60 robots, and reaches "as high as 11 percent" at 97.5% availability (SIM). [FULL] — [Lienert, Stigler, Fottner 2019, ECMS 2019 pp. 199-205](https://mediatum.ub.tum.de/doc/1510085/706495.pdf); [DOI 10.7148/2019-0199](https://doi.org/10.7148/2019-0199)

**MDP-based simultaneous allocation and planning with reallocation on failure (2024)**
- STAPU pre-plans reallocation from the more probable failure states first.
- Against sequential single-item auctions (which must be re-run on every failure), STAPU is "up to 10 times faster in cases" in computation, needs fewer replanning events, and gives a similar expected number of completed tasks (SIM).
- It assumes perfect communication and synchronisation. [FULL] — [Faruq, Lacerda, Hawes, Parker 2024, ACM TAAS 19, DOI 10.1145/3665499](https://www.cs.ox.ac.uk/David.Parker/papers/taas-stapu.pdf)

**Localized isolation instead of a fleet-wide stop (2026)**
- "Dead zones" let unaffected AGVs keep running around a malfunction or hazard instead of a system-wide emergency stop. For counter-clockwise trajectories with escaping, the authors prove collision-freedom and bounded delay. Throughput is compared to a full emergency stop. The abstract gives no numbers. [ABS] — [Ogorelysheva, Howar, Chen 2026, FMAS 2026, EPTCS 457:163-181, DOI 10.4204/EPTCS.457.12](http://arxiv.org/abs/2610.08524v2)

**Other relevant methods**
- **Centralized resilient allocation for heterogeneous robots:** an MIQP reallocates robots based on measured capability degradation (weather or attacks) rather than total failure. Tested in simulation only. [ABS] — [Mayya, D'Antonio, Saldaña, Kumar 2021, IEEE RA-L 6:1327-1334](https://doi.org/10.1109/LRA.2021.3057559)
- **CBBA:** a decentralized auction plus consensus. It is proven conflict-free and is robust to "inconsistencies in the situational awareness" and to "variations in the communication network topology". The abstract does not report robot-failure experiments. [ABS] — [Choi, Brunet, How 2009, IEEE T-RO 25:912-926](https://doi.org/10.1109/TRO.2009.2022423) (FOUNDATIONAL)
- **MURDOCH auctions:** a Contract-Net variant for "failure-prone autonomous robots", validated in physical manipulation and long-term autonomy experiments. I did not see failure-recovery numbers. [ABS] — [Gerkey & Matarić 2002, IEEE TRA 18:758-768](https://doi.org/10.1109/TRA.2002.803462) (FOUNDATIONAL)
- **RoSTAM:** an online MRTA framework validated against robot failure and new task arrival, compared with a state-of-the-art online auction. [ABS] — [Arif & Haider 2024, Intelligent Decision Technologies 18:1053-1076](https://doi.org/10.3233/IDT-230693)
- **Decentralized V2X task (re)allocation for autonomous industrial vehicle fleets:** a multi-agent simulation with problem scenarios that include breakdowns and obstacles. The abstract says the process "remains reliable" and gives no numbers. [ABS] — [Grosset, Fougères, Djoko-Kouam, Bonnin 2024, Integrated Computer-Aided Engineering 31(3):249-266](https://doi.org/10.3233/ICA-240735)
- **Battery-powered intra-factory robots:** MCTS planning that is quickly updated after "equipment or robot malfunctions". The baselines are a no-tree variant and "a decentralized approach that does not reassign tasks". No numbers in the abstract. [ABS] — [Goutham & Stockar, ACC 2024 (accepted per arXiv comments; DOI not seen)](https://arxiv.org/abs/2403.11034)
- **Multi-AGV maintenance with coloured Petri nets (3 AGVs):** a failed AGV is towed to a maintenance site by a recycle vehicle. The location of the maintenance site and the maintenance strategy "do have significant influence" on fleet performance (SIM). [ABS] — [Yan, Dunnett, Jackson 2018, RESS](https://doi.org/10.1016/j.ress.2018.06.003)
- **Holonic control (ADACOR):** validated on a pilot FMS with an AGV and an AS/RS in four cells, under scenarios with and without disturbances. I found no breakdown-recovery numbers. [SNIP] — [search result: Leitão & Restivo, FAIM 2005 / ADACOR](https://core.ac.uk/download/153403599.pdf)
- **Container terminals:** an improved moss-growth optimisation reschedules quay cranes, AGVs and yard cranes after AGV failures, with a plan-deviation term. Reported as faster than exact methods with small gaps. [SNIP, no DOI seen] — [TRID record](https://trid.trb.org/View/2739310)

### Inferences
- No paper in this set reports the quantity the follow-on study needs: work lost during the failure window vs. work recovered after reallocation, under a failed central controller. Recovery is reported as relative improvement between reallocation methods, or as degradation curves.
- The two strongest quantitative anchors point the same way. Throughput loss grows with fleet size for a fixed per-robot availability (Lienert), and slow decision latency (230-410 s) causes congestion that does not recover (Webb). In practice, detection and decision delay may matter as much as the allocation algorithm. This is an inference across different systems.
- Real-robot evidence for peer-to-peer reallocation (ALLIANCE, TraderBots) comes from 3-robot lab teams more than 20 years old. Industrial-scale evidence for decentralized AGV reallocation is simulation only (Weyns 2008; Grosset 2024).

### Gaps
- I did not open Otte et al. 2020 in full (Springer returned 503). Its message-loss model and numbers are not captured here.
- Nanjanath & Gini 2010, Gerkey & Matarić 2002, Grosset 2024, Webb 2026 and Arif & Haider 2024 were read at abstract or snippet level only. Their failure-recovery numbers, if any, are not captured.
- Holonic/heterarchical FMS papers with transport-resource breakdowns (ADACOR and the potential-field work of Trentesaux's group) were not opened. I have no numbers from them.
- De Ryck et al. 2021/2022 (JMS, decentralized SSI auctions for industrial AGVs) were found but not opened. I do not know whether they test vehicle failure.

---

## Q2. How are breakdowns modelled (MTBF, repair time, detection delay), and are the values measured or assumed?

### Takeaway
In every paper I read in full, breakdown parameters are assumed, not measured:
- an availability of 97.5-99.5% with a 3-min MTTR
- a fixed failure probability of 0.2 per transition
- a deterministic 500-unit repair time known in advance
- a scripted shutdown

Detection is nearly always instantaneous and perfect. Exceptions: ALLIANCE and TraderBots use communication time-outs or heartbeats but do not quantify the delay. The measured reliability data I found are field-robot MTBF (6-20 h, not AGVs) and one real-factory log of AGV Wi-Fi disconnections.

### Cited Findings
**Assumed parameters**
- **Lienert et al. 2019 (RMFS):**
  - Availability 100% (reference), then 99%, then 97.5-99.5% in 0.5% steps; MTTR 3 min (ASSUMED).
  - Exponential time between failures, Erlang-distributed repair duration, failures independent per robot (ASSUMED).
  - Breakdowns occur only before a robot starts its next route segment, never during loading or picking (ASSUMED).
  - The control system knows about a failure immediately; no detection delay is modelled. [FULL] — [Lienert et al. 2019](https://mediatum.ub.tum.de/doc/1510085/706495.pdf)
- **Tang et al. 2026:**
  - Machine and AGV failures "occur randomly". The repair time of a failed AGV is "assumed to be predictable or estimable in advance" (ASSUMED).
  - The worked example uses 500 time units of maintenance for the machine and for each affected AGV (ASSUMED).
  - The authors list stochastic repair times and urgent job arrivals as future work. [FULL] — [Tang et al. 2026](https://www.growingscience.com/ijiec/Vol17/IJIEC_2025_65.pdf)
- **Zhang et al. 2023 (FJSP-AMBRO):** one machine breakdown at a random machine and time, repair 20-100 s (ASSUMED); one rush order of 20-40% of jobs (ASSUMED). AGVs are assumed never to fail. Instances are extended Brandimarte instances (SIM). [FULL] — [Zhang et al. 2023, Systems 11(2):103](https://www.mdpi.com/2079-8954/11/2/103)
- **Yao et al. 2020:** an intentional machine shutdown at 4000 s for 2400 s (scripted). Detection by monitoring PLC status and cycle times. No AGV failure. [FULL] — [Yao et al. 2020](https://www.mdpi.com/1424-8220/20/21/6333)
- **Faruq et al. 2024:** permanent failure as a transition to a failure state with "fixed probability (we use 0.2 in our experiments)" from 90% of states by default (ASSUMED); 4 robots and 4 tasks by default; perfect communication (ASSUMED). [FULL] — [Faruq et al. 2024](https://www.cs.ox.ac.uk/David.Parker/papers/taas-stapu.pdf)
- **Hu et al. 2023 (IJCNN):** a broken AGV stops, returns its current task to the pool, and comes back after a per-AGV repair time. No values or distribution are given in the text I read. [FULL via arXiv] — [Hu et al. 2023](https://ar5iv.labs.arxiv.org/html/2305.13824)
- **Dias et al. 2004:**
  - Failures were injected by hand on real robots: robot powered off before or during execution; laser disconnected or gyro error introduced at a chosen point; message loss forced at 20-100% (experimental settings, not measured rates).
  - Detection used a lost connection or heartbeat. The authors note that "detection of a robot death is indistinguishable from a severe communications failure". [FULL] — [Dias et al. 2004](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/dias_m_bernardine_2004_3/dias_m_bernardine_2004_3.pdf)
- **Parker 1998:** robots removed by the experimenter (REAL robots, injected failure). Detection delay is a tuned parameter, tau_i: the time without a message before a teammate is assumed dead. [FULL] — [Parker 1998](https://www.eng.auburn.edu/~troppel/cooperative_robotics/Alliance_TRA.pdf)
- **Weyns et al. 2008:** message drop 0/2/5/10/20% (ASSUMED). The paper states, with no measurement given in the passage I read, that "in practical AGV transportation system, message loss in typical 1-2% with a maximum of 5%". Treat this as a practitioner claim, not a measurement. [FULL] — [Weyns et al. 2008](https://lirias.kuleuven.be/retrieve/44560)
- **Multi-AGV maintenance modelling (Loughborough):** "the failure rate is taken to be 8 per year", with Weibull-distributed failure probability (ASSUMED). [SNIP] — [Yan/Dunnett/Jackson RAMS 2019 record](https://repository.lboro.ac.uk/articles/conference_contribution/Maintenance_modelling_of_complex_automated_guided_vehicle_systems/9228542)

**Measured data**
- Field reliability of unmanned ground vehicles (urban search and rescue and military field robots, not industrial AGVs): MTBF "between 6 and 20 hours ... depending on the criteria used", from 10 studies of 15 UGV models (REAL). [SNIP] — [Carlson & Murphy 2005, IEEE T-RO 21:423-437](https://doi.org/10.1109/TRO.2004.838027) (FOUNDATIONAL)
- Real AGV Wi-Fi outages:
  - Setting: an automotive factory with "several dozen" AGVs controlled "by a central system over a wireless network" via Wi-Fi 6 access points, logged over 3.5 months.
  - 1,131 disconnections lasting ≥3 s and 181 lasting >6 s (REAL).
  - 331 events had complete kernel logs and were analysed into 8 recurring disconnection patterns.
  - The paper says such disconnections "may cause AGVs to stop unexpectedly or deviate from their intended paths". [FULL] — [Bae, Shin, Paek 2025, ICTC 2025 pp. 864-867, DOI 10.1109/ICTC66702.2025.11389080](https://nsl.cau.ac.kr/papers/ictc/ictc2025-bae-wifi-dmesg.pdf)

**Survey context**
- A survey of automated transport under interruptions in production and intralogistics concludes that transport interruptions are "not sufficiently considered" even though they significantly influence facility performance. [SNIP] — [Wior, Jerenz, Fay 2018, IJLSM 30:421](https://doi.org/10.1504/IJLSM.2018.093581) (snippet via [EconBiz](https://www.econbiz.de/Record/automated-transportation-systems-subject-to-interruptions-in-production-and-intralogistics-a-survey-and-evaluation-wior-ireneus/10011961425))

### Inferences
- Defensible starting values for a follow-on simulation, each with its type:
  - per-robot availability 97.5-99.5% with MTTR of a few minutes (ASSUMED, from Lienert)
  - field MTBF 6-20 h as a pessimistic bound (REAL, but not AGVs)
  - Wi-Fi outages of ≥3 s about 1,131 times in 3.5 months across several dozen AGVs (REAL)

  A per-vehicle outage rate cannot be computed from Bae et al. because the exact fleet size is not given.
- Detection delay is the least-modelled parameter. If it is varied explicitly (heartbeat time-out vs. outage duration), the follow-on study would add something the literature lacks. That is my inference from its absence in every paper I read.

### Gaps
- We found no published paper that reports measured MTBF or MTTR for industrial AGVs or AMRs from a deployed fleet. (Carlson & Murphy cover field UGVs. The Loughborough work assumes 8 failures per year.)
- We found no published paper that measures the time a central AGV fleet manager takes to detect a vehicle failure.
- I did not open the full text of Carlson & Murphy 2005, so per-dataset MTBF and MTTR values are not captured.

---

## Q3. Has anyone tested breakdowns, order spikes and communication loss together for AGVs/AMRs?

### Takeaway
We found no published paper that tests AGV/AMR breakdowns, order (demand) spikes and communication loss together in the same scenarios. We also found no published paper that injects a failure of the central fleet controller, or of its Wi-Fi link, and measures how much work an AGV fleet loses.

The closest papers cover two of the three disruptions, or cover them one at a time:
- Dias et al. 2004: robot death, communication loss and partial failure, tested separately on purpose.
- Webb et al. 2026: AMR breakdown, machine breakdown and demand change as scenarios, with communication integrity used as a confidence metric.
- Hu et al. 2023: vehicle breakdowns plus new tasks, no communication model.
- Arif & Haider 2024: robot failure plus new task arrival.
- Zhang et al. 2023: machine breakdown plus rush order, with AGVs that never fail.
- Tang et al. 2026: concurrent machine and AGV failures.

A 2025 systematic review finds that 23 of 26 intralogistics disruption papers handle a single disruption type, and that those mentioning several handle them "sequentially rather than simultaneously".

### Cited Findings
- **Olaizola-Arregui, Mediavilla, Onieva 2025 (systematic review):**
  - PRISMA review of 1,406 papers from 2018-2024, narrowed to 26 included articles.
  - "most studies (23 out of 26) focus on addressing single disruption types in isolation". Papers that acknowledge multiple disruptions "typically handle them sequentially rather than simultaneously".
  - 23 of 26 rely mainly on simulation. Only two report real-world testing.
  - Control architecture: centralized (2 papers) vs. decentralized (3 papers). "Hybrid architecture is scarcely addressed." [FULL] — [IEEE Access 13:104368-104381, DOI 10.1109/ACCESS.2025.3578757](https://deustoteka.deusto.es/server/api/core/bitstreams/d37ccff5-e1e1-417b-a91d-79ea514f191f/content)
- **Dias et al. 2004:** "the different failure conditions were studied separately in these experiments and hence the death handling was disabled during the testing of communication failures and partial robot failures."
  - The authors argue, without testing it, that a communication failure between the OpTrader (operator agent) and all robots, combined with the death of a robot holding tasks, "can result in the task assigned to the dead robot remaining incomplete".
  - This is the closest published statement of the follow-on scenario (central-node link loss plus vehicle death). It is not tested. [FULL] — [Dias et al. 2004](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/dias_m_bernardine_2004_3/dias_m_bernardine_2004_3.pdf)
- **Webb, Tokhi, Alkan 2026:** evaluated "under machine breakdown (MBD), AMR breakdown (AMRBD), and demand-change (DC) scenarios". Communication integrity is one of three dimensions that decide whether the fast surrogate's decisions are authorised. The abstract does not say whether the scenarios are combined. [ABS] — [IJAMT 2026](https://doi.org/10.1007/s00170-026-18802-2)
- **Hu et al. 2023:** new tasks and vehicle breakdowns belong to the same problem formulation. The text does not state that they co-occur in each episode. No communication model; a single policy assigns tasks, which implies a central dispatcher. [FULL via arXiv] — [Hu et al. 2023](https://ar5iv.labs.arxiv.org/html/2305.13824)
- **Arif & Haider 2024:** RoSTAM is validated against "robot failure and new task arrival". It is generic MRTA, not AGV-specific, and has no communication loss. [ABS] — [IDT 2024](https://doi.org/10.3233/IDT-230693)
- **Zhang et al. 2023:** machine breakdown and rush order, each occurring once ("occur only once, respectively"). AGVs never fail; no communication model. [FULL] — [Systems 2023](https://www.mdpi.com/2079-8954/11/2/103)
- **Tang et al. 2026:** concurrent machine and AGV failures. Urgent job arrivals are listed as future work; no communication model. [FULL] — [IJIEC 2026](https://www.growingscience.com/ijiec/Vol17/IJIEC_2025_65.pdf)
- **Communication loss alone (no breakdowns, no demand spikes):**
  - Weyns et al. 2008: AGVs under 0-20% message drop (SIM). [FULL] — [Weyns et al. 2008](https://lirias.kuleuven.be/retrieve/44560)
  - Otte et al. 2020: auctions under lossy auctioneer-bidder links. G-Prim and its repeated variant "perform relatively well when communication is poor", and re-sending winner data in later rounds helps multi-round auctions. [SNIP] — [Autonomous Robots 44:547-584](https://doi.org/10.1007/s10514-019-09828-5) (snippet via [dblp](https://dblp.org/rec/journals/arobots/OtteKS20) and search summary)
  - Verma et al. 2025: three decentralized allocators compared under limited range with Bernoulli, Gilbert-Elliott and Rayleigh-fading link models, and a varying number of tasks (SIM). [ABS] — [IEEE Access 13:171818-171830](https://doi.org/10.1109/ACCESS.2025.3614892)
- **Grosset et al. 2024:** decentralized V2X reallocation for industrial vehicle fleets, with scenarios including breakdowns and obstacles. The abstract mentions neither communication loss nor demand spikes. [ABS] — [ICA 2024](https://doi.org/10.3233/ICA-240735)

### Inferences
- A study that injects (a) vehicle breakdowns, (b) an order surge and (c) central-controller or Wi-Fi loss in the same runs, and reports work lost and recovered, would fill a gap documented by the 2025 review and by the absence of such papers in the strands I searched.
- Dias et al. explicitly disabled death handling during the communication tests. This suggests the interaction between failure detection and communication loss is the hard part. Under link loss, a heartbeat-based detector cannot tell a dead robot from a disconnected one, and that leads to duplicated tasks. My inference is that the follow-on study should report duplicated work as well as lost work.

### Gaps
- Webb et al. 2026, Arif & Haider 2024 and Grosset et al. 2024 were read at abstract level only. One of them could combine disruptions within a single run, but I could not verify it.
- Stopping point for this strand: I stopped after two consecutive searches added no new relevant peer-reviewed paper. They were searches 46 and 47 in the Search log: "Grosset Fougères autonomous industrial vehicles dynamic task reallocation breakdown V2X" and "decentralized multi-agent AGV task reallocation vehicle breakdown warehouse simulation 2025".

---

## Q4. Were central baselines fair (backup controller? could robots keep working offline)?

### Takeaway
In the papers I read, no central controller was ever made to fail. No central baseline had a backup or hot-standby controller, and no central baseline let robots keep working on cached plans when the controller was unreachable. Central rescheduling papers assume the controller is always available, with perfect and instant information. The decentralized-vs-central comparisons I found use weak opposite numbers in both directions:
- CNET as the "conventional" baseline (Weyns 2008)
- "a decentralized approach that does not reassign tasks" (Goutham & Stockar 2024)
- a fleet-wide pause or emergency stop as the failure baseline (Lienert 2019; Ogorelysheva 2026)

### Cited Findings
- **Central rescheduling papers** (Tang 2026, Zhang 2023, Yao 2020, Hu 2023, Lienert 2019, Webb 2026): the scheduler or controller is always available. None model controller failure, link loss to the controller, or a backup controller (my reading of each paper's model). [FULL/ABS as marked above] — [Tang 2026](https://www.growingscience.com/ijiec/Vol17/IJIEC_2025_65.pdf); [Zhang 2023](https://www.mdpi.com/2079-8954/11/2/103); [Yao 2020](https://www.mdpi.com/1424-8220/20/21/6333); [Hu 2023](https://ar5iv.labs.arxiv.org/html/2305.13824); [Lienert 2019](https://mediatum.ub.tum.de/doc/1510085/706495.pdf); [Webb 2026](https://doi.org/10.1007/s00170-026-18802-2)
- **Lienert et al. 2019:** the "Pause" strategy (all robots wait until the MTTR elapses) is explicitly a lower bound. Its throughput "peaks at just 20 robots, and then starts decreasing" (SIM). Comparing a peer-to-peer scheme against this kind of stop-everything response would overstate the peer-to-peer benefit. [FULL] — [Lienert et al. 2019](https://mediatum.ub.tum.de/doc/1510085/706495.pdf)
- **Ogorelysheva et al. 2026:** the baseline is a "system-wide emergency stop" for local problems. Dead zones keep the unaffected AGVs running. [ABS] — [EPTCS 457](http://arxiv.org/abs/2610.08524v2)
- **Goutham & Stockar 2024:** "centralized approaches improve resilience by immediately reassigning tasks". The decentralized baseline is one that "does not reassign tasks". [ABS] — [ACC 2024 / arXiv](https://arxiv.org/abs/2403.11034)
- **Weyns et al. 2008:** the decentralized methods are compared to CNET, not to a central server with failover. [FULL] — [Weyns et al. 2008](https://lirias.kuleuven.be/retrieve/44560)
- **Faruq et al. 2024:** the baseline is SSI auctions, also under perfect communication. Neither side faces link loss. [FULL] — [Faruq et al. 2024](https://www.cs.ox.ac.uk/David.Parker/papers/taas-stapu.pdf)
- **Bae et al. 2025:** in a real factory, AGVs are controlled "by a central system over a wireless network", and Wi-Fi disconnections "may cause AGVs to stop unexpectedly" (REAL deployment description). This supports the premise that a commercial central architecture degrades when the link drops. It gives no throughput-loss number. [FULL] — [Bae et al. 2025](https://nsl.cau.ac.kr/papers/ictc/ictc2025-bae-wifi-dmesg.pdf)
- **Reviews arguing for decentralization:**
  - Fragapane et al. 2021: AGV systems use a central unit for scheduling, routing and dispatching, whereas AMRs "can communicate and negotiate independently" and decentralize decisions. [ABS] — [EJOR 294:405-426](https://doi.org/10.1016/j.ejor.2021.01.019)
  - Draganjac et al. 2016: decentralized multi-AGV control validated in simulation with ten vehicles and experimentally on five Pioneer 3DX robots and two autonomous forklifts. The paper's PDF calls central planning a single point of failure that does not scale (snippet). [ABS] — [IEEE T-ASE 13:1433-1447](https://doi.org/10.1109/TASE.2016.2603781); single-point-of-failure wording [SNIP] via [author PDF on ResearchGate](https://researchgate.net/profile/Damjan-Miklic/publication/309056924_Decentralized_Control_of_Multi-AGV_Systems_in_Autonomous_Warehousing_Applications/links/5be55f684585150b2ba910b3/Decentralized-Control-of-Multi-AGV-Systems-in-Autonomous-Warehousing-Applications.pdf)
- **Dias et al. 2004:** the OpTrader is a central-ish node. The authors identify OpTrader link loss plus robot death as a failure case. Their proposed mitigation is to "disseminate knowledge of all tasks to all robots", which is effectively a replicated task list. They did not test it. [FULL] — [Dias et al. 2004](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/dias_m_bernardine_2004_3/dias_m_bernardine_2004_3.pdf)

### Inferences
- A fair central baseline for the follow-on study would include:
  - (i) a hot-standby controller with a realistic failover time
  - (ii) vehicles that finish their current, cached missions while offline
  - (iii) the same failure detector as the peer-to-peer scheme

  None of the papers I read provides this. Without it, any peer-to-peer advantage is likely to be overstated. That is an inference.
- Dias et al.'s idea of disseminating the full task list to all robots is a cheap "backup plan" that sits between pure central control and full peer-to-peer auctions. It is a natural middle baseline.

### Gaps
- We found no published paper that describes or evaluates failover (hot standby or replicated controller) for an AGV/AMR fleet manager. Vendor documents turned up in search but are not peer-reviewed evidence and are not used.
- We found no published paper that measures AGV fleet throughput during a real central-controller or Wi-Fi outage.

---

## Key paper records

Fields for each paper: problem | method | fleet | sim/real | communication model | failures tested | baselines | main result | left open | central-baseline fairness | access | retraction.

1. **Parker 1998, ALLIANCE.** IEEE TRA 14(2):220-240, [DOI 10.1109/70.681242](https://doi.org/10.1109/70.681242). FOUNDATIONAL.
   - Problem: fault-tolerant task (re)selection.
   - Method: behaviour-based impatience/acquiescence. Fleet: 3 R-2 robots (REAL).
   - Communication: periodic broadcast; availability not guaranteed; tau time-out.
   - Failures: robot removal and sensor failure (injected). Baselines: none.
   - Result: qualitative takeover, no numbers.
   - Left open: recovery cost, scale, independent subtasks only. Fairness: N/A (no central baseline).
   - [FULL]. Not retracted.
2. **Dias, Zinck, Zlot, Stentz 2004, TraderBots robustness.** ICRA 2004, pp. 3435-3442, [DOI 10.1109/ROBOT.2004.1308785](https://doi.org/10.1109/ROBOT.2004.1308785). FOUNDATIONAL.
   - Method: market re-trading. Fleet: 3 Pioneer II DX (REAL). Communication: 802.11b ad hoc; loss forced at 20-100%.
   - Failures: message loss, partial failure (laser/gyro), robot death before or during execution, re-entry. Each tested separately.
   - Baselines: nominal run.
   - Result: cost 121 m nominal → 140-162 m under faults (REAL). Killed robots' tasks were completed.
   - Left open: combined faults, detection-time numbers, scale. Fairness: N/A; OpTrader failure not tested.
   - [FULL]. Not retracted.
3. **Weyns, Boucké, Holvoet 2008, FiTA vs. DynCNET.** JAAMAS 17:288-319, [DOI 10.1007/s10458-008-9037-x](https://doi.org/10.1007/s10458-008-9037-x). FOUNDATIONAL.
   - Problem: adaptive transport assignment. Fleet: 14 AGVs (SIM, Egemin-derived). Communication: wireless LAN; drop 0-20%.
   - Failures: message loss only. Baselines: CNET.
   - Result: CNET takes about 2.5x longer for 45 transports; FiTA at 20% loss still beats CNET at 0% (SIM).
   - Left open: vehicle breakdowns. Fairness: no central server with failover.
   - [FULL, accepted manuscript]. Not retracted.
4. **Lienert, Stigler, Fottner 2019, failure-handling strategies in an RMFS.** ECMS 2019 pp. 199-205, [DOI 10.7148/2019-0199](https://doi.org/10.7148/2019-0199).
   - Method: four routing strategies; no task reallocation. Fleet: 4-60 robots (SIM). Communication: not modelled (central time-window routing).
   - Failures: availability 97.5-99.5%, MTTR 3 min, exponential/Erlang (ASSUMED).
   - Baselines: no downtime, Ignore, Pause.
   - Result: loss ≤11% at 97.5% availability; Reroute best (SIM).
   - Left open: operator access corridors, task reallocation. Fairness: central control assumed perfect; no controller failure.
   - [FULL, post-review manuscript]. Not retracted.
5. **Tang et al. 2026, DLSHFSP-AGV.** IJIEC 17:295-316, doi 10.5267/j.ijiec.2025.9.003.
   - Method: central partial rescheduling with NSGA-II-MDDQN. Fleet: v AGVs; example shows AGVs 1, 2, 4 (SIM).
   - Communication: none. Failures: concurrent machine and AGV failures with known deterministic repair (ASSUMED).
   - Baselines: 18 rules, NSGA-II, DDQN.
   - Result: -18.59% makespan, -41.05% machine idle time, -4.26% AGV travel distance.
   - Left open: urgent orders, stochastic repair. Fairness: controller always available.
   - [FULL]. Not retracted.
6. **Zhang et al. 2023, FJSP-AMBRO.** Systems 11(2):103, [DOI 10.3390/systems11020103](https://doi.org/10.3390/systems11020103).
   - Method: INSGA-II rescheduling. Fleet: AGV count not stated; Brandimarte instances (SIM).
   - Failures: one machine breakdown (repair 20-100 s, ASSUMED) and one rush order (20-40% of jobs). No AGV failures.
   - Baselines: NSGA, NSGA-II, SPEA2. Result: best IGD on 13/15 instances.
   - Left open: AGV breakdowns, cancellations. Fairness: N/A.
   - [FULL]. Not retracted.
7. **Faruq, Lacerda, Hawes, Parker 2024, STAPU.** ACM TAAS 19, [DOI 10.1145/3665499](https://doi.org/10.1145/3665499).
   - Method: MDP/LTL planning with anytime reallocation. Fleet: 4 robots by default (SIM; warehouse 123 locations).
   - Communication: perfect. Failures: p = 0.2 permanent failure (ASSUMED). Baselines: SSI auctions.
   - Result: up to 10x faster computation, fewer replans, similar expected tasks completed.
   - Left open: new task arrivals, imperfect communication. Fairness: both sides have perfect communication.
   - [FULL]. Not retracted.
8. **Hu et al. 2023, RCPOM for dynamic material handling.** IJCNN 2023 (per arXiv comments; DOI not seen).
   - Method: constrained RL. Fleet: not stated (SIM). Communication: none.
   - Failures: AGV breakdowns plus new tasks; parameters not given. Baselines: 5 dispatching rules and 6 RL variants.
   - Result: normalised makespan/tardiness 0.97/0.89 with 75% constraint satisfaction.
   - Left open: breakdown parameters, communication. Fairness: central dispatcher assumed always available.
   - [FULL via arXiv]. Retraction not checked (no DOI seen).
9. **Webb, Tokhi, Alkan 2026, confidence-aware multi-fidelity digital twin.** IJAMT, [DOI 10.1007/s00170-026-18802-2](https://doi.org/10.1007/s00170-026-18802-2).
   - Method: digital shadow + NSGA-II surrogate + Simulink twin. Fleet: not in abstract (SIM).
   - Communication: OPC-UA; "communication integrity" used as a confidence dimension.
   - Failures: machine breakdown, AMR breakdown, demand change. Baselines: single-fidelity twin.
   - Result: 3-10 s rescheduling; 230-410 s latency causes congestion equal to 4-7 continuously waiting jobs.
   - Left open: unknown at abstract level. Fairness: central twin assumed available.
   - [ABS]. Not retracted.
10. **Olaizola-Arregui, Mediavilla, Onieva 2025, systematic review.** IEEE Access 13:104368-104381, [DOI 10.1109/ACCESS.2025.3578757](https://doi.org/10.1109/ACCESS.2025.3578757).
    - 1,406 papers screened, 26 included. 23/26 single-disruption; 23/26 simulation-led; 2 real-world.
    - [FULL]. Not retracted.
11. **Bae, Shin, Paek 2025, AGV Wi-Fi disconnections.** ICTC 2025 pp. 864-867, [DOI 10.1109/ICTC66702.2025.11389080](https://doi.org/10.1109/ICTC66702.2025.11389080).
    - Setting: several dozen AGVs in a real automotive factory, central control over Wi-Fi 6.
    - Result: 1,131 disconnections ≥3 s and 181 >6 s in 3.5 months (REAL); 8 patterns.
    - Left open: throughput impact.
    - [FULL]. Not retracted.
12. **Otte, Kuhlman, Sofge 2020, auctions under lossy communication.** Autonomous Robots 44:547-584, [DOI 10.1007/s10514-019-09828-5](https://doi.org/10.1007/s10514-019-09828-5).
    - Compares six auctions (sequential, parallel, combinatorial, G-Prim, two repeated-parallel variants) under lossy links. G-Prim is best when communication is poor.
    - Conference version: MRS 2017, [DOI 10.1109/MRS.2017.8250928](https://doi.org/10.1109/MRS.2017.8250928).
    - [SNIP]. Not retracted.
13. **Grosset et al. 2024.** ICA 31(3):249-266. Decentralized V2X reallocation with breakdown scenarios (SIM). [ABS]. Not retracted.
14. **Arif & Haider 2024.** IDT 18:1053-1076. Robot failure plus new tasks, compared with an online auction. [ABS]. Not retracted.
15. **Ogorelysheva, Howar, Chen 2026.** EPTCS 457:163-181. Dead zones vs. emergency stop. [ABS]. Not retracted.
16. **Yao, Alkan, Ahmad, Harrison 2020.** Sensors 20(21):6333. Machine shutdown only; DES vs. shop-floor gap up to 7.1%. [FULL, partial]. Not retracted.
17. **Mayya et al. 2021.** RA-L 6:1327-1334. Centralized MIQP reallocating on capability degradation (SIM). [ABS]. Not retracted.
18. **Yan, Dunnett, Jackson 2018.** RESS. 3-AGV coloured-Petri-net maintenance and recycle-vehicle model (SIM). [ABS]. Not retracted.
19. **Carlson & Murphy 2005.** IEEE T-RO 21:423-437. Field UGV MTBF 6-20 h (REAL). FOUNDATIONAL. [SNIP]. Not retracted.
20. **Other foundational papers, all not retracted:**
    - Choi, Brunet, How 2009, CBBA, [DOI 10.1109/TRO.2009.2022423](https://doi.org/10.1109/TRO.2009.2022423) [ABS]
    - Gerkey & Matarić 2002, MURDOCH, [DOI 10.1109/TRA.2002.803462](https://doi.org/10.1109/TRA.2002.803462) [ABS]
    - Nanjanath & Gini 2010, [DOI 10.1016/j.robot.2010.03.011](https://doi.org/10.1016/j.robot.2010.03.011) [SNIP]
    - Stancliff, Dolan, Trebi-Ollennu 2009, "Planning to fail" (uses known robot failure rates in the initial allocation), [DOI 10.1109/ICSMC.2009.5346359](https://doi.org/10.1109/ICSMC.2009.5346359) [SNIP via [CMU RI page](https://www.ri.cmu.edu/publications/planning-to-fail-using-reliability-to-improve-multirobot-task-allocation)]
21. **Found but not opened (metadata only, all not retracted):**
    - De Ryck, Pissoort, Holvoet, Demeester 2022, JMS 62:135-144, [DOI 10.1016/j.jmsy.2021.11.012](https://doi.org/10.1016/j.jmsy.2021.11.012), and the 2021 JMS 59:310-319 companion (decentralized SSI auctions for industrial AGVs)
    - De Ryck, Versteyhe, Debrouwere 2020, AGV control review, [DOI 10.1016/j.jmsy.2019.12.002](https://doi.org/10.1016/j.jmsy.2019.12.002)
    - Raja, Habibi, How 2022, communication-aware CBBA, [DOI 10.1109/ACCESS.2021.3138857](https://doi.org/10.1109/ACCESS.2021.3138857)
    - Bossens, Ramchurn, Tarapore 2022, resilient robot teams review, [DOI 10.1007/s43154-022-00079-4](https://doi.org/10.1007/s43154-022-00079-4) [ABS]

---

## Preprints — not used as evidence
- "Progress-Based Fault Detection and Health-Aware Task Allocation for Heterogeneous Multi-Robot Systems", arXiv 2603.14622 (2026). The snippet says it evaluates detection delay and finds communication dropout the hardest fault family. [SNIP] — [arXiv](https://arxiv.org/html/2603.14622)
- "Decentralized Multi-Robot Task Allocation Under Degraded Communication: A Benchmark of Performance, Reliability, and Computation", arXiv 2609.13711 (2026). [SNIP] — [arXiv](https://arxiv.org/pdf/2609.13711)
- "A Two-Stage Reactive Auction Framework for the Multi-Depot Rural Postman Problem with Dynamic Vehicle Failures", arXiv 2411.04073 (central auction plus peer auction; 257 failure scenarios per snippet). [SNIP] — [arXiv](https://arxiv.org/html/2411.04073v2)
- "It Takes Two to Tango: A Holistic Simulator for Joint Order Scheduling and Multi-Agent Path Finding in Robotic Warehouses", arXiv 2602.13999 (2026). Simulator supports breakdowns and delays. [SNIP] — [arXiv](https://arxiv.org/html/2602.13999v1)
- "Robust Dynamic Material Handling via Adaptive Constrained Evolutionary Reinforcement Learning", arXiv 2506.16795 (2025). Follow-up to Hu et al. 2023. [SNIP] — [arXiv](https://arxiv.org/abs/2506.16795v1)
- "Network-Aware Control of AGVs in an Industrial Scenario: A Simulation Study Based on ROS 2 and Gazebo", arXiv 2509.06451 (2025). Packet loss matters more than delay for tracking error, and the AGV keeps its last velocity command (per snippet). [SNIP] — [arXiv](https://arxiv.org/pdf/2509.06451)
- "Task Allocation in Mobile Robot Fleets: A review", arXiv 2501.08726. [SNIP] — [arXiv](https://arxiv.org/pdf/2501.08726)
- "Heterogeneous Multi-robot Task Allocation for Long-Endurance Missions in Dynamic Scenarios", arXiv 2411.02062. [SNIP] — [arXiv](https://arxiv.org/html/2411.02062v2)
- "Trust-Gated Predictive Reallocation: A Bayesian Communication-Reliability Approach to Decentralized Multi-Robot Task Allocation Under Lossy Networks", Research Square 2026, DOI 10.21203/rs.3.rs-10380825/v1 (seen in Semantic Scholar citation list). [SNIP]
- "Optimizing Real-Time Rescheduling Mechanism for Flexible Manufacturing Systems Considering Equipment Fault Disturbances Using HGNN-PPO", Research Square 2026, DOI 10.21203/rs.3.rs-9700122/v1 (seen in Crossref list). [SNIP]
- "LLM-Guided Heuristic Design from Simulation Traces: A Case Study in Dynamic Production and AGV Scheduling", arXiv 2608.09343 (2026). [SNIP]
- Not used, and not a preprint: arXiv 2504.00683 (fuzzy-agent AIV fleet). Its journal-ref reads "American journal of business, 2025", a venue mismatch I could not verify. A self-published GitHub simulation ("mrta-failures") is code, not literature.

---

## Search log

All searches were run on 2026-12-25. "New" counts peer-reviewed relevant papers new to these notes. Preprints are noted separately.

| # | Database/engine | Exact query | Results shown | New relevant |
|---|---|---|---|---|
| 1 | OpenAlex API | AGV breakdown rescheduling | failed (rate-limited) | 0 |
| 2 | Semantic Scholar API | AGV breakdown rescheduling | failed (HTTP 429) | 0 |
| 3 | Crossref API (query) | AGV breakdown rescheduling flexible manufacturing | 20 shown (857,982 loose matches) | 1 (RCIM 2006 local rescheduling for decentralized AGVs, not opened) |
| 4 | WebSearch | AGV breakdown rescheduling flexible manufacturing system | 10 | 3 (Yao 2020; Zhang 2023; Tang 2026) |
| 5 | WebSearch | multi-robot task allocation robot failures reallocation | 10 | 3 (Faruq; Stancliff; Mayya) + 1 preprint |
| 6 | WebSearch | ALLIANCE architecture fault tolerant multirobot cooperation Parker | 10 | 1 (Parker 1998) |
| 7 | WebSearch | auctions multi-robot task allocation communication limited environments Otte | 10 | 2 (Otte 2020; Bapat et al. 2022 IEEE Access, not opened) |
| 8 | WebSearch | robust multirobot coordination dynamic environments robot death communication failure TraderBots | 10 | 1 (Dias 2004) |
| 9 | WebSearch | autonomous mobile robot warehouse robot breakdown task reassignment | 10 | 0 (forum and patents only) |
| 10 | Crossref API (title lookups) | ALLIANCE...; Robust multirobot coordination...; Auctions for MRTA...; Consensus-based decentralized auctions...; Sold!... | 3 rows each | 2 (Otte MRS 2017; Raja et al. 2022) |
| 11 | WebSearch | "AGV breakdown" dynamic scheduling machines and AGVs simulation | 10 | 2 (Loughborough AGV reliability line; digital-twin dynamic AGV scheduling, not opened) |
| 12 | WebSearch | AGV failure rush order dynamic rescheduling multiple disruptions | 10 | 2 (Olaizola review; Appl. Sci. 2023 delay matrix, not opened) + 1 preprint |
| 13 | WebSearch | decentralized AGV control communication loss central fleet manager single point of failure | 10 | 3 (Draganjac 2016; Logistics Research 2020 survey, not opened; MDPI Logistics 2025, not opened) + 1 preprint |
| 14 | Crossref API (title lookups) | 8 titles (Nanjanath; Mayya; Stancliff; Carlson; Fragapane; Zhang; Draganjac; Faruq) | 2 rows each | 3 (Nanjanath 2010; Carlson 2005; Fragapane 2021) |
| 15 | WebSearch | holonic control AGV breakdown flexible manufacturing reactivity experiment | 10 | 1 (ADACOR, snippet) |
| 16 | WebSearch | digital twin AGV fault rescheduling workshop | 10 | 2 (Appl. Sci. 2023 13(3):1762; NSF-hosted digital-twin rerouting, not opened) |
| 17 | WebSearch | robotic mobile fulfillment system robot failures performance | 10 | 0 (+1 preprint) |
| 18 | WebSearch | Nanjanath Gini repeated auctions robust task execution robot team failures | 10 | 0 |
| 19 | WebSearch | "Resilient task allocation in heterogeneous multi-robot systems" Mayya Kumar arXiv | 10 | 1 (Notomista et al. resilient energy-aware allocation, T-RO, not opened) |
| 20 | WebSearch | Carlson Murphy "How UGVs physically fail in the field" mean time between failures | 10 | 0 |
| 21 | WebSearch | Weyns Holvoet AGV transportation system decentralized field-based task assignment Egemin | 10 | 2 (Weyns 2008; De Ryck 2022) |
| 22 | WebSearch | automated container terminal AGV failure rescheduling | 10 | 2 (Lienert 2019; TRID AGV-failure terminal record) |
| 23 | WebSearch | vehicle breakdowns AGV dispatching rules simulation FMS performance | 10 | 1 (scitepress 2016 FMS reliability study, which excludes AGV breakdowns; snippet) |
| 24 | Crossref API (title lookups) | 6 titles (Lienert; De Ryck; Weyns; moss-growth terminal; De Ryck review; Otte MRS) | 2 rows each (one lookup failed) | 1 (De Ryck 2021 JMS) |
| 25 | WebSearch (extended) | multi-robot task allocation simultaneous robot failures communication dropouts new task arrivals evaluation | 9 | 2 (Arif & Haider 2024; Verma 2025) + 2 preprints |
| 26 | WebSearch | intralogistics disruptions systematic review AGV AMR multiple simultaneous disruptions | 10 | 2 (Olaizola 2025 confirmed; Wior 2018) |
| 27 | WebSearch | AGV fleet management server failure redundancy hot standby vehicles continue offline | 17 | 0 (vendor documents only) |
| 28 | Crossref API (title lookups) | 4 titles (Olaizola; Arif; Wior; Verma) | 2 rows each | 0 |
| 29 | Semantic Scholar API, forward citations | citations of Dias 2004 (146 returned), Otte 2020 (180), Lienert 2019 (8), keyword-filtered | 26 filtered rows shown | 4 (Bossens 2022; Khalastchi & Kalech 2019 FDD survey, not opened; Ogorelysheva 2026; RAIIC 2023 multi-UAV single point of failure, not opened) + 1 preprint |
| 30 | Semantic Scholar API | AGV breakdown task reallocation / fault tolerant task allocation automated guided vehicles / AGV fleet communication failure task allocation | all failed (HTTP 429) | 0 |
| 31 | OpenAlex API | AGV breakdown task reallocation (failed); fault tolerant task allocation automated guided vehicles (failed); AGV communication failure decentralized task allocation | 25 shown of 1,180 (third query) | 3 (Yan 2018 RESS; Chakraa 2023 RAS review, not opened; Energies 2022 AGV risk review, not opened) |
| 32 | WebSearch | Yan Dunnett Jackson multi-AGV system reliability Petri net failure maintenance optimisation | 10 | 1 (RAMS 2019 failure-rate assumption; 2017 IJAMT) |
| 33 | WebSearch | Otte Kuhlman Sofge G-Prim auction message loss probability robots tasks results | 10 | 0 |
| 34 | WebSearch | AGV system communication interruption wireless outage simulation throughput loss vehicles stop | 10 | 1 (Bae 2025 ICTC) |
| 35 | WebSearch | autonomous mobile robots intralogistics resilience demand surge robot breakdown simulation study | 10 | 1 (Goutham & Stockar, later confirmed ACC 2024) |
| 36 | WebSearch | Hu Jia He Fu Liu 2020 deep reinforcement learning AGVs real-time scheduling mixed rule breakdown | 10 | 1 (Hu C. et al. IJCNN 2023) |
| 37 | WebSearch | "Performance Availability Analysis of Autonomous Intralogistic Systems" | 10 | 0 (Karakaya & Hegmanns 2015: collisions, not failures) |
| 38 | WebSearch | dynamic flexible job shop AGV breakdown new job insertion deep reinforcement learning rescheduling | 10 | 0 |
| 39 | WebSearch | consensus-based bundle algorithm agent failure replanning lost agent tasks reassignment | 10 | 0 for failures (CBBA partial replanning covers new tasks only) |
| 40 | WebSearch | dynamic material handling AGV vehicle breakdowns new tasks reinforcement learning Hu Liu Yao journal | 10 | 0 (+1 preprint) |
| 41 | OpenAlex API | robot failure communication failure task allocation combined disruptions multi-robot | failed (rate-limited) | 0 |
| 42 | OpenAlex API | AGV breakdown communication failure order surge simulation | 20 shown of 113 | 1 (Webb 2026 IJAMT) |
| 43 | OpenAlex API | ADACOR holonic disturbance recovery AGV | 20 shown of 24 | 0 |
| 44 | WebSearch | AMR breakdown demand change scenarios rescheduling shop floor communication integrity | 10 | 0 |
| 45 | Crossref API (query) | AGV failure network outage decentralized task reallocation warehouse robots | failed twice (non-JSON response) | 0 |
| 46 | WebSearch | AGV fleet central controller outage peer-to-peer task reallocation experiment | 10 | 1 (Grosset 2024 ICA) |
| 47 | WebSearch | Grosset Fougères autonomous industrial vehicles dynamic task reallocation breakdown V2X | 10 | 0 |
| 48 | WebSearch | decentralized multi-agent AGV task reallocation vehicle breakdown warehouse simulation 2025 | 10 | 0 → STOP |

**Stopping point:** searches 47 and 48 were two consecutive searches with no new relevant peer-reviewed paper, so I stopped the strand there. (In the Q3 Gaps section these are referred to as "searches 46 and 47"; they are the same two searches, 47 and 48 in this table.) An earlier pair, searches 38-40, also returned nothing new, but search 42 then found Webb 2026, so I continued.

**Backward and forward reference chasing:**
- Backward: I followed references in the reference lists of Olaizola 2025, Dias 2004 (Zlot et al.), Lienert 2019, Tang 2026 and Weyns 2008. The Olaizola list yielded Hu 2020 C&IE, De Ryck 2021 JMS, Li et al. 2023 IJPR and Zhang, Yan, Hu 2024 JIM. The last two were not opened.
- Forward: Semantic Scholar citation lists for Dias 2004, Otte 2020 and Lienert 2019 (row 29). Parker 1998 has thousands of citations and was not chased forward; keyword searches were used instead.

**Lookups and note on Hu 2020:**
- Abstracts, retraction flags and some DOIs were also fetched by DOI from OpenAlex and Crossref. These were record lookups, not searches.
- I opened Hu, Jia, He, Fu, Liu 2020 (C&IE 149:106749). Its abstract (via search snippet) describes DQN mixed-rule AGV dispatching validated on a real shop floor case. It does not mention AGV breakdowns, although the Olaizola review cites it for handling breakdowns.

**Databases I could not reach, or reached only partly:**
- **IEEE Xplore:** pages render client-side and returned empty. I read IEEE papers via repository or author copies, or via OpenAlex/Crossref abstracts.
- **ScienceDirect:** HTTP 403.
- **SpringerLink:** HTTP 503 on article pages; PDF download blocked.
- **SAGE/IOS Press:** HTTP 403.
- **White Rose eprints:** domain blocked by the fetch tool.
- **LSBU repository:** TLS certificate error.
- **UMN Experts:** HTTP 403.
- **ACM DL:** not queried directly; the ACM paper was read via the author PDF.
- **Taylor & Francis, AAAI, IJCAI and AAMAS proceedings:** not queried directly; reached only through general web search.
- **Google Scholar:** not reachable with the available tools.
- **APIs:** Semantic Scholar and OpenAlex were intermittently rate-limited (worked for some calls). Crossref worked early in the session and failed late.

**Errors:**
- One fetch of a guessed arXiv ID (2010.04869) returned an unrelated physics paper and was discarded. No content from it is used.
