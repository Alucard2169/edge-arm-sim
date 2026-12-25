# Order spikes and dynamic, online order arrival for AGV/AMR fleets (warehouses, factories)

Compiled 2026-12-25. Literature only, no simulation. Scope: how dispatching and task allocation for AGV/AMR fleets cope with dynamic order arrival and demand surges, and what this means for the follow-on question: "When the central controller or its Wi-Fi link fails, how much work does the fleet lose, and can peer-to-peer reallocation recover it better than a simple backup plan?"

Conventions used below:
- **Access level:** [FULL] = full text read (publisher version or accepted manuscript); [ABS] = abstract only; [SNIP] = search snippet, title or second-hand description only.
- **Number type:** (SIM) = simulation result; (REAL) = measured in real operations or on real robots; (ASSUMP) = an assumed input or scenario parameter.
- **Retraction check:** Crossref `updated-by` field plus OpenAlex `is_retracted`, both run 2026-12-25. "Not retracted" means no retraction notice turned up in either record.
- **Peer review:** Only peer-reviewed journal and conference papers count as evidence. Preprints, theses and working papers appear only in the section "Preprints — not used as evidence".
- **Pre-2015 papers:** These are flagged FOUNDATIONAL (Egbelu & Tanchoco 1984; De Koster et al. 2004; Le-Anh & De Koster 2005; Le-Anh et al. 2010; Pavone et al. 2011; Erol et al. 2012).

---

## Q1. How are dynamic order arrival and peaks modelled for AGV/AMR fleets (Poisson, non-homogeneous, real order logs)? Which papers use measured order data? What peak-to-mean ratios are reported?

### Takeaway
Most peer-reviewed AGV/AMR dispatching studies we opened use a stationary arrival process: a constant task release rate, or Poisson/exponential or uniform inter-arrival times. Load is varied only *between* runs, as "not busy / typical / busy" levels or task frequencies. Two exceptions model peaks explicitly. One is RMFS work that uses a two-phase Markov-modulated Poisson process (MMPP); the other is an RMFS queueing paper on time-varying arrivals that we could not open. We found no published peer-reviewed AGV/AMR paper that reports a measured intra-day peak-to-mean ratio from real order logs. The only peak figures we found are assumed scenario parameters: a busy level of 2× the typical daily volume, peak phases with 4× or 7× the off-peak rate (the latter from a non-peer-reviewed thesis), and task frequencies spanning 0.2 to 10 tasks per timestep.

