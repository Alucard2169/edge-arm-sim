# Phase 2 literature search log

Every query run for the Phase 2 review, in order, with source, exact string, filters, hit counts and what was kept. Raw API output (metadata only) is in `results/q0-litsearch/`. Dates are UTC.

Access notes:
- Google Scholar, IEEE Xplore and ScienceDirect were not queried directly. Scholar has no API and blocks automated queries; there was no API access to Xplore or ScienceDirect; ScienceDirect full text returned HTTP 403. Their records were reached through OpenAlex, which indexes IEEE, Elsevier, ACM, Springer, MDPI and arXiv.
- OpenAlex relevance ranking changes as the index is updated, so a re-run may return slightly different top-N lists.

## Round 1 — 2026-12-22, about 13:31 (candidate problems)

Script as run: `results/q0-litsearch/round1/as_run_scripts/openalex_search*.py`. Raw output: `results/q0-litsearch/round1/Q*.json`.

OpenAlex, `title_and_abstract.search`, `from_publication_date:2021-01-01`, `to_publication_date:2026-12-31`, `language:en`, sorted by relevance, top 50 screened. Totals are hits / screened.

| ID | Query | Hits / screened |
|---|---|---|
| Q1 | `(offloading OR "edge computing" OR "cloud robotics" OR "fog robotics") AND (grasp OR grasping OR "mobile manipulator" OR "robotic arm" OR "robot arm" OR manipulation) AND robot` | 205 / 50 |
| Q2 | `(offloading OR "edge server") AND ("multi-robot" OR "multiple robots" OR "robot fleet" OR swarm) AND (Wi-Fi OR WLAN OR "access point" OR wireless OR contention)` | 151 / 50 |
| Q3 | `("model cascade" OR "cascade inference" OR "early exit" OR "confidence threshold" OR "uncertainty-aware" OR "big-little") AND offloading AND edge` | 112 / 50 |
| Q4 | `("grasp failure" OR "failed grasp" OR regrasp OR regrasping OR "grasp retry" OR "re-grasp") AND (detection OR recovery OR prediction OR learning)` | 121 / 50 |
| Q5 | `(grasp OR grasping) AND ("success prediction" OR "uncertainty estimation" OR calibration OR "failure prediction" OR "grasp quality") AND ("neural network" OR CNN OR "deep learning")` | 140 / 50 |
| Q6 | `("mobile robot" OR "mobile manipulator" OR "autonomous robot") AND (energy OR power) AND (computation OR computing OR GPU OR embedded) AND (measurement OR consumption OR profiling)` | 503 / 50 |
| Q7 | `(offloading OR "edge inference") AND accuracy AND ("multi-user" OR "multiple users" OR queueing OR "edge server") AND ("model selection" OR DNN OR "deep neural network")` | 102 / 50 |
| Q8 | `offloading AND robot AND ("task success" OR "success rate" OR throughput OR "pick rate")` | 50 / 50 |
| Q9 | `(grasp OR grasping OR "bin picking") AND (offloading OR "edge server" OR "cloud robotics" OR "fog robotics" OR "edge computing")` | 134 / 50 |
| Q10 | `("bin picking" OR "bin-picking" OR "pick and place") AND (throughput OR "picks per hour" OR "cycle time") AND (failure OR retry OR "success rate")` | 46 / 46 |
| Q11 | `(robot OR robotic) AND (offloading OR "cloud inference" OR "edge inference") AND (uncertainty OR confidence) AND (perception OR detection OR grasp)` | 14 / 14 |
| Q12 | `("mobile robots" OR AMR OR AGV OR "multi-robot") AND (Wi-Fi OR WLAN OR "IEEE 802.11") AND (latency OR contention OR "network load" OR throughput)` | 71 / 50 |
| Q13 | `(Jetson OR "embedded GPU") AND (energy OR power) AND inference AND (idle OR "power mode" OR DVFS OR sleep)` | 66 / 50 |
| Q14 | `(offloading OR "edge server" OR "cloud robotics" OR "edge computing" OR "fog robotics") AND ("grasp failure" OR "failed grasp" OR regrasp OR "sequential failure" OR retry OR "failure recovery") AND (robot OR robotic)` | 6 / 6 |
| Q15 | `(grasp OR grasping) AND (cascade OR escalation OR fallback OR "hybrid" OR "model switching") AND (edge OR cloud OR offloading) AND (confidence OR uncertainty OR calibration)` | 19 / 19 |

