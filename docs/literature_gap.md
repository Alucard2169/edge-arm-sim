# Literature revision and research gap (P1-4, W9, W12)

Written 2026-11-28. Every claim below was checked against the source named, in this session, unless marked "not checked". Slide numbers refer to `Deepanshu_2522203__Mtech_1stPresentation_-1.pdf` (22 slides).

## 1. Work missing from the slides

| Work | What it does | Why it matters for the gap |
| --- | --- | --- |
| Mao, Zhang, Letaief, "Dynamic Computation Offloading for Mobile-Edge Computing with Energy Harvesting Devices", IEEE JSAC 34(12):3590-3605, 2016, doi:10.1109/JSAC.2016.2611964 | Online, training-free (Lyapunov) offloading for battery-powered, energy-harvesting devices. Decisions depend only on the current system state. | Its Remark 2 states that the optimal offloading transmit power depends on both the battery energy level and the channel state. Battery-plus-channel offloading without training exists; the slide-10 claim "no existing work" is false as worded. |
| Pohland et al., "Offload or Overload: A Platform Measurement Study of Mobile Robotic Manipulation Workloads", arXiv:2603.18284, 2026 | First measurement study of mobile-manipulation workloads on onboard, edge and cloud GPUs (Stretch 3, TurtleBot 4; Jetson Orin AGX, Thor, Orin Nano). | Shows that larger onboard GPUs shorten robot battery life by hours and that added network latency and compression reduce task accuracy. It measures; it proposes no per-pick placement rule. |
| Sun et al., "RRTO: A High-Performance Transparent Offloading System for Model Inference in Mobile Edge Computing", arXiv:2507.21739, 2025 | Transparent CUDA offloading for a Jetson Xavier NX robot. | Table II gives the robot power states this simulator uses (inference 13.35 W, communication 4.25 W, standby 4.04 W, excluding motors). |
| Chinchali et al., "Network Offloading Policies for Cloud Robotics: a Learning-based Approach", RSS 2019; extended in Autonomous Robots 45(7):997-1012, 2021 | Already on slide 9. | The paper offloads "if they are uncertain locally": a confidence-based offloading rule. The cascade baseline (P1-3) is therefore prior work, not a contribution of this thesis. |
| vAccSOL, arXiv:2603.16685, 2026 (not read in full) | Hardware-optimised inference with edge offloading for mobile robots. | Reports up to 80% lower robot-side power with edge offloading. Read before the thesis cites it. |
| COHORT, Anwar et al., arXiv:2603.10436, 2026 (not read in full) | Collaborative DNN inference across multiple robots with hybrid RL; logs state of charge, RTT and RSSI. | Multi-robot and learned; relevant to P2-4 (fleet contention). |

## 2. Corrections to citations on the slides and in code

