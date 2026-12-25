# Multi-robot task allocation under poor or limited communication (loss, delay, intermittent links, partitions)

Compiled 2026-12-25. Literature only: no simulation, no code.

**Legend.**
- Access marks: **[FT]** = I read the full text. **[FT-AM]** = I read the full text of an author-hosted or pre-final version, not the publisher's final version. **[ABS]** = abstract only. **[SNIP]** = search-engine snippet or landing-page summary only. **[SLIDES]** = author presentation slides only.
- Number marks: **(real)** = measured on real robots. **(sim)** = simulation. **(analytic)** = closed-form or derived. **(param)** = an assumed or chosen parameter value.
- **[pre-2015 foundational]** flags older papers, in line with the 2015+ citation preference. Peer-reviewed papers from 2021–2026 are given priority.
- **Retraction check.** I checked the OpenAlex `is_retracted` flag and the Crossref `update-to`/`relation` fields for every key paper on 2026-12-25. Every result is listed per paper. None of the key papers carries a retraction or correction notice in either source.

---

## Q1. How do auction- and consensus-based allocators perform as message loss, delay or range limits increase?

### Takeaway
Performance degrades in different ways for different allocators. Rankings flip as communication worsens, and the damage is often worst at *intermediate* loss rather than at total loss. Typical damage:
- duplicated work, when an award or acknowledgement is lost;
- unassigned or rejected tasks, when bids or discovery messages are lost;
- slower or failed convergence.

Where numbers exist:
- Rejected tasks rise 34–74% (sim).
- Cost rises about 16–34% on real robots at 20–100% induced loss.
- Duplicated items are analytically proportional to p·(1−p), which peaks at 50% loss.

### Cited Findings

