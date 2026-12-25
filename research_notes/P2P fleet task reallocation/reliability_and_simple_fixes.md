# AGV/AMR fleet reliability (vehicles, central controller, Wi-Fi) and simple fixes vs. peer-to-peer reallocation

Compiled 2026-12-25. Literature only. Evidence = peer-reviewed papers. Grey literature and preprints are in their own section at the end and are not used as evidence.

Labels used on every number:
- **[MEASURED]**: measured on real robots, real plants or field logs.
- **[SIM]**: simulation output.
- **[ASSUMED]**: an input value chosen by the authors, with no empirical source cited.
- **[INFERENCE]**: my own arithmetic on reported numbers. It is not a claim made by the source.

Access labels:
- **FULL TEXT**: I read the paper body.
- **ABSTRACT ONLY**: I read the abstract, via OpenAlex or a publisher/index page.
- **SNIPPET ONLY**: I saw only a search-engine snippet or summary. Not quoted as a firm number.

Retraction check: OpenAlex `is_retracted` flag, which draws on Retraction Watch data, checked on 2026-12-25 for every paper with a DOI that I could resolve. "Not retracted" means the flag was False. Papers without a resolvable DOI are marked "not checked".

Year window: the owner's rule puts 2021–2026 peer-reviewed papers first. Older papers are flagged **[FOUNDATIONAL, pre-2021]**.

---

## Q1. How often do AGVs/AMRs break down (MTBF, MTTR, availability)? Measured vs. assumed values

### Takeaway
We found no published peer-reviewed paper, available in full text, that reports measured MTBF/MTTR/availability for an industrial indoor AGV or AMR fleet. The only measured mobile-robot reliability figures in peer-reviewed venues are old (2004–2005) field studies of military and search-and-rescue ground robots:
- MTBF 6–20 h in one study, 24 h in another.
- Availability 54%.

These are not representative of factory AGVs. Simulation studies of AGV failures use author-chosen values that vary over orders of magnitude, with no empirical source cited. Examples: AGV MTBF of 3–9 min in one study; a failure rate of about 8 per year in another (snippet only).

