# Grasp failure recovery and sequential failures (bin picking and tabletop), as of 2026-12-24

Scope: what robots do after a failed grasp (retry, regrasp, switch gripper/model/planner, escalate to a larger or remote model, ask a human, push/shift, give up), measured success after a failure versus first-attempt success, correlated failures between grasp methods, and recovery rules that weigh time, energy or network cost.

Access marks used on every citation: **[full text read]**, **[partial full text read]** (named sections/pages only), **[abstract only]**, **[secondary summary read]**, **[search snippet only]**. Status marks: **peer-reviewed**, **preprint** (arXiv, no published version found), **foundational** (pre-2021; pre-2015 papers are additionally labelled "pre-2015"). Numbers are quoted only from text actually read. Derived numbers are labelled "derived by me".

Already in `docs/phase2/lit_table.md` and **not re-opened in this session, so not re-cited as evidence here**: Rodriguez et al. *Abort and Retry in Grasping* (IROS 2011); Danielczuk et al. *Linear push policies* (CASE 2018); Zhou & Held (CoRL 2022); *Haptic Search with the Smart Suction Cup* (T-RO 2023); *Exploratory Grasping* (CoRL 2021); *Improving Robotic Bin-Picking Performances through Human–Robot Collaboration* (Applied Sciences 2023); FIRE-Grasp (RA-L 2026); Tan & Zhang master's thesis (2026); Chinchali et al. (RSS 2019 / Auton. Robots 2021); Grasp-HGN (ACM TECS 2025); Nishio VLA handover (arXiv 2611.08987); Agentic RAG-VLM (arXiv 2606.31200). The notes below extend that table and do not repeat it. Sanders 2020, Töper 2026, Fleet-DAgger 2022 and DiMuRe were re-opened as the task requested.

---

## Q1. Which works measure grasp success on retries or after a failure (same scene), and what do they find? Is "the scene is hard" separated from "the failed attempt changed the scene"?

### Takeaway
No peer-reviewed work found reports first-attempt success alongside success conditional on a previous failure in the same scene for a learned grasp detector in bin picking. The closest evidence is mixed:
- Sanders et al. (CASE 2020) show that deterministic Markov policies repeat the same failed grasp; in simulation on EGAD, failure runs reach the 20-failure cap.
- A Nov 2026 dexterous-grasping preprint implies a steep per-attempt decline (my derivation, about 79% → 37% → 19%).
- A Nov 2026 SO-101 placing preprint finds no decline at all (62% after a failure against 60% overall).

No work separates "hard scene" from "the failed attempt changed the scene"; Töper et al. (IROS 2026) report that failed grasps sometimes moved parts into better poses.

### Cited Findings

