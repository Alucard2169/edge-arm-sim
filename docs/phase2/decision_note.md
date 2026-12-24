# Decision note after the Step 3 pilot (C1)

**Date:** 2026-12-24. **Branch:** `phase2-c1-pilot`.

No trials were run for this note, and Step 4 has not been started. No direction is chosen.

**Status of the computation:**
- The only computation was a shift-model recompute of O's gain with better-sourced power figures (post hoc). Script: `scripts/q3_note_power_recompute.py`; output: `results/q3-note-power/`.
- The frozen pilot analysis (`9f8628b`) and `docs/phase2/pilot_report.md` are unchanged.

**Source labels:**
- "Peer-reviewed" means a journal or conference version was found.
- "arXiv" means a preprint only, and such sources are labelled.
- Forum posts and vendor pages are labelled as such.
- Every query is in Appendix A. The searches were not a systematic review, so "not found" means not found in these searches.

---

## 1. Literature: what is known and what our results would add

### Known

**Offloading perception saves robot energy, but only under some conditions.**
- A controlled ROS study (TurtleBot3 over Wi-Fi) found that offloading object recognition cut resource use and energy more than offloading SLAM or navigation. Network traffic can undo the saving. *Empirical Software Engineering* 2023, doi 10.1007/s10664-023-10351-6 (peer-reviewed).
- Pohland et al. measured onboard, edge and cloud GPUs on mobile manipulators, including a Stretch 3, the same robot class as our light profile. (arXiv 2603.18284, 2026; no venue stated.)
  - They found that "onboard GPUs significantly increase robot power consumption" and that offloading could extend operation "by several hours". Their numbers are only in figures.
  - Added latency of tens of milliseconds lowered manipulation accuracy, for example from 80% to 70%.
  - They report a 30 W baseline for the Stretch 3's sensors and motors.
- Two further preprints report robot-side power cuts from edge offloading: up to 80% (arXiv 2603.16685) and an estimated 65.8% (arXiv 2605.09656; utilisation model, not measured).
- A review of robotics software energy studies from 2020–2024 found motors to be the main consumer in 68.4% of studies and computing in 13.9% (arXiv 2508.12170).

**Offloading grasping has been studied for speed, not energy.**
- Cloud grasp planning with Dex-Net (Tian et al., ICRA 2017; before 2021, so background only).
- FogROS (CASE 2021) and FogROS2 (ICRA 2022, peer-reviewed) report grasp planning cut from 14 s to 1.2 s by moving it to cloud GPUs.
- Chinchali et al. learn when to offload perception, trading accuracy against network cost (RSS 2019; *Autonomous Robots* 2021, peer-reviewed).
- None of these measures items per battery charge.

**Putting an onboard GPU to sleep.**
- NVIDIA documents SC7 deep sleep and GPU power gating for Jetson. This is vendor documentation.
- Two robotics preprints tune GPU frequency or schedule detector calls:
  - pNav reports a 38.1% power cut (arXiv 2511.20467).
  - A study on an Orin Nano notes that lower mean power need not mean lower mission energy if perception slows the robot (arXiv 2611.07663).
- **Not found:** a study of an add-on GPU sleeping between grasp attempts and its effect on throughput.

**Battery-limited against time-limited operation.**
- Work exists on energy budgets for ground robots (arXiv 2502.01858) and on charging policies for order-picking robots (arXiv 2607.05683).
- **Not found:** a study that compares grasping throughput when the shift ends by battery with throughput when it ends by time.

### What our results would add

These are simulation results only, with the power figures discussed in Part 2.
1. **Per-charge accounting for a mobile manipulator** in which grasp success and energy interact.
   - On the light robot, offloading GR-ConvNet (O) beats running it on board (HHH) by +16.9% (+9.9% to +24.0%).
   - 13.3 of those points come from the GPU's awake power, and none from wake-up time (pilot report §3.8).
2. **A regime boundary.** The gain exists only while the shift ends by battery. It falls to about 3% once every policy's shift ends by time (§3.10).
   - At the model's figures, that happens at a shift of about 4.25 h or less, a battery of about 400 Wh or more, or a base draw of about 20 W or less.
3. **The best on-robot policy depends on GPU cost.**
   - With an expensive awake GPU, the rule picks GG-CNN2 only (L-L-L), and O beats it by +21.7%.
   - With a cheap GPU, or a shift that ends by time, the rule picks a GR-ConvNet policy, and O's gain over it is +3.6% to +8.1% (§3.9, §3.10).