| Claim | Where | Previous source | Finding | Replacement |
| --- | --- | --- | --- | --- |
| "Battery runs out mid-shift" for always-heavy | slide 11 | DVFO [5] | DVFO (IEEE TMC 23(10):9042-9060, 2024) co-optimises DVFS and offloading with deep RL for six general DNN models on three edge devices (abstract). The abstract makes no claim about robots or shifts; full text not read. | Pohland et al. 2026 (onboard GPUs drain batteries hours faster) and the Hello Robot Stretch 3 specification (5 h runtime at light CPU load, 2 h at high CPU load). |
| "Onboard compute can cut a light robot's runtime from about 5 h to 2 h" | slide 12 | none | Verified: Hello Robot's Stretch 3 product page lists "5 hour runtime (light CPU), 2 hour runtime (high CPU)". | Cite hello-robot.com (Stretch 3 specification). |
| Light model accuracy 0.85 | slide 11, `sim/paths.py` | TinyML survey [6] | The survey covers microcontroller ML; it does not give a grasp success rate. | Morrison, Corke, Leitner, IJRR 39(2-3) 2020: GG-CNN 84% (adversarial objects), 94% (household). |
| Heavy model latency 400 ms, success 0.95 | `sim/paths.py` | DVFO "baseline", "typical" | No source found for either figure. | Kumra, Joshi, Sahin, IROS 2020: GR-ConvNet about 20 ms on a GPU, 95.4% household, 93% adversarial. Embedded latency is a modelling choice (`docs/parameters.md`). |
| Channel model "path loss gamma 3.5, sigma 6 dB" | slide 16 | Rappaport [1] | The code values came from an LDROA reproduction; g0 = 5e-8 puts the link below 1 Mbps within about 10 m (`results/p0-3-fc833fb/rate_vs_distance.png`). | 3GPP TR 38.901 InF path loss and shadow-fading correlation distance; Gudmundson 1991 for the correlation model; IEEE 802.11-2020 Table 21-25 for MCS sensitivity. |
| Robot power states | new | none | Verified in RRTO Table II. | RRTO. |
| AGV battery and runtime | new | none | MiR250 1.63 kWh; MC250 mobile cobot up to 4.5 h (100% to 10%); MiR250 13 h (reseller page). | MiR / Konica Minolta specification pages (`sim/params.py`). |
| xArm 6 power | new | none | UFactory specification: min 8.4 W, typical 200 W, max 400 W. | UFactory xArm 6 specification. |

## 3. Narrowed gap statement

Old (slide 10): "No existing work lets a mobile, battery-powered robot choose where to run its vision before every pick using remaining battery and network together, with a simple, explainable rule."

Proposed: "Battery- and channel-aware offloading without training exists for mobile and energy-harvesting devices (Mao et al. 2016), and robot offloading work either learns opaque policies (Chinchali et al. 2019) or measures workloads without a placement policy (Pohland et al. 2026). It is not known whether conditioning perception placement on battery state changes how many items a battery-powered mobile manipulator delivers per shift, once arm motion, base power, retries, grasp success and the wireless channel are charged at measured or cited values, nor whether the value of such conditioning can be predicted from platform parameters before a placement policy is designed. This thesis answers that question for two robot classes, bounds the value of a battery bit analytically, and tests whether the bound predicts it."

(Revised 2026-11-28 after the session-3 results: "grasp success" and the prediction clause added; see `docs/objective.md` change log.)

