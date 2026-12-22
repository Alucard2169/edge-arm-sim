# Closest papers — comparison table (updated 2026-12-22, Step 1)

Access: **F** = full text read, **A** = abstract only. Numbers are quoted only from text that was read. Search record: `docs/phase2/search_log.md`.

Each row answers four questions for the pilot: does the paper (1) handle a failed grasp, (2) choose where perception runs, (3) model energy, (4) model the network?

## A. Failures and retries in picking (all on-robot)

| Paper | Status, access | Setting and decision | Verified result | Failure / placement / energy / network | Effect on the gap |
|---|---|---|---|---|---|
| K. Sanders, M. Danielczuk, J. Mahler, A. Tanwani, K. Goldberg, *Non-Markov policies to reduce sequential failures in robot bin picking*, IEEE CASE 2020 | Peer-reviewed, foundational (pre-2021), F | Dex-Net bin picking; memory of past failures changes the next action | "the bin is often left unchanged; as the sensor input is consistent, the system retries the same grasp over and over"; +107% mean picks per hour over the Markov policy on 50 heaps of 12 failure-prone objects | yes / no / no / no | Establishes repeated failure; doesn't address placement |
| F. Töper et al., *Picking bins empty …*, IROS 2026 (accepted; arXiv:2608.28175) | Peer-reviewed (accepted), F | Four-level fallback from model-based to model-free grasping; Wilson-score memory of grasps; near-identical grasps blocked after failure | Bin clearance 50.9% → 100%; Contact-GraspNet 45.6% grasp success against 99.1% model-based | yes / no / no / no | On-robot fallback only |
| B. X. Yang et al., *FIRE-Grasp*, IEEE RA-L 2026 | Peer-reviewed, A | Failure diagnosis turned into regrasp corrections; dataset of 2,428 failures | No headline number in the abstract | yes / no / no / no | On-robot |
| A. Rodriguez, M. T. Mason, S. S. Srinivasa, M. Bernstein, A. Zirbel, *Abort and Retry in Grasping*, IROS 2011 | Peer-reviewed, foundational (pre-2021), F | Simple hand in bin picking; learns P(success) from the hand's motion trace; models abort-and-retry as a Markov chain and sets abort thresholds that minimise the expected time to a successful grasp | Normalised expected time 2.17 → 1.58 with 16 abort points, reported as "up to 50%" improvement (their measure: the fraction of the gap to optimal) | yes / no / no / no | Assumes "statistical independence between successive repetitions", the same assumption as Phase 1's shift model. Supports charging aborted attempts their shorter duration (pre-registration §3, item 4) |
| *Correcting Persistent Failures in Point-Cloud Grasping Policies using Human Demonstrations in Virtual Reality*, arXiv:2611.18919, Nov 2026 | **Preprint**, A | Grasps that an RL point-cloud policy keeps failing are mined automatically and sent to a VR app, where a person supplies two grasp points; these are added to training | In simulation, RL raises success on unseen objects from 55% (Contact-GraspNet) to 83%; the human-demonstration figure is cut off in the abstract we have | yes (persistent failures, offline) / no / no / no | Training-time correction, not a run-time decision about where the next attempt is computed |
| *Haptic Search With the Smart Suction Cup on Adversarial Objects*, IEEE T-RO 2023 | Peer-reviewed, A | Haptic exploration when the vision planner fails (suction) | Up to 2.5× grasp success against vision only, in bin picking | yes / no / no / no | On-robot recovery |
| *Exploratory Grasping*, CoRL 2021 | Peer-reviewed, A | Bandit over repeated grasp–release–topple on one object | Not quoted (abstract has no figure) | yes / no / no / no | On-robot |
| *Improving Robotic Bin-Picking Performances through Human–Robot Collaboration*, Applied Sciences 2023 | Peer-reviewed, A | A human helps after typical bin-picking failures | Qualitative in the abstract | yes / no / no / no | Escalation to a human, not to compute |

## B. Escalation from small to large models, and remote help