Screened records: 635 (604 unique).

arXiv API (`export.arxiv.org`, all fields, newest first):

| Query | Hits |
|---|---|
| `all:grasp AND all:offloading` | 4 |
| `all:grasp AND all:edge AND all:retry` | 0 |
| `all:"sequential failure" AND all:grasp` | 1 |

Web search engine:

| # | Query | Mode |
|---|---|---|
| W1 | `Pohland "Offload or overload" mobile robotic manipulation workloads platform measurement study` | standard |
| W2 | `FIRE-Grasp failure-informed regrasping multimodal evidence RA-L 2026 arXiv` | standard |
| W3 | `robot grasp detection cascade small model escalate large model edge server confidence threshold offloading` | extended |
| W4 | `multiple robots sharing Wi-Fi access point computation offloading perception latency scalability experiment` | standard |
| W5 | `repeated grasp failure same scene retry deterministic grasp planner re-detection after failed grasp bin picking` | extended |
| W6 | `Dex-Net 4.0 ambidextrous grasping policies bin picking failure memory consecutive failures pushing policy mean picks per hour` | standard |
| W7 | `robot runs small grasp model onboard and queries larger server model only when small model predicted to fail, fewer server requests, simulation paper` | extended |
| W8 | `Jetson AGX Orin measured idle power watts deep sleep suspend resume latency robot` | standard |

Lookups (not searches): arXiv `id_list` metadata for 2007.10420, 2608.28175, 2611.08987; OpenAlex DOI lookups for author lists of 10 cited papers; OpenAlex and Semantic Scholar abstract retrieval.

## Round 2 — 2026-12-22, 13:50 (Step 1: retry or recovery combined with remote inference; forward citations)

Script: `scripts/q0_litsearch.py`. Raw output: `results/q0-litsearch/round2/`.

OpenAlex, `title_and_abstract.search`, `language:en`, no date filter (to check the gap more widely; each record keeps its year), sorted by relevance, up to 100 returned:

| ID | Query | Hits / returned |
|---|---|---|
| R1 | `(grasp OR grasping OR picking) AND (retry OR regrasp OR "re-grasp" OR "failure recovery" OR "failed grasp" OR "grasp failure" OR "sequential failure") AND (cloud OR fog OR edge OR offloading OR "remote inference" OR server)` | 53 / 53 |
| R2 | `("bin picking" OR "bin-picking") AND (cloud OR "edge computing" OR "edge server" OR offloading OR "remote inference")` | 160 / 100 |
| R3 | `("cloud robotics" OR "fog robotics" OR "edge robotics" OR "networked robotics") AND (grasp OR grasping OR manipulation) AND (failure OR retry OR recovery OR fallback)` | 7 / 7 |
| R4 | `("remote inference" OR "edge inference" OR "cloud inference" OR "server-side inference" OR offloading) AND (robot OR manipulator) AND (fallback OR escalation OR "failure recovery" OR retry)` | 31 / 31 |
| R5 | `("Dex-Net" OR "GQ-CNN" OR "GG-CNN" OR "GR-ConvNet" OR "Contact-GraspNet" OR AnyGrasp) AND (cloud OR edge OR offloading OR server)` | 39 / 39 |
| R6 | `("failure memory" OR "non-Markov" OR "sequential failure" OR "repeated failure" OR "repeated grasp") AND (grasp OR grasping OR picking)` | 64 / 64 |

Forward citations (OpenAlex `cites:` filter):

| ID | Filter | Hits |
|---|---|---|
| C1 | `cites:W3092569237` (Sanders et al., CASE 2020), all citing works | 9 |
| C2 | `cites:W2912912135` (Chinchali et al., RSS 2019 / Auton. Robots 2021) AND title/abstract `grasp OR grasping OR failure OR retry OR manipulation` | 14 |

The same forward citations from Semantic Scholar (`/graph/v1/paper/arXiv:2007.10420/citations`): the first call returned HTTP 429 (rate limit), and the retry 20 s later returned 7 records. All 7 are also in C1, apart from a 2020 technical-report version of *Exploratory Grasping*. Raw output: `round2/S2_cites_sanders2020.json`.

