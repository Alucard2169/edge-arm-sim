# Search log: P2P fleet task reallocation (literature stage)

**Branch:** `phase3-p2p-fleet`. **Compiled:** 2026-12-25, from the eight researcher notes in `research_notes/P2P fleet task reallocation/`. Nothing was re-searched to build this file; every row is copied from a researcher's own log.

**Strand codes.** S1–S7 are the seven review strands. R is the cross-cutting strand on reliability data and simple fixes, which answers questions 1 and 4.

| Code | Strand | Notes file | Rows |
|---|---|---|---|
| S1 | Central, decentralised and hybrid control of AGV/AMR fleets | `control_architectures.md` | 29 |
| S2 | Task allocation: contract net, auctions, CBBA and variants, token passing | `task_allocation_methods.md` | 40 |
| S3 | Reallocation after a vehicle breakdown; combined disruptions | `breakdown_reallocation.md` | 48 |
| S4 | Order spikes and dynamic order arrival | `order_spikes.md` | 50 |
| S5 | Mesh, ad hoc and robot-to-robot networks in factories | `factory_networks.md` | 42 |
| S6 | Task allocation under poor communication | `allocation_poor_communication.md` | 46 |
| S7 | Learning-based and LLM dispatch vs simple rules | `learning_dispatch.md` | 90 |
| R | Reliability data (MTBF/MTTR, outages) and simple fixes | `reliability_and_simple_fixes.md` | 50 |
| | **Total** | | **395** |

**How to read the columns.**
- **#**: the researcher's own entry number. Some researchers used letter prefixes: C = Crossref, W = web search, O = OpenAlex, S = Semantic Scholar, A = API or arXiv, F = forward citations, L = DOI lookups.
- **Results**: what the tool displayed, as the researcher recorded it. "x of y" means x shown out of y matches.
- **New relevant papers**: new relevant peer-reviewed papers, unless marked as preprint ("pp"), grey or title-only.
- Lookup rows (DOI checks, retraction checks) are searches for verification, not discovery. The arXiv title lookups in S7 did not record a "new relevant" count; they are shown as "— (lookup; not reported)".
- "WebSearch" is the agents' general web-search tool. One researcher (S6) recorded it as "Google-backed", another (R) as "US-based engine".
- **Date**: all entries are dated 2026-12-25.

**Personal data.** No personal information was sent in any query. One researcher (S7) notes that the API client used the generic User-Agent "lit-review-client", with no e-mail address.

## Merged log

