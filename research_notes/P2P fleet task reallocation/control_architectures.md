# Fleet control architectures for AGV/AMR fleets: central, decentralised and hybrid control

Compiled 2026-12-25. Literature only. Evidence means published peer-reviewed papers. Preprints and industrial documents are kept apart and labelled.

**Tags used throughout**
- Access level: **[FULL]** = I read the full text (publisher version or author-accepted manuscript, as stated). **[ABS]** = abstract only. **[SNIP]** = search-engine snippet or metadata only.
- Number type: **[SIM]** = measured in simulation. **[REAL]** = measured on real robots. **[REAL+EMU]** = real robot with network faults injected by emulation. **[ASSUMP]** = an assumption, design parameter or author claim, not a measurement.
- Age: **(older, foundational)** = published before 2021. **(pre-2015, foundational)** = published before 2015. The owner's rule puts peer-reviewed 2021–2026 work first and allows older papers only as foundations.
- Retraction check: "Crossref: no update" means the Crossref record has no `updated-by` or `update-to` notice (no retraction, correction or expression of concern). "OpenAlex: not retracted" means OpenAlex `is_retracted=false`. I did not query the Retraction Watch site directly.

---

## Q0. What do central, decentralised and hybrid control mean for AGV/AMR fleets?

### Takeaway
"Central" means one fleet manager (master control) runs task allocation, routing, traffic and deadlock control, and charging for every vehicle. "Decentralised" pushes some or all of these core tasks onto the vehicles: multi-agent negotiation, auctions, fields, or local conflict resolution. The reviews agree that real systems sit on a spectrum and that hybrids are the likely industrial path. Decentralisation is usually applied first to navigation and collision avoidance, and only later to task allocation.