**Auction (single auctioneer), message loss**
- With a single auctioneer, every task whose award is not acknowledged is adopted by the auctioneer. Tasks are therefore never lost, but they can be done twice. For the Parallel Auction, the expected number of items "adopted twice" equals p·q·E[Σ items won by non-auctioneers], where p is the delivery probability and q = 1−p (analytic, Bernoulli assumption). This is largest at p = 0.5. "Total communication failure results in the auctioneer taking responsibility of all items." — [Otte, Kuhlman, Sofge 2020, Autonomous Robots, FT-AM](https://ottelab.com/html_stuff/pdf_files/otte.etal.AURO19.pdf); DOI [10.1007/s10514-019-09828-5](https://doi.org/10.1007/s10514-019-09828-5)
- Auctions that perform alike under perfect communication degrade differently as loss rises:
  - G-Prim and Repeated G-Prim had the best agent utilisation. G-Prim beat Repeated G-Prim "when communication is particularly poor" (sim; Monte Carlo with 1000 runs per point; n ∈ {3, 30, 300} agents × m ∈ {10, 100, 1000} items).
  - For the min-max objective, Repeated G-Prim was best at loss above 50% (sim; 5 robots, 10 points, 50 trials per point).
  - Average auction solve time grew as communication worsened under both models (sim).
  - Ranking transitions happened at lower drop rates under the Bernoulli model than under Gilbert–Elliott (sim).
  
  Source: [Otte et al. 2020, FT-AM](https://ottelab.com/html_stuff/pdf_files/otte.etal.AURO19.pdf)
- Hardware test (Otte et al. 2020):
  - Setup: 2 AscTec Pelican UAVs plus an auctioneer computer, UDP/LCM over a busy 802.11n network, 10 trials each of G-Prim and Repeated G-Prim.
  - Mean observed delivery: 91.1% (drop rate 8.9%, SD 10.9%) (real).
  - Min-max path: 23.811 m (SD 0.253) for G-Prim and 24.0 m (SD 0.895) for Repeated G-Prim (real).
  - Source: [Otte et al. 2020, FT-AM](https://ottelab.com/html_stuff/pdf_files/otte.etal.AURO19.pdf)
- The conference precursor evaluated the Sequential, Parallel and G-Prim auctions under lossy links. It derived closed-form expected performance for the Sequential and Parallel auctions and bounds for G-Prim (analytic). [pre-2015 foundational: no, 2017] — [Otte et al. MRS 2017, ABS](https://doi.org/10.1109/MRS.2017.8250928)

**Market-based (TraderBots), real robots with induced message loss** [pre-2015 foundational]
- Setup: 3 Pioneer II DX robots on 802.11b ad hoc, 23 tasks, inter-robot messages blocked at 20–100%, averages over 3 runs (real). Total solution cost (m, mean ± SD) and tasks succeeded / failed:

  | Message loss | Cost (m) | Tasks succeeded / failed |
  |---|---|---|
  | Nominal | 121 ± 12 | 21.0 / 2.0 |
  | 20% | 140 ± 5 | 24.0 / 0.3 |
  | 40% | 153 ± 3 | 24.7 / 2.0 |
  | 50% | 149 ± 10 | 24.0 / 0.7 |
  | 60% | 162 ± 9 | 25.3 / 0.7 |
  | 80% | 151 ± 3 | 22.3 / 0.7 |
  | 100% | 159 ± 5 | 21.0 / 2.0 |

  Caveat: the "succeeded" counts exceed the 23 assigned tasks at 20–60% loss. This suggests repeated executions are counted, but that is my reading; the text I saw does not explain it.

- Cost rises until about 60% loss and then flattens. At moderate loss, subcontract acceptance acknowledgements are lost, so the task "ends up being duplicated". At high loss, trades rarely get that far. "We sometimes can do better with 100% loss rate than with 60% loss." — [Dias, Zinck, Zlot, Stentz, ICRA 2004, FT-AM (pre-final version hosted by CMU RI)](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/dias_m_bernardine_2004_3/dias_m_bernardine_2004_3.pdf); DOI [10.1109/ROBOT.2004.1308785](https://doi.org/10.1109/ROBOT.2004.1308785)

**Consensus/CBBA family, stochastic loss (Bernoulli, Gilbert–Elliott, Rayleigh)**
- Nayak et al. compared CBAA, ACBBA, DHBA, HIPC and PI on a full-mesh topology with Bernoulli, Gilbert–Elliott and Rayleigh message dropping. Point robots ran in ROS, with algorithms called every 0.1 s (sim).
  - Visit scenario, high communication: ACBBA gave the best min-max distance under the Bernoulli and Rayleigh models. Under Gilbert–Elliott there was a trade-off between ACBBA (less distance) and PI (fewer messages).
  - Visit scenario, low communication: ACBBA and PI were generally better.
  - Search-and-visit scenario: there was an ACBBA/CBAA trade-off at high communication, and CBAA was "generally more desirable" at low communication.
  - At p = 0, all algorithms had distance and message values high enough that the authors dropped that case from the plots.
  - The paper reports no counts of duplicated or unassigned tasks. Fig. 1 illustrates duplicate visits caused by failed coordination.
  
  Source: [Nayak et al. RA-L 2020, FT](https://user.eng.umd.edu/~mumu/files/nyc_RAL2020.pdf); DOI [10.1109/LRA.2019.2963646](https://doi.org/10.1109/LRA.2019.2963646)
- Cao et al. compared six algorithms (CBAA, CBBA, HIPC, PI, DHBA, DGA) under packet loss, bit error and time delay, in both synchronous and asynchronous modes (sim).
  - "Bit error factors cause conflicted allocations."
  - Pre-allocation: CBBA was best for reliability, overhead and efficiency.
  - Dynamic allocation: CBBA had the best optimality, while DHBA had "better reliability and lower overhead in harsh communication conditions."
  
  Source: [Cao, Long, Sun, Wang, Xu, RA-L 10(2):1928–1935 (issue Feb 2025; DOI from 2023), ABS](https://doi.org/10.1109/LRA.2023.3295999)
- Rantanen et al. 2018 ran ACBBA over an ns-3 802.11b broadcast network using UDP with no ACKs and no retransmissions. There were 100 scenarios, each run 100 times; drones sat within a 50 m radius (connected) and tasks within a 300 m radius (sim).
  - Redundant (duplicate) assignments increase with the number of agents and are negatively correlated with the fraction of packets received.
  - The packet-received fraction falls as agents are added. Collisions, not channel errors, dominate.
  - Under loss, the number of transmissions eventually *declines* and negotiation ends early. Agents "mistakenly attribute absence of new messages … to reaching consensus."
  - The abstract adds that the same task may be assigned to several agents and/or some tasks may not be assigned at all.
  - Numeric values were only in figures that did not survive text extraction.
  
  Sources: [Rantanen et al. IEEE SAM 2018, ABS](https://doi.org/10.1109/SAM.2018.8448984); [author slides, SLIDES](https://sigport.org/sites/all/modules/pubdlcnt/pubdlcnt.php?fid=3832)
- A follow-up confirms that ACBBA "deviates from its desired theoretical behavior" in a realistic network. The redundant assignments violate the conflict-free guarantee, and the authors explore network-based mitigations. — [Rantanen, Mastronarde, Hudack, Dantu, SECON 2019, ABS](https://doi.org/10.1109/SAHCN.2019.8824898)
- Under 802.11b broadcast with CSMA/CA, plain CBBA runs on poorly connected graphs or graphs with many hidden nodes "are timed out" (more than 4000 communication rounds) (sim; teams of 6, 10 and 20; 200 evaluation episodes). Learned censoring and scheduling (CA-CBBA) improved throughput by about 15% and convergence time by about 10× over baseline CBBA (sim). — [Raja, Habibi, How, IEEE Access 10:19753–19767 (2022), FT](https://ieeexplore.ieee.org/ielx7/6287639/9668973/09663359.pdf); DOI [10.1109/ACCESS.2021.3138857](https://doi.org/10.1109/ACCESS.2021.3138857)
- Original CBBA guarantees: under "reasonable assumptions on the scoring scheme", CBAA and CBBA converge to a conflict-free assignment, and are "robust to … inconsistencies in the situational awareness … and variations in the communication network topology." Those assumptions include eventual message delivery over a connected network. [pre-2015 foundational] — [Choi, Brunet, How, T-RO 25(4):912–926 (2009), ABS](https://doi.org/10.1109/TRO.2009.2022423)
- When agents rely only on locally consistent information, allocations "may produce arbitrarily bad allocations or … may not even converge" for non-submodular objectives. Bid-warped CBBA restores convergence. — [Johnson, Choi, Ponda, How, J. Aerospace Inf. Syst. 2017, ABS](https://doi.org/10.2514/1.I010461)

**Online heterogeneous allocators with range-type restrictions**
- Verma et al. tested GA-MR, EEPI and HMR-ODTA in a ROS/Gazebo hospital scenario. The fleet was 80 robots in four classes (13/20/22/25), with 50–300 tasks and 50 runs per task count (sim). Communication parameters (param): Bernoulli p = 0.6; Gilbert–Elliott pGG = 0.6, pBB = 0.3; Rayleigh PS = −25 dB, γ = 2.5. Change in rejected tasks against perfect communication (sim), listed as GA-MR / EEPI / HMR-ODTA:

  | Model | Change in rejected tasks |
  |---|---|
  | Bernoulli | +49.2% / +50.7% / +54.1% |
  | Gilbert–Elliott | +36.2% / +37.3% / +33.8% |
  | Rayleigh | +66.4% / +68.6% / +73.6% |

  Under Bernoulli, tasks accepted without penalty fell by 48.5% / 49.2% / 52.3%. The authors say robots "may unknowingly be assigned to the same task", but they do not count duplicates. — [Verma, Gautam, Shekhawat, Mohan, IEEE Access 2025, FT](https://ieeexplore.ieee.org/ielx8/6287639/10820123/11181077.pdf?arnumber=11181077); DOI [10.1109/ACCESS.2025.3614892](https://doi.org/10.1109/ACCESS.2025.3614892)
- Range limits can be non-monotone. When the robot network is not connected, "the robots' total travel distance might in fact increase when their communication range grows", and this holds "for a range of algorithms". The proposed auction is at most twice optimal if the network starts connected (analytic; Monte Carlo sim). — [Bai, Yan, Ge, IEEE TSMC 52(7):4259–4271 (2022), ABS](https://doi.org/10.1109/TSMC.2021.3094190)
- Requiring connectivity to remain intact under a limited range gave "moderate loss compared to the case of infinite communication range" (Player-Stage sim). [pre-2015 foundational] — [Mosteo, Montano, Lagoudakis, ICRA 2008, ABS](https://doi.org/10.1109/ROBOT.2008.4543419)
- A further paper studies how the quality of an auction-based target assignment deteriorates as communication range and the amount of exchanged information shrink. [pre-2015 foundational] — [Lujak & Giordani, LNCS 2011, SNIP](https://doi.org/10.1007/978-3-642-19167-1_4)

**Very low communication (p ≲ 0.01)**
- When agents start close together under low communication, ACBBA, DHBA, PIA and GA show "leader-follower behavior": several or all agents follow one agent. The team then produces results "no better than results produced by a single agent by itself" (sim, qualitative; 5 agents). — [Bapat et al., IEEE Access 10:124083–124102 (2022), FT](https://user.eng.umd.edu/~mumu/files/bbh_Access2022.pdf); DOI [10.1109/ACCESS.2022.3224146](https://doi.org/10.1109/ACCESS.2022.3224146)
- Tiny delivery probabilities still matter over a mission. At p = 0.0001 with ACBBA's 66 messages per second, the chance that at least one message is delivered within 30 s is about 0.18 (analytic). For Gilbert–Elliott with pbb = 0.995, the chance of at least one good-channel step in 30 s is 0.26 (analytic). — [Bapat et al. 2022, FT](https://user.eng.umd.edu/~mumu/files/bbh_Access2022.pdf)

**Delay and asynchrony**
- Rachmut et al. studied FMC_TA (synchronous Fisher-market allocation) and its asynchronous version FMC_ATA in a thread-based simulator. Static runs used 20/40/60 agents and 25 tasks; dynamic runs used 60 agents and 10 + 15 tasks; 50 instances each (sim).
  - Synchronous distributed FMC_TA "deadlocks" whenever messages are lost.
  - FMC_ATA's solution quality "remains consistent" even with constant 0.1 delivery probability, that is, only 10% of messages arrive (sim).
  - Under latency, FMC_ATA converged to quality similar to FMC_TA, with no statistically significant difference.
  - Utility values appear only in figures.
  
  Source: [Rachmut, Nelke, Zivan, IJCAI 2023, FT](https://www.ijcai.org/proceedings/2023/0030.pdf); DOI [10.24963/ijcai.2023/30](https://doi.org/10.24963/ijcai.2023/30)

**Swarm-scale consensus with packet loss and agent attrition**
- Aznar et al. ran a search-and-rescue simulation: 20 robots, 100 tasks, 3000 s, 50 trials, 57 m communication range (param).
  - Plain reactive CBBA rescued 21,756 victims, statistically in the same bottom tier as a *non-communicating* reactive Behaviour-Tree baseline at 21,725 (sim).
  - The event-triggered BT+CBBA variant reached about 31,800 with 27,853 messages. Reactive CBBA used 271,415 messages (sim).
  - At 30% packet loss with bandwidth limits: CBBA-ETC 32,287, CBBA-tree 31,932, C-CBBA 22,348 (sim).
  - At 0.1% per-step permanent agent failure: CBBA-ETC 29,556, CBBA-tree 30,476, C-CBBA 21,219 (sim).
  
  Source: [Aznar, Pujol, Díez, Computer Communications 251:108499 (2026); FT of arXiv version marked "Preprint submitted to Elsevier"](https://arxiv.org/pdf/2604.06813); DOI [10.1016/j.comcom.2026.108499](https://doi.org/10.1016/j.comcom.2026.108499). Caveat: the final published numbers may differ.

### Inferences
- Three independent sources suggest that partial loss can be worse than total loss for task duplication:
  - the analytic p·q duplication term in Otte;
  - the real-robot cost peak near 60% loss in Dias;
  - the range result in Bai, where more range can increase distance when the network is not connected.
  
  The follow-on study should therefore sweep the whole loss range, not only on/off.
- "Lost task" and "duplicated task" depend on the design rule, not only the algorithm. If the default on silence is "keep it yourself", loss becomes duplication (Otte's auctioneer, TraderBots). If the default is "unassigned until awarded", loss becomes dropped or rejected tasks (Verma's online allocators; centralised FMC_TA in Rachmut).
- Allocation quality under realistic MAC-layer behaviour (collisions, hidden nodes) is worse than i.i.d.-drop models suggest. In Rantanen, loss grows with team size, and in Raja, convergence time-outs grow with it too. Simple Bernoulli sweeps likely understate how much harm a crowded Wi-Fi channel does.

### Gaps
- Only a few papers report *counts* of duplicated and unassigned tasks against loss. Nayak and Cao give rankings or abstract-level claims; Rantanen's counts were in figures I could not extract. Otte's analytic duplicate formula is the clearest quantitative handle.
- Delay as such was studied explicitly only in Rachmut (IJCAI 2023) and Cao (RA-L, abstract only). Most other papers model loss only.
- Real-robot data on degradation is small-scale: 2 UAVs (Otte), 3 Pioneers (Dias), and 2–3 ROSbots with qualitative results (Bramblett). Small-scale field tests appear in Ponda 2012 (abstract only).

---

## Q2. What happens when the fleet splits into disconnected groups, and how are conflicts resolved when they reconnect?

### Takeaway
Each disconnected subgroup allocates the shared tasks among its own members, so the same task is planned more than once. When groups reconnect, these conflicts are resolved implicitly by the normal consensus rules: highest bid wins, latest timestamp wins, or re-auctioning. We found no published paper that measures how many duplicated or orphaned tasks arise from a partition-then-merge cycle. The closest published works handle disconnection by belief propagation and regrouping (Bramblett & Bezzo), intermittent rendezvous (Kantaros; Da Silva), or a market repair rule (Dias). A timestamp/expiry method for reconnection conflicts exists only as a preprint.

### Cited Findings
- CBBA-family consensus over a network that is not connected cannot guarantee conflict-free assignment. Its conflict-free proof needs eventual message exchange over a connected network. — [Choi et al. 2009, ABS](https://doi.org/10.1109/TRO.2009.2022423) [pre-2015 foundational]
- Bai et al. first merge local information within each communication-connected subnetwork. Each subnetwork then builds conflict-free assignments for its own robots. Because subnetworks plan independently, total distance can increase with communication range when the network is disconnected (analytic and sim). — [Bai, Yan, Ge 2022, ABS](https://doi.org/10.1109/TSMC.2021.3094190)
- TraderBots repair rules:
  - If an acceptance acknowledgement is lost, both robots keep the task. The duplicate can be repaired later: if one robot re-auctions it, the other wins it at marginal cost 0.
  - When a teammate is presumed dead, a robot announces this to check for subcontracts. If no robot claims the task, it is added back to the robot's own list. "It is better to repeat the execution of a task rather than leave any task incomplete."
  - Robot death "is indistinguishable from a severe communications failure."
  - If only the operator agent (OpTrader) knows all tasks, a combination of OpTrader–robot communication failure and a robot death can leave tasks incomplete.
  
  Source: [Dias et al. ICRA 2004, FT-AM](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/dias_m_bernardine_2004_3/dias_m_bernardine_2004_3.pdf) [pre-2015 foundational]
- Bramblett & Bezzo let robots disconnect on purpose. Each robot propagates particle "beliefs" (and "empathy" particles) about teammates, regroups by travelling to a teammate's believed location, and allocates with a sequential single-item auction plus a gossip auction. On reconnection, beliefs are updated from announced states and timestamps. The paper describes no separate conflict-resolution procedure.
  - Sim: 2, 3, 5 and 8 robots; 50 × 50 m maps; 10 m communication disk (param).
  - Case I: the method beat an always-connected "flock" by 13 s on average and was 11 s slower than unlimited communication. Mission-time SD was 11 s (proposed), 14 s (ideal) and 48 s (flock) (sim).
  - Case II: 35 s faster than flock and 16 s slower than ideal (sim).
  - Hardware: 2–3 ROSbot 2.0 robots with a 1 m range, qualitative only (real).
  
  Source: [Bramblett & Bezzo, Frontiers in Robotics and AI 10 (2023), FT (numbers via fetch-tool summary of the HTML)](https://www.frontiersin.org/articles/10.3389/frobt.2023.1149439/full); DOI [10.3389/frobt.2023.1149439](https://doi.org/10.3389/frobt.2023.1149439)
- Kantaros et al. plan intermittent communication jointly with temporal-logic tasks. Robots communicate only when they meet at common locations, and the plan guarantees information exchange "infinitely often" (sim). — [Kantaros, Guo, Zavlanos, IEEE TAC 2019, ABS](https://doi.org/10.1109/TAC.2019.2893161)
- For exploration, a rendezvous plan (cast as job-shop scheduling) was "more efficient than using relays or maintaining intermittent communication with a base station" (sim). — [Da Silva, Chaimowicz, Silva, Hsieh, IROS 2024, ABS](https://doi.org/10.1109/IROS58592.2024.10802343)
- CBBA with Relays predicts topology from consensus data and assigns under-used agents as relays to repair connectivity breaks. It was validated in sim and in indoor and outdoor field tests. [pre-2015 foundational] — [Ponda et al., IEEE JSAC 2012, ABS](https://doi.org/10.1109/JSAC.2012.120603)
- FMC_ATA agents detect dynamic events themselves and "initiate the generation of an updated allocation". This lets a subgroup keep re-allocating without a central unit (sim). — [Rachmut et al. IJCAI 2023, FT](https://www.ijcai.org/proceedings/2023/0030.pdf)
- Single-point-of-failure handling for UAVs: an improved PI algorithm with a "single point of failure strategy" recovers a conflict-free allocation when a UAV fails (sim). — [Wang, Jia, Ren, Wang, RAIIC 2023, ABS](https://doi.org/10.1109/RAIIC59453.2023.10281064)

### Inferences
- For a fleet split by a Wi-Fi outage, the literature implies the following:
  - Tasks known to all robots are typically duplicated across partitions.
  - Tasks known only to the controller, or discovered during the outage, risk being orphaned.
  - On reconnection, standard CBBA/ACBBA timestamp and bid rules settle ownership. Work already done twice is not recovered.
  
  This is an inference from the mechanisms above, not a measured result.

### Gaps
- We found no published paper that measures duplicate or orphaned task counts across a partition-and-merge event, or the time to reach a conflict-free state after reconnection.
- **Strand stopped:** two consecutive searches added no new paper: (a) "Gui Latif Parasuraman message expiration … published" and (b) "decentralized task allocation disconnected subteams reconnection consensus conflict resolution timestamps robots partitioned network". Both only returned items already logged. Earlier in this strand, the OpenAlex query "task allocation network partition reconnection conflict robots" had also returned nothing relevant.

---

## Q3. Starting papers and their citation trail (per-paper records)

### Takeaway
The three seed papers come from one group (UMD/NRL, Otte as common author) and use the same Bernoulli/Gilbert–Elliott/Rayleigh loss models. All three are simulation-heavy. Only Otte 2020 has real robots (2 UAVs). None includes a centralised controller-failure scenario. Forward citations (85 for Nayak, 13 for Bapat, 211 for Otte on OpenAlex) are mostly UAV allocation papers. Only a handful report degradation numbers: Verma 2025, Raja 2022, Rachmut 2023, Aznar 2026 and Cao 2023 (abstract).

### Cited Findings

**Record 1: Otte, Kuhlman, Sofge (2020).** "Auctions for multi-robot task allocation in communication limited environments", *Autonomous Robots* 44(3–4):547–584. DOI [10.1007/s10514-019-09828-5](https://doi.org/10.1007/s10514-019-09828-5).
- **Access:** FT-AM. I read the authors' manuscript (pdfTeX, dated 27 Dec 2018) from [ottelab.com](https://ottelab.com/html_stuff/pdf_files/otte.etal.AURO19.pdf). The Springer page returned HTTP 503 twice, so I did not read the publisher's final version.
- **Retraction:** none (OpenAlex is_retracted = false; no Crossref update-to).
- **Problem:** single-auctioneer task auctions when auctioneer–bidder messages are dropped.
- **Method:**
  - Six auctions: Sequential, Parallel, Combinatorial, G-Prim, Repeated Parallel, Repeated G-Prim.
  - Variants that rebroadcast earlier winners, and naive resend up to c_t times.
  - Acknowledgement protocol: the auctioneer takes every task whose award is not acknowledged.
  - Closed-form or iterative expected utilisation and duplication.
- **Fleet size:** 3/30/300 agents with 10/100/1000 items (sim); 5 robots and 10 points (sim); 2 UAVs plus an auctioneer (real).
- **Sim or real:** both.
- **Communication model:** Bernoulli p ∈ [0, 1]. Gilbert–Elliott with a perfect good state, a dead bad state and an expected blackout of 100 messages (param). Real 802.11n UDP/LCM.
- **Failures tested:** message loss from perfect to none. No auctioneer failure.
- **Baselines:** the six auctions against each other. The combinatorial auction is optimal under perfect communication.
- **Main result:**
  - The best auction depends on loss level and objective.
  - G-Prim and Repeated G-Prim are relatively good under poor communication.
  - Resending winner data improves all multi-round auctions, and the gain grows with items and agents (sim).
  - Duplicated items follow p·q·E[…] (analytic).
  - Hardware: 8.9% drop; min-max path 23.811 m vs 24.0 m (real).
- **Leaves open:**
  - The auctioneer is itself a single point of failure, and its loss is not studied.
  - No peer-to-peer reallocation after the auction.
  - Collision avoidance in hardware was done by a *centralised* "Puppeteer" framework.
- **Fair central baseline:** the system *is* a central auctioneer on lossy links. Its built-in fallback (the auctioneer does all unacknowledged tasks) works like a simple backup plan. Robots act offline only on tasks they know they won.

**Record 2: Nayak, Yeotikar, Carrillo, Rudnick-Cohen, Jaffar, Patel, Azarm, Herrmann, Xu, Otte (2020).** "Experimental comparison of decentralized task allocation algorithms under imperfect communication", *IEEE RA-L* 5(2):572–579. DOI [10.1109/LRA.2019.2963646](https://doi.org/10.1109/LRA.2019.2963646).
- **Access:** FT (author-hosted IEEE PDF at [user.eng.umd.edu](https://user.eng.umd.edu/~mumu/files/nyc_RAL2020.pdf)).
- **Retraction:** none (OpenAlex is_retracted = false; Crossref no update-to).
- **Problem:** how five decentralised allocators trade travel against messages under imperfect communication.
- **Method:**
  - Algorithms: CBAA, ACBBA, DHBA, HIPC, PI.
  - Two scenarios: collaborative visit, and search-and-visit.
  - Metrics: maximum distance and maximum messages per agent.
  - Wilcoxon tests; 50 instances per box plot.
  - Tuned iteration counts (visit scenario): I = 2, 1, 2, 1, 1. Bundle sizes B = 25 (ACBBA) and 2 (PI).
- **Fleet size:** tuning at the median of 7 agents and 22 targets. The full ranges are in Table II, an image I could not extract.
- **Sim or real:** sim only (ROS Kinetic, point robots, map 100 × 100, speed 6 units/s).
- **Communication model:** full mesh with drops (param):
  - Bernoulli: 10 levels.
  - Gilbert–Elliott: pG = 1, pB = 0, pGG and pBB ∈ {0.1, 0.5, 0.9}, checked every 1 s.
  - Rayleigh: PT = 30 dB, PL0 = 40 dB, γ = 2.5, PS from −25 to −75 dB in 10 dB steps.
- **Failures tested:** message drops only.
- **Baselines:** the five algorithms against each other. No centralised or local-rule baseline.
- **Main result:** see Q1. The results are rankings and trade-offs, not absolute numbers in the text.
- **Leaves open:** duplicate and unassigned counts; partitions; dynamic failures; hardware. The authors list "moving and dynamically added targets" as future work.
- **Fair central baseline:** none. Agents keep moving and acting while messages drop, and the mission ends when every target has been visited at least once.

**Record 3: Bapat, Bora, Herrmann, Azarm, Xu, Otte (2022).** "Distributed task allocation algorithms for multi-agent systems with very low communication", *IEEE Access* 10:124083–124102. DOI [10.1109/ACCESS.2022.3224146](https://doi.org/10.1109/ACCESS.2022.3224146).
- **Access:** FT (open access, read from [author-hosted copy](https://user.eng.umd.edu/~mumu/files/bbh_Access2022.pdf)).
- **Retraction:** none (OpenAlex is_retracted = false; Crossref no update-to).
- **Problem:** allocation when message success is p ≲ 0.01 (the inequality symbol did not survive text extraction; the abstract's example is 0.01). Agents know the number of agents and the task locations, but not each other's positions.
- **Method:** "playbook" algorithms:
  - SDPbA: angular map slices, each with an equal number of targets.
  - TSPbA: a Christofides tour cut into near-equal-length pieces by agent ID.
  - After finishing its own share, each agent sweeps the other agents' shares in ID order, to cover tasks of destroyed or delayed agents.
  - Rare messages carry lists of completed tasks.
- **Fleet size:** 5 agents; 10–60 targets; 3 models × 5 levels × 6 target counts × 40 scenarios = 3,600 runs per algorithm and 21,600 in total (sim); timeout 100 s.
- **Sim or real:** sim only (ROS, Python/C++).
- **Communication model:** Bernoulli, Gilbert–Elliott (0.5 s step) and Rayleigh, each at 5 very low levels, C0 = none (param).
- **Failures tested:** very low communication and target count. Agent loss is a design rationale; I did not see agent-loss trials in the text I read.
- **Baselines:** ACBBA, DHBA, PIA, decentralised GA. No centralised baseline.
- **Main result:**
  - The playbooks win on real mission completion time when communication is very poor and there are more than 30 targets.
  - They lose when communication is "not very poor", when there are fewer than 30 targets, or on the agent-knowledge metric.
  - TSPbA beats SDPbA except at 10 targets.
  - The playbooks have smaller SDs (sim).
- **Leaves open:** duplicate counts; real robots; agents' unknown positions cause a "startup cost"; communication quality drifting over time.
- **Fair central baseline:** none. The playbook *is* effectively a pre-agreed backup plan that keeps working offline. It is the closest published analogue to a "simple backup plan" arm.

**Backward trail: key references checked**
- From Otte's 53 references (Crossref list): Choi 2009 (CBBA), Dias 2004 (TraderBots robustness), Dionne & Rabbath ACC 2007 (DTC with intermittent communications; identified only, [DOI 10.1109/ACC.2007.4282637](https://doi.org/10.1109/ACC.2007.4282637), not opened), Moore & Passino CDC 2004 (information delays; identified only), and Nanjanath & Gini RAS 2010 (repeated auctions; identified only). — [Crossref reference list for Otte 2020](https://api.crossref.org/works/10.1007/s10514-019-09828-5)
- From Nayak's references: Johnson et al. ACBBA (AIAA 2010/2011), HIPC (Johnson et al.), DHBA (Ismail & Sun 2017), PI (Zhao, Meng, Chung, IEEE T-Cybern 2016). These are algorithm sources, not communication-degradation studies. — [Nayak et al. 2020, FT](https://user.eng.umd.edu/~mumu/files/nyc_RAL2020.pdf)
- From Bapat's related work: Rantanen et al. [18] ("even when the communication is near-perfect, the algorithm becomes very inefficient due to redundant task assignments"), Alighanbari et al., Sujit et al., Radak et al., Carrillo et al. (metareasoning). — [Bapat et al. 2022, FT](https://user.eng.umd.edu/~mumu/files/bbh_Access2022.pdf)

**Forward trail: peer-reviewed citing papers that report communication-degradation results** (details in Q1, Q2, Q4, Q5):
- Verma 2025 (FT)
- Cao 2023/2025 (ABS)
- Raja 2022 (FT)
- Rachmut 2023 (FT)
- Bramblett & Bezzo 2023 (FT)
- Aznar 2026 (FT of preprint version)
- Carrillo 2021 (ABS)
- Chen et al. JACIII 2023 (SNIP/landing page)
- Aydın & Eksin TCST 2023 (ABS)
- Li et al. OL-CBBA ICPADS 2023 (ABS)
- Rodriguez et al. MRS 2025 (ABS)
- Wang et al. RAIIC 2023 (ABS)

Citation lists: [OpenAlex citing Nayak](https://api.openalex.org/works?filter=cites:W2997111539), [OpenAlex citing Bapat](https://api.openalex.org/works?filter=cites:W4312360021), [OpenAlex citing Otte](https://api.openalex.org/works?filter=cites:W2914661444).

Identified from the forward lists but not opened (titles only, not used as evidence):
- Drones 8(8):342 (2024), "A Distributed Task Allocation Method for Multi-UAV Systems in Communication-Constrained Environments"
- J. Supercomputing 2024, "… heterogeneous UAVs in dynamic and communication-constrained environments"
- ICCA 2024, "Two-Stage MRTA Algorithms in Local Communication Scenarios"
- RA-L 2024, "Attrition-Aware Adaptation for Multi-Agent Patrolling"
- RA-L 2024, "Distributed Task Allocation and Planning Under Temporal Logic and Communication Constraints"
- IEEE TIE 2023, "Distributed Gossip-Triggered Control for Robot Swarms With Limited Communication Range"
- AIAA SciTech 2026, "A Distributed Task Bundling Allocation Algorithm for Multi-UAV under Non-Ideal Communication Conditions"
- Information 17(12) 2026, "Agentic Supervisory Control … Meshtastic Backup Communication" (synthetic-data digital twin)

### Inferences
- The seed papers set the de facto benchmark method (the three loss models plus "visit all targets") but not a controller-failure benchmark. The follow-on study would extend them, not replicate them.

### Gaps
- Otte's forward-citation list showed 200 of 211 records. 11 were not inspected.
- I did not open the Bapat MS thesis or the other UMD dissertations; they are not peer-reviewed and were excluded.

---

## Q4. Were baselines fair: was there a central or simple local-rule baseline, and could robots keep working while disconnected?

### Takeaway
Most degradation studies compare decentralised allocators only with each other. Of the papers read in full, only Rachmut et al. (IJCAI 2023) put a centralised implementation under the same lossy, delayed links. Only Aznar et al. (2026) and Bapat et al. (2022) include a non-communicating or pre-planned baseline. Both found that ordinary consensus allocators can do no better than such a baseline when communication is poor. Robots kept working offline in nearly all studies, but the rules for doing so differ, and they drive whether loss becomes duplication or dropped tasks.

### Cited Findings
- **Centralised vs distributed under the same degraded links (Rachmut et al.):**
  - With delays, a central computer near the agents gave "a slight advantage"; placed far away, "the distributed version is substantially favourable".
  - With distance-dependent message loss, centralised FMC_TA quality was "substantially low even when the central computer is placed in the center of the map", because "agents fail to report new information to the central entity upon the discovery of tasks, and therefore the central entity does not assign active agents to handle them."
  - Source: [Rachmut et al. IJCAI 2023, FT](https://www.ijcai.org/proceedings/2023/0030.pdf)
- **Non-communicating baseline (Aznar et al.):** reactive CBBA (21,756 rescues) was statistically indistinguishable from a purely reactive, non-communicating BT agent (21,725). Only BT-integrated consensus variants were clearly better, at about 31,800 (sim). — [Aznar et al. 2026, FT of arXiv version](https://arxiv.org/pdf/2604.06813)
- **Pre-planned "playbook" baseline (Bapat et al.):** deterministic offline partitions beat ACBBA, DHBA, PIA and GA at very low communication with more than 30 targets. They lost at higher communication levels (sim). — [Bapat et al. 2022, FT](https://user.eng.umd.edu/~mumu/files/bbh_Access2022.pdf)
- **No central or local-rule baseline:** Nayak 2020 [FT](https://user.eng.umd.edu/~mumu/files/nyc_RAL2020.pdf); Verma 2025 [FT](https://ieeexplore.ieee.org/ielx8/6287639/10820123/11181077.pdf?arnumber=11181077); Raja 2022 [FT](https://ieeexplore.ieee.org/ielx7/6287639/9668973/09663359.pdf). Raja normalises reward against a centralised sequential greedy algorithm, but that algorithm is not run over the lossy network.
- **Bramblett & Bezzo:** compared against an always-connected "flock" and an unlimited-communication "ideal". There was no rendezvous-only or no-communication baseline. — [Frontiers 2023, FT](https://www.frontiersin.org/articles/10.3389/frobt.2023.1149439/full)
- **Working while disconnected:**
  - TraderBots "does not depend on communication to complete tasks", and robots keep executing their schedules (real). [Dias et al. 2004, FT-AM](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/dias_m_bernardine_2004_3/dias_m_bernardine_2004_3.pdf)
  - Nayak's agents move continuously while the algorithms run every 0.1 s (sim). [Nayak 2020, FT](https://user.eng.umd.edu/~mumu/files/nyc_RAL2020.pdf)
  - Otte's robots execute only tasks they know they won, and the auctioneer absorbs the rest. [Otte 2020, FT-AM](https://ottelab.com/html_stuff/pdf_files/otte.etal.AURO19.pdf)
  - In Rachmut's study, the synchronous distributed version deadlocks on loss. [IJCAI 2023, FT](https://www.ijcai.org/proceedings/2023/0030.pdf)

### Inferences
- A fair test of "P2P reallocation vs a simple backup plan" needs all three of the following. Only Rachmut, Aznar and Bapat come close to any of them, and none does all three.
  - The central controller runs over the *same* degraded link model.
  - A backup arm whose robots keep executing a pre-agreed or last-known plan offline. Examples are Bapat's playbook and Dias's "keep it and repeat rather than drop".
  - Counting of both duplicates and unassigned tasks.

### Gaps
- We found no published paper that compares (i) a central controller that *fails* mid-mission, (ii) a pre-agreed fallback plan and (iii) peer-to-peer reallocation within one experiment.

---

## Q5. Which robustness mechanisms help?

### Takeaway
The mechanisms with evidence behind them are:
- rebroadcasting state or winners (cheap; helps multi-round auctions);
- asynchronous, event-driven consensus (avoids deadlock; robust down to 10% delivery in one simulation);
- MAC-aware message scheduling and censoring;
- pre-agreed deterministic partitions for near-zero communication;
- adaptive switching of allocator by measured link quality;
- relays or planned rendezvous to keep or restore connectivity;
- a policy of keeping or repeating a task rather than dropping it.

Naive acknowledgements and resends help only while the channel has spare capacity.

### Cited Findings
- **Rebroadcasting earlier winners** improves agent utilisation and solution quality for every multi-round auction, with "no increase [in] the number of messages" (message size grows to O(m)) (sim). Naive resending helps only "if the communication requirements … are well below the limits of the communication channel" (analytic). — [Otte et al. 2020, FT-AM](https://ottelab.com/html_stuff/pdf_files/otte.etal.AURO19.pdf)
- **Acknowledgements:** "The acknowledgement can be lost as easily as the message", acknowledgements add load, and they do not cover total loss. TraderBots instead relies on frequent re-auctioning, not assuming every robot bids, monitoring connectivity to subcontractors, and continuous rescheduling. Message loss then gives "only minor degradations in solution efficiency" (claim; the table in Q1 shows +16% to +34% cost, real). — [Dias et al. 2004, FT-AM](https://publications.ri.cmu.edu/storage/publications/pub_files/pub4/dias_m_bernardine_2004_3/dias_m_bernardine_2004_3.pdf)
- **Asynchrony:** FMC_ATA is robust to latency and to loss down to 10% delivery, where synchronous FMC_TA deadlocks. It converges more slowly than FMC_TA near perfect communication because it sends many more messages (sim). — [Rachmut et al. 2023, FT](https://www.ijcai.org/proceedings/2023/0030.pdf)
- **MAC-aware censoring and scheduling (CA-CBBA):** about 15% throughput and about 10× faster convergence than CBBA under CSMA/CA collisions, plus fewer unassigned and conflicted tasks in a time-critical search-and-rescue case (sim). — [Raja et al. 2022, FT](https://ieeexplore.ieee.org/ielx7/6287639/9668973/09663359.pdf)
- **Event-triggered consensus with Behaviour Trees:** 27,853 messages against 81,153 to 271,415 for the alternatives. It stays top-tier at 30% loss and with agent attrition (sim). — [Aznar et al. 2026, FT of preprint version](https://arxiv.org/pdf/2604.06813)
- **Deterministic playbooks:** pre-agreed partitions plus sweeping of other agents' shares guarantee eventual completion with no messages, and win at very low communication with many targets (sim). — [Bapat et al. 2022, FT](https://user.eng.umd.edu/~mumu/files/bbh_Access2022.pdf)
- **Metareasoning switch:** heartbeat-based estimates of communication quality (Rayleigh) select which allocator to run. The resulting policy beat any single algorithm on max distance, messages or both in search and rescue, fire monitoring and ship protection (sim). — [Carrillo et al., IEEE Access 9:98712–98730 (2021), ABS](https://doi.org/10.1109/ACCESS.2021.3096229)
- **Information fusion added to Sequential and G-Prim auctions:** "significantly outperformed their original versions in most test instances, particularly in … low communication environments" (sim; no numbers on the landing page). — [Chen, Li, Liu, Li, JACIII 27(6):1142–1150 (2023), SNIP (landing page)](https://www.fujipress.jp/jaciii/jc/jacii002700061142); DOI [10.20965/jaciii.2023.p1142](https://doi.org/10.20965/jaciii.2023.p1142)
- **Online CBBA under weak communication:** "up to 22% improvement compared with CBBA" (sim). — [Li et al., ICPADS 2023, ABS](https://doi.org/10.1109/ICPADS60453.2023.00068)
- **Learning-aware voluntary communication with mobility control:** guarantees target coverage in finite time over fading or failing channels, and reduces communication attempts against an every-epoch benchmark (sim plus mobile-robot experiments). — [Aydın & Eksin, IEEE TCST 2023, ABS](https://doi.org/10.1109/TCST.2023.3296003)
- **Relays:** "CBBA with Relays" ensures connectivity during execution (sim plus field tests). [pre-2015 foundational] — [Ponda et al. 2012, ABS](https://doi.org/10.1109/JSAC.2012.120603)
- **Loss-propagation auction (ACALM):** higher efficiency than CBAA and GCAA for 5–120 robots, at the cost of more consensus rounds. Asynchronous operation is listed as unverified (sim). — [Rodriguez, Dong, Tarawneh, Lu, MRS 2025, ABS](https://doi.org/10.1109/MRS66243.2025.11357252)
- **Asynchronous token passing** for dynamically perceived tasks, tested in sim and on real robots. [pre-2015 foundational] — [Farinelli, Iocchi, Nardi, Ziparo, Proc. IEEE 2006, ABS](https://doi.org/10.1109/JPROC.2006.876937)

### Inferences
- For a central-controller or Wi-Fi failure, the cheapest high-evidence components are:
  - robots that keep executing their last-known plan;
  - a deterministic fallback partition for orphaned tasks (playbook-style);
  - asynchronous P2P re-auction with state rebroadcast when peers are in range.
- The evidence suggests P2P beats a fixed fallback only when peer links are not near zero (Bapat). Plain consensus can fail to beat a no-communication rule (Aznar).

### Gaps
- Mechanism costs on real Wi-Fi (airtime, collisions) were measured only in network simulators (Rantanen ns-3; Raja's in-house simulator). We found no published hardware study of P2P re-auction traffic on an industrial Wi-Fi fleet.

---

## Q6. AGV/AMR fleets specifically

### Takeaway
We found no published paper that measures how much work an AGV/AMR fleet loses when its central fleet manager or its Wi-Fi link fails. We also found none that compares peer-to-peer reallocation with a backup plan for such fleets. The AGV and intralogistics literature treats decentralisation mainly as a scalability or single-point-of-failure argument. In the one decentralised AGV paper found, vehicles that lose communication stop.

### Cited Findings
- In AGV systems "a central unit takes control of scheduling, routing, and dispatching decisions for all AGVs", whereas AMRs "can communicate and negotiate independently … and thus decentralize the decision-making process" (review). — [Fragapane, de Koster, Sgarbossa, Strandhagen, EJOR 2021, ABS](https://doi.org/10.1016/j.ejor.2021.01.019)
- Decentralised multi-AGV control for warehousing: vehicles plan their own paths and negotiate right of way. Central planning is described as unscalable and as a single point of failure. According to the snippet, a vehicle that loses communication stops immediately, and a waiting mode is added. — [Draganjac et al., IEEE T-ASE 13:1433–1447 (2016), SNIP](https://doi.org/10.1109/TASE.2016.2603781)
- A decentralised, prioritised AGV coordination algorithm with online tasks on a grid, plus a deadlock-resolving optimisation (benchmark instances). The abstract does not test communication failures. — [Tamási & Kis, IFAC-PapersOnLine 2021, ABS](https://doi.org/10.1016/j.ifacol.2021.08.155)
- QoS testing of an AGV-fleet communication system using SDN. The abstract gives no loss numbers. — [Marszałek et al., IEEE BigData 2023, ABS](https://doi.org/10.1109/BigData59044.2023.10386380)
- Decentralised resource management for industrial AGV systems; metadata only, no abstract was available to me. — [De Ryck, Versteyhe, Shariatmadar, J. Manuf. Syst. 2020, metadata only](https://doi.org/10.1016/j.jmsy.2019.11.003)
- Warehouse MRTA with metaheuristics in Isaac Sim. The abstract mentions no communication failures. — [Santos et al., Robotica 2026, ABS](https://doi.org/10.1017/S0263574726103798)
- Token-passing allocation for warehouse pickup and delivery:
  - Lifelong MAPD with Token Passing and with Token Passing plus Task Swaps. [Ma, Li, Kumar, Koenig, AAMAS 2017, SNIP](https://doi.org/10.65109/tnmo6004)
  - A multi-item extension with "similar quality to centralized approaches". [Contini & Farinelli, RAS 2021, SNIP](https://doi.org/10.1016/j.robot.2021.103871)
  
  Neither snippet shows tests under communication loss.
- In a Leeds study of decentralised intersection platooning for mobile-robot fleets, the vehicle–controller link is described (per snippet) as a single point of failure whose reliability is hard to evaluate in existing simulations. It is a motion-coordination paper, not a task-allocation one. — [Lambert, Romano, Watling, ICRSA 2020, SNIP (header and abstract seen)](https://doi.org/10.1145/3402597.3402603)
- The only allocation study set in an AMR-like indoor service fleet (an 80-robot hospital in ROS/Gazebo) found +34% to +74% rejected tasks under restricted-communication models (sim). — [Verma et al. 2025, FT](https://ieeexplore.ieee.org/ielx8/6287639/10820123/11181077.pdf?arnumber=11181077)

### Inferences
- For AGV fleets, "stop on link loss" is the documented default (Draganjac, snippet level). Under that rule, work lost during an outage is roughly vehicle-time stopped, not tasks reassigned. A follow-on study could take "stop and wait" as the naive baseline, "continue last plan" as the backup baseline, and P2P reallocation as the treatment.

### Gaps
- **AGV strand not saturated.** It was stopped for time budget, not because two searches in a row came back empty. The last searches added only marginal papers (Tamási & Kis; Marszałek; Fragapane), and none measured task loss from controller or Wi-Fi failure.
- I could not read the full Draganjac 2016 or De Ryck 2020 texts (ResearchGate blocked; paywalled).

---

## Preprints — not used as evidence

- Lott & Honary (arXiv 2609.13711, 2026), "Decentralized MRTA Under Degraded Communication: A Benchmark …". [ABS] Six allocators; 500 paired ten-target instances across 25 communication conditions. Across the 24 impaired conditions, DGA had mean MinMax 24.49 steps and DMCHBA 24.78; HIPC had mean MinSum 66.95. In ten-target pre-allocation, HIPC and DMCHBA stayed viable in every condition, while ACBBA, PI and DGA lost stability or viability (sim). — [arXiv](https://arxiv.org/abs/2609.13711)
- Lott & Honary (arXiv 2609.06273, 2026), "Bundle Length Tradeoffs … Under Degraded Communications". [ABS] Under 25% Bernoulli loss, the best MinSum bundle length moves from B = 12 to B = 2 for ACBBA and PI. Keeping the ideal-network setting costs 14.4% and 7.2% MinSum and 30.0% and 41.8% MinMax (sim). — [arXiv](https://arxiv.org/abs/2609.06273)
- Liu & Zhang (arXiv 2609.19208, 2026), CC-OPI. [ABS] A short communication range fragments the swarm into "transient information islands". The method interleaves negotiation with execution, adds version-based state synchronisation and a global-time emergency pool, and reaches about 0.80 task completion at a 250 m radius (sim). — [arXiv](https://arxiv.org/abs/2609.19208)
- Gui, Latif, Parasuraman (arXiv 2201.02750, 2022), message-expiration task management. [ABS] Resolves disconnection conflicts using distance and timestamp validation (Robotarium sim). The arXiv comment says "Accepted for Oral Presentation at the SWARM 2022 Conference"; I found no proceedings DOI. — [arXiv](https://arxiv.org/abs/2201.02750)
- Perukari & Khoroshevskaya (arXiv 2511.12879, 2025), resilient fleet resource allocation via consensus-ADMM. [ABS] "Reduces failure rates by 30–55% at matched cost", compared against an oracle central baseline (sim). — [arXiv](https://arxiv.org/abs/2511.12879)
- Hasibuzzaman (Research Square, 2026), "Trust-Gated Predictive Reallocation: A Bayesian Communication-Reliability Approach to Decentralized MRTA Under Lossy Networks". [Crossref title only] DOI [10.21203/rs.3.rs-10380825/v1](https://doi.org/10.21203/rs.3.rs-10380825/v1)
- arXiv 2604.06876 (2026), aggregate-programming multi-robot service prototype. [SNIP] A temporary network split lets two robots work the same task; on reconnection the higher-scoring robot keeps it. — [arXiv](https://arxiv.org/abs/2604.06876)
- arXiv 2112.15282 (2021), energy-aware MRTA for persistent tasks. [SNIP] A disconnected robot finishes its current task, heads toward the last known nearest robot, and rejoins auctions. — [arXiv](https://arxiv.org/abs/2112.15282)
- Note: Aznar et al. (arXiv 2604.06813) **is** published (Computer Communications 251:108499, 2026) and is used as evidence above, with the caveat that I read the preprint text.

---

## Search log

All entries are dated 2026-12-25. "Shown" is the number of results displayed. "New" is the number of new relevant papers (peer-reviewed unless stated). API lookups used generic requests with no personal data.

| # | Engine / database | Exact query | Shown | New relevant |
|---|---|---|---|---|
| 1 | Crossref API (DOI + reference list) | `10.1007/s10514-019-09828-5` | 1 record + 53 refs | 1 (Otte 2020); refs gave Choi 2009, Dias 2004, Dionne 2007, Otte MRS 2017 |
| 2 | Semantic Scholar API | `DOI:10.1007/s10514-019-09828-5` | 1 | 0 (abstract elided, status CLOSED) |
| 3 | Crossref API query.bibliographic | `Experimental comparison of decentralized task allocation algorithms under imperfect communication` (rows=5) | 5 | 1 (Nayak 2020) + 1 preprint (Hasibuzzaman) |
| 4 | Crossref API query.bibliographic | `Distributed task allocation very low communication Bapat IEEE Access` (rows=5) | 5 | 3 (Bapat 2022, CoLoSSI 2024, Raja 2022) |
| 5 | OpenAlex API (DOI) | the three seed DOIs | 3 | 0 (OA status, retraction flags) |
| 6 | Google-backed WebSearch | `Bapat "Distributed Task Allocation Algorithms for Multi-Agent Systems With Very Low Communication"` | 10 | 0 (full-text location) |
| 7 | WebSearch | `Otte Kuhlman Sofge auctions communication limited environments pdf` | 10 | 0 |
| 8 | WebSearch | `"Experimental Comparison of Decentralized Task Allocation Algorithms Under Imperfect Communication"` | 10 | 1 (Rantanen SECON 2019) + 1 preprint |
| 9 | WebSearch | `"Multi-robot task allocation with auctions in harsh communication environments" Otte` | 10 | 1 (Otte MRS 2017) + 1 preprint |
| 10 | WebSearch | `Rantanen "Decentralized task allocation in lossy networks" ACBBA redundant assignments` | 10 | 1 (Rantanen SAM 2018 + slides) |
| 11 | WebSearch | `consensus-based bundle algorithm robustness packet loss task conflicts` | 10 | 0 peer-reviewed (preprints only) |
| 12 | Crossref API query.bibliographic | `Performance of the Asynchronous Consensus Based Bundle Algorithm in Lossy Network Environments` | 3 | 0 (DOI confirmed) |
| 13 | Crossref API query.bibliographic | `Decentralized task allocation in lossy networks: A simulation study` | error (non-JSON) | 0 |
| 14 | Semantic Scholar API | `DOI:10.1109/SAHCN.2019.8824898` | 1 | 0 (abstract obtained) |
| 15 | OpenAlex API (DOI, abstracts) | Otte 2020, Otte MRS 2017, Rantanen SAM 2018, Nayak 2020 | 4 | 0 |
| 16 | WebSearch (extended) | `"G-Prim" auction "communication" Otte Autonomous Robots 2020 lossy "repeated" abstract` | 9 | 0 (found author manuscript) |
| 17 | OpenAlex API | `filter=cites:W2997111539` (citing Nayak) | 85 | 7 (Cao 2023, Verma 2025, ACALM 2025, Drones 2024, J Supercomp 2024, ICCA 2024, AIAA 2026) + 4 preprints |
| 18 | OpenAlex API | `filter=cites:W4312360021` (citing Bapat) | 13 | 2 (Attrition-aware RA-L 2024; Information 2026), titles only |
| 19 | OpenAlex API | `filter=cites:W2914661444` (citing Otte) | 200 of 211 | about 11 (Rachmut IJCAI 2023, Bramblett Frontiers 2023, Aydın TCST 2023, Chen JACIII 2023, OL-CBBA 2023, Wang RAIIC 2023, RA-L 2024 temporal logic, TIE 2023 gossip, Santos Robotica 2026, LNCS 2022 connectivity auction, IROS 2024 epistemic replanning) |
| 20 | OpenAlex API search | `task allocation network partition reconnection conflict robots` | 12 (of 151) | 0 |
| 21 | OpenAlex API search | `multi-robot task allocation intermittent communication` | 12 (of 8662) | 1 (Da Silva IROS 2024) |
| 22 | OpenAlex API search | `consensus-based bundle algorithm message loss` | rate-limited (twice) | n/a |
| 23 | OpenAlex API search | `market-based multirobot coordination communication failures robustness` | rate-limited (twice) | n/a |
| 24 | OpenAlex API search | `AGV fleet decentralized task allocation communication failure` | rate-limited (twice) | n/a |
| 25 | WebSearch | `"Empirical Study on Multi-Robot Task Allocation Under Communication Range Restrictions"` | 10 | 3 (Bai TSMC 2022, Lujak & Giordani 2011, Mosteo ICRA 2008) + preprints |
| 26 | WebSearch | `"Comparison of Distributed Task Allocation Algorithms Considering Non-Ideal Communication Factors"` | 10 | 0 (Cao already found) |
| 27 | Semantic Scholar API (batch) | 15 DOIs | HTTP 429 (twice) | n/a |
| 28 | OpenAlex API (DOI, abstracts) | 13 forward-citing DOIs | 13 | 0 (abstracts) |
| 29 | WebSearch (extended) | `decentralized AGV fleet task allocation Wi-Fi communication loss fleet manager failure` | 10 | 1 (Draganjac T-ASE 2016) + 1 preprint |
| 30 | WebSearch | `multi-robot task allocation network partition merge assignments reconnect duplicate tasks` | 10 | 0 peer-reviewed (Gui and 2112.15282 preprints) |
| 31 | WebSearch | `Dias Zinck Zlot Stentz "Robust multirobot coordination in dynamic environments" communication failures TraderBots` | 10 | 0 (full-text location for Dias 2004) |
| 32 | Crossref API query.bibliographic (6 lookups) | Choi/Brunet/How CBBA; Johnson LICA; Ponda connectivity; Mosteo limited range; Lujak & Giordani; Bai/Yan/Ge | 2–3 each (Choi lookup errored) | 2 (Johnson 2016 IEEE CSM tutorial; Ponda JSAC 2012) |
| 33 | OpenAlex API (DOI) | 11 foundational/key DOIs | 11 | 0 (abstracts, retraction flags) |
| 34 | WebSearch | `multi-agent pickup and delivery decentralized token passing limited communication range warehouse robots` | 10 | 2 (Ma AAMAS 2017; Contini & Farinelli RAS 2021) |
| 35 | WebSearch | `AGV system decentralized control communication loss vehicles stop "fleet manager" single point of failure study` | 10 | 1 (Lambert et al. ICRSA 2020, marginal) |
| 36 | Crossref API query.bibliographic | `decentralized task allocation automated guided vehicles auction` | 8 | 0 |
| 37 | Crossref API query.bibliographic | `resource management decentralized industrial automated guided vehicle systems` | 8 | 1 (De Ryck 2020) |
| 38 | Crossref API query.bibliographic | `AGV wireless communication failure fleet robustness decentralized` | 8 | 2 (Tamási & Kis 2021; Marszałek 2023), marginal |
| 39 | Crossref API query.bibliographic | `autonomous mobile robots intralogistics planning control literature review` | 8 | 1 (Fragapane 2021) |
| 40 | Crossref API query.bibliographic (3 lookups) | Draganjac decentralized multi-AGV; Ma lifelong MAPD; Contini & Farinelli multi-item | 2 each | 0 (DOIs confirmed) |
| 41 | Crossref API query.bibliographic (6 lookups) | message expiration (errored, retried); Farinelli token passing; Sariel-Talay MTRP; Dionne DTC (errored, retried); Kantaros intermittent; intermittent rendezvous | 3 each | 3 (Farinelli 2006; Sariel-Talay 2009; Kantaros 2019) |
| 42 | OpenAlex API (DOI) | Farinelli 2006; Sariel-Talay 2009; Da Silva 2024; Kantaros 2019 | 4 | 0 (abstracts) |
| 43 | WebSearch | `Gui Latif Parasuraman message expiration multi-robot task allocation disconnection published` | 10 | 0 |
| 44 | WebSearch | `decentralized task allocation disconnected subteams reconnection consensus conflict resolution timestamps robots partitioned network` | 10 | 0. **Partition strand stopped** (two in a row with no new paper) |
| 45 | arXiv API | `id_list=2609.13711,2609.06273,2609.19208,2511.12879,2604.06813,2201.02750,2401.10965` | 7 | 0 peer-reviewed (preprint section; 2604.06813 published version identified; 2401.10965 = Lujak et al., Complexity 2020) |
| 46 | Crossref + OpenAlex (retraction check) | 19 key DOIs (`update-to`, `relation`, `is_retracted`) | 19 | 0. No retraction or correction found |

Further strand-stop notes:
- **CBBA/consensus message-loss strand:** stopped after searches #11 and #26 both added no new peer-reviewed paper.
- **Seed citation trail:** complete for Nayak (85/85) and Bapat (13/13). For Otte, 200 of 211 citing records were inspected.

**Databases not reached or only partly reached:**
- IEEE Xplore HTML/PDF via WebFetch returned HTTP 418. Open-access PDFs were read with curl from IEEE "ielx" stamp URLs instead.
- SpringerLink article page returned HTTP 503 twice.
- ResearchGate was blocked.
- Semantic Scholar API returned HTTP 429 after the first calls.
- The OpenAlex *search* endpoint was rate-limited partway through; DOI lookups and cites: filters still worked.
- Not queried directly (reached only through Crossref and OpenAlex metadata): Google Scholar, ACM Digital Library, ScienceDirect, Taylor & Francis, MDPI search, AAAI, IJCAI (one PDF fetched) and AAMAS proceedings sites.
- CMU RI publications and the authors' lab sites (ottelab.com, user.eng.umd.edu) were reachable and supplied full texts.
