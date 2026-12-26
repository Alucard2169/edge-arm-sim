# Phase 8 sources (read 2026-12-26)

Numbers are quoted only from text that was read (arXiv HTML or abstract pages, product pages). Where a value sits
only in a figure, it is marked "plot only" and is not used. Venue status comes from the arXiv comments field, the
front matter or the publisher page.

## Peer-reviewed or accepted
| Source | Venue status | Used for |
|---|---|---|
| Yang, Dai, Wang, Chen, "Efficient End-to-End 6-Dof Grasp Detection Framework for Edge Devices with Hierarchical Heatmaps and Feature Propagation" (E3GNet), arXiv:2410.22980 v3 | arXiv comments: "Accepted by 2025 IEEE International Symposium on Circuits and Systems" (ISCAS 2025) | Table II: Xavier NX latency E3GNet 126.7 ms, GraspNet 363.1 ms, HGGD 418.1 ms; TX2 157.9 / 424.8 / 649.4 ms; GSNet "Failed". Power: not reported. Input size: not reported |
| "Beyond LLM Serving: Characterizing Vision-Language-Action Workloads for Embodied AI System Design", arXiv:2610.05062 v1 | front matter: ASPLOS '27 proceedings, DOI 10.1145/3845814.3850089; arXiv comments field not seen. **Accepted, not yet presented (April 2027)** | Table 7 RTTmax on AGX Orin and Thor; Sec. 5.3: GR00T N1.6 on Thor, 73 J per successful episode (compute rails); Cosmos-Policy > 1,000 J; Table 2 chunk sizes; Table 3 platform power ranges (Orin 15–60 W, Thor 70–130 W) |
| "Cross-Platform Scaling of Vision-Language-Action Models from Edge to Cloud GPUs", arXiv:2509.11480 v2 | arXiv comments: "To appear in the Asilomar Conference on Signals, Systems, and Computers 2025". The ACM record (10.1145/3787109.3816400) returned 403 and was not read | OpenVLA 1.20 Hz on AGX Orin MAX. Its per-chunk "ms" values have inconsistent units and are **not used**. Power and energy: not reported |
| GraRe, arXiv:2608.00946 v5 | "Accepted for oral presentation at AAAI-27" | Context only: detectors 2.0–2.3 s per observation on an RTX 2060 (not Jetson-class) |
| Kumra, Joshi, Sahin, GR-ConvNet, IROS 2020 | published; **before 2021, foundational (flagged)** | 20 ms on a desktop GPU; the edge latency in the frozen parameters |
| Morrison, Corke, Leitner, GG-CNN, RSS 2018 / IJRR 2020 | published; **before 2021, foundational (flagged)** | frozen L method |
| 3GPP TR 38.901 V16.1.0; IEEE Std 802.11-2020 | standards | frozen link model (sim/params.py) |

## Preprints (labelled; never the sole basis of a conclusion)
| Source | Status | Used for |
|---|---|---|
| Pohland et al., "Offload or Overload: A Platform Measurement Study of Mobile Robotic Manipulation Workloads", arXiv:2603.18284 v1 | preprint, only v1, no venue | §5.2.4: π0.5 chunk latency 60 / 144 / 440 ms (A100 / Thor / Orin AGX), success 80 / 80 / 30%, task time ~34 / ~34 / ~42 s. Table 4: A100 batch-1 runtimes (π0.5 0.0633 s). §6.2: 3 cameras 640×480 at 30 FPS, ~100 Mbit/s lossless, H.264 12 / 6.5 Mbit/s. §5.3: Stretch 3 216 Wh, 30 W baseline. Power per workload: plot only (Fig. 9). Energy per inference, payload per request, control rate: not reported |
| "Characterizing Vision-Language-Action Models across XPUs", arXiv:2604.24447 v1 | preprint (ICML template, no acceptance stated) | π0 latency 920.6 ms (AGX Orin) and 246.0 ms (Thor), Table 1. Its energy column (kJ, window undefined) is **not used** |
| Sun et al., RRTO, arXiv:2507.21739 | frozen parameter source (venue not re-checked in phase 8) | industrial robot Xavier NX powers, unchanged |
| EagleVLA, arXiv:2607.12659 | seen only in a search snippet; **not read, not used** | — |

## Datasheets and product pages (read 2026-12-26)
- Hello Robot Stretch 3 battery guide: http://docs-arch.hello-robot.com/0.3/hardware/battery_maintenance_guide_se3/
  ("combined 18AH"; about 5 h at minimal load, about 2 h at high CPU load).
- Hello Robot Stretch 4: https://docs.hello-robot.com/stretch4_docs/working-with-stretch/general_use/keeping-stretch-charged.md
  ("LiFePO4 25.6V 20AH"; "6-8 hours" at light load).
- MiR250 specifications: https://mobile-industrial-robots.com/products/robots/mir250/specifications
  ("Up to 13 h" with maximum payload). The battery kWh is not printed there.
- PAL TIAGo: https://pal-robotics.com/robots/tiago/ ("4-5h (1 battery)"). The battery V/Ah is not printed there.
- Boston Dynamics Spot: https://bostondynamics.com/products/spot/ ("564 Wh", "90 mins").
- Kinova Gen3: https://www.kinovarobotics.com/product/gen3-robots ("Average power 36 W").
- UFactory xArm 6: https://www.ufactory.cc/xarm-collaborative-robot/. No power figure on the page, and the
  technical-data PDF could not be read.
- NVIDIA Jetson AGX Orin ("between 15W and 60W") and Xavier NX ("10 W | 15 W | 20 W"):
  https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/ and
  https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-xavier-nx/.
- GPU awake, asleep and wake values: NVIDIA developer forum posts, as cited in `sim/params.py` [S-forum].

## Searched, nothing found
- A per-inference power or energy figure, printed in text, for any VLA or 3D grasp planner on Jetson-class
  hardware, at a peer-reviewed venue.
- A numeric response-time requirement for any of these manipulation tasks.
- Searches: web search, 2026-12-26, standard and extended modes. Strings: "6-DoF grasp detection point cloud Jetson
  Orin latency power", "vision-language-action Jetson AGX Orin energy per inference", "vision-language-action
  Jetson Orin power consumption ... RA-L / ICRA / IROS / CoRL 2025 2026".