**Sequential failures with a Markov grasp policy (peer-reviewed, foundational)**
- Sanders, Danielczuk, Mahler, Tanwani, Goldberg, *Non-Markov Policies to Reduce Sequential Failures in Robot Bin Picking*, IEEE CASE 2020 — peer-reviewed, foundational (pre-2021), **[full text read]** — [PDF](https://autolab.berkeley.edu/assets/publications/media/CASE20_0288_FI%20(3).pdf):
  - Mechanism, quoted from the abstract: "when a computed grasp fails to lift and remove the object, the bin is often left unchanged; as the sensor input is consistent, the system retries the same grasp over and over."
  - Definition: a sequential failure object (SFO) is an object "that can be successfully grasped by one of the available gripper types but consistently produce[s] errors … for another gripper type." Sanders et al. call SFOs objects "prone to sequential failures."
  - Metrics: sequential failure rate SFR = E[M_τ / r_τ], where M_τ = failed picks immediately followed by another failed pick; median length of failure sequences (MSL); mean picks per hour (MPPH).
  - Failure case study: 20 physical Dex-Net 4.0 trials of 25 objects had 76 failures across 576 picks (86.8% reliability). Of these, 25 were parallel-jaw failures (33%; 96% of them "insufficient friction") and 51 suction failures (67%; 43% "uneven surface", 23% "broken seal", 20% "porous surface", 13% "edge contact").
  - Simulation on 100 EGAD objects from the highest difficulty level, heaps of 12, 500 trials per policy:
    - Markov policy: SFR 0.74, **MSL 20.0** (the cap: a trial ends after "twenty failed grasps in a row"), MPPH 711.
    - Non-Markov policies: MSL 2.0, with SFR 0.06–0.09 and MPPH 1077–1137.
  - Physical runs, ABB YuMi, 12 SFOs, 10 trials per policy:
    - the Markov policy's reliability on these objects is low: "27% compared to 95% for standard objects"
    - SFR 2.42 (Markov) → 0.38 (swap policy)
    - MSL 4.0 → 2.0
    - MPPH 81.4 → 168.3
  - Sanders et al. also state "there may not be a significant correlation between the failure modes a SFO may cause and its representation in a depth image." In their framing, the cause is an unobservable object property (the object is hard), not a change made by the failed attempt.

**Fallback hierarchy and failed grasps that change the scene (peer-reviewed, accepted)**
- Töper et al., *Picking Bins Empty*, IROS 2026 (accepted; arXiv 2608.28175) — **[full text read]** — [HTML](https://arxiv.org/html/2608.28175):
  - Baseline retry: the model-based baseline is allowed "two retries by repeating the camera scan without rearranging the objects in the bin."
  - Results by method:
    - model-based: clearance 50.9% (229/450), grasp success 99.1% (229/231)
    - Contact-GraspNet alone: clearance 100%, grasp success 45.6% (450/986)
  - Failed grasps can help: "In some cases, even unsuccessful grasps resolved deadlock situations by repositioning parts into more favorable poses." A failed attempt can change the scene for the better, not only for the worse.
  - Not reported: attempts per object, or success of the attempt that follows a failure.

**Per-attempt shares in dexterous regrasping (preprint)**
- Xu, Sun, Zou, *Dr. Grasp-RL*, arXiv 2611.29610 (Nov 2026) — **preprint**, **[full text read]** (HTML) — [HTML](https://arxiv.org/html/2611.29610):
  - The policy continues from the failed state "without resetting the scene or policy history." An attempt ends after 0.3 s without finger–object contact.
  - Test objects, with arm:
    - teacher: success 92.11%; 0.859 of successes on the first attempt; 8.3% / 2.7% / 3.1% on the 2nd / 3rd / ≥4th
    - student: success 88.06%; 0.806 of successes on the first attempt; 10.6% / 4.3% / 4.5% on the 2nd / 3rd / ≥4th
  - Recovered episodes add about 13.0 (teacher) and 17.1 (student) points of total success.
  - Arm-mounted baselines: "at most 0.8%" of successes come after the first attempt.
  - The paper does not report conditional per-attempt rates.

**No drop after a failure in a different task (preprint)**
- Telrandhe & Sharma, *Practice Is Not Free: Measuring the Embodied Cost of Reset-Free Robot Practice*, arXiv 2611.19979 (Nov 2026) — **preprint**, **[full text read]** (HTML) — [HTML](https://arxiv.org/html/2611.19979):
  - Setting: SO-101 arm, two ACT policies placing and retrieving a cube.
  - Result: "a place attempt that directly followed a failed place succeeded 8 of 13 times (62%)" against "28 of 47 (60%) overall."
  - Retries without a human reset in between: "6 of 10 (60%)."
  - The abstract concludes "a retry right after a failure was as likely to succeed as any other attempt."
  - This is a placing task with a small n, not bin picking.

**Naive retries in fetching (venue not confirmed)**
- Han et al., *FetchBench: A Simulation Benchmark for Robot Fetching*, arXiv 2406.11793 — **[partial full text read]** (HTML v2, §6.2 and §7) — [HTML](https://arxiv.org/html/2406.11793v2):
  - Venue: the code repository is named "FetchBench-CORL2024", but the page does not state a venue, so it is **not confirmed**.
  - Retrying the pipeline up to five times "improves success rates by a margin of 8%-13%." Meanwhile "the average computation time almost doubled" and trajectory length rose by about 75%; the authors conclude "doing naive retrials is an inefficient strategy."
  - Real-robot failure causes: 25.8% low-quality grasp poses (slip), 27.3% motion-planning failure, 23.5% unexpected collision.

**Benchmark protocols that allow re-planning**
- Chen, Kiyokawa, Hu, Wan, Harada, *A Multi-Level Similarity Approach for Single-View Object Grasping*, arXiv 2507.11938 — **preprint**, **[partial full text read]** (first 100k characters) — [HTML](https://arxiv.org/html/2507.11938):
  - The clutter metric allows "a single re-planning attempt … after a grasp failure."
  - First-attempt and re-plan success are **not** reported separately. Their method: grasp success 43/46 (93.5%) and declutter rate 43/45 (3 objects).
- Xu et al., *DebrisBench*, arXiv 2612.16100 (Dec 2026) — **preprint**, **[abstract only]** — [abs](https://arxiv.org/abs/2612.16100):
  - Giving a depth-only planner "a memory of failed attempts" "raises its clearance rate from 84.8% to 94.3%."
  - "Rejecting grasps likely to fail, it clears 90.9% with 98% grasp success."

**Pre-2015 context: per-object failure in cloud grasping**
- Kehoe, Matsukawa, Candido, Kuffner, Goldberg, *Cloud-Based Robot Grasping with the Google Object Recognition Engine*, ICRA 2013 — peer-reviewed, foundational, pre-2015, **[full text read, pp. 1–6]** — [PDF](https://goldberg.berkeley.edu/pubs/Kehoe_GG_ICRA_2013.pdf):
  - Per-object grasp failure rates ranged from 0.00 (soap) to 0.23 (mustard), with 13–15 trials each.
  - Failures are attributed to object-specific pose-error sensitivity: the mustard bottle "is nearly the width of the PR2's gripper opening"; the air freshener was "prone to rolling out of the gripper."
  - There is no retry analysis.

### Inferences
- **Derived by me from Dr. Grasp-RL's Table 3 numbers** (teacher, test objects, with arm):
  - first-attempt success ≈ 92.11 × 0.859 ≈ 79.1% of episodes
  - success on the 2nd attempt given a 1st failure ≈ (92.11 × 0.083) / (100 − 79.1) ≈ 7.6 / 20.9 ≈ **37%**
  - 3rd given two failures ≈ 2.5 / 13.2 ≈ **19%**
  - student: ≈ 71% → 32% → 19%

  Caveats: these are lower bounds if episodes can end (time limit) before a further attempt. It is also dexterous grasping, not parallel-jaw bin picking, and a preprint. Even so, the shape (later attempts far below the first) agrees with the thesis observation.
- The two preprints point opposite ways. In the placing task (Telrandhe & Sharma), failures look state-independent, so retries are as good as first tries. In grasping with persistent object or scene properties (Sanders: unobservable surface properties; Dr. Grasp-RL by my derivation), later attempts are much worse. A drop after failure therefore points to state-dependent failure: a hard object or pose, or a scene left worse. Telrandhe & Sharma say their cost-aware rule "needs a setting where states differ in how likely they are to fail" to beat a fixed rule.
- Sanders' EGAD result (Markov MSL 20.0 = cap) is the published case of the "deterministic detector + unchanged scene → identical repeat" mechanism. Töper's remark shows the opposite case, where a failed attempt rearranges parts favourably. Which effect dominates depends on the setup, and none of the papers read measures the balance.

### Gaps
- No peer-reviewed bin-picking or tabletop paper found reporting P(success | previous failure, same scene) next to first-attempt success for a learned parallel-jaw detector. The dexterous-grasping and placing data above are both preprints.
- No paper found separating a "hard scene" from an "attempt-changed scene", for example by re-running a fresh first attempt on the post-failure state, or by comparing against untouched scenes with matched difficulty.
- Pre-2015 searches (regrasp after a displaced object, 2009–2013; GraspIt-era comparisons) found no such measurement. Rodriguez et al. 2011, already in `lit_table.md`, assumes independence between repetitions and does not test it.
- Standard clutter-removal protocols that stop after two or three consecutive failures (VGN, GIGA, ClutterDexGrasp) were seen only in search snippets and not opened, so they are not cited. They define a give-up rule but report pooled success, not success after a failure.

---

## Q2. Which works study correlated or shared failures between grasp detectors, ensembles or fallback planners, and how much does a backup add?

### Takeaway
That redundant versions fail together is established in software reliability: Eckhardt & Lee 1985 (theory) and Knight & Leveson 1986 (experiment). In grasping, no published work found measures a backup detector's success on the cases where the primary failed. Fallback systems report system-level gains instead:
- Sanders: switching gripper after a failure doubles MPPH on objects chosen so that the other gripper works.
- Töper: a 45.6%-success model-free fallback lifts clearance from 50.9% to 100%.
- ECNNs: an input-weighted ensemble adds about 3/30 grasps over the best member.

A 2025 four-method benchmark shows the two learned methods sharing weaknesses that the analytic methods do not, but it gives no per-object overlap matrix.

### Cited Findings

**Foundational software-reliability evidence (pre-2015)**
- Knight & Leveson, *An Experimental Evaluation of the Assumption of Independence in Multiversion Programming*, IEEE TSE 12(1):96–109, 1986 — peer-reviewed, foundational, pre-2015. **[secondary summary read]**: the paper's abstract plus a course critique hosted by KTH; the original paper was not read. [KTH copy](https://www.kth.se/social/files/564df871f2765419e306178d/KnightLeveson.pdf).
  - Abstract: "27 versions of a program were prepared independently from the same specification … and then subjected to one million tests. … the programs were individually extremely reliable but … the number of tests in which more than one program failed was substantially more than expected."
  - From the critique, secondary: "most common failures were where two programs failed on the same test case (551)"; z-score 100.55, null hypothesis of independence rejected at α = 0.01.
- Eckhardt & Lee, *A theoretical basis for the analysis of multiversion software subject to coincident errors*, IEEE TSE SE-11, Dec 1985 — peer-reviewed, foundational, pre-2015, **[abstract only]** (NASA NTRS record) — [NTRS](https://ntrs.nasa.gov/citations/19870030726):
  - The paper gives a probabilistic framework built on an "intensity of coincident errors" function: how likely programmers are to introduce faults that make versions fail together.
  - It also gives a condition under which a multiversion system beats a single version.
  - The stronger statement that independent development "cannot result in independence of failure behaviour" was seen only in a **[search snippet only]** of the NASA TM and is not relied on.

**Switching gripper after a failure (backup by modality)**
- Sanders et al., CASE 2020 — **[full text read]** — [PDF](https://autolab.berkeley.edu/assets/publications/media/CASE20_0288_FI%20(3).pdf).
  - Policies:
    - **swap**: "first attempts a similar grasp with another gripper. If the second grasp fails then the immediate area is masked"
    - **cluster/cache**: mask the whole object for the failed gripper
    - **circle**: mask a radius-r disc around the failed grasp
  - Physical: swap was best, with SFR 2.42 → 0.38 and MPPH 81.4 → 168.3; the circle policy reached MPPH 140.8.
  - Circle-radius sensitivity (simulation, 100 trials per radius):
    - r = 0.005 m: SFR 2.48, POSP 0.55
    - r = 0.045 m: SFR 1.12, POSP 0.44
    - "large masks eliminate many unsuccessful grasps, but also eliminate a number of successful grasps."
  - Selection: the SFO set is defined as objects graspable by at least one gripper, so this backup is tested where its failures are, by construction, not shared with the primary.

**Model-based primary with model-free fallback**
- Töper et al., IROS 2026 (accepted) — **[full text read]** — [HTML](https://arxiv.org/html/2608.28175):
  - Model-based alone: 99.1% grasp success but 50.9% clearance.
  - Contact-GraspNet alone: 45.6% success; by part, A 71.4%, B 29.8%, C 55.0%.
  - Hybrid, manual initialisation: 100% clearance in all 30 bins, grasp success A 91.9%, B 83.6%, C 89.3%.
  - 15 bins: 18 deadlocks resolved by Level II, 1 by Level III, 3 by Level IV.
  - Contact-GraspNet's success **on the specific objects where Level I deadlocked** is not reported.

**Ensemble of grasp networks**
- Alladkani, Akl, Calli, *ECNNs: Ensemble Learning Methods for Improving Planar Grasp Quality Estimation*, arXiv 2105.00329 — **[full text read]** (ar5iv) — [ar5iv](https://ar5iv.labs.arxiv.org/html/2105.00329).
  - Venue: `lit_table.md` lists ICRA 2021, but the ar5iv page does not show a venue, so it is unconfirmed here.
  - Members: GQ-CNN 4.0, GG-CNN, and an RGB GG-CNN variant.
  - YCB physical test, 30 grasps: GQ-CNN 20/30, Gen-RGB 17/30, Gen-D 22/30, input-weighted GrImECNN 25/30. The abstract reports "a 6% increase in the grasp success on the Cornell Dataset compared to the best-performing individual algorithm."
  - Premise: "it is necessary that the output of each expert is sufficiently different." There is **no analysis** of how often members fail on the same inputs.

**Disagreement as a gate**
- Shi, Zhu, Tremblay, Birchfield, Ramos, Anandkumar, Zhu, *Fast Uncertainty Quantification for Deep Object Pose Estimation*, ICRA 2021 — peer-reviewed, **[abstract only]** — [abs](https://arxiv.org/abs/2011.07748):
  - "2-3 pre-trained models" compared by "average pairwise disagreement."
  - "in a real robot grasping task, our method increases the grasping success rate from 35% to 90%."
  - Here diversity between members is used to detect likely failure, not to back up after one.

**Four grasp methods on the same objects**
- Rameshbabu et al., *A Benchmarking Study of Vision-Based Robotic Grasping Algorithms: A Comparative Analysis*, IEEE Robotics & Automation Magazine 2025 (doi 10.1109/MRA.2025.3603931) — peer-reviewed, **[full text read]** (arXiv v2 HTML) — [HTML](https://arxiv.org/html/2307.11622v2):
  - Methods: GG-CNN, a ResNet-based model, and two analytic methods (Top Surface, Mask-based). Objects: 10 YCB objects. Each cell is 60 trials.
  - Simulation success: 0.567 / 0.750 / 0.883 / 0.850. Real setups range down to 0.250 for both learned methods.
  - Both learned methods "consistently exhibited lower performance when handling objects with curved surfaces, such as fruits," and "struggle to deliver" the accuracy needed for the tennis ball.
  - The analytic methods fail on different objects: medium clamp for Top Surface, mustard for Mask-based. Mustard "achieved the lowest scores" overall.
  - No per-object × per-method matrix or overlap statistic is given.

**Pre-2015 grasp-planner comparisons**
- One pre-2015 search (GraspIt-era comparisons) found no study of shared per-object failure across grasp planners.
- The closest hit, Bekiroglu et al. 2019/2020, *Benchmarking protocol for grasp planning algorithms*, was seen as a **[search snippet only]** and is not relied on.

### Inferences
- The thesis observation (a backup network does 15–23 points worse after a failure than its stand-alone accuracy predicts) is the grasping version of Knight & Leveson's finding. The principle is foundational, but no grasping paper found measures it.
- Published grasping backups deliberately use **different modalities or method families**: suction ↔ parallel jaw (Sanders), model-based ↔ model-free (Töper), analytic ↔ learned (Rameshbabu, as context). Their gains are reported at system level (MPPH, clearance), which cannot tell how much of the gain comes from the backup succeeding on the primary's failures.
- Rameshbabu's qualitative pattern (two learned depth/RGB methods sharing weaknesses on curved and small targets; analytic methods failing elsewhere) is consistent with two learned planar detectors such as GR-ConvNet and GG-CNN2 having more correlated failures than a learned/analytic pair. This is an inference from qualitative text, not a measured overlap.
- Sanders' SFO definition builds in non-shared failure (at least one gripper works). Their swap gains are therefore best read as an upper bound on what a backup adds when failures are modality-specific.

### Gaps
- No grasping paper found that reports a backup detector's success conditional on the primary's failure, or compares it with the backup's unconditional success.
- No grasping paper found that reports a pairwise failure-overlap statistic (e.g., Q-statistic, double-fault rate) between grasp detectors on the same scenes.
- Pre-2015 search found none either.
- ECNN's per-object table might allow a rough overlap check, but its per-network Cornell numbers are only in a figure that was not readable.

---

## Q3. Which systems choose among recovery actions (retry, switch model, push/perturb, ask remote help, give up), and do any account for time, energy or network cost?

### Takeaway
Tiered or diagnosis-guided recovery exists:
- Töper's four-level fallback (peer-reviewed)
- DiMuRe's diagnosis-guided choice among reuse, recovery skill and MLLM replanning (preprint)
- the LIBERO-RECOVER taxonomy (preprint)
- PICA's small-to-large model hand-off (preprint)

Time enters through picks-per-hour metrics (Sanders; Berscheid) and through explicit human-time or workload costs: Fleet-DAgger (t_T, t_R, ROHE); Banerjee et al. HRI 2026 (query cost); Telrandhe & Sharma (wall-clock time, joint travel, human interventions; preprint). No paper found charges **energy** to a recovery choice. None found weighs **network** cost when escalating after an actual failed grasp. Pre-2015 work already had cloud grasping that gives up below a confidence threshold (Kehoe 2013) and robots that detect failure and ask people for help (Knepper 2015).

### Cited Findings

**Tiered fallback with triggers (peer-reviewed, accepted)**
- Töper et al., IROS 2026 — **[full text read]** — [HTML](https://arxiv.org/html/2608.28175):
  - Levels and triggers:
    - Level I: model-based, the default
    - Level II: grasp exploration, when "none of the grasps in the database are collision-free and reachable"
    - Level III: model-free fallback, when the 6D pose is below a confidence threshold
    - Level IV: remaining points, for detection errors
  - Failure memory: grasps are ranked by an upper Wilson bound, and grasps below 75% are disabled. This is set to "instantly block grasps if the initial two grasping attempts are unsuccessful." Near-duplicates (4 mm, about 23°) are blocked too.
  - Time: Levels II–IV add "a 1.01 s overhead for grasp generation and 1.36 s for collision checking." No total cycle time is given.
  - Near walls: "this issue occurs particularly for objects close to the side walls of the bin," and full clearance is "especially" hard "in narrow spaces towards the corner of bins" for parallel-jaw grippers.

**Memory-based switching measured in picks per hour (peer-reviewed, foundational)**
- Sanders et al., CASE 2020 — **[full text read]** — [PDF](https://autolab.berkeley.edu/assets/publications/media/CASE20_0288_FI%20(3).pdf):
  - Time accounting: physical MPPH uses a constant "T_pick = 12s" per pick, because "the setup does not take additional time to switch tools." Recovery time is therefore not differentiated by action.
  - Give-up rule: a trial ends after 20 consecutive failures. In physical runs an object was removed by hand after 20 failed attempts, which "only occurred once across all trials."

**Diagnosis-guided recovery and a larger model (preprint)**
- Yi et al., *Diagnosis-Guided Adaptive Recovery for Robot-Use Agents* (DiMuRe), arXiv 2611.04226 (v2 18 Dec 2026) — **preprint**, **[abstract only]** — [abs](https://arxiv.org/abs/2611.04226):
  - Online diagnosis followed by adaptive recovery that "selects and combines original program reuse, recovery skill invocation, and MLLM-assisted replanning."
  - Results: +27.2 and +13.4 points under matched disturbances; real ARX X5 "from 22.5% to 80.0%."
  - Adaptive recovery beats MLLM replanning alone (no number in the abstract).
  - The abstract mentions no time or compute cost accounting.

**Taxonomy of recovery levels (preprint)**
- Liu et al., *LIBERO-RECOVER*, arXiv 2609.05178 (v4 Nov 2026) — **preprint**, **[abstract only]** — [abs](https://arxiv.org/abs/2609.05178):
  - Recovery levels: Action Retry, Action Adaptation, Object State Recovery, Environmental Recovery.
  - Built from real execution failures (failed grasps, collisions, unintended object movements); "1,000+ scenarios."

**Small policy handing off to a large model (preprint)**
- Sun, Li, Tian, *PICA: Make π0.5 Learn to Call Astra*, arXiv 2610.14117 (v2 Dec 2026) — **preprint**, **[abstract only]** — [abs](https://arxiv.org/abs/2610.14117):
  - A lightweight CALL policy reads the VLA's internal features to "detect failure risk." The trigger is a **predicted** failure, not an actual failed grasp.
  - Results: physical SO-101 "70.0% to 93.3%" with "only 13.6% of actions controlled by Astra." LIBERO: "95.5% to 99.0% at 11.46 Hz with 10.99k tokens per episode."
  - The large model's cost is noted ("high inference cost"), but the abstract does not say the call decision optimises latency, network or energy.

**Allocating limited human help across a fleet (peer-reviewed)**
- Hoque et al., *Fleet-DAgger: Interactive Robot Fleet Learning with Scalable Human Supervision*, CoRL 2022 (oral) — peer-reviewed, **[full text read, pp. 3–9]** — [arXiv](https://arxiv.org/abs/2206.14349):
  - Time cost model: "A hard reset R takes t_R timesteps to perform, and all other actions take 1 timestep." t_T is "the minimum time a human supervisor must spend teleoperating a robot."
  - ROHE objective: (M/N) · Σ reward / (1 + Σ‖ω‖²_F), i.e. fleet reward per unit of human time.
  - C.U.R. priority order: constraint violation, then uncertainty, then risk (probability of constraint violation).
  - Simulation: N = 100 robots, M = 10 humans, t_T = 5, t_R = 5, T = 10,000. Physical: 4 ABB YuMi arms, 2 remote humans, t_T = 3, t_R = 5, T = 250 block-pushing steps.
  - Abstract: "up to 8.8x higher ROHE than baselines."
  - Stated limitations: humans "can move to different robots without any switching latency," "hard reset time is constant," and timesteps are "synchronous without network latency."
  - The task is block pushing; this is not grasp-failure recovery.

**Deciding when to query a human, with a workload cost (peer-reviewed)**
- Banerjee et al., *A Human-in-the-Loop Confidence-Aware Failure Recovery Framework for Modular Robot Policies*, HRI 2026 (doi 10.1145/3757279.3788668) — peer-reviewed, **[partial full text read]** (first 100k characters) — [HTML](https://arxiv.org/html/2602.10289v1):
  - After a failure, a module selector picks the likely faulty module, and a querying algorithm decides between asking the human and acting autonomously.
  - The Workload-Aware variant "stops querying when the expected confidence gain … falls below a scaled query cost." The query cost is 0.32 for bite acquisition.
  - User studies: 10 + 10 participants in the lab and 2 at home. Exact success and workload numbers are only in a figure that was not readable.
  - Task: robot-assisted bite acquisition, not bin picking.

**Retry rules costed in robot time, wear and human attention (preprint)**
- Telrandhe & Sharma, arXiv 2611.19979 — **preprint**, **[full text read]** — [HTML](https://arxiv.org/html/2611.19979):
  - Tracked costs: wall-clock time, joint travel (wear), human interventions. **Energy is not tracked.**
  - Retry limit N = 2: 65.6% success, 35.7% of execution time on failed attempts, 0.29 interventions per success, against 0.14 for a feasibility rule. The time-loss difference (36% against 27%) is "not significant."
  - Offline replay: the cost-aware rule "never asked for help" (λ_h 0.05–4).

**Asking a person for specific help (peer-reviewed, 2015)**
- Knepper, Tellex, Li, Roy, Rus, *Recovering from failure by asking for help*, Autonomous Robots 39:347–362, 2015 — peer-reviewed (2015, foundational context), **[partial full text read]** (abstract and introduction, pp. 347–348) — [PDF](https://rpal.cs.cornell.edu/docs/KneEtal_AuRo_2015.pdf):
  - The system "automatically detects failures, then generates targeted spoken-language requests for help." This "increases the effectiveness of human interventions compared to static requests for help."
  - Task: IKEA furniture assembly; the introduction names "failing to pick up an object due to perceptual ambiguity or an inaccurate grasp" as a motivating failure.
  - The RSS 2014 predecessor (Tellex et al.) was seen only as a **[search snippet only]**.

**Cloud grasping that gives up below a threshold (pre-2015)**
- Kehoe et al., ICRA 2013 — foundational, pre-2015, **[full text read, pp. 1–6]** — [PDF](https://goldberg.berkeley.edu/pubs/Kehoe_GG_ICRA_2013.pdf):
  - Confidence thresholds c_I, c_T, c_G for recognition, pose and grasp: below threshold "we stop and report that the object cannot be identified" (the same for pose and grasp).
  - Future work: "the robot may take appropriate action such as moving its camera."
  - Published figures: recognition recall 0.79 (random training set) and 0.84 (A+B+C); recognition call ("Recall Time") 0.28–0.30 s.
  - The authors list "Crowdsourcing and call centers: offline and on-demand human guidance for evaluation, learning, and error recovery" among cloud benefits. This is an early cloud grasping system whose failure response is to give up, not retry or escalate.

**Moving the object to restore grasps**
- Berscheid, Meißner, Kröger, *Robot Learning of Shifting Objects for Grasping in Cluttered Environments*, IROS 2019 — peer-reviewed, foundational, **[abstract only]** — [abs](https://arxiv.org/abs/1907.11035):
  - Learns shifts that make "grasp probability increase," giving "the ability to empty bins completely."
  - "274 picks per hour"; trained on about 25,000 grasps and 2,500 shifts.
- Berscheid, Friedrich, Kröger, *Robot Learning of 6 DoF Grasping using Model-based Adaptive Primitives*, ICRA 2021 — peer-reviewed, **[abstract only]** — [abs](https://arxiv.org/abs/2103.12810):
  - "over 92%" success in dense clutter after 27,000 attempts.
  - The system "is able to avoid collisions, enabling grasps that would not be possible without primitive adaption." The abstract does not mention bin walls specifically.

**Keeping a mobile base in reach for a re-attempt**
- Burgess-Limerick, Lehnert, Leitner, Corke, *Enabling Failure Recovery for On-The-Move Mobile Manipulation*, ICRA 2023 workshop on robot execution failures — workshop paper, **[abstract only]** — [abs](https://arxiv.org/abs/2305.08351):
  - Reactive base control keeps the base in range "for as long as recovery requires."
  - No numbers in the abstract.

### Inferences
- A peer-reviewed tiered ladder exists for bin picking (Töper), but its triggers are perception or planning conditions (no reachable grasp, low pose confidence), not costs. It reports a per-level time overhead, not a cost-weighed choice.
- Every explicit cost model found prices **human time or workload** (Fleet-DAgger, Banerjee) or **robot time, wear and human attention** (Telrandhe & Sharma, preprint). Bin-picking papers fold time into picks per hour with a fixed per-pick time (Sanders) or report throughput (Berscheid). None gives an action-specific time, energy or network price for retry against switch, push or escalate.
- Escalation to a larger model is preprint-only (PICA, DiMuRe), and PICA triggers on predicted risk rather than on an observed failure. Together with the lit_table entries (Grasp-HGN, Nishio), the peer-reviewed record still has no escalation triggered by an actual failed grasp.

### Gaps
- **Energy**: no paper found (2015+ or pre-2015) that charges energy to a recovery choice. Two queries were run; the only near-hits are a patent and an ICRA 2025 agriculture paper on expected energy per task cycle without failures, both seen only in snippets and not cited.
- **Network cost** of escalating after an actual failed grasp: none found beyond lit_table items.
- **Push vs. switch vs. escalate vs. give up**: no published comparison of these after the same failure.
- PICA, DiMuRe and LIBERO-RECOVER were read at abstract level only.
- Banerjee's user-study numbers sit in a figure that was not readable.
- Sorokin et al., *People Helping Robots Helping People: Crowdsourcing for Grasping Novel Objects* (IROS 2010, pre-2015) was found by search, but both source pages failed (CMU RI page redirected to the homepage; the UW PDF returned 404). It is therefore not cited as evidence.

---

## Q4. What is clearly unaddressed?

### Takeaway
Five things are missing from the peer-reviewed record found:
- a same-scene measurement of success after a failed grasp against first-attempt success for learned parallel-jaw detectors
- any separation of scene difficulty from the change made by the failed attempt
- backup-on-primary-failure success for grasp detectors, and the size of the shortfall from coincident failures
- the post-failure wall effect
- recovery choices costed in energy or network terms

Each gap rests on peer-reviewed sources plus targeted pre-2015 searches, not on preprints alone.

### Cited Findings
- **Repeated failure is documented; conditional success is not.** Sanders et al. (CASE 2020, [full text read](https://autolab.berkeley.edu/assets/publications/media/CASE20_0288_FI%20(3).pdf)) document repeated identical failures (Markov MSL 20.0 on EGAD in simulation) and fix them with memory or switching. They report SFR, MSL and MPPH, not P(success | prior failure) against first-attempt success.
- **Walls and failed grasps are noted, not measured.** Töper et al. (IROS 2026, [full text read](https://arxiv.org/html/2608.28175)) locate deadlocks near side walls and corners, and note that failed grasps can reposition parts favourably. Neither effect is measured as a post-failure success rate.
- **No overlap analysis.** The grasping benchmarks and ensembles read report per-method success but no per-object failure overlap: Rameshbabu et al., RAM 2025 ([full text read](https://arxiv.org/html/2307.11622v2)); ECNNs ([full text read](https://ar5iv.labs.arxiv.org/html/2105.00329)).
- **Coincident failure is established outside robotics**: Knight & Leveson 1986 ([secondary summary read](https://www.kth.se/social/files/564df871f2765419e306178d/KnightLeveson.pdf)); Eckhardt & Lee 1985 ([abstract only](https://ntrs.nasa.gov/citations/19870030726)).
- **Cost models price human time, not energy or network**: Fleet-DAgger, CoRL 2022 ([full text read](https://arxiv.org/abs/2206.14349)); Banerjee et al., HRI 2026 ([partial full text read](https://arxiv.org/html/2602.10289v1)). Telrandhe & Sharma add robot wall-clock time and joint travel but no energy ([preprint, full text read](https://arxiv.org/html/2611.19979)).
- **Escalation to a larger model is preprint-only.** PICA ([abstract only](https://arxiv.org/abs/2610.14117)) and DiMuRe ([abstract only](https://arxiv.org/abs/2611.04226)) escalate on predicted risk or diagnosis, with no stated network or energy pricing.

### Inferences
- A "post-failure drop" finding has a published mechanism and published remedies (Sanders), and partial support from a preprint (Dr. Grasp-RL, by my derivation). Another preprint shows the drop is not universal (Telrandhe & Sharma). Whether it appears depends on whether failure is state-dependent.
- A "backup helps less than its accuracy suggests" finding in grasping matches a foundational result from software reliability (coincident failure). The grasping-specific measurement was not found in the literature.
- A near-wall concentration of post-failure drops is consistent with Töper's qualitative observation, but no published magnitude was found. `lit_table.md` likewise records "Not found: a published curve of grasp success against distance to a wall."

### Gaps
- Searches did not cover IEEE Xplore, Google Scholar or Semantic Scholar directly; only the web search engine and arXiv/publisher pages were used in this round. A claim of absence is "not found in these searches", not "does not exist".
- Several potentially relevant items were seen only in snippets and not opened, so they are not cited:
  - VGN/GIGA consecutive-failure protocols
  - RecoveryChaining (arXiv 2410.13979)
  - Consensus-driven grasp failure prediction (arXiv 2506.20045)
  - CARIO's "63% of retry sequences" figure (arXiv 2612.10357; the abstract opened does not contain it)
  - Stulp et al. ARPlace (JAIR 2012; the "about 5 s to reposition" figure was not on the abstract page)
  - FetchBench's per-method retry figures (only in Fig. 6)

### Future work ideas
- Report success after a failure next to first-attempt success, with a fresh-first-attempt control on the post-failure state, so that "hard scene" and "changed scene" can be told apart.
- Report a backup's success on the subset where the primary failed, plus a pairwise overlap statistic, alongside stand-alone accuracies.
- Price each recovery action (retry, mask, switch, push, escalate, give up) in published time and energy units, so the choice can be compared on items per shift.

---

## Search log

Tools: **WebSearch** (web search engine; mode as noted), **WebFetch** (page fetch), **Read** (local reading of PDFs that WebFetch saved). No databases (OpenAlex, arXiv API, IEEE Xplore, Scholar, Semantic Scholar) were queried in this round. "Useful" = led to a source actually opened and cited above. Date: 2026-12-24.

### Web searches (exact text)

| # | Tool, mode | Query (exact) | Pre-2015 check? | Useful hits |
|---|---|---|---|---|
| S1 | WebSearch, extended | `grasp success rate second attempt after failed grasp lower than first attempt` | no | 1 (Dr. Grasp-RL) |
| S2 | WebSearch, standard | `diverse grasp planners complementary failures ensemble backup planner success` | no | 2 (ECNNs, FetchBench) |
| S3 | WebSearch, standard | `robot manipulation failure recovery ask for help when to give up cost-aware` | no | 2 (Banerjee HRI 2026; Telrandhe & Sharma) |
| S4 | WebSearch, standard | `clutter removal evaluation "consecutive failures" grasp detection success rate declaration rate` | no | 2 (Chen et al. 2507.11938; DebrisBench) |
| S5 | WebSearch, extended | `same objects fail across grasp detection methods per-object analysis benchmark GR-ConvNet GG-CNN Contact-GraspNet` | no | 0 |
| S6 | WebSearch, standard | `regrasp after failed grasp learned recovery policy bin picking 2024 2025 success rate improvement` | no | 2 (Sanders PDF link; Dr. Grasp-RL) |
| S7 | WebSearch, standard | `Berscheid shifting objects for grasping bin edges corners self-supervised` | no | 2 (Berscheid IROS 2019; Berscheid ICRA 2021) |
| S8 | WebSearch, standard | `ensemble disagreement grasp networks predict grasp failure uncertainty deep ensembles robotic grasping` | no | 1 (Shi et al. ICRA 2021) |
| S9 | WebSearch, standard | `robot recovering from failure by asking for help inverse semantics` | yes | 1 (Knepper et al. 2015; Tellex RSS 2014 snippet only) |
| S10 | WebSearch, standard | `grasp planner comparison which objects fail for multiple planners GraspIt 2010 2012 2014 benchmark` | yes | 1 (Rameshbabu et al. RAM 2025); 0 pre-2015 |
| S11 | WebSearch, standard | `regrasp after failed grasp object displaced new pose grasp adjustment 2009 2012 2013 robot` | yes | 2 (LIBERO-RECOVER; Burgess-Limerick et al.); 0 pre-2015 |
| S12 | WebSearch, standard | `small policy calls large vision-language model only after failure detected manipulation recovery fewer queries` | no | 1 (PICA) |
| S13 | WebSearch, standard | `cloud-based robot grasping Google object recognition engine Kehoe 2013 failure human` | yes | 1 (Kehoe et al. ICRA 2013) |
| S14 | WebSearch, standard | `Knight Leveson experimental evaluation assumption of independence multiversion programming pdf` | yes (foundational) | 1 |
| S15 | WebSearch, standard | `Eckhardt Lee 1985 theoretical basis analysis multiversion software coincident errors` | yes (foundational) | 1 |
| S16 | WebSearch, standard | `energy cost of failed grasp attempts mobile manipulator battery retry decision` | no | 0 (CARIO and Stulp figures not verifiable on opened pages) |
| S17 | WebSearch, standard | `crowdsourcing remote human help robot grasping novel objects Sorokin 2010` | yes | 0 (source pages failed to open) |
| S18 | WebSearch, standard | `energy-aware task planning manipulation failure retry expected energy cost robot 2008 2012 2014` | yes | 0 |

Totals: 18 web searches, 7 of them pre-2015 or foundational checks.

### Pages opened (WebFetch / Read)

| Source | URL | Result |
|---|---|---|
| Telrandhe & Sharma (abs, then HTML) | arxiv.org/abs/2611.19979; arxiv.org/html/2611.19979 | full text read |
| DiMuRe | arxiv.org/abs/2611.04226 | abstract only |
| Dr. Grasp-RL | arxiv.org/pdf/2611.29610 (failed: >10 MB); arxiv.org/html/2611.29610 | full text read (HTML) |
| Sanders et al. CASE 2020 | autolab.berkeley.edu/…/CASE20_0288_FI (3).pdf | WebFetch returned binary; PDF read locally with Read, pp. 1–8: full text read |
| Fleet-DAgger | arxiv.org/abs/2206.14349; arxiv.org/pdf/2206.14349 | abstract, then PDF pp. 3–9 read locally |
| Töper et al. | arxiv.org/html/2608.28175 | full text read |
| Chen et al. | arxiv.org/html/2507.11938 | first 100k of 118k characters |
| Banerjee et al. HRI 2026 | arxiv.org/html/2602.10289v1 | first 100k of 138k characters |
| FetchBench | arxiv.org/abs/2406.11793; arxiv.org/html/2406.11793v2 | abstract, then §6.2, §7 and App. D |
| LIBERO-RECOVER | arxiv.org/abs/2609.05178 | abstract only |
| Rameshbabu et al. | arxiv.org/abs/2307.11622; arxiv.org/html/2307.11622v2 | full text read |
| Burgess-Limerick et al. | arxiv.org/abs/2305.08351 | abstract only |
| ECNNs | ar5iv.labs.arxiv.org/html/2105.00329 | full text read |
| PICA | arxiv.org/abs/2610.14117 | abstract only |
| Kehoe et al. 2013 | goldberg.berkeley.edu/pubs/Kehoe_GG_ICRA_2013.pdf | PDF read locally, pp. 1–6 |
| Knight & Leveson | kth.se/…/KnightLeveson.pdf | read locally; it is the abstract plus a course critique (secondary) |
| Eckhardt & Lee | ntrs.nasa.gov/citations/19870030726 | abstract record |
| Shi et al. | arxiv.org/abs/2011.07748 | abstract only |
| Berscheid et al. IROS 2019 | arxiv.org/abs/1907.11035 | abstract only |
| DebrisBench | arxiv.org/abs/2612.16100 | abstract only; the "85% → 62%" figure from a search snippet was **not** found on the page and is not used |
| CARIO | arxiv.org/abs/2612.10357 | abstract has no retry figure; not cited |
| Stulp et al. | arxiv.org/abs/1401.4599 | abstract has no retry-cost figure; not cited |
| Sorokin et al. | ri.cmu.edu/?p=10559 (homepage returned); personalrobotics.cs.washington.edu/…/sorokin2010people.pdf (404) | not cited |
| Knepper et al. 2015 | rpal.cs.cornell.edu/docs/KneEtal_AuRo_2015.pdf | PDF pp. 1–2 read locally |
| Mahler et al., Dex-Net 4.0 (Science Robotics 2019) | science.org/doi/10.1126/scirobotics.aau4984 | HTTP 403; its figures (95% / 63% reliability) are cited only as stated inside Sanders et al. |
| Feldman et al. | arxiv.org/abs/2111.01510 | abstract only; nothing on walls; not cited |
| Berscheid et al. ICRA 2021 | arxiv.org/abs/2103.12810 | abstract only |
