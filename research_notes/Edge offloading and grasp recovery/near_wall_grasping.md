# Grasping near bin walls and corners: how much success drops, why, and what each remedy recovers (as of 24 Dec 2026)

Access marks on every citation: **[FT]** = full text read; **[AB]** = abstract only; **[SN]** = search snippet only. **Preprint** = arXiv with no published version found. **Foundational** = before 2021 (before 2015 is flagged separately). Numbers come only from text I read. Where a number is my own arithmetic on published figures, it is marked "my calculation". This extends `docs/phase2/lit_table.md` §E: Danielczuk 2018, Zhou & Held 2022 and Corner-Grasp were abstract-only there and are full text here: one correction and one confirmation (see Q3). No speed, latency or energy figure from this project's own runs is used.

## Q1. Which works quantify grasp success as a function of distance to container walls or corners, or report wall or corner failures separately? How large is the drop, and why does it happen?

### Takeaway
No paper I read reports grasp success as a curve over distance to a wall. The wall effect shows up only indirectly, and it is large:
- ablations that remove wall or collision awareness lose 20–57 points;
- industrial systems put their deadlocks at the side walls;
- one tall-bin study calls top-down grasping "practically impossible in a large area of the bin";
- a 20 mm wall clearance caused gripper–wall collisions in every trial, while 30 mm did not.

The stated mechanisms are finger, gripper-body, wrist-camera and arm collisions with the wall, and a lack of collision-free grasps. Camera and detector causes are discussed qualitatively but not measured.