### Cited Findings
**Stationary arrivals (the dominant pattern)**
- Ma et al. (AAMAS 2017), the benchmark lifelong multi-agent pickup-and-delivery (MAPD) paper, adds tasks at a **constant** frequency of 0.2, 0.5, 1, 2, 5 or 10 tasks per timestep. Each run draws from a fixed 500-task sequence with random pickup and delivery endpoints, with 10–50 agents on a small simulated warehouse grid (ASSUMP). The large-warehouse test uses 1,000 tasks at 50 tasks per timestep with 100–500 agents (ASSUMP). There are no bursts within a run. At the highest frequency, all tasks are released in the first 50 timesteps, which the authors treat as close to "all tasks known at the start". [FULL] — [Ma et al. 2017 author PDF](https://www2.cs.sfu.ca/~hangma/pub/aamas17.pdf)
- Okumura et al. (IJCAI 2019) reuse exactly the same MAPD set-up: 500 tasks, frequencies 0.2–10, 10–50 agents, a 21×35 grid and 100 random instances (ASSUMP). [FULL] — [Okumura et al. 2019, IJCAI proceedings](https://www.ijcai.org/proceedings/2019/0076.pdf)
- Le-Anh, De Koster & Yu (IJPR 2010, FOUNDATIONAL) use uniform or exponential load inter-arrival times with mean τ = 3 or 3.6. With 6 vehicles this gives a vehicle utilisation of "about 80% or more" (ASSUMP). They note that the uniform distribution's variance (τ²/3) is one third of the exponential's (τ²), and that all methods perform better under the lower-variance arrivals (SIM). [FULL, accepted manuscript] — [Le-Anh et al. 2010 (HAL)](https://hal.science/hal-00561816v1/file/PEER_stage2_10.1080%252F00207540903443279.pdf)
- Singh et al. (WSC 2023) dispatch a heterogeneous, battery-constrained AGV fleet. The layout and fleet data come from an industry partner (Brainport Industries Campus). Requests are "first generated from a Poisson process and then the specified number of requests are sampled randomly". The levels are |R| ∈ {450, 900, 1800} requests per 24 h, labelled "not-busy, typical, and busy" (ASSUMP). The busy level is therefore **2.0× the typical daily volume**, but this is a day-level scenario, not an intra-day peak. [FULL] — [Singh et al. 2023, WSC](https://informs-sim.org/wsc23papers/163.pdf)
- Zhang, Liu & Peng (WSC 2023) schedule AGVs in a stochastic warehouse: "Orders arrive at the system following a Poisson process … The randomness in the simulation model arises from the random arrival of orders" (ASSUMP). [FULL, skimmed] — [Zhang, Liu & Peng 2023, WSC](https://www.informs-sim.org/wsc23papers/272.pdf)
- D'urso et al. (IEEE CASE 2023) model item demand as a continuous-time spatio-temporal Poisson process and deliberately operate "in a near heavy-load regime (i.e., the order arrival rate is approximately equal to the service rate)" (ASSUMP). [FULL, skimmed] — [D'urso et al. 2023](https://ece.uwaterloo.ca/~sl2smith/papers/2023CASE-Distributed_Mult-Robot_Warehouse.pdf)
- Xin et al. (C&IE 2024) study dynamic warehouse AGV task allocation with **batch** arrivals. For example, "T10A6" means 10 tasks arrive at each of 6 epochs, at 30 s or 1 min intervals depending on the task-to-AGV ratio (ASSUMP). These are synthetic, and each arrival triggers rolling-horizon re-optimisation. [FULL, skimmed] — [Xin et al. 2024](https://ieyjzhou.github.io/files/2024CIEwarehouseAGV.pdf)
- Van Lon & Holvoet (JAAMAS 2017) do not model spikes as such. Instead they parameterise dynamic pickup-and-delivery (PDPTW) scenarios by three measures. *Dynamism* (20/50/80%) is the continuity of change in order inter-arrival times, as defined in Van Lon et al. 2016, EJOR. *Urgency* (5/20/35 min) is the maximum reaction time available for an order. *Scale* (1/5/10) multiplies the number of vehicles and orders (all ASSUMP). [FULL, accepted manuscript] — [Van Lon & Holvoet 2017 (Lirias)](https://lirias.kuleuven.be/retrieve/38db26c0-cedb-4ca0-aaa3-14c9733cfaeb)

**Explicit time-varying or peak demand**
- Lamballais Tessensohn et al. (EJOR 2022): per the abstract snippet, "the length of the peak demand phase and the height of the peak affects the optimal policy choice", and "policies that continually reallocate resources based on the workload outperform benchmark policies from practice". [SNIP: EJOR full text blocked (403); abstract text taken from a search snippet of the EUR repository page] — [Lamballais et al. 2022, EJOR](https://doi.org/10.1016/j.ejor.2021.09.001); [EUR record](https://pure.eur.nl/en/publications/dynamic-policies-for-resource-reallocation-in-a-robotic-mobile-fu/)
  - Model details (MMPP, peak durations, rate ratios) come only from the earlier PhD-thesis version of this chapter, which is not peer-reviewed. They are listed in "Preprints — not used as evidence".
- Duan, Zhang, Gonzalez & Qi (C&IE 2021), "Performance evaluation for Robotic Mobile Fulfillment Systems with time-varying arrivals". The keywords are material handling, queueing theory and stochastic modelling. We could not open the abstract or full text, so we cannot report its arrival model or numbers. [SNIP: title and keywords only] — [dblp record](https://dblp.org/rec/journals/candie/DuanZGQ21.html); DOI 10.1016/j.cie.2021.107365
- Schaefer, Čáp, Fiedler & Vokřínek (ICAART 2021) study on-demand robotic fleet routing in capacitated networks with time-varying demand. They show the limits of steady-state flow methods under time-varying demand. Their LP routing "can route 42% more traffic in congestion-free regime than the steady-state flow approach" (SIM, one illustrative network). [ABS] — [Schaefer et al. 2021](https://doi.org/10.5220/0010261009070915)
- Zhang, Gong, Yuan & Chen (TR-E 2024) build stochastic dynamic-priority queueing network models of robotic warehouses. Per abstract mirrors, dynamic priority gives "shorter delay times than the static priority model and the FCFS model" (SIM/analytical). [SNIP: abstract via mirror] — [EM Lyon record](https://research.em-lyon.com/esploro/outputs/journalArticle/Robotic-warehouse-systems-considering-dynamic-priority/9921864209453); DOI 10.1016/j.tre.2024.103779

**Real or measured data (none of it gives an intra-day peak profile)**
- Zhen, Tan, de Koster & Wang (Transportation Science 2023) motivate their work with "Double 11" 2020. They cite an industry press release: about 74.1 billion USD revenue and about 2.32 billion delivery orders shipped by the Cainiao network that day (REAL, industry-reported). They assume orders "arrive continuously" and are batched once enough accumulate. Their case uses a roughly 5,000 m² RMFS warehouse in the Cainiao network. No peak-to-mean ratio is given. [FULL, accepted manuscript, skimmed] — [Zhen et al. 2023 (PolyU repository)](https://ira.lib.polyu.edu.hk/bitstream/10397/106816/1/Zhen_How_Deploy_Robotic.pdf)
- Allgor, Cezik & Chen (INFORMS J. Applied Analytics 2023), Amazon robotic fulfilment centres. A new pod/unit-selection algorithm reduced drive travel per unit picked by **62%**, which reduced the number of drives needed by **31%** (REAL, company-reported deployment). This is not a spike study. [SNIP: abstract via RePEc and press summaries] — [RePEc record](https://econpapers.repec.org/RePEc:inm:orinte:v:53:y:2023:i:4:p:266-282); DOI 10.1287/inte.2022.1143
- De Koster, Le-Anh & van der Meer (J. Operations Management 2004, FOUNDATIONAL) tested vehicle dispatching rules on data from **three real-world settings**: a distribution centre, a production plant and a container transshipment terminal (as described by Le-Anh et al. 2010). [SNIP] — [working-paper version](https://repub.eur.nl/pub/1324/ERS%202004%20031%20LIS.pdf); DOI 10.1016/j.jom.2004.05.006; description in [Le-Anh et al. 2010](https://hal.science/hal-00561816v1/file/PEER_stage2_10.1080%252F00207540903443279.pdf)
- Le-Anh & De Koster (IJPR 2005, FOUNDATIONAL) "evaluate the dispatching rules' performance using the experimental design of a real-life case study". [ABS] — [Le-Anh & De Koster 2005](https://doi.org/10.1080/00207540412331320481)

### Inferences
- Peak height and duration are almost always **assumed** in this literature. Lamballais-style MMPP scenarios at 4× and 7× (see the thesis notes in the Preprints section) and Singh's 2× busy day are the only explicit peak magnitudes we found. A follow-on study must justify its spike shape on its own, for example with a two-phase MMPP or a step surge parameterised by height × duration, and should report a sensitivity sweep. Lamballais et al. found that duration and height, not only mean rate, change which policy is best.
- Using the thesis's own scenario definitions (high phase rate r× the low rate, and high phase lasting 1/r of the low phase), the implied peak-to-mean ratio is (1 + r)/2: **2.5 for r = 4 and 4.0 for r = 7**. This is our own derivation from assumed parameters, not a reported figure.
- Ma et al.'s frequency sweep is a useful "overload ladder": frequency × task duration versus fleet size decides whether the system saturates. Note that Ma et al. report that at higher frequencies "tasks pile up for all of them in the steady state" (SIM).

### Gaps
- We found no published peer-reviewed AGV/AMR paper that publishes a measured intra-day order-arrival profile or peak-to-mean ratio from real warehouse or factory logs. A 2026 preprint (SOAR) claims to use 31 days of real Geekplus order data; see the Preprints section.
- Duan et al. (2021) on time-varying RMFS arrivals could not be opened; its arrival model is unknown to us.
- We found no published paper among those opened that models a spike *concurrent with* a controller or communication failure.

---

## Q2. Which dispatching/allocation methods have been evaluated under dynamic arrivals or spikes, and how did central and decentralised approaches compare (numbers)?

### Takeaway
At moderate load, central optimisation usually gives better service times or costs than decentralised or token-passing methods. Examples: central service time up to 48% lower than Token Passing in lifelong MAPD, and central cost 94.2% of a contract-net multi-agent system (MAS) on average across dynamic PDPTW scenarios. The advantage narrows, or reverses, as load and urgency rise. In Ma et al., the central-to-TP service-time ratio rises from 0.72 to 0.95 for 10 agents as task frequency goes from 0.2 to 10. Van Lon & Holvoet found the MAS cheaper (central cost 112.3% of MAS) for very urgent, medium-to-highly dynamic, medium-to-large-scale scenarios. Central methods' computation time also grows sharply with fleet and task count: up to 3.4 s per timestep in Ma et al., with real-time operation lost for large fleets. No study we opened modelled a controller failure or link loss during a surge.

### Cited Findings
**Lifelong MAPD (warehouse grid, simulation)**
- Ma et al. 2017 compare Token Passing (TP; decoupled, using a token as synchronised shared memory that "can easily be extended to a fully distributed MAPD algorithm"), TP with Task Swaps (TPTS; "requires limited communication among agents") and CENTRAL, a central strawman that assigns tasks and plans paths with Conflict-Based Search. Results [FULL] — [Ma et al. 2017](https://www2.cs.sfu.ca/~hangma/pub/aamas17.pdf):
  - TPTS service time is up to about **42%** lower than TP's, and CENTRAL's up to about **48%** lower (SIM).
  - Service times at frequency 0.2 with 10 agents: TP 38.54, TPTS 29.33, CENTRAL 27.78 timesteps; CENTRAL/TP ratio 0.72 (SIM).
  - At frequency 10 with 10 agents: TP 495.93, TPTS 505.26, CENTRAL 472.56; ratio **0.95** (SIM).
  - With 50 agents, the ratio is 0.54 at frequency 0.2, 0.52 at frequency 2 and 0.80 at frequency 10 (SIM).
  - Runtime per timestep: TP < 10 ms, TPTS < 200 ms, CENTRAL < 4,000 ms. CENTRAL reached 3,426 ms per timestep at 50 agents (SIM, 2.5 GHz laptop).
  - In the large warehouse (100–500 agents, 50 tasks per timestep), "TPTS and CENTRAL did not allow for real-time lifelong operation for large numbers of agents" (SIM).
- Okumura et al. 2019: Priority Inheritance with Backtracking (PIBT), whose implementation "can be fully decentralized without global communication", versus TP on the Ma et al. testbed. PIBT "significantly outperforms TP" in makespan, service time and runtime. Examples of service time: frequency 0.2 with 50 agents, PIBT 24 vs TP 38; frequency 2 with 50 agents, 41 vs 51; frequency 10 with 10 agents, 492 vs 501 (SIM). Runtimes: PIBT 142–776 ms vs TP 882–13,953 ms in total (SIM). No CENTRAL baseline was run. [FULL] — [Okumura et al. 2019](https://www.ijcai.org/proceedings/2019/0076.pdf)

**Dynamic pickup-and-delivery with a fairness-controlled central vs MAS comparison (logistics, not AGVs specifically)**
- Van Lon & Holvoet (JAAMAS 2017) compare a centralised OptaPlanner solver (COP) with a dynamic contract-net (DynCNET) multi-agent system built on the same solver. The real-time simulator gives both the same CPU budget (single core); both were tuned. [FULL] — [Van Lon & Holvoet 2017](https://lirias.kuleuven.be/retrieve/38db26c0-cedb-4ca0-aaa3-14c9733cfaeb)
  - Averaged over all 27 scenario classes, COP's cost is **94.2%** of MAS's (SIM).
  - For "medium to very dynamic, very urgent, and medium to large scale" scenarios, COP's cost is **112.3%** of MAS's (SIM).
  - Example: dynamism 50%, urgency 5 min, scale 10 gives COP 15.574 vs MAS 13.513 (ratio 1.153, p ≈ 9e-25). At low urgency (35 min) COP wins by 10–18% (ratios 0.816–0.900) (SIM).
  - Authors: "the advantage of COP of having a global view on the problem diminishes for very urgent problems. For very urgent problems, COP may not have enough time for searching the solution space."
  - They reject the hypotheses that MAS has a lower cost on more dynamic, more urgent or larger problems taken one property at a time. MAS wins only when all three hold.

**Vehicle-based internal transport (AGV/forklift), central dispatching rules vs central rolling-horizon optimisation**
- Le-Anh et al. 2010 compare two look-ahead dispatching rules (nearest-vehicle-first, NVF, and NVF with look-ahead, NVF_LA) with five real-time schedulers: dynamic assignment with and without look-ahead (DAS, LAS), and insertion, combined-heuristic and column-generation methods under rolling horizons. All are central. Column generation, the combined heuristic and LAS "consistently outperform dispatching rules". [ABS + FULL] — [Le-Anh et al. 2010](https://hal.science/hal-00561816v1/file/PEER_stage2_10.1080%252F00207540903443279.pdf)

**RMFS multi-agent vs central (static order sets with re-optimisation on order arrival)**
- Teck, Vansteenwegen & Dewil (SIMPAT 2023) compare a multi-agent system (auctions plus dispatching rules; 3–48 robots, 3–12 stations) with a centralised memetic algorithm. [FULL, accepted manuscript] — [Teck et al. 2023 (Lirias)](https://lirias.kuleuven.be/retrieve/718159)
  - The MAS reaches good quality "in only of a fraction of the computation required by the central algorithm" (SIM).
  - "In the special case where there is no time limit the centralized algorithm is still preferred" (SIM).
  - With bidirectional lanes, 3%, 10%, 19%, 35% and 61% of routes needed conflict resolution for 3, 6, 12, 24 and 48 AMRs (SIM).
  - Fairness caveat: "the centralized algorithm does not include a collision avoidance strategy in its evaluation". The authors re-simulated central schedules with collision avoidance for the bidirectional comparison.

**Decentralised AGV task allocation vs industrial central heuristic**
- De Ryck, Pissoort, Holvoet & Demeester (J. Manuf. Syst. 2021) use a sequential single-item (SSI) auction with resource (battery) constraints. They benchmark it against an industrial heuristic and an optimal solution on 1–4 robots and 1–10 tasks. The auction "outperforms the industrial benchmark in computation" and "scales well with the complexity of the system" (SIM). [FULL, accepted manuscript, skimmed] — [De Ryck et al. 2021 (Lirias)](https://lirias.kuleuven.be/retrieve/614176)
- De Ryck et al. (J. Manuf. Syst. 2022) extend the auction with routing constraints. The accepted manuscript could not be retrieved (server 503). [Not opened] — DOI 10.1016/j.jmsy.2021.11.012

**Distributed partitioning near heavy load**
- D'urso et al. 2023 partition the warehouse into equal-work zones with a distributed power-diagram algorithm, using Poisson demand near heavy load. A team of **5 robots with 5-item capacity collects 10–30% more items per day** than naive order-to-picker allocation and an existing equitable partitioning method (SIM). [FULL, skimmed] — [D'urso et al. 2023](https://ece.uwaterloo.ca/~sl2smith/papers/2023CASE-Distributed_Mult-Robot_Warehouse.pdf)

**Theory: dynamic vehicle routing under light vs heavy load (FOUNDATIONAL)**
- Pavone, Frazzoli & Bullo (IEEE TAC 2011) treat the m-vehicle Dynamic Traveling Repairman Problem with stochastic arrivals. "Previously known control algorithms rely on centralized task assignment and are not robust against changes in the environment." They show that "partitioning policies, whereby the environment is partitioned among the vehicles and each vehicle follows a certain set of rules within its own region, are optimal in heavy-load conditions". They also give adaptive, distributed policies that stabilise the system "in any load condition" (analytical). [ABS] — [Pavone et al. 2011](https://doi.org/10.1109/tac.2010.2092850)

**RMFS resource reallocation under time-varying demand (central MDP-based policies)**
- Lamballais et al. 2022: dynamic reallocation of robots and workstations between picking and replenishment beats fixed allocations from practice under peaks (SIM). [SNIP] — [Lamballais et al. 2022](https://doi.org/10.1016/j.ejor.2021.09.001)

**Surveys (qualitative only)**
- De Ryck, Versteyhe & Debrouwere (J. Manuf. Syst. 2020): "Current employed AGV systems … almost all operate under a form of centralized control: one central controller controls the whole fleet of AGVs." Their Table 1 lists centralised control as "Global optimum … Not robust in dynamic situations" and decentralised as "Sub-optimal … Robust in dynamic situations". These are table claims without numbers. A rotating auctioneer gives "no single point of failure". [FULL, accepted manuscript] — [De Ryck et al. 2020 (Lirias)](https://lirias.kuleuven.be/retrieve/08ecae3c-2264-4f2b-bdd1-fee307665ee1)
- Fragapane, de Koster, Sgarbossa & Strandhagen (EJOR 2021): "Compared to an AGV system in which a central unit takes control of scheduling, routing, and dispatching decisions for all AGVs, AMRs can … decentralize the decision-making process. Decentralized decision-making allows the system to react dynamically to changes." [ABS] — [Fragapane et al. 2021](https://doi.org/10.1016/j.ejor.2021.01.019)
- Azadeh, de Koster & Roy (Transportation Science 2019): robotic systems "provide flexibility in managing varying demand requirements". New robotic systems "have hardly been studied in academic literature". [ABS] — [Azadeh et al. 2019](https://doi.org/10.1287/trsc.2018.0873)

**CBBA with new tasks**
- The only CBBA-with-new-task paper we opened is an author-hosted paper on multi-UAV teams whose venue we did not verify (Buckman, How & Choi, CBBA with Partial Replanning). It is listed in the Preprints section. We found no published peer-reviewed paper that evaluates CBBA against a central dispatcher in an AGV/AMR warehouse under surges.

### Inferences
- The narrowing gap is consistent across three independent set-ups: Ma et al. (MAPD), Le-Anh et al. (internal transport) and Singh et al. (AGV dispatching; see Q3). As arrivals approach or exceed fleet capacity, central optimisation gains less over simpler, more local methods, because capacity binds and "there are often loads in the neighborhood" (Le-Anh et al. 2010). Pavone et al.'s heavy-load optimality of partitioning policies gives a theoretical reason. **Implication for the follow-on:** losing central optimisation *during* a spike may cost less in relative terms than losing it at moderate load. The absolute backlog accumulated during an outage, however, grows with arrival rate. These are different quantities and should be reported separately.
- Central computation scales badly with fleet and backlog size (Ma et al.: CENTRAL up to 3.4 s per timestep; real-time operation lost at 100–500 agents). Spikes enlarge the open-task set, so a central re-planner can become a bottleneck exactly when it is needed. This is an argument for measuring re-planning latency, not just solution quality, in the follow-on.
- Van Lon & Holvoet is the only paper we opened that equalised compute between central and decentralised variants. Their result (central better on average, MAS better only when urgent, dynamic *and* large) is the most defensible prior for a P2P-vs-central comparison.

### Gaps
- We found no published paper that compares central and decentralised AGV/AMR allocation under an explicit *spike* (a time-varying peak inside a run), as opposed to constant-rate load levels.
- We found no published paper among those opened that quantifies work lost when the central controller or its link fails during a surge, or compares peer-to-peer reallocation against a backup controller under surge load.
- Hu et al. (C&IE 2020; DRL mixed-rule AGV scheduling) and Malus et al. (CIRP Annals 2020; multi-agent RL for AMR order dispatching) are directly relevant, but only their titles and snippets were accessible. Their numbers are unknown to us.

---

## Q3. How much do simple dispatching rules (nearest idle vehicle, FCFS) lose against optimised or learned methods under spikes or high load?

### Takeaway
Simple rules can lose a great deal at moderate load and much less at high load. In Le-Anh et al. 2010, column-generation scheduling cut average load waiting time by up to **86.2%** versus nearest-vehicle-first (NVF), at about 80% or more utilisation. The authors note that the gains shrink as arrival rate rises. In Singh et al. 2023, a learned linear dispatching rule saved about 19% on average versus a practice heuristic. With only 3 AGVs, its advantage fell from **14.85% to 3.27%** as daily requests rose from 450 to 1,800. With 12 AGVs it held at about 17%. FCFS-type rules repeatedly perform worst in RMFS and robotic-warehouse settings, but most of those comparisons are not spike-specific.

### Cited Findings
- **Le-Anh et al. 2010 (FOUNDATIONAL, SIM):**
  - Largest improvement in average load waiting time of column generation over NVF: **86.2%** (U-layout, uniform arrivals, τ = 3.6) and **83.3%** (I-layout).
  - The combined heuristic beats insertion by up to **42.2%**.
  - NVF_LA improves on NVF by only **27.7%** in the I-layout.
  - "The lower the load arrival rates (or the larger the load inter-arrival time τ) are, the bigger the improvements … since in highly utilized systems there is little gain in prematurely sending vehicles to pick-up locations as there are often loads in the neighborhood to be picked up."
  - Column generation is suitable only below about 15 vehicles because of runtime.
  - [FULL] — [Le-Anh et al. 2010](https://hal.science/hal-00561816v1/file/PEER_stage2_10.1080%252F00207540903443279.pdf)
- **Singh et al. 2023 (SIM, layout and fleet from industry):** learned AGV-specific linear dispatching rule (LDR) vs EDDBID, a practice heuristic that gives earliest-due-date requests to idle AGVs. [FULL] — [Singh et al. 2023](https://informs-sim.org/wsc23papers/163.pdf)
  - 3 AGVs, tightness τ = 0.1: −14.85% (450 requests), −9.71% (900), −3.27% (1,800).
  - 3 AGVs, τ = 1: −24.14%, −17.53%, −8.07%.
  - 12 AGVs, τ = 0.1: −16.72%, −17.77%, −17.07%.
  - Largest saving: −30.78% (6 AGVs, τ = 1, 450 requests).
  - Average saving "about 19% across all scenarios". Savings are "pronounced when the available fleet size is large and when requests' time windows are tighter".
- **De Koster et al. 2004 (FOUNDATIONAL), three real-world settings:** per the working-paper snippet, simple distance-based rules "perform best for all cases" on average waiting time, but "the penalty for this is a relatively high maximum load waiting time". Adding a time threshold for long-waiting loads appears to give the best overall performance (SIM on real-setting data). [SNIP] — [ERS working paper](https://repub.eur.nl/pub/1324/ERS%202004%20031%20LIS.pdf)
- **Le-Anh & De Koster 2005 (FOUNDATIONAL):** "reassigning moving-to-park vehicles has a significant positive effect on reducing the average load waiting time". Combined multi-attribute dispatching with vehicle reassignment "yields the best performance overall" (SIM, real-life case design). [ABS] — [Le-Anh & De Koster 2005](https://doi.org/10.1080/00207540412331320481)
- **Teck et al. 2023 (RMFS):** "Simple dispatching rules like the FIFO rule performed badly." Their MAS-regret rule "outperforms a dispatching method … that is used in a real-world RMFS application" (SIM). [FULL] — [Teck et al. 2023](https://lirias.kuleuven.be/retrieve/718159)
- **Boysen, Briskorn & Emde (EJOR 2017), second-hand via Teck et al. 2023:** "optimized pick order processing may cut the required number of robots in half … compared to simple decision rules" (SIM). [SNIP: not opened] — [Teck et al. 2023, related-work section](https://lirias.kuleuven.be/retrieve/718159)
- **Erol et al. (Applied Soft Computing 2012, FOUNDATIONAL), second-hand via Teck et al. 2023:** a multi-agent approach to dynamic machine and AGV scheduling "outperformed the frequently used dispatching rules" and was "competitive with some centralized optimization algorithms" (SIM). [SNIP] — DOI 10.1016/j.asoc.2012.02.001; described in [Teck et al. 2023](https://lirias.kuleuven.be/retrieve/718159)
- **Zhang et al. (TR-E 2024):** dynamic priority gives shorter delays than static priority and FCFS (analytical/SIM). [SNIP] — [EM Lyon record](https://research.em-lyon.com/esploro/outputs/journalArticle/Robotic-warehouse-systems-considering-dynamic-priority/9921864209453)
- **Lamballais et al. 2022:** continual workload-based reallocation outperforms practice benchmark policies under time-varying demand (SIM). [SNIP] — [Lamballais et al. 2022](https://doi.org/10.1016/j.ejor.2021.09.001)
- **Merschformann, Lamballais, de Koster & Suhl (OR Perspectives 2019):** in RMFS simulation, "the decision rules for pick order assignment have a strong impact on the unit throughput rate", whereas replenishment assignment, pod selection and pod storage rules do not (SIM). [ABS] — [Merschformann et al. 2019](https://doi.org/10.1016/j.orp.2019.100128). Note: an erratum is registered (10.1016/j.orp.2020.100169).

### Inferences
- For the follow-on's "simple backup plan" baseline, NVF/nearest-idle is a strong *average-wait* baseline at high utilisation. Le-Anh et al. 2010 and De Koster et al. 2004 both find distance-based rules competitive. Its weakness is the tail (maximum wait). A fair backup baseline should therefore be NVF with a waiting-time threshold, or with moving-vehicle reassignment, not plain FCFS.
- Expected gaps should depend on load and fleet size. With small fleets near saturation, smart methods gain little (Singh: −3.27%). With larger fleets and tight time windows, gains of 17–30% persist.

### Gaps
- We found no published paper that reports the loss of nearest-idle or FCFS versus optimised or learned methods *specifically during a transient spike* (time-varying rate within a run), as opposed to across constant-rate levels.
- Hu et al. 2020 and Malus et al. 2020 (learned dispatching vs rules) could not be read. Their reported gaps are unknown to us.

---

## Q4. Were baselines fair (tuned, same information, backup controller, offline operation)?

### Takeaway
Fairness is uneven. Only Van Lon & Holvoet (2017) explicitly equalised computation and tuned both central and decentralised variants. Le-Anh et al. (2010) tuned their look-ahead rule. Ma et al.'s CENTRAL is an admitted strawman. Teck et al.'s central algorithm ignored collision avoidance. Singh et al. compared against an untuned practice heuristic. **None** of the papers we opened modelled a backup controller, central-controller failure, communication loss, or robots continuing to work offline.

### Cited Findings
- Van Lon & Holvoet 2017: "to ensure fairness both implementations are subject to the same constraints with respect to hardware resources and software limitations". Both use OptaPlanner, and the MAS parameters were tuned on a separate 45-scenario tuning set. Communication loss is not simulated, but the auction uses a maximum duration "because it is more robust in case of (partial) communication loss, vehicle failures, and other unforeseen events". The authors argue that a distributed MAS deployment "is robust to hardware failure. If some hardware fails … it would only affect one vehicle and the orders that it has won", but this is not tested. [FULL] — [Van Lon & Holvoet 2017](https://lirias.kuleuven.be/retrieve/38db26c0-cedb-4ca0-aaa3-14c9733cfaeb)
- Ma et al. 2017: CENTRAL is described as "a centralized strawman MAPD algorithm without this guarantee" (no completeness guarantee). TP relies on a "synchronized shared block of memory", the token. Communication is assumed perfect, and no failures are tested. [FULL] — [Ma et al. 2017](https://www2.cs.sfu.ca/~hangma/pub/aamas17.pdf)
- Okumura et al. 2019: PIBT assumes agents communicate only locally. The only baseline is TP, with no central optimiser. No failures. [FULL] — [Okumura et al. 2019](https://www.ijcai.org/proceedings/2019/0076.pdf)
- Le-Anh et al. 2010: the NVF_LA look-ahead length was "set during the experimentation by selecting the one with the best performance", so the rule baseline was tuned. Schedulers were given an artificial maximum-wait window derived from an NVF pre-run. All methods are central, with no failures. [FULL] — [Le-Anh et al. 2010](https://hal.science/hal-00561816v1/file/PEER_stage2_10.1080%252F00207540903443279.pdf)
- Teck et al. 2023: "the centralized algorithm does not include a collision avoidance strategy in its evaluation". The authors partially corrected this by re-simulating central schedules with collision avoidance. [FULL] — [Teck et al. 2023](https://lirias.kuleuven.be/retrieve/718159)
- Singh et al. 2023: the baseline is EDDBID, a heuristic "used in practice". The learned rule uses richer features (such as ETA and distance to centre), so the two methods do not use the same information. No failures. [FULL] — [Singh et al. 2023](https://informs-sim.org/wsc23papers/163.pdf)
- Lamballais thesis chapter: assumes "Robot congestion or gridlock does not occur" (see Preprints section; EJOR version not checked).
- De Ryck et al. 2020: the auctioneer role "can be played by a central computer, by a fixed robot, or can be altered between robots … via token passing". Rotating it "increases [robustness] as there is no single point of failure" (qualitative). [FULL] — [De Ryck et al. 2020](https://lirias.kuleuven.be/retrieve/08ecae3c-2264-4f2b-bdd1-fee307665ee1)

### Inferences
- The follow-on study should borrow Van Lon & Holvoet's protocol: same compute, same solver core, tuned parameters for both arms. It should add what no paper we read included: a central arm with a hot-standby or backup controller, and an "offline" arm in which robots finish their current tasks or follow a fallback rule. Without these, central-vs-P2P comparisons under failure would repeat the unfair-baseline pattern seen here.

### Gaps
- We found no published paper among those opened that includes a backup or standby central controller as a baseline, or that measures what robots do when the central link is lost (stop, finish their queue, or fall back to local rules), under dynamic arrivals.

---

## Q5. Backward and forward citation chasing; warehouse OR (RMFS/Kiva) and AGV dispatching surveys

### Takeaway
Backward chasing from Le-Anh et al. (2010), Teck et al. (2023), Van Lon & Holvoet (2017) and PIBT led to the foundational dispatching-rule and agent-vs-central papers. Forward chasing (OpenAlex "cites:") from Lamballais et al. 2022 (68 citing works) and Van Lon & Holvoet 2017 (21 citing works) found a few time-varying or online RMFS papers. Most could only be identified by title, because Elsevier abstracts are not served by OpenAlex. This strand was stopped after two consecutive searches added no new relevant paper (Search log W20 and W21).

### Cited Findings
- Backward from Le-Anh et al. 2010: Egbelu & Tanchoco 1984 (FOUNDATIONAL; [IJPR](https://doi.org/10.1080/00207548408942459)), De Koster et al. 2004 (real-world rule tests) and Kim & Bae 2004 (look-ahead AGV dispatching at container terminals; not opened). [FULL source] — [Le-Anh et al. 2010](https://hal.science/hal-00561816v1/file/PEER_stage2_10.1080%252F00207540903443279.pdf)
- Backward from Teck et al. 2023: Van Lon & Holvoet 2017 (DOI seen in references: 10.1007/s10458-017-9371-y), Erol et al. 2012, Boysen et al. 2017, Giordani et al. (two-level decentralised MAS; "the decentralized method is more robust and efficient … However, the decentralized method tends to under-utilize the production resources"; second-hand), and De Ryck et al. 2021. [FULL source] — [Teck et al. 2023](https://lirias.kuleuven.be/retrieve/718159)
- Backward from Van Lon & Holvoet 2017: Van Lon et al. 2016, "Measures of dynamism and urgency in logistics", EJOR (title confirmed via Crossref; definitions read through the 2017 paper). — [DOI 10.1016/j.ejor.2016.03.021](https://doi.org/10.1016/j.ejor.2016.03.021)
- Forward from Lamballais et al. 2022 (OpenAlex, 68 citing works; top 40 by citations screened). Possibly relevant titles, **title only, not opened**:
  - Jiao, Li & Huang 2022, "Online joint optimization of pick order assignment and pick pod selection in RMFS" (C&IE; 10.1016/j.cie.2022.108856)
  - Zhang et al. 2024, dynamic priority (TR-E; see Q3)
  - Dudin et al. 2024, "Analysis of semi-open queueing network with correlated arrival process" (Operations Research Forum; 10.1007/s43069-024-00383-z)
  - Kim, Kang & Jung 2026, "A simulation-based deep learning approach to operational robot fleet sizing in RMFS" (C&IE; 10.1016/j.cie.2026.111910)
  - Zhen et al. 2023 (TS; skimmed, see Q1)
  - [OpenAlex query](https://api.openalex.org/works?filter=cites:W3199522953)
- Forward from Van Lon & Holvoet 2017 (21 citing works): Teck et al. 2023 (already found); Kazakova & Sukthankar 2020, "Comparing decentralized ongoing task allocation" (WI-IAT; abstract: "excess and deficit workforce can present some performance challenges"; marginal relevance). — [OpenAlex query](https://api.openalex.org/works?filter=cites:W2581275122)
- Forward from Ma et al. 2017 via PIBT: Okumura et al. 2019 (see Q2). Contini & Farinelli (RAS 2021, vol. 146) propose a decentralised token-passing method for multi-item pickup and delivery. It is compared with two centralised methods (global and greedy), and the abstract reports "similar quality in makespan and travel distance while reducing the computational effort". It does not vary arrival rate. [FULL, author preprint skimmed] — [Contini & Farinelli preprint](https://profs.scienze.univr.it/farinelli/pubs/contini-RAS-21-preprint.pdf)
- Healthcare AGVs with real request data (adjacent domain): Aziez, Côté & Coelho study fleet sizing and routing of hospital AGVs with dynamic demands, re-planning on each new request. A TR-E 2022 article is indexed (IDEAS listing; not opened). The working paper is summarised in the Preprints section.

### Inferences
- The RMFS operations-research strand (de Koster, Roy, Lamballais, Boysen, Zhen) is where explicit time-varying demand lives. The robotics/MAPF strand (Ma, Okumura, Li) uses constant-rate task streams. The agent-vs-central strand (Van Lon, De Ryck, Teck) uses static or mildly dynamic order sets. No single strand combines spikes, decentralisation and failure.

### Gaps
- Several forward-citation hits (Jiao 2022, Dudin 2024, Kim 2026) could not be screened beyond their titles. They may contain time-varying arrival results.
- Boysen et al. 2019 (EJOR e-commerce warehousing survey) could not be opened. We could not verify any peak-season magnitudes it may report.

---

## Key paper records (required per-paper fields)

| Paper | Access | Retraction | Problem | Method(s) | Fleet | Sim/real | Comms model | Failures tested | Baselines | Main result (numbers) | Leaves open | Central baseline fair? (backup? offline?) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ma, Li, Kumar, Koenig 2017, AAMAS ([PDF](https://www2.cs.sfu.ca/~hangma/pub/aamas17.pdf); Crossref DOI 10.65109/tnmo6004) | FULL | Not retracted | Lifelong MAPD with online task stream | TP, TPTS (decoupled) vs CENTRAL | 10–50; 100–500 (TP only) | Sim (grid) | Token = synchronised shared memory; perfect | None | Each other | CENTRAL service time up to 48% < TP; ratio 0.72 → 0.95 (10 agents, freq 0.2 → 10); CENTRAL ≤ 3.4 s/step; no real-time at 100–500 agents | Bursty arrivals, comms loss, failures | Strawman central; no backup; no offline mode |
| Okumura et al. 2019, IJCAI ([PDF](https://www.ijcai.org/proceedings/2019/0076.pdf)) | FULL | Not retracted | Iterative MAPF / MAPD | PIBT (decentralisable) | 10–50 | Sim | Local communication | None | TP | Service time 24 vs 38 (freq 0.2, 50 agents); 492 vs 501 (freq 10, 10 agents) | Central comparison, failures | No central baseline |
| Le-Anh, De Koster, Yu 2010, IJPR ([HAL](https://hal.science/hal-00561816v1/file/PEER_stage2_10.1080%252F00207540903443279.pdf)) FOUNDATIONAL | FULL | Not retracted (OpenAlex; Crossref check hit HTTP 429) | Real-time scheduling of internal transport vehicles | NVF, NVF_LA, DAS, LAS, insertion, combined, column generation (rolling horizon) | 6 (real-time); 2 or 6 (static) | Sim | Central; n/a | None | Tuned NVF_LA | Up to 86.2% (U) / 83.3% (I) lower average wait vs NVF; gains shrink at high load | Time-varying load, decentralisation | All central; rule baseline tuned; no backup |
| Van Lon & Holvoet 2017, JAAMAS ([Lirias](https://lirias.kuleuven.be/retrieve/38db26c0-cedb-4ca0-aaa3-14c9733cfaeb)) | FULL | Not retracted | Dynamic PDPTW (couriers) | Central OptaPlanner vs DynCNET MAS | Scale 1/5/10 (about 100 agents at largest) | Sim (real-time) | Messages, no loss | None (robustness argued, not tested) | Each other, tuned | Central cost 94.2% of MAS overall; 112.3% when urgent + dynamic + large | AGV specifics, spikes, failures | Most fair (same CPU and solver); no backup; no offline mode |
| Lamballais et al. 2022, EJOR ([DOI](https://doi.org/10.1016/j.ejor.2021.09.001)) | SNIP (EJOR); thesis version FULL (non-evidence) | Not retracted | RMFS robot/workstation reallocation under peaks | MDP-derived state- and cost-dependent policies | 16–64 robots (thesis) | Sim (queueing/MDP) | Central | None | Fixed and demand-dependent policies from practice | Peak height and length change optimal policy; continual reallocation beats practice | Congestion (assumed away in thesis), failures | Central only; no backup |
| Singh et al. 2023, WSC ([PDF](https://informs-sim.org/wsc23papers/163.pdf)) | FULL | Not retracted | Real-time heterogeneous AGV dispatching with battery | Learned linear dispatching rule | 3/6/12 | Sim (industry layout) | Central dispatcher | None | EDDBID (practice) | Average −19%; 3 AGVs: −14.85% → −3.27% as load ×4 | Failures; spikes within a day | Practice baseline, not tuned; no backup |
| D'urso et al. 2023, IEEE CASE ([PDF](https://ece.uwaterloo.ca/~sl2smith/papers/2023CASE-Distributed_Mult-Robot_Warehouse.pdf)) | FULL (skimmed) | Not retracted (OpenAlex; Crossref check hit HTTP 429) | Online picking with Poisson demand | Distributed equitable partitioning + service policy | 5 | Sim | Distributed partitioning | None | Naive allocation; prior partitioning | +10–30% items/day near heavy load | Non-stationary demand, failures | No central optimiser baseline |
| Teck, Vansteenwegen, Dewil 2023, SIMPAT ([Lirias](https://lirias.kuleuven.be/retrieve/718159)) | FULL | Not retracted | RMFS order picking and robot scheduling | MAS (auctions, rules, LKH-3) | 3–48 | Sim | Agent messages; perfect | None | Central memetic algorithm; FIFO; real-world rule | MAS near central quality at a fraction of runtime; FIFO bad | Stochastic arrivals, failures | Central lacked collision avoidance |
| De Ryck, Versteyhe, Debrouwere 2020, JMS ([Lirias](https://lirias.kuleuven.be/retrieve/08ecae3c-2264-4f2b-bdd1-fee307665ee1)) | FULL | Not retracted | Survey | — | — | — | — | — | — | Industry is "almost all" centralised; Table 1 qualitative | Quantitative comparisons | n/a |
| De Ryck et al. 2021, JMS ([Lirias](https://lirias.kuleuven.be/retrieve/614176)) | FULL (skimmed) | Not retracted | Decentral AGV allocation with battery constraints | SSI auction | 1–4 robots, ≤10 tasks | Sim | Auction messages | None | Industrial heuristic, optimal | Beats industrial benchmark in computation; scales linearly | Dynamic load, failures | Small instances only |
| Pavone, Frazzoli, Bullo 2011, IEEE TAC ([DOI](https://doi.org/10.1109/tac.2010.2092850)) FOUNDATIONAL | ABS | Not retracted | m-DTRP, stochastic arrivals | Adaptive distributed partitioning policies | m vehicles | Analytical | Distributed | n/a | Centralised assignment | Partitioning policies optimal in heavy load | Warehouse constraints | n/a |
| Fragapane et al. 2021, EJOR ([DOI](https://doi.org/10.1016/j.ejor.2021.01.019)) | ABS | Not retracted | AMR planning/control survey | — | — | — | — | — | — | Decentralisation "allows the system to react dynamically" | — | n/a |
| Le-Anh & De Koster 2005, IJPR ([DOI](https://doi.org/10.1080/00207540412331320481)) FOUNDATIONAL | ABS | Not retracted | Online dispatching rules | Single/multi-attribute rules + reassignment | not seen | Sim (real-life case design) | Central | None | Literature rules | Reassignment significantly reduces average wait | — | — |
| Zhen et al. 2023, Transportation Science ([PDF](https://ira.lib.polyu.edu.hk/bitstream/10397/106816/1/Zhen_How_Deploy_Robotic.pdf)) | FULL (skimmed) | Not retracted | RMFS deployment | Optimisation | — | Case data (Cainiao-network warehouse) | Central | — | — | Double 11 context: 2.32 billion orders (press figure) | Peak profile | — |
| Allgor, Cezik, Chen 2023, IJAA (DOI 10.1287/inte.2022.1143) | SNIP | Not retracted | Amazon robotic picking | Pod/unit selection algorithm | Fleet-wide | Real deployment | — | — | Previous algorithm | −62% drive distance/unit; −31% drives (REAL) | Spikes | — |
| Xin et al. 2024, C&IE ([PDF](https://ieyjzhou.github.io/files/2024CIEwarehouseAGV.pdf)) | FULL (skimmed) | Not retracted | Dynamic unbalanced AGV task allocation | Rolling-horizon ALNS + Kuhn–Munkres | small (e.g. 2–5) | Sim | Central | None | Metaheuristics | (numbers not extracted) | Failures | Central only |
| Schaefer et al. 2021, ICAART ([DOI](https://doi.org/10.5220/0010261009070915)) | ABS | Not retracted | Time-varying fleet routing | LP congestion-free routing | not stated | Sim | Central | None | Steady-state flows | +42% traffic congestion-free | Failures | — |
| Merschformann et al. 2019, ORP ([DOI](https://doi.org/10.1016/j.orp.2019.100128)) | ABS | **Erratum registered** (10.1016/j.orp.2020.100169); not retracted | RMFS decision rules | Rule combinations | varied | Sim | Central | None | Each other | Pick-order assignment rules dominate throughput | Spikes | — |

Not opened (SNIP or title only): Duan et al. 2021 C&IE (time-varying RMFS arrivals); Hu et al. 2020 C&IE (DRL mixed rule); Malus et al. 2020 CIRP Annals (multi-agent RL AMR dispatching); De Ryck et al. 2022 JMS; Basile et al. 2019 Control Eng. Practice (auction-based warehouse control; 10.1016/j.conengprac.2019.06.005); Erol et al. 2012; Boysen et al. 2019 and 2017; Egbelu & Tanchoco 1984; De Koster et al. 2004; Zhang et al. 2024 TR-E. All were checked in OpenAlex and are not retracted.

---

## Preprints — not used as evidence

**arXiv / SSRN preprints**
- Sun & Farooq, "A bi-level priority sorting framework for flexible AGV service scheduling in smart warehouses", arXiv 2604.15572 (April 2026; no published version found). [FULL, skimmed] — [arXiv](https://arxiv.org/pdf/2604.15572v1)
  - Proposes two multi-load AGV priority rules (DCSP, PDSP) and argues FCFS is suboptimal with dual priority levels.
  - Claims >50% reductions in order delay and system cost during peak periods, delay-cost reductions of 50–80% (up to 90% at large scale), and service level above 90% (SIM).
  - One of the few works that names "peak demand" explicitly.
- "SOAR: Real-time joint optimization of order allocation and robot scheduling in RMFS", arXiv 2605.03842. Reported to use 31 days of historical order data from a real Geekplus warehouse (21 train / 5 validation / 5 test days), with synthetic wave-release arrivals. Claims −7.5% makespan and −15.4% average order completion time at under 100 ms latency. [SNIP] — [arXiv](https://arxiv.org/pdf/2605.03842)
- arXiv 2605.08758: combinatorial optimisation + multi-agent RL for order/tote/robot assignment. Claims 8–12% fewer tote movements, and over 30% fewer versus rule-based methods. [SNIP] — [arXiv](https://arxiv.org/pdf/2605.08758v1.pdf)
- "Dynamic AGV task allocation in intelligent warehouses", arXiv 2312.16026. Synthetic arrivals varying by decision epoch (SD of 1 order per epoch). [SNIP] — [arXiv](https://arxiv.org/pdf/2312.16026)
- Krnjaic et al., "Scalable multi-agent RL for warehouse logistics with robotic and human co-workers", arXiv 2212.11498. Publication status not checked. [SNIP] — [arXiv](https://arxiv.org/html/2212.11498v3)
- "Deep RL for dynamic order picking in warehouse operations", arXiv 2408.01656. Claims about 98% order fulfilment vs 82% for benchmarks at a high arrival rate (single picker). [SNIP] — [arXiv](https://arxiv.org/pdf/2408.01656.pdf)
- WareRover simulator, arXiv 2602.13999 (joint order scheduling + MAPF with dynamic order streams and non-nominal recovery). Potentially useful tooling. [SNIP] — [arXiv](https://arxiv.org/pdf/2602.13999)
- Karma mechanisms for decentralised MAPF, arXiv 2604.07970. Reports token passing "consistently completes the fewest tasks" on 5×5 to 15×15 grids. [SNIP] — [arXiv](https://arxiv.org/pdf/2604.07970)
- Lodigiani et al., k-TP/p-TP robust MAPD with delays, arXiv 2303.17422. Publication status not checked. [SNIP] — [arXiv](https://arxiv.org/abs/2303.17422v1)
- "Task allocation in mobile robot fleets: a review", arXiv 2501.08726 (finding aid only). [SNIP] — [arXiv](https://arxiv.org/pdf/2501.08726)
- Buckman, How & Choi, "Partial replanning for decentralized dynamic task allocation" (CBBA-PR; multi-UAV), author PDF aiaa2019.pdf / arXiv 1806.04836. Venue not verified on the publisher site. [FULL, skimmed] — [author PDF](https://people.csail.mit.edu/nbuckman/pdfs/aiaa2019.pdf)
  - CBBA needs a full re-solve, "O(nt D) rounds of communication, even for a single new task", or else a no-reset quick consensus. Partial reset trades convergence rounds against solution quality (SIM).
  - It notes that periodic central replanning "rel[ies] on a centralized memory or global situational awareness".
- SSRN preprints, titles only; potentially relevant to the follow-on:
  - Feng, Sun & Shen 2025, "Online joint order assignment and task allocation in RMFS under travel time uncertainty" (10.2139/ssrn.5388232)
  - Luo, Zheng, Qi & Fang 2026, "Predicting order-processing demand and per-order AGV delivery time … at robotic fulfillment centers" (10.2139/ssrn.7536148)
  - Ikram 2026, "Disruption-aware reserve-constrained dispatching for battery-electric AGV fleets: a matched discrete-event simulation study" (10.2139/ssrn.7428466)

**Theses and working papers (not peer-reviewed)**
- Lamballais Tessensohn, T. (2019), PhD thesis "Optimizing the Performance of Robotic Mobile Fulfillment Systems", Erasmus University, chapter 4 "Resource Reallocation". This is an earlier version of the EJOR 2022 paper; parameters may differ from the published version. [FULL] — [RePub PDF](https://repub.eur.nl/pub/116477/EPS2019411LIS9789058925381.pdf)
  - **Arrival model:** two-phase MMPP, Poisson within each phase. The authors cite Wulfraat (2012), an industry source, for a demand graph that "a MMPP distribution with two phases seems to fit".
  - **Small experiment:** scenario 1 has a 3 h high phase and a 12 h low phase, with "4 times as many orders" in the high phase. Scenario 2 is "skewed to 1:7" to represent an evening peak of 3 h in 24 h. Scenario 3 is weekly (36 h high vs 132 h low).
  - **Large experiment:** 10 MMPP scenarios (3 h high vs 3–21 h low; weekly 36/132, 48/120 and 60/107 h).
  - **Rates and fleet:** average rates 360–612 orders/h depending on layout; 4–8 workstations; 16–64 robots (ASSUMP).
  - **Real-retailer inputs:** parameters "estimated … from observations at an RMFS at a Dutch retailer" (q = 20%, robot speeds).
  - **Assumption:** "Robot congestion or gridlock does not occur".
  - **Results (SIM):** with 4 robots per workstation, costs are much higher, and cost-dependent policies cost "typically only a fraction" of fixed and demand-dependent policies. Example: scenario 7, small layout, best policy costs F* 34.78, DD* 96.49, SD* 11.28, CD* 9.47 €/s.
  - **Caveat:** the printed column "λh:λl" in Table 4.6.6 holds values (1:1 … 1:7, 3:11) that equal the duration ratio νh⁻¹:νl⁻¹. The text describes rate ratios. The table header is therefore ambiguous.
- Aziez, Côté & Coelho, "Fleet sizing of healthcare automated guided vehicles", CIRRELT-2021-18 working paper (a TR-E 2022 version is indexed but was not opened). [FULL, skimmed] — [CIRRELT PDF](https://www.cirrelt.ca/documentstravail/cirrelt-2021-18.pdf)
  - Real hospital dataset: 1,212 requests (3,367 tasks).
  - 40 real-size instances of 586–658 requests per day, with an "average degree of dynamism of 42%" (REAL data, SIM evaluation).
  - Routes are re-optimised on each request arrival.
- TU Delft thesis on hybrid vs hierarchical control of shuttle-based storage: reports up to 90% higher throughput for hybrid control at large scale/high density (search snippet only; not AGV). — [TU Delft repository](https://repository.tudelft.nl/file/File_532da8c7-93d8-4a85-925b-f97fcfd58a6a?preview=1)

---

## Search log

All searches on 2026-12-25. "Shown" = results displayed to us. "New rel." = new relevant papers added by that query; duplicates are not counted.

**Databases and tools reached:** Crossref REST API (`query.bibliographic`; intermittent HTTP 429); OpenAlex API (DOI lookup and `filter=cites:` worked; the *search* endpoint returned HTTP 429); a general web search engine (Claude WebSearch tool, 10 links per query); open repositories (KU Leuven Lirias, HAL, EUR RePub, PolyU IRA, IJCAI proceedings, informs-sim.org WSC archive, Univ. Verona, MIT CSAIL, SFU, Univ. Waterloo, CIRRELT, GitHub Pages author copy); arXiv.

**Could not reach:**
- Semantic Scholar API (HTTP 429 every attempt).
- OpenAlex search endpoint (HTTP 429).
- Google Scholar (no access from this environment).
- ScienceDirect full text and abstract pages (HTTP 403).
- EUR Pure pages (HTTP 403 or JS-only).
- core.ac.uk (HTTP 403).
- uhasselt document server (HTTP 503 / HTML).
- IEEE Xplore, ACM DL, SpringerLink, Taylor & Francis and INFORMS PubsOnline were not queried directly. Their records were reached only through Crossref/OpenAlex metadata or author copies.
- Scopus and Web of Science were not available.

| # | Engine | Exact query | Shown | New rel. |
|---|---|---|---|---|
| C1 | Crossref | dynamic policies resource reallocation robotic mobile fulfillment time-varying demand | 3 | 3 (Lamballais 2022; Duan 2021; Schaefer 2021) |
| C2 | OpenAlex search | dynamic policies resource reallocation robotic mobile fulfillment time-varying demand | 0 (HTTP 429) | 0 |
| C3 | Semantic Scholar search | lifelong multi-agent path finding online pickup delivery | 0 (HTTP 429) | 0 |
| C4 | Crossref | AGV dispatching dynamic order arrival | 0 (HTTP 429), rerun: 6 of 1,448,013 | 0 |
| C5 | Crossref | autonomous mobile robot task allocation dynamic orders warehouse | 8 of 2,216,904 | 0 |
| C6 | Crossref | robotic mobile fulfillment system time-varying demand | 8 of 6,246,784 | 0 (2 SSRN preprints logged) |
| C7 | Crossref | AGV dispatching rules peak demand simulation | 8 of 1,389,096 | 1 (Singh et al. WSC 2023) |
| C8 | Crossref | multi-agent pickup and delivery online lifelong | 8 of 3,719,663 | 1 (Ma et al. 2017) |
| C9 | Crossref | decentralized task allocation AGV auction | 8 of 417,810 | 0 |
| C10 | Crossref | order surge warehouse robots | 8 of 690,136 | 0 |
| C11 | Crossref | AGV real-time scheduling reinforcement learning dynamic tasks | 8 of 6,124,525 | 0 |
| W1 | Web search | AGV dispatching dynamic order arrival peak demand simulation | 10 | 1 (Zhang, Liu & Peng WSC 2023); preprints logged |
| W2 | Web search | robotic mobile fulfillment system time-varying order arrival rate peak | 10 | 0 (Lamballais thesis = non-evidence) |
| W3 | Web search | lifelong multi-agent pickup and delivery task frequency token passing centralized comparison | 10 | 1 (Contini & Farinelli 2021) |
| W4 | Web search | centralized versus decentralized AGV control comparison throughput simulation warehouse | 10 | 2 (De Ryck 2020 survey; Teck 2023) |
| S1 | Semantic Scholar batch | DOI batch (10 DOIs) | 0 (HTTP 429) | 0 |
| C12 | Crossref | AGV dispatching dynamic order arrival (rerun of C4) | 6 of 1,448,013 | 0 |
| C13 | Crossref | performance evaluation dynamic scheduling approaches vehicle-based internal transport | 6 of 13,602,387 | 1 (Le-Anh et al. 2010) |
| C14 | Crossref | on-line dispatching rules vehicle-based internal transport | 6 of 8,875,317 | 1 (Le-Anh & De Koster 2005) |
| C15 | Crossref | planning and control of autonomous mobile robots for intralogistics | 6 of 4,294,737 | 1 (Fragapane 2021) |
| C16 | Crossref | warehousing in the e-commerce era survey | 6 of 1,245,197 | 1 (Boysen 2019, not opened) |
| C17 | Crossref | robotized and automated warehouse systems review | 6 of 12,394,784 | 1 (Azadeh 2019) |
| W5 | Web search | Malus Kozjek Vrabič real-time order dispatching autonomous mobile robots multi-agent reinforcement learning results | 10 | 0 |
| W6 | Web search | decentralized auction AGV dynamic task arrival compared centralized warehouse simulation throughput | 10 | 3 (De Ryck 2021; De Ryck 2022; Xin 2024) |
| W7 | Web search | Contini Farinelli coordination approaches multi-item pickup and delivery logistic scenarios task arrival | 10 | 0 |
| W8 | Web search | e-commerce warehouse real order data hourly arrival pattern robots peak Double 11 | 10 | 1 (Zhen et al. 2023); SOAR preprint logged |
| C18 | Crossref | efficient multi-agent approach order picking robot scheduling robotic mobile fulfillment system Teck | 3 of 606,974 | 0 (venue lookup) |
| C19 | Crossref | measures of dynamism and urgency in logistics | 3 of 381,367 | 1 (Van Lon et al. 2016) |
| C20 | Crossref | auction-based approach control automated warehouses smart vehicles | 3 of 11,937,467 | 1 (Basile et al. 2019, not opened) |
| C21 | Crossref | adaptive and distributed algorithms vehicle routing stochastic dynamic environment | 3 of 3,978,925 | 1 (Pavone et al. 2011) |
| C22 | Crossref | characterization of automatic guided vehicle dispatching rules | 3 of 2,180,750 | 1 (Egbelu & Tanchoco 1984) |
| C23 | Crossref | decentral task allocation industrial AGV-systems routing constraints | 3 of 6,143,746 | 0 (both De Ryck papers already found in W6) |
| W9 | Web search | "Performance evaluation for Robotic Mobile Fulfillment Systems with time-varying arrivals" abstract | 10 | 0 |
| W10 | Web search | "Real-time order dispatching for a fleet of autonomous mobile robots using multi-agent reinforcement learning" abstract | 10 | 0 (preprints logged) |
| W11 | Web search | "Deep reinforcement learning based AGVs real-time scheduling with mixed rule" makespan delay ratio results | 10 | 0 |
| W12 | Web search | AGV fleet dispatching rush orders burst arrivals non-homogeneous Poisson simulation intralogistics | 10 | 0 |
| O1 | OpenAlex cites | filter=cites:W3199522953 (Lamballais 2022) | 40 of 68 | 4 (Jiao 2022; Zhang 2024; Dudin 2024; Kim 2026; title level) |
| O2 | OpenAlex cites | filter=cites:W2581275122 (Van Lon & Holvoet 2017) | 21 of 21 | 1 (Kazakova & Sukthankar 2020, marginal) |
| W13 | Web search | "Robotic warehouse systems considering dynamic priority" Transportation Research Part E abstract | 10 | 0 (abstract retrieval) |
| W14 | Web search | Allgor Cezik Chen algorithm robotic picking Amazon fulfillment centers INFORMS Journal on Applied Analytics | 10 | 1 (Allgor et al. 2023) |
| W15 | Web search | consensus-based bundle algorithm dynamic task arrival warehouse robots replanning comparison centralized | 10 | 0 peer-reviewed (CBBA-PR, venue unverified → Preprints) |
| W16 | Web search | multi-agent pickup and delivery task release frequency throughput decentralized PIBT token passing evaluation | 10 | 1 (Okumura et al. 2019) |
| W17 | Web search | Malus Kozjek Vrabič CIRP Annals 2020 multi-agent reinforcement learning AMR order dispatching compared dispatching rules | 10 | 0 |
| W18 | Web search | time-varying demand AGV fleet sizing peak hours simulation dispatching manufacturing warehouse | 10 | 1 (Aziez et al., healthcare AGVs; working paper) |
| W19 | Web search | autonomous mobile robots order picking dynamic order arrival peak workload simulation decentralized control comparison | 10 | 1 (D'urso et al. 2023) |
| W20 | Web search | survey AGV scheduling dispatching dynamic environment review 2023 2024 online task arrival | 10 | **0** |
| W21 | Web search | nearest idle vehicle dispatching rule heavy load versus optimization AGV waiting time gap utilization | 10 | **0** (De Koster et al. 2004 already found via backward refs of Le-Anh 2010) |
| C24 | Crossref | Testing and classifying vehicle dispatching rules in three real-world settings | 0 (HTTP 429), resolved by DOI lookup | 0 |
| C25 | Crossref | fleet sizing and routing of healthcare automated guided vehicles synchronization dynamic demands | 0 (HTTP 429) | 0 |
| C26 | Crossref | distributed multi-robot equitable partitioning algorithm allocation warehouse picking | 3 of 2,922,795 | 0 (venue lookup for D'urso) |

**Retraction checks:** Crossref `/works/{doi}` `updated-by` plus OpenAlex `is_retracted` were run for all key DOIs listed in the paper-records table. None is retracted. The only notice found is an erratum on Merschformann et al. 2019 (10.1016/j.orp.2020.100169). For some DOIs the Crossref check returned HTTP 429; for those, the OpenAlex flag was used alone.

**Stop point:** The search strand was stopped after W20 and W21, two consecutive searches that added no new relevant paper. Backward chasing stopped at the reference lists of Le-Anh et al. 2010, Teck et al. 2023, Van Lon & Holvoet 2017 and PIBT. Forward chasing stopped at OpenAlex citing lists O1 and O2. Unscreened leads remain: the Duan et al. 2021 full text; Jiao 2022, Dudin 2024 and Kim 2026 (titles only); Hu et al. 2020 and Malus et al. 2020 full texts; the IEEE paper on time-variant RMFS queueing seen in W2 (ieeexplore document 7820133, not opened); Kim & Bae 2004.