arXiv API (all fields, newest first, up to 100):

| ID | Query | Hits |
|---|---|---|
| A1 | `all:grasp AND (all:cloud OR all:edge OR all:offloading OR all:server) AND (all:failure OR all:regrasp OR all:retry)` | 22 |
| A2 | `all:"bin picking" AND (all:cloud OR all:edge OR all:offloading OR all:server)` | 20 |
| A3 | `all:"sequential failure" OR all:"repeated grasp" OR all:"failure memory"` | 33 |

Web search engine:

| # | Query | Mode |
|---|---|---|
| W9 | `after failed grasp escalate to larger grasp model on edge server or cloud, robot regrasp offloading` | extended |
| W10 | `bin picking failure recovery cloud grasp planning retry remote inference sequential failures` | standard |

Lookups: arXiv metadata and full text of 2209.03511 and 2612.00984; OpenAlex title search for both; Crossref title search for 2209.03511, which found the published version and its retraction.

Records returned in round 2: 392 from OpenAlex and arXiv (388 unique), plus 7 from Semantic Scholar.

### Round 2 screening: records that combine grasp failure or retry with remote computation, or that cite Sanders et al.

| Record | Status | Decision and reason |
|---|---|---|
| Tan & Zhang, *Assessment and Failure Recovery in Remote VLA Deployment — From Pipeline Measurement to Proprioceptive Retry*, Univ. of Gothenburg, 2026 (R1) | Master's thesis | Excluded as evidence (not peer-reviewed), but discussed as the closest related work (`lit_table.md`). FAR detects empty grasps and slips, then requests a new action chunk **from the same remote VLA**. It doesn't choose where the next attempt is computed. Full text read in round 3. |
| Wang et al., arXiv:2209.03511 → *Security and Communication Networks* 2023, doi:10.1155/2023/7723164 | **Retracted** 2024-01-09 (doi:10.1155/2024/9890863; Retraction Watch record 57272) | Excluded as evidence. The full text shows it always offloads (GAN-compressed image, cloud grasp detection), with no per-request decision and no retry. A web-search summary (W9) said it chooses among modes by uplink speed; the full text does not show this. |
| Kamiguchi & Nishio, arXiv:2612.00984, Dec 2026 | Preprint | Added to the table. Server VLM and onboard small VLA cooperate continuously; one query per transmission period. No grasp-failure retry and no per-attempt placement. Full text read. |
| Wu et al., *Selective Wireless Edge for Embodied Intelligence*, arXiv:2612.00574, 2026 (C2) | Preprint | Added. Full text read in round 3: radio-energy minimisation under a task-failure constraint, with fallback after *service* failure; a simulated 1-D stopping task; no grasping, no retries. |
| *Correcting Persistent Failures in Point-Cloud Grasping Policies using Human Demonstrations in VR*, arXiv:2611.18919, 2026 (R5, A1) | Preprint | Added (abstract). Persistently failed grasps are mined offline for human demonstrations. Training-time, not a run-time placement decision. |
| *Haptic Search With the Smart Suction Cup on Adversarial Objects*, IEEE T-RO 2023 (C1) | Peer-reviewed | Added (abstract). On-robot recovery after a vision planner fails: up to 2.5× grasp success in bin picking. |
| *Exploratory Grasping*, CoRL 2021 (C1) | Peer-reviewed | Added (abstract). Bandit learning over repeated attempts on one object. On-robot. |
| *Improving Robotic Bin-Picking Performances through Human–Robot Collaboration*, Applied Sciences 2023 (C1) | Peer-reviewed | Added (abstract). Human help to overcome typical bin-picking failures. Not computation placement. |
| *Failure is an option: TAMP with failing executions*, ICRA 2022 (C1) | Peer-reviewed | Not added: task planning with failing actions, no perception placement. |
| *Towards fault-tolerant deployment of mobile robot navigation in the edge*, ICRA 2024 (R4) | Peer-reviewed | Not added: fallback when the **connection** fails, for navigation. |
| *A generic approach for reactive stateful mitigation of application failures …*, arXiv:2410.18825 (C2) | Preprint | Not added: software and container failures. |
| Dex-Net as a Service (CASE 2018), Dex-Net AR (2020), Gilbreth 2.0 (IRC 2019) (R3, R5) | Peer-reviewed, pre-2021 | Not added: cloud grasp planning without retry logic; context only. |
| A. Rodriguez, M. T. Mason, S. S. Srinivasa, M. Bernstein, A. Zirbel, *Abort and Retry in Grasping*, IROS 2011 (found via W10) | Peer-reviewed, foundational (pre-2021) | Assessed in round 3 (full text): added to `lit_table.md`. |