| Paper | Status, access | Setting and decision | Verified result | Failure / placement / energy / network | Effect on the gap |
|---|---|---|---|---|---|
| S. Chinchali et al., *Network offloading policies for cloud robotics: a learning-based approach*, RSS 2019; journal version Auton. Robots 45, 2021, doi:10.1007/s10514-021-09987-4 | Peer-reviewed, F (RSS version; journal version not checked) | Robot face recognition; reinforcement-learning offloader | 1.1–1.5× reward over confidence-threshold rules; the offload decision is "51.7% correlated" with confidence | no / yes / no / yes | Escalation before any task failure |
| M. Zandigohar, M. Dasari, G. Schirner, *Grasp-HGN*, ACM TECS 2025 | Peer-reviewed, F (parts) | Prosthetic-hand grasp type; calibrated confidence switches edge (Jetson Orin NX) ↔ cloud (A100, 50 ms RTT) | 86% average accuracy, +12.2% over edge-only, 2.2× faster than the cloud model alone | no / yes / no / partly | Escalation on confidence, not after a failed grasp |
| R. G. Pacheco, R. S. Couto, O. Simeone, ICC 2021 | Peer-reviewed, F | Early-exit classifier with temperature scaling | Outage "close to 0.4" uncalibrated, zero for targets ≤ 0.875 calibrated | no / yes / no / yes | Not robots |
| T. Nishio, *VLA handover*, arXiv:2611.08987, 2026 | **Preprint**, A | Switches to a server VLA when failure is predicted (LIBERO) | +11–22 points over the small VLA; 49–77% fewer requests than server-only | predicted / yes / no / yes | Before failure; preprint |
| S. Kamiguchi, T. Nishio, *Resource-efficient cloud-assisted VLA robot manipulation robust against communication delay*, arXiv:2612.00984, Dec 2026 | **Preprint**, F | Server VLM sends latent tokens to an onboard small VLA; robot queries once per transmission period | LIBERO-Long: 91% success at one query per second; 82% for the small VLA alone; about a quarter of synchronous π0.5's server occupancy | no / continuous split / no / delay | **Does not weaken the gap**: no failure-triggered decision |
| H. Wang et al., arXiv:2209.03511 → *Security and Communication Networks* 2023 | **Retracted 2024** | Always offloads a GAN-compressed image for cloud grasp detection | (92% on OCID, 13.62 fps — retracted, not used) | no / no decision / no / no | **Excluded (retracted)**; would not weaken the gap |
| H. Tan, Y. Zhang, *Assessment and Failure Recovery in Remote VLA Deployment*, Univ. of Gothenburg master's thesis, 2026 | **Thesis**, F | Remote VLA (π0.5, SmolVLA on a GPU cluster via LeRobot async inference); Failure-Aware Recovery (FAR) detects empty grasps and slips from gripper feedback, drains stale actions, makes a bounded recovery motion and asks **the same** remote model for a new chunk | Real SO-101, n = 50 per row: forced empty grasps, success 32% → 100% (π0.5) and 40% → 82% (SmolVLA); without interference +10 and +8 points | yes / no / no / yes | **Closest related work**; see below. Excluded as evidence (not peer-reviewed) |
| T. Wu et al., *Selective Wireless Edge for Embodied Intelligence*, arXiv:2612.00574, Nov 2026 | **Preprint**, F | Chooses which of N robots get edge assistance, minimising reserved radio energy under a joint task-failure bound; conditional risks for local execution, successful assistance, and fallback after a *service* failure; simulated 1-D localisation-assisted stopping task with 5 robots | Joint failure 10.3% with selective assistance against 85.6% all-local; duration optimisation saves only 0.006% over equal slots in that task | service-failure fallback / which robots get assistance / radio energy / yes | No grasping and no retry after a task failure; the authors state it does not validate a learned policy or a visual perception pipeline |
| F. Alladkani, J. Akl, B. Çallı, *ECNNs*, ICRA 2021 | Peer-reviewed, A | Ensemble of GQ-CNN 4.0, GG-CNN and a variant | +6% grasp success on Cornell over the best single network | no / no / no / no | Candidate "edge-only" model for Step 4 |

## C. Robots sharing a network or edge server (dropped with C3; kept for context)