| Strand | # | Date | Database / engine | Exact query | Results | New relevant papers |
|---|---|---|---|---|---|---|
| S1 Control architectures | 1 | 2026-12-25 | OpenAlex API (full-text search) | `automated guided vehicle systems state-of-the-art control algorithms` | count 106,833; 3 shown | 1 (seed 1 located) |
| S1 Control architectures | 2 | 2026-12-25 | Crossref API (query.bibliographic) | `Decentralized control of multi-AGV systems autonomous warehousing` | total 8,328,027; 3 shown | 1 (seed 2 located) |
| S1 Control architectures | 3 | 2026-12-25 | Semantic Scholar API search | `decentralizing coordination open vehicle fleets` | HTTP 429 (rate limit) | 0 |
| S1 Control architectures | 4 | 2026-12-25 | Crossref API | `Decentralizing coordination in open vehicle fleets for scalable and dynamic task allocation` | total 2,921,088; 3 shown | 2 (seed 3; Grosset 2024) |
| S1 Control architectures | 5 | 2026-12-25 | OpenAlex `cites:W2522427587` (forward citations of Draganjac 2016) | n/a (citation filter) | count 245; 60 shown | 9 (De Ryck 2021, De Ryck 2022, Draganjac 2020, Pratissoli 2024, Mannucci 2019, Mannucci 2021, Maoudj 2023, Nakimuli 2021, Zhan & Yu 2018) |
| S1 Control architectures | 6 | 2026-12-25 | OpenAlex `cites:W3043054429` (forward citations of Lujak 2020) | n/a | count 24; 24 shown | 1 (Mansournia 2026) |
| S1 Control architectures | 7 | 2026-12-25 | OpenAlex `cites:W2998671458` + `title_and_abstract.search:decentralized OR decentralised OR distributed OR multi-agent OR hybrid OR hierarchical` | as shown | HTTP 429; OpenAlex unusable from then on (shared daily budget exhausted) | 0 |
| S1 Control architectures | 8 | 2026-12-25 | OpenCitations Index v2, citations of doi:10.1016/j.jmsy.2019.12.002 | n/a | 332 citing DOIs (used as a cross-check of coverage only) | 0 |
| S1 Control architectures | 9 | 2026-12-25 | Semantic Scholar citations API for the three seeds, filtered locally by keyword regex (`decentrali\|distribut\|multi-agent\|hybrid\|hierarch\|holonic\|central\|auction\|market\|negotiat\|fail\|robust\|fault\|fleet manag\|vda\|comparison\|self-organ\|swarm\|consensus\|communication\|wireless\|5g\|edge\|cloud`) | n/a | 369 (De Ryck 2020), 190 (Draganjac 2016), 15 (Lujak 2020) | 21 (Kim 2024; Gehlhoff 2024; De Ryck ICMRE 2020; Goutham 2024; Bertilsson 2022; Demesure 2021; Basile 2019 CEP; Basile 2019 ETFA; Wang 2026; Proia 2026; Tadano 2018; Xia 2020; Detzner 2026; Wagner 2026; Witczak 2020; Gödeke 2023; Sanogo 2024; Tamási & Kis 2021; Lee 2025; Bergmann 2021; Zaborniak 2026) |
| S1 Control architectures | 10 | 2026-12-25 | WebSearch | `Weyns Holvoet decentralized control automated guided vehicles multi-agent systems in practice Egemin field test` | 10 | 2 (Weyns 2008 OOPSLA; Weyns, Boucké, Holvoet 2008 JAAMAS) |
| S1 Control architectures | 11 | 2026-12-25 | WebSearch | `VDA 5050 fleet management peer-reviewed paper interface AGV master control` | 10 | 0 peer-reviewed |
| S1 Control architectures | 12 | 2026-12-25 | WebSearch | `Open-RMF robotics middleware framework fleet interoperability paper` | 10 | 1 (Valner 2022) |
| S1 Control architectures | 13 | 2026-12-25 | WebSearch | `Fragapane de Koster Sgarbossa Strandhagen planning and control of autonomous mobile robots intralogistics decentralized` | 10 | 1 (Fragapane 2021) |
| S1 Control architectures | 14 | 2026-12-25 | WebSearch | `Digani Sabattini Secchi coordination multiple AGVs quadratic optimization centralized versus decentralized local negotiation` | 10 | 1 (Digani 2019) |
| S1 Control architectures | 15 | 2026-12-25 | WebSearch | `Mes van der Heijden van Harten comparison of agent-based scheduling to look-ahead heuristics real-time transportation problems` | 10 | 1 (Mes 2007) |
| S1 Control architectures | 16 | 2026-12-25 | WebSearch | `Otte Kuhlman Sofge auctions multi-robot task allocation communication limited environments` | 10 | 1 (Otte 2020) |
| S1 Control architectures | 17 | 2026-12-25 | WebSearch | `lifelong multi-agent pickup and delivery token passing decentralized versus CENTRAL Ma Li Kumar Koenig AAMAS 2017` | 10 | 1 (Ma 2017) |
| S1 Control architectures | 18 | 2026-12-25 | WebSearch (extended) | `AGV fleet central controller failure communication loss robustness simulation decentralized recovery warehouse` | 18 links | 1 (Matos 2021) |
| S1 Control architectures | 19 | 2026-12-25 | WebSearch | `holonic control architecture automated guided vehicles manufacturing PROSA AGV heterarchical` | 10 | 1 (PROSA 1998, foundational; plus the semi-heterarchical 2018 paper, snippet only) |
| S1 Control architectures | 20 | 2026-12-25 | WebSearch | `"Highly-scalable traffic management of autonomous industrial transportation systems" Draganjac comparison centralized` | 10 | 0 (already known) |
| S1 Control architectures | 21 | 2026-12-25 | Semantic Scholar title-match API (15 titles, lookups for metadata/abstracts) | listed titles | 9 matched, 5 HTTP 429, 1 not found | 0 new (lookups) |
| S1 Control architectures | 22 | 2026-12-25 | WebSearch | `comparison centralized and decentralized control AGV system simulation throughput study` | 10 | 0 peer-reviewed confirmed (led to the Klein thesis, a VT thesis and an unverified ICA holonic paper) |
| S1 Control architectures | 23 | 2026-12-25 | WebSearch | `"VDA 5050" mobile robots interoperability IEEE conference evaluation master control` | 10 | 0 (Wagner 2026 already known) |
| S1 Control architectures | 24 | 2026-12-25 | WebSearch | `mobile robot fleet task reallocation after server outage peer-to-peer fallback warehouse robots offline completing assigned tasks` | 10 | 0 (patents and preprints only) |
| S1 Control architectures | 25 | 2026-12-25 | WebSearch | `central versus decentral dispatching automated guided vehicles simulation layout complexity real-world input data fewer vehicles` | 10 | 1 (Schmidt et al. 2020) |
| S1 Control architectures | 26 | 2026-12-25 | WebSearch | `AGV fleet management system redundancy hot standby server failover industrial master control availability` | 16 | 0 peer-reviewed (vendor documents only) |
| S1 Control architectures | 27 | 2026-12-25 | WebSearch | `Wi-Fi roaming handover AGV industrial measurement packet loss mobile robots factory wireless outage` | 10 | 0 in scope (an adjacent Wi-Fi 6 handover measurement paper was not opened; PDF fetch failed) |
| S1 Control architectures | 28 | 2026-12-25 | WebSearch | `multi-robot warehouse task allocation hybrid centralized decentralized comparison communication range degraded connectivity simulation journal` | 10 | 0 |
| S1 Control architectures | 29 | 2026-12-25 | WebSearch | `intralogistics AMR fleet decentralized task allocation robustness central server failure experiment journal 2023 2024 2025` | 10 | 0 |
| S2 Task allocation methods | 1 | 2026-12-25 | Crossref REST (DOI lookup) | 8 DOIs: Gerkey 2004, Choi 2009, De Ryck 2022, Korsah 2013, Dias 2006, Smith 1980, Gerkey 2002, Farinelli 2006 | 8 records | 1 (Farinelli 2006 confirmed) |
| S2 Task allocation methods | 2 | 2026-12-25 | Web search | `De Ryck decentral task allocation industrial AGV routing constraints pdf` | 10 | 1 (De Ryck 2021 resource constraints) + 1 preprint |
| S2 Task allocation methods | 3 | 2026-12-25 | Web search | `Choi Brunet How consensus-based bundle algorithm pdf` | 10 | 0 (starting paper located) |
| S2 Task allocation methods | 4 | 2026-12-25 | Web search | `Gerkey Mataric formal analysis taxonomy task allocation pdf` | 10 | 0 (starting paper located) |
| S2 Task allocation methods | 5 | 2026-12-25 | Crossref REST (DOI) | 10.1016/j.jmsy.2021.03.008; reference list of 10.1016/j.jmsy.2021.11.012 | 1 record; reference list failed (non-JSON response) | 0 |
| S2 Task allocation methods | 6 | 2026-12-25 | OpenAlex (forward citations) | `filter=cites:W4200033681` (De Ryck 2022) | 58 | 8 (Teck 2023, Gödeke 2023, Lee 2025, Nguyen 2026, Chakraa 2023, Olaizola-Arregui 2025, Gehlhoff 2025, Belhomme 2024 via the next row) + 3 preprints |
| S2 Task allocation methods | 7 | 2026-12-25 | OpenAlex (forward citations) | `filter=cites:W3136458887` (De Ryck 2021) | 78 | 3 (Dilefeld 2024, Belhomme 2024, Lee 2025 duplicate) |
| S2 Task allocation methods | 8 | 2026-12-25 | OpenAlex / Semantic Scholar (DOI) | Choi 2009 open-access locations | 1 | 0 |
| S2 Task allocation methods | 9 | 2026-12-25 | Web search | `Ma Li Kumar Koenig lifelong multi-agent path finding online pickup and delivery token passing AAMAS 2017` | 10 | 1 (Ma 2017) |
| S2 Task allocation methods | 10 | 2026-12-25 | Web search | `auctions multi-robot task allocation communication limited environments Otte Autonomous Robots` | 10 | 2 (Otte 2020; Nayak 2020) + Bapat 2022 lead |
| S2 Task allocation methods | 11 | 2026-12-25 | Web search | `"Experimental Comparison of Decentralized Task Allocation Algorithms Under Imperfect Communication"` | 10 | 0 new (Nayak full text located) + 1 preprint |
| S2 Task allocation methods | 12 | 2026-12-25 | Web search | `performance impact algorithm distributed task allocation Zhao Meng Chung IEEE Transactions on Cybernetics CBBA comparison` | 10 | 2 (Zhao 2016; Whitbrook 2018) |
| S2 Task allocation methods | 13 | 2026-12-25 | Web search | `asynchronous consensus based bundle algorithm ACBBA Johnson Ponda Choi How messages convergence` | 10 | 1 (Johnson 2011) + 2 preprints |
| S2 Task allocation methods | 14 | 2026-12-25 | Semantic Scholar API (search) | 4 title queries (PI, PI rescheduling, CBGA, partial replanning) | 0 (HTTP 429 rate limit) | 0 |
| S2 Task allocation methods | 15 | 2026-12-25 | OpenAlex (search) | same 4 title queries | 0 (rate-limited) | 0 |
| S2 Task allocation methods | 16 | 2026-12-25 | Crossref (bibliographic) | same 4 title queries | 4 of 4 answered (Buckman failed, later found) | 1 (Hunt 2014 CBGA) |
| S2 Task allocation methods | 17 | 2026-12-25 | OpenAlex (DOI abstracts) | 6 DOIs (De Ryck 2022, Zhao 2016, Whitbrook 2018, Hunt 2014, Farinelli 2006, Smith 1980) | 6 | 0 |
| S2 Task allocation methods | 18 | 2026-12-25 | Web search | `"Decentral task allocation for industrial AGV-systems with routing constraints" abstract delegate MAS results` | 10 | 0 |
| S2 Task allocation methods | 19 | 2026-12-25 | Web search | `contract net protocol AGV task allocation manufacturing workshop dynamic` | 10 | 1 (DynCNET → Weyns 2008) + thesis |
| S2 Task allocation methods | 20 | 2026-12-25 | Web search | `consensus-based bundle algorithm warehouse AGV AMR task allocation` | 10 | 0 peer-reviewed (Teck full text located) + 3 preprints |
| S2 Task allocation methods | 21 | 2026-12-25 | Web search | `decentralized control multi-AGV autonomous warehousing Draganjac IEEE Transactions Automation Science Engineering` | 10 | 1 (Draganjac 2016) |
| S2 Task allocation methods | 22 | 2026-12-25 | Crossref (bibliographic) | 8 titles (Weyns 2008, Otte 2020, Dias 2004, Nanjanath 2010, Chopra 2017, De Ryck 2020, Quinton 2023, Chakraa 2023) | 7 (one failed) | 4 (Dias 2004, Nanjanath 2010, Chopra 2017, De Ryck 2020) |
| S2 Task allocation methods | 23 | 2026-12-25 | OpenAlex (DOI, OA locations) | 8 DOIs | 8 | 0 |
| S2 Task allocation methods | 24 | 2026-12-25 | Web search | `Korsah Stentz Dias comprehensive taxonomy multi-robot task allocation iTax pdf` | 10 | 0 |
| S2 Task allocation methods | 25 | 2026-12-25 | Web search | `Otte Kuhlman Sofge "communication limited environments" auction G-Prim sequential single-item packet loss robots results` | 10 | 0 |
| S2 Task allocation methods | 26 | 2026-12-25 | Web search | `Lagoudakis Markakis Kempe Keskinocak Koenig Tovey auction-based multi-robot routing RSS 2005 MiniSum factor two optimal` | 10 | 1 (Lagoudakis 2005) |
| S2 Task allocation methods | 27 | 2026-12-25 | Web search | `Koenig Tovey Lagoudakis "power of sequential single-item auctions" agent coordination AAAI` | 10 | 1 (Koenig 2006) |
| S2 Task allocation methods | 28 | 2026-12-25 | Web search | `Liu Ma Li Koenig task and path planning multi-agent pickup and delivery AAMAS 2019 TA-Hybrid token passing comparison makespan` | 10 | 1 (Liu 2019) |
| S2 Task allocation methods | 29 | 2026-12-25 | Web search | `decentralized multi-agent pickup and delivery token passing communication range real robots warehouse peer-reviewed` | 10 | 1 (Contini 2021) + ECMR lead (Lodigiani, not opened) |
| S2 Task allocation methods | 30 | 2026-12-25 | OpenAlex (DOI abstracts) | 8 DOIs of AGV-specific citing works | 8 | 0 (abstracts for already-counted papers) |
| S2 Task allocation methods | 31 | 2026-12-25 | Crossref (bibliographic) | 8 titles (Buckman 2019, Quinton 2023, Contini 2021, RASTA, ACBBA, Nayak, Ma 2017, Liu 2019) | 6 (2 failed) | 0 |
| S2 Task allocation methods | 32 | 2026-12-25 | Web search | `Gerkey Mataric "Sold!: Auction methods for multirobot coordination" MURDOCH Pioneer robots experiments pdf` | 10 | 0 (known foundational) |
| S2 Task allocation methods | 33 | 2026-12-25 | Crossref (`filter=updates:<DOI>`) | 22 key DOIs (retraction/correction notices) | 0 notices for all that answered; 4 errors, 3 clean on retry | n/a |
| S2 Task allocation methods | 34 | 2026-12-25 | Web search | `market-based task allocation mobile robots intralogistics real robots experiment decentralized versus centralized fleet manager` | 10 | 0 peer-reviewed new |
| S2 Task allocation methods | 35 | 2026-12-25 | Web search | `CBBA agent failure robot loss task reallocation robustness decentralized auction recovery` | 10 | 1 (Buckman 2019) + 1 preprint |
| S2 Task allocation methods | 36 | 2026-12-25 | Crossref (DOI / bibliographic) | 10.1016/j.simpat.2023.102789; Buckman 2019 title | 2 | 0 |
| S2 Task allocation methods | 37 | 2026-12-25 | Web search | `AGV fleet central controller failure decentralized task reallocation wireless outage` | 10 | 1 (Matos 2021, path coordination) + 2 preprints |
| S2 Task allocation methods | 38 | 2026-12-25 | Crossref (DOI) | 10.3390/robotics10020055 | 1 | 0 |
| S2 Task allocation methods | 39 | 2026-12-25 | Web search | `sequential single-item auction AGV dispatching optimality gap centralized MILP benchmark` | 10 | **0** |
| S2 Task allocation methods | 40 | 2026-12-25 | Web search | `token passing task allocation real AGV deployment communication loss lifelong pickup delivery robustness` | 10 | **0** → **stop rule met** |
| S3 Breakdown reallocation | 1 | 2026-12-25 | OpenAlex API | AGV breakdown rescheduling | failed (rate-limited) | 0 |
| S3 Breakdown reallocation | 2 | 2026-12-25 | Semantic Scholar API | AGV breakdown rescheduling | failed (HTTP 429) | 0 |
| S3 Breakdown reallocation | 3 | 2026-12-25 | Crossref API (query) | AGV breakdown rescheduling flexible manufacturing | 20 shown (857,982 loose matches) | 1 (RCIM 2006 local rescheduling for decentralized AGVs, not opened) |
| S3 Breakdown reallocation | 4 | 2026-12-25 | WebSearch | AGV breakdown rescheduling flexible manufacturing system | 10 | 3 (Yao 2020; Zhang 2023; Tang 2026) |
| S3 Breakdown reallocation | 5 | 2026-12-25 | WebSearch | multi-robot task allocation robot failures reallocation | 10 | 3 (Faruq; Stancliff; Mayya) + 1 preprint |
| S3 Breakdown reallocation | 6 | 2026-12-25 | WebSearch | ALLIANCE architecture fault tolerant multirobot cooperation Parker | 10 | 1 (Parker 1998) |
| S3 Breakdown reallocation | 7 | 2026-12-25 | WebSearch | auctions multi-robot task allocation communication limited environments Otte | 10 | 2 (Otte 2020; Bapat et al. 2022 IEEE Access, not opened) |
| S3 Breakdown reallocation | 8 | 2026-12-25 | WebSearch | robust multirobot coordination dynamic environments robot death communication failure TraderBots | 10 | 1 (Dias 2004) |
| S3 Breakdown reallocation | 9 | 2026-12-25 | WebSearch | autonomous mobile robot warehouse robot breakdown task reassignment | 10 | 0 (forum and patents only) |
| S3 Breakdown reallocation | 10 | 2026-12-25 | Crossref API (title lookups) | ALLIANCE...; Robust multirobot coordination...; Auctions for MRTA...; Consensus-based decentralized auctions...; Sold!... | 3 rows each | 2 (Otte MRS 2017; Raja et al. 2022) |
| S3 Breakdown reallocation | 11 | 2026-12-25 | WebSearch | "AGV breakdown" dynamic scheduling machines and AGVs simulation | 10 | 2 (Loughborough AGV reliability line; digital-twin dynamic AGV scheduling, not opened) |
| S3 Breakdown reallocation | 12 | 2026-12-25 | WebSearch | AGV failure rush order dynamic rescheduling multiple disruptions | 10 | 2 (Olaizola review; Appl. Sci. 2023 delay matrix, not opened) + 1 preprint |
| S3 Breakdown reallocation | 13 | 2026-12-25 | WebSearch | decentralized AGV control communication loss central fleet manager single point of failure | 10 | 3 (Draganjac 2016; Logistics Research 2020 survey, not opened; MDPI Logistics 2025, not opened) + 1 preprint |
| S3 Breakdown reallocation | 14 | 2026-12-25 | Crossref API (title lookups) | 8 titles (Nanjanath; Mayya; Stancliff; Carlson; Fragapane; Zhang; Draganjac; Faruq) | 2 rows each | 3 (Nanjanath 2010; Carlson 2005; Fragapane 2021) |
| S3 Breakdown reallocation | 15 | 2026-12-25 | WebSearch | holonic control AGV breakdown flexible manufacturing reactivity experiment | 10 | 1 (ADACOR, snippet) |
| S3 Breakdown reallocation | 16 | 2026-12-25 | WebSearch | digital twin AGV fault rescheduling workshop | 10 | 2 (Appl. Sci. 2023 13(3):1762; NSF-hosted digital-twin rerouting, not opened) |
| S3 Breakdown reallocation | 17 | 2026-12-25 | WebSearch | robotic mobile fulfillment system robot failures performance | 10 | 0 (+1 preprint) |
| S3 Breakdown reallocation | 18 | 2026-12-25 | WebSearch | Nanjanath Gini repeated auctions robust task execution robot team failures | 10 | 0 |
| S3 Breakdown reallocation | 19 | 2026-12-25 | WebSearch | "Resilient task allocation in heterogeneous multi-robot systems" Mayya Kumar arXiv | 10 | 1 (Notomista et al. resilient energy-aware allocation, T-RO, not opened) |
| S3 Breakdown reallocation | 20 | 2026-12-25 | WebSearch | Carlson Murphy "How UGVs physically fail in the field" mean time between failures | 10 | 0 |
| S3 Breakdown reallocation | 21 | 2026-12-25 | WebSearch | Weyns Holvoet AGV transportation system decentralized field-based task assignment Egemin | 10 | 2 (Weyns 2008; De Ryck 2022) |
| S3 Breakdown reallocation | 22 | 2026-12-25 | WebSearch | automated container terminal AGV failure rescheduling | 10 | 2 (Lienert 2019; TRID AGV-failure terminal record) |
| S3 Breakdown reallocation | 23 | 2026-12-25 | WebSearch | vehicle breakdowns AGV dispatching rules simulation FMS performance | 10 | 1 (scitepress 2016 FMS reliability study, which excludes AGV breakdowns; snippet) |
| S3 Breakdown reallocation | 24 | 2026-12-25 | Crossref API (title lookups) | 6 titles (Lienert; De Ryck; Weyns; moss-growth terminal; De Ryck review; Otte MRS) | 2 rows each (one lookup failed) | 1 (De Ryck 2021 JMS) |
| S3 Breakdown reallocation | 25 | 2026-12-25 | WebSearch (extended) | multi-robot task allocation simultaneous robot failures communication dropouts new task arrivals evaluation | 9 | 2 (Arif & Haider 2024; Verma 2025) + 2 preprints |
| S3 Breakdown reallocation | 26 | 2026-12-25 | WebSearch | intralogistics disruptions systematic review AGV AMR multiple simultaneous disruptions | 10 | 2 (Olaizola 2025 confirmed; Wior 2018) |
| S3 Breakdown reallocation | 27 | 2026-12-25 | WebSearch | AGV fleet management server failure redundancy hot standby vehicles continue offline | 17 | 0 (vendor documents only) |
| S3 Breakdown reallocation | 28 | 2026-12-25 | Crossref API (title lookups) | 4 titles (Olaizola; Arif; Wior; Verma) | 2 rows each | 0 |
| S3 Breakdown reallocation | 29 | 2026-12-25 | Semantic Scholar API, forward citations | citations of Dias 2004 (146 returned), Otte 2020 (180), Lienert 2019 (8), keyword-filtered | 26 filtered rows shown | 4 (Bossens 2022; Khalastchi & Kalech 2019 FDD survey, not opened; Ogorelysheva 2026; RAIIC 2023 multi-UAV single point of failure, not opened) + 1 preprint |
| S3 Breakdown reallocation | 30 | 2026-12-25 | Semantic Scholar API | AGV breakdown task reallocation / fault tolerant task allocation automated guided vehicles / AGV fleet communication failure task allocation | all failed (HTTP 429) | 0 |
| S3 Breakdown reallocation | 31 | 2026-12-25 | OpenAlex API | AGV breakdown task reallocation (failed); fault tolerant task allocation automated guided vehicles (failed); AGV communication failure decentralized task allocation | 25 shown of 1,180 (third query) | 3 (Yan 2018 RESS; Chakraa 2023 RAS review, not opened; Energies 2022 AGV risk review, not opened) |
| S3 Breakdown reallocation | 32 | 2026-12-25 | WebSearch | Yan Dunnett Jackson multi-AGV system reliability Petri net failure maintenance optimisation | 10 | 1 (RAMS 2019 failure-rate assumption; 2017 IJAMT) |
| S3 Breakdown reallocation | 33 | 2026-12-25 | WebSearch | Otte Kuhlman Sofge G-Prim auction message loss probability robots tasks results | 10 | 0 |
| S3 Breakdown reallocation | 34 | 2026-12-25 | WebSearch | AGV system communication interruption wireless outage simulation throughput loss vehicles stop | 10 | 1 (Bae 2025 ICTC) |
| S3 Breakdown reallocation | 35 | 2026-12-25 | WebSearch | autonomous mobile robots intralogistics resilience demand surge robot breakdown simulation study | 10 | 1 (Goutham & Stockar, later confirmed ACC 2024) |
| S3 Breakdown reallocation | 36 | 2026-12-25 | WebSearch | Hu Jia He Fu Liu 2020 deep reinforcement learning AGVs real-time scheduling mixed rule breakdown | 10 | 1 (Hu C. et al. IJCNN 2023) |
| S3 Breakdown reallocation | 37 | 2026-12-25 | WebSearch | "Performance Availability Analysis of Autonomous Intralogistic Systems" | 10 | 0 (Karakaya & Hegmanns 2015: collisions, not failures) |
| S3 Breakdown reallocation | 38 | 2026-12-25 | WebSearch | dynamic flexible job shop AGV breakdown new job insertion deep reinforcement learning rescheduling | 10 | 0 |
| S3 Breakdown reallocation | 39 | 2026-12-25 | WebSearch | consensus-based bundle algorithm agent failure replanning lost agent tasks reassignment | 10 | 0 for failures (CBBA partial replanning covers new tasks only) |
| S3 Breakdown reallocation | 40 | 2026-12-25 | WebSearch | dynamic material handling AGV vehicle breakdowns new tasks reinforcement learning Hu Liu Yao journal | 10 | 0 (+1 preprint) |
| S3 Breakdown reallocation | 41 | 2026-12-25 | OpenAlex API | robot failure communication failure task allocation combined disruptions multi-robot | failed (rate-limited) | 0 |
| S3 Breakdown reallocation | 42 | 2026-12-25 | OpenAlex API | AGV breakdown communication failure order surge simulation | 20 shown of 113 | 1 (Webb 2026 IJAMT) |
| S3 Breakdown reallocation | 43 | 2026-12-25 | OpenAlex API | ADACOR holonic disturbance recovery AGV | 20 shown of 24 | 0 |
| S3 Breakdown reallocation | 44 | 2026-12-25 | WebSearch | AMR breakdown demand change scenarios rescheduling shop floor communication integrity | 10 | 0 |
| S3 Breakdown reallocation | 45 | 2026-12-25 | Crossref API (query) | AGV failure network outage decentralized task reallocation warehouse robots | failed twice (non-JSON response) | 0 |
| S3 Breakdown reallocation | 46 | 2026-12-25 | WebSearch | AGV fleet central controller outage peer-to-peer task reallocation experiment | 10 | 1 (Grosset 2024 ICA) |
| S3 Breakdown reallocation | 47 | 2026-12-25 | WebSearch | Grosset Fougères autonomous industrial vehicles dynamic task reallocation breakdown V2X | 10 | 0 |
| S3 Breakdown reallocation | 48 | 2026-12-25 | WebSearch | decentralized multi-agent AGV task reallocation vehicle breakdown warehouse simulation 2025 | 10 | 0 → STOP |
| S4 Order spikes | C1 | 2026-12-25 | Crossref | dynamic policies resource reallocation robotic mobile fulfillment time-varying demand | 3 | 3 (Lamballais 2022; Duan 2021; Schaefer 2021) |
| S4 Order spikes | C2 | 2026-12-25 | OpenAlex search | dynamic policies resource reallocation robotic mobile fulfillment time-varying demand | 0 (HTTP 429) | 0 |
| S4 Order spikes | C3 | 2026-12-25 | Semantic Scholar search | lifelong multi-agent path finding online pickup delivery | 0 (HTTP 429) | 0 |
| S4 Order spikes | C4 | 2026-12-25 | Crossref | AGV dispatching dynamic order arrival | 0 (HTTP 429), rerun: 6 of 1,448,013 | 0 |
| S4 Order spikes | C5 | 2026-12-25 | Crossref | autonomous mobile robot task allocation dynamic orders warehouse | 8 of 2,216,904 | 0 |
| S4 Order spikes | C6 | 2026-12-25 | Crossref | robotic mobile fulfillment system time-varying demand | 8 of 6,246,784 | 0 (2 SSRN preprints logged) |
| S4 Order spikes | C7 | 2026-12-25 | Crossref | AGV dispatching rules peak demand simulation | 8 of 1,389,096 | 1 (Singh et al. WSC 2023) |
| S4 Order spikes | C8 | 2026-12-25 | Crossref | multi-agent pickup and delivery online lifelong | 8 of 3,719,663 | 1 (Ma et al. 2017) |
| S4 Order spikes | C9 | 2026-12-25 | Crossref | decentralized task allocation AGV auction | 8 of 417,810 | 0 |
| S4 Order spikes | C10 | 2026-12-25 | Crossref | order surge warehouse robots | 8 of 690,136 | 0 |
| S4 Order spikes | C11 | 2026-12-25 | Crossref | AGV real-time scheduling reinforcement learning dynamic tasks | 8 of 6,124,525 | 0 |
| S4 Order spikes | W1 | 2026-12-25 | Web search | AGV dispatching dynamic order arrival peak demand simulation | 10 | 1 (Zhang, Liu & Peng WSC 2023); preprints logged |
| S4 Order spikes | W2 | 2026-12-25 | Web search | robotic mobile fulfillment system time-varying order arrival rate peak | 10 | 0 (Lamballais thesis = non-evidence) |
| S4 Order spikes | W3 | 2026-12-25 | Web search | lifelong multi-agent pickup and delivery task frequency token passing centralized comparison | 10 | 1 (Contini & Farinelli 2021) |
| S4 Order spikes | W4 | 2026-12-25 | Web search | centralized versus decentralized AGV control comparison throughput simulation warehouse | 10 | 2 (De Ryck 2020 survey; Teck 2023) |
| S4 Order spikes | S1 | 2026-12-25 | Semantic Scholar batch | DOI batch (10 DOIs) | 0 (HTTP 429) | 0 |
| S4 Order spikes | C12 | 2026-12-25 | Crossref | AGV dispatching dynamic order arrival (rerun of C4) | 6 of 1,448,013 | 0 |
| S4 Order spikes | C13 | 2026-12-25 | Crossref | performance evaluation dynamic scheduling approaches vehicle-based internal transport | 6 of 13,602,387 | 1 (Le-Anh et al. 2010) |
| S4 Order spikes | C14 | 2026-12-25 | Crossref | on-line dispatching rules vehicle-based internal transport | 6 of 8,875,317 | 1 (Le-Anh & De Koster 2005) |
| S4 Order spikes | C15 | 2026-12-25 | Crossref | planning and control of autonomous mobile robots for intralogistics | 6 of 4,294,737 | 1 (Fragapane 2021) |
| S4 Order spikes | C16 | 2026-12-25 | Crossref | warehousing in the e-commerce era survey | 6 of 1,245,197 | 1 (Boysen 2019, not opened) |
| S4 Order spikes | C17 | 2026-12-25 | Crossref | robotized and automated warehouse systems review | 6 of 12,394,784 | 1 (Azadeh 2019) |
| S4 Order spikes | W5 | 2026-12-25 | Web search | Malus Kozjek Vrabič real-time order dispatching autonomous mobile robots multi-agent reinforcement learning results | 10 | 0 |
| S4 Order spikes | W6 | 2026-12-25 | Web search | decentralized auction AGV dynamic task arrival compared centralized warehouse simulation throughput | 10 | 3 (De Ryck 2021; De Ryck 2022; Xin 2024) |
| S4 Order spikes | W7 | 2026-12-25 | Web search | Contini Farinelli coordination approaches multi-item pickup and delivery logistic scenarios task arrival | 10 | 0 |
| S4 Order spikes | W8 | 2026-12-25 | Web search | e-commerce warehouse real order data hourly arrival pattern robots peak Double 11 | 10 | 1 (Zhen et al. 2023); SOAR preprint logged |
| S4 Order spikes | C18 | 2026-12-25 | Crossref | efficient multi-agent approach order picking robot scheduling robotic mobile fulfillment system Teck | 3 of 606,974 | 0 (venue lookup) |
| S4 Order spikes | C19 | 2026-12-25 | Crossref | measures of dynamism and urgency in logistics | 3 of 381,367 | 1 (Van Lon et al. 2016) |
| S4 Order spikes | C20 | 2026-12-25 | Crossref | auction-based approach control automated warehouses smart vehicles | 3 of 11,937,467 | 1 (Basile et al. 2019, not opened) |
| S4 Order spikes | C21 | 2026-12-25 | Crossref | adaptive and distributed algorithms vehicle routing stochastic dynamic environment | 3 of 3,978,925 | 1 (Pavone et al. 2011) |
| S4 Order spikes | C22 | 2026-12-25 | Crossref | characterization of automatic guided vehicle dispatching rules | 3 of 2,180,750 | 1 (Egbelu & Tanchoco 1984) |
| S4 Order spikes | C23 | 2026-12-25 | Crossref | decentral task allocation industrial AGV-systems routing constraints | 3 of 6,143,746 | 0 (both De Ryck papers already found in W6) |
| S4 Order spikes | W9 | 2026-12-25 | Web search | "Performance evaluation for Robotic Mobile Fulfillment Systems with time-varying arrivals" abstract | 10 | 0 |
| S4 Order spikes | W10 | 2026-12-25 | Web search | "Real-time order dispatching for a fleet of autonomous mobile robots using multi-agent reinforcement learning" abstract | 10 | 0 (preprints logged) |
| S4 Order spikes | W11 | 2026-12-25 | Web search | "Deep reinforcement learning based AGVs real-time scheduling with mixed rule" makespan delay ratio results | 10 | 0 |
| S4 Order spikes | W12 | 2026-12-25 | Web search | AGV fleet dispatching rush orders burst arrivals non-homogeneous Poisson simulation intralogistics | 10 | 0 |
| S4 Order spikes | O1 | 2026-12-25 | OpenAlex cites | filter=cites:W3199522953 (Lamballais 2022) | 40 of 68 | 4 (Jiao 2022; Zhang 2024; Dudin 2024; Kim 2026; title level) |
| S4 Order spikes | O2 | 2026-12-25 | OpenAlex cites | filter=cites:W2581275122 (Van Lon & Holvoet 2017) | 21 of 21 | 1 (Kazakova & Sukthankar 2020, marginal) |
| S4 Order spikes | W13 | 2026-12-25 | Web search | "Robotic warehouse systems considering dynamic priority" Transportation Research Part E abstract | 10 | 0 (abstract retrieval) |
| S4 Order spikes | W14 | 2026-12-25 | Web search | Allgor Cezik Chen algorithm robotic picking Amazon fulfillment centers INFORMS Journal on Applied Analytics | 10 | 1 (Allgor et al. 2023) |
| S4 Order spikes | W15 | 2026-12-25 | Web search | consensus-based bundle algorithm dynamic task arrival warehouse robots replanning comparison centralized | 10 | 0 peer-reviewed (CBBA-PR, venue unverified → Preprints) |
| S4 Order spikes | W16 | 2026-12-25 | Web search | multi-agent pickup and delivery task release frequency throughput decentralized PIBT token passing evaluation | 10 | 1 (Okumura et al. 2019) |
| S4 Order spikes | W17 | 2026-12-25 | Web search | Malus Kozjek Vrabič CIRP Annals 2020 multi-agent reinforcement learning AMR order dispatching compared dispatching rules | 10 | 0 |
| S4 Order spikes | W18 | 2026-12-25 | Web search | time-varying demand AGV fleet sizing peak hours simulation dispatching manufacturing warehouse | 10 | 1 (Aziez et al., healthcare AGVs; working paper) |
| S4 Order spikes | W19 | 2026-12-25 | Web search | autonomous mobile robots order picking dynamic order arrival peak workload simulation decentralized control comparison | 10 | 1 (D'urso et al. 2023) |
| S4 Order spikes | W20 | 2026-12-25 | Web search | survey AGV scheduling dispatching dynamic environment review 2023 2024 online task arrival | 10 | **0** |
| S4 Order spikes | W21 | 2026-12-25 | Web search | nearest idle vehicle dispatching rule heavy load versus optimization AGV waiting time gap utilization | 10 | **0** (De Koster et al. 2004 already found via backward refs of Le-Anh 2010) |
| S4 Order spikes | C24 | 2026-12-25 | Crossref | Testing and classifying vehicle dispatching rules in three real-world settings | 0 (HTTP 429), resolved by DOI lookup | 0 |
| S4 Order spikes | C25 | 2026-12-25 | Crossref | fleet sizing and routing of healthcare automated guided vehicles synchronization dynamic demands | 0 (HTTP 429) | 0 |
| S4 Order spikes | C26 | 2026-12-25 | Crossref | distributed multi-robot equitable partitioning algorithm allocation warehouse picking | 3 of 2,922,795 | 0 (venue lookup for D'urso) |
| S5 Factory networks | 1 | 2026-12-25 | WebSearch (standard) | AGV Wi-Fi roaming handover time measurement factory | 10 | 4 (Bae 2025; Bang 2025; Arendt 2025; Fink EW 2021) |
| S5 Factory networks | 2 | 2026-12-25 | WebSearch | private 5G AGV handover interruption time measured industrial campus | 10 | 2 (Sossalla 2022; Lackner 2024) |
| S5 Factory networks | 3 | 2026-12-25 | WebSearch | Candell NIST industrial wireless radio propagation measurements | 10 | 2 gov (NIST TN 1951; TN 1941 + dataset) |
| S5 Factory networks | 4 | 2026-12-25 | WebSearch | mobile robot Wi-Fi link outage duration measurement deployment | 10 | 4 (Haxhibeqiri 2018; Pandey 2022; O'Brien 2025; Pound 2019) |
| S5 Factory networks | 5 | 2026-12-25 | WebSearch | Wi-Fi 6 industrial handover latency measurements Nokia Aalborg 802.11r | 10 | 1 (Fink WCNC 2022) |
| S5 Factory networks | 6 | 2026-12-25 | WebSearch | 5G campus network measurement mobile robot latency handover Rischke | 10 | 2 (Rischke 2021; Natmeladze 2025) |
| S5 Factory networks | 7 | 2026-12-25 | WebSearch | Sossalla Rischke "Private 5G Solutions for Mobile Industrial Robots" handover | 10 | 0 |
| S5 Factory networks | 8 | 2026-12-25 | WebSearch | Haxhibeqiri Wi-Fi mobile robots factory roaming measurements | 10 | 0 |
| S5 Factory networks | 9 | 2026-12-25 | WebSearch | IEEE 802.11s mesh mobile robots experimental evaluation industrial | 10 | 0 peer-reviewed opened (Jarchlo snippet; preprints) |
| S5 Factory networks | 10 | 2026-12-25 | WebSearch | 5G standalone private network handover interruption time measurement experimental | 10 | 0 (cross-border roaming paper; not factory) |
| S5 Factory networks | 11 | 2026-12-25 | WebSearch | Lackner Hermann Kuhn Palm 5G handover mobile robots measurement | 10 | 0 |
| S5 Factory networks | 12 | 2026-12-25 | WebSearch | Ansari "Performance of 5G Trials for Industrial Automation" Electronics 2022 | 10 | 1 (Ansari 2022) |
| S5 Factory networks | 13 | 2026-12-25 | WebSearch | Mishra Shin Arbaugh empirical analysis IEEE 802.11 MAC layer handoff process latency | 10 | 1 (Mishra 2003, foundational) |
| S5 Factory networks | 14 | 2026-12-25 | WebSearch | Chiavassa Scanzio Cena Wi-Fi moving equipment industrial roaming WFCS 2025 | 17 | 0 |
| S5 Factory networks | 15 | 2026-12-25 | WebSearch | 802.11r fast BSS transition measured roaming delay experimental testbed milliseconds | 10 | 0 |
| S5 Factory networks | 16 | 2026-12-25 | WebSearch | 5G mobile robot AGV handover latency spike measured factory testbed n78 | 10 | 0 |
| S5 Factory networks | 17 | 2026-12-25 | WebSearch | sidelink measurements industrial AGV device-to-device experimental factory | 10 | 1 (Hernangómez 2024) |
| S5 Factory networks | 18 | 2026-12-25 | WebSearch | multi-robot ad hoc network experimental measurements packet delivery range indoor robots | 10 | 1 (Hsieh 2008, snippet) |
| S5 Factory networks | 19 | 2026-12-25 | WebSearch | 3GPP TR 38.901 indoor factory InF channel model measurements Jaeckel industrial 3.7 GHz | 10 | 1 (Schmieder 2020) |
| S5 Factory networks | 20 | 2026-12-25 | WebSearch | communication-aware multi-robot connectivity maintenance real robot experiments measured signal strength | 10 | 0 peer-reviewed (Yang 2024 preprint) |
| S5 Factory networks | 21 | 2026-12-25 | WebSearch | Tardioli real-time wireless multi-hop protocol robots tunnel experiments latency | 10 | 1 (Tardioli JFR 2019) |
| S5 Factory networks | 22 | 2026-12-25 | WebSearch | Fré Erman Di Martino data shower Wi-Fi 4 Wi-Fi 6 5G SA production assembly lines measurements | 10 | 1 (Fré 2023, title only) |
| S5 Factory networks | 23 | 2026-12-25 | WebSearch | Kampen Fojcik Cupek Stoj requirements wireless networks AGV communication industry measurements | 10 | 1 (Kampen 2021) |
| S5 Factory networks | 24 | 2026-12-25 | WebSearch | UWB robot-to-robot communication ranging measured warehouse multi-robot experimental | 10 | 0 (all preprints) |
| S5 Factory networks | 25 | 2026-12-25 | WebSearch (extended) | industrial private 5G handover mobile robot measured interruption user plane milliseconds IEEE | 9 | 1 (Sathya 2026, vendor) |
| S5 Factory networks | 26 | 2026-12-25 | WebSearch | roaming time 802.11k 802.11v 802.11r measured mobile robot industrial Wi-Fi experiment | 10 | 1 (Sudhakaran WFCS 2023) |
| S5 Factory networks | 27 | 2026-12-25 | WebSearch | Cena Scanzio Valenzano Wi-Fi seamless redundancy experimental industrial mobile | 10 | 0 used (Cena TII 2018, static, snippet; preprint) |
| S5 Factory networks | 28 | 2026-12-25 | WebSearch | IEEE 802.15.4 TSCH mobile nodes AGV industrial experimental handover packet delivery | 10 | 0 (preprints; Pettorali TMC 2024 snippet only) |
| S5 Factory networks | 29 | 2026-12-25 | WebSearch | Ohori Itaya Kojima wireless link quality AGV factory measurement WPMC | 10 | 0 used (Ohori WPMC 2021 record only) |
| S5 Factory networks | 30 | 2026-12-25 | WebSearch | Tanghe industrial indoor channel large-scale temporal fading 900 2400 5200 MHz path loss | 10 | 1 (Tanghe 2008, foundational) |
| S5 Factory networks | 31 | 2026-12-25 | WebSearch | AGV Wi-Fi disconnection factory logs Paek Hyundai 2026 | 14 | 0 |
| S5 Factory networks | 32 | 2026-12-25 | WebSearch | warehouse autonomous mobile robots Wi-Fi connectivity loss statistics fleet measurement study | 10 | 0 |
| S5 Factory networks | A1 | 2026-12-25 | Semantic Scholar API | DOI:10.1155/2018/3918302 (metadata, OA link) | 1 | 0 (located full text) |
| S5 Factory networks | A2 | 2026-12-25 | OpenAlex API | doi:10.1155/2018/3918302 | 1 | 0 |
| S5 Factory networks | A3 | 2026-12-25 | OpenAlex API | search=AGV communication sensor measurement datasets | not parsed (free-budget notice) | 0 |
| S5 Factory networks | A4 | 2026-12-25 | arXiv API | id_list=2301.03364 | 1 | 0 (confirmed IEEE ComMag version) |
| S5 Factory networks | A5 | 2026-12-25 | Crossref API | DOI lookups for ISCC 2022, IEEE Access 2021, Electronics 2022, WiMob 2021, ComMag 2024 | 5 (2 rate-limited) | 0 |
| S5 Factory networks | A6 | 2026-12-25 | Crossref API | title queries: Pound; Bluetooth mesh logistics; Tardioli tunnels; Pandey Wi-Fi robots; Schmieder EuCAP | 2 per query (2 rate-limited) | 0 (venue confirmation) |
| S5 Factory networks | A7 | 2026-12-25 | Crossref API | retraction and update checks for 24 DOIs (listed in the records) | 24 | 0 |
| S5 Factory networks | A8 | 2026-12-25 | Semantic Scholar API | forward citations of 10.1155/2018/3918302 | 28 | 1 (Poberezkin 2022) |
| S5 Factory networks | A9 | 2026-12-25 | Semantic Scholar API | forward citations of 10.1109/WCNC51071.2022.9771995 | 8 | 2 (Segura 2024; Kabacı 2025) |
| S5 Factory networks | A10 | 2026-12-25 | Semantic Scholar API | DOI lookups: ACCESS.2024.3404870, ACCESS.2025.3587452, ACCESS.2026.3680727 (ns-3 [SIM]), s10015-022-00792-5, s13638-026-02590-0 ([SIM]) | 5 | 0 further |
| S6 Allocation under poor communication | 1 | 2026-12-25 | Crossref API (DOI + reference list) | `10.1007/s10514-019-09828-5` | 1 record + 53 refs | 1 (Otte 2020); refs gave Choi 2009, Dias 2004, Dionne 2007, Otte MRS 2017 |
| S6 Allocation under poor communication | 2 | 2026-12-25 | Semantic Scholar API | `DOI:10.1007/s10514-019-09828-5` | 1 | 0 (abstract elided, status CLOSED) |
| S6 Allocation under poor communication | 3 | 2026-12-25 | Crossref API query.bibliographic | `Experimental comparison of decentralized task allocation algorithms under imperfect communication` (rows=5) | 5 | 1 (Nayak 2020) + 1 preprint (Hasibuzzaman) |
| S6 Allocation under poor communication | 4 | 2026-12-25 | Crossref API query.bibliographic | `Distributed task allocation very low communication Bapat IEEE Access` (rows=5) | 5 | 3 (Bapat 2022, CoLoSSI 2024, Raja 2022) |
| S6 Allocation under poor communication | 5 | 2026-12-25 | OpenAlex API (DOI) | the three seed DOIs | 3 | 0 (OA status, retraction flags) |
| S6 Allocation under poor communication | 6 | 2026-12-25 | Google-backed WebSearch | `Bapat "Distributed Task Allocation Algorithms for Multi-Agent Systems With Very Low Communication"` | 10 | 0 (full-text location) |
| S6 Allocation under poor communication | 7 | 2026-12-25 | WebSearch | `Otte Kuhlman Sofge auctions communication limited environments pdf` | 10 | 0 |
| S6 Allocation under poor communication | 8 | 2026-12-25 | WebSearch | `"Experimental Comparison of Decentralized Task Allocation Algorithms Under Imperfect Communication"` | 10 | 1 (Rantanen SECON 2019) + 1 preprint |
| S6 Allocation under poor communication | 9 | 2026-12-25 | WebSearch | `"Multi-robot task allocation with auctions in harsh communication environments" Otte` | 10 | 1 (Otte MRS 2017) + 1 preprint |
| S6 Allocation under poor communication | 10 | 2026-12-25 | WebSearch | `Rantanen "Decentralized task allocation in lossy networks" ACBBA redundant assignments` | 10 | 1 (Rantanen SAM 2018 + slides) |
| S6 Allocation under poor communication | 11 | 2026-12-25 | WebSearch | `consensus-based bundle algorithm robustness packet loss task conflicts` | 10 | 0 peer-reviewed (preprints only) |
| S6 Allocation under poor communication | 12 | 2026-12-25 | Crossref API query.bibliographic | `Performance of the Asynchronous Consensus Based Bundle Algorithm in Lossy Network Environments` | 3 | 0 (DOI confirmed) |
| S6 Allocation under poor communication | 13 | 2026-12-25 | Crossref API query.bibliographic | `Decentralized task allocation in lossy networks: A simulation study` | error (non-JSON) | 0 |
| S6 Allocation under poor communication | 14 | 2026-12-25 | Semantic Scholar API | `DOI:10.1109/SAHCN.2019.8824898` | 1 | 0 (abstract obtained) |
| S6 Allocation under poor communication | 15 | 2026-12-25 | OpenAlex API (DOI, abstracts) | Otte 2020, Otte MRS 2017, Rantanen SAM 2018, Nayak 2020 | 4 | 0 |
| S6 Allocation under poor communication | 16 | 2026-12-25 | WebSearch (extended) | `"G-Prim" auction "communication" Otte Autonomous Robots 2020 lossy "repeated" abstract` | 9 | 0 (found author manuscript) |
| S6 Allocation under poor communication | 17 | 2026-12-25 | OpenAlex API | `filter=cites:W2997111539` (citing Nayak) | 85 | 7 (Cao 2023, Verma 2025, ACALM 2025, Drones 2024, J Supercomp 2024, ICCA 2024, AIAA 2026) + 4 preprints |
| S6 Allocation under poor communication | 18 | 2026-12-25 | OpenAlex API | `filter=cites:W4312360021` (citing Bapat) | 13 | 2 (Attrition-aware RA-L 2024; Information 2026), titles only |
| S6 Allocation under poor communication | 19 | 2026-12-25 | OpenAlex API | `filter=cites:W2914661444` (citing Otte) | 200 of 211 | about 11 (Rachmut IJCAI 2023, Bramblett Frontiers 2023, Aydın TCST 2023, Chen JACIII 2023, OL-CBBA 2023, Wang RAIIC 2023, RA-L 2024 temporal logic, TIE 2023 gossip, Santos Robotica 2026, LNCS 2022 connectivity auction, IROS 2024 epistemic replanning) |
| S6 Allocation under poor communication | 20 | 2026-12-25 | OpenAlex API search | `task allocation network partition reconnection conflict robots` | 12 (of 151) | 0 |
| S6 Allocation under poor communication | 21 | 2026-12-25 | OpenAlex API search | `multi-robot task allocation intermittent communication` | 12 (of 8662) | 1 (Da Silva IROS 2024) |
| S6 Allocation under poor communication | 22 | 2026-12-25 | OpenAlex API search | `consensus-based bundle algorithm message loss` | rate-limited (twice) | n/a |
| S6 Allocation under poor communication | 23 | 2026-12-25 | OpenAlex API search | `market-based multirobot coordination communication failures robustness` | rate-limited (twice) | n/a |
| S6 Allocation under poor communication | 24 | 2026-12-25 | OpenAlex API search | `AGV fleet decentralized task allocation communication failure` | rate-limited (twice) | n/a |
| S6 Allocation under poor communication | 25 | 2026-12-25 | WebSearch | `"Empirical Study on Multi-Robot Task Allocation Under Communication Range Restrictions"` | 10 | 3 (Bai TSMC 2022, Lujak & Giordani 2011, Mosteo ICRA 2008) + preprints |
| S6 Allocation under poor communication | 26 | 2026-12-25 | WebSearch | `"Comparison of Distributed Task Allocation Algorithms Considering Non-Ideal Communication Factors"` | 10 | 0 (Cao already found) |
| S6 Allocation under poor communication | 27 | 2026-12-25 | Semantic Scholar API (batch) | 15 DOIs | HTTP 429 (twice) | n/a |
| S6 Allocation under poor communication | 28 | 2026-12-25 | OpenAlex API (DOI, abstracts) | 13 forward-citing DOIs | 13 | 0 (abstracts) |
| S6 Allocation under poor communication | 29 | 2026-12-25 | WebSearch (extended) | `decentralized AGV fleet task allocation Wi-Fi communication loss fleet manager failure` | 10 | 1 (Draganjac T-ASE 2016) + 1 preprint |
| S6 Allocation under poor communication | 30 | 2026-12-25 | WebSearch | `multi-robot task allocation network partition merge assignments reconnect duplicate tasks` | 10 | 0 peer-reviewed (Gui and 2112.15282 preprints) |
| S6 Allocation under poor communication | 31 | 2026-12-25 | WebSearch | `Dias Zinck Zlot Stentz "Robust multirobot coordination in dynamic environments" communication failures TraderBots` | 10 | 0 (full-text location for Dias 2004) |
| S6 Allocation under poor communication | 32 | 2026-12-25 | Crossref API query.bibliographic (6 lookups) | Choi/Brunet/How CBBA; Johnson LICA; Ponda connectivity; Mosteo limited range; Lujak & Giordani; Bai/Yan/Ge | 2–3 each (Choi lookup errored) | 2 (Johnson 2016 IEEE CSM tutorial; Ponda JSAC 2012) |
| S6 Allocation under poor communication | 33 | 2026-12-25 | OpenAlex API (DOI) | 11 foundational/key DOIs | 11 | 0 (abstracts, retraction flags) |
| S6 Allocation under poor communication | 34 | 2026-12-25 | WebSearch | `multi-agent pickup and delivery decentralized token passing limited communication range warehouse robots` | 10 | 2 (Ma AAMAS 2017; Contini & Farinelli RAS 2021) |
| S6 Allocation under poor communication | 35 | 2026-12-25 | WebSearch | `AGV system decentralized control communication loss vehicles stop "fleet manager" single point of failure study` | 10 | 1 (Lambert et al. ICRSA 2020, marginal) |
| S6 Allocation under poor communication | 36 | 2026-12-25 | Crossref API query.bibliographic | `decentralized task allocation automated guided vehicles auction` | 8 | 0 |
| S6 Allocation under poor communication | 37 | 2026-12-25 | Crossref API query.bibliographic | `resource management decentralized industrial automated guided vehicle systems` | 8 | 1 (De Ryck 2020) |
| S6 Allocation under poor communication | 38 | 2026-12-25 | Crossref API query.bibliographic | `AGV wireless communication failure fleet robustness decentralized` | 8 | 2 (Tamási & Kis 2021; Marszałek 2023), marginal |
| S6 Allocation under poor communication | 39 | 2026-12-25 | Crossref API query.bibliographic | `autonomous mobile robots intralogistics planning control literature review` | 8 | 1 (Fragapane 2021) |
| S6 Allocation under poor communication | 40 | 2026-12-25 | Crossref API query.bibliographic (3 lookups) | Draganjac decentralized multi-AGV; Ma lifelong MAPD; Contini & Farinelli multi-item | 2 each | 0 (DOIs confirmed) |
| S6 Allocation under poor communication | 41 | 2026-12-25 | Crossref API query.bibliographic (6 lookups) | message expiration (errored, retried); Farinelli token passing; Sariel-Talay MTRP; Dionne DTC (errored, retried); Kantaros intermittent; intermittent rendezvous | 3 each | 3 (Farinelli 2006; Sariel-Talay 2009; Kantaros 2019) |
| S6 Allocation under poor communication | 42 | 2026-12-25 | OpenAlex API (DOI) | Farinelli 2006; Sariel-Talay 2009; Da Silva 2024; Kantaros 2019 | 4 | 0 (abstracts) |
| S6 Allocation under poor communication | 43 | 2026-12-25 | WebSearch | `Gui Latif Parasuraman message expiration multi-robot task allocation disconnection published` | 10 | 0 |
| S6 Allocation under poor communication | 44 | 2026-12-25 | WebSearch | `decentralized task allocation disconnected subteams reconnection consensus conflict resolution timestamps robots partitioned network` | 10 | 0. **Partition strand stopped** (two in a row with no new paper) |
| S6 Allocation under poor communication | 45 | 2026-12-25 | arXiv API | `id_list=2609.13711,2609.06273,2609.19208,2511.12879,2604.06813,2201.02750,2401.10965` | 7 | 0 peer-reviewed (preprint section; 2604.06813 published version identified; 2401.10965 = Lujak et al., Complexity 2020) |
| S6 Allocation under poor communication | 46 | 2026-12-25 | Crossref + OpenAlex (retraction check) | 19 key DOIs (`update-to`, `relation`, `is_retracted`) | 19 | 0. No retraction or correction found |
| S7 Learning and LLM dispatch | W1 | 2026-12-25 | WebSearch (general web search) | survey reinforcement learning AGV scheduling dispatching review | 10 | 1 (Wesselhöft 2022) |
| S7 Learning and LLM dispatch | W2 | 2026-12-25 | WebSearch (general web search) | LLM multi-robot task allocation compared classical planner success rate latency | 10 | 2 (LaMMA-P, LLM-MRS survey) + pp (Kaitha&Yu arXiv, PIP-LLM, NL2HLTL2PLAN) |
| S7 Learning and LLM dispatch | W3 | 2026-12-25 | WebSearch (general web search) | multi-robot task allocation deep reinforcement learning versus CBBA auction comparison | 10 | 2 (learned-bid CBBA → UR 2026; BiG-CAM ICRA 2024) + pp (Deep Auction) |
| S7 Learning and LLM dispatch | W4 | 2026-12-25 | WebSearch (general web search) | Wesselhöft Hinckeldeyn Kreutzfeldt controlling fleets autonomous mobile robots reinforcement learning brief survey Robotics 2022 | 10 | 0 |
| S7 Learning and LLM dispatch | W5 | 2026-12-25 | WebSearch (general web search) | real-time order dispatching fleet autonomous mobile robots multi-agent reinforcement learning CIRP Annals Malus | 10 | 2 (Malus 2020 confirmed; Krnjaic) + pp (2501.08726) |
| S7 Learning and LLM dispatch | W6 | 2026-12-25 | WebSearch (general web search) | deep reinforcement learning AGV dispatching vehicle breakdown disruption robustness | 10 | 3 (Hu IJCNN 2023; Zhang BigData 2020; Singh C&IE 2024) |
| S7 Learning and LLM dispatch | W7 | 2026-12-25 | WebSearch (general web search) | "scalable multi-robot collaboration with large language models" centralized or decentralized ICRA 2024 results | 10 | 2 (Chen ICRA 2024; RoCo) |
| S7 Learning and LLM dispatch | W8 | 2026-12-25 | WebSearch (general web search) | SMART-LLM multi-agent robot task planning IROS 2024 success rate robots | 10 | 1 (SMART-LLM) |
| S7 Learning and LLM dispatch | W9 | 2026-12-25 | WebSearch (general web search) | Malus Kozjek Vrabič order dispatching autonomous mobile robots multi-agent reinforcement learning bidding results | 10 | 0 |
| S7 Learning and LLM dispatch | W10 | 2026-12-25 | WebSearch (general web search) | RTAW attention inspired reinforcement learning multi-robot task allocation warehouse arXiv Agrawal Bedi Manocha | 10 | 1 (RTAW) |
| S7 Learning and LLM dispatch | W11 | 2026-12-25 | WebSearch (general web search) | graph neural network multi-robot task allocation communication failures robustness decentralized learned policy vs auction | 10 | 2 (Goarin RA-L 2024; Goeckner IROS 2024) |
| S7 Learning and LLM dispatch | W12 | 2026-12-25 | WebSearch (general web search) | Goarin Loianno graph neural network decentralized multi-robot goal assignment results Hungarian comparison communication | 10 | 0 |
| S7 Learning and LLM dispatch | W13 | 2026-12-25 | WebSearch (general web search) | deep reinforcement learning versus dispatching rules fair comparison tuned heuristics scheduling benchmark critique | 10 | 0 (job-shop preprints only) |
| S7 Learning and LLM dispatch | W14 | 2026-12-25 | WebSearch (general web search) | "Dispatching AGVs with battery constraints using deep reinforcement learning" results heuristic improvement percent case study | 10 | 0 |
| S7 Learning and LLM dispatch | W15 | 2026-12-25 | WebSearch (general web search) | Paul Ghassemi Chowdhury capsule attention multi-robot task allocation ICRA 2022 results BiG-MRTA comparison generalization | 10 | 2 (CapAM; RAS 2025 extension) |
| S7 Learning and LLM dispatch | W16 | 2026-12-25 | WebSearch (general web search) | large language model AGV fleet dispatching warehouse compared heuristic dispatching rules simulation latency | 10 | 1 (WSC 2023 doctoral abstract, low weight) + pp (PortAgent, LLM heuristic design, Late Autumn) |
| S7 Learning and LLM dispatch | W17 | 2026-12-25 | WebSearch (general web search) | "Auction-Consensus Algorithm with Learned Bidding Scheme for Multi-Robot Systems" | 10 | 0 (already found in W3) |
| S7 Learning and LLM dispatch | W18 | 2026-12-25 | WebSearch (general web search) | reinforcement learning dispatching real-world deployment AMR factory physical robots field test task allocation | 10 | 0 |
| S7 Learning and LLM dispatch | W19 | 2026-12-25 | WebSearch (general web search) | LLM multi-robot task allocation robot failure replanning communication loss evaluation | 10 | 0 + pp (CoMuRoS, REPAIR, event-triggered consensus) |
| S7 Learning and LLM dispatch | W20 | 2026-12-25 | WebSearch (general web search) | multi-AGV task reallocation vehicle failure decentralized reinforcement learning compared central dispatcher | 10 | 1 (MASS 2021 IPF-MARL) |
| S7 Learning and LLM dispatch | W21 | 2026-12-25 | WebSearch (general web search) | learned multi-robot task allocation out-of-distribution generalization unseen fleet size benchmark heuristic baseline | 10 | 2 (SADCHER MRS 2025; RA-L 2025 coalition) |
| S7 Learning and LLM dispatch | W22 | 2026-12-25 | WebSearch (general web search) | AMR fleet order dispatching reinforcement learning outperforms nearest vehicle rule warehouse simulation journal | 10 | 1 (WSC 2019 Li et al.) |
| S7 Learning and LLM dispatch | W23 | 2026-12-25 | WebSearch (general web search) | robot dropout task reallocation learned policy versus market-based auction decentralized comparison | 10 | 0 + pp |
| S7 Learning and LLM dispatch | W24 | 2026-12-25 | WebSearch (general web search) | AGV dispatching policy transfer unseen layout fleet size deep reinforcement learning generalization manufacturing | 10 | 1 (CAC 2025 truck dispatching) |
| S7 Learning and LLM dispatch | W25 | 2026-12-25 | WebSearch (general web search) | multi-agent reinforcement learning AGV dispatching communication loss packet drop robustness evaluation | 10 | 0 (pp only) |
| S7 Learning and LLM dispatch | W26 | 2026-12-25 | WebSearch (general web search) | LLM agents warehouse robot fleet task assignment versus optimization solver benchmark | 10 | 0 (pp only) → **stop rule met (W25, W26)** |
| S7 Learning and LLM dispatch | S1 | 2026-12-25 | Semantic Scholar Graph API (search, limit 25; DOI lookups) | multi-agent reinforcement learning AGV dispatching | 25 (28,595) | 2 (AIITA 2026 LLM-MARL; JIMO 2026 HA-QMIX) + 3 not opened (CASE 2025 later opened as AO; JMSE 2025; EUC 2022) |
| S7 Learning and LLM dispatch | S2 | 2026-12-25 | Semantic Scholar Graph API (search, limit 25; DOI lookups) | deep reinforcement learning AGV scheduling dispatching rules | 25 (1,264) | 1 (ASIM 2025 DRL vs rules, adjacent) |
| S7 Learning and LLM dispatch | S3 | 2026-12-25 | Semantic Scholar Graph API (search, limit 25; DOI lookups) | graph neural network multi-robot task allocation | failed (HTTP 429) | – |
| S7 Learning and LLM dispatch | S4 | 2026-12-25 | Semantic Scholar Graph API (search, limit 25; DOI lookups) | reinforcement learning multi-robot task allocation warehouse | failed (HTTP 429) | – |
| S7 Learning and LLM dispatch | S5 | 2026-12-25 | Semantic Scholar Graph API (search, limit 25; DOI lookups) | large language model multi-robot task allocation | failed (HTTP 429) | – |
| S7 Learning and LLM dispatch | S6 | 2026-12-25 | Semantic Scholar Graph API (search, limit 25; DOI lookups) | multi-agent reinforcement learning autonomous mobile robots order dispatching | failed (HTTP 429) | – |
| S7 Learning and LLM dispatch | S-lookups | 2026-12-25 | Semantic Scholar Graph API (search, limit 25; DOI lookups) | DOI lookups (abstract/TLDR) for 10.1016/j.cirp.2020.04.001, 10.1016/j.cie.2020.106749, 10.1016/j.cie.2023.109678, 10.1109/TASE.2024.3367237 | 4 records | 0 (metadata) |
| S7 Learning and LLM dispatch | O0 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | multi-agent reinforcement learning AGV dispatching (connection test) | failed (rate limit) | – |
| S7 Learning and LLM dispatch | O1 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | graph neural network multi-robot task allocation | 25 (36,495) | 4 (JCISE 2024 CAM; BiG-CAM ICRA 2024 DOI; Goeckner IROS 2024; Chakraa 2023) |
| S7 Learning and LLM dispatch | O2 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | reinforcement learning multi-robot task allocation warehouse | 25 (6,261) | 4 (T-ASE 2024 modular; AAMAS 2025 MRTAgent; DC-MRTA IROS 2022; Orr & Dutta 2023) |
| S7 Learning and LLM dispatch | O3 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | large language model multi-robot task allocation | 25 (64,853) | 6 (ISARC 2026; LLM-MRS survey; LiP-LLM; T-ASE 2026 LLM+DT+IP; IROS 2025 MILP; COHERENT) |
| S7 Learning and LLM dispatch | O4 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | multi-agent reinforcement learning autonomous mobile robots order dispatching | failed (HTTP 429) | – |
| S7 Learning and LLM dispatch | O5 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | reinforcement learning AGV dispatching breakdown | 25 (366) | 1 (Machines 2026 TGRL) |
| S7 Learning and LLM dispatch | O6 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | learning-based task allocation communication loss multi-robot | 25 (50,440) | 1 (FORMICA LNCS 2026, not opened) |
| S7 Learning and LLM dispatch | O7 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | deep reinforcement learning auction multi-robot task allocation | 25 (2,622) | 2 (HIPPO-MAT ICRA 2026; TSMC 2023 MaaRS) |
| S7 Learning and LLM dispatch | O8 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | consensus-based bundle algorithm learning comparison | 25 (25,307) | 3 (UR 2026 learned bidding; Drones 2025 framework; CA-CBBA IEEE Access 2021) |
| S7 Learning and LLM dispatch | O9 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | survey multi-robot task allocation learning | 25 (78,077) | 0 |
| S7 Learning and LLM dispatch | O10 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | AGV dispatching reinforcement learning review | 25 (1,268) | 2 (JMSE 2023 QL-CNP; EJOR 2023 Real2Sim) |
| S7 Learning and LLM dispatch | F1 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | forward citations: filter cites:W3024741627 (Malus 2020), sorted by citations | 25 (87) | 0 relevant primary studies (reviews) |
| S7 Learning and LLM dispatch | F2 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | cites:W4383108566 (RTAW) | 25 (64) | 3 (MAGNNET IV 2025; IoT-J 2025 AGV RL; HIPPO-MAT already found) |
| S7 Learning and LLM dispatch | F3 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | cites:W4392251604 (Goarin 2024) | 25 (60) | 1 (CoLoSSI IEEE Access 2024, not opened) |
| S7 Learning and LLM dispatch | F4 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | cites:W4405787902 (Krnjaic 2024) | 25 (111) | 0 |
| S7 Learning and LLM dispatch | F5 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | cites:W4385488747 (Hu IJCNN 2023) | 7 (7) | 0 (TNNLS 2025 already found) |
| S7 Learning and LLM dispatch | F6 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | cites:W4405787555 (SMART-LLM), title.search:allocation | 24 (24) | 1 (J. Manuf. Syst. 2026 LLM-agent allocation, not opened) |
| S7 Learning and LLM dispatch | L1 | 2026-12-25 | OpenAlex API (search, year > 2014, 25 per page; cites: filters; DOI lookups) | DOI lookups with abstract and is_retracted: 39 DOIs (batch 1) + 8 DOIs (batch 2) | 47 records | metadata only; used for AO marks and RC |
| S7 Learning and LLM dispatch | C0 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | AGV dispatching reinforcement learning (rows = 2, connection test) | 2 | 1 (AIITA 2026, also in S1) |
| S7 Learning and LLM dispatch | C1 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Scalable multi-agent reinforcement learning for warehouse logistics with robotic and human co-workers Krnjaic | 3 | 0 (DOI confirmed) |
| S7 Learning and LLM dispatch | C2 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Constrained reinforcement learning for dynamic material handling Hu Wang Liu Yao | 3 | 1 (TNNLS 2025 ACERL) |
| S7 Learning and LLM dispatch | C3 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | SMART-LLM smart multi-agent robot task planning using large language models | 3 | 1 (LiP-LLM) |
| S7 Learning and LLM dispatch | C4 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | RoCo dialectic multi-robot collaboration with large language models | 3 | 0 |
| S7 Learning and LLM dispatch | C5 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | LaMMA-P generalizable multi-agent long-horizon task allocation and planning | 3 | 0 |
| S7 Learning and LLM dispatch | C6 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | COHERENT collaboration of heterogeneous multi-robot system with large language models | 3 | 0 |
| S7 Learning and LLM dispatch | C7 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | RTAW attention inspired reinforcement learning multi-robot task allocation warehouse | 3 | 0 |
| S7 Learning and LLM dispatch | C8 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Learning scalable policies over graphs for multi-robot task allocation using capsule attention networks | 3 | 0 (RAS 2025 extension also in W15) |
| S7 Learning and LLM dispatch | C9 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Learning scheduling policies for multi-robot coordination with graph attention networks Wang Gombolay | 3 | 1 (Autonomous Robots 2021 HetGAT) |
| S7 Learning and LLM dispatch | C10 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Graph neural network for decentralized multi-robot goal assignment Goarin Loianno | 3 | 0 |
| S7 Learning and LLM dispatch | C11 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | A framework for real-world multi-robot systems running decentralized GNN-based policies | 3 | 1 (Blumenkamp ICRA 2022 DOI) |
| S7 Learning and LLM dispatch | C12 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Dispatching AGVs with battery constraints using deep reinforcement learning Singh Akcay | 3 | 0 |
| S7 Learning and LLM dispatch | C13 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | self-attention-based deep reinforcement learning approach for AGV dispatching systems | 3 | 0 (Wei TNNLS, also S2) |
| S7 Learning and LLM dispatch | C14 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Dynamic dispatching for large-scale heterogeneous fleet via multi-agent deep reinforcement learning | 3 | 0 |
| S7 Learning and LLM dispatch | C15 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Task allocation in mobile robot fleets: a review Meseguer Valenzuela Blanes | 3 | 1 (Jornadas 2023 chapter, not opened) |
| S7 Learning and LLM dispatch | C16 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | An auction-based coordination strategy for task-constrained multi-agent stochastic planning with submodular rewards Liu Shin Tsourdos | 3 | 0 (no published version found) |
| S7 Learning and LLM dispatch | C17 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Integrating AI and simulation for intelligent material handling Bhattathiri Winter Simulation Conference 2023 | 3 | 0 (not in Crossref) |
| S7 Learning and LLM dispatch | C18 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Comparative analysis of centralized and distributed multi-UAV task allocation algorithms unified evaluation framework | 3 | 0 (already in O8) |
| S7 Learning and LLM dispatch | C19 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Dynamic task allocation for robotic edge system resilience using deep reinforcement learning | 3 | 0 (already in O7) |
| S7 Learning and LLM dispatch | C20 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | SADCHER: Scheduling using Attention-based Dynamic Coalitions of Heterogeneous Robots in Real-Time | 3 | 0 (venue confirmed) |
| S7 Learning and LLM dispatch | C21 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Learning Policies for Dynamic Coalition Formation in Multi-Robot Task Allocation | 3 | 0 (venue confirmed) |
| S7 Learning and LLM dispatch | C22 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Decentralized Multi-AGV Task Allocation based on Multi-Agent Reinforcement Learning with Information Potential Field Rewards | 3 | 0 (venue confirmed) |
| S7 Learning and LLM dispatch | C23 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Reinforcement Learning with Curriculum-inspired Adaptive Direct Policy Guidance for Truck Dispatching | 3 | 0 (venue confirmed) |
| S7 Learning and LLM dispatch | C24 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Deep reinforcement learning for the dynamic vehicle dispatching problem: An event-based approach | 3 | 0 (no exact published match; not used) |
| S7 Learning and LLM dispatch | C25 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | MAGNNET: Multi-Agent Graph Neural Network-Based Efficient Task Allocation for Autonomous Vehicles with Deep Reinforcement Learning | 3 | 0 (venue confirmed) |
| S7 Learning and LLM dispatch | C26 | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | Task selection by autonomous mobile robots in a warehouse using deep reinforcement learning Li Sankaran Kuhl 2019 Winter Simulation Conference | 3 | 1 (full WSC 2023 Bhattathiri et al. paper DOI, not opened) |
| S7 Learning and LLM dispatch | C-RC | 2026-12-25 | Crossref REST API (query.bibliographic, rows = 3) | `filter=updates:<DOI>` for all evidence DOIs, plus DOI lookups for 10.1109/IV64158.2025.11097641, 10.1109/CAC67268.2025.11487730, 10.1109/MRS66243.2025.11357250, 10.1109/MASS52906.2021.00066, 10.1109/LRA.2025.3592080, 10.1109/JIOT.2025.3534777, 10.1109/WSC40007.2019.9004792, 10.1109/WSC60868.2023.10407952, 10.1016/j.cirp.2020.04.001, 10.3390/robotics11050085, 10.1109/ICRA57147.2024.10610676, 10.1016/j.cie.2020.106749 | – | 0 notices found for any DOI |
| S7 Learning and LLM dispatch | A1 | 2026-12-25 | arXiv API (title query, max 3) | Learning Scalable Policies over Graphs for Multi-Robot Task Allocation | failed (HTTP 429); ID later found via W15 (2205.03321) | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A2 | 2026-12-25 | arXiv API (title query, max 3) | Graph Neural Network for Decentralized Multi-Robot Goal Assignment | 0 hits (full text found on NSF PAR via W12) | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A3 | 2026-12-25 | arXiv API (title query, max 3) | A Framework for Real-World Multi-Robot Systems Running Decentralized GNN-Based Policies | 2111.01777 | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A4 | 2026-12-25 | arXiv API (title query, max 3) | Learning Scheduling Policies for Multi-Robot Coordination with Graph Attention Networks | 0 hits | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A5 | 2026-12-25 | arXiv API (title query, max 3) | RoCo: Dialectic Multi-Robot Collaboration | 2307.04738 (downloaded; not analysed further) | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A6 | 2026-12-25 | arXiv API (title query, max 3) | COHERENT: Collaboration of Heterogeneous Multi-Robot System | 2409.15146 | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A7 | 2026-12-25 | arXiv API (title query, max 3) | Dispatching AGVs with battery constraints | 0 hits | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A8 | 2026-12-25 | arXiv API (title query, max 3) | auction-based coordination strategy for task-constrained multi-agent stochastic planning | 2212.14624 | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A9 | 2026-12-25 | arXiv API (title query, max 3) | LiP-LLM | 2410.21040 (not downloaded) | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A10 | 2026-12-25 | arXiv API (title query, max 3) | Automatic MILP Model Construction for Multi-Robot Task Allocation | failed (timeout) | — (lookup; not reported) |
| S7 Learning and LLM dispatch | A11 | 2026-12-25 | arXiv API (title query, max 3) | Learning Scheduling Policies for Multi-Robot Coordination | 0 hits | — (lookup; not reported) |
| R Reliability data and simple fixes | 1 | 2026-12-25 | WebSearch (extended) | AGV reliability MTBF MTTR field data case study | 9 | 1 (SciTePress 2026, snippet) + 1 preprint (arXiv 2612.16578) |
| R Reliability data and simple fixes | 2 | 2026-12-25 | WebSearch (extended) | automated guided vehicle breakdown fleet sizing availability | 9 | 1 ("Estimation of Part Waiting Time and Fleet Sizing in AGV Systems", 2005, snippet; authors not verified) + grey (CIRRELT, calculators) |
| R Reliability data and simple fixes | 3 | 2026-12-25 | WebSearch (extended) | AGV Wi-Fi roaming handover outage measurement factory | 9 | 1 (Bang et al. 2025) + 1 preprint (WifiRoam) + vendor blogs |
| R Reliability data and simple fixes | 4 | 2026-12-25 | WebSearch | Carlson Murphy how UGVs physically fail in the field MTBF | 10 | 2 (Carlson & Murphy 2005; Carlson et al. 2004) |
| R Reliability data and simple fixes | 5 | 2026-12-25 | WebSearch | AGV system reliability analysis Fazlollahtabar failure | 10 | 1 (Yan et al. 2017) |
| R Reliability data and simple fixes | 6 | 2026-12-25 | OpenAlex DOI lookups | 10.1109/TRO.2004.838027; 10.1109/ICTC66702.2025.11387901; 10.1016/j.ress.2021.108264; 10.1007/s00170-017-0175-7; 10.1016/j.jmsy.2021.03.008 | 5 records | 0 (verification and retraction check) |
| R Reliability data and simple fixes | 7 | 2026-12-25 | WebSearch (extended) | decentralized versus centralized AGV control robustness server failure comparison | 9 | 1 (De Ryck et al. 2020 review) |
| R Reliability data and simple fixes | 8 | 2026-12-25 | WebSearch (extended) | AGV fleet size vehicle breakdowns spare vehicles reliability model | 9 | 0 + grey (Robolist, Neotel, vendors) |
| R Reliability data and simple fixes | 9 | 2026-12-25 | WebSearch | VDI 2710 FTS Verfügbarkeit Berechnung AGV availability guideline | 10 | 0 + grey (VDI 2710 TOCs) |
| R Reliability data and simple fixes | 10 | 2026-12-25 | WebSearch | Yan Dunnett Jackson AGV reliability Petri net failure data multi-load | 10 | 2 (Yan et al. 2022; Yan et al. 2018) |
| R Reliability data and simple fixes | 11 | 2026-12-25 | WebSearch (extended) | multi-robot task allocation communication loss centralized vs auction warehouse robot failure experiment | 9 | 2 (Song et al. 2025 Drones; IEEE 11181077, snippet) + GitHub (grey) |
| R Reliability data and simple fixes | 12 | 2026-12-25 | WebSearch | De Ryck decentralized task allocation industrial AGV systems centralized comparison | 10 | 2 (De Ryck et al. 2021; 2022) |
| R Reliability data and simple fixes | 13 | 2026-12-25 | OpenAlex search | automated guided vehicle reliability availability failure data | **failed (HTTP 429)** | n/a |
| R Reliability data and simple fixes | 14 | 2026-12-25 | OpenAlex search | AGV fleet size breakdown | 20 of 697 | 0 (Yan 2018 already found) |
| R Reliability data and simple fixes | 15 | 2026-12-25 | OpenAlex search | automated guided vehicle failures fleet sizing spare | 20 of 3,171 | 1 (Ogorelysheva et al. 2026) |
| R Reliability data and simple fixes | 16 | 2026-12-25 | OpenAlex forward citations | works citing Yan et al. 2022 (W4200533746) | 32 of 32 | 2 (Tubis & Poturaj 2022; Fan & Jiang 2023) + 3 title-only (Ru et al. 2026 JCP; Jang et al. 2026 IJPR fleet sizing; Massahi et al. 2026 JQME) |
| R Reliability data and simple fixes | 17 | 2026-12-25 | OpenAlex forward citations | works citing Yan et al. 2018 (W2807331008) | 40 of 50 | 5 (Fragapane et al. 2021; Jodejko-Pietruczuk 2021; Bertoli et al. 2024; Dehnavi-Arani & Hasani 2023; Yan et al. 2019 RAMS) |
| R Reliability data and simple fixes | 18 | 2026-12-25 | OpenAlex forward citations | works citing Bang et al. 2025 (W7130597695) | 1 of 1 | 1 (Kwon et al. 2026) |
| R Reliability data and simple fixes | 19 | 2026-12-25 | OpenAlex DOI lookups | 10.1109/icoin68469.2026.11480529; 10.1109/iceccme52200.2021.9590979; 10.1016/j.ifacol.2024.07.225; 10.3390/en15238910; 10.1007/s00500-023-08838-x; 10.1007/s11804-023-00357-3; 10.4204/eptcs.457.12; 10.1109/rams.2019.8769020; 10.1016/j.ress.2018.06.003 | 9 records | 0 (abstracts and retraction check) |
| R Reliability data and simple fixes | 20 | 2026-12-25 | WebSearch (extended) | industrial wireless measurement factory Wi-Fi packet loss burst outage duration statistics peer-reviewed | 9 | 2 (Cena et al. 2017; Haxhibeqiri et al. 2018) |
| R Reliability data and simple fixes | 21 | 2026-12-25 | WebSearch | AGV fleet manager server redundancy hot standby failover | 18 | 0 + grey (Microsoft AGV reference architecture, snippet) |
| R Reliability data and simple fixes | 22 | 2026-12-25 | WebSearch (extended) | mobile robot long-term deployment failure statistics hospital warehouse field study interventions | 9 | 1 (Valner et al. 2022) |
| R Reliability data and simple fixes | 23 | 2026-12-25 | WebSearch | "seamless redundancy" industrial Wi-Fi experimental evaluation Cena Scanzio packet loss | 10 | 0 (venue confirmed; arXiv 2211.09165 follow-up not read) |
| R Reliability data and simple fixes | 24 | 2026-12-25 | WebSearch (extended) | hybrid control architecture switches to heterarchical mode when central scheduler fails manufacturing AGV experiment | 10 | 1 (Boccella et al. 2020) |
| R Reliability data and simple fixes | 25 | 2026-12-25 | WebSearch (extended) | AGV communication interruption continue mission onboard task buffer offline operation fleet manager unavailable | 10 | 0 + grey (VDA 5050 v2 and v3, vendor guides) |
| R Reliability data and simple fixes | 26 | 2026-12-25 | WebSearch (extended) | multi-robot warehouse central server failure decentralized task reallocation throughput simulation single point of failure | 9 | 0 (arXiv and GitHub only) |
| R Reliability data and simple fixes | 27 | 2026-12-25 | WebSearch | Leitão ADACOR holonic manufacturing control robustness disturbance centralized comparison results | 10 | 1 foundational (ADACOR 2006, snippet) |
| R Reliability data and simple fixes | 28 | 2026-12-25 | WebSearch | Fragapane hospital AGV St. Olav downtime breakdowns evaluation material handling | 10 | 1 checked (Fragapane et al. 2020 APMS: no reliability numbers) |
| R Reliability data and simple fixes | 29 | 2026-12-25 | WebSearch | automated container terminal AGV failure statistics downtime field data reliability | 10 | 0 + grey (Kalmar, Hyster) |
| R Reliability data and simple fixes | 30 | 2026-12-25 | WebSearch | multi-AGV scheduling vehicle breakdown rescheduling failure rate exponential MTTR assumed simulation 2023 | 10 | 1 (ESWA 2024 MASP-SF, snippet) |
| R Reliability data and simple fixes | 31 | 2026-12-25 | WebSearch | analytical AGV fleet size estimation "vehicle availability" breakdown factor Egbelu Mahadevan Narendran | 10 | 2 foundational (Egbelu 1987; Mahadevan & Narendran 1993; reference-list snippets) |
| R Reliability data and simple fixes | 32 | 2026-12-25 | WebSearch (extended) | 5G versus Wi-Fi AGV field trial measured latency reliability factory peer-reviewed handover interruption | 9 | 2 (Arendt et al. 2025; JSAN 2025, snippet) + grey (5G-PPP brochure) |
| R Reliability data and simple fixes | 33 | 2026-12-25 | WebSearch | AGV system dependability Markov model central control unit redundancy availability fault tree | 10 | 0 |
| R Reliability data and simple fixes | 34 | 2026-12-25 | WebSearch | Fragapane planning and control autonomous mobile robots intralogistics review decentralized robustness fleet size breakdown | 10 | 0 (full text located for Fragapane et al. 2021) |
| R Reliability data and simple fixes | 35 | 2026-12-25 | WebSearch | market-based multirobot coordination robustness communication failures robot death experiments Dias Zlot Stentz | 10 | 1 foundational (Dias et al. 2004) |
| R Reliability data and simple fixes | 36 | 2026-12-25 | WebSearch (extended) | fault-tolerant multi-robot task allocation coordinator failure replication leader election comparison decentralized | 9 | 1 snippet (Springer chapter "Multi-Robot Fast-Paced Coordination with Leader Election", DOI prefix 10.1007/978-3-030-27544-0_2; page returned 503) |
| R Reliability data and simple fixes | 37 | 2026-12-25 | OpenAlex searches | "multi-robot fast-paced coordination leader election"; "Towards Future Industrial Connectivity …"; "Robust multirobot coordination in dynamic environments" | 2 failed (HTTP 429); 3rd: 3 of 7,447 | 0 (verification) |
| R Reliability data and simple fixes | 38 | 2026-12-25 | WebSearch | VDI 2710 Blatt 5 Verfügbarkeitstest FTS Abnahme Verfügbarkeit Prozent VDI 3581 | 10 | 0 + grey (VDI 2710-5 metadata) |
| R Reliability data and simple fixes | 39 | 2026-12-25 | WebSearch (extended) | edge server failure AGV fleet failover MEC robot control outage experiment | 9 | 0 (arXiv, GitHub, MDPI Information 2026 synthetic-data study not read) |
| R Reliability data and simple fixes | 40 | 2026-12-25 | WebSearch | warehouse robots stopped cloud outage fleet management software failure incident | 16 | 0 + grey (AWS Dec 2021 news) |
| R Reliability data and simple fixes | 41 | 2026-12-25 | WebSearch | AGV fleet k-out-of-n availability spare vehicles optimal number standby reliability model | 10 | 0 (Eruguz et al. 2017 NRL k-out-of-n moving asset: tangential, snippet) |
| R Reliability data and simple fixes | 42 | 2026-12-25 | WebSearch (extended) | intermittent communication multi-robot task allocation robots continue assigned task queue during disconnection reallocation comparison | 9 | 0 (arXiv only) |
| R Reliability data and simple fixes | 43 | 2026-12-25 | WebSearch | Kwon Shin Paek "Proactive Roaming Prediction" AGV ICOIN 2026 | 10 | 0 (venue confirmed: ICOIN 2026, pp. 321–324) |
| R Reliability data and simple fixes | 44 | 2026-12-25 | WebSearch | Werbińska-Wojciechowska multi-AGV availability Monte Carlo failure rate repair time parameters | 10 | 0 |
| R Reliability data and simple fixes | 45 | 2026-12-25 | WebSearch | "Follow-up analysis of mobile robot failures" Carlson Murphy Nelson ICRA 2004 MTBF availability | 10 | 0 (verification) |
| R Reliability data and simple fixes | 46 | 2026-12-25 | OpenAlex DOI lookups | 10.1109/robot.2004.1308785; 10.3390/app10030755; 10.1016/j.ejor.2021.01.019; 10.1109/TII.2016.2641469; 10.3389/frobt.2022.922835; 10.1109/ROBOT.2004.1302508; 10.1155/2018/3918302; 10.1016/j.jmsy.2019.12.002 | 8 records | 0 (verification and retraction check) |
| R Reliability data and simple fixes | 47 | 2026-12-25 | WebSearch | De Ryck Versteyhe Debrouwere 2020 "Automated guided vehicle systems, state-of-the-art control algorithms and techniques" Journal of Manufacturing Systems doi | 10 | 0 (DOI verification) |
| R Reliability data and simple fixes | 48 | 2026-12-25 | WebSearch | Arendt Böcker Wietfeld WFCS 2025 private 5G Wi-Fi Miele AGV doi 10.1109/WFCS | 14 | 0 (venue confirmed; DOI not found) |
| R Reliability data and simple fixes | 49 | 2026-12-25 | WebSearch | "Flexible Wi-Fi Communication among Mobile Robots in Indoor Industrial Environments" journal | 10 | 0 (venue verification) |
| R Reliability data and simple fixes | 50 | 2026-12-25 | Crossref API | bibliographic queries for Carlson 2004, De Ryck 2020, Arendt 2025 | **failed (HTTP 429)** | n/a |

## Where each strand stopped

The stopping rule was: stop after two consecutive searches that add no new relevant peer-reviewed paper.

**S1, control architectures.**
- Stopped after searches 26–29: four in a row with no new peer-reviewed paper.
- Backward chasing covered:
  - selected entries of the De Ryck 2020 reference list;
  - the references of Fragapane 2021 and Schmidt 2020, as cited in their text.
- Forward chasing covered:
  - Semantic Scholar citations of all three seeds (De Ryck 2020, Draganjac 2016, Lujak 2020);
  - OpenAlex citations of Draganjac 2016 and Lujak 2020;
  - OpenCitations for De Ryck 2020 (count only).

**S2, task allocation methods.**
- The AGV/AMR application strand stopped after searches 39 and 40.
- Forward citations of De Ryck 2022 (58) and De Ryck 2021 (78) were screened by title in OpenAlex.
- Forward citations of Choi 2009 (1,104 in Crossref; 1,467 in OpenAlex) and Gerkey 2004 (1,545 in Crossref) were **not** screened exhaustively; only targeted searches were run.
- The Crossref reference list of De Ryck 2022 could not be retrieved.

**S3, breakdown reallocation.**
- Stopped after searches 47 and 48.
- Searches 38–40 had also returned nothing new. Search 42 then found Webb 2026, so the strand continued.
- The strand's Q3 gap text calls the stopping pair "searches 46 and 47". These are the same two searches as rows 47–48 in the table.
- Backward chasing covered the reference lists of Olaizola 2025, Dias 2004, Lienert 2019, Tang 2026 and Weyns 2008.
- Forward chasing covered Semantic Scholar citations of Dias 2004, Otte 2020 and Lienert 2019. Parker 1998 was not chased forward.

**S4, order spikes.**
- Stopped after W20 and W21.
- Backward chasing stopped at the reference lists of Le-Anh 2010, Teck 2023, Van Lon & Holvoet 2017 and PIBT.
- Forward chasing stopped at OpenAlex lists O1 (Lamballais 2022) and O2 (Van Lon & Holvoet 2017).
- Unscreened leads:
  - Duan et al. 2021 (full text);
  - Jiao 2022, Dudin 2024 and Kim 2026 (titles only);
  - Hu et al. 2020 and Malus et al. 2020 (full texts);
  - IEEE document 7820133;
  - Kim & Bae 2004.

**S5, factory networks.**
- **Outage frequency and duration:** stopped after #31 and #32.
- **Robot-to-robot range (UWB, 802.15.4):** stopped after #24 and #28.
- **Wi-Fi roaming interruption:** #14 and #15 added nothing. #26 then added one abstract-only paper, and the strand stopped there.
- **Private-5G handover:** #10, #11 and #16 added nothing. One last extended search (#25) found the vendor-authored Sathya 2026, and the strand stopped.
- Backward references listed but not opened:
  - from Bang and Bae: Ohori WPMC 2020, Ostrowski & Szulewski 2015;
  - from Arendt 2025: Kehl et al. 2022, Meira et al. 2023;
  - from Fink WCNC 2022: Mogensen VTC 2019.

**S6, allocation under poor communication.**
- **Partition strand:** stopped after #43 and #44.
- **CBBA/consensus message-loss strand:** stopped after #11 and #26.
- **Seed citation trail:** complete for Nayak (85 of 85 citing works) and Bapat (13 of 13). For Otte, 200 of 211 citing records were inspected.
- **AGV-specific strand:** **not saturated.** It was stopped for time budget, not by the stopping rule.

**S7, learning and LLM dispatch.**
- Stopped after W25 and W26, which followed the forward-citation pass.
- Not opened:
  - CoLoSSI (IEEE Access 2024);
  - a J. Manufacturing Systems 2026 LLM-agent allocation paper;
  - FORMICA (LNCS 2026);
  - an IoT-J 2025 AGV RL paper.

**R, reliability and simple fixes.**
- **Strand B (P2P vs simple fixes):** stopped after entries 39–42, four in a row with no new relevant peer-reviewed paper.
- **Strand A1 (measured AGV MTBF/MTTR):** stopped after entries 29, 30 and 44 gave no measured AGV data. Forward chasing from Yan 2018 and 2022 found no measured field data.
- **Strand A2 (Wi-Fi):** forward chasing from Bang 2025 found only Kwon 2026. Backward references of Bang 2025 were listed but not opened:
  - Ohori WPMC 2020;
  - Kampen WiMob 2021;
  - Shi IoT-J 2021;
  - Qiao IoT-J 2023.

## Databases and sites that could not be reached

The table merges all eight researchers' reports. Where reports differ, the worst result is listed and the strands are named.

| Database or site | What happened | Strands |
|---|---|---|
| IEEE Xplore | Not searchable directly. The web fetch returned HTTP 418, or pages rendered client-side and came back empty. Open-access PDFs were fetched from "ielx" URLs or author copies. | all |
| ACM Digital Library | Not queried directly. One ACM paper was read via its author PDF. | all |
| Google Scholar | Not available to the tools. | all |
| Scopus, Web of Science | Not available. | S4 |
| ScienceDirect (Elsevier) | HTTP 403 on article and abstract pages. | R, S2, S3, S4, S7 |
| SpringerLink | HTTP 503 on article pages (twice for Otte 2020); PDF download blocked. | R, S1, S2, S3, S5, S6 |
| Wiley / Hindawi | HTTP 403 (Lujak 2020; Haxhibeqiri 2018, read instead from the Ghent repository). | R, S1, S5 |
| SAGE / IOS Press | HTTP 403. | S3 |
| Taylor & Francis, INFORMS PubsOnline, MDPI search | Not queried directly. Reached only through metadata or open-access pages. | S4, S6, S7 |
| AAAI, IJCAI, AAMAS proceedings | Not searched directly. Single PDFs were fetched (cdn.aaai.org, IJCAI, IFAAMAS author copies). | R, S2, S3, S6 |
| Semantic Scholar API | HTTP 429, intermittent to constant (every attempt in S4). | S1, S2, S3, S4, S6, S7 |
| OpenAlex API | Search endpoint rate-limited (HTTP 429); in S1 the shared daily budget ran out after about 6 calls. DOI lookups and `cites:` filters mostly worked. | R, S1, S2, S3, S4, S5, S6, S7 |
| Crossref API | Intermittent HTTP 429 and non-JSON errors. Some retraction checks were left unverified. | R, S1, S2, S3, S4, S5, S6 |
| arXiv API | Rate-limited or timed out on 2 title lookups. | S7 |
| core.ac.uk | HTTP 403 (both web fetch and curl). | R, S1, S2, S4, S5 |
| ResearchGate | Blocked (HTML wall instead of the PDF). | S1, S6 |
| DOAJ | HTTP 403. | S5 |
| Repositories returning HTTP 403 | Loughborough, Nottingham, Cardiff ORCA, UMN Conservancy and UMN Experts, EUR Pure (or JS-only), TU/e, vbn.aau.dk (EW 2021 PDF), Nokia Bell Labs, DTIC (or empty). | R, S2, S3, S4, S5, S7 |
| Other repositories and servers | uhasselt document server: HTTP 503 or HTML, three attempts. TU Dresden research portal: 503. Reutlingen University repository: connection refused. LSBU repository: TLS certificate error. White Rose eprints: blocked by the fetch tool. HAL and IRIS Unimore: some downloads returned HTML instead of the PDF. | S1, S2, S3, S4, S5 |
| web.archive.org | Blocked for the fetch tool. | S2 |
| Retraction Watch database | Not queried directly. Retraction status rests on OpenAlex `is_retracted` and Crossref `updated-by` / `update-to` / `filter=updates:`. | all |

**Other failed fetches noted by researchers:**
- the VDA 5050 v3.0.0 PDF (404);
- the UCF copy of Dias et al. 2004 (404);
- the MiR backup-and-recovery guide PDF;
- one guessed arXiv ID (2010.04869), which returned an unrelated physics paper and was discarded (S3).

**Reachable sources that supplied full texts:**
- author and lab pages: ottelab.com, user.eng.umd.edu, IFAAMAS author copies, MIT CSAIL;
- university repositories: KU Leuven Lirias, CMU RI and figshare, MIT DSpace, Ghent biblio, EUR RePub, PolyU IRA, UT repository;
- other open sources: HAL (partly), arXiv, NSF PAR, the informs-sim.org WSC archive, PMC, MDPI article pages, and NIST and ETSI documents.