## Round 3 — 2026-12-22 (owner's review: items requested by name)

No new database queries.

| # | Source | Query or lookup | Result |
|---|---|---|---|
| W11 | Web search engine (standard) | `"Abort and Retry in Grasping" Rodriguez Mason Srinivasa IROS 2011 pdf` | Venue confirmed (IROS 2011, pp. 1804–1810). The personalrobotics.cs.washington.edu link returned a "page not found" HTML page; the full text came from the CMU KiltHub repository (figshare API, article 6551447). |
| L1 | GUPEA (Univ. of Gothenburg) | handle 2077/92791 → bitstream download | Full text of the Tan & Zhang master's thesis (supervisor Ze Zhang; examiner Ahmed Ali-Eldin Hassan) |
| L2 | arXiv | PDF of 2612.00574 | Full text read |

### Gap statement (round 3)

We found no paper that, after a failed grasp, decides whether the next grasp should be computed on the robot or by a model on an edge or cloud server. We also found none that measures how much such escalation adds over on-robot recovery (re-detection, masking the failed region, switching models, giving up early).

This rests on **27 database queries**: round 1, 15 OpenAlex + 3 arXiv; round 2, 6 OpenAlex + 3 arXiv. It also rests on 2 OpenAlex forward-citation sets, 1 Semantic Scholar citation query and 11 web searches. **IEEE Xplore and Google Scholar were not searched directly**; their records were reached only through OpenAlex and the web search engine. ScienceDirect full text was not accessible. It is not a claim that no such paper exists.

## 2026-12-24 — shared failures between grasp methods (owner's new main question)

Web search, "standard" mode, in this order:
1. correlated failures between grasp detection networks shared failure modes objects hard for all grasp planners
2. fallback grasp planner after failure switch to different grasp detection model escalation robotic grasping
3. ensemble of grasp detectors error correlation diversity complementary grasp planners selection
4. classifier cascade backup model benefit limited by correlated errors ensemble diversity Kuncheva error correlation
5. N-version programming coincident failures independence assumption Knight Leveson Eckhardt Lee model
6. benchmark multiple grasp detection algorithms per-object success correlation same objects fail across methods grasping benchmark 2022 2023
7. regrasp with a different grasp planner after failure success rate conditional on first failure lower than first attempt grasping study
8. model cascade second model accuracy on examples the first model gets wrong conditional accuracy hard examples correlated mistakes deep networks

**Verdict.** The principle is known: failures of redundant versions coincide, so a backup adds less than independence suggests. This is established in software reliability (Eckhardt & Lee 1985; Knight & Leveson 1986), in ensemble learning (Tumer & Ghosh; Kuncheva & Whitaker 2003) and in model cascades (TangoBERT, arXiv 2204.06271; arXiv 2307.02764).

In grasping, these searches found only related work:
- sequential-failure objects for one gripper (Sanders et al., CASE 2020)
- ensembles and mixtures of grasp experts that select or combine outputs (DSGD, arXiv 1810.03962; EnsembleNet, BMVC 2018; ECNNs, arXiv 2105.00329)
- escalation between methods (Agentic RAG-VLM, arXiv 2606.31200, preprint)
- benchmarks with per-object tables (arXiv 2503.11163)

None measures how often a different grasp detector succeeds from the same post-failure state, separates scene difficulty from the change made by the failed attempt, or tests whether first-attempt overlap predicts a backup's value. So the contribution would be a measurement in grasping of a known principle, not a new principle.

## 2026-12-24: near-wall grasping, pushing, choice of recovery (final experiment)