4. **After a failure, the scene is harder for every method except the one that failed.** *(Corrected 2026-12-24, post hoc: the scene is harder for **every** method where the failure left the object within 50 mm of a bin wall, including the one that failed. GR-ConvNet's average match to its prediction is −16 points near the walls cancelling +21 points away. See `wall_effect_result.md`.)* The other network and the hand-placed grasp do 15–23 points worse than their success on the same scenes predicts (§3.5). This was not found in the searches, and it bears on any "stronger model after a failure" claim.

The closest prior work, Pohland et al., is a preprint. Items 1–3 extend it from runtime hours to items per charge, and from always-on GPUs to a GPU that sleeps.

---

## 2. Power figures for the Jetson AGX Orin

| Figure | Model value | Best source found | Kind of source | Supports the model value? |
|---|---|---|---|---|
| Awake (idle) power | 7 W | The same forum user measurement as before. One blog gives about 12 W idle for the 64 GB module, with no method stated. No datasheet or paper value was found. | forum; blog | **No better source.** Contradicted only by an unsourced blog |
| Sleep (SC7) power | 1.1 W | An NVIDIA staff reply on the developer forum: 64 GB module about 350 mW, module plus carrier about 1.1 W | vendor staff, forum | **Yes**, but still not a datasheet value |
| Inference power (increment) | 23 W (the 30 W budget minus 7 W) | Two forum users measured total draw at full load in the 30 W mode: 15 W and 23 W. That is an increment of 8–16 W over a 7 W idle. | forum | **No:** the model value is probably high, but it hardly matters (below) |
| Wake time | 3.5 s | One forum user measured 3–4 s to enter and leave SC7, on an Orin **Nano**. NVIDIA's guide gives no timing. No AGX Orin figure was found. | forum, different module | **Not for the AGX Orin.** It does not matter (below) |
| Power modes | 30 W budget | Datasheet DS-10662: 15 / 30 / 50 W for the 64 GB module, up to 60 W; 15–40 W for the 32 GB | datasheet | Yes: 30 W is a listed mode |
| Light robot base draw (not GPU) | 43.2 W | Pohland et al.: "30W baseline" for the Stretch 3's sensors and motors. The model value, 216 Wh / 5 h, includes the onboard computer. | arXiv | Not contradicted if the computer adds about 13 W |

**O against HHH recomputed** (light robot; policies held at the frozen selection; 95% intervals, corrected):

| Figures | O vs HHH | O vs L-L-L | R the rule picks |
|---|---|---|---|
| Model values | +16.9% (+9.9 to +24.0) | +21.7% (+5.5 to +41.9) | L-L-L |
| **Best-sourced:** idle 7 W, sleep 1.1 W, inference +16 W, wake 3.5 s | **+16.9% (+9.9 to +23.9)** | +21.7% (+5.5 to +41.9) | L-L-L |
| Inference +8 W (lower measured) | +16.8% (+9.8 to +23.9) | +21.7% | L-L-L |
| Idle 12 W (unsourced blog) | +28.2% (+20.5 to +36.0) | +21.6% | L-L-L |
| *Earlier sweep:* idle 3.5 W (§3.9) | +8.8% (+2.3 to +15.3) | +21.8% | L-L-L |
| *Earlier sweep:* base draw 30 W (§3.10, point estimate) | +22.8% | +22.6% | — |

**Reading:**
- With the best-sourced figures, O's gain over HHH is unchanged at +16.9%.
- Inference power and wake time barely matter.
- **The result rests on the awake idle power**, and the only source for that is a single forum measurement. The plausible range, 3.5–12 W, gives +8.8% to +28.2%.
- A short external-meter measurement of an AGX Orin's idle, SC7 and inference power would settle this. It needs the hardware, which this project does not have.

---

## 3. Step 4 feasibility

**No model found meets every criterion**: stronger than GR-ConvNet on a matched test, runnable on the laptop's CPU, and too heavy for the robot. The two closest are below. Neither has been compared with GR-ConvNet, and neither was run here: running downloaded code needs your approval, and you asked for no trials.

| | **GIGA** (Jiang et al., RSS 2021, peer-reviewed) | **Contact-GraspNet** (Sundermeyer et al., ICRA 2021, peer-reviewed) |
|---|---|---|
| Weights | Released: "pretrained models of GIGA, GIGA-Aff and VGN are in data/models" (data bundle linked from github.com/UT-Austin-RPL/GIGA) | Released: checkpoints on Google Drive, linked from github.com/NVlabs/contact_graspnet |
| Licence | MIT, which allows research and commercial use | NVIDIA Source Code License: "non-commercially … for research or evaluation purposes only" |
| Input | A TSDF fused from a single depth image; trained with a fixed side view | A depth image plus camera intrinsics (optional segmentation), turned into a 20,000-point cloud |
| Output | 6-DoF parallel-jaw grasps | 6-DoF parallel-jaw grasps with widths |
| Reported results | **PyBullet** clutter removal, per-attempt success: packed 87.9% and pile 69.3% (VGN 74.5% and 60.7%). Real robot (from a page summary, not verified): packed 83.3%, pile 86.9% | **Real robot**, 51 unseen objects in 9 cluttered scenes: 90.2% success, 84.3% on the first attempt, 59 attempts (6-DOF GraspNet: 62.7%). Arithmetic from those figures: 43 first-attempt successes, so 8 retries, of which 3 succeeded |
| Reported time | 46 ms on an RTX 2080 Ti (from a page summary) | 0.28 s per scene (GPU not stated). A PyTorch port reports 1.75 s on unstated hardware |
| Laptop CPU | **Probably yes.** PyTorch 1.7 with torch-scatter and a Cython extension; CPU use not stated. Time not measured; rough guess 0.5–2 s per grasp | **Not as released.** TensorFlow 2.2 with custom CUDA PointNet++ ops, and the README asks for a GPU with at least 8 GB. A CPU port would be needed; rough guess 5–30 s per grasp once ported |
| Why the robot could not run it | **It probably could.** The network is small. So GIGA would test a different model at the edge, not one too heavy for the robot | It needs a CUDA GPU with at least 8 GB. The industrial robot's Xavier NX (8 GB shared) is borderline, and the light robot's NUC has no CUDA GPU. **The light robot's AGX Orin add-on could probably run it**; whether it meets the 1 s latency limit is unknown |
| Integration risks | Our camera looks straight down, and GIGA was trained from a side view. Its 6-DoF grasps must be limited to top-down execution. The 20 mm mask has to be applied as a filter | Its 6-DoF grasps must be limited to top-down execution. The mask has to be applied as a filter. The licence limits use to research |

Also checked and left out: **HGGD** (RA-L 2023; MIT; RGB-D; 94% real-robot success; 36 ms on an RTX 3060 Ti). It needs pytorch3d and cupoch, which are CUDA-based, and it was trained on real GraspNet-1Billion images, so it would face a domain shift on our simulated depth.

**Run time for testing one model on every attempt** (plan §4.3b tree):
- The tree has about 13,500–18,200 trials, depending on how often the model fails. About 11,600–14,900 of them are calls to the edge model.
- The pilot averaged 3.1 s per trial with the 75/70 °C pauses, a factor of 1.76 over the unpaused 1.76 s.

| CPU time per edge call | Total for one model |
|---|---|
| 0.5 s | 15–19 h |
| 1 s | 17–23 h |
| 2 s | 23–30 h |
| 10 s | 2.9–3.7 days |
| 30 s | 7.6–9.8 days |

- At the guesses above, GIGA would take about one day. Contact-GraspNet, once ported to the CPU, would take about 3–10 days.
- Both totals exclude the integration work, and the clutter tree if it is wanted.

**Against the break-even success rates** (pilot report §1.4):

| | Industrial | Light |
|---|---|---|
| (a), edge model on attempts 2–3: e\* for +3% / +8% | 0.36 / 0.57 | 0.17 or less, mostly from O |
| (b), edge model on every attempt: e\* for +3% / +8% | 0.67 / 0.72 | 0.55 / 0.58 |

- The reported first-attempt rates of both candidates (84–90%) are above every e\*. But those numbers come from other scenes and setups.
- e\* assumes the same success after a failure. In the pilot, every method lost 22–37 points after a failure, and Contact-GraspNet's own retries succeeded 3 of 8 times.
- A model at about 0.85 first-attempt success that loses about 30 points would reach roughly 0.55 after failures. That clears industrial e\*(a) for +3% (0.36), is borderline for +8% (0.57), and falls below industrial e\*(b) (0.67) on retries.
- Only Step 4 would measure this.

---

## 4. Evidence for and against two directions (no choice made)

### (i) When offloading pays off for battery-limited robots

**For:**
- Measured in the pilot (simulation):
  - Light robot, O against HHH: +16.9% (+9.9% to +24.0%). It is unchanged with the best-sourced figures, and it is mostly GPU awake power.
  - O against L-L-L: +21.7% (+5.5% to +41.9%). It hardly moves across GPU, battery or shift-length values.
- **A sharp, testable boundary:** the gain exists while the shift ends by battery, and the thresholds are computed (§3.10).
- **It needs no assumed edge model.** O is measured: GR-ConvNet on JPEG-20 depth.
- **The literature agrees** that offloading saves robot energy (the *EMSE* 2023 study; Pohland et al. 2026 preprint, same robot class). No study of items per charge for grasping was found.
- Further work is shift-model analysis plus, at most, small additions. No new grasp trials are needed.

**Against:**
- **It rests on one weakly sourced figure:** awake idle power, a single forum measurement. The plausible range gives +8.8% to +28.2%.
- **The large gain over R depends on R being GG-CNN2 only.** When the GPU is cheap or the shift ends by time, O's gain over the R the rule picks is +3.6% to +8.1%, and two of three intervals include 0.
- **The regime is a scenario choice:** one charge per shift, no recharging, an 8 h shift and a 216 Wh battery. With a bigger battery or mid-shift charging, the gain is about 3%.
- **The industrial robot's O gains are small** (+3.8% over HHH, +5.3% over R), and both intervals include 0.
- That offloading saves energy is already known. The addition is the per-charge accounting and the boundary, and it is simulation with forum-sourced power figures.

### (ii) A stronger edge model on every attempt

**For:**
- At the ceiling, (b) gains +33.0% (industrial) and +56.5% (light).
- At the measured hand-placed rates (0.842 first, 0.612 after; post hoc), (b) still passes for both robots: +17.5% and +37.6%.
- e\*(b), 0.55–0.72, is below the first-attempt success both candidates report on their own benchmarks (84–90%).
- The hand-placed grasp is not a strict upper limit. *(Corrected 2026-12-24: compare per try, not per state (corrected 2026-12-24): the hand-placed grasp had 1 try per state (it is computed from the noise-free view, so one try gives its outcome); the networks had 24 tries per post-failure state (8 options × 4 or 2 noise repeats) and 12 per initial scene. Where the hand-placed grasp failed, the networks succeeded on 1,050 of 3,528 tries (0.30 per try) at the 147 post-failure states and 466 of 912 (0.51 per try) at the 76 initial scenes. Over all 379 post-failure states the hand-placed grasp succeeds 0.612 per try, the networks 0.34–0.50 per try (frozen §6 estimates). So it is better per try on average, but a state where it fails is not ungraspable: it is a reference, not a strict upper limit. The earlier "116 of 147 states" counted any success in 24 tries against 1, and is withdrawn.)*

**Against:**
- **Every edge version assumes one constant success on every state.** Every measured method lost 22–37 points after a failure, and Contact-GraspNet's own retries succeeded 3 of 8 times.
- **No candidate meets the criteria.**
  - GIGA could probably run on the robot, so it does not test an edge-only model.
  - Contact-GraspNet does not run on a CPU as released, and its licence allows research only.
  - Neither has been compared with GR-ConvNet, and both face domain shift: our top-down camera, and 6-DoF grasps executed top-down.
- **Cost:** about 1–10 days of computing per model, plus integration. It needs your approval of the models (plan §5) and of running their code.
- **The (b) gains also inherit the GPU cost issue:** on the light robot, R is GG-CNN2 only because of GPU power.
- At the measured rates, the industrial robot passes only through (b), so A2 is its best possible outcome there.

---

## Appendix A. Search log (2026-12-24, web search; all "standard" mode except query 18)

1. computation offloading robot perception energy consumption mobile robot battery
2. offloading grasp detection to edge server mobile manipulator energy latency
3. FogROS2 cloud fog robotics offloading GPU latency
4. onboard GPU power gating sleep idle energy robot embedded Jetson power management dynamic
5. battery-limited versus time-limited operation mobile robot throughput energy per task
6. "Offload or Overload" mobile robotic manipulation workloads measurement study Pohland
7. network offloading policies cloud robotics learning-based approach Chinchali perception energy
8. energy-aware computation offloading mobile robot deep reinforcement learning battery lifetime IEEE 2023
9. energy consumption breakdown mobile robot computing share sensors motors survey
10. cloud robotics grasping offload Dex-Net cloud grasp planning latency
11. Jetson AGX Orin series module data sheet power modes 15W 30W 50W idle power
12. Jetson AGX Orin SC7 suspend power consumption milliwatts measured
13. Jetson AGX Orin resume from SC7 suspend wake latency seconds
14. Jetson AGX Orin measured power consumption deep learning inference benchmark paper watts idle
15. "AGX Orin" idle power watts measured developer kit tegrastats VDD_IN idle
16. Jetson Orin GPU railgate runtime power gating idle GPU wake latency nvgpu
17. Jetson AGX Orin CNN inference energy per inference joules measured ResNet YOLO power mode 30W
18. Jetson AGX Orin 64GB idle power consumption measured paper INA3221 "idle" watts robot (extended mode)
19. Jetson AGX Orin 30W mode actual power consumption only around 15W nvpmodel forum
20. Contact-GraspNet pretrained weights license inference time CPU point cloud depth
21. HGGD heatmap-guided 6-DoF grasp detection cluttered scenes RA-L 2023 code weights inference time
22. planar grasp detection Jacquard Cornell state of the art outperforms GR-ConvNet code pretrained weights released 2023 2024
23. GIGA synergies affordance geometry grasp pretrained model PyBullet packed pile success rate license
24. duty cycling embedded GPU between inferences robot perception energy savings DVFS Jetson robot navigation 2022 2023
25. mobile manipulator picks per battery charge runtime throughput energy consumption warehouse picking robot study

**Pages read** (nothing downloaded and run):
- arxiv.org/html/2603.18284v1 (Pohland et al.).
- arxiv.org/abs/2509.20160 and its PDF. That paper covers Xavier-generation boards only, so it has no Orin figures.
- github.com/NVlabs/contact_graspnet, including License.pdf and the environment file, and arxiv.org/abs/2103.14127.
- github.com/UT-Austin-RPL/GIGA, including its LICENSE, environment file and requirements, and arxiv.org/abs/2104.01542.
- github.com/THU-VCLab/HGGD, including its LICENSE, and arxiv.org/abs/2403.18546.

## Appendix B. Sources cited

**Peer-reviewed:**
- *Empirical Software Engineering* 2023, doi 10.1007/s10664-023-10351-6 (offloading in ROS over Wi-Fi). https://link.springer.com/10.1007/s10664-023-10351-6
- FogROS2, ICRA 2022. https://arxiv.org/abs/2205.09778
- FogROS, CASE 2021. https://arxiv.org/abs/2108.11355
- Chinchali et al., RSS 2019 and *Autonomous Robots* 2021. https://arxiv.org/abs/1902.05703
- Contact-GraspNet, ICRA 2021. https://arxiv.org/abs/2103.14127
- GIGA, RSS 2021. https://arxiv.org/abs/2104.01542
- HGGD, RA-L 2023. https://arxiv.org/abs/2403.18546
- Background, before 2021: Tian et al., ICRA 2017 (Dex-Net in the cloud). https://goldberg.berkeley.edu/pubs/2017-ICRA-BRASS-Nan-Tian.pdf

**arXiv only (preprints):**
- Pohland et al. 2026. https://arxiv.org/abs/2603.18284
- 2603.16685. https://arxiv.org/html/2603.16685
- 2605.09656. https://arxiv.org/pdf/2605.09656
- 2508.12170. https://arxiv.org/pdf/2508.12170
- 2511.20467 (pNav). https://arxiv.org/html/2511.20467
- 2611.07663. https://arxiv.org/pdf/2611.07663
- 2502.01858. https://arxiv.org/abs/2502.01858
- 2607.05683. https://arxiv.org/abs/2607.05683

**Vendor documentation:**
- NVIDIA Jetson Linux Developer Guide, power management for the Orin series. https://docs.nvidia.com/jetson/archives/r35.6.5/DeveloperGuide/SD/PlatformPowerAndPerformance/JetsonOrinNanoSeriesJetsonOrinNxSeriesAndJetsonAgxOrinSeries.html
- Jetson AGX Orin Series Data Sheet DS-10662-001. https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5380/Jetson_AGX_Orin_Series_Data_Sheet_DS-10662-001_v1.5.pdf

**Forum and blog** (indicative only):
- NVIDIA developer forum, AGX Orin deep-sleep power. https://forums.developer.nvidia.com/t/jetson-agx-orin-power-consumption-in-deep-sleep-mode-and-in-another-mode/214816 and https://forums.developer.nvidia.com/t/power-consumtion-of-orin-devkit-in-idle-state/280265
- Orin Nano SC7 timing. https://forums.developer.nvidia.com/t/jetson-orin-nano-8gb-lowest-theoretical-operating-power-consumption/348662
- 30 W mode measured draw. https://forums.developer.nvidia.com/t/agx-orin-the-nvpmodel-is-set-to-mode-30w-but-the-actual-power-consumption-during-testing-cannot-reach-the-maximum-value-of-30w-only-around-15w/351104
- Blog, 12 W idle (method not stated). https://edgeaistack.ai/blog/jetson-power-consumption-comparison/