### Cited Findings
- De Ryck et al. (2020) define decentralisation by splitting AGV control into five core tasks: task allocation, localisation, path planning, motion planning (collision and deadlock avoidance) and vehicle/resource management. In a central architecture a central entity performs all of them for all AGVs. In a decentral one they are distributed over the vehicles. Their Table 1 contrasts central (global information, global optimum, small/simple systems, "not robust in dynamic situations") with decentral (local information, sub-optimal, large/complex systems, "robust in dynamic situations"). [FULL, author manuscript] — [De Ryck, Versteyhe, Debrouwere 2020, J. Manuf. Syst.](https://doi.org/10.1016/j.jmsy.2019.12.002)
- De Ryck et al. (2020) state that localisation is "mostly already decentralized", because all localisation equipment and software is onboard. [FULL] — [De Ryck et al. 2020](https://doi.org/10.1016/j.jmsy.2019.12.002)
- De Ryck et al. (2020) state that a market-based allocator can be central or decentral depending only on where the auctioneer runs: a central computer, a fixed robot, or a role rotated among robots (e.g., by token passing). The allocation result is the same, but a rotating auctioneer removes the single point of failure. They list "central auctioneer" as a "good bridge between central and decentral architectures" whose disadvantage is "single point of failure". [FULL] — [De Ryck et al. 2020](https://doi.org/10.1016/j.jmsy.2019.12.002)
- De Ryck et al. (2020) write that "there are a lot of gradations in between full central and fully decentral control", that "custom hybrid systems will arise", and that a key open question is how to "gradually transform an operating central AGV system into a more distributed system". [FULL] — [De Ryck et al. 2020](https://doi.org/10.1016/j.jmsy.2019.12.002)
- Fragapane et al. (2021) frame the AGV→AMR shift as a shift from "centralized AGV control" to "decentralized AMR control", where AMRs negotiate with machines and systems themselves. They call the "control decentralization level" a strategic decision, note that "the most common trend is to decentralize decision-making for navigation", and say each application needs "a tailored mix of centralized and decentralized control". [FULL, OA] — [Fragapane, de Koster, Sgarbossa, Strandhagen 2021, EJOR](https://doi.org/10.1016/j.ejor.2021.01.019)
- Schmidt et al. (2020) survey decentralised control strategies for AGV/OHT in-house transport. They cover three control problems (load-vehicle assignment, empty-vehicle balancing, routing) and grade each strategy by how far it is "truly decentralized", i.e., relies on local information and a distributed implementation. [FULL, OA] — [Schmidt, Reith, Klein, Däumler 2020, Logistics Research](https://doi.org/10.23773/2020_10)
- De Ryck et al. (2022) note that decentral decision-making "does not necessarily mean that the robot algorithms need to be situated on the separate hardware devices of the robots". In other words, "decentral" can describe the logical decision structure and not where the computation runs. [FULL, author manuscript] — [De Ryck, Pissoort, Holvoet, Demeester 2022, J. Manuf. Syst.](https://doi.org/10.1016/j.jmsy.2021.11.012)
- Lujak et al. (2020) review centralised, distributed and decentralised solutions to dynamic two-dimensional assignment problems in open vehicle fleets, where vehicles and tasks arrive at random and drivers are self-interested. They propose dynamic versions of several assignment models (bottleneck, fair matching, minimum-deviation, semi-assignment and others). [ABS only; Wiley/Hindawi returned HTTP 403] — [Lujak, Giordani, Omicini, Ossowski 2020, Complexity](https://doi.org/10.1155/2020/1047369)
- PROSA (order, product and resource holons) is the foundational holonic reference architecture, described as covering both hierarchical and heterarchical control. [SNIP] (pre-2015, foundational) — [Van Brussel et al. 1998, Computers in Industry](https://doi.org/10.1016/S0166-3615(98)00102-X)

### Inferences
- For the follow-on study, "central vs P2P" should be stated per core task. Most "decentralised" papers decentralise motion and conflict resolution while task allocation stays central, or they use a central auctioneer (see De Ryck 2021 below). A P2P reallocation scheme is a decentralised task-allocation layer, which is the least common kind in the AGV literature.

### Gaps
- I could not read Lujak et al. (2020) in full, so I cannot report its own trade-off analysis of centralised vs decentralised assignment.

---

## Q1. Where has decentralised or hybrid control beaten a strong central controller, by how much, and where did it lose?

### Takeaway
The head-to-head evidence is thin, simulation-based and mixed. Decentralised or agent-based allocation beat hierarchical/look-ahead or greedy central heuristics under highly dynamic demand. Mes et al. (2007) measured 80–83% vs 72–78% loaded driving and service levels up to 5.6 points higher. Weyns et al. (2008) found a greedy "static" assignment about 2.5× slower in a burst test. The decentral side also always wins on computation time. Strong central optimisers win on solution quality in stable conditions: Ma et al. (2017) measured 4–48% shorter service times for CENTRAL, and Bertilsson et al. (2022) found smoother trajectories. A large dissertation-based study, summarised in a peer-reviewed survey, found the central benchmark better "in most cases", with decentral winning only in small layouts with high demand variability. We found no published paper in which decentralised control beats a strong central controller in a scenario where the central controller or its network fails, except one two-robot simulation (Mansournia 2026) whose central baseline had no backup.

### Cited Findings
**Decentral/agent-based ahead**
- Mes et al. (2007) studied real-time full-truckload transport scheduling on an AGV-based transport network. Vehicle agents bidding in Vickrey auctions (AgentInsert/AgentTSP) were compared against two hierarchical heuristics with central order lists (LocalControl, SerialScheduling). Results [SIM]: % driving loaded 83/80/82 vs 73–74/72–74/78 for stable/dynamic/highly dynamic demand. Service level 100/97.8–98.1/97.0–97.2% vs 95.9–99.2/91.4–96.6/93.6–94.8%. In the highly dynamic case, agent methods came within 6.7% of an 89% upper bound on loaded driving, against 12.4% for the hierarchical methods. When AGVs were reduced from 22 to 21 under highly dynamic demand, the hierarchical heuristics "are simply not able to handle all demand". Communication between all parties was assumed "possible any time" [ASSUMP]. No failures were tested. [FULL, author's revised manuscript Dec 2005] (pre-2015, foundational) — [Mes, van der Heijden, van Harten 2007, EJOR](https://doi.org/10.1016/j.ejor.2006.02.051); full text read at [UT repository](https://ris.utwente.nl/ws/files/47486977/Mes06comparison.pdf)
- Weyns et al. (2008, Egemin/KU Leuven) ran a stress test with 14 AGVs and 45 transports created at once (a "truck arrival"). Static task assignment (each task immediately assigned to the best AGV at that moment, no reassignment) "requires about 2.5 times" more time than field-based FiTA [SIM; industrial test case]. [FULL] (pre-2015, foundational) — [Weyns, Holvoet, Schelfthout, Wielemans 2008, OOPSLA'08 companion](https://lirias.kuleuven.be/retrieve/44536)
- Weyns, Boucké and Holvoet (2008) simulated the Egemin EuroBaltic layout: 134 m × 134 m, 56 pick and 50 drop locations, 14 AGVs "just as in the real application", 140 transports/h, about 4 h simulated, 30 runs. Transports completed: CNET 380, DynCNET 467, FiTA 515 [SIM]. In the stress test CNET needed about 2.5× longer than the adaptive approaches [SIM]. This is decentral vs decentral; standard contract-net (CNET) is the reference. [FULL, revised manuscript Nov 2007] (pre-2015, foundational) — [Weyns, Boucké, Holvoet 2008, Autonomous Agents and Multi-Agent Systems](https://doi.org/10.1007/s10458-008-9037-x); full text at [Lirias](https://lirias.kuleuven.be/retrieve/44560)
- Tadano et al. (2018): a swarm rebalancing control for transfer vehicles in an "unreliable production facility" gave throughput "15% larger" than "conventional manufacturing industry practice", with about 50% smaller buffer capacity [SIM, numerical experiments]. The baseline is not described in the abstract. [ABS] (older) — [Tadano et al. 2018, IEEE CCTA](https://doi.org/10.1109/CCTA.2018.8511481)
- Lee, Chung and Cho (2025): a market-based multi-agent system for AGV task allocation plus charging, with collision-free paths, "outperform[s] [benchmark models] by at least 6.7% in dynamic environments with frequent task occurrences" [SIM presumed; the abstract does not say]. Whether the benchmarks are central is not stated in the abstract. [ABS] — [Lee, Chung, Cho 2025, Int. J. Prod. Res.](https://doi.org/10.1080/00207543.2025.2489752)
- Gehlhoff, Huth and Wenzel (2024) varied the degree of autonomous control at "coordination requirement points" in simulation and found "an increased 'on time delivery' rate for increasing autonomy" [SIM; no numbers in abstract]. [ABS] — [Gehlhoff et al. 2024, IEEE ETFA](https://doi.org/10.1109/ETFA61755.2024.10710678)
- Sanogo et al. (2024): in a NetLogo job-shop simulation, "a fleet of 2 AIVs produced similar makespans than schedules with a fleet of 4 AGVs" [SIM]. AIVs (autonomous intelligent vehicles) were more resilient to added constraints. This compares vehicle autonomy and navigation, not a central vs P2P allocator. [ABS] — [Sanogo, Mekhalef-Benhafssa, Sahnoun 2024, Simulation](https://doi.org/10.1177/00375497241288894)

**Roughly a tie on quality, decentral ahead on compute**
- De Ryck et al. (2021) compared a sequential single-item (SSI) auction allocator against a genetic-algorithm "industrial benchmark" and the brute-force optimum for 1–4 robots and 1–10 tasks, 5 runs each [SIM]. SSI's objective lay "in between that of the optimal solution and the heuristic solution … but this with not much difference". Its computation time was far below brute force and scaled "more linearly" than the GA. With battery constraints (1 robot, 1–10 tasks), SSI with optimal charge insertion "clearly needs less charging cost" than GA plus "threshold-100" charging [SIM]. The numbers appear only in figures. The "decentral" allocator still used **a central auctioneer** ("a first step towards practical decentralization"). [FULL, author manuscript] — [De Ryck, Pissoort, Holvoet, Demeester 2021, J. Manuf. Syst.](https://doi.org/10.1016/j.jmsy.2021.03.008)

**Central ahead on solution quality**
- Ma et al. (2017) studied lifelong multi-agent pickup and delivery in a simulated warehouse grid with 10–50 agents (small map) and 100–500 agents (large map). Token Passing (TP, "can easily be extended to a fully distributed" algorithm) and TP with task swaps (TPTS, limited inter-agent communication) were compared with a CENTRAL baseline. The CENTRAL/TP service-time ratio was 0.52–0.96 in the Table 1 rows I could read, i.e., CENTRAL served tasks 4–48% faster [SIM]. Example (0.2 tasks/timestep, 50 agents): service time TP 40.03 vs CENTRAL 21.82 timesteps, runtime per timestep 0.32 ms vs 3,426 ms [SIM]. Runtimes per timestep: TP < 10 ms, TPTS < 200 ms, CENTRAL < 4,000 ms in all runs [SIM]. TP and TPTS are proven to solve all "well-formed" instances; CENTRAL is not. No failures or communication faults were modelled. [FULL, AAMAS proceedings PDF from author's site] (older, foundational) — [Ma, Li, Kumar, Koenig 2017, AAMAS](https://www2.cs.sfu.ca/~hangma/pub/aamas17.pdf)
- Bertilsson et al. (2022), online fleet trajectory planning with nonlinear MPC: the distributed version "scale[s] to many robots very well" while the centralised version's cost grows with fleet size, but "the trajectories generated by the distributed control approach have larger deviations". The authors recommend central when compute is sufficient and distributed "when the number of robots is considerable" [SIM; no numbers in abstract]. [ABS] — [Bertilsson et al. 2022, IEEE CASE](https://doi.org/10.1109/CASE49997.2022.9926724)
- Schmidt et al. (2020) summarise Klein's (2012, PhD thesis, TU Dresden) dispatching study: up to 18 sources/18 sinks, up to 2,500 vehicles, several transport data sets. "In most of the cases, a central benchmark strategy performs better than the proposed decentralized strategies. Only in small layouts with a high demand variability decentralized strategies were able to outperform the central dispatching strategy." [FULL survey; the underlying thesis is not peer-reviewed, see the non-evidence note below] — [Schmidt et al. 2020, Logistics Research](https://doi.org/10.23773/2020_10)
- Goutham and Stockar (2024): 2 robots, 25 pickup-and-delivery tasks, battery-constrained [SIM, Matlab]. After a disruption (e.g., one battery degraded from 20 to 16 kJ), a "decentralized" baseline that keeps the nominal assignment and only reroutes affected robots was "significantly outperformed within 10 seconds by every repetition of the centralized methods" (central MCTS re-allocation). Nominal offline solutions were within 5% of optimal after a 12 h budget [SIM]. The decentral baseline did no task reassignment at all, so it was weak. [FULL via arXiv version of the ACC paper] — [Goutham & Stockar 2024, American Control Conference](https://doi.org/10.23919/ACC60939.2024.10644599); full text read at [arXiv 2403.11034](https://arxiv.org/pdf/2403.11034)

**Comparisons whose numbers I could not access**
- Digani et al. compared a centralised quadratic-programming coordination strategy with "a decentralized coordination strategy which relies on local negotiations for shared resources" (CASE 2015 version; journal version 2019). I did not retrieve the comparison figures. [SNIP] — [Digani, Hsieh, Sabattini, Secchi 2019, Autonomous Robots](https://doi.org/10.1007/s10514-018-9730-9). Fragapane et al. (2021) report it as showing that the coordination strategy "can maximize vehicle throughput and minimize the time vehicles spend negotiating traffic". [FULL review] — [Fragapane et al. 2021](https://doi.org/10.1016/j.ejor.2021.01.019)
- Draganjac et al. (2020) ran fully decentralised traffic management on 6 Pioneer 3DX robots in 4 scenarios [REAL] and in simulation with up to 50 vehicles [SIM], and "compare its performance to other state-of-the-art multi-vehicle coordination approaches". I could not read the numbers (paywalled). [ABS] (older) — [Draganjac, Petrović, Miklić, Kovačić, Oršulić 2020, RCIM](https://doi.org/10.1016/j.rcim.2019.101915)
- Sartoretti et al. (PRIMAL, RA-L) compared fully decentralised learned MAPF policies with centralised MAPF planners on worlds with up to 1,024 agents and validated them on a factory mock-up with real and simulated robots. The abstract gives no numbers. [ABS] (older) — [Sartoretti et al., IEEE RA-L, record via arXiv](https://arxiv.org/pdf/1809.03531)

**Reviews on the state of head-to-head evidence**
- Fragapane et al. (2021): "few studies have investigated when decentralized control of material handling is profitable or results in higher performance than centralized control". Simulation was the favoured method (6/11 papers in that decision area), and 7/11 papers were in manufacturing. "More studies are needed that investigate and compare centralized vs. decentralized control." [FULL] — [Fragapane et al. 2021](https://doi.org/10.1016/j.ejor.2021.01.019)
- De Ryck et al. (2020) say outright that the review "has not as a purpose to review different decentralization approaches with their pro's and cons". Its central-vs-decentral Table 1 is qualitative. Its claim that decentral approaches are less optimal for small systems while central becomes "far from optimal" for large systems is an [ASSUMP] argument without numbers. [FULL] — [De Ryck et al. 2020](https://doi.org/10.1016/j.jmsy.2019.12.002)

**Seed paper 2 (Draganjac 2016)**
- Draganjac et al. (2016): decentralised path planning and motion coordination runs on every vehicle. Conflicts are resolved by vehicle priority (stop, or move aside within a pre-allocated "private zone"). Deadlock- and livelock-freedom are analysed. Validation: 10 vehicles in simulation [SIM], 5 Pioneer 3DX in the lab and 2 autonomous forklifts "in industrial-like operating conditions" [REAL]. From the abstract it does not appear to include a head-to-head against a central controller. [ABS; IEEE paywall, ResearchGate copy not retrievable] (older, foundational) — [Draganjac et al. 2016, IEEE T-ASE](https://doi.org/10.1109/tase.2016.2603781)

### Inferences
- Across these studies, decentralisation wins when demand is highly dynamic or bursty and the central side is a myopic or greedy heuristic. It loses or ties on quality when the central side is a real optimiser and conditions are stable. It wins on computation time almost always.
- Fleet sizes in head-to-head studies are small to moderate: 1–4 robots (De Ryck 2021), 2 robots (Goutham 2024, Mansournia 2026), 14 AGVs (Weyns 2008), 21–22 AGVs (Mes 2007) and 10–500 agents (Ma 2017). Only the thesis summarised by Schmidt et al. (2020) reaches the thousands. Only Weyns et al. (2008) and Draganjac et al. have a real-robot component, and neither reports a real-robot central-vs-decentral comparison that I could read.
- None of the comparisons above models a central-controller crash or Wi-Fi loss in the central arm. The robustness benefit claimed for decentral control is therefore mostly argued, not measured.

### Gaps
- Numbers for Digani et al. (2019) and Draganjac et al. (2020) are behind paywalls I could not get past (Springer 503, ScienceDirect not attempted, ResearchGate blocked).
- We found no published peer-reviewed paper that compares central vs decentral task allocation for AGVs/AMRs while varying communication quality, such as packet loss, outage length or roaming gaps, in both arms.

---

## Q2. Which failure modes of central controllers do papers discuss, and do any measure them?

### Takeaway
Single point of failure, computational bottleneck, communication bottleneck and the cost of hot/warm standby are discussed widely, but almost always qualitatively. The only peer-reviewed measurement of a central fleet-manager crash that I found is Mansournia (2026, IEEE Access): two simulated robots, manager killed at t = 8 s. The central mode completed only its two in-flight tasks and recovered 0/10 times. Rule-based P2P failover recovered 10/10 times, with mean recovery 25.16 s. Network-loss effects are measured for the robot-to-controller link (Nakimuli 2021, real AGV, emulated loss; Matos 2021, simulation) and for message loss in decentral protocols (Weyns 2008). None of these measures lost work for a whole fleet.

### Cited Findings
**Discussed (qualitative)**
- De Ryck et al. (2020): in central motion planning "the central unit acts as a single point of failure which restricts robustness of the system", and central computation time "increases with the number of used AGVs". [FULL] — [De Ryck et al. 2020](https://doi.org/10.1016/j.jmsy.2019.12.002)
- Draganjac et al. (2020) motivate decentralisation by the "major drawbacks" of industrial centralised systems: "poor scalability, low flexibility, and the presence of a single point of failure". [ABS] — [Draganjac et al. 2020](https://doi.org/10.1016/j.rcim.2019.101915)
- Schmidt et al. (2020) list among the weaknesses of centralised in-house transport control "costly hot or warm stand-by systems as the central control system is a single point of failure". They also list the communication overhead of status updates and computing limits on NP-hard problems. They claim decentralised systems have "no single point of failure and after a disruption the systems can return quickly to working conditions" [ASSUMP; no measurement cited at that point]. [FULL] — [Schmidt et al. 2020](https://doi.org/10.23773/2020_10)
- Fragapane et al. (2021) argue conceptually (their Fig. 5, "partly based on Fauadi 2012") that decentralisation reduces "recovery time after failure", whereas "centralized control … requires a long time to evaluate the state of every single AMR after failure and to coordinate the entire fleet to recovery" [ASSUMP; conceptual figure, no data]. [FULL] — [Fragapane et al. 2021](https://doi.org/10.1016/j.ejor.2021.01.019)
- Weyns et al. (2008) describe the traditional Egemin system: a central server plans the schedule, "dispatches commands to the AGVs and continually polls their status". They note an advantage, that a "central point of control also enables easy diagnosis of errors", and that the predefined-schedule planner reassigns a transport only "under exceptional conditions", e.g., when an AGV "becomes defective on the way to a load". [FULL] (pre-2015) — [Weyns et al. 2008](https://lirias.kuleuven.be/retrieve/44536)
- Goutham and Stockar (2024) list real disruptions handled by a fleet manager: blocked passages, equipment or robot malfunctions, battery degradation, fluctuating charge power. They argue that central re-allocation improves resilience over local repair. Controller failure itself is not considered. [FULL via arXiv] — [Goutham & Stockar 2024](https://doi.org/10.23919/ACC60939.2024.10644599)

**Measured: central fleet-manager crash**
- Mansournia (2026), [FULL, IEEE Access OA PDF]:
  - Platform: ROS 2 Jazzy + Gazebo Harmonic, 2 simulated AMRs, 45 simulated seconds, "manager fault at T_fail = 8 s", "3-s heartbeat timeout for decentralized activation" [ASSUMP design parameters].
  - Centralised mode: "recovered zero times (0/10)". "The two tasks fleet_manager had already assigned before T_fail = 8s finished normally afterward (Nav2 keeps executing an in-flight goal independent of the coordinator that assigned it), but no new task was ever assigned once fleet_manager was killed" [SIM].
  - Rule-based P2P failover: 10/10 recovered, mean recovery time 25.16 s (σ = 7.20 s) [SIM].
  - LLM agent (qwen2.5:7b): 3/10 recovered. Hybrid with δ = 0: 0% LLM escalation, 10/10. Hybrid with δ = 0.05: 95.6% escalation, 5/10 [SIM].
  - The P2P claim protocol has "no lock, lease, acknowledgement, or consensus step". Exclusive station ownership "was transiently violated twice" in a legacy subset. "No mutual-exclusion guarantee is claimed" [SIM].
  - Limitations as stated: results "do not extend … to fleets larger than two robots", and timing was tested at one fault/timeout combination plus a 4 s/2 s rerun.
  - The text says some values "replace those of the previous version". I did not establish which earlier version that refers to.
  - Source: [Mansournia 2026, IEEE Access](https://doi.org/10.1109/ACCESS.2026.3761400)

**Measured: robot-to-controller link loss (central architecture)**
- Nakimuli et al. (2021) moved an AGV's guidance PID controller ("master PLC") to a remote server over 4G/5G and used one real AGV with network impairments injected by Linux `tc` [REAL+EMU]. Little impact up to +50 ms extra delay; about 200 ms was the most that could be tolerated; at 250 ms "the AGV never" completed a lap. Up to 10% packet loss had a small effect, 10–30% had a "severe impact", above 30% was "unacceptable", and at 40% the AGV "does not complete any single lap". 5G reduced guide error by about 34.5% vs 4G. The AGV has a "dead man" switch "that stops the vehicle when no control messages are received in due time" [design fact]. Low-level control is offloaded here, not fleet management. [FULL, UC3M repository version] — [Nakimuli et al. 2021, IEEE Commun. Mag.](https://doi.org/10.1109/MCOM.001.2001104)
- Matos et al. (2021) used a central TEA* multi-robot planner with a communication-supervision module, 4 simulated robots (SimTwo) and static "dead zones" plus sporadic faults injected between simulator and controller [SIM]. Nodes in an active fault zone become "immovable obstacles" for all robots. In effect a binary semaphore lets one robot in at a time, and no new paths are planned for robots that are out of contact. The authors report the system executes tasks safely under static and sporadic faults but "still lacks total effectiveness". No throughput-loss numbers are given in the text I read. [FULL, OA] — [Matos, Costa, Lima, Costa 2021, Robotics](https://doi.org/10.3390/robotics10020055)
- Mannucci et al. (2019) propose a centralised coordination method that is provably safe if communication errors are limited to delays, and whose probability of unsafety is bounded by a function of the channel model under packet loss. Validated with simulated robots [SIM]. [ABS] (older) — [Mannucci, Pallottino, Pecora 2019, IEEE RA-L](https://doi.org/10.1109/LRA.2019.2924849)

**Measured: message loss in decentral protocols**
- Weyns, Boucké and Holvoet (2008): FiTA degrades gracefully as message loss rises (0–20% tested). "Even with 20% message loss, FiTA performs still better as CNET without message loss" [SIM]. DynCNET "is not robust to message loss since the protocol prescribes a particular sequence of message exchange". The authors state that "in practical AGV transportation system, message loss in typical 1–2% with a maximum of 5%" [ASSUMP/industrial claim, not measured in the paper]. [FULL] (pre-2015) — [Weyns, Boucké, Holvoet 2008](https://doi.org/10.1007/s10458-008-9037-x)
- Otte, Kuhlman and Sofge (2020) study auction-based multi-robot task allocation with lossy auctioneer–bidder links. Per the conclusions snippet, G-Prim and its repeated variant "perform relatively well when communication is poor", and re-sending winner data in later rounds helps multi-round auctions. Not AGV-specific. [SNIP] — [Otte, Kuhlman, Sofge 2020, Autonomous Robots](https://doi.org/10.1007/s10514-019-09828-5)

**Related fault-tolerance work, not about controller failure**
- Witczak et al. (2020) and Zaborniak et al. (2026) use central max-plus predictive fault-tolerant scheduling for AGVs. The "faults" are model inaccuracy and transport delays, not controller or network outage. Zaborniak et al. report lower variance of task completion times vs FIFO under faults [SIM]. [ABS both] — [Witczak et al. 2020, J. Manuf. Syst.](https://doi.org/10.1016/j.jmsy.2020.02.009); [Zaborniak et al. 2026, Sensors](https://doi.org/10.3390/s26123898)
- Xia et al. (2020) present a decentralised AGV fleet architecture that reallocates tasks on "AGV failure and new AGVs joining", demonstrated in a lab case study. No central baseline is mentioned in the abstract. [ABS] (older) — [Xia et al. 2020, IEEE CASE](https://doi.org/10.1109/CASE48305.2020.9216961)
- Grosset et al. (2024) simulate decentralised dynamic task (re)allocation for industrial vehicle fleets in V2X cooperation mode, with scenarios including obstacles and breakdowns, to show that "the process remains reliable". The abstract gives no numbers vs a central allocator. [ABS; HAL download returned HTML] — [Grosset, Fougères, Djoko-Kouam, Bonnin 2024, Integr. Comput.-Aided Eng.](https://doi.org/10.3233/ICA-240735)

### Inferences
- Mansournia (2026) is the closest published analogue to the follow-on question. It also shows a property that matters when defining "work lost": in a ROS 2/Nav2 stack, in-flight goals complete without the manager. What is lost is new assignments and queued work, not motion.
- Nakimuli et al. (2021) show the opposite case. If motion control (not just fleet management) depends on the link, a dead-man switch halts the vehicle, so link loss costs far more. The follow-on study should state which layer is offloaded.

### Gaps
- We found no published peer-reviewed paper that measures throughput or tasks lost after a central fleet-manager crash, or a Wi-Fi outage of the manager link, in a fleet larger than two robots.
- We found no published peer-reviewed paper with field data on how often industrial AGV fleet managers or their Wi-Fi links fail, or on outage-duration distributions. The 1–2% (max 5%) message-loss figure in Weyns et al. (2008) is an unsupported author claim.

---

## Q3. Was the central baseline fair: backup/redundant controller, and could robots keep working offline?

### Takeaway
In no comparison I read did the central arm have a backup, standby or redundant controller, or a central failure in the first place. Only Mansournia (2026) injects a central failure. There the central baseline is "no recovery": the manager is killed and nothing replaces it, although robots do finish in-flight tasks. Several comparisons also use deliberately weak opponents on one side: greedy or static central assignment, an untuned GA, or a "decentral" baseline that never reassigns. A fair test of P2P reallocation against a simple backup plan (warm-standby manager, pre-loaded task queues, or a rule-based local fallback) has not been published as far as we found.

### Cited Findings
Per-comparison verdicts:
- **Mansournia 2026**: Backup controller: no. Offline work: yes, robots finish already-assigned in-flight goals (2 tasks), but nothing new is assigned. No warm or hot standby and no pre-queued task lists are compared. Verdict: **unfair for the backup question**. The baseline is "do nothing", not a simple backup plan. [FULL] — [Mansournia 2026](https://doi.org/10.1109/ACCESS.2026.3761400)
- **Mes et al. 2007**: The central/hierarchical arm is two look-ahead heuristics (LocalControl, SerialScheduling) with a central order list. No failures, and communication is assumed always available [ASSUMP]. Verdict: a reasonable central heuristic, but not an optimiser, and the backup question is untested. [FULL] — [Mes et al. 2007](https://doi.org/10.1016/j.ejor.2006.02.051)
- **Weyns et al. 2008 (OOPSLA)**: The "Static" comparator is immediate greedy assignment with no reassignment. Verdict: **weak central-like baseline**. No failure test. [FULL] — [Weyns et al. 2008](https://lirias.kuleuven.be/retrieve/44536)
- **Weyns, Boucké, Holvoet 2008 (JAAMAS)**: The reference is standard CNET, which is decentral, so there is no central arm. [FULL] — [Weyns et al. 2008](https://doi.org/10.1007/s10458-008-9037-x)
- **Ma et al. 2017**: CENTRAL is called a "centralized strawman" by the authors, yet it was best on service time. No failures. Verdict: the central arm is not weak on quality, but the backup and offline question is untested. [FULL] — [Ma et al. 2017](https://www2.cs.sfu.ca/~hangma/pub/aamas17.pdf)
- **De Ryck et al. 2021**: The GA benchmark's parameters were "chosen arbitrarily to obtain clear results" (population = 10 × robots, mutation 0.5, iterations capped at 1,000) [ASSUMP]. The authors chose a GA "arbitrarily" as a stand-in for unknown vendor heuristics. The "decentral" arm uses a central auctioneer. No failures. Verdict: **untuned central baseline**, and the decentral arm still has a single point of failure. [FULL] — [De Ryck et al. 2021](https://doi.org/10.1016/j.jmsy.2021.03.008)
- **De Ryck et al. 2022**: The benchmark is SSI without routing constraints, which is decentral vs decentral. [FULL] — [De Ryck et al. 2022](https://doi.org/10.1016/j.jmsy.2021.11.012)
- **Goutham & Stockar 2024**: The *decentral* baseline is the weak one: it never reassigns tasks and only reroutes affected robots. Verdict: **unfair to decentral**. [FULL via arXiv] — [Goutham & Stockar 2024](https://doi.org/10.23919/ACC60939.2024.10644599)
- **Schmidt et al. 2020 / Klein thesis**: A "central benchmark strategy" beat the decentral rules in most cases, so the central arm was strong. Failures are not mentioned in the survey's summary. [FULL survey] — [Schmidt et al. 2020](https://doi.org/10.23773/2020_10)
- **Bertilsson 2022, Lee 2025, Kim 2024, Tadano 2018, Gehlhoff 2024**: Baseline details, backup and offline behaviour cannot be judged from the abstracts. [ABS] — [Bertilsson et al. 2022](https://doi.org/10.1109/CASE49997.2022.9926724); [Lee et al. 2025](https://doi.org/10.1080/00207543.2025.2489752); [Kim, Kim, Lee 2024](https://doi.org/10.1080/00207543.2024.2376213); [Tadano et al. 2018](https://doi.org/10.1109/CCTA.2018.8511481); [Gehlhoff et al. 2024](https://doi.org/10.1109/ETFA61755.2024.10710678)
- **Matos et al. 2021** (central only, no decentral arm): Robots in a communication dead zone keep following their last planned path, and the planner freezes that zone for other robots. This is a form of offline continuation inside a central design. [FULL] — [Matos et al. 2021](https://doi.org/10.3390/robotics10020055)
- Schmidt et al. (2020) confirm that industry's usual answer to the central single point of failure is "hot or warm stand-by" central systems, which they call costly. No paper I read uses such a standby as a comparison arm. [FULL] — [Schmidt et al. 2020](https://doi.org/10.23773/2020_10)

### Inferences
- The fair comparison set for the follow-on study is: (a) central with no backup, (b) central plus warm standby (state re-sync delay), (c) central with robots pre-loaded with a short task queue, i.e., keep working offline, and (d) P2P reallocation. Published work covers only (a) vs (d), with two robots (Mansournia 2026).
- Because Nav2-style stacks finish in-flight goals without the manager, lost work depends on the assignment horizon: how many tasks each robot holds locally. That horizon should be a controlled variable.

### Gaps
- We found no published peer-reviewed paper reporting takeover time or lost work for a hot- or warm-standby AGV fleet manager.
- I could not check whether Draganjac et al. (2016, 2020), Digani et al. (2019) or Grosset et al. (2024) give their vehicles offline continuation or compare against a redundant central controller (no full text).

---

## Q4. What hybrid designs exist, and what industrial practice and standards exist?

### Takeaway
Hybrid designs in the peer-reviewed literature include:
- central planning or allocation with local motion autonomy, which is the most common and matches industrial practice;
- central auctioneers over vehicle bids (De Ryck 2021);
- central offline optimisation distilled into decentralised online rules (Kim et al. 2024);
- mode-switching hierarchical/heterarchical agents (Demesure et al. 2021);
- multi-layer hierarchical traffic management (Pratissoli et al. 2024);
- decentralised planning with a central "information hub" (Proia et al. 2026);
- gradual migration via task agents (De Ryck 2020 ICMRE);
- holonic/semi-heterarchical schemes (PROSA lineage).

Industry is described as almost entirely central (master control or fleet manager). VDA 5050 standardises the master-control↔AGV interface, and Open-RMF has peer-reviewed deployment reports. No peer-reviewed source I found quantifies fleet-manager redundancy in practice.

### Cited Findings
**Hybrid and hierarchical designs (peer-reviewed)**
- De Ryck, Versteyhe, Shariatmadar (2020): a methodology to migrate an existing central AGV control system gradually toward decentralisation, by modularising the core control tasks into "intelligent Task Agents". [ABS] (older) — [De Ryck et al. 2020, ICMRE](https://doi.org/10.1109/ICMRE49073.2020.9064859)
- De Ryck et al. (2021): AGVs keep local task lists and compute bids, including optimal charge insertion, while a central auctioneer awards tasks. The authors see the central auctioneer as "a first step towards practical decentralization". [FULL] — [De Ryck et al. 2021](https://doi.org/10.1016/j.jmsy.2021.03.008)
- Kim, Kim and Lee (2024): a central agent solves offline (MILP, GA, scheduling algorithm), neural networks learn from those solutions, and the learned "protocol" runs on each AMR online. It is reported superior to other dispatching rules on total weighted tardiness and waiting time [SIM presumed; no numbers in abstract]. [ABS] — [Kim, Kim, Lee 2024, Int. J. Prod. Res.](https://doi.org/10.1080/00207543.2024.2376213)
- Demesure, Bril El-Haouzi and Iung (2021): a hybrid architecture where mobile agents "switch between hierarchical and heterarchical operating modes to dynamically face disturbances", with a consensus algorithm in hierarchical mode [SIM]. [ABS] — [Demesure et al. 2021, CIRP Annals](https://doi.org/10.1016/j.cirp.2021.04.065)
- Pratissoli et al. (2024): a three-layer architecture (topological traffic model; traffic-sensitive path planner; roadmap layer with time-expanded-graph deadlock prevention) for AGVs in "a real industrial scenario". It handles vehicle errors, delays and dynamic obstacles. [ABS] — [Pratissoli, Brugioni, Battilani, Sabattini 2024, IEEE T-ASE](https://doi.org/10.1109/TASE.2023.3276233)
- Proia et al. (2026): each AGV solves its own congestion-aware path problem (FTEN + event-driven predictive control). "A central unit operates as a supervisory communication and information hub, distributing shared information without executing direct control over vehicle behavior." Validated on industrial warehouse scenarios in simulation (FlexSim). [ABS] — [Proia et al. 2026, IEEE T-ASE](https://doi.org/10.1109/TASE.2026.3718227)
- Fragapane et al. (2021) cite Wan et al. (2017): a cloud-based engine with "centralized scheduling (i.e. task allocation) and decentralized navigation". [FULL review; primary not opened] — [Fragapane et al. 2021](https://doi.org/10.1016/j.ejor.2021.01.019)
- Mes et al. (2007) discuss but do not implement a hierarchical agent concept, in which a fleet-owner agent reassigns its vehicles. They start "with a fully decentralized concept". [FULL] — [Mes et al. 2007](https://doi.org/10.1016/j.ejor.2006.02.051)
- Matos et al. (2021): a central planner with a communication-supervision module, where robots in dead zones continue on their last path. This is central control with limited local continuation. [FULL] — [Matos et al. 2021](https://doi.org/10.3390/robotics10020055)
- Detzner et al. (2026), "Aulis": an open-source, modular, agent-based fleet management system. Task allocation, routing and optimisation run as lightweight agents and services that talk over VDA 5050. Validated on a matrix-production use case with heterogeneous fleets. [ABS] — [Detzner et al. 2026, IEEE ETFA](https://doi.org/10.1109/ETFA68377.2026.11724868)
- Holonic lineage: PROSA (order, product and resource holons; generalises hierarchical and heterarchical control). [SNIP] (pre-2015, foundational) — [Van Brussel et al. 1998](https://doi.org/10.1016/S0166-3615(98)00102-X). A 2018 Tehnički Vjesnik paper proposes a semi-heterarchical (holonic) AGV architecture whose subordinate autonomy changes with disruptions, for magnetic-tape AGVs. [SNIP; title, authors and DOI not verified] — [DOAJ record](https://doaj.org/article/c47537dca1044929afac7cb0a232c8e2)
- Weyns et al. (2008) ran an industrial architecture evaluation (ATAM) of the decentral Egemin system. A key outcome was "improved insight on the tradeoff between flexibility and communication load". The project needed "8+ man-years". "Switching from a centralized toward a decentralized agent-based architecture is a big step with far reaching effects for a company." [FULL] (pre-2015) — [Weyns et al. 2008](https://lirias.kuleuven.be/retrieve/44536)

**Industrial practice (peer-reviewed statements)**
- De Ryck et al. (2020): "Current employed AGV systems and current systems offered by global manufacturers almost all operate under a form of centralized control." Fleets run "in a classical central and hierarchical architecture where all AGVs act as slave devices which are authorized by a fleet manager, which is further mastered by an order managing system." [FULL] — [De Ryck et al. 2020](https://doi.org/10.1016/j.jmsy.2019.12.002)
- De Ryck et al. (2021): discussions with industrial AGV manufacturers "confirmed their use of heuristics" for task allocation and of "threshold-100" charging. This is reported, not quantified. [FULL] — [De Ryck et al. 2021](https://doi.org/10.1016/j.jmsy.2021.03.008)
- Schmidt et al. (2020), citing Flämig: "even newly built vehicle systems are usually centrally controlled and decentralized system[s] are still in research". [FULL] — [Schmidt et al. 2020](https://doi.org/10.23773/2020_10)
- Walenta et al. (2017): "The current industrial state of the art for automated guided vehicles relies on centralised controllers dispatching transports to vehicles along predefined paths." [ABS] (older) — [Walenta et al. 2017, IEEE AFRICON](https://doi.org/10.1109/AFRCON.2017.8095693)
- Kiva/Amazon-style warehouse fleets are coordinated centrally (Wurman, D'Andrea, Mountz). [SNIP, metadata only; not opened] (pre-2015, foundational) — [Wurman et al., AI Magazine 29(1)](https://doi.org/10.1609/aimag.v29i1.2082)

**Standards and frameworks in peer-reviewed papers**
- Wagner et al. (2026) note that fleet management systems "increasingly rely on vendor-neutral interfaces such as VDA 5050". Teleoperation is not part of the standard. They propose a VDA 5050 teleoperation extension and evaluate latency and overhead over an Open RAN 5G stack [measured; numbers not in abstract]. [ABS] — [Wagner et al. 2026, IEEE WFCS](https://doi.org/10.1109/WFCS67029.2026.11511549)
- Valner et al. (2022) describe a real Open-RMF deployment of a heterogeneous mobile-robot fleet at Tartu University Hospital. RMF manages robots "on fleet level" through fleet adapters, and FreeFleet is used for robots without their own fleet manager [REAL deployment; hospital, not factory]. [FULL, partially read] — [Valner et al. 2022, Frontiers in Robotics and AI](https://doi.org/10.3389/frobt.2022.922835)

**NON-EVIDENCE (industrial documents, theses, vendor claims; labelled, not used as evidence)**
- VDA 5050 is a VDA Recommendation for the interface "between automated guided vehicles (AGV) and a master control". Versions: 2.0.0 (Jan 2022), 2.1.0 (May 2024), and a 3.0.0 document on the VDA site whose cover date and file name disagree. [SNIP] — [VDA 5050 v2.1.0 PDF](https://vda.de/dam/jcr:f0c9c019-1506-4dee-998a-e92723fbf025/VDA5050-V2p1p0.pdf); [VDA 5050 v3.0.0 PDF](https://www.vda.de/dam/jcr%3A09f03b91-13e2-4db3-bf30-4f221710071b/VDA5050-V3.0.0-2025-03.pdf). The standard's architecture assumes a central master control.
- MiR (Mobile Industrial Robots) backup guide: "It is not possible to run MiRFleet Server Solution or MiRFleet PC in a hot spare setup." [SNIP; PDF download failed] — [MiR backup and recovery guide](https://download.astor.com.pl/dokumentacja/Mobile%20Industrial%20Robots/Oprogramowanie/MiR%20Fleet/Podr%C4%99czniki/backup-and-recovery-guide.pdf)
- Microsoft's reference architecture for AGV fleet control targets geo-redundancy with zero-downtime failover and 99.9% availability (Kubernetes/RabbitMQ). [SNIP; vendor design target, not measured] — [Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/example-scenario/iot/automated-guided-vehicles-fleet-control)
- Vendor Wi-Fi claims: AGVs stopping during access-point handover (Cisco/SEW), and a vendor claim of ">98% successful handovers" in a 400-AGV deployment (Celona). [SNIP; marketing] — [Cisco](https://www.cisco.com/c/en/us/products/collateral/wireless/ultra-reliable-wireless-backhaul/reliable-wireless-automation-so.html); [Celona](https://celona.io/agv-amr)
- Klein (2012), PhD thesis, TU Dresden, "The impact of decentral dispatching strategies on the performance of intralogistics transport systems". A search snippet of its abstract says that under stable input "decentral strategies require at least 36% to 53% more vehicles and 20% to 42% more vehicle movement" to match central performance. A second, garbled snippet appears to contradict this for simple layouts. [SNIP; thesis, not peer-reviewed; numbers unverified] — [CORE](https://core.ac.uk/download/236371483.pdf)
- Patents describe robots that renegotiate supervisor roles when peers fail (US12253860B2) and a robot that takes over task allocation after a management-server failure (US 12257715). [SNIP] — [US12253860B2](https://patents.google.com/patent/US12253860)

### Inferences
- The industrial default (central fleet manager, VDA 5050 master control) means the follow-on study's "simple backup plan" is the realistic incumbent. Vendors either offer standby servers, which Schmidt et al. call costly, or, per one vendor document, do not support hot spares. That makes "central + warm standby" and "central, no standby" both realistic baselines.
- Hybrid designs that keep a central allocator but let robots hold local task lists (De Ryck 2021) or follow last-known plans (Matos 2021) are natural "offline continuation" baselines for the follow-on study.

### Gaps
- We found no peer-reviewed paper that describes vendor fleet-manager redundancy (hot/warm standby, takeover time) for AGV/AMR fleets.
- We found no peer-reviewed paper that evaluates Open-RMF or VDA 5050 behaviour when the fleet manager or broker fails.
- I did not open Digani et al. (2015, IEEE T-ASE, "ensemble" hierarchical coordination) or the PAN-Robots project paper (Sabattini et al. 2017/18). Both are known hierarchical AGV designs, but I have no verified details.

---

## Key paper records (per-paper template)

Fields: Problem | Method | Fleet size | Sim/real | Communication model | Failures tested | Baselines | Main result (numbers) | Leaves open | Central baseline fair? | Access | Retraction check

1. **De Ryck, Versteyhe, Debrouwere 2020, J. Manuf. Syst. 54 (seed 1)** — [doi:10.1016/j.jmsy.2019.12.002](https://doi.org/10.1016/j.jmsy.2019.12.002). OpenAlex dates it 2019 (online first).
   - Problem: review of AGV control algorithms judged by their suitability for decentralisation. Method: decomposition into five core tasks; qualitative comparison (Table 1, Table 2).
   - Fleet size, sim/real, communication model, failures, baselines: n/a (review).
   - Main result: industry is "almost all" central. Market-based SSI auctions plus consensus and local optimisation are recommended. Central unit and central auctioneer are flagged as single points of failure. No quantitative comparisons.
   - Leaves open: gradual migration; vehicle management; real implementations.
   - Fair baseline: n/a.
   - Access: [FULL, Lirias author manuscript]. Retraction: Crossref no update; OpenAlex not retracted. (older, foundational; required seed)
   - Backward refs of note: Schwarz & Sauer 2012 ([doi:10.3233/978-1-61499-096-3-270](https://doi.org/10.3233/978-1-61499-096-3-270), [SNIP]); Walenta et al. 2017; Weyns et al. 2008; Fanti et al. 2018 ([doi:10.1016/j.conengprac.2017.10.001](https://doi.org/10.1016/j.conengprac.2017.10.001), [ABS], decentralised consensus routing in simulation with no central arm stated); Draganjac 2016; Meissner et al. 2017 ([doi:10.1016/j.procir.2016.06.113](https://doi.org/10.1016/j.procir.2016.06.113), [ABS], qualitative architecture comparison); DynCNET; Erol et al. 2012.

2. **Draganjac, Miklić, Kovačić, Vasiljević, Bogdan 2016, IEEE T-ASE 13(4) (seed 2)** — [doi:10.1109/tase.2016.2603781](https://doi.org/10.1109/tase.2016.2603781).
   - Problem: decentralised path planning and motion coordination of free-ranging AGVs. Method: per-vehicle planner with nonholonomic constraints, priority-based conflict resolution, private zones, deadlock/livelock analysis.
   - Fleet: 10 [SIM]; 5 Pioneer 3DX + 2 autonomous forklifts [REAL].
   - Communication model: not in abstract. Failures: none stated. Baselines: none stated in abstract. Main result: validated feasibility; no numbers in abstract.
   - Leaves open: task allocation (tasks are given); communication faults; central comparison.
   - Fair baseline: not determinable.
   - Access: [ABS]. Retraction: Crossref no update; OpenAlex not retracted. (older, foundational)
   - Forward: 245 citing works in OpenAlex and 190 in Semantic Scholar. The relevant ones are listed in the search log.

3. **Lujak, Giordani, Omicini, Ossowski 2020, Complexity (seed 3)** — [doi:10.1155/2020/1047369](https://doi.org/10.1155/2020/1047369).
   - Problem: scalable dynamic task allocation in open, self-interested vehicle fleets. Method: literature comparison of centralised, distributed and decentralised assignment, plus new dynamic assignment models.
   - Fleet, sim/real, communication, failures, numbers: not determinable from the abstract. As far as the abstract shows, it is a review and modelling paper, not an AGV experiment.
   - Leaves open: not readable.
   - Access: [ABS; Wiley and Hindawi returned 403]. Retraction: Crossref no update; OpenAlex not retracted. (older)
   - Forward: 24 citing works in OpenAlex. Mostly the same group's work on agricultural/fair routing, plus Bertsekas 2024 on auction algorithms and Mansournia 2026. None is an AGV central-vs-decentral comparison except Mansournia.

4. **Mansournia 2026, IEEE Access** — [doi:10.1109/ACCESS.2026.3761400](https://doi.org/10.1109/ACCESS.2026.3761400).
   - Problem: cost of recovery after a central warehouse fleet manager fails. Method: heartbeat-triggered P2P failover with a claim-book; rule, LLM and hybrid deciders compared.
   - Fleet: 2 robots, ROS 2/Gazebo [SIM]; a separate lightweight world with 2–16 robots [SIM].
   - Communication: ROS 2 topics; heartbeat on `/fleet/manager/heartbeat`; 3 s timeout [ASSUMP].
   - Failures: manager process killed at 8 s.
   - Baselines: central with no recovery; LLM; hybrid.
   - Main result: central 0/10 recovered (in-flight tasks finished); rule P2P 10/10, mean recovery 25.16 s (σ 7.20 s); LLM 3/10 [SIM].
   - Leaves open: fleets of more than 2 robots; Wi-Fi loss as opposed to a process crash; standby baselines; mutual exclusion; throughput loss over a shift.
   - Fair baseline: no backup controller. Robots keep in-flight goals only.
   - Access: [FULL]. Retraction: Crossref no update. Single-author paper.

5. **De Ryck, Pissoort, Holvoet, Demeester 2021, J. Manuf. Syst.** — [doi:10.1016/j.jmsy.2021.03.008](https://doi.org/10.1016/j.jmsy.2021.03.008).
   - Problem: decentral task allocation with battery constraints. Method: SSI auction with marginal-cost bids, central auctioneer, optimal charge insertion.
   - Fleet: 1–4 robots, 1–10 tasks, 5 runs [SIM]. Communication: ideal. Failures: none.
   - Baselines: GA ("industrial"), brute-force optimum.
   - Main result: SSI quality between GA and optimum ("not much difference"); lower compute; lower charging cost [SIM, figures only].
   - Leaves open: decentral auctioneer; uncertainty; larger fleets.
   - Fair baseline: GA untuned; no backup question.
   - Access: [FULL, Lirias]. Retraction: Crossref no update; OpenAlex not retracted.

6. **De Ryck et al. 2022, J. Manuf. Syst.** — [doi:10.1016/j.jmsy.2021.11.012](https://doi.org/10.1016/j.jmsy.2021.11.012).
   - SSI auctions with delegate-MAS routing constraints vs SSI without them. 1–6 robots, 1–10 tasks, 10 simulations [SIM]. No central arm and no failures.
   - Access: [FULL, Lirias, partly read]. Retraction: OpenAlex not retracted; the Crossref query errored.

7. **Mes, van der Heijden, van Harten 2007, EJOR 181(1)** — [doi:10.1016/j.ejor.2006.02.051](https://doi.org/10.1016/j.ejor.2006.02.051). Numbers are in the Q1 findings. Communication assumed always available. No failures except an AGV-count sensitivity check (22→21). Access: [FULL, revised manuscript]. Retraction: Crossref no update. (pre-2015, foundational)

8. **Weyns, Holvoet, Schelfthout, Wielemans 2008, OOPSLA'08 companion (Egemin)** — DOI not seen. [Lirias PDF](https://lirias.kuleuven.be/retrieve/44536).
   - Decentral multi-agent AGV control. Implemented "on a setup with real AGVs" and tested in "larger, industrially used simulations".
   - 14-AGV stress test: static assignment about 2.5× slower than FiTA [SIM].
   - Access: [FULL]. Retraction: not checked (no DOI). (pre-2015, foundational)

9. **Weyns, Boucké, Holvoet 2008, Auton. Agents Multi-Agent Syst.** — [doi:10.1007/s10458-008-9037-x](https://doi.org/10.1007/s10458-008-9037-x). 14 AGVs on a real Egemin layout; FiTA 515 vs DynCNET 467 vs CNET 380 transports in about 4 h; message loss tested 0–20% [SIM]. Access: [FULL, revised manuscript]. Retraction: Crossref no update. (pre-2015, foundational)

10. **Ma, Li, Kumar, Koenig 2017, AAMAS** — [author PDF](https://www2.cs.sfu.ca/~hangma/pub/aamas17.pdf); DOI not seen. Numbers are in the Q1 findings. Access: [FULL]. Retraction: not checked (no DOI). (older, foundational)

11. **Goutham & Stockar 2024, ACC** — [doi:10.23919/ACC60939.2024.10644599](https://doi.org/10.23919/ACC60939.2024.10644599). Numbers are in Q1. Access: [FULL via arXiv 2403.11034]. Retraction: Crossref query errored; not verified.

12. **Fragapane et al. 2021, EJOR 294(2)** — [doi:10.1016/j.ejor.2021.01.019](https://doi.org/10.1016/j.ejor.2021.01.019). Review, with a planning-and-control framework and research agenda. Access: [FULL, OA]. Retraction: not checked via Crossref (rate-limited).

13. **Schmidt, Reith, Klein, Däumler 2020, Logistics Research 13:10** — [doi:10.23773/2020_10](https://doi.org/10.23773/2020_10). Survey of decentralised AGV/OHT strategies. Access: [FULL, OA]. Retraction: Crossref query errored; not verified. (older)

14. **Nakimuli et al. 2021, IEEE Commun. Mag.** — [doi:10.1109/MCOM.001.2001104](https://doi.org/10.1109/MCOM.001.2001104). Numbers are in Q2. Access: [FULL]. Retraction: Crossref no update.

15. **Matos, Costa, Lima, Costa 2021, Robotics 10(2):55** — [doi:10.3390/robotics10020055](https://doi.org/10.3390/robotics10020055). Details in Q2. Access: [FULL]. Retraction: Crossref no update.

16. **Draganjac et al. 2020, RCIM** — [doi:10.1016/j.rcim.2019.101915](https://doi.org/10.1016/j.rcim.2019.101915). Decentralised traffic management with local negotiation within a limited communication radius. 6 Pioneer 3DX [REAL], up to 50 vehicles [SIM]. Access: [ABS]. Retraction: Crossref no update; OpenAlex not retracted. (older)

17. **Mannucci, Pallottino, Pecora 2019, RA-L** — [doi:10.1109/LRA.2019.2924849](https://doi.org/10.1109/LRA.2019.2924849). Access: [ABS]. Retraction: Crossref no update; OpenAlex not retracted. (older)

18. **Other 2021–2026 entries used** (all [ABS]; retraction: Crossref no update where a result was returned):
    - Kim et al. 2024; Lee et al. 2025 (Crossref errored); Bertilsson et al. 2022 (Crossref errored); Demesure et al. 2021 (Crossref errored); Pratissoli et al. 2024 (Crossref no update); Proia et al. 2026 (Crossref errored); Grosset et al. 2024 (Crossref no update); Detzner et al. 2026; Wagner et al. 2026; Gehlhoff et al. 2024; Sanogo et al. 2024; Zaborniak et al. 2026; Valner et al. 2022 ([FULL, partly read]; Crossref errored).
    - Older: Xia et al. 2020; Tadano et al. 2018; Witczak et al. 2020.
    - Also seen in forward citations but not opened: Wang et al. 2026, "Distributed auction algorithm-based online scheduling for multi-AGV in automated warehouses", Computers & Operations Research ([doi:10.1016/j.cor.2026.107441](https://doi.org/10.1016/j.cor.2026.107441), [SNIP], no abstract available). Basile, Chiacchio, Di Marino 2019, auction-based warehouse control, Control Eng. Practice ([doi:10.1016/j.conengprac.2019.06.005](https://doi.org/10.1016/j.conengprac.2019.06.005), [ABS], no central-comparison numbers in abstract).

---

## Preprints — not used as evidence

Titles seen in search results or citation lists. Venue status was **not checked** unless stated.
- Goutham & Stockar, "Resilient Fleet Management for Energy-Aware Intra-Factory Logistics", [arXiv 2403.11034](https://arxiv.org/pdf/2403.11034). **Has a peer-reviewed version (ACC 2024)**, which is what I cite. The arXiv copy was used only as the readable full text.
- "DOTS: An Open Testbed for Industrial Swarm Robotic Solutions", [arXiv 2203.13809](https://arxiv.org/abs/2203.13809). Industrial swarm testbed; listed by OpenAlex as a preprint.
- Liu et al., large-scale logistics robot networks with motion uncertainty and communication failures (sector-level greedy allocation, local cooperative A*), [arXiv 1904.01303](https://arxiv.org/pdf/1904.01303.pdf).
- "Network-Aware Control of AGVs in an Industrial Scenario: A Simulation Study Based on ROS 2 and Gazebo", arXiv 2509.06451 (via [Pith](https://pith.science/paper/2509.06451)). Snippet: packet loss, not delay, dominates path-tracking error.
- "Bridging Continuous-Time MAPF and Industrial AGV Fleet Coordination with Lazy Priority-Based Search", [arXiv 2611.30874](https://arxiv.org/pdf/2611.30874).
- "A traffic management system for large and heterogeneous vehicles in narrow industrial environments", [arXiv 2609.10400](https://arxiv.org/pdf/2609.10400).
- "Task Allocation in Mobile Robot Fleets: A review", [arXiv 2501.08726](https://arxiv.org/pdf/2501.08726).
- "Task Allocation for Autonomous Machines using Computational Intelligence and Deep Reinforcement Learning", [arXiv 2508.20688](https://arxiv.org/pdf/2508.20688).
- "A Two-Stage Reactive Auction Framework for the Multi-Depot Rural Postman Problem with Dynamic Vehicle Failures", [arXiv 2411.04073](https://arxiv.org/html/2411.04073). Central auction followed by peer-auction repair.
- "Bundle Length Tradeoffs in Decentralized Multi-Robot Task Allocation Under Degraded Communications", [arXiv 2609.06273](https://arxiv.org/pdf/2609.06273).
- "Event-Triggered Adaptive Consensus for Multi-Robot Task Allocation", [arXiv 2604.06813](https://arxiv.org/pdf/2604.06813). Snippet: graceful degradation as agents fail.
- "DiRAC — Distributed Robot Awareness and Consensus", arXiv 2510.16850 (cites Lujak 2020).
- "RobotFleet: An Open-Source Framework for Centralized Multi-Robot Task Planning", [arXiv 2510.10379](https://arxiv.org/pdf/2510.10379).
- "Cloud Control AGV over Rayleigh Fading Channel — The Faster The Better", [arXiv 1905.04115](https://arxiv.org/html/1905.04115.pdf).

---

## Search log

Date for every entry: 2026-12-25. "New" counts relevant papers that were not already in hand.

| # | Engine/database | Exact query string | Results shown | New relevant |
|---|---|---|---|---|
| 1 | OpenAlex API (full-text search) | `automated guided vehicle systems state-of-the-art control algorithms` | count 106,833; 3 shown | 1 (seed 1 located) |
| 2 | Crossref API (query.bibliographic) | `Decentralized control of multi-AGV systems autonomous warehousing` | total 8,328,027; 3 shown | 1 (seed 2 located) |
| 3 | Semantic Scholar API search | `decentralizing coordination open vehicle fleets` | HTTP 429 (rate limit) | 0 |
| 4 | Crossref API | `Decentralizing coordination in open vehicle fleets for scalable and dynamic task allocation` | total 2,921,088; 3 shown | 2 (seed 3; Grosset 2024) |
| 5 | OpenAlex `cites:W2522427587` (forward citations of Draganjac 2016) | n/a (citation filter) | count 245; 60 shown | 9 (De Ryck 2021, De Ryck 2022, Draganjac 2020, Pratissoli 2024, Mannucci 2019, Mannucci 2021, Maoudj 2023, Nakimuli 2021, Zhan & Yu 2018) |
| 6 | OpenAlex `cites:W3043054429` (forward citations of Lujak 2020) | n/a | count 24; 24 shown | 1 (Mansournia 2026) |
| 7 | OpenAlex `cites:W2998671458` + `title_and_abstract.search:decentralized OR decentralised OR distributed OR multi-agent OR hybrid OR hierarchical` | as shown | HTTP 429; OpenAlex unusable from then on (shared daily budget exhausted) | 0 |
| 8 | OpenCitations Index v2, citations of doi:10.1016/j.jmsy.2019.12.002 | n/a | 332 citing DOIs (used as a cross-check of coverage only) | 0 |
| 9 | Semantic Scholar citations API for the three seeds, filtered locally by keyword regex (`decentrali\|distribut\|multi-agent\|hybrid\|hierarch\|holonic\|central\|auction\|market\|negotiat\|fail\|robust\|fault\|fleet manag\|vda\|comparison\|self-organ\|swarm\|consensus\|communication\|wireless\|5g\|edge\|cloud`) | n/a | 369 (De Ryck 2020), 190 (Draganjac 2016), 15 (Lujak 2020) | 21 (Kim 2024; Gehlhoff 2024; De Ryck ICMRE 2020; Goutham 2024; Bertilsson 2022; Demesure 2021; Basile 2019 CEP; Basile 2019 ETFA; Wang 2026; Proia 2026; Tadano 2018; Xia 2020; Detzner 2026; Wagner 2026; Witczak 2020; Gödeke 2023; Sanogo 2024; Tamási & Kis 2021; Lee 2025; Bergmann 2021; Zaborniak 2026) |
| 10 | WebSearch | `Weyns Holvoet decentralized control automated guided vehicles multi-agent systems in practice Egemin field test` | 10 | 2 (Weyns 2008 OOPSLA; Weyns, Boucké, Holvoet 2008 JAAMAS) |
| 11 | WebSearch | `VDA 5050 fleet management peer-reviewed paper interface AGV master control` | 10 | 0 peer-reviewed |
| 12 | WebSearch | `Open-RMF robotics middleware framework fleet interoperability paper` | 10 | 1 (Valner 2022) |
| 13 | WebSearch | `Fragapane de Koster Sgarbossa Strandhagen planning and control of autonomous mobile robots intralogistics decentralized` | 10 | 1 (Fragapane 2021) |
| 14 | WebSearch | `Digani Sabattini Secchi coordination multiple AGVs quadratic optimization centralized versus decentralized local negotiation` | 10 | 1 (Digani 2019) |
| 15 | WebSearch | `Mes van der Heijden van Harten comparison of agent-based scheduling to look-ahead heuristics real-time transportation problems` | 10 | 1 (Mes 2007) |
| 16 | WebSearch | `Otte Kuhlman Sofge auctions multi-robot task allocation communication limited environments` | 10 | 1 (Otte 2020) |
| 17 | WebSearch | `lifelong multi-agent pickup and delivery token passing decentralized versus CENTRAL Ma Li Kumar Koenig AAMAS 2017` | 10 | 1 (Ma 2017) |
| 18 | WebSearch (extended) | `AGV fleet central controller failure communication loss robustness simulation decentralized recovery warehouse` | 18 links | 1 (Matos 2021) |
| 19 | WebSearch | `holonic control architecture automated guided vehicles manufacturing PROSA AGV heterarchical` | 10 | 1 (PROSA 1998, foundational; plus the semi-heterarchical 2018 paper, snippet only) |
| 20 | WebSearch | `"Highly-scalable traffic management of autonomous industrial transportation systems" Draganjac comparison centralized` | 10 | 0 (already known) |
| 21 | Semantic Scholar title-match API (15 titles, lookups for metadata/abstracts) | listed titles | 9 matched, 5 HTTP 429, 1 not found | 0 new (lookups) |
| 22 | WebSearch | `comparison centralized and decentralized control AGV system simulation throughput study` | 10 | 0 peer-reviewed confirmed (led to the Klein thesis, a VT thesis and an unverified ICA holonic paper) |
| 23 | WebSearch | `"VDA 5050" mobile robots interoperability IEEE conference evaluation master control` | 10 | 0 (Wagner 2026 already known) |
| 24 | WebSearch | `mobile robot fleet task reallocation after server outage peer-to-peer fallback warehouse robots offline completing assigned tasks` | 10 | 0 (patents and preprints only) |
| 25 | WebSearch | `central versus decentral dispatching automated guided vehicles simulation layout complexity real-world input data fewer vehicles` | 10 | 1 (Schmidt et al. 2020) |
| 26 | WebSearch | `AGV fleet management system redundancy hot standby server failover industrial master control availability` | 16 | 0 peer-reviewed (vendor documents only) |
| 27 | WebSearch | `Wi-Fi roaming handover AGV industrial measurement packet loss mobile robots factory wireless outage` | 10 | 0 in scope (an adjacent Wi-Fi 6 handover measurement paper was not opened; PDF fetch failed) |
| 28 | WebSearch | `multi-robot warehouse task allocation hybrid centralized decentralized comparison communication range degraded connectivity simulation journal` | 10 | 0 |
| 29 | WebSearch | `intralogistics AMR fleet decentralized task allocation robustness central server failure experiment journal 2023 2024 2025` | 10 | 0 |

**Where I stopped:** after searches 26–29, four consecutive searches that added no new peer-reviewed relevant paper (the stopping rule needs two). The backward-reference strand covered the De Ryck 2020 reference list (selected entries, read in the PDF) and the references of Fragapane 2021 and Schmidt 2020 as cited in their text. The forward strand covered Semantic Scholar citations of all three seeds, OpenAlex citations of Draganjac 2016 and Lujak 2020, and OpenCitations for De Ryck 2020 (count only).

**Databases or services I could not use fully:**
- OpenAlex: HTTP 429 after about 6 calls (shared daily budget).
- Semantic Scholar: intermittent HTTP 429.
- Crossref: intermittent non-JSON errors, which left some retraction checks unverified.
- Wiley/Hindawi: HTTP 403, so Lujak 2020 full text was unavailable.
- SpringerLink: HTTP 503 (Digani 2019, Otte 2020).
- ResearchGate: an HTML wall instead of the PDF (Draganjac 2016).
- core.ac.uk: HTTP 403. HAL (Grosset 2024, Sanogo 2024) and IRIS Unimore (Digani CASE 2015) returned HTML instead of PDFs.
- IEEE Xplore and ScienceDirect paywalled items were not accessed.
- Google Scholar, ACM DL, AAAI, IJCAI and Taylor & Francis were not queried directly; WebSearch served as the general engine.
- The Retraction Watch database was not queried directly. Retraction status rests on Crossref `updated-by`/`update-to` and OpenAlex `is_retracted`.