Web search, "standard" mode, in this order (11 queries):
1. grasp success near bin walls corners collision parallel gripper bin picking objects against wall
2. push object away from wall before grasping pre-grasp manipulation bin picking non-prehensile
3. learning synergies between pushing and grasping push to create grasp affordance clutter 2021 2022 2023
4. robot grasp failure recovery choose between push regrasp switch planner or request remote assistance decision
5. grasping in confined spaces objects near walls bin edge low grasp success dexterous manipulation wall-assisted grasping
6. Danielczuk "Linear Push Policies to Increase Grasp Access for Robot Bin Picking" CASE 2018
7. "Learning to Grasp the Ungraspable with Emergent Extrinsic Dexterity" CoRL 2022 wall
8. "Picking Bins Empty" hierarchical hybrid bin-picking side walls grasp success
9. Fleet-DAgger interactive robot fleet learning scalable human supervision CoRL 2022 robots request help allocation
10. bin picking push grasp near bin wall IEEE Robotics and Automation Letters 2022 2023 2024 pushing objects away from container walls
11. robot manipulation after grasp failure decide offload to cloud server or retry locally energy latency

**Not searched:** IEEE Xplore and Google Scholar directly. No database (OpenAlex or arXiv API) queries were made in this round.

**Found, by question** (access is abstract or search snippet unless noted):

**Grasping near bin walls**
- **Töper et al.,** *Picking Bins Empty*, IROS 2026 (accepted; arXiv:2608.28175; full text read earlier, `lit_table.md`). Failures and deadlocks concentrate on objects near the bin's side walls.
- **Corner-Grasp,** arXiv:2504.01861 (preprint). A multi-mode gripper (suction plus fingers) and collision-avoidance planning near bin walls and corners.
- **A finger hitting the wall** is the stated failure mechanism, in a placement paper (arXiv:2110.00992, preprint) and in the Corner-Grasp text.
- **Not found:** a published curve of grasp success against distance to a wall.

**Pushing to the centre**
- **Danielczuk, Mahler, Correa, Goldberg,** *Linear push policies to increase grasp access for robot bin picking*, IEEE CASE 2018. Peer-reviewed, foundational, before 2021.
  - Push policies that account for bin walls and corners.
  - Pushing raised the chance of a successful grasp by more than 15% on scenes Dex-Net could not grasp.
  - On a physical ABB YuMi, the best policy raised grasp quality by 24%. *(Corrected 2026-12-24 after a full-text read: this is an absolute gain of 0.24 in grasp-confidence units, not a 24% rise in grasp success.)*
- **Zeng et al.,** *Learning synergies between pushing and grasping*, IROS 2018 (before 2021): push–grasp in clutter.
- **Zhou & Held,** *Learning to grasp the ungraspable with emergent extrinsic dexterity*, CoRL 2022 (PMLR 205, 2023). Pushes the object *against* a wall to expose a grasp; 78% success.
- **ExDex,** arXiv:2503.23120 (preprint): a dexterous hand pushes objects to walls before grasping.
- **USPTO 12115677** (patent): sweep or pinch items away from bin walls.
- **Not found:** a 2021–2026 peer-reviewed paper on pushing objects *away* from bin walls to aid a learned grasp detector.

**Choosing, after a failure, between moving the object, switching model and asking a server**
- **DiMuRe,** arXiv:2611.04226 (preprint): tiered recovery, from replay to regrasp to a larger model.
- **PokeRRT,** arXiv:2201.13428: poking as a recovery tactic.
- **FoRe,** arXiv:2611.27011 (preprint): force-detected failure, then a switch to a retry policy.
- **Fleet-DAgger,** CoRL 2022 (PMLR 205): allocating remote human help across a robot fleet.
- **Warehouse patents:** escalation to a remote operator after repeated failures.
- **Chinchali et al.,** Auton. Robots 2021 (in `lit_table.md`): offloading decisions under network conditions, not triggered by failure.
- **Pohland et al.,** arXiv:2603.18284 (in `lit_table.md`): onboard against offloaded compute, energy and latency.
- **Not found:** any work that makes this three-way choice, or that charges a push's time and energy against items per shift.

**Plainly, what is known:**
- Walls hurt parallel-jaw grasps.
- Pushing can restore grasp access.
- Tiered recovery and remote help exist.

**Not found:**
- the size of the post-failure wall effect for learned grasp detectors, and whether it comes from the wall or the failure
- what a push, a model switch or a stronger model is worth in items per shift on a battery-limited robot

These searches do not show that no such paper exists.
