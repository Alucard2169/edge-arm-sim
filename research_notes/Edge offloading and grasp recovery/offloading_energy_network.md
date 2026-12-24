# Energy- and network-aware computation offloading for mobile robots and mobile manipulators (as of December 2026)

Scope: published work on deciding where robot perception runs (on the robot, or on an edge, fog or cloud server) under battery and wireless-network constraints. Grasp detection is the focus where it appears. Notes compiled 2026-12-24.

**Access labels used on every citation:**
- **full text read**: the paper itself was read
- **abstract only**: the publisher, DOI, proceedings or arXiv landing page was read, but not the body
- **search snippet only**: the source page could not be opened, or was not opened; the claim comes from a search-engine summary and needs checking before use

**Other conventions:**
- Pre-2021 sources are flagged **foundational**.
- Preprints are labelled **preprint**.
- No speed, latency or energy figure from this project's own runs is used. The thesis's findings appear only in words, as context.
- Papers already in `docs/phase2/lit_table.md` are not repeated unless they were re-opened in this pass.

---

## 1. Which published works decide robot perception/inference offloading on battery/energy and network state, what kind of policy do they use, and how do they compare with simple fixed rules?

### Takeaway
About ten robot papers make a run-time local-or-offload decision. They split into four kinds of policy:
- **Learned (DRL):** Chinchali 2019/2021; Penmetcha & Min 2021; Wang & Guo 2021.
- **Optimisation:** OROS (online MILP), Ijaz 2026 (per-epoch joint policy), and a game-theoretic CNN split (Li, Ota & Dong).
- **Hand-written threshold rules:**
  - Akbar 2020: a Wi-Fi signal threshold of −80 dBm
  - Tran 2026: latency and CPU thresholds with hysteresis
  - Kumar & Lu 2010: a closed-form energy break-even rule

**Comparisons with fixed policies.** Almost every paper compares against all-local and/or always-offload. Only Chinchali compares a learned policy with a tuned heuristic (a confidence threshold): 1.1–1.5× reward on hardware. No paper compares a learned policy with the best fixed threshold under battery limits.

**State the policies use.** Battery appears as an energy objective (Ijaz, OROS, Li-Ota-Dong, Wang-Guo), almost never as a state-of-charge input. Network state appears as one of:
- a query budget (Chinchali)
- measured latency (Tran)
- signal strength or packet loss (Akbar)
- a channel and congestion model (Ijaz)

### Cited findings

**Learned policies**