### Cited Findings
**Measured (field) data: mobile ground robots, not industrial AGVs**
- [MEASURED] Field reliability of unmanned ground vehicles is "low, between 6 and 20 hours mean time between failures". Data come from 10 studies and 15 robot models in urban search-and-rescue and military field use. Example: the PANTHER study had 35 failures in 32 days. — [Carlson & Murphy 2005, IEEE T-RO, DOI 10.1109/TRO.2004.838027](https://doi.org/10.1109/TRO.2004.838027) (ABSTRACT ONLY; not retracted; **[FOUNDATIONAL, pre-2021]**)
- [MEASURED] The primary cause of failure varies between studies: one study had 50% of failures in effectors, another 54% in the control system. "Limited wireless communication range" and "insufficient bandwidth" are listed among the common causes. — [Carlson & Murphy 2005](https://doi.org/10.1109/TRO.2004.838027) (ABSTRACT ONLY)
- [MEASURED] 15 robots (3 manufacturers, 7 models) were tracked over 3 years:
  - MTBF across all robot types: 24 h.
  - Availability: 54%.
  - Control system: the most common failure source (32%).
  - The authors warn that time between failures, time to repair and downtime "vary widely", so "the means reported here are not reliable predictors for future failures."

  — [Carlson, Murphy & Nelson 2004, ICRA, DOI 10.1109/robot.2004.1302508](https://doi.org/10.1109/robot.2004.1302508) (ABSTRACT ONLY; not retracted; **[FOUNDATIONAL, pre-2021]**)

**Industrial AGV papers that use real data but whose numbers I could not read**
- A methodology for diagnosing failures of the AGV navigation system in a multi-AGV fleet. The paper "presents the real AGV data acquisition and processing architecture actually deployed on the factory shop floor" and results "from the experimental study in a real industrial environment". No failure counts or rates were visible to me. — [Bertoli, Battilani & Fantuzzi 2024, IFAC-PapersOnLine, DOI 10.1016/j.ifacol.2024.07.225](https://doi.org/10.1016/j.ifacol.2024.07.225) (ABSTRACT ONLY: ScienceDirect returned 403; not retracted)
- Hospital AMR/AGV field deployments report no failure statistics:
  - The Tartu University Hospital field test (RMF/FreeFleet with a central server; 1 robot in the hospital, 2 in a test environment) reports no numbers on failures, downtime, interventions or network drops. — [Valner et al. 2022, Front. Robot. AI, DOI 10.3389/frobt.2022.922835](https://doi.org/10.3389/frobt.2022.922835) (FULL TEXT; not retracted)
  - The APMS 2020 hospital AMR chapter contains no availability or breakdown numbers (I searched the full text for the terms). — [Fragapane et al. 2020, APMS, DOI 10.1007/978-3-030-57993-7_76](https://doi.org/10.1007/978-3-030-57993-7_76) (FULL TEXT, accepted manuscript; not retracted check: not run)

**Reliability models of AGVs (structure only; input data not visible)**
- FMECA, then fault tree analysis, then a Petri-net mission-reliability model, applied to "a typical AGV transport system". The component failure-rate inputs were not visible to me. — [Yan, Jackson & Dunnett 2017, Int J Adv Manuf Technol, DOI 10.1007/s00170-017-0175-7](https://doi.org/10.1007/s00170-017-0175-7) (ABSTRACT ONLY: Springer 503 and repository 403; not retracted; **[FOUNDATIONAL, pre-2021]**)
- A multi-AGV coloured Petri net with 3 AGVs. Failed AGVs are towed to a maintenance site. "the location of maintenance sites and maintenance strategies do have significant influence on the performance", and corrective maintenance is effective for long-term reliability. [SIM] — [Yan, Dunnett & Jackson 2018, RESS, DOI 10.1016/j.ress.2018.06.003](https://doi.org/10.1016/j.ress.2018.06.003) (ABSTRACT ONLY; not retracted; **[FOUNDATIONAL, pre-2021]**)
- A Monte Carlo availability model of a multi-AGV system, with a sensitivity analysis of maintenance and operating parameters against the availability ratio. The parameter values were not visible. [SIM] — [Jodejko-Pietruczuk & Werbińska-Wojciechowska 2021, ICECCME, DOI 10.1109/iceccme52200.2021.9590979](https://doi.org/10.1109/iceccme52200.2021.9590979) (ABSTRACT ONLY; not retracted)
- Maintenance modelling of a complex multi-AGV system. A search-engine snippet says a Loughborough multi-AGV maintenance paper takes the failure rate "to be 8 per year" with a Weibull failure probability. I could not open the paper, and the snippet did not name it. [ASSUMED?, unverified] — [Yan, Dunnett & Jackson 2019, RAMS, DOI 10.1109/rams.2019.8769020](https://doi.org/10.1109/rams.2019.8769020) (ABSTRACT ONLY; the "8 per year" figure is SNIPPET ONLY; not retracted)

**Values assumed in simulation studies (with their cited source, if any)**
- [ASSUMED] Centralized vs. heterarchical control in Plant Simulation:
  - AGV failures: MTBF = 3 min / MTTR = 1 min, and MTBF = 9 min / MTTR = 1 min.
  - Assembly-station failures: MTBF 20 / MTTR 60 min, and 10 / 10 min.
  - No source is cited for any of these values.

  — [Boccella et al. 2020, Applied Sciences, DOI 10.3390/app10030755](https://doi.org/10.3390/app10030755) (FULL TEXT; not retracted; **[FOUNDATIONAL, pre-2021]**)
- [ASSUMED] 4 AGVs with 4 "predetermined" failure events: repair times of 600 s, infinite (an overhaul that removes the AGV for the day), 1,800 s and 3,600 s, at times 3,000–7,800 s. There is no failure rate or distribution, and no source. — [Fan & Jiang 2023, J. Marine Sci. Appl., DOI 10.1007/s11804-023-00357-3](https://doi.org/10.1007/s11804-023-00357-3) (FULL TEXT, HTML; not retracted)
- [ASSUMED] A discrete-event study varies machine MTBF from 30 to 150 min with a fixed 10 min MTTR. AGV failures are explicitly not modelled. Fleets of 3–15 AGVs; with 3 AGVs, machine utilisation can fall below 60%. — [SciTePress 2026, "Control-Oriented Analysis of Machine Reliability and AGV Dispatching"](https://www.scitepress.org/Papers/2026/153084/153084.pdf) (SNIPPET ONLY; authors and venue not verified)
- A multi-AGV scheduling problem with sudden failure (MASP-SF): a MILP plus two rescheduling strategies. The failure distribution was not visible. — [Expert Systems with Applications 2024, via AMiner](https://www.aminer.org/pub/65e6c0e613fb2c6cf621eafb/effective-metaheuristic-and-rescheduling-strategies-for-the-multi-agv-scheduling-problem-with) (SNIPPET ONLY; DOI not seen)
- Context: Fan & Jiang summarise that "Current research on AGV failures is mainly focused on equipment online maintenance, reliability evaluation, and backup vehicle configuration". They cite Yan et al. 2022; Yan et al. 2017; Fazlollahtabar et al. 2015 (RESS 135:34–44); Witczak et al. 2020 (J Manuf Syst 55:56–68); and Majdzik et al. 2022 (IJCIM 35(4–5):409–426). — [Fan & Jiang 2023](https://doi.org/10.1007/s11804-023-00357-3) (FULL TEXT)

**Reviews that confirm the evidence gap**
- Only 5% of the 108 AMR planning-and-control articles reviewed address "robustness and resilience". "Only a few studies have evaluated the ability of AMRs to respond to reliability issues". The examples given are Yan et al. 2017 and 2018. — [Fragapane et al. 2021, EJOR 294(2):405–426, DOI 10.1016/j.ejor.2021.01.019](https://doi.org/10.1016/j.ejor.2021.01.019) (FULL TEXT via open-access repository copy; not retracted)
- An open-access PRISMA review of 153 publications on AGV risk finds a gap in "methods of risk identification and assessment that take into account the specificity of AGV operation". — [Tubis & Poturaj 2022, Energies, DOI 10.3390/en15238910](https://doi.org/10.3390/en15238910) (ABSTRACT ONLY; not retracted)

### Key paper records (Q1)
| Paper | Problem / method | Fleet | Sim or real | Failures | Main numbers | Leaves open | Access |
|---|---|---|---|---|---|---|---|
| Carlson & Murphy 2005 T-RO | Meta-study of UGV field failures; failure taxonomy | 15 models, 10 studies | Real (field) | Physical and human failures | MTBF 6–20 h [MEASURED]; 35 failures in 32 days (PANTHER) | Outdoor military/USAR robots, not AGVs; pre-2015 | ABSTRACT ONLY |
| Carlson, Murphy & Nelson 2004 ICRA | Follow-up failure statistics | 15 robots, 3 years | Real | Physical and human failures | MTBF 24 h; availability 54%; control system 32% of failures [MEASURED] | Means are "not reliable predictors"; not AGVs | ABSTRACT ONLY |
| Yan, Dunnett & Jackson 2018 RESS | CPN model of maintenance strategy and site location | 3 AGVs | Sim | AGV failures, corrective and preventive maintenance | Qualitative in abstract | Input failure data not visible; no controller or comms failures | ABSTRACT ONLY |
| Boccella et al. 2020 Appl. Sci. | Centralized vs heterarchical control (see Q3) | EHB: 2 vehicles; AGV count not stated | Sim plus Lego physical validation | Station and AGV failures | AGV MTBF 3 and 9 min, MTTR 1 min [ASSUMED] | No source for parameters | FULL TEXT |
| Fan & Jiang 2023 JMSA | Rescheduling after AGV faults plus charging | 4 AGVs, 1,500 tasks | Sim | 4 scripted failures | Repairs 600 s to infinite [ASSUMED]; total distance 599 m vs 614 m baseline [SIM] | No failure rate; the paper claims shorter distance for all AGVs, but its own table shows AGV1 longer (217 vs 152 m) | FULL TEXT |

### Inferences
- [INFERENCE] The follow-on study cannot cite a measured MTBF/MTTR for modern indoor AGVs from peer-reviewed open literature. The honest options are:
  - treat vehicle MTBF/MTTR as a swept scenario parameter;
  - quote the 6–24 h MTBF / 54% availability field-robot figures only as an old lower bound from a very different domain, flagged as such;
  - quote vendor or standard figures only as grey literature.
- [INFERENCE] The simulation literature uses wildly different AGV failure inputs (MTBF of minutes in Boccella 2020 vs about 8 per year in the Yan snippet) with no empirical anchor. Any comparison of results across these papers is therefore not meaningful.

### Gaps
- We found no published paper that reports measured MTBF, MTTR or availability for an industrial indoor AGV or AMR fleet in a form I could read. Bertoli et al. 2024 may contain real factory fault data but was behind a 403.
- I could not open the full texts of Yan et al. 2017, 2018, 2019 and 2022, or the Loughborough PhD thesis, because of 403/503 errors from Springer, ScienceDirect, Loughborough, Nottingham and CORE. Their failure-rate inputs, and whether those inputs came from a manufacturer or were assumed, remain unverified.
- Fazlollahtabar & Saidi-Mehrabad's AGV reliability models (e.g., RESS 2015, 135:34–44, cited by Fan & Jiang) were not opened.

---

## Q2. Measured outages of fleet controllers/servers and of Wi-Fi links for AGVs/AMRs (frequency, duration)

### Takeaway
- **Wi-Fi link failures: one strong measured dataset exists.** At a US car factory, over more than 108 days with more than 80 AGVs and more than 40 APs, there were 1,164 disconnections longer than 3 s, totalling 5,489 s. Disconnections occur at least once per day. About 27% of all disconnections, and up to 81% of those longer than 6 s, are tied to Wi-Fi roaming failures.
- A second plant study (Miele, 5 AGVs) shows that Wi-Fi 6 application-layer loss reaches up to 0.3% at high load, with RTT outliers above 100 ms. The deployed central controller stops each AGV after 1 s without a heartbeat.
- **Central controller/server outages: we found no published paper that measures the frequency or duration of outages of an AGV/AMR fleet-management server (master control).**

### Cited Findings
**Wi-Fi link failures: measured in real plants**
- [MEASURED] Hyundai-provided logs from "a real car manufacturing factory in United States for over 108 days from December 2024 to March 2025, involving more than 40 APs and 80 AGVs in operation". Only disconnections longer than 3 s were counted, because these "noticeably disrupt factory operations". Results:
  - Disconnection count: 1,164.
  - Total disconnection time: 5,489 s.
  - Disconnection ratio: 0.00082% of 336,292,330 timesteps.

  — [Bang, Shin & Paek 2025, IEEE ICTC, DOI 10.1109/ICTC66702.2025.11387901](https://doi.org/10.1109/ICTC66702.2025.11387901) ([PDF](https://nsl.cau.ac.kr/papers/ictc/ictc2025-bang-wifi-anomaly.pdf)) (FULL TEXT; not retracted)
- [MEASURED] "disconnections occur at least once per day and constitute a significant source of productivity loss". — [Bang et al. 2025](https://doi.org/10.1109/ICTC66702.2025.11387901) (FULL TEXT)
- [MEASURED] "approximately 27% of all disconnections and up to 81% of severe disconnection cases exceeding 6 seconds are tightly coupled to Wi-Fi roaming failures". Round-trip latency between AGV and AP is mostly under 20 ms, with instances above 100 ms. Latency becomes highly unstable just before and after each disconnection. — [Bang et al. 2025](https://doi.org/10.1109/ICTC66702.2025.11387901) (FULL TEXT)
- Communication model in that plant: AGVs "must maintain continuous communication with a central controller over the wireless network to receive control commands … If an AGV experiences high latency or, worse, loses connectivity, its operation may halt." — [Bang et al. 2025](https://doi.org/10.1109/ICTC66702.2025.11387901) (FULL TEXT)
- [MEASURED] The same group, using "large-scale data collected from AGVs and access points (APs) in real-world automobile factory", states that "frequent roaming often cause unexpected disconnections". Their LSTM detects more than 80% of roaming events in advance. — [Kwon, Shin & Paek 2026, IEEE ICOIN, DOI 10.1109/icoin68469.2026.11480529](https://doi.org/10.1109/icoin68469.2026.11480529) (ABSTRACT ONLY; not retracted)
- [MEASURED] A Miele washing-machine plant with a fleet of 5 AGVs. A "centralized path planning entity … sends waypoints to the AGVs". "If either a waypoint confirmation is missing before the AGVs reaches the previous waypoint, or a heartbeat is not received back within one second, the AGV will stop." — [Arendt et al. 2025, IEEE WFCS, authors' version](https://comnets.etit.tu-dortmund.de/storages/cni-etit/r/Research/Publications/2025/Arendt_2025_WFCS/Arendt_WFCS2025_AuthorsVersion.pdf) (FULL TEXT; DOI not found; retraction not checked)
- [MEASURED] Arendt et al. 2025, Wi-Fi 6 vs private 5G, 5-min experiments:
  - Application-layer ping loss on Wi-Fi rose "up to 0.3 %" with increasing network load. The figure shows 0% at 20% load, 0.002% at 50% load and 0.3% at 90% load. 5G had 0% at all loads.
  - At 20% load, Wi-Fi mean RTT was below 5 ms and 5G around 10 ms. Wi-Fi nevertheless "has outliers above 100 ms already in low load scenarios", and at high load its mean RTT rose above 100 ms. 5G stayed below 50 ms even at 90% load.
  - The headline claim is "75 % higher reliability" for 5G in the AGV application.

  — [Arendt et al. 2025](https://comnets.etit.tu-dortmund.de/storages/cni-etit/r/Research/Publications/2025/Arendt_2025_WFCS/Arendt_WFCS2025_AuthorsVersion.pdf) (FULL TEXT)
- [MEASURED, testbed] An architecture for AGV wireless communication that works with infrastructure, ad hoc, or mixed mesh. It was built from "real requirements from an automated guided vehicle producer". Testbed experiments examine roaming and mobility, and "mesh capabilities will enable coverage problem detection and overcoming". A snippet reports a largest continuous outage of 0.63 s and a total outage of about 1.7 s over 3 AP disconnections; this was not verified in the full text. — [Haxhibeqiri et al. 2018, Mobile Information Systems, DOI 10.1155/2018/3918302](https://doi.org/10.1155/2018/3918302) (ABSTRACT ONLY; outage numbers SNIPPET ONLY; not retracted; **[FOUNDATIONAL, pre-2021]**)
- [MEASURED, lab devices] Seamless redundancy for Wi-Fi: each packet is sent on two channels at once. Measured link-quality indices "did not differ more than 10%" from the theoretical prediction for independent channels, which "grants for redundant solutions tangible advantages over conventional Wi-Fi networks". — [Cena, Scanzio & Valenzano 2017, IEEE TII 13(2):856–865, DOI 10.1109/TII.2016.2641469](https://doi.org/10.1109/TII.2016.2641469) (ABSTRACT ONLY; not retracted; **[FOUNDATIONAL, pre-2021]**)
- [MEASURED] A mobile-robot test platform measuring Wi-Fi vs 5G. Wi-Fi average latency 7.36 ms vs 15.8 ms for 5G, but Wi-Fi "exhibited packet loss during roaming transitions". — [MDPI J. Sens. Actuator Netw. 2025, DOI 10.3390/jsan14060110](https://doi.org/10.3390/jsan14060110) (SNIPPET ONLY; authors not verified)
- [MEASURED] For field ground robots, "limited wireless communication range" is a common failure cause. — [Carlson & Murphy 2005](https://doi.org/10.1109/TRO.2004.838027) (ABSTRACT ONLY; **[FOUNDATIONAL]**)

**Fleet controller / server outages**
- We found no published paper that reports the measured frequency or duration of outages of an AGV/AMR fleet-management server, master control or fleet manager. Nor did we find one that reports such data for the central PLC/SCADA server of an AGV system. Insufficient literature data found on this topic.
- Qualitative statements only. "the central unit acts as a single point of failure which restricts robustness of the system". Current AGV systems "almost all operate under a form of centralized control: one central controller controls the whole fleet". — [De Ryck, Versteyhe & Debrouwere 2020, J Manuf Syst 54:152–173, DOI 10.1016/j.jmsy.2019.12.002](https://doi.org/10.1016/j.jmsy.2019.12.002) (FULL TEXT of accepted manuscript; not retracted; DOI as indexed by OpenAlex)
- Qualitative only: "if the central node fails or loses connectivity, the entire mission could be jeopardized". This was not tested. — [Song et al. 2025, Drones 9(8):530, DOI 10.3390/drones9080530](https://doi.org/10.3390/drones9080530) (FULL TEXT, first 100k characters; retraction not checked)

### Key paper records (Q2)
| Paper | Problem / method | Fleet | Real/sim | Comms model | Failures | Main numbers | Leaves open | Access |
|---|---|---|---|---|---|---|---|---|
| Bang, Shin & Paek 2025 ICTC | Classify and detect AGV Wi-Fi disconnections (XGBoost vs MTAD-GAT) | >80 AGVs, >40 APs | Real logs, 108+ days | Wi-Fi to a central controller | Link disconnections >3 s | 1,164 events, 5,489 s; ≥1 per day; 27% / 81% (>6 s) roaming-linked [MEASURED]. Detection F1: roaming labels 0.92 (XGBoost) vs 0.86 (DL); latency labels 0.77 (DL) vs 0.63 | No duration distribution; no count of tasks lost; no fleet-wide outages | FULL TEXT |
| Arendt et al. 2025 WFCS | Distributed monitoring (STING) of 5G vs Wi-Fi 6 in a live plant | 5 AGVs | Real plant | Central path planner, waypoint acks, 1 s heartbeat → stop | Load-induced latency and loss | Wi-Fi app loss ≤0.3%; outliers >100 ms; 5G <50 ms [MEASURED] | Short (5 min) experiments; no outage counts or durations over days | FULL TEXT |
| Haxhibeqiri et al. 2018 MIS | Infrastructure / ad hoc / mesh fallback architecture | Testbed nodes | Testbed | Wi-Fi infrastructure plus mesh | Roaming, coverage holes | 0.63 s max outage (snippet) | Not a factory; snippet numbers | ABSTRACT ONLY |
| Cena et al. 2017 TII | Duplicate transmission over 2 Wi-Fi channels | Devices | Real devices | Redundant Wi-Fi | Frame loss and latency | Within 10% of independence theory | Not mobile AGVs | ABSTRACT ONLY |

### Inferences
- [INFERENCE] From Bang et al. 2025, for an empirically grounded Wi-Fi link-failure model:
  - Mean duration of a counted disconnection (>3 s) ≈ 5,489 / 1,164 ≈ **4.7 s**.
  - Fleet-wide rate ≈ 1,164 / 108 ≈ **10.8 events per day**.
  - Per-AGV rate ≈ **0.13 events per AGV-day**, i.e. roughly one disconnection longer than 3 s per AGV every 7–8 days. With ">80 AGVs" and ">108 days", this is an upper bound per AGV.
  - These are per-vehicle link drops, not whole-site outages.
- [INFERENCE] Arendt's 1 s heartbeat rule means every such 3–6 s link drop stops a vehicle in a centrally controlled fleet of that design. The cost per event is therefore at least the stop-and-restart time, but neither paper measures the task or throughput loss.
- [INFERENCE] For "central controller down" or "whole Wi-Fi down" events, the follow-on study has no measured rate or duration to calibrate against. These must be scenario sweeps, for example outage durations from seconds to hours, labelled as assumptions.

### Gaps
- We found no published paper that measures the frequency or duration of fleet-manager or master-control server outages in AGV/AMR systems.
- We found no published paper that measures site-wide Wi-Fi outages (all APs or WLAN-controller failure) in AGV plants, or reports the work (tasks, throughput) lost per outage.
- Bang et al. do not give a duration distribution, a per-AGV breakdown, or the number of production stops. The ICOIN 2026 follow-up (Kwon et al.) may contain more statistics, but only its abstract was accessible.
- A figure of "1,131 disconnections of ≥3 s in 3.5 months; 85.84% began with a roam attempt" appeared only in a search-engine summary. The vendor page it was attributed to (valtoris.com) does not contain it. It conflicts with Bang et al. (1,164 events; 27% / 81% roaming-linked). It is not used as evidence. It may come from Kwon et al. 2026, but this is unverified.

---

## Q3. Has anyone compared decentralised/P2P reallocation with simple fixes (backup controller, offline task queue, better Wi-Fi, one spare robot)? Fleet sizing with spares; controller redundancy for AGV systems

### Takeaway
We found no published paper that compares decentralised or peer-to-peer task reallocation against any of these four simple fixes when the central controller or its Wi-Fi link fails:
- a hot-standby or redundant central controller;
- robots finishing a preloaded onboard task queue while offline;
- improved Wi-Fi coverage or redundancy;
- one spare robot.

The closest peer-reviewed comparison has a serious limitation. It compares centralized vs heterarchical control under station and AGV failures, but the centralized baseline has fixed routing and no backup. That baseline blocks completely: 80–82 units were not produced, against 0 for heterarchical. Separately, one simulation study found that **backup AGVs plus periodic maintenance** can keep throughput high under vehicle failures (abstract only, no numbers seen). Two other "simple fixes" are evaluated only on their own, not against P2P reallocation:
- Redundant or mesh Wi-Fi, measured on lab devices and testbeds.
- The industry protocol VDA 5050, which already lets a vehicle finish its released "base" without a connection (grey literature).

### Cited Findings
**Central vs. decentralised under failures (peer-reviewed)**
- [SIM + physical validation] Centralized vs heterarchical control in Siemens Plant Simulation, validated with a Lego EV3 line (t-test p = 0.129).
  - Under assembly-station failures, centralized control blocked: 82 and 80 units were "not manufactured" in cases 5 and 6, against 0 for heterarchical.
  - Mean throughput times: case 5, 83.882 min (C) vs 85.932 min (H); case 6, 33.502 vs 37.333 min.
  - Abstract: "centralized control is the best solution only for deterministic and predictable scenarios … in case of failures, a more flexible control is preferable."

  — [Boccella et al. 2020, Applied Sciences, DOI 10.3390/app10030755](https://doi.org/10.3390/app10030755) (FULL TEXT; not retracted; **[FOUNDATIONAL, pre-2021]**)
  - **Fairness of the central baseline:** unfair. "Centralized" means stations and handling systems are predefined (products alternate between AS1 and AS2), with no re-planning, no backup controller, and no offline continuation. Controller and communication failures were **not** tested. AGV-failure results in Scenario 2 were "inconsistent", with only lower variance under heterarchical control.
- [SIM] Comparison of centralized (Hungarian) vs distributed (ε-auction, CBBA, auction 2-opt) multi-UAV task allocation:
  - Static teams of 5/15/40 agents with 10/50/200 tasks.
  - Robustness scenarios: temporary agent failures, message loss and partitions, plus task surges.
  - Results are reported qualitatively in the text: "The centralized Hungarian method remains robust provided that robots can communicate with the center, but network partitions remove isolated robots from the pool."
  - **Central-node failure was not tested.** Loss rates were not specified.

  — [Song et al. 2025, Drones, DOI 10.3390/drones9080530](https://doi.org/10.3390/drones9080530) (FULL TEXT, partial)
- [SIM] Under restricted communication range, both centralized and decentralized task-allocation algorithms degrade, and performance "deteriorates significantly as fewer robots submit bids". — [IEEE 2025, "Empirical Study on Multi-Robot Task Allocation Under Communication Range Restrictions"](https://ieeexplore.ieee.org/document/11181077/) (SNIPPET ONLY; authors and venue not verified)
- Decentralised sequential single-item auction task allocation for industrial AGVs with resource (charging) constraints. Benchmarked against a GA-based "industrial" centralized solver; per the abstract, it outperforms in computation time and resource management. **No controller or communication failure injection was seen.** — [De Ryck, Pissoort, Holvoet & Demeester 2021, J Manuf Syst, DOI 10.1016/j.jmsy.2021.03.008](https://doi.org/10.1016/j.jmsy.2021.03.008) (SNIPPET ONLY: OpenAlex abstract empty; not retracted)
- Review (qualitative):
  - "For small systems, decentralized approaches will be not as optimal as a centralized architecture but can guarantee more robustness and flexibility".
  - An auction with a rotating auctioneer "without a single point of failure can be created".
  - No numbers.

  — [De Ryck et al. 2020](https://doi.org/10.1016/j.jmsy.2019.12.002) (FULL TEXT, accepted manuscript)
- Review (conceptual, no data): decentralised control "allows further reduction of the recovery time after failure … Centralized control on the other hand requires a long time to evaluate the state of every single AMR after failure and to coordinate the entire fleet to recovery." — [Fragapane et al. 2021, EJOR](https://doi.org/10.1016/j.ejor.2021.01.019) (FULL TEXT)
- Market-based (TraderBots) coordination addresses communication failures, partial robot malfunction and robot death, with "graceful degradation in team performance". No centralized or backup baseline was seen in the abstract. — [Dias, Zinck, Zlot & Stentz 2004, ICRA, DOI 10.1109/robot.2004.1308785](https://doi.org/10.1109/robot.2004.1308785) (ABSTRACT ONLY; not retracted; **[FOUNDATIONAL, pre-2021]**)
- Localised failure containment instead of a fleet-wide stop. AGV fleets "rely on a system-wide emergency stop to handle local anomalies"; "dead zones" isolate the affected area so unaffected robots continue. The experimental evaluation characterises throughput trade-offs between full stop, basic dead-zone handling, and dead-zone handling with escaping (numbers not seen). — [Ogorelysheva, Howar & Chen 2026, EPTCS 457, DOI 10.4204/eptcs.457.12](https://doi.org/10.4204/eptcs.457.12) (ABSTRACT ONLY; not retracted)

**Simple fix: spare / backup vehicle**
- [SIM] Multi-load AGV coloured Petri net. "the failure of multi-load AGVs can significantly lower the performance", and high performance can be kept either by onsite corrective maintenance or by "a combination of periodic maintenance and backup AGV use". More AGVs raise total output but lower per-AGV efficiency because of traffic conflicts. **Vehicle failures only, not controller or Wi-Fi failures. No numbers were visible.** — [Yan, Dunnett & Jackson 2022, RESS 219:108264, DOI 10.1016/j.ress.2021.108264](https://doi.org/10.1016/j.ress.2021.108264) (ABSTRACT ONLY; not retracted)
- [SIM/optimisation] An integrated nonlinear model of AGV fleet sizing, assignment of AGVs to workshops, and preventive-maintenance cycles, minimising total cost. Solved with a GA vs LINGO on 15 test problems. — [Dehnavi-Arani & Hasani 2023, Soft Computing, DOI 10.1007/s00500-023-08838-x](https://doi.org/10.1007/s00500-023-08838-x) (ABSTRACT ONLY; not retracted)
- Older analytical fleet-sizing models; whether and how they include an availability or breakdown factor was not verified:
  - Egbelu 1987, "The use of non-simulation approaches in estimating vehicle requirements in an AGV based transport system", Material Flow 4:17–32.
  - Mahadevan & Narendran 1993, "Estimation of number of AGVs for an FMS: an analytical model", IJPR 31:1655–1670.
  - Both were seen only as reference-list entries ([search result](https://core.ac.uk/download/270056477.pdf)). (SNIPPET ONLY; **[FOUNDATIONAL, pre-2021]**)
- Queueing-based fleet sizing to keep part waiting time under a limit. — ["Estimation of Part Waiting Time and Fleet Sizing in AGV Systems", Springer journal article, 2005 (authors not verified)](https://link.springer.com/article/10.1007/s10696-005-1008-9) (SNIPPET ONLY; **[FOUNDATIONAL]**)

**Simple fix: robots keep working offline (preloaded queue)**
- In a real deployed fleet, the opposite policy applies: the AGV stops if the waypoint ack is missing or no heartbeat returns within 1 s. Local sensors handle only obstacle stops. — [Arendt et al. 2025](https://comnets.etit.tu-dortmund.de/storages/cni-etit/r/Research/Publications/2025/Arendt_2025_WFCS/Arendt_WFCS2025_AuthorsVersion.pdf) (FULL TEXT)
- We found no peer-reviewed paper that evaluates, for AGVs/AMRs, letting robots finish a short preloaded task queue during a controller or Wi-Fi outage and measures the work recovered. The industry protocol VDA 5050 specifies a related behaviour; see the grey-literature section.

**Simple fix: better Wi-Fi**
- Measured evidence that better wireless reduces link failures, evaluated alone:
  - Roaming failures cause about 27% of disconnections and 81% of those longer than 6 s ([Bang et al. 2025](https://doi.org/10.1109/ICTC66702.2025.11387901)). Fixing roaming would remove most severe events [INFERENCE].
  - Dual-channel seamless redundancy matches independence theory within 10% ([Cena et al. 2017](https://doi.org/10.1109/TII.2016.2641469)).
  - Mesh fallback overcomes coverage holes ([Haxhibeqiri et al. 2018](https://doi.org/10.1155/2018/3918302)).
  - Private 5G had 0% application loss vs ≤0.3% for Wi-Fi 6 ([Arendt et al. 2025](https://comnets.etit.tu-dortmund.de/storages/cni-etit/r/Research/Publications/2025/Arendt_2025_WFCS/Arendt_WFCS2025_AuthorsVersion.pdf)).
- None of these papers compares better wireless against decentralised task reallocation.

**Simple fix: redundant / hot-standby controller for AGV systems**
- We found no peer-reviewed paper that models or measures a redundant or hot-standby AGV fleet controller (or redundant PLC/server) and its effect on fleet throughput or availability. Hybrid "fall back to heterarchical mode" architectures exist in holonic manufacturing control. Examples: ADACOR (Leitão et al., Computers in Industry 2006; co-authors not verified), which "evolves to a new hierarchical control structure" after disturbance recovery ([repository record, snippet](https://rc.cplp.org/Record/rcaap_0ab6afcab22e51de76a17af760c40861/Description?print=1)); and a hybrid hierarchical/heterarchical scheduler ([paper hosted as "Heragu.pdf" in a course folder; authors not verified](https://www2.isye.gatech.edu/~spyros/courses/IE6202/Fall-2002/Heragu.pdf)). I saw no numeric failover results for either (SNIPPET ONLY; **[FOUNDATIONAL]**).

### Key paper records (Q3)
| Paper | Fleet | Sim/real | Comms model | Failures tested | Baselines | Main result | Central baseline fair? | Leaves open | Access |
|---|---|---|---|---|---|---|---|---|---|
| Boccella et al. 2020 | 2 EHB vehicles; AGV count not stated | Sim plus Lego | Bluetooth (Lego); not described for sim | Station failures; AGV failures (MTBF 3/9 min, MTTR 1 min, assumed) | Centralized static allocation vs heterarchical (first available) | Centralized blocked: 80–82 units lost vs 0 | **No**: static routing, no re-planning, no backup, no offline continuation; no controller or comms failure | Controller and Wi-Fi failures; fair central baseline | FULL TEXT |
| Song et al. 2025 | 5–40 agents | Sim (Python 2D) | Unreliable comms (rates unspecified) | Agent failures, message loss, partitions | Hungarian vs ε-auction, CBBA, 2-opt | Qualitative; Hungarian robust if the centre is reachable | **No**: central node assumed up; no backup | Central-node failure | FULL TEXT (partial) |
| Yan et al. 2022 | Multi-load AGV fleet (size not seen) | Sim (CPN) | n/a | AGV failures | Onsite corrective vs periodic plus backup AGVs | Backup AGVs plus periodic maintenance keep performance high | n/a (no controller) | Controller and comms failures; numbers | ABSTRACT ONLY |
| De Ryck et al. 2021 | Industrial AGV cases | Sim | Auctions | None seen | GA-based central solver | Better computation time and resource management | Not assessed for failures | Failure injection | SNIPPET ONLY |
| Ogorelysheva et al. 2026 | AGV fleet | Formal proofs plus experiments | n/a | Local anomaly → fleet-wide e-stop | Full e-stop vs dead zones | Throughput trade-offs characterised | n/a | Numbers; controller outages | ABSTRACT ONLY |
| Dias et al. 2004 | Robot team | Not seen | Market-based | Comms failure, partial malfunction, robot death | Not seen | Graceful degradation (qualitative) | Unknown | Old; no backup comparison | ABSTRACT ONLY |

### Inferences
- [INFERENCE] The gap the follow-on study targets is real in the literature I could reach. The few central-vs-decentral failure comparisons:
  - inject robot or machine failures, not controller or Wi-Fi failures;
  - use central baselines that cannot re-plan, have no backup and stop when offline.

  A fair study should include, at minimum, these baselines:
  1. a central controller with a hot standby (switchover delay as a parameter);
  2. central control plus an onboard preloaded queue of k tasks, the VDA 5050-like "base" behaviour;
  3. central control plus improved Wi-Fi, i.e. a lower roaming-failure rate calibrated on Bang et al.;
  4. central control plus one spare robot.
- [INFERENCE] Real deployed systems can be stricter than the "robots keep working offline" assumption: the 1 s heartbeat stop in Arendt et al. Yet the main industry interface standard (VDA 5050, grey) already defines finishing the released base. This makes "offline queue" a cheap, standard-compliant baseline that P2P reallocation must beat.
- [INFERENCE] The backup-AGV result in Yan et al. 2022 concerns vehicle failures. It says nothing about controller or Wi-Fi outages, where a spare robot is no help if it also cannot reach the controller.

### Gaps
- We found no published paper that compares P2P/decentralised reallocation against a hot-standby central controller.
- We found no published paper that compares P2P reallocation against an onboard offline task queue.
- We found no published paper that compares P2P reallocation against improved Wi-Fi coverage or redundancy.
- We found no published paper that compares P2P reallocation against adding one spare robot.
- We found no published paper that measures or models redundancy of AGV fleet controllers (or redundant PLCs or servers) applied to AGV systems.
- Full texts of Yan et al. 2022, De Ryck et al. 2021/2022, Dias et al. 2004 and Ogorelysheva et al. 2026 were not read, so any numbers they contain on backup vehicles or failure handling are missing here.
- Where I stopped this strand: after four consecutive searches added no relevant peer-reviewed comparison (log entries 39–42: edge-server failover; cloud outage stopping robots; k-out-of-n spare AGVs; intermittent communication with task queues). That exceeds the "two empty searches in a row" rule.

---

## Q4. Standards and guidelines that state AGV availability figures (non-peer-reviewed; recorded but not evidence)

### Takeaway
VDI 2710 Blatt 5 (AGV acceptance rules, 2013-12) contains an availability test and a proof-of-availability procedure, but I could see only its table of contents, not any numeric target. VDA 5050 defines what a vehicle does when it loses its connection, and contains no availability figures. Vendor and consultancy figures (95% availability, a 0.80 fleet efficiency factor, one hot spare per 6–8 vehicles) are rules of thumb without traceable empirical basis.

### Cited Findings
- **NON-PEER-REVIEWED.** VDI 2710 Blatt 5, "Acceptance specification for automated guided vehicles (AGVS)", issued 2013-12, 36 pages. It replaces VDI 4452:2004-11. Its table of contents lists:
  - section 3.2.6 "Verfügbarkeitstest" (availability test);
  - section 4.9 "Nachweis der Verfügbarkeit" (proof of availability);
  - Annex C, availability test protocol.

  No percentage target was visible. — [VDI 2710 Blatt 5 page](https://vdi.de/richtlinien/details/vdi-2710-blatt-5-acceptance-specification-for-automated-guided-vehicles-agvs); [DIN TOC](https://www.din.de/en/wdc-beuth:din21:195359902/toc-2074815/download) (TOC ONLY)
- **NON-PEER-REVIEWED.** VDI 2710 Blatt 6 (August 2023) covers the introduction and operation of AGV systems, including maintaining the accepted performance characteristics. — [VDI 2710 listing](https://www.vdi.de/mitgliedschaft/vdi-richtlinien/details/vdi-2710-blatt-2-agvs-check-list-planning-support-for-operators-und-manufacturers-of-automated-guided-vehicle-systems-agvs) (SNIPPET ONLY)
- **NON-PEER-REVIEWED.** VDA 5050 version 3.0.1. On connection loss the robot "keeps all the order information and fulfills the order up to the last released node". Released nodes and edges form the "base"; the robot "shall stop at the decision point if no further nodes and edges are added to the base". Fleet control "shall therefore assume that the base has already been executed". No timeouts appear in the portion I read (first 100k of 215k characters). — [VDA 5050 on GitHub](https://raw.githubusercontent.com/VDA5050/VDA5050/main/VDA5050_EN.md) (FULL TEXT, partial)
- **NON-PEER-REVIEWED (vendor/consultancy).**
  - Groover's textbook example availability of 95%, quoted by a calculator site — [safee.com](https://safee.com/tools/robot-fleet-size-calculator/) (SNIPPET ONLY).
  - A 0.80 "fleet efficiency factor" — [highbay.io](https://www.highbay.io/knowledge/automation-robotics/agv-fleet-management) (SNIPPET ONLY).
  - One hot spare per roughly 6–8 vehicles, and replacement lead times of 8–16 weeks — [robolist.ai](https://www.robolist.ai/industry-knowledge/agv/agv-tco-hardware-infrastructure-maintenance) (SNIPPET ONLY).
  - Add one spare at 75–85% utilisation — [neotel](https://global.neotel.tech/agv-fleet-sizing-calculator/) (SNIPPET ONLY).
- **NON-PEER-REVIEWED.** A single equipment breakdown in an automated terminal can shut part of the terminal for 15–30 min. — [Kalmar white paper](https://www.kalmarglobal.com/globalassets/services/kalmar-care/kalmar-maintenance-of-automated-terminals.pdf) (SNIPPET ONLY)

### Inferences
- [INFERENCE] Availability numbers circulating in AGV practice are acceptance-test targets or planning factors, not measured field reliability. They should be cited as such, if at all.

### Gaps
- The numeric availability target or computation in VDI 2710 Blatt 5 (and in related guidelines such as VDI 3581 or FEM rules) could not be read: paywalled, TOC only.

---

## Search log

All searches were run on 2026-12-25. "WebSearch" = the agent's general web search tool (US-based engine). "OpenAlex" = api.openalex.org. "Results shown" = links or records returned. "New relevant" = peer-reviewed papers relevant to this brief that were not already found; grey items are noted separately.

| # | Engine | Exact query | Results shown | New relevant (peer-reviewed) |
|---|---|---|---|---|
| 1 | WebSearch (extended) | AGV reliability MTBF MTTR field data case study | 9 | 1 (SciTePress 2026, snippet) + 1 preprint (arXiv 2612.16578) |
| 2 | WebSearch (extended) | automated guided vehicle breakdown fleet sizing availability | 9 | 1 ("Estimation of Part Waiting Time and Fleet Sizing in AGV Systems", 2005, snippet; authors not verified) + grey (CIRRELT, calculators) |
| 3 | WebSearch (extended) | AGV Wi-Fi roaming handover outage measurement factory | 9 | 1 (Bang et al. 2025) + 1 preprint (WifiRoam) + vendor blogs |
| 4 | WebSearch | Carlson Murphy how UGVs physically fail in the field MTBF | 10 | 2 (Carlson & Murphy 2005; Carlson et al. 2004) |
| 5 | WebSearch | AGV system reliability analysis Fazlollahtabar failure | 10 | 1 (Yan et al. 2017) |
| 6 | OpenAlex DOI lookups | 10.1109/TRO.2004.838027; 10.1109/ICTC66702.2025.11387901; 10.1016/j.ress.2021.108264; 10.1007/s00170-017-0175-7; 10.1016/j.jmsy.2021.03.008 | 5 records | 0 (verification and retraction check) |
| 7 | WebSearch (extended) | decentralized versus centralized AGV control robustness server failure comparison | 9 | 1 (De Ryck et al. 2020 review) |
| 8 | WebSearch (extended) | AGV fleet size vehicle breakdowns spare vehicles reliability model | 9 | 0 + grey (Robolist, Neotel, vendors) |
| 9 | WebSearch | VDI 2710 FTS Verfügbarkeit Berechnung AGV availability guideline | 10 | 0 + grey (VDI 2710 TOCs) |
| 10 | WebSearch | Yan Dunnett Jackson AGV reliability Petri net failure data multi-load | 10 | 2 (Yan et al. 2022; Yan et al. 2018) |
| 11 | WebSearch (extended) | multi-robot task allocation communication loss centralized vs auction warehouse robot failure experiment | 9 | 2 (Song et al. 2025 Drones; IEEE 11181077, snippet) + GitHub (grey) |
| 12 | WebSearch | De Ryck decentralized task allocation industrial AGV systems centralized comparison | 10 | 2 (De Ryck et al. 2021; 2022) |
| 13 | OpenAlex search | automated guided vehicle reliability availability failure data | **failed (HTTP 429)** | n/a |
| 14 | OpenAlex search | AGV fleet size breakdown | 20 of 697 | 0 (Yan 2018 already found) |
| 15 | OpenAlex search | automated guided vehicle failures fleet sizing spare | 20 of 3,171 | 1 (Ogorelysheva et al. 2026) |
| 16 | OpenAlex forward citations | works citing Yan et al. 2022 (W4200533746) | 32 of 32 | 2 (Tubis & Poturaj 2022; Fan & Jiang 2023) + 3 title-only (Ru et al. 2026 JCP; Jang et al. 2026 IJPR fleet sizing; Massahi et al. 2026 JQME) |
| 17 | OpenAlex forward citations | works citing Yan et al. 2018 (W2807331008) | 40 of 50 | 5 (Fragapane et al. 2021; Jodejko-Pietruczuk 2021; Bertoli et al. 2024; Dehnavi-Arani & Hasani 2023; Yan et al. 2019 RAMS) |
| 18 | OpenAlex forward citations | works citing Bang et al. 2025 (W7130597695) | 1 of 1 | 1 (Kwon et al. 2026) |
| 19 | OpenAlex DOI lookups | 10.1109/icoin68469.2026.11480529; 10.1109/iceccme52200.2021.9590979; 10.1016/j.ifacol.2024.07.225; 10.3390/en15238910; 10.1007/s00500-023-08838-x; 10.1007/s11804-023-00357-3; 10.4204/eptcs.457.12; 10.1109/rams.2019.8769020; 10.1016/j.ress.2018.06.003 | 9 records | 0 (abstracts and retraction check) |
| 20 | WebSearch (extended) | industrial wireless measurement factory Wi-Fi packet loss burst outage duration statistics peer-reviewed | 9 | 2 (Cena et al. 2017; Haxhibeqiri et al. 2018) |
| 21 | WebSearch | AGV fleet manager server redundancy hot standby failover | 18 | 0 + grey (Microsoft AGV reference architecture, snippet) |
| 22 | WebSearch (extended) | mobile robot long-term deployment failure statistics hospital warehouse field study interventions | 9 | 1 (Valner et al. 2022) |
| 23 | WebSearch | "seamless redundancy" industrial Wi-Fi experimental evaluation Cena Scanzio packet loss | 10 | 0 (venue confirmed; arXiv 2211.09165 follow-up not read) |
| 24 | WebSearch (extended) | hybrid control architecture switches to heterarchical mode when central scheduler fails manufacturing AGV experiment | 10 | 1 (Boccella et al. 2020) |
| 25 | WebSearch (extended) | AGV communication interruption continue mission onboard task buffer offline operation fleet manager unavailable | 10 | 0 + grey (VDA 5050 v2 and v3, vendor guides) |
| 26 | WebSearch (extended) | multi-robot warehouse central server failure decentralized task reallocation throughput simulation single point of failure | 9 | 0 (arXiv and GitHub only) |
| 27 | WebSearch | Leitão ADACOR holonic manufacturing control robustness disturbance centralized comparison results | 10 | 1 foundational (ADACOR 2006, snippet) |
| 28 | WebSearch | Fragapane hospital AGV St. Olav downtime breakdowns evaluation material handling | 10 | 1 checked (Fragapane et al. 2020 APMS: no reliability numbers) |
| 29 | WebSearch | automated container terminal AGV failure statistics downtime field data reliability | 10 | 0 + grey (Kalmar, Hyster) |
| 30 | WebSearch | multi-AGV scheduling vehicle breakdown rescheduling failure rate exponential MTTR assumed simulation 2023 | 10 | 1 (ESWA 2024 MASP-SF, snippet) |
| 31 | WebSearch | analytical AGV fleet size estimation "vehicle availability" breakdown factor Egbelu Mahadevan Narendran | 10 | 2 foundational (Egbelu 1987; Mahadevan & Narendran 1993; reference-list snippets) |
| 32 | WebSearch (extended) | 5G versus Wi-Fi AGV field trial measured latency reliability factory peer-reviewed handover interruption | 9 | 2 (Arendt et al. 2025; JSAN 2025, snippet) + grey (5G-PPP brochure) |
| 33 | WebSearch | AGV system dependability Markov model central control unit redundancy availability fault tree | 10 | 0 |
| 34 | WebSearch | Fragapane planning and control autonomous mobile robots intralogistics review decentralized robustness fleet size breakdown | 10 | 0 (full text located for Fragapane et al. 2021) |
| 35 | WebSearch | market-based multirobot coordination robustness communication failures robot death experiments Dias Zlot Stentz | 10 | 1 foundational (Dias et al. 2004) |
| 36 | WebSearch (extended) | fault-tolerant multi-robot task allocation coordinator failure replication leader election comparison decentralized | 9 | 1 snippet (Springer chapter "Multi-Robot Fast-Paced Coordination with Leader Election", DOI prefix 10.1007/978-3-030-27544-0_2; page returned 503) |
| 37 | OpenAlex searches | "multi-robot fast-paced coordination leader election"; "Towards Future Industrial Connectivity …"; "Robust multirobot coordination in dynamic environments" | 2 failed (HTTP 429); 3rd: 3 of 7,447 | 0 (verification) |
| 38 | WebSearch | VDI 2710 Blatt 5 Verfügbarkeitstest FTS Abnahme Verfügbarkeit Prozent VDI 3581 | 10 | 0 + grey (VDI 2710-5 metadata) |
| 39 | WebSearch (extended) | edge server failure AGV fleet failover MEC robot control outage experiment | 9 | 0 (arXiv, GitHub, MDPI Information 2026 synthetic-data study not read) |
| 40 | WebSearch | warehouse robots stopped cloud outage fleet management software failure incident | 16 | 0 + grey (AWS Dec 2021 news) |
| 41 | WebSearch | AGV fleet k-out-of-n availability spare vehicles optimal number standby reliability model | 10 | 0 (Eruguz et al. 2017 NRL k-out-of-n moving asset: tangential, snippet) |
| 42 | WebSearch (extended) | intermittent communication multi-robot task allocation robots continue assigned task queue during disconnection reallocation comparison | 9 | 0 (arXiv only) |
| 43 | WebSearch | Kwon Shin Paek "Proactive Roaming Prediction" AGV ICOIN 2026 | 10 | 0 (venue confirmed: ICOIN 2026, pp. 321–324) |
| 44 | WebSearch | Werbińska-Wojciechowska multi-AGV availability Monte Carlo failure rate repair time parameters | 10 | 0 |
| 45 | WebSearch | "Follow-up analysis of mobile robot failures" Carlson Murphy Nelson ICRA 2004 MTBF availability | 10 | 0 (verification) |
| 46 | OpenAlex DOI lookups | 10.1109/robot.2004.1308785; 10.3390/app10030755; 10.1016/j.ejor.2021.01.019; 10.1109/TII.2016.2641469; 10.3389/frobt.2022.922835; 10.1109/ROBOT.2004.1302508; 10.1155/2018/3918302; 10.1016/j.jmsy.2019.12.002 | 8 records | 0 (verification and retraction check) |
| 47 | WebSearch | De Ryck Versteyhe Debrouwere 2020 "Automated guided vehicle systems, state-of-the-art control algorithms and techniques" Journal of Manufacturing Systems doi | 10 | 0 (DOI verification) |
| 48 | WebSearch | Arendt Böcker Wietfeld WFCS 2025 private 5G Wi-Fi Miele AGV doi 10.1109/WFCS | 14 | 0 (venue confirmed; DOI not found) |
| 49 | WebSearch | "Flexible Wi-Fi Communication among Mobile Robots in Indoor Industrial Environments" journal | 10 | 0 (venue verification) |
| 50 | Crossref API | bibliographic queries for Carlson 2004, De Ryck 2020, Arendt 2025 | **failed (HTTP 429)** | n/a |

**Full-text fetch attempts:**
- Succeeded: Bang et al. 2025 (PDF); Arendt et al. 2025 (PDF); Boccella et al. 2020 (MDPI); Fan & Jiang 2023 (rhhz HTML); Valner et al. 2022 (PMC); Song et al. 2025 (MDPI); Fragapane et al. 2021 (EUR repository PDF); De Ryck et al. 2020 (KU Leuven accepted manuscript); Fragapane et al. 2020 (AAU PDF); Aziez et al. 2021 (CIRRELT PDF); VDA 5050 (GitHub).
- Failed: ScienceDirect (403), SpringerLink (503 ×2), Loughborough repository (403), Nottingham repository (403), CORE (403 for WebFetch and curl), Hindawi (403), IEEE Xplore (not attempted directly; no subscription access), VDA PDF v3.0.0 (404), UCF copy of Dias et al. 2004 (404).

**Databases I could not reach or did not query directly:**
- IEEE Xplore, ACM DL, ScienceDirect, SpringerLink, Taylor & Francis, Google Scholar and Semantic Scholar: no direct search interface available, or access blocked. I reached them only through the web search engine and OpenAlex.
- AAAI, IJCAI and AAMAS proceedings were not searched directly.
- The OpenAlex and Crossref APIs were reachable but repeatedly rate-limited (HTTP 429).

**Where I stopped:**
- Strand B (P2P vs simple fixes): stopped after entries 39–42, four consecutive searches with no new relevant peer-reviewed paper.
- Strand A1 (measured AGV MTBF/MTTR): stopped after entries 29, 30 and 44 gave no measured AGV data. Forward citation chasing from Yan et al. 2018 and 2022 found no measured field data.
- Strand A2 (Wi-Fi): forward citation chasing from Bang et al. 2025 found only Kwon et al. 2026. Backward references of Bang et al. (Ohori et al. WPMC 2020; Kampen et al. WiMob 2021; Shi et al. IEEE IoT-J 2021; Qiao et al. IEEE IoT-J 2023) were listed but not opened. These are candidates for a further pass.

**Retraction check summary** (OpenAlex `is_retracted`): False for Carlson & Murphy 2005; Carlson et al. 2004; Bang et al. 2025; Kwon et al. 2026; Yan et al. 2017, 2018, 2019 and 2022; De Ryck et al. 2020 and 2021; Boccella et al. 2020; Fragapane et al. 2021; Cena et al. 2017; Valner et al. 2022; Haxhibeqiri et al. 2018 (Hindawi journal, not flagged); Dias et al. 2004; Jodejko-Pietruczuk et al. 2021; Bertoli et al. 2024; Tubis & Poturaj 2022; Dehnavi-Arani & Hasani 2023; Fan & Jiang 2023; Ogorelysheva et al. 2026. Not checked (no DOI resolved): Arendt et al. 2025; Song et al. 2025; Fragapane et al. 2020; the SciTePress 2026 paper; the ESWA 2024 MASP-SF paper.

---

## Preprints and grey literature — not used as evidence

**Preprints (arXiv), all SNIPPET ONLY unless noted:**
- arXiv 2612.16578, "Open Industrial IoT Datasets for Smart Manufacturing Systems". Lists AGV subsystem failure rates, MTBF and MTTR, e.g. a software control system at 6 failures per year with 30 min MTTR. These appear to be taken from a reference, not measured on a fleet. [ASSUMED/secondary] — [arXiv](https://arxiv.org/pdf/2612.16578)
- arXiv 2612.36973, WifiRoam: an open-source simulator for Wi-Fi handover in industrial networks, counting packets lost during handover. — [arXiv](https://arxiv.org/html/2612.36973)
- arXiv 2305.13824, "Constrained RL for dynamic material handling". AGV breakdown model: a broken AGV stops and releases its task back to the pool, and is available again after the repair time. Distributions not seen. — [arXiv](https://arxiv.org/pdf/2305.13824)
- arXiv 1803.04781, "On Ordering Multi-Robot Task Executions within a CPS". Centralized server throughput degrades beyond about 30 tasks because of message load. This is about load, not failure. — [arXiv](https://arxiv.org/pdf/1803.04781)
- arXiv 2403.00641, "Robust Online Epistemic Replanning of Multi-Robot Missions". Allocation that accounts for later contact with disconnected robots; reported gains over a heuristic baseline. Venue not verified. — [arXiv](https://arxiv.org/pdf/2403.00641)
- arXiv 2112.15282, "Energy-aware MRTA in persistent tasks". A disconnected robot finishes its current task, then seeks reconnection before taking new auctioned tasks. — [arXiv](https://arxiv.org/pdf/2112.15282)
- arXiv 2210.16404: preprint copy of Cena et al., TII 2017. The peer-reviewed version is cited above. — [arXiv](https://arxiv.org/abs/2210.16404)
- arXiv 2211.09165, "Improving effectiveness of seamless redundancy in real industrial Wi-Fi networks" (Cena et al.). Not read. — [arXiv](https://www.arxiv.org/abs/2211.09165)
- arXiv 2506.06074, "On the Suitability of Wi-Fi for Interconnecting Moving Equipment in Industrial Environments". Not read. — [arXiv](https://arxiv.org/pdf/2506.06074)
- Research Square rs-684250, "Integrated automated guided vehicle design". Probably the preprint of Dehnavi-Arani & Hasani 2023; not verified. — [Research Square](https://assets-eu.researchsquare.com/files/rs-684250/v1_covered.pdf?c=1664895842)

**Theses, working papers, standards, vendor and news (NON-PEER-REVIEWED):**
- Aziez, Côté & Coelho, CIRRELT-2021-18, "Fleet Sizing of Healthcare Automated Guided Vehicles" (working paper; real data from CHU de Québec). "Extra percentage of AGVs and carts should be acquired as well to account for breakdowns, damages, and high activity days and events. This percentage can be defined based on the experience of other healthcare institutions or … the manufacturer's recommandation." No number is given. FULL TEXT. A later journal version may exist; not verified. — [CIRRELT PDF](https://www.cirrelt.ca/documentstravail/cirrelt-2021-18.pdf)
- R. Yan, Loughborough PhD thesis, "Enhancing the performance of automated guided vehicles through reliability, operation and maintenance assessment". Not accessible (403). — [Loughborough repository](https://repository.lboro.ac.uk/articles/Enhancing_the_performance_of_automated_guided_vehicles_through_reliability_operation_and_maintenance_assessment/11935443)
- VDI 2710 Blatt 5 (2013) and Blatt 6 (2023); VDA 5050 v2.0 and v3.0.1. See Q4.
- 5G-PPP Trials & Pilots brochure (2021). An AGV fleet controlled with virtualised PLCs over 5G: measured latency 10 ms and reliability above 99.9999%. Without cross-MNO handover, service was interrupted for about 1 minute. — [5G-PPP brochure](https://5g-ppp.eu/wp-content/uploads/2021/10/5GInfraPPP_10TPs_Brochure2021_v1.0.pdf) (SNIPPET ONLY)
- Microsoft "automated guided vehicles fleet control" reference architecture. A search snippet claims a 99.9% availability target, zero-downtime failover and a geo-redundant, Kubernetes/RabbitMQ on-premises variant. The page now redirects to a different "connected fleets" page that does not contain these claims, so they are unverified. — [Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/example-scenario/iot/automated-guided-vehicles-fleet-control)
- Amazon's December 2021 AWS us-east-1 outage affected Amazon's own warehouse and delivery network (news). Robot vacuums also halted. — [Inside Logistics](https://www.insidelogistics.ca/dc-warehouse-operations/amazon-admits-its-outage-affected-own-warehouse-ops-178557/); [CNBC](https://www.cnbc.com/2021/12/09/how-the-aws-outage-wreaked-havoc-across-the-us.html) (SNIPPET ONLY)
- FreightWaves, citing a Synergy Logistics report: warehouse downtime costs of US$5,000–100,000 per hour. — [FreightWaves](https://www.freightwaves.com/news/warehouses-face-100k-hour-downtime-risk-hybrid-wms) (SNIPPET ONLY)
- Kalmar white paper: a single breakdown can shut part of a terminal for 15–30 min. — [Kalmar](https://www.kalmarglobal.com/globalassets/services/kalmar-care/kalmar-maintenance-of-automated-terminals.pdf) (SNIPPET ONLY)
- Vendor and consultancy fleet-sizing rules of thumb (95% availability, 0.80 efficiency factor, one hot spare per 6–8 vehicles, add one spare at 75–85% utilisation). See Q4.
- Vendor blogs on Wi-Fi roaming. A standard handover blackout of "300 to over 500 milliseconds" ([valtoris.com](https://valtoris.com/fix-agv-wifi-roaming-disconnects/)). The 450 ms → 12 ms 802.11r claim and the "1,131 disconnections / 85.84%" claim could not be traced to any page I opened.
- GitHub "mrta-failures" (not peer-reviewed). 10 robots, 40 tasks, 30 seeds. A centralized Hungarian reference took 74.2 ticks under 25% robot failure vs 63.2 ideal. Auctions slowed about 4–6% at 50% message loss and about 21% at 90% loss. — [GitHub](https://github.com/Ayesha-Mahnoor/mrta-failures) (SNIPPET ONLY)
- GitHub "FleetMind-Edge" (not peer-reviewed). Claims peer-to-peer AMR coordination recovers in under 5 s after central server loss. — [GitHub](https://github.com/Shruti3622/FleetMind-Edge) (SNIPPET ONLY)