| Paper | Status, access | Setting and decision | Verified result | Failure / placement / energy / network | Effect on the gap |
|---|---|---|---|---|---|
| F. Ayoub, R. C. Villing, *Evaluating distributed computation offloading scalability for multiple robots*, IEEE FMEC 2023 | Peer-reviewed, F | 1–13 robots, static offloading of continuous camera and audio streams through one 802.11ac access point; three profiles of 1.638, 7.885 and 48.947 Mbps per robot; simulated and two physical networks | Small profile ≥ 94% of nominal throughput; medium ≥ 81% with 9 robots or fewer; large 66% with 3 robots. Latency unusable for some robots from 5–11 robots. Peak total throughput 125 and 158 Mbps (9.6% and 9.1% of advertised) | no / no (static) / no / yes | Continuous streams only; no task success |
| T. Tran, J. Kua, T. N. Hoang, M. Tran, H. Lyu, J. Jin, *Edge-based QoS-aware adaptive task placement: a closed-loop control in multi-robot systems*, IEEE INDIN 2026 | Peer-reviewed (accepted; arXiv:2606.00552), F | Two robot nodes and one edge node (Raspberry Pi 3B/5), camera-to-manipulator visual servoing; threshold rule with hysteresis on latency and CPU load | Deadline violations below 5% in all three scenarios, against about 40% for local execution under CPU stress and for static offload under network faults; robot CPU about 85% local, 15% static offload, 55% adaptive | no / yes (perception task) / no / yes | No energy, no task success, no retries |
| Y. Aun, F. Li, S. Zhou, S.-Y. Liew, *Feed the hungriest robot first, but not all at once*, arXiv:2612.03963, Dec 2026 | **Preprint**, F | 2–16 VLA robots sharing one 802.11ax access point and one edge GPU (published L40S latencies); hand-written upload scheduler; custom event-driven simulator | Control steps without an action: 28.8% → 0.0% (8 GR00T robots, 300 KB uploads); upload overlap 57–98% → 0–13% | no / no (all on the edge) / no / yes | No task success, no energy, no local-or-offload choice |
| S. Pohland et al., *Offload or overload: a platform measurement study of mobile robotic manipulation workloads*, arXiv:2603.18284, 2026 | **Preprint** (Microsoft Research technical report), F | Stretch 3, TurtleBot 4 and SO-101 workloads on onboard (Jetson Orin/Thor), edge and cloud (A100) GPUs; Wi-Fi 6 and private 5G | VLMaps 383% slower on Orin AGX than A100; π0.5 success 80% (A100, Thor) vs 30% (Orin); one A100 serves 4 robots at latency comparable to a dedicated Thor; Wi-Fi RTT about 25 ms mean with about 50 Mbps per extra client | no / measurement only / battery hours (Stretch 3, estimate) / yes | No placement rule |

None of the four involves grasp failure.

## D. Energy of robot computing

Mohamed et al., IROS 2021 (A); Shahsavari et al., T-RO 2024 (A); Chen et al., IROS 2025 (A): co-managing CPU frequency and motor speed on small rovers saves 30–53.93% of energy. None involves manipulation or offloading.

Jetson sleep and wake: Insufficient literature data found on this topic (forum posts only).

## Closest related work: the Gothenburg thesis (Tan & Zhang, 2026)

**What it does.** The thesis runs π0.5 and SmolVLA on a remote GPU cluster, with action chunks streamed asynchronously to an SO-101 arm. Its Failure-Aware Recovery (FAR) watches the gripper's command and feedback to detect empty grasps and slips. On a failure it discards queued actions, makes a bounded recovery motion, refreshes the server's context and asks for a new chunk.

**What it found.** On the real robot (n = 50 per condition), FAR raised success:
- with scripted interference that forces empty grasps: from 32% to 100% (π0.5) and from 40% to 82% (SmolVLA)
- without interference: by 10 and 8 points

It also gave gains in most LIBERO suites.

**Why it is the closest, and how it differs.** It is the closest combination we found of grasp-failure recovery with remote inference. But the retry always goes to the **same** remote model; where the next attempt is computed is never decided. Its retries help partly because a generative policy samples a different action on the second call ("Retry is useful only if a new attempt can differ from the failed one", §2.3.3). A deterministic grasp network on an unchanged scene does not do that, which is the repeat-failure premise this pilot measures. It is a master's thesis, so it is discussed but not used as evidence.

## Gap (Step 1 wording)

We found no paper that, after a failed grasp, decides whether the next grasp should be computed on the robot or by a model on an edge or cloud server. We also found none that measures how much such escalation adds over on-robot recovery (re-detection, masking the failed region, switching models, giving up early). The closest are:
- on-robot failure memory and fallback (Sanders 2020; Töper 2026)
- failure recovery that re-queries the same remote model (Tan & Zhang 2026, master's thesis; closest related work, above)
- escalation to a remote model on confidence or predicted failure, before any failed attempt (Grasp-HGN 2025; Nishio 2026, preprint)

The search covered 27 database queries (OpenAlex and arXiv), 2 forward-citation sets, 1 Semantic Scholar citation query and 11 web searches. **IEEE Xplore and Google Scholar were not searched directly**, and ScienceDirect full text was not accessible. The two papers checked in Step 1 do not weaken the gap: 2209.03511 is retracted and always offloads; 2612.00984 is a continuous cloud–robot split with no failure-triggered decision.