- **Chinchali et al., *Network offloading policies for cloud robotics: a learning-based approach*** (arXiv 1902.05703; RSS 2019 / Auton. Robots 2021 per `lit_table.md`; journal version not re-opened; foundational for the RSS version). [full text read]
  - **Task:** face detection and recognition on live video. A small FaceNet+SVM on a Jetson TX2 versus a larger cloud FaceNet/SVM.
  - **State:** frame-difference features, past robot and cloud predictions, time since the last queries, remaining query budget and time left. **No battery or energy state.** Bandwidth is abstracted as a query budget (0.10–1.0), and network stochasticity is not modelled in the MDP.
  - **Reward:** −α·loss − β·cost, with α = 1.0 and β = 7.0. Action cost is 0 for past predictions, 0.4 for the robot model and 8.0 for the cloud.
  - **Baselines:** random, all-robot, all-cloud, a robot-confidence threshold heuristic, and an oracle.
  - **Results:** in simulation, "at least 2.6×" the median reward of the benchmarks and 0.70× the oracle. On hardware, 1.6× all-robot, 1.35× all-cloud, 1.1–1.5× the confidence-threshold heuristics, and 0.82× the oracle.
  - **Correlation with confidence:** the offload decision is 51.7% (Spearman) correlated with robot-model confidence.
  - **Energy:** not modelled. The authors only say that the cost weights could reflect battery capacity. — [ar5iv 1902.05703](https://ar5iv.labs.arxiv.org/html/1902.05703)
- **M. Penmetcha, B.-C. Min, *A deep reinforcement learning-based dynamic computational offloading method for cloud robotics*,** IEEE Access 9, 2021, doi:10.1109/ACCESS.2021.3073902. [abstract only; PDF returned HTTP 403]
  - MDP solved with a DQN. Costs are latency and CPU availability, and the state assumes input data size affects execution time. Tested on a robot navigation testbed.
  - DQN accuracy was "at least 9" percentage points above an LSTM model.
  - The abstract does not mention battery, energy or bandwidth. — [Purdue e-Pubs record](https://docs.lib.purdue.edu/fund/151)
- **X. Wang, H. Guo, *Mobility-aware computation offloading for swarm robotics using deep reinforcement learning*,** IEEE CCNC 2021, doi:10.1109/CCNC49032.2021.9369456. [abstract only]
  - A DRL scheduler on the edge server. The abstract claims delay requirements are met with "minimum robot energy".
  - No numbers. The abstract does not say whether the work is simulation only. — [arXiv 2308.11154](https://arxiv.org/abs/2308.11154)

**Optimisation policies**

- **M. Groshev, L. Zanzi, C. Delgado, X. Li, A. de la Oliva, X. Costa-Perez, *Energy-aware joint orchestration of 5G and robots (OROS)*,** IEEE TNSM 2025, doi:10.1109/TNSM.2025.3555126. [full text read, arXiv v1]
  - **Method:** OROS "iteratively solves a Mixed-Integer Linear optimization problem" online, over a window of W steps, re-triggered by events. The field-test decision interval is 100 s.
  - **Energy model:** terms P_move, P_TX, P_RX, P_SEN, a battery limit B_max and a charging rate.
  - **Baseline:** static local deployment with no edge offloading.
  - **Results:** the baseline has "∼70% higher CPU load". The abstract claims "approximately ∼15% energy savings on the robots", from offloading object detection to the 5G edge and switching off unneeded sensors. The body does not show how the 15% was computed.
  - **Learning:** learned methods are left as future work. — [arXiv 2503.19613 (HTML)](https://arxiv.org/html/2503.19613v1); [abstract page](https://arxiv.org/abs/2503.19613)
- **A. Ijaz, H. Haghbayan, J. Plosila, E. Nigussie, *Battery-side energy efficiency of wirelessly connected robots using the JOCS policy*,** RE&PQJ 24(5), 2026, doi:10.64229/pe7ntg36. [abstract only in this pass; `lit_table.md` records pp. 36–41 read in full earlier]
  - **Decision:** per epoch and per pipeline stage, whether to offload, the compression level, transmit power and CPU frequency (DVFS).
  - **Admission:** offload requests are admitted "by battery energy saved per second of airtime", subject to a self-congestion feasibility test.
  - **Deadline penalty:** a missed perception deadline is priced at λ = 5.18 J.
  - **Results:** 8 robots per access point, −22.6% battery energy against run-to-deadline local execution, with zero missed deadlines. 24 robots, −19.5% against all-local and −31.9% against the best competing baseline.
  - **Caveat:** the congested-fleet advantage "requires recalibration to the measured channel". Simulated over 30 channel realisations. — [RE&PQJ article page](https://repqj.com/index.php/repqj/article/view/4707)
- **L. Li, K. Ota, M. Dong, *Sustainable CNN for robotic: an offloading game in the 3D vision computation*,** IEEE Trans. Sustainable Computing. The repository file name indicates vol. 4(1), pp. 67–76; the accepted-version header says 2017. Foundational. [abstract and introduction read]
  - A 92-layer point-cloud CNN. Each robot uploads raw data, computes the whole model, or computes part of it.
  - Formulated as a non-cooperative game with a heuristic solver. Energy-aware, evaluated in "simulations" only. — [Muroran IT repository PDF](https://muroran-it.repo.nii.ac.jp/record/10368/files/TSUSC_4_1_67_76.pdf)

**Hand-written rules**

- **A. Akbar, P. R. Lewis, E. Wanner, *A self-aware and scalable solution for efficient mobile-cloud hybrid robotics*,** Frontiers in Robotics and AI 7, 2020, doi:10.3389/frobt.2020.00102. Foundational. [full text read, first ~70%]
  - **Setting:** a Raspberry Pi–controlled Thymio-II doing a foraging task. Modules are offloaded at class, method or hybrid level.
  - **Policies compared:**
    - static offloading (C1)
    - robot-only (C3)
    - a "self-adaptive" rule that switches configuration on a **Wi-Fi signal threshold of −80 dBm** chosen by profiling
    - a "self-aware" rule driven by the robot's own observed packet loss
  - **Network emulation:** signal cycles from −32 to −90 dBm every 60 s. Packet loss is 0/20/50/80% across signal bands, and scenario 2 adds 100% congestion.
  - **Table 2, scenario 1:** robot-only 251 s; static offload 368 s at the lowest battery use; self-adaptive 259 s; self-aware 264 s.
  - **Table 2, scenario 2:** static offload 415 s with the highest battery use; self-aware 255 s with less battery than robot-only.
  - **Caveat on units:** battery is reported in "J" with values of 0.29–0.45. These look inconsistent with runs of 250–415 s, so check the PDF before reusing them.
  - **Authors' caveat:** the signal-threshold rule "would fall behind" under congestion that the signal level does not reveal. — [Frontiers full text](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00102/full)
- **T. Tran, J. Kua, T. Hoang, M. Tran, H. Lyu, J. Jin, *Edge-based QoS-aware adaptive task placement*,** IEEE INDIN 2026 (accepted). [full text read]
  - **Rule:** offload on high latency (above L_th) or high robot CPU (above U_r^H). Onload only when CPU falls below U_r^L, with a minimum dwell of N_min windows after each switch. No numeric thresholds are given.
  - **Testbed:** Raspberry Pi 3B/5 robots and a Pi 5 edge. netem one-way delay of μ = 25 ms, σ = 5 ms, with 2% loss.
  - **Deadline violations:** local execution reaches nearly 40% under CPU stress. Static offload exceeds 40% under network fault. Adaptive stays below 5% in all scenarios.
  - **Robot CPU:** about 85% local, 15% static offload, 55% adaptive.
  - **Energy:** not modelled. — [arXiv 2606.00552 (HTML)](https://arxiv.org/html/2606.00552)
- **K. Kumar, Y.-H. Lu, *Cloud computing for mobile users: can offloading computation save energy?*,** IEEE Computer 43(4):51–56, 2010. Foundational, pre-2015. [full text read, course-page copy]
  - **Rule:** energy saved = Pc·(C/M) − Pi·(C/S) − Ptr·(D/B). Offloading saves energy when this is positive, that is, when D/B is small relative to C/M and the server speed-up F = S/M is large.
  - **Worked example:** an iPAQ PDA with Pc ≈ 0.9 W, Pi ≈ 0.3 W and Ptr ≈ 1.3 W, and F ≈ 160. This gives a break-even bandwidth Bo ≈ 577.77 × D/C.
  - Pi is the device's power while **idle and waiting** for the server. — [PDF copy](https://www.cs.purdue.edu/homes/bb/cs590/handouts/computer.pdf)
- **Y. Nimmagadda, K. Kumar, Y.-H. Lu, C. S. G. Lee, *Real-time moving object recognition and tracking using computation offloading*,** IEEE/RSJ IROS 2010, pp. 2449–2455. Foundational, pre-2015. [search snippet only; the Purdue PDF returned HTTP 404 and the bibliographic page refused the connection]
  - Decides per module (motion detection, recognition, stereo, path planning) whether to run on the robot or a server, minimising total execution time to meet real-time constraints. — [Purdue HELPS PDF link (404 at access)](https://engineering.purdue.edu/HELPS/Publications/conference.html/papers/NimmagaddaKumarLuLee2010IROS.pdf)

**Measurement studies with no decision policy**

- **Dordevic, Albonico, Lewis, Malavolta, Lago, *Computation offloading for ground robotic systems communicating over WiFi: an empirical exploration on performance and energy trade-offs*,** Empirical Software Engineering 2023, doi:10.1007/s10664-023-10351-6. [The replication-package README was read; it confirms the authors, venue and offloaded tasks: SLAM/gmapping, amcl, move_base, find_object_2d. The paper's results are **search snippet only**: Springer returned HTTP 503 three times and the VU portal returned 403.]
  - A static on-board versus offloaded comparison on a TurtleBot3 Burger over continuously available Wi-Fi.
  - Per the snippets, offloading object recognition gives the largest drop in resource use and energy, and needs large bandwidth. — [replication package](https://github.com/S2-group/EMSE-2023-ros-offloading-tradeoffs-rep-pkg); [Springer page (503 at access)](https://link.springer.com/article/10.1007/s10664-023-10351-6)
- **Tanwani et al., *A fog robotics approach to deep robot learning: application to object recognition and grasp planning in surface decluttering*,** ICRA 2019. Foundational. [full text read]
  - No formal placement rule. The authors say the balance is "application and workload dependent" and that "simple application profiling may be used". — [ar5iv 1903.09589](https://ar5iv.labs.arxiv.org/html/1903.09589)
- **S. Pohland et al., *Offload or overload*,** arXiv 2603.18284, 2026. Preprint (Microsoft Research). [full text read, first ~87%]
  - No placement rule: "no single deployment strategy–onboard, edge, or cloud–is optimal for all deployment scenarios and use cases". — [arXiv 2603.18284 (HTML)](https://arxiv.org/html/2603.18284)

### Inferences
- Simple rules are not a strawman in this literature:
  - Kumar & Lu's break-even inequality is the canonical analytic rule.
  - Akbar 2020 and Tran 2026 are working threshold rules on link quality or latency.
  - The only quantified learned-over-heuristic margin on robot hardware is Chinchali's 1.1–1.5×. That was on a reward that mixes accuracy and query cost, with no energy and no outage model.
- Kumar & Lu's formula places the idle-while-waiting term Pi·(C/S) at the centre. If an add-on GPU stays powered while a request is served remotely, Pi includes the GPU's idle draw and the energy saving shrinks. That fits, qualitatively, the thesis's finding that the offloading gain comes from not keeping the GPU awake. This is an inference; no paper found states it for a robot GPU.
- Akbar 2020 is the nearest published analogue of "a threshold rule on link quality, for a battery robot, against static and robot-only". It is a tiny robot doing foraging, not grasp detection, and it is foundational (2020).

### Gaps
- No paper found uses **battery state of charge as an input** to a robot perception-offloading decision; battery appears only as an energy objective or a constraint. Queries: *offloading decision robot battery state of charge threshold rule edge perception* (patents only), plus the pre-2015 queries in the Search log. Pre-2015 checking found Kumar & Lu 2010 and Nimmagadda et al. 2010 (snippet only); neither uses state of charge.
- No paper found compares a **learned policy with the best tuned fixed rule** in a battery-limited manipulation task.
- The full results of Dordevic et al. (EMSE 2023) could not be read; their effect sizes are unverified here.
- Penmetcha & Min's state and reward could not be checked beyond the abstract.

---

## 2. What measured power/energy figures exist for robot onboard compute, radio transmission and whole-robot base power (2015 on)?

### Takeaway
Measured onboard-compute figures exist mainly for older Jetsons:
- **Jetson Xavier NX on a robot:** inference 13.35 W, transmission 4.25 W, standby 4.04 W (preprint).
- **Jetson TX1 robot module:** 11 W for SLAM, vision and speech together; 5 W when vision and speech are offloaded (preprint).

For newer and larger platforms there are battery sizes and baselines, but no published idle-versus-active split for Jetson Orin or Thor in a robot:
- Stretch 3: about 216 Wh, with a 30 W sensors-and-motors baseline
- TurtleBot 4: 26 Wh

NVIDIA's official documentation confirms that GPU rails can be power-gated at idle and in SC7, but gives no wattage or wake latency. No peer-reviewed paper was found that measures Jetson GPU sleep, wake energy or wake latency.

Radio figures come from smartphone Wi-Fi studies: transmit power of roughly 0.6–1.0 W for the radio component, with base/idle power often dominant. No robot paper reports energy per image upload directly.

### Cited findings

**Onboard compute (Jetson)**

- **Sun et al., *Hybrid-Parallel*,** arXiv 2405.19257, 2024. Preprint. [full text read]
  - **Platform:** custom four-wheeled and air-ground robots with a **Jetson Xavier NX 8 GB**. Motor energy is excluded and the measurement instrument is not named.
  - **Power by state (Table 3):**
    - inference (full GPU, CPU+GPU): 13.35 W
    - transmission (including the wireless card): 4.25 W
    - standby (no tasks): 4.04 W
  - **Link:** Wi-Fi 6, 80 MHz at 5 GHz, with a MediaTek MT76x2U USB card. Measured 93 Mbps indoors and 73 Mbps outdoors.
  - **Energy per inference, local:** Kapao 9.79 J (10.61 W) and AGRNav 4.86 J (8.11 W).
  - **Energy per inference, partitioned/offloaded:** 2.19–2.35 J (Kapao) and 2.26–2.63 J (AGRNav). — [arXiv 2405.19257 (HTML)](https://arxiv.org/html/2405.19257)
- **J. Tang, Y. Ren, S. Liu, *Real-time robot localization, vision, and speech recognition on Nvidia Jetson TX1*,** arXiv 1705.10945, 2017. Preprint, foundational. [full text read]
  - **All local:** the module "consumes 11 W", with the GPU at 3.5 W and the CPU at 4.2 W. "A 2200 mAh battery can power the device for about two hours". No battery voltage is given.
  - **Vision and speech offloaded, SLAM local:** "the module consumes 5 W" and the battery lasts "about five hours".
  - **Latency and CPU when offloaded:** object recognition returns within 100 ms and speech within 200 ms. Offloaded object recognition uses 12% CPU, against 25% CPU plus 70% GPU locally.
  - **Why SLAM stays local:** it needs a position update every 5 ms. — [arXiv 1705.10945 (PDF)](https://arxiv.org/pdf/1705.10945)
- **NVIDIA, *Jetson Linux Developer Guide r36.5: Platform power and performance, Orin series*** (official documentation; first ~75% of the page read).
  - **Deep sleep (SC7):** "VDD_CORE and VDD_CPU are powered off". DRAM and I/O rails stay on.
  - **Active state:** "VDD_GPU may be powered off and the companion GPU may be power-gated". Also: "The GPU, CV power rails might be turned off at idle by run time power management".
  - **Power values:** none for SC7 or idle. The page says only that active power "can range from tens of milliwatts to several watts".
  - **nvpmodel budgets:** AGX Orin 64 GB, MAXN/15/30 (default)/50 W. AGX Orin 32 GB, MAXN/15/30/40 W. Orin NX 16 GB, 10/15/25 W plus MAXN_SUPER modes up to 40 W. Orin Nano 8 GB, 7/15/25 W.
  - **Wake latency:** none given for SC7. The only wake value is for the core C7 idle state, 5000 µs. — [NVIDIA Jetson Linux r36.5 power page](https://docs.nvidia.com/jetson/archives/r36.5/DeveloperGuide/SD/PlatformPowerAndPerformance/JetsonOrinNanoSeriesJetsonOrinNxSeriesAndJetsonAgxOrinSeries.html)
- **Pohland et al.,** arXiv 2603.18284, 2026. Preprint. [full text read, first ~87%]
  - **Batteries:** Stretch 3 uses "two 12V batteries providing ∼216 Wh combined", with a "30W baseline power consumption of the robot's sensors and motors". TurtleBot 4 has "a 26 Wh battery (14.4 V nominal)".
  - **Offloading-side compute:** a Raspberry Pi 5 at "∼6W" is used only for transmission.
  - **Effect of onboard GPUs:** Jetson Thor drains batteries "by up to 160% (or a few hours)"; "the Thor consumes only marginally more power compared to the Orin AGX".
  - **Measurement:** power came from a Shelly Plug Gen 4 smart plug, and the per-workload averages are in a figure only.
  - **GPU sleep:** no statement on GPU sleep or power gating. — [arXiv 2603.18284 (HTML)](https://arxiv.org/html/2603.18284)

**Whole-robot sensors and base**

- **Groshev et al., OROS,** IEEE TNSM 2025. [full text read]
  - **Platform:** two Kobuki TurtleBot2 S2 robots with laptop batteries of 55 Wh and 60 Wh (4-cell).
  - **Sensor power (USB meter, 1 s sampling, 30-min runs):** camera about 1 W idle or started and 1.4 W working; lidar 1.25 W idle and 2 W started; drivers about 0.1 W.
  - **Compute:** the YOLO power difference between the two laptops is "5W".
  - **Base:** motor and base-battery power was not measured (left for future work). — [arXiv 2503.19613 (HTML)](https://arxiv.org/html/2503.19613v1)

**Radio**

- **S. K. Saha, P. Malik, S. Dharmeswaran, D. Koutsonikolas, *Revisiting 802.11 power consumption modeling in smartphones*,** IEEE WoWMoM 2016 (venue inferred from the file name and the "2016 IEEE" line). [full text read]
  - **Transmit power and bitrate:** Nexus S (802.11g) ρtx rises "from 753 mW to 1009 mW as the bitrate increases from 12 Mbps to 48 Mbps". On Galaxy S5 (802.11n, two spatial streams, MCS 9), moving from 20 to 40 MHz lowers ρtx "from 830 mW to 665 mW".
  - **Channel width:** idle power is 27–31% (Galaxy S3) and 8–21% (Galaxy S5) higher at 40 MHz than at 20 MHz.
  - **Per-frame cost:** the per-frame "cross-factor" varies by 2–12 mJ/frame across MCS.
  - **Base power:** "the idle/base power is often the primary contributor to the total power". Ignoring power-save mode significantly overestimates power. — [WoWMoM 2016 PDF](https://cse.buffalo.edu/faculty/dimitrio/publications/wowmom16.pdf)
- **Kumar & Lu 2010.** Foundational, pre-2015. [full text read]
  - PDA-class Ptr ≈ 1.3 W against Pc ≈ 0.9 W and Pi ≈ 0.3 W. — [PDF copy](https://www.cs.purdue.edu/homes/bb/cs590/handouts/computer.pdf)

**Energy budgets and other device studies**

- **A. Chavan, R. Joshi, M. Brocanelli, *Rethinking energy management for autonomous ground robots on a budget (PECC)*,** arXiv 2502.01858, 2025. Preprint, no venue listed. [abstract only]
  - Jointly tunes computing frequency and locomotion speed to an energy budget.
  - Up to 17% faster travel on the real robot and 31% in simulation, using 95% and 91% of the budget. — [arXiv 2502.01858](https://arxiv.org/abs/2502.01858)
- **Prashanthi S. K., S. A. Kesanapalli, Y. Simmhan,** ACM SIGMETRICS 2023 (arXiv 2509.20160 is the preprint). [abstract only]
  - Training time and energy across power modes on Jetson AGX Xavier, Xavier NX and Nano. The abstract gives no idle figures. — [arXiv 2509.20160](https://arxiv.org/abs/2509.20160)

### Inferences
- In Hybrid-Parallel's own figures, Xavier NX standby (4.04 W) is about 30% of full-inference power (13.35 W); the ratio is my arithmetic. Offloading while the board stays in standby therefore still costs about 4 W, and only a deeper sleep or rail-gating removes it. No paper found measures what that deeper state costs on a robot.
- Against Stretch 3's published 30 W baseline, a Jetson-class module drawing about 5–15 W (Tang 2017; Hybrid-Parallel) is a large share of base power. Offloading's battery effect is therefore material for light robots, consistent with Pohland's "several hours" statement. This combines numbers from different papers, so it is indicative only.
- The radio literature suggests per-upload energy is dominated by base/idle power and time on air, not by the payload's bits. Small depth images over a fast link therefore cost little compared with keeping a GPU awake. This is an inference from smartphone data; no robot paper measures it.

### Gaps
- **No peer-reviewed measurement** was found of Jetson Orin or Xavier GPU sleep, SC7 or rail-gated power, or of wake-up latency and energy on a robot.
  - Forum threads report about 1.0–1.1 W in SC7 for AGX Orin dev kits (module plus carrier). That is **search snippet only**; the threads were not opened and are not evidence.
  - Virtuoso (arXiv 2112.13076; ACM TODAES per the arXiv comments) reportedly gives Xavier NX idle power of 3.25/3.38/3.08 W in modes 0/2/4. That is **search snippet only**; the abstract page had no power figures.
  - A pre-2015-inclusive query on embedded-GPU power gating found only patents, a TX1 power-model preprint (arXiv 2006.12176) and a Tegra K1 energy-accounting paper (Stokke et al.), none opened.
- No robot paper reports **energy per image upload** (J per frame) for Wi-Fi.
- No published **whole-mobile-manipulator power breakdown** (base + arm + compute) was found. Candidates seen only in snippets: pNav (arXiv 2511.20467, preprint) and Mei et al. ICAR 2005 (foundational; PDF returned 404).

---

## 3. Which works report robot task throughput (items or picks per hour or per charge) rather than latency or energy alone, and which consider battery-limited versus time-limited operation?

### Takeaway
None of the offloading papers found reports picks or items per charge or per shift.
- **Grasp offloading** reports latency or cycle time and success rates: Tanwani 2019, FogROS 2021 and DNaaS 2018.
- **Energy papers** report battery hours or energy per mission: Tang 2017, Pohland 2026, OROS 2025 and Ijaz 2026.
- **Energy-budget versus performance framing** appears only outside offloading: PECC (2025 preprint) and Mei et al. (T-RO 2006, foundational, snippet only). No offloading paper separates battery-limited from time-limited operation.

### Cited findings

**Grasp offloading: latency and success**

- **Tanwani et al., ICRA 2019** (foundational). [full text read]
  - **Setting:** a Toyota HSR decluttering task, with Dex-Net grasp planning and MobileNet-SSD recognition served over a wireless network.
  - **Measured over 200 images (ms):**

    | Host | Recognition t(inf) | Recognition t(rtt) | Grasp planning t(inf) | Grasp planning t(rtt) |
    |---|---|---|---|---|
    | Edge GPU (Titan XP) | 33.27 ± 3.09 | 119.40 ± 12.06 | 1753.65 ± 201.38 | 1873.16 ± 211.57 |
    | EC2 East | 31.93 ± 1.53 | 437.63 ± 100.02 | 1906.59 ± 224.19 | 4418.34 ± 1040.59 |

  - The authors state that communication time dominates and that inference cycle time drops "nearly 4×" from EC2 East to the edge.
  - **Task results:** 86.85% grasping accuracy over 213 attempts on 185 objects, against 76.19% for a principal-axis baseline.
  - **Energy:** none. "Longer battery life" is mentioned only qualitatively. — [ar5iv 1903.09589](https://ar5iv.labs.arxiv.org/html/1903.09589)
- **K. Chen et al., *FogROS*,** IEEE CASE 2021 (venue from the file name). Foundational. [full text read, abstract and introduction]
  - SLAM, Dex-Net GPU grasp planning and multi-core motion planning moved to the cloud.
  - "Additional latency of 1.2 s, 0.6 s, and 0.5 s due to network communication", while "computation speed is improved by 4.5×, 5.2× and 31.5×". No energy and no throughput per hour. — [FogROS PDF](https://autolab.berkeley.edu/assets/publications/media/2021_CASE_FogROS.pdf)
- **P. Li, B. DeRose, J. Mahler, J. Aparicio Ojea, A. K. Tanwani, K. Goldberg, *Dex-Net as a Service (DNaaS)*,** IEEE CASE 2018, pp. 1420–1427, doi:10.1109/COASE.2018.8560447. Foundational. [proceedings record opened, but it has no abstract; timing is **search snippet only**: "under 75 seconds on average" per grasp request] — [NSF PAR record](https://par.nsf.gov/biblio/10110279-dex-net-service-dnaas-cloud-based-robust-robot-grasp-planning-system)

**Battery hours and energy per mission**

- **Tang et al. 2017** (preprint, foundational). [full text read]
  - Battery runtime is the only task-level outcome: "about two hours" all local and "about five hours" with vision and speech offloaded, on a 2200 mAh pack. — [arXiv 1705.10945](https://arxiv.org/pdf/1705.10945)
- **OROS,** TNSM 2025. [full text read]
  - The model-based "remaining movement time" shows YOLO object detection reaching zero remaining movement time by 8 h of operation. At short operation times all components fall between 3.41 and 3.86 h.
  - No battery-life gain for OROS against the baseline is reported in hours. — [arXiv 2503.19613 (HTML)](https://arxiv.org/html/2503.19613v1)
- **Pohland et al. 2026** (preprint). [full text read]
  - "Offloading compute can therefore substantially extend a robot's battery lifetime", and could add "several hours" for Stretch 3. No per-charge task counts.
  - Reports π0.5 task success, but not per hour or per charge. — [arXiv 2603.18284](https://arxiv.org/html/2603.18284)
- **Ijaz et al. 2026.** [abstract only this pass]
  - A fixed coverage mission: energy is minimised for that mission, and a late perception result is charged as extra locomotion energy (λ = 5.18 J). Not tasks per charge. — [RE&PQJ](https://repqj.com/index.php/repqj/article/view/4707)

**Energy-budget versus time framing (outside offloading)**

- **Chavan et al., PECC,** arXiv 2502.01858, 2025. Preprint. [abstract only]
  - The abstract contrasts fleet schedulers that "expect robots to use their full energy for maximum performance" with energy-efficient practice.
  - PECC maximises performance within an energy budget; the authors say it helps "when meeting an energy budget matters more than efficiency". Not offloading. — [arXiv 2502.01858](https://arxiv.org/abs/2502.01858)
- **Y. Mei, Y.-H. Lu, Y. C. Hu, C. S. G. Lee, *Deployment of mobile robots with energy and timing constraints*,** IEEE T-RO 22(3):507–522, 2006. Foundational, pre-2015. [search snippet only; the scispace PDF returned no content]
  - Coverage under both an energy budget and a deadline. Speed management maximises distance travelled. Reportedly 36% (open areas) and 32% (with obstacles) fewer robots than two heuristics. — [typeset/scispace PDF link (empty at access)](https://typeset.io/pdf/deployment-of-mobile-robots-with-energy-and-timing-2toi4kfdgt.pdf)
- **FogROS2-FT (IROS 2024)** ran a physical scan-pick-and-place (UR arm, suction gripper) with cloud perception, but reports latency and cost, not picks per hour (see section 4). — [FogROS2-FT PDF](https://autolab.berkeley.edu/assets/publications/media/2024_IROS_FogROS2_FT_final.pdf)

### Inferences
- Robot offloading papers use three yardsticks: latency, energy per mission and battery hours. Moving from battery hours to grasps delivered per charge or per shift needs a task model (cycle time, success, retries) on top. No offloading paper found builds that, so the thesis's distinction between a battery-limited and a time-limited shift has no direct published counterpart.
- Tang 2017's runtime gain (2 h to 5 h) is the published case where offloading changes how long the battery lasts. If a shift were time-limited and shorter than the all-local runtime, that gain would not change output. This is an inference about how the metric would behave; the paper does not discuss it.

### Gaps
- No published picks-per-charge or picks-per-shift figure for any offloading configuration was found.
- A DRL charging policy for autonomous order pickers (arXiv 2607.05683, preprint) was seen only in a search snippet and was not opened.
- Pre-2015 check: Mei et al. 2006 is the only earlier work found that treats energy and time limits together, and it does not involve offloading.

---

## 4. Which works treat intermittent connectivity (Wi-Fi outages, availability maps) for mobile manipulators?

### Takeaway
No peer-reviewed work was found that makes a mobile manipulator's perception-offloading decision depend on a map or forecast of link availability. The nearest work covers four separate pieces:
- surviving cloud-side faults (FogROS2-FT, by replication)
- a navigation fallback when the edge link drops (Mirus et al., ICRA 2024; snippet only)
- radio maps for communication-aware path planning (Gordon et al. 2026; RCAMP 2017, snippet only)
- switching offload configuration on signal strength or packet loss for a small battery robot (Akbar 2020; foundational)

Older mobile-computing work on "cyber foraging" under intermittent connectivity exists, but none of it concerns robots.

### Cited findings

**Cloud-side faults**

- **K. Chen et al., *FogROS2-FT: fault tolerant cloud robotics*,** IROS 2024 (venue from the file name). [full text read]
  - **Mechanism:** replicates stateless services across clouds and returns the first response.
  - **Faults handled:** cloud downtime, spot-VM preemption ("from 3% to over 20% chance of preemption") and network QoS slowdown.
  - **Results:** "up to 2.2x cost reduction and up to a 5.53x reduction on" P99 latency for motion planning. P99 down 2.0× and 2.1× for object detection and segmentation "under network slowdown and resource contention".
  - **Physical test:** a scan-pick-and-place with a UR arm and suction gripper.
  - **Limits:** robot-side Wi-Fi loss is not solved; multi-path Wi-Fi plus Ethernet is listed as future work. No energy model. — [FogROS2-FT PDF](https://autolab.berkeley.edu/assets/publications/media/2024_IROS_FogROS2_FT_final.pdf)
- **FogROS2-PLR** (ICRA 2025 per the file name; arXiv 2410.05562). [search snippet only]
  - Uses multiple independent networks (two 5G providers) for probabilistic latency reliability, in a driving experiment. — [arXiv 2410.05562](https://arxiv.org/pdf/2410.05562)

**Edge-link loss during navigation**

- **F. Mirus, F. Pasch, K.-U. Scholl, *Towards fault-tolerant deployment of mobile robot navigation in the edge: an experimental study*,** ICRA 2024. [search snippet only; the IEEE Xplore page returned no readable content]
  - A minimal fallback keeps navigation collision-free when the edge link fails, in a simulated warehouse with three scenarios. Navigation, not manipulation. — [IEEE Xplore 10611013](https://ieeexplore.ieee.org/document/10611013)

**Radio maps for path planning**

- **D. Gordon, M. B. Khan, T. Zugno, W. Yiqun, M. Boban, X. An, F. Dressler, *Communication-aware robot motion planning via online estimation of radio maps*,** 2026. Venue not identified; the PDF is on a university bibliography server. [full text read]
  - Converts ray-traced radio maps into service-specific QoS-to-risk maps for path planning.
  - In simulation, a "1.5 − 2× improvement in communication performance compared to shortest-path baselines".
  - Offloading appears only as motivation; there is no offload decision and no energy model. — [PDF](https://www.tkn.tu-berlin.de/bib/gordon2026communication-aware/gordon2026communication-aware.pdf)
- **Caccamo et al., *RCAMP: a resilient communication-aware motion planner*,** IROS 2017. Foundational. [search snippet only]
  - Models received signal strength with a Gaussian random field and replans to restore Wi-Fi coverage after link loss. — [arXiv 1710.09303](https://arxiv.org/pdf/1710.09303)

**Link-quality rules and emulated network faults**

- **Akbar et al. 2020** (foundational). [full text read]
  - Switches configuration when Wi-Fi signal crosses −80 dBm (self-adaptive) or on observed packet loss (self-aware).
  - Signal is emulated as a 60 s cycle with loss of up to 80%, plus a 100%-congestion scenario.
  - The signal rule lags when congestion is not visible in the signal level. — [Frontiers](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00102/full)
- **Tran et al., INDIN 2026.** [full text read]
  - Network-fault scenario via netem (25 ± 5 ms one-way, 2% loss). The threshold-plus-hysteresis rule keeps deadline violations below 5%, while static offload exceeds 40%. — [arXiv 2606.00552](https://arxiv.org/html/2606.00552)
- **Pohland et al. 2026** (preprint). [full text read]
  - "Wi-Fi latency can be from a few ms in an idle network to tens of ms in a busy one". An idle client's RTT reaches "close to 25ms in the mean and up to 50ms in the standard deviation" when other clients send 50 Mbps each.
  - π0.5 with three lossless 640×480 30 FPS cameras needs "∼100Mbps" uplink, or 12 and 6.5 Mbps with H.264. No outage modelling. — [arXiv 2603.18284](https://arxiv.org/html/2603.18284)
- **Chinchali et al.** [full text read]
  - Network stochasticity is not modelled in the MDP; bandwidth enters only as a query budget. — [ar5iv 1902.05703](https://ar5iv.labs.arxiv.org/html/1902.05703)
- **Dordevic et al. 2023** [search snippet only]
  - Experiments were run "under a continously-available WiFi network". — [replication package](https://github.com/S2-group/EMSE-2023-ros-offloading-tradeoffs-rep-pkg)

### Inferences
- Across the robot literature, link quality is handled in three ways: kept up (communication-aware path planning), tolerated (replication or fallback), or reacted to (threshold switching). None of these treats availability as a known fraction of a shift that decides, in advance, whether to carry or wake an onboard GPU. The thesis's "availability" axis therefore sits between Akbar 2020 (reactive thresholds) and Gordon 2026 / RCAMP (spatial radio maps).

### Gaps
- No paper found models Wi-Fi availability as an outage process (on/off with a duty fraction) for offloading on a mobile manipulator.
- **Pre-2015 check:** *cyber foraging intermittent connectivity offloading decision disconnected operation mobile robot 2010* returned only general mobile-computing work, seen in snippets and not opened:
  - a 2010 "Cirrus Cloud" work-in-progress paper on intermittent connectivity
  - a cyber-foraging taxonomy
  - a 2015 tactical-cloudlet paper

  None involves robots or energy-limited shifts.
- The Mirus et al. (ICRA 2024) and RCAMP texts were not read; their details are unverified.

---

## 5. What is the closest prior work to the thesis, and what clearly remains unaddressed?

### Takeaway
No single paper covers the thesis's combination; the closest works each cover part of it:
- **Ijaz et al. 2026** (peer-reviewed, simulation): energy-aware perception offloading for battery robots.
- **OROS (TNSM 2025):** measured energy with an optimiser.
- **Akbar et al. 2020** (foundational): a simple link-quality threshold rule on a battery robot, compared with static and robot-only.
- **Chinchali et al.:** learned against threshold policies.
- **Tanwani 2019 and FogROS 2021:** grasp-specific offloading, latency only.

Five things remain unaddressed in what was found:
1. treating sleep versus wake of an onboard GPU as the energy mechanism
2. grasps delivered per charge or per shift as the outcome
3. whether a shift ends on battery or on time
4. link availability as a duty fraction
5. a comparison of adaptive rules against the best fixed rule for grasp detection

### Cited findings

**Closest works and how they differ from the thesis**

- **Ijaz et al. 2026, JOCS.** [abstract only this pass; full text per `lit_table.md`] — [RE&PQJ](https://repqj.com/index.php/repqj/article/view/4707)
  - Closest on **energy-aware offloading for battery robots**: battery energy per mission, a CPU with DVFS, compression and transmit power, and fleet congestion.
  - Differences from the thesis:
    - fixed-mission energy minimisation, not items per charge or shift
    - detection mAP, not grasp success
    - CPU DVFS, not GPU sleep and wake
    - congestion, not outages
- **OROS (Groshev et al., TNSM 2025).** [full text read] — [arXiv 2503.19613](https://arxiv.org/html/2503.19613v1)
  - Closest **measured** system: an online MILP, offloading object detection to a 5G edge, sensor duty-cycling, about 15% energy saving (abstract).
  - Differences: navigation and sensing on TurtleBot2, no manipulation, and base or motor power not measured.
- **Akbar et al. 2020.** [full text read] — [Frontiers](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00102/full)
  - Closest on a **simple threshold rule on link quality** (−80 dBm) on a battery robot, against static offload and robot-only.
  - Differences: foraging, not grasp detection; tiny compute; no GPU; no shift model.
- **Chinchali et al. 2019/2021.** [full text read, RSS/arXiv version] — [ar5iv](https://ar5iv.labs.arxiv.org/html/1902.05703)
  - Closest on **learned against threshold policies** (1.1–1.5× over confidence thresholds on hardware).
  - Differences: no energy model, no outage model, face recognition.
- **Tanwani et al. 2019 and Chen et al. 2021 (FogROS).** [full text read] — [ar5iv](https://ar5iv.labs.arxiv.org/html/1903.09589); [FogROS PDF](https://autolab.berkeley.edu/assets/publications/media/2021_CASE_FogROS.pdf)
  - Closest **grasp-specific** offloading (Dex-Net served from the edge or cloud).
  - Differences: latency and cycle time only, no energy, no decision rule.
- **Kumar & Lu 2010.** [full text read] — [PDF copy](https://www.cs.purdue.edu/homes/bb/cs590/handouts/computer.pdf)
  - The analytic **break-even rule**, with an explicit idle-while-waiting term. Foundational, not robotics.
- **Pohland et al. 2026.** Preprint, not used as the basis of any gap. [full text read] — [arXiv 2603.18284](https://arxiv.org/html/2603.18284)
  - Closest on **onboard GPU battery cost** for mobile manipulators (Stretch 3, Jetson Orin/Thor), but measurement only.

### Inferences
- **GPU sleep versus awake.** The documentation confirms the hardware can power-gate the GPU (NVIDIA r36.5). No robot paper found treats GPU sleep, wake latency or wake energy as part of the offloading decision. Hybrid-Parallel's standby figure (4.04 W) is a preprint value.
- **Items per charge or shift, and battery- versus time-limited shifts.** No offloading paper found uses grasps or picks delivered per charge or per shift as the objective, or separates shifts that end on battery from shifts that end on time. PECC and Mei 2006 consider energy budgets with performance or deadlines, but not offloading.
- **Availability as a duty fraction.** No paper found takes link availability as a duty fraction and asks when a threshold rule on it is enough. Akbar 2020 (reactive, foundational) and Tran 2026 (latency and CPU thresholds, no energy) are the nearest.
- **Adaptive against the best fixed rule.** No paper found measures how much adaptive policies add over the best fixed policy under battery limits for grasp detection. Chinchali compares against heuristics, but on a different task, objective and network model.
- **Evidence behind these gap claims.** They rest on peer-reviewed sources: Ijaz, OROS, Akbar, Chinchali, Tran, Tanwani, FogROS and Kumar & Lu. Preprints (Pohland, Hybrid-Parallel, Tang) only illustrate.

### Gaps
- IEEE Xplore, ACM DL and Google Scholar were not searched directly; coverage came from a general web search engine and landing pages. A paper combining these elements may exist and not have surfaced.
- Not re-opened in this pass, so not used here: Tan & Zhang 2026 (master's thesis), Grasp-HGN 2025 and Wu et al. 2026 (arXiv 2612.00574). See `lit_table.md`.
- No published GR-ConvNet or GG-CNN2 power or energy measurement on a Jetson was found; no query targeted it specifically.

---

## Search log

**Tool:** "WebSearch" is the agent's general web search engine, in standard mode for every query. **Useful hits** counts results that led to a source cited or explicitly assessed above. Patents, forums and aggregators are not counted. Run on 2026-12-24.

| # | Tool | Exact query | Useful hits |
|---|---|---|---|
| 1 | WebSearch | `deep reinforcement learning computation offloading cloud robotics battery network latency` | 3 (Chinchali; Penmetcha & Min; Wang & Guo) |
| 2 | WebSearch | `energy-aware computation offloading mobile robot edge server measured energy` | 2 (OROS; Dordevic et al.) |
| 3 | WebSearch | `Jetson AGX Orin power consumption idle measurement paper inference energy` | 1 (Prashanthi et al.: abstract had no idle figures). Others were forums or LLM/edge preprints |
| 4 | WebSearch | `FogROS2 fault tolerant cloud robotics intermittent connectivity` | 2 (FogROS2-FT; FogROS2-PLR) |
| 5 | WebSearch | `fog robotics grasp planning edge cloud latency Tanwani decluttering` | 1 (Tanwani et al. 2019) |
| 6 | WebSearch | `mobile robot energy consumption breakdown computing sensors motors measurement` | 1 (PECC). pNav and Mei 2005 were seen but not opened or not reachable |
| 7 | WebSearch | `computation offloading ground robotic systems WiFi empirical exploration performance energy trade-offs` | 1 (Dordevic et al.) |
| 8 | WebSearch | `Penmetcha Min deep reinforcement learning dynamic computational offloading cloud robotics battery` | 1 (Penmetcha & Min record) |
| 9 | WebSearch | `offloading decision robot battery state of charge threshold rule edge perception` | 0 (patents only) |
| 10 | WebSearch | `connectivity-aware offloading mobile robot Wi-Fi coverage map signal strength path` | 2 (Gordon et al. 2026; RCAMP) |
| 11 | WebSearch | `mobile manipulator battery life picks per charge throughput energy model warehouse` | 0 peer-reviewed (1 preprint seen in a snippet; patents) |
| 12 | WebSearch | `Jetson Xavier NX power measured idle versus inference watts robot onboard GPU energy study 2022` | 2 (Hybrid-Parallel; Virtuoso, snippet) |
| 13 | WebSearch | `Jetson AGX Orin SC7 suspend power consumption developer guide power management` | 1 (NVIDIA Jetson Linux r36.5 docs) |
| 14 | WebSearch | `WiFi 802.11ac energy per bit transmission power model measurement upload image offloading` | 1 (Saha et al. WoWMoM 2016) |
| 15 | WebSearch (pre-2015 check) | `Nimmagadda Kumar Lu Lee real-time moving object recognition tracking computation offloading robot IROS 2010` | 1 (Nimmagadda et al. 2010) |
| 16 | WebSearch (pre-2015 check) | `Mei Lu Hu Lee deployment of mobile robots with energy and timing constraints` | 1 (Mei et al. T-RO 2006) |
| 17 | WebSearch (pre-2015 check) | `Kumar Lu "Cloud computing for mobile users: can offloading computation save energy"` | 1 (Kumar & Lu 2010) |
| 18 | WebSearch | `"fault-tolerant deployment of mobile robot navigation in the edge" ICRA 2024` | 1 (Mirus et al.) |
| 19 | WebSearch | `mobile manipulator edge offloading Wi-Fi disconnection fallback onboard grasping experiment` | 0 new peer-reviewed (a Waterloo master's thesis seen, not used) |
| 20 | WebSearch (pre-2015 check) | `cloud robotics offloading save robot battery energy 2012 2013 2014 experiment` | 1 (Tang et al. 2017); 0 pre-2015 |
| 21 | WebSearch | `"Dex-Net as a Service" fog robotics grasp planning cloud latency CASE 2018` | 2 (DNaaS; FogROS 2021) |
| 22 | WebSearch (pre-2015 check) | `robot computation offloading energy decision wireless server 2008 2009 2011 mobile robot` | 1 (Li, Ota & Dong, TSUSC); 0 pre-2015 |
| 23 | WebSearch (pre-2015 check) | `cyber foraging intermittent connectivity offloading decision disconnected operation mobile robot 2010` | 1 (Akbar et al. 2020). The pre-2015 cyber-foraging hits were not robot-related |
| 24 | WebSearch (pre-2015 check) | `embedded GPU power gating idle energy wake-up latency measurement mobile SoC Tegra` | 0 opened (TX1 power-model preprint and Tegra K1 paper seen in snippets; patents) |

**Page lookups (WebFetch), with access level:**
- **Full text read:**
  - OROS (arXiv HTML)
  - Hybrid-Parallel (arXiv HTML)
  - Pohland (arXiv HTML, first ~87%)
  - Chinchali (ar5iv)
  - Tanwani (ar5iv)
  - Tran (arXiv HTML)
  - Akbar (Frontiers, first ~70%)
  - NVIDIA r36.5 power page (first ~75%)
  - Kumar & Lu, Tang et al., Saha et al., FogROS2-FT, FogROS, Gordon et al. and Li-Ota-Dong (introduction only). For these, WebFetch returned binary PDFs, and their text was extracted locally with `pdftotext` (document text extraction only; no code run).
- **Abstract or record page only:** PECC, Penmetcha & Min, Wang & Guo, Prashanthi et al., Virtuoso, Ijaz (RE&PQJ page via DOI redirect), DNaaS (NSF PAR record).
- **Failed:**
  - Springer EMSE PDF and article page (HTTP 503, three times); VU portal (403)
  - Purdue Penmetcha PDF (403)
  - Purdue HELPS PDFs for Nimmagadda 2010 and Mei 2005 (404); researchr (connection refused)
  - IEEE Xplore 10611013 (empty)
  - scispace PDF for Mei 2006 (empty)
  - GitHub replication-package README for Dordevic et al. (read, but it is not the paper)

**Not searched:** IEEE Xplore, ACM DL, Google Scholar and Semantic Scholar directly. No database API (OpenAlex or arXiv) was queried in this pass.

---

## Future work ideas

These are ideas only; they are not proposals.

- A published measurement of Jetson Orin GPU rail-gated or SC7 power, and of wake latency and energy, on a mobile manipulator would close the main evidence gap behind the "GPU awake versus asleep" mechanism.
- Results reported as grasps per charge and per shift, rather than as energy or latency alone, would make offloading papers comparable with the thesis's outcome measure.