### Cited Findings
**Wall and corner failures reported separately (none as a distance curve)**
- **Picking Bins Empty (Töper et al., IROS 2026 accepted; arXiv:2608.28175) [FT]**
  - Model-based deadlocks: "this issue occurs particularly for objects close to the side walls of the bin". The main bottleneck is the lack of collision-free, predefined grasps, not detection or pose errors.
  - For parallel-jaw grippers, full clearance is hard "especially in narrow spaces towards the corner of bins".
  - Model-based picking: 50.9% clearance (229/450) at 99.1% grasp success. Model-free: 100% clearance at 45.6% grasp success (450/986).
  - The fallback levels resolved deadlocks as follows: Level II 18, Level III 1, Level IV 3, across 15 bins. None of this is split by wall distance.
  - Schunk EGK-40 parallel gripper; Zivid 2+ camera (mounting not given). — [Töper et al.](https://arxiv.org/html/2608.28175v1)
- **A Hybrid Approach for Learning to Shift and Grasp with Elaborate Motion Primitives (Feldman et al., ICRA 2022, doi:10.1109/icra46639.2022.9811735) [FT, arXiv version]**
  - Setting: 30 × 40 cm bins with 20 cm walls; Franka with parallel jaws; wrist-mounted RealSense D415.
  - "the high bin walls preclude top-down grasps for many of the remaining graspable object positions", and "The relatively tall bin renders top-down grasping and shifting practically impossible in a large area of the bin."
  - The wrist camera "adds to the difficulty of avoiding collisions".
  - Hard cases were solved "most[ly]" by 6-DoF grasps and "much less by shifting" (no percentage given). — [Feldman et al.](https://arxiv.org/html/2111.01510)
- **Learning Ambidextrous Robot Grasping Policies (Dex-Net 4.0; Mahler et al., Sci. Robot. 4:eaau4984, 2019; foundational) [FT pp. 2–6]**
  - Differences between policies on level-1 objects "may be due to specific configurations of objects (e.g., a thin object leaning against a wall of the bin) rather than the objects themselves". This names wall configurations, but there is no wall-distance breakdown.
  - Single overhead camera only, listed by the authors as a limitation. — [Mahler et al.](https://goldberg.berkeley.edu/pubs/Ambidextrous-Grasping-Science-Robotics-Jan-2019.pdf)
- **Efficient End-to-End Detection of 6-DoF Grasps for Robotic Bin Picking (Liu et al., ICRA 2024, doi:10.1109/icra57147.2024.10611417) [FT, arXiv version]**
  - Real-robot runs "remove objects close to the bin walls that would not be graspable due to collisions". The wall case was excluded from evaluation rather than measured.
  - Simulated bin 600 × 400 × 280 mm. Success in easy/medium/challenging scenes: 87.4/75.8/70.5% for the method, 45.0/33.5/20.7% for GPD. — [Liu et al.](https://arxiv.org/html/2405.06336)
- **Linear push policies to increase grasp access for robot bin picking (Danielczuk et al., CASE 2018; foundational) [FT, author's submitted version]**
  - Heaps were rejected from evaluation when no push policy could raise grasp confidence because of "extreme cases of object positioning in the bin (e.g. object lying directly in a corner of the bin)".
  - Parallel-jaw "grasp confidence depends strongly on available space around the object". — [Danielczuk et al.](https://goldberg.berkeley.edu/pubs/CASE2018-mike-pushing-submitted.pdf)

**Closest to a distance threshold: a wall-clearance sensitivity test**
- **Constraint-Aware Multimodal Bin Grasping and Singulation (Arsalan et al., *AI* (MDPI) 7(11):455, Nov 2026, doi:10.3390/ai7110455) [FT, first ~100k of 130k characters]**
  - Setup: UR5e, Robotiq 2-finger gripper, overhead RealSense D457, bin 400 × 300 × 120 mm. Grasp templates use 40 mm finger length and 20 mm lateral clearance per side.
  - Wall clearance δ, 5 trials each: at 20 mm, gripper–wall collisions in every trial; at 30 mm and 40 mm, 100% task success with 3.2 and 4.0 mean motions.
  - Wall-unaware ablations made wall contacts: 3/5/8 (single grasp point) and 2/3/5 (three points) at low/medium/high clutter, against 0 for the wall-aware system. — [Arsalan et al.](https://www.mdpi.com/2673-2688/7/11/455)
- **Collision-Aware Target-Driven Object Grasping in Constrained Environments (CARP; Lou, Yang, Choi, ICRA 2021, doi:10.1109/icra48506.2021.9561473) [FT, arXiv version]**
  - The "challenging" simulated arrangement puts objects near the bin periphery. Grasping rate in that arrangement: VPG 35.48%, 6-DOF GraspNet 20.46%, reachability-only predictor (GSP+RP) 23.33%, full collision-aware system 80.65% (31 runs each).
  - The fixed voxel resolution hurts "when the target sits beside a wall". — [Lou et al.](https://ar5iv.labs.arxiv.org/html/2104.00776)
- **Corner-Grasp (arXiv:2504.01861v1, Apr 2025; preprint, no published version found in OpenAlex) [FT]**
  - Standard grippers are designed for tabletops; in bins, "walls and corners make gripper protrusions, opening space, and approach angles critical failure factors".
  - Removing collision avoidance drops bin success from 86.3% to 45.7% (clear rate 96.7% → 75.0%). Objects were manually removed after three consecutive collision-caused failures. — [Corner-Grasp](https://arxiv.org/html/2504.01861v1)

**Mechanisms named in the literature**
- **Finger and gripper-body collision with the bin**
  - Domae et al., ICRA 2014 (pre-2015, foundational) [FT pp. 1–6; results table not read]: even with a correct pose, grasping "can fail because of the constraints on robot motion and collision of the gripper with other objects and the bin". Full 6-DoF motion "would increase the time for grasping and the risk for collision with the bin", so they restrict picking to 4-DoF top-down grasps.
  - In the same paper, the collision mask "can also include other parts of the system, such as the 3-D depth sensor and other parts of the hand". — [Domae et al.](https://merl.com/publications/docs/TR2014-065.pdf)
- **Arm and link collisions:** CARP models collisions between the manipulator and surrounding structures, beyond gripper–object collisions. Baselines fail by "planning difficulties due to collision" or predict unreachable poses because they ignore the environment. — [Lou et al.](https://ar5iv.labs.arxiv.org/html/2104.00776)
- **Wrist-camera body:** see Feldman et al. above. — [Feldman et al.](https://arxiv.org/html/2111.01510)
- **Detector bias (grasps generated without considering the gripper's approach or collisions):**
  - In 6-DOF GraspNet in clutter (Murali et al., ICRA 2020, foundational) [FT, arXiv], the object-centric evaluator gives high scores to colliding grasps. Without the learned collision filter, real-robot success is 60.7% (31/51); with it, 80.3% (41/51).
  - The system "only considers gripper pre-shape collisions by design", so motion planning can still fail. — [Murali et al.](https://ar5iv.labs.arxiv.org/html/1912.03628)

**Pre-2015 check for a success-against-position study**
- Ellekilde et al., IROS 2012 (pre-2015) [AB]: learning raised grasp success in industrial bin picking (parallel gripper and suction cup). The abstract says nothing about position in the bin or walls; full text is closed. — [Ellekilde et al.](https://api.openalex.org/works/doi:10.1109/IROS.2012.6385827)
- Domae 2014 (above) handles walls by masking, not by measuring success against distance.

**Patents (context only, [SN])**
- USPTO 12731275 excludes target parts whose distance to the container edge is below a threshold, to reduce wall-caused grip failures — [USPTO 12731275](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12731275)
- USPTO 12304066 checks the gripper body against bin walls with a bounding-volume hierarchy — [USPTO 12304066](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12304066)

### Inferences
- **How big is the wall effect?** The published "wall-aware minus wall-unaware" differences are:
  - +40.6 points for Corner-Grasp (preprint; my calculation from 45.7 → 86.3);
  - +57.3 points for CARP on the near-periphery arrangement (23.33 → 80.65; my calculation);
  - +3.3 to +10 points for the MDPI three-point ablation, and up to +20 points from its single-point baseline (my calculation).

  These bracket an effect of the same order as the brief's 36-point near-wall drop. None is conditioned on a prior failure.
- **A 50 mm wall band is plausible for this gripper.** The MDPI paper needed 30 mm of clearance for a 2-finger gripper with 40 mm fingers, and 20 mm collided every time. For an 80 × 40 mm gripper base, a 50 mm band is the same order of magnitude (inference; geometry differs).
- **Corners are worse than walls.** In a corner, two walls constrain both jaw directions. Danielczuk's heap rejection and Töper's "narrow spaces towards the corner" point the same way, but no source gives a corner-specific rate.

### Gaps
- No source reports grasp success against distance to the wall (or corner), for parallel jaws or for learned detectors. This was checked in 2015+ sources and in the pre-2015 work found (Domae 2014, Ellekilde 2012 abstract).
- No source splits failures into finger, wrist, arm and camera-body collisions near walls.
- No source measures the wall effect specifically after a failed grasp.
- Detector bias near walls (for example, from training on wall-free tabletops) is described but never quantified on its own.

## Q2. Which grasp pipelines filter candidate grasps by arm, wrist or gripper collision with the bin, and what do they gain?

### Takeaway
Collision-aware filtering is the best-supported remedy. It gives large gains when the baseline is wall-blind:
- +40 to +57 points (Corner-Grasp preprint; CARP);
- +20 points in clutter (6-DOF GraspNet with its collision filter);
- small gains when the baseline already avoids most collisions (+0.8 points, Toshiba; +3 to +10, MDPI).

Learned collision checks are fast:
- 0.01 ms per query, against 0.49 ms for mesh checking (SceneCollisionNet);
- 4 ms for a geometric wall validator (MDPI).

Reachability filtering also halves motion-planning time (1.71 → 0.90 s).

### Cited Findings
- **CARP (Lou et al., ICRA 2021) [FT, arXiv]**
  - A 3D CNN predicts the collision-free probability of each 6-DoF grasp pose (arm and environment). It is combined with a grasp-stability predictor and trained self-supervised in simulation over walls and large and small boxes.
  - Challenging (near-periphery) arrangement, planning/grasping rate %: RAND 12.90/3.23; VPG 41.94/35.48; 6-DOF GraspNet 21.57/20.46; reachability only (GSP+RP) 26.67/23.33; with CARP 93.55/80.65.
  - Averages: simulation 97.55% planning and 78.78% grasping; real robot 91.40% and 80.65% (31 runs per method).
  - The abstract's "improves the 6-DoF grasping rate by 95.7%" is not defined in the text I read. — [Lou et al.](https://ar5iv.labs.arxiv.org/html/2104.00776)
- **Corner-Grasp (preprint) [FT]**
  - RB10 arm; suction plus reconfigurable-finger gripper; 25 cm deep bin.
  - Collision-avoidance planning uses the reciprocating suction cup and finger reconfiguration. Success 45.7% → 86.3% and clear rate 75.0% → 96.7% (10 experiments per task).
  - Collision-aware grasp selection against greedy highest-probability selection: 86.3% vs 83.0%. — [Corner-Grasp](https://arxiv.org/html/2504.01861v1)
- **Arsalan et al., *AI* (MDPI) 2026 [FT]**
  - Wall-distance validator d_w(p) ≥ δ = 30 mm at every waypoint; mean validator time 4.0 ms.
  - Task success at low/medium/high clutter (30 trials each):
    - wall-unaware, single point: 83.33/80.0/66.66% (3.3/4.1/6.2 motions)
    - wall-unaware, three points: 90.0/86.66/83.33%
    - full wall-aware: 100/93.3/86.66%, with 0 wall contacts
  - Against "GraspNet with bin-wall constraints" (10 trials, high clutter): 40% (4.90 motions); VPG-WC 60%; proposed 90%. — [Arsalan et al.](https://www.mdpi.com/2673-2688/7/11/455)
- **Learning suction graspability considering grasp quality and robot reachability (Jiang et al., Front. Neurorobot. 16:806898, 2022) [FT]**
  - Reachability label: the fraction of wrist angles with a collision-free IK solution (IKfast + FCL).
  - Success: Dex-Net 4.0 suction 91.5%; quality-only 94.6%; quality + reachability 95.4%.
  - Motion-planning cost 2.91 / 1.71 / 0.90 s; grasp planning 0.60 / 0.15 / 0.17 s; about 560 picks per hour.
  - 10 trials × 13 objects; camera on the hand, imaging from a fixed home pose. — [Jiang et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8987443/)
- **6-DOF Grasping for Target-driven Object Manipulation in Clutter (Murali et al., ICRA 2020, foundational) [FT, arXiv]**
  - CollisionNet classifies collisions correctly in 89.7% of the cases where voxel checking fails.
  - Real robot: 60.7% → 80.3% (17.6 points). The filter covers gripper pre-shape only, not the arm. — [Murali et al.](https://ar5iv.labs.arxiv.org/html/1912.03628)
- **Object Rearrangement Using Learned Implicit Collision Functions (SceneCollisionNet; Danielczuk et al., ICRA 2021, doi:10.1109/icra48506.2021.9561516) [FT, arXiv]**
  - Robot–scene and object–scene collision prediction from a partial point cloud. Accuracy 93.2% vs 83.4% for the best mesh baseline; 0.010 ms vs 0.49–0.74 ms per query.
  - Simulated rearrangement: 110 vs 109 grasps and 99 vs 92 placements, in 100 vs 164 minutes.
  - No bins or walls (a tall box barrier only). — [Danielczuk et al. 2021](https://ar5iv.labs.arxiv.org/html/2011.10726)
- **Feldman et al., ICRA 2022 [FT]:** candidate poses are checked against the bin's bounding box and colliding attempts are discarded in advance; inference about 0.01 s per action. — [Feldman et al.](https://arxiv.org/html/2111.01510)
- **Liu et al., ICRA 2024 [FT]**
  - A predicted collision score per approach direction; grasps execute only if quality and collision score are both > 0.5.
  - Using 8 approach directions per contact instead of 1 raised challenging-scene success from 62.8% to 70.5% (and clearance from 72.3% to 83.0%). Even so, near-wall objects were removed in real tests. — [Liu et al.](https://arxiv.org/html/2405.06336)
- **Töper et al. [FT]:** model-based picking checks predefined grasps for collision and reachability. Near the walls these checks leave no feasible grasp (deadlock), which is what triggers the fallback levels. — [Töper et al.](https://arxiv.org/html/2608.28175v1)
- **Domae et al., ICRA 2014 (pre-2015) [FT partial]:** a binary collision-region mask, convolved with the depth map, rejects any grasp whose finger region overlaps higher points. It covers bin walls whenever they appear in the depth map, and the mask can include the sensor and hand parts. — [Domae et al.](https://merl.com/publications/docs/TR2014-065.pdf)

### Inferences
- **The gain depends on how wall-blind the baseline is.** An exact arm and wrist collision check against walls the camera cannot see is closest to CARP and Corner-Grasp "no-avoidance" conditions, which gained 40–57 points. Systems that already sample several grasp points or orientations gain much less (MDPI +3 to +10; Liu +7.7 from more approach directions).
- **A check alone does not raise success when no feasible grasp exists.** Töper's deadlocks and Liu's exclusion of near-wall objects show that a filter can turn a failed grasp into "no grasp available". It must then be paired with a push or reorientation, or a different gripper mode.
- **Check cost:** published figures are 0.01 ms per learned query and 4 ms for a geometric wall validator. In the papers that report both, the check costs much less than the grasp it saves.

### Gaps
- No paper reports the gain of an arm and wrist collision check separately from a gripper-only check, near walls of a given height.
- No paper reports how many near-wall states are left with zero feasible grasps after filtering, except qualitatively (Töper).
- There are no matched trials of collision-aware vs collision-unaware filtering in a simulation like PyBullet with a 6-DoF arm.

## Q3. Which works push, sweep or reposition objects away from walls before grasping, what do the pushes cost in time, and how much do they gain? Which use the wall as an aid instead? (Also covers gripper alternatives.)

### Takeaway
Pushing or shifting away from walls is established. Danielczuk 2018 and Berscheid 2019 are foundational; Feldman 2022, MDPI 2026 and Corner-Grasp (preprint) are recent.

**Gains**
- Grasp-confidence gains of about 0.1–0.24 (Danielczuk);
- about 92–98% grasp rate after one shift (Berscheid);
- +20 to +40 points in completion where pushing is learned jointly with grasping (VPG, challenging scenes; Feldman).

**Costs (seldom reported)**
- about 1 s per push (Danielczuk, YuMi);
- picks per hour falling from 323 to 170 when one shift precedes each grasp (Berscheid; about 10 s per shift cycle, my calculation).

**The wall as an aid**
- Wall-assisted methods (Zhou & Held; Yang et al.; Wu et al.) reach 78–98% on objects that are otherwise ungraspable.
- They need the object near the wall: Zhou & Held's method drops from 70% (close to the wall) to 32% (random placement).
- They take several primitive steps.

**Other grippers**
- Suction and multi-mode grippers sidestep the wall: Dex-Net 4.0 used suction on 82% of grasps.
- But suction-only fails on some objects (80% vs 95% on level-2 objects).

### Cited Findings
**Pushing or shifting away from walls**
- **Danielczuk et al., CASE 2018 (foundational) [FT]**
  - Five push policies. Free Space and Maximum Clearance Ratio explicitly account for bin walls; pushes are clipped or collision-checked against the bin.
  - Simulated heaps (> 1,000 scenarios; 1,907 observations): Free Space and Boundary Shear raise overall grasp confidence by 0.17 and 0.18, which is 0.07 and 0.08 above a quasi-random baseline.
  - Parallel-jaw confidence gain is about 0.22–0.23 against about 0.12 for the baseline (read from Fig. 3). The suction gain is not statistically different from baseline.
  - Physical ABB YuMi, 35 heaps: gain 0.24 ± 0.07 for heaps with initial confidence < 0.25, and 0.12 ± 0.06 for < 0.5. Each push took "approximately 1.0 seconds".
  - Failure mode: wall-aware policies could not find a collision-free push to move an object out of a corner, so "we are sometimes unable to plan a push that moves the objects away from the bin edges".
  - **Correction to lit_table §E:** "24%" is an absolute gain of 0.24 in grasp-confidence units, not a relative 24% rise in success. — [Danielczuk et al.](https://goldberg.berkeley.edu/pubs/CASE2018-mike-pushing-submitted.pdf)
- **Robot Learning of Shifting Objects for Grasping in Cluttered Environments (Berscheid, Meißner, Kröger, IROS 2019, doi:10.1109/iros40897.2019.8968042; foundational) [FT, arXiv]**
  - Setup: 18 × 28 cm bin; Franka gripper; overhead flange stereo camera. Two 30 mm shift primitives are learned to maximise the predicted grasp-probability gain.
  - The intro notes the bin "might block grasps in its corners". Heat maps show learned shifts away from the bin edge.
  - Picks per hour (PPH), grasp rate and shifts per grasp:

    | Scene | PPH | Grasp rate | Shifts per grasp |
    |---|---|---|---|
    | Single graspable object | 323 ± 3 | 100% | 0.02 |
    | Single non-graspable object | 170 ± 3 | 98.2% | 1.02 |
    | 20 of 20 objects | 274 ± 3 | 98.4% | 0.07 |
    | Novel objects in non-graspable positions | – | 92 ± 7% | 1.2 ± 0.3 |

  - Training: about 2,500 shifts (~9 h) and about 25,000 grasps (~100 h). — [Berscheid et al.](https://ar5iv.labs.arxiv.org/html/1907.11035)
- **Feldman et al., ICRA 2022 [FT]**
  - Shift plus 6-DoF grasp in 20 cm-tall bins. Challenging setting: clearance 88% vs 48%, completion 66% vs 11%, grasp success 40% vs 15%, against the baseline cited as [42]. Random setting: clearance 96% vs 72%, grasp success 80% vs 30%.
  - Most hard cases were solved by 6-DoF (tilted) grasps rather than shifts. — [Feldman et al.](https://arxiv.org/html/2111.01510)
- **Learning Synergies between Pushing and Grasping with Self-supervised Deep RL (VPG; Zeng et al., IROS 2018 per the brief; venue not re-verified; foundational) [FT, arXiv]**
  - Tabletop workspace with no walls; the reactive push baseline sometimes pushes objects "out of the workspace".
  - Simulated challenging arrangements: completion 82.7% vs 40.6% and grasp success 77.2% vs 51.7% against grasping-only.
  - Real challenging arrangements: completion 71.4% vs 42.9% and grasp success 83.3% vs 43.5%.
  - Action efficiency counts pushes as actions: 60.1% (sim) and 69.0% (real). — [Zeng et al. 2018](https://ar5iv.labs.arxiv.org/html/1803.09956)
- **Arsalan et al., *AI* 2026 [FT]**
  - Pushes that hit the wall-clearance check fall back to a linear push toward the bin centre. A target pressed against a wall is handled by a corner push plus a centre push (shown qualitatively).
  - Mean motions per task: 1.4/2.7/3.4. Mean pipeline latency per task type: 22.13–30.83 s (whole task, not per push). — [Arsalan et al.](https://www.mdpi.com/2673-2688/7/11/455)
- **Corner-Grasp (preprint) [FT]:** in bins, push actions made up 15.9% of actions (suction 22.8%, suction with collision avoidance 21.4%, finger 23.4%, magnetic 16.5%). — [Corner-Grasp](https://arxiv.org/html/2504.01861v1)
- **Dex-Net 4.0 memory policy (Mahler et al. 2019, foundational) [FT]:** masks segments that failed before and "pushes objects to create accessible grasps when none are available". Reliability on adversarial objects rose from 63% to 80%, at 242 MPPH. — [Mahler et al.](https://goldberg.berkeley.edu/pubs/Ambidextrous-Grasping-Science-Robotics-Jan-2019.pdf)

**Using the wall as an aid (extrinsic dexterity)**
- **Learning to Grasp the Ungraspable with Emergent Extrinsic Dexterity (Zhou & Held, CoRL 2022) [FT, arXiv]**
  - The policy pushes a box against the bin wall to rotate it, then grasps it with a parallel gripper.
  - Simulation: 100% with the wall, 0% with the wall removed ("not able to find a strategy").
  - Real robot (10 objects × 10 trials): 78% with automatic domain randomisation, 33% without (per-object counts sum to 32). Failures with domain randomisation: repeated rotation 38.1%, drops 28.5%.
  - Episodes are 40 steps, about 20 s of real time in simulation.
  - **Confirms lit_table's 78%**, now from full text. — [Zhou & Held](https://ar5iv.labs.arxiv.org/html/2211.01500)
- **Learning Extrinsic Dexterity with Parameterized Manipulation Primitives (Yang, Magnusson, Stork, Stoyanov, ICRA 2024, doi:10.1109/icra57147.2024.10611431) [FT, arXiv v3]**
  - Push to a boundary, pivot, flip, then grasp from the top. Real robot, 50 trials per condition:
    - learned flip: 96% (object close to the wall) and 98% (random placement);
    - Zhou & Held baseline: **70% close and 32% random**.
  - 2.86–4.58 primitive steps per episode (learned flip). — [Yang et al.](https://arxiv.org/html/2310.17785v3)
- **Learning Pre-Grasp Manipulation of Flat Objects in Cluttered Environments using Sliding Primitives (Wu et al., ICRA 2023, doi:10.1109/icra48891.2023.10160869) [AB]:** slides flat objects to the table edge (an edge, not a wall); "more than 85% success rates in the real world" on novel objects. — [Wu et al.](https://api.openalex.org/works/doi:10.1109/ICRA48891.2023.10160869)
- **Efficient Representations of Object Geometry for RL of Interactive Grasping Policies (Mosbach & Behnke, arXiv:2211.10957; venue not verified, so treated as a preprint) [FT]**
  - Simulated multi-fingered hand in a bin; the policy is not told about the walls but learns to slide a small part up the near wall.
  - Bin success 0.85 ± 0.02 with 5 objects and 0.81 ± 0.04 with 10. Wall use is shown only qualitatively. — [Mosbach & Behnke](https://ar5iv.labs.arxiv.org/html/2211.10957)
- **Leveraging Extrinsic Dexterity for Occluded Grasping on Grasp Constraining Walls (Kobashi & Tomizuka, arXiv:2507.14721; preprint) [AB]:** targets walls too tall for pivoting; reports "promising success rates" with no numbers in the abstract. — [Kobashi & Tomizuka](https://arxiv.org/abs/2507.14721)

**Gripper alternatives (suction, multi-mode, spatula)**
- **Dex-Net 4.0 [FT]**
  - The ambidextrous policy used suction on 82% of grasps. Reliability: 97% (level 1) and 95% (level 2), against 93% and 80% for a suction-only heuristic.
  - On level-2 objects the parallel jaws were used on 20% of attempts.
  - Table 1, level 2: 6 failures in 131 attempts (Dex-Net 4.0) vs 31 in 156 (suction heuristic). — [Mahler et al.](https://goldberg.berkeley.edu/pubs/Ambidextrous-Grasping-Science-Robotics-Jan-2019.pdf)
- **Robotic Pick-and-Place of Novel Objects in Clutter with Multi-Affordance Grasping (Zeng et al.; conference version ICRA 2018 and journal version IJRR according to search results, venue pages not opened; foundational) [FT, arXiv]**
  - Two primitives target walls: "flush grasp" (a spatula slides one finger between object and wall; used "for pixels near the sides of the bins") and "suction side" ("robust to thin and flat objects resting against walls"). Usage and success per primitive are not reported.
  - ARC 2017 final stow: 58.3% pick success with suction and 75% with grasping. — [Zeng et al. 2018/IJRR](https://ar5iv.arxiv.org/html/1710.01330)
- **Corner-Grasp (preprint):** see the action mix above; collision avoidance uses suction-cup reciprocation and finger reconfiguration. — [Corner-Grasp](https://arxiv.org/html/2504.01861v1)
- **Danielczuk 2018:** pushing helped parallel jaws much more than suction, since suction grasps depend on exposed top faces that pushes rarely change. — [Danielczuk et al.](https://goldberg.berkeley.edu/pubs/CASE2018-mike-pushing-submitted.pdf)

### Inferences
- **Cost per push.** Using published figures only:
  - Berscheid: 3600/323 ≈ 11.1 s per pick without a shift and 3600/170 ≈ 21.2 s with about one shift. One learned shift therefore costs about one extra grasp cycle (my calculation).
  - Danielczuk: about 1.0 s for the push motion alone, on a YuMi.
  - The right cost per push therefore depends on whether it includes re-imaging and re-planning.
- **Pushing helps parallel jaws most when the object can move.** That is exactly the near-wall case, unless the object is wedged in a corner, where Danielczuk's collision-avoiding pushes failed.
- **Wall-aided methods address a different failure from the brief's.** They help objects that are ungraspable because of their shape and orientation (flat, wide or occluded faces). They make success depend on being *near* a wall: Zhou & Held lost 38 points away from the wall. They are therefore not a direct fix for a parallel-jaw detector whose jaws hit the wall.

### Gaps
- No paper reports a push's time cost and its success gain for objects within a fixed distance of the wall.
- No paper compares, on the same bin, a push away from the wall against tilted 6-DoF grasps (Feldman says qualitatively that 6-DoF grasps did more) or against a collision check plus re-ranking.
- No wall-assisted method is evaluated in a 30 × 30 cm bin with 15 cm walls and a 6-DoF arm.
- Suction against parallel jaws is not split by wall distance anywhere.

## Q4. How do camera placement, field of view and occlusion near bin walls affect grasp detection?

### Takeaway
Evidence is thin and mostly indirect:
- **Moving the camera in clutter:** multi-view picking in a 30 × 30 cm bin raised success from 68% to 80%, at +1.7 s per pick.
- **Multi-camera ARC systems:** viewed bins from opposite sides; a third camera added little coverage.
- **Vendor guidance:** gives a formula for wall shadows from stereo or projector baselines. A closer camera means more occlusion.
- **Tall walls with a wrist camera:** make collisions harder to avoid.

No peer-reviewed study measures what happens when the walls fall outside the detector's input (the brief's setup), or the effect of raising the camera or cropping around the object.

### Cited Findings
- **Multi-View Picking: Next-best-view Reaching for Improved Grasping in Clutter (Morrison, Corke, Leitner, ICRA 2019, doi:10.1109/icra.2019.8793805; foundational) [FT, arXiv]**
  - Setup: wrist-mounted RealSense D435 on a Panda; a **30 × 30 cm bin**; 20-object piles.

    | Condition | Success | Time per pick | MPPH |
    |---|---|---|---|
    | Single view | 68% | 8.8 s | 281 |
    | Multi-view (γ = 0) | 80% | 10.5 s | 273 |
    | Multi-view (γ = 0.2) | 79% | 9.2 s | 308 |
    | Fixed 50-view trajectory | 78% | 11.4 s | – |

  - Viewpoints are chosen where grasp-map entropy is high: "around areas of clutter, occlusion and complex geometry". Walls are not discussed. — [Morrison et al.](https://ar5iv.arxiv.org/html/1809.08564)
- **Zeng et al. (ICRA 2018 / IJRR; foundational) [FT]:** two RGB-D cameras overlook each bin from "opposite viewpoints"; "Adding a third camera did not significantly improve visual coverage". Holes are filled by triangulating between the views. — [Zeng et al.](https://ar5iv.arxiv.org/html/1710.01330)
- **Feldman et al., ICRA 2022 [FT]:** the wrist-mounted D415 "adds to the difficulty of avoiding collisions" in 20 cm-tall bins. — [Feldman et al.](https://arxiv.org/html/2111.01510)
- **Mahler et al. 2019 (foundational) [FT]:** the benchmark uses "only one industrial high-resolution depth camera positioned directly overhead", which the authors list as a limitation. The most common failure is grasping objects occluded by overlap in the heap. — [Mahler et al.](https://goldberg.berkeley.edu/pubs/Ambidextrous-Grasping-Science-Robotics-Jan-2019.pdf)
- **Zivid knowledge base (vendor documentation, not peer-reviewed) [FT page]**
  - Wall/divider occlusion ≈ bin depth × (baseline/2) / distance. Examples: about 22.0 mm (110 mm baseline, 200 mm deep bin, 500 mm distance) and about 53.1 mm (250 mm baseline, 425 mm, 1000 mm).
  - "A shorter camera-to-bin distance increases occlusion even with a shallower bin". Place the camera above the wall and align the baseline with it. — [Zivid](https://support.zivid.com/en/latest/camera/reference-articles/calculate-occlusions.html)
- **Jiang et al. 2022 [FT]:** the hand-mounted camera images only from the home pose, acting as a fixed overhead camera. No viewpoint ablation. — [Jiang et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8987443/)

### Inferences
- **Field of view, not occlusion, is the likely cause in the brief's setup (geometry; not measured in any source).** A simulated pinhole depth camera has no projector baseline. When it sits inside the bin's footprint looking down, the walls cannot hide the floor next to them; they are simply outside the image if the field of view is narrow. The detector then cannot score wall collisions, which matches the "wall-unaware" conditions in Arsalan et al. and Corner-Grasp, which lost 20–40 points.
- **Raising the camera vs adding a collision check.** Raising the camera brings the wall tops into view at the cost of pixels per object; no published bin study gives that trade-off. An exact arm and wrist collision check (Q2) makes the wall information independent of the camera.
- **Moving the camera helps, at a time cost.** Morrison's +12 points at +1.7 s per pick is the only published figure in a bin of the same footprint (30 × 30 cm). It addresses clutter and occlusion, not walls specifically.

### Gaps
- No study of how a grasp detector performs when the bin walls are outside its input crop, or of object-centred crops near walls.
- No study of camera height against grasp success in bins.
- No study of overhead vs angled cameras for near-wall objects with a parallel gripper.
- Not opened, so not used: a 2021 RA-L paper on multi-view depth fusion for bin picking, Breyer et al. IROS 2022 (closed-loop next-best view), and GraspView (arXiv 2511.04199).

## Q5. What is clearly unaddressed?

### Takeaway
What is known: walls and corners hurt parallel-jaw grasping; collision-aware filtering recovers most of the loss when the baseline is wall-blind; pushing or shifting restores access at roughly one extra action per object; wall-assisted dexterity helps a different class of objects.

What is unaddressed:
1. a measured success-against-wall-distance relation;
2. the wall effect conditioned on a prior failed grasp;
3. a matched comparison of remedies (collision check, push, camera change, gripper mode) on the same bin with their time costs;
4. the camera-input cause (walls outside the detector's view) isolated from collision causes.

### Cited Findings
- **Near-wall cases excluded or left qualitative:**
  - Liu et al. removed near-wall objects from real tests — [Liu et al.](https://arxiv.org/html/2405.06336)
  - Töper et al. report wall-concentrated deadlocks without counts by location — [Töper et al.](https://arxiv.org/html/2608.28175v1)
  - Arsalan et al. state they do not split results by wall or corner proximity and test one bin geometry — [Arsalan et al.](https://www.mdpi.com/2673-2688/7/11/455)
- **Corner case unsolved by collision-free pushing:** Danielczuk et al. — [Danielczuk et al.](https://goldberg.berkeley.edu/pubs/CASE2018-mike-pushing-submitted.pdf)
- **Only qualitative comparison of shifting vs 6-DoF grasps** near tall walls: Feldman et al. — [Feldman et al.](https://arxiv.org/html/2111.01510)
- **Wall-aided methods depend on the object being at the wall** (70% close vs 32% random): Yang et al. — [Yang et al.](https://arxiv.org/html/2310.17785v3)
- **Strongest multi-mode evidence is a preprint** with 10 experiments per task: Corner-Grasp — [Corner-Grasp](https://arxiv.org/html/2504.01861v1)

### Inferences
- **Stated gaps.** These rest on peer-reviewed sources (Töper; Liu; Arsalan; Feldman; Danielczuk; Yang), not on Corner-Grasp alone, so no gap depends only on a preprint.
- **What the post-failure wall effect could not be separated into in the literature found:**
  - the failure pushing the object toward a wall;
  - the detector's input not showing walls;
  - collisions.

### Gaps
- IEEE Xplore and Google Scholar were not searched directly (DBLP blocked automated access).
- ScienceDirect was not tried.
- Results tables were not read for Domae 2014 or for the ICRA 2018 version of Zeng et al.
- Full text was not read for Wu et al. 2023, Kobashi & Tomizuka 2025 or Ellekilde et al. 2012.
- The negative findings above do not show that no such work exists.

### Future work ideas
- Report grasp success binned by distance to the nearest wall and corner, so later work can compare against a curve rather than a single near/far split.
- Report each remedy's added time per attempt from published hardware figures (e.g., about 1 s per push on a YuMi; about 1.7 s per pick for multi-view) alongside its success gain.

### Search log
Tools: **WS** = WebSearch (mode in brackets); **WF** = WebFetch (lookups, not searches). Hits = sources used in these notes / results returned (about 10 per web search).

| # | Tool | Exact query | Useful hits |
|---|---|---|---|
| 1 | WS (standard) | `Corner-Grasp multi-mode gripper bin corners walls` | 1 (Corner-Grasp) / 10 |
| 2 | WS (standard) | `CARP collision-aware reachability predictor 6-DoF grasping` | 1 (Lou et al. 2021) / 10 |
| 3 | WS (extended) | `grasp success distance to bin wall evaluation bin picking` | 3 (Arsalan 2026; Danielczuk 2018; Jiang 2022) / 9 |
| 4 | WS (standard) | `occluded grasping extrinsic dexterity wall push flat object grasp 2023 2024` | 3 (Zhou & Held; Yang et al.; Kobashi & Tomizuka) / 10 |
| 5 | WS (standard) | `"flush grasp" objects against bin wall multi-affordance suction picking` | 1 (Zeng et al. 1710.01330) / 10 |
| 6 | WS (standard) | `next-best-view grasping clutter bin occlusion viewpoint grasp success rate` | 1 (Morrison et al.); 3 others not opened / 10 |
| 7 | WS (standard) | `pre-grasp sliding thin object against wall parallel gripper bin RA-L` | 1 (Wu et al. 2023); Hang et al. RA-L 2019 not opened / 10 |
| 8 | WS (extended) | `learned grasp detector collision with bin walls filter infeasible grasps motion planning failures bin picking 2023` | 3 (Feldman 2022; Liu 2024; Töper 2026) / 9 |
| 9 | WS (standard) | `SceneCollisionNet learned collision checking grasp clutter success rate` | 2 (Danielczuk 2021; Murali 2020) / 10 |
| 10 | WS (extended) | `bin picking camera viewpoint occlusion bin walls depth camera mounting angle grasp detection` | 1 (Zivid documentation); RA-L 2021 multi-view fusion not opened / 9 |
| 11 | WS (standard) | `Learning Pre-Grasp Manipulation of Flat Objects in Cluttered Environments using Sliding Primitives success` | 1 (Wu et al. 2023) / 10 |
| 12 | WS (standard) | `Dex-Net 4.0 ambidextrous suction parallel jaw bin walls failure modes collisions` | 1 (Mahler et al. 2019) / 10 |
| 13 | WS (standard) | `Ellekilde learning framework improving success rates industrial bin picking IROS 2012 object pose bin` | 1 (Ellekilde 2012, pre-2015 check; no wall data) / 10 |
| 14 | WS (standard) | `bin picking grasp failure near container wall collision gripper fingers 2010 2012 2014 graspability depth map` | 1 (Domae 2014, pre-2015) + 2 patents (context) / 10 |
| 15 | WS (standard) | `"distance to the wall" OR "distance from the wall" grasp success rate bin picking objects` | 1 (Mosbach & Behnke); 0 distance curves / 10 |
| 16 | WS (standard) | `grasp network trained tabletop fails in bin container walls domain gap false grasps on bin rim` | 0 peer-reviewed (a blog; REGNet V2 preprint opened, no wall data) / 10 |

Lookups (WF):
- **DBLP search API**, 3 title queries (Corner-Grasp; Feldman et al.; Liu et al.): blocked by bot protection (Anubis).
- **OpenAlex `search=`**, 3 queries (Corner-Grasp: no published version found; Feldman → ICRA 2022; Liu → ICRA 2024).
- **OpenAlex `title.search` OR query** for 6 titles, giving venues and DOIs for Murali 2020, Danielczuk 2021, Yang 2024, Morrison 2019, Lou 2021 and Berscheid 2019.
- **OpenAlex DOI records** for Wu et al. 2023 and Ellekilde et al. 2012 (abstracts).

Pages and PDFs opened for full text:
- arXiv HTML or ar5iv: 2504.01861, 2104.00776, 2211.01500, 2111.01510, 2608.28175, 2405.06336, 1710.01330, 1912.03628, 2011.10726, 1809.08564, 1803.09956, 1907.11035, 2211.10957, 2310.17785, 2410.09431 (partial)
- arXiv abstract pages: 2507.14721, 2101.04781 (not relevant), 2302.08152 (no wall data)
- MDPI *AI* 7(11):455; PMC8987443
- PDFs: Danielczuk CASE 2018 (submitted version); Domae ICRA 2014 (MERL TR2014-065, pp. 1–8 of the TR); Mahler Sci. Robot. 2019 (pp. 2–6)
- Zivid occlusion page