Short version for slides (owner's choice, 2026-11-28; consistent with the full statement above, which stays the reference for the thesis): "A battery-powered mobile robot arm must decide, before every pick, whether to run grasp detection on a large onboard model, a small onboard model, or an edge server, while its battery and Wi-Fi change during the shift. It is not known whether using the battery level in this decision increases the items delivered per shift, or how to predict in advance when it would."

The thesis's results (`docs/findings.md`) change what can be claimed as new: the contribution becomes the quantified answer (when a battery bit can matter, and how much), not a rule that beats the alternatives.

## 4. Changes to the gap table (slide 10)

- Add rows for Mao et al. 2016 (Battery yes, Network yes, No training yes, Robot no) and Pohland et al. 2026 (Battery measured, Network yes, no decision rule, Robot yes).
- Add a "Task success modelled" column (this work: yes, retries and cited per-model success; most offloading papers: no).
- Add a "Real hardware" column (this work: no, simulation only).
- Remove the "Robot" tick for this work unless the column is renamed "Robot (simulated)".

## 5. Citation checklist

| Claim | Source | Checked | Result |
| --- | --- | --- | --- |
| Battery level used in online offloading | Mao et al. 2016 | yes | Supported (Remark 2: battery energy level and channel state) |
| Onboard GPU shortens mobile manipulator runtime by hours | Pohland et al. 2026 | yes | Supported (abstract, Sec. 5.3) |
| Robot power: inference 13.35 W, comms 4.25 W, standby 4.04 W | RRTO Table II | yes | Supported (excludes motor power) |
| 400 ms grasp-network latency on Jetson | DVFO | abstract only | The abstract covers six general DNN models, no grasp network; figure not supported, removed |
| 0.85 light-model success | TinyML survey | yes | Not supported; replaced with GG-CNN figures |
| "5 h to 2 h" runtime | Hello Robot Stretch 3 page | yes | Supported |
| GR-ConvNet as heavy model | Kumra et al. IROS 2020 | yes | 95.4% household, 93% adversarial, about 20 ms |
| Correlated shadowing model | Gudmundson 1991 | yes (bibliographic) | Electronics Letters 27(23):2145-2146 |
| InF path loss and correlation distance | 3GPP TR 38.901 V16.1.0 | yes | Table 7.4.1-1; Table 7.5-6 Part-3 (10 m) |
| Uncertainty-triggered offloading is prior work | Chinchali et al. 2019 | yes (abstract) | Supported |

## 6. Novelty check for the fluid-bound criterion (F8), 2026-11-28

Web search (general and arXiv/IEEE/MDPI results; mostly abstracts and search snippets, not full texts), session 3. Queries covered: bounds on the value of battery-state information in offloading; LP and time-sharing bounds under time and energy budgets; fluid relaxations for energy-constrained robot throughput; battery-aware offloading for robots; grasp-detection offloading.

**The mathematics is classical; do not claim it as new.**

| Prior result | What it says | Relation to F8 |
| --- | --- | --- |
| Ishihara and Yasuura, "Voltage scheduling problem for dynamically variable voltage processors", ISLPED 1998 | Under a deadline, the energy-optimal schedule uses at most two voltage levels, those bracketing the ideal voltage. | Same structure: two linear budgets (time, energy) make the optimum a mix of at most two modes. |
| Altman, *Constrained Markov Decision Processes*, 1999; Piunovskiy et al. on extreme occupation measures (2024) | With J constraints, an optimal policy is a mixture of at most J+1 deterministic stationary policies (LP over occupation measures). | Explains why no battery-conditioned policy beats the best mixture of fixed paths in the fluid limit. |
| Time-sharing between corner points (multiple-access information theory; operating-point time-sharing in wireless configuration) | Points on the boundary of an achievable region are reached by time-sharing two corner points. | Same convex-hull argument. |

**Applied work found does not use it this way.** Battery- or energy-aware offloading exists for mobile and energy-harvesting devices (Mao et al. 2016, Lyapunov; deadline and battery-aware UAV offloading with an ILP upper bound on its own objective, arXiv:2201.10361; SoC-driven DRL offloading in renewable-powered MEC, MDPI 2026). Robot offloading work measures energy and latency (Pohland et al. 2026; vAccSOL, arXiv:2603.16685; OROS 5G robot orchestration with live battery status, arXiv:2503.19613) or learns policies (Chinchali et al. 2019). Grasp-detection offloading work compresses images for edge-cloud grasping (Wang et al., arXiv:2209.03511, dataset accuracy only, no battery). None found gives an a-priori bound on the value of battery-aware placement, includes task success and retries in such a bound, or validates one against a placement simulator.

**Not checked (read before submission):** "Co-Management of Communication and Computational Energy in Wirelessly Connected Mobile Robots" (MDPI Electronics, 2026, doi:10.3390/electronics15163626) and "A Coordinated Approach to Control Mechanical and Computing Resources in Mobile Robots" (Politecnico di Milano): both returned HTTP 403; a robot person-detection study whose local/offload choice uses battery state (seen in a search snippet, not identified); no Scopus or IEEE Xplore search was run.

**Wording for the thesis.** Not: "a new bound". Instead: "The value of battery-aware placement is bounded by the best time-sharing of fixed placements, an instance of the two-mode optimum known from voltage scheduling (Ishihara and Yasuura 1998) and of mixture results for constrained MDPs (Altman 1999). To our knowledge (search of 2026-11-28), it has not been used as an a-priori predictor of the value of battery-aware perception placement, with grasp success and retries, nor validated against a placement simulation; we do both (F8)."
