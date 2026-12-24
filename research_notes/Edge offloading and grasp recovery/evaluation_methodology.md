# Evaluation methodology for simulated robot grasping and manipulation experiments (state as of 2026-12-24)

Scope: what published work says about pre-registration, statistical practice, benchmarking protocols, reporting and sim-to-real transfer for grasping, written so that a simulation-only thesis can cite it both to justify and to critique its methods. The thesis methods in question are: a pre-registered pilot with a frozen analysis and post hoc work labelled as such; fork-restored post-failure states in PyBullet; a two-stage bootstrap over objects, then scenes; Holm corrections; TOST equivalence margins; items per shift from a renewal-reward shift model with battery and time limits; EGAD and YCB objects; and simulated depth noise.

**Access labels used on every citation:**
- **[F]** full text read. Where the fetch tool covered only part of a long page, the note says so.
- **[A]** abstract or landing page only.
- **[S]** search-engine snippet only.
- **[M]** metadata page only.

"Preprint" means arXiv with no published version found; "foundational" means before 2021. These notes do not repeat the offloading and retry literature already in `docs/phase2/lit_table.md` and `docs/phase2/search_log.md`. Where those files hold a paper, it is referred to, not re-cited.

**Reading method:** PDFs that the fetch tool could not parse were saved by the tool and converted locally with `pdftotext` so the text could be read. No research code was downloaded or run.

**Excluded:** speed, latency and energy figures from this project's own runs.

---

## 1. What has been published on pre-registration, reproducibility and statistical rigour in robotics experiments (and specifically grasping), 2015 onward?

### Takeaway
Robotics has had a reproducibility discussion since at least 2015, carried mostly by editorials, benchmark protocols and best-practice papers. Rigorous statistics has only recently arrived in robot-learning evaluation, through sequential tests, interval estimates and blinded A/B evaluation. Pre-registration is recommended and practised in HRI user studies, but I found no pre-registered *grasping* study. The one manipulation-benchmark paper found with hypotheses fixed in advance, frozen analysis code and Holm corrections is a Nov 2026 preprint.

### Cited findings

**Field-level reproducibility efforts**
- **IEEE RAM 2015 special issue.** Bonsignorio and del Pobil were guest editors of "Toward Replicable and Measurable Robotics Research", *IEEE RAM* 22(3):32–35, Sept 2015. It is an editorial, not a research paper. A search summary says the issue argued that failure to replicate results hampers progress and that a new type of robotics paper is needed. Foundational. — [UC3M repository record](https://researchportal.uc3m.es/display/act445832) [M; content S]
- **R-articles in IEEE RAM.** The magazine began accepting reproducible "R-articles" in 2017. A 2019 *Nature Machine Intelligence* editorial reportedly said that two years on, "the first R-article has yet to be published". — [Nature MI editorial, doi:10.1038/s42256-019-0066-8](https://www.nature.com/articles/s42256-019-0066-8) [S: the page returned HTTP 503 twice; known only from a search snippet; foundational]

**Grasping reporting checklist (Mahler et al., *IEEE T-ASE* 15(4):1440–1442, 2018).** Foundational. — [Mahler et al. 2018, NSF PAR copy](https://par.nsf.gov/servlets/purl/10104229) [F]
- It has 20 authors from grasping labs, industry and NIST. They say comparison is hard because of "variations in assumptions and experimental protocols, e.g., sensors, lighting, robot arms, grippers, and objects".
- They recommend reporting results "with the number of trials and the experimental conditions … including tolerances and standard errors where applicable".
- They also ask for:
  - training and test procedures kept separate
  - the subprocedure for sampling initial object configurations
  - the success criterion in detail
  - an image of every object, plus a CAD model or purchase information
  - objects from published sets such as YCB, with a reason whenever objects are dropped or added
  - planner confidence values and precision–recall metrics
  - sensor noise levels and lighting
- No statistical test is prescribed.

**Best-practice paper for robot-learning evaluation (Kress-Gazit et al., arXiv:2409.09491, 2024).** **Preprint**: no published version was found (search query 6). — [Kress-Gazit et al. 2024](https://arxiv.org/html/2409.09491v1) [F (HTML, via the fetch tool)]
- It warns that "Providing a point estimate for success and performance metrics can be misleading".
- It recommends reporting "the number of evaluations performed across each condition and not just percentages".
- Rollouts should be interleaved "in a way that is blind to the evaluator", with all policies run "within one session".
- Initial conditions should be matched, for example with image overlays.
- Success criteria should be defined ahead of time by the behaviour designer, not the evaluator.
- Failure modes should be reported with categories, frequencies and visuals.
- Statistics are frequentist interval estimates or a Bayesian posterior under a uniform prior on a Bernoulli success rate. Its worked examples use 18–20 runs per policy.
- It states that "all the best practices discussed are applicable to evaluation in simulation".
- It does **not** discuss pre-registration, multiple-comparison correction or power analysis.

**Sequential testing for policy comparison: STEP (Snyder et al., RSS 2025, Paper 077).** Peer-reviewed. — [RSS 2025 proceedings page](https://www.roboticsproceedings.org/rss21/p077.html) [A]; [arXiv v4 HTML](https://arxiv.org/html/2503.10966v4) [F: first 100k of 137k characters]
- **Trial counts in practice:** "only a small number of trials (e.g., 10–60) […] can be performed per evaluation setting".
- **Optional stopping:** adding trials to a batch test "risks inducing inadvertent p-hacking", and running a batch test (Barnard's) repeatedly in sequence violates Type-I error control.
- **Multiple tasks:** they use a Bonferroni correction (per-task α = 0.01, total 0.03).
- **Independence assumption:** "the foundational assumption is that evaluation data are i.i.d. as all the statistical assurances are built on top of it".
- **Sample size:**
  - For p̂ in [0.25, 0.75] and N ≥ 36, a 95% CI is "approximately p̂ ± 1/√N".
  - One comparison would need Nmax = 500, "an order of magnitude larger than the current norms".
- **Savings:** up to 32% fewer trials than state-of-the-art sequential baselines.
- **Not discussed:** pre-registration.

**Pre-registration in HRI (Leichtmann, Nitsch and Mara, "Crisis Ahead?", *Frontiers in Robotics and AI* 9:838116, 2022).** Peer-reviewed. — [PMC8961736](https://pmc.ncbi.nlm.nih.gov/articles/PMC8961736/) [F: first 100k of 157k characters]
- They recommend:
  - pre-registration of studies that test a priori hypotheses ("Preregistration limits a researcher's degree of freedom")
  - a priori power analyses, with expected effect sizes reported
  - control of multiple comparisons
  - effect sizes with confidence intervals
  - open data and code
- Median sample sizes in the HRI literature they review are 29, 37, 22 and 21.
- "there have not been many preregistrations of HRI studies in total", although the number has been increasing.
- This covers human-participant studies, not robot-performance trials.

**Statistics for few-run evaluation in deep RL (Agarwal et al., NeurIPS 2021, Outstanding Paper).** — [arXiv:2108.13264](https://arxiv.org/abs/2108.13264) [A]
- Point estimates from a small number of runs per task can reverse conclusions.
- They recommend interval estimates of aggregate performance, performance profiles and the interquartile mean.
- The methods are in the open-source *rliable* library.

**Pre-registration in machine learning.** A peer-reviewed workshop venue exists: the NeurIPS 2020 Workshop on Pre-registration in Machine Learning, PMLR vol. 148, published 8 July 2021. Judging by titles, none of its papers is about robotics. — [PMLR v148](https://proceedings.mlr.press/v148/) [M]

**Closest precedent in manipulation evaluation: CALVIN-MAX (Pakdamansavoji, arXiv:2611.31868, Nov 2026).** **Preprint.** — [CALVIN-MAX HTML](https://arxiv.org/html/2611.31868) [F: first 100k of 169k characters]
- **Pre-registration:** hypotheses were "fixed in advance on the Lite set and the analysis code was frozen before the held-out runs".
- **Multiple testing:** "Tests on single policies are Holm-corrected for the ten comparisons".
- **Clustered intervals:** "95% bootstrap intervals that resample whole chains", because cases on one chain share a base rollout.
- **Power:** the per-policy test has a power of "about 0.25 to detect a 5-point effect in one policy".
- **Null control:** "of 293 null runs, 283 reproduce Base bit for bit".
- **Restore fidelity:** "restoring a saved state drifts by up to 1 cm", so every arm "replays its actions from the initial reset in a fresh simulator process".

**Searches that found no robot pre-registration.** A search for pre-registered robot manipulation studies or registered reports in robotics journals (query 23, no date filter) found only pre-registered *human* grasping studies (psychophysics). — [search results, query 23] [S]

### Inferences
- The thesis's pre-registration is **ahead of grasping practice**, not a field norm. It can be justified by:
  - the HRI reform literature (Leichtmann 2022)
  - STEP's demonstration that adding trials after looking at a batch result is p-hacking
  - the general ML pre-registration venue (PMLR 148)
- CALVIN-MAX is the closest methodological twin: frozen analysis, Holm correction, cluster bootstrap, restore-fidelity checks. It is a preprint, so it can illustrate current practice but not carry a claim alone.
- Mahler 2018 and Kress-Gazit 2024 justify reporting per-condition trial counts, success criteria and failure taxonomies. The thesis's labelling of post hoc work answers a weakness that none of these sources addresses explicitly.
- STEP's i.i.d. assumption is the point of contact with the thesis's clustered bootstrap. Repeated trials on the same object and scene, and on forked post-failure states, are not i.i.d., so plain binomial or Barnard intervals of the kind STEP and Kress-Gazit use would be too narrow (see Q4).

### Gaps
- I found no paper that measures how often grasping or manipulation papers report trial counts, CIs or tests. The physical AI survey (arXiv:2610.21171) and the dexterous manipulation review (arXiv:2610.33486), which reportedly discuss this, were seen only in search snippets and not opened, so they are not used.
- I could not open the 2015 RAM editorial text, the 2017 R-article call or the 2019 *Nature MI* editorial (HTTP 503). Their content here rests on snippets.
- Gunes et al., "Reproducibility in HRI" (*Current Robotics Reports*, 2022), was seen in results but not opened.
- IEEE Xplore and Google Scholar were not searched directly.

---

## 2. What do grasping benchmarks and protocols recommend for trial counts, object splits and reporting?

### Takeaway
Grasping protocols fix *what* to test: object sets, poses, success criteria and the per-object trial structure. They recommend reporting counts (s/a), per-object results and failure reasons. None prescribes a statistical test, a confidence-interval method, a correction for multiple comparisons or a power target.

The offline Cornell and Jacquard metrics are widely criticised:
- sparse labels make the 25% IoU / 30° criterion produce false positives and negatives
- Jacquard's simulated trials depend on a closed-source server
- offline scores do not predict real-world success

EGAD supplies a difficulty × complexity grid that supports per-object (cluster-level) analysis.

### Cited findings

**YCB object set and protocols (Calli et al.).** arXiv:1502.03143; the magazine version is *IEEE RAM* 22(3):36–52, 2015, cited that way in the BURG paper. 2015, so before 2021 and treated as foundational. — [Calli et al. arXiv:1502.03143](https://arxiv.org/pdf/1502.03143) [F, keyword-searched full text]
- It provides a protocol template: setup, procedure, scoring, "To Submit".
- Scoring advice: "it is usually a good practice to avoid binary (success/fail) measures; if possible, the scoring should include the intermediate steps of the task".
- It asks users to submit "the reasons of the failed attempts".
- The models carry physical properties such as mass, so they can be used in simulation.
- The word "statistic" does not appear in the text: there is no statistical-analysis guidance.
- Example protocols use small fixed repetitions, for example 10 perturbation positions per level for peg insertion, and 8 of 10 pitcher–mug configurations succeeded.

**Grasp-planner benchmarking protocol (Bekiroglu et al., *IEEE RA-L* 5(2):315–322, 2020).** doi:10.1109/LRA.2019.2956411. Foundational. — [Bekiroglu et al. 2020 PDF](https://hangkaiyu.github.io/pdfs/bekiroglu2019a.pdf) [F, keyword-searched]
- **Poses:** six object placements (P1–P6) around a circle, each "repeated N times, leading to 6∗N cases", or 12∗N for objects that can be mirrored. Their own tests used **N = 3**, and clutter clearance was repeated three times.
- **Reporting:** results are given as **s/a** (successes over attempts) per object, with a "final success rate (normalized average)".
- **Failure categories:**
  - F1: the object is knocked off while reaching
  - F2: the object slips or rolls away during the grasp or lift
  - F3: the rotational test fails
  - F4: the shaking test fails
- **Aim:** to minimise the influence of vision and pose estimation on the comparison.
- **Statistics:** none prescribed.

**GRASPA 1.0 (Bottarel et al., *IEEE RA-L* 5(2):836–843, 2020).** A benchmark whose metrics account for the limits of the test platform, demonstrated on iCub. Foundational. — [arXiv:2002.05017](https://arxiv.org/abs/2002.05017) [A]
- A search summary and the BURG paper add that it uses printable layout templates, a reachability and camera-calibration protocol, a grasp-quality score and an execution stability score. — [BURG paper](https://arxiv.org/pdf/2205.14099) [F, for the templates]; the rest [S]

**EGAD (Morrison, Corke and Leitner, *IEEE RA-L*, accepted April 2020).** Foundational. — [EGAD arXiv:2003.01314v3](https://arxiv.org/pdf/2003.01314) [F]
- **Dataset size:** 2,331 objects fill 93% of a 25 × 25 grid of shape complexity × grasp difficulty, at most 4 objects per cell.
- **Comparison with YCB and Dex-Net 2.0:**

  | Object set | Grid cells covered | Diversity |
  |---|---|---|
  | EGAD | 93% | 0.07–0.27, mean 0.19 |
  | YCB | 3% | not compared in these notes |
  | Dex-Net 2.0 | 37% | lower than EGAD on average |

- **Grasp difficulty:** the 75th-percentile robust Ferrari–Canny quality of sampled antipodal grasps (Dex-Net planner; Table II, 100 sampled grasps per object).
- **Shape complexity:** the entropy of the histogram of vertex angular deficits.
- **Evaluation set:** 49 objects on a 7 × 7 grid. "A0 being the simplest and easiest object, and G6 being the most complex and difficult". Fig. 1: complexity runs left to right, difficulty bottom to top. The results report the "A row" as the easiest and the "G row" as the most difficult, so **the letter is grasp difficulty and the number is shape complexity**.
- **Scaling:** objects are scaled so that the minimum bounding-box dimension is at most 80% of the gripper width, and a re-scaling script is released "to allow fair results comparisons".
- **Template protocol:**
  - 20 grasp attempts on each of the 49 objects (980 in all)
  - success means lifting and holding the object 40 cm above the table
  - after a success the object is dropped to re-randomise its pose
- **Results:** GG-CNN reached 58% overall, falling from 69% on row A to 40% on row G. There were per-object outliers (C1 and D1 much worse than their neighbours; E5, F4, F5 and G3 better).
- **Critiques of other practice:**
  - most of 22 surveyed papers evaluated on "irreproducible 'household' objects" (Table I)
  - the Cornell IoU metric (IoU > 25% and within 30°) "is susceptible to a large number of false-positive and false-negative detections due to the sparse labelling of the dataset, and low requirements for considering a match"
  - Jacquard's simulated grasp trials rely on "a closed-source evaluation server"
  - "offline performance on either dataset may not be representative of real-world performance"

**Jacquard (Depierre, Dellandréa and Chen, IROS 2018).** Synthetic RGB-D images from ShapeNet subsets, with successful grasp positions labelled from grasp attempts in a simulated environment, and a web interface for evaluating predictions. Foundational. — [arXiv:1803.11469](https://arxiv.org/abs/1803.11469) [A]

**Saturation of the Cornell metric (GR-ConvNet, Kumra, Joshi and Sahin, IROS 2020).** Foundational. — [arXiv:1909.04810](https://arxiv.org/abs/1909.04810) [A for venue]; full text read from a local copy of arXiv v4 [F]

| Evaluation | Result |
|---|---|
| Cornell, image-wise split | 97.7% |
| Cornell, object-wise split | 96.6% |
| Jacquard | 94.6% |
| Real robot, household objects | 95.4% grasp success |
| Real robot, adversarial objects | 93% grasp success |

The object-wise split is the one that controls leakage of the same object between training and test.

**Multi-lab grasping benchmark (Rameshbabu et al., *IEEE RAM* 2025).** doi:10.1109/MRA.2025.3603931. — [arXiv:2307.11622](https://arxiv.org/abs/2307.11622) [A]
- 5,040 experiments with two machine-learning and two analytic grasp algorithms.
- Conditions varied lighting, background, **camera noise level** and gripper.
- Experiments were run "in simulation and on real robots", with discrepancies reported. Some were repeated in two labs to check repeatability.
- The duplicate arXiv:2503.11163 was withdrawn by its author and is not used.

**Clutter-removal protocol (VGN, Breyer et al., CoRL 2020).** Foundational. — [VGN arXiv:2101.01132](https://arxiv.org/pdf/2101.01132) [F]
- A round ends when (a) no objects remain, (b) the planner finds no grasp, or (c) "two consecutive failed grasp attempts have occurred".
- Metrics are success rate and percent cleared, averaged over 200 rounds (5 objects) or 100 rounds (10 objects) in simulation.
- In simulation a grasp is drawn at random from those above a quality threshold, "to avoid repeatedly executing a bad grasp in case of a false positive".

**Typical trial counts:**
- 10–60 per evaluation setting in robot learning — [STEP](https://arxiv.org/html/2503.10966v4) [F]
- 18–20 per policy in the worked examples — [Kress-Gazit et al.](https://arxiv.org/html/2409.09491v1) [F]

**A pick-rate metric: mean picks per hour (MPPH).** — [Mahler et al. 2018](https://par.nsf.gov/servlets/purl/10104229) [F]
- Formalised as E(ρ) = ν·q, where ν = 1/(t_s + t_c + t_r) is the attempt rate (sensing, computation and motion times) and q is the success rate ("grasp reliability").
- Human warehouse workers manage 400–600 MPPH.
- Quoting Correll et al. (T-ASE 2018), the best robot in the first Amazon Picking Challenge achieved "approx 30 [picks] per hour with [an 84% success rate]".

### Inferences
- **Trial structure:** the thesis's EGAD grid and YCB subsets match the benchmark norm of a fixed object set with per-object repeated attempts (EGAD 20 per object; Bekiroglu 6–12 poses × N). Reporting per-object s/a tables and a difficulty-by-complexity breakdown follows EGAD's template directly.
- **Object scaling:** EGAD's 80%-of-gripper-width rule is a protocol requirement. If the thesis scales objects differently, it should say so, because EGAD shows graspability depends non-linearly on size relative to the gripper.
- **Items per shift:** the metric generalises MPPH (ν·q). Mahler's formula uses mean rate times mean reliability and does not model retries that depend on earlier failures. The thesis's renewal-reward model with failure-dependent cycle times and battery or time stopping is an extension of it. The independence assumption that Rodriguez et al. (IROS 2011) state explicitly, already in `lit_table.md`, is the precedent to critique.
- **Statistics:** none of the protocols tells the thesis how to compute uncertainty, so the bootstrap, Holm and TOST choices have to be justified from the statistics literature (Q4), not the benchmark literature.

### Gaps
- Benchmark recommendations on statistical analysis: none found. Neither the YCB, Bekiroglu, EGAD nor Mahler texts prescribe a test or CI method.
- The GRASPA full text and its trial counts were not read (abstract only).
- I did not read the GraspNet-1Billion (CVPR 2020) critique of the rectangle metric directly. It was seen only in a search snippet ("the error tolerance is set rather high since the groundtruth annotations are not exhaustive"), so it is not used as evidence.
- The Rameshbabu sim-versus-real discrepancy numbers were not read (abstract only).

---

## 3. What is known about sim-to-real gaps for grasping in PyBullet or similar engines (contact models, friction, depth noise), and which papers report sim versus real success for the same grasp detector?

### Takeaway
PyBullet models arm kinematics and control well but contact interactions poorly. Measured per-grasp agreement between PyBullet and a real Panda was only about 58–68% in the one direct comparison found, a workshop paper, and fell when objects were close together.

The best-documented sim-and-real pairing for one detector in PyBullet is VGN. Its main real failure mode, slipping on cylinders, was traced to the simulator's friction and contact model. Its simulated and real protocols and objects differ, so the success rates cannot be compared directly.

Ranking-level agreement between simulation and reality can be high when the sim is matched to reality (SIMPLER, Habitat after tuning). Absolute success rates shift with friction and mass.

The standard synthetic depth-noise precedent is Dex-Net 2.0's multiplicative Gamma plus Gaussian-process model. Real camera noise also contains structural distortions that such models may not capture.

### Cited findings

**PyBullet against motion capture (Collins, Howard and Leitner).** arXiv:1811.01484, submitted to ICRA 2019; I opened only the arXiv version. Foundational. — [Collins et al. arXiv:1811.01484](https://arxiv.org/pdf/1811.01484) [F]
- **Setup:** a Kinova arm with motion-capture ground truth, compared with V-Rep (Bullet 2.78, Bullet 2.83, ODE, Newton, Vortex), PyBullet and MuJoCo on three scenes, the last of which pushes a cube.
- **Main finding:** "simulators are able to model the control and kinematics of manipulators accurately, but the dynamic interactions of a simulation remain unsolved".
- **Cube scene:**
  - "Pybullet does not interact with the cube at all, with the gripper moving over the cube."
  - Bullet 2.83 and MuJoCo rotated the cube 90°, whereas the real cube barely rotated.
- **Accumulated error:** PyBullet ±45.5 m against ±131 m for V-Rep's Bullet. The authors partly attribute this to different default settings, such as the timestep.

**Per-grasp agreement between PyBullet and a real robot (BURG-Toolkit, Rudorfer et al.).** Presented at the ICRA 2022 workshop "Releasing Robots into the Wild". A workshop paper on arXiv, not a journal or main-conference paper. — [BURG-Toolkit arXiv:2205.14099](https://arxiv.org/pdf/2205.14099) [F]
- **Simulator settings:**
  - PyBullet with a Franka Panda gripper
  - a grasp that collides at the grasp pose counts as a failure
  - otherwise the fingers close and the gripper lifts 30 cm, and the grasp succeeds if both fingers still touch the object
  - default friction coefficient 0.24, used unless the object library gives one
  - "All objects are modeled with uniform density"
- **Design:** two scenes of the same six YCB objects, one spread apart and one with objects almost touching. 1,000 grasps were sampled per object per scene, and 10 per object were chosen, balanced between simulated successes and failures, giving 60 real grasps per scene. The simulator was scored as a binary classifier of the real outcome.
- **Results:**

  | Scene | Precision | Recall |
  |---|---|---|
  | Objects wide apart | 70.00% | 67.74% |
  | Objects close together | 43.48% | 45.45% |

- **Error types:**
  - the simulation reports success but the real arm cannot find a trajectory
  - the real gripper pushes objects aside and succeeds where the simulator detects a collision
- **Authors' conclusion:** "a large sim-to-real gap for robot grasping, particularly in scenes where objects are closer to each other".
- Their motivation notes that grasp simulations typically assume "uniform density and identical friction properties", and that "the effects of these choices on real-world grasp trials are rarely investigated".

**One grasp network in PyBullet and on a real robot (VGN, Breyer et al., CoRL 2020).** Foundational. — [VGN arXiv:2101.01132](https://arxiv.org/pdf/2101.01132) [F]
- **Simulation:** PyBullet with synthetic depth from the bundled renderer; no depth-noise model is described in the text. 343 meshes were split into 303 training and 40 test objects.
- **Simulated results at threshold 0.90 (success % / cleared %):**

  | Scene | VGN | GPD baseline |
  |---|---|---|
  | 5 blocks | 87.6 / 90.1 | not quoted |
  | Pile of 5 | 62.3 / 46.4 | 59.9 / 26.1 |
  | Packed, 5 | 87.6 / 80.4 | not quoted |
  | Pile of 10 | 59.3 / 34.6 | not quoted |

- **Real robot:** 10 rounds, each with 6 of 12 household objects poured from a shaken box. The highest-ranked grasp was executed, not a random one above threshold. 55 of 68 attempts succeeded, giving 80% success and 92% cleared.
- **Failure mode:** "almost all failures (9/13)" were on a lint roller or hand gel. The authors explain: "Since the contact and friction models of the physics simulator used do not reflect the real world perfectly, configurations like the ones just described often result in a success in simulation".

**Depth-noise model in synthetic data (Dex-Net 2.0, Mahler et al., RSS 2017).** Foundational. — [Dex-Net 2.0 arXiv:1703.09312](https://arxiv.org/pdf/1703.09312) [F, keyword-searched]; [abstract page](https://arxiv.org/abs/1703.09312) [A]
- The observation model is y = α·ŷ + ε:
  - α is multiplicative Gamma noise (shape 1000.0, scale 0.001)
  - ε is Gaussian-process noise (σ = 0.005, kernel bandwidth √2 px)
- Grasps were sampled with a fixed friction coefficient μ = 0.6.
- Physical results: over 1,000 trials on an ABB YuMi, with 93% success on eight known adversarial objects and 99% precision on 40 novel household objects.

**Structural camera noise (R2SGrasp, Cai et al., arXiv:2410.06521, 2024).** **Preprint.** It argues that real depth noise includes "positional drift and structural distortion" that hurts detectors trained in simulation. Its remedy adapts real inputs toward simulation at inference time. — [arXiv:2410.06521](https://arxiv.org/abs/2410.06521) [A]

**Ranking agreement between simulation and reality (SIMPLER, Li et al., 8th CoRL 2024).** PMLR vol. 270, pp. 3705–3728, with 2025 given as the PMLR publication year. — [PMLR page](https://proceedings.mlr.press/v270/li25c.html) [A]; [arXiv HTML](https://arxiv.org/html/2405.05941v1) [F: first 100k of 138k characters]
- More than 1,500 paired simulated and real evaluations.
- Agreement is measured with Pearson r and Mean Maximum Rank Violation (MMRV, lower is better).
- **Google Robot, average over three tasks:**

  | Evaluation | Pearson r | MMRV |
  |---|---|---|
  | SIMPLER "Visual Matching" | 0.924 | 0.056 |
  | SIMPLER "Variant Aggregation" | 0.778 | 0.143 |
  | Validation MSE | 0.308 | 0.375 |

- **Physics parameters:** varying can mass, gripper friction and cabinet joint friction kept rankings reliable but moved success rates by up to 15%.
- **Real trial counts:** 75 for "pick coke can" and 60 for "move near".
- **Uncertainty:** none of the text read reports CIs on the correlations.
- **Scope:** generalist visuomotor policies, not depth-based grasp detectors.

**Ranking agreement in navigation (Kadian et al., "Sim2Real Predictivity", *IEEE RA-L* 2020).** 9 navigation models were run both in Habitat and on a LoCoBot. Foundational. — [arXiv:1912.06321](https://arxiv.org/abs/1912.06321) [A]
- The sim-versus-real correlation coefficient (SRCC) for success was 0.18 at first.
- Agents had been exploiting the simulator's collision dynamics, sliding along walls.
- Tuning the simulation parameters raised the SRCC to 0.844.

**Contact models (Le Lidec et al., "Contact Models in Robotics: a Comparative Analysis", *IEEE T-RO* 40:3716–3733, 2024).** It reviews how simulators implement the Signorini condition, Coulomb friction and maximum dissipation. It concludes that some approximations common in robotics "can significantly widen the sim-to-real gap". — [arXiv:2304.06372](https://arxiv.org/abs/2304.06372) [A; journal citation S]

**Do grasp-quality metrics predict real outcomes?**
- **Weisz and Allen, ICRA 2012.** Foundational. — [Weisz & Allen 2012 PDF](https://www.cs.columbia.edu/~allen/PAPERS/weisz_icra12.pdf) [F]
  - The epsilon metric is unstable under pose error.
  - On 10 objects, grasps ranked by probability of force closure under pose noise succeeded in 85 of 93 physical trials (91%), against 63 of 93 (67%) for grasps ranked by epsilon quality.
- **Rubert, Kappler, Bohg and Morales, *Robotics and Autonomous Systems*, 2019.** doi:10.1016/j.robot.2019.103274. Foundational. — [Zenodo record](https://zenodo.org/records/10581116) [A]
  - Seven common quality metrics were computed for simulated grasp candidates, which were then replayed on two real robots.
  - Classifiers using the metrics reach "up to 85%" accuracy on real outcomes.

### Inferences
- **Scope of claims:**
  - Absolute success rates from PyBullet should be framed as properties of the simulator, as BURG's 58–68% per-grasp agreement and VGN's friction note show.
  - Comparisons between methods run on the *same* simulated states can still be informative. SIMPLER and Kadian suggest rankings can transfer when the sim is calibrated, but neither tested PyBullet grasp detectors.
  - The safest claim is "relative differences under the stated contact and noise model".
- **Agreement figures:** BURG's per-grasp agreement is my own calculation from its confusion matrices: (20 + 21)/60 = 68% for objects wide apart and (25 + 10)/60 = 58% for objects close together. BURG chose a balanced sample of grasps, so these are not detector success rates.
- **Bin walls and clutter:** BURG's finding that agreement falls when objects are close together, through collisions and pushing contact, is directly relevant if the thesis's post-failure states involve objects pushed against walls or neighbours.
- **VGN's choice of grasp:** VGN draws a random grasp above threshold to avoid "repeatedly executing a bad grasp". This is a published acknowledgement of the repeat-failure problem, and a protocol difference between its simulated and real runs.
- **Depth noise:** Dex-Net 2.0's Gamma + GP model is the citable precedent for simulated depth noise. Its parameters are a design choice, not a validated match to any particular sensor. R2SGrasp (preprint) and Rameshbabu (abstract) both treat camera noise as a source of sim-to-real error.

### Gaps
- **No same-object, same-detector comparison:** I found no peer-reviewed paper that runs the same grasp detector on the same objects (EGAD or YCB) in PyBullet and on a real robot and reports both success rates with uncertainty. BURG is a workshop paper with two scenes and 120 real grasps. VGN uses different objects and protocols in sim and real.
- **Post-failure states:** I found no sim-versus-real study of *post-failure* states, that is, whether a state reached after a failed grasp in PyBullet resembles the real post-failure state.
- **Not read in full:** the GIGA paper (RSS 2021; the PDF exceeded the fetch size limit) and Erez et al., ICRA 2015 (Bullet, MuJoCo, ODE and others compared; the URL redirected).
- **Not opened:** Collins et al., *IEEE Access* 2021 (simulator review; the page rendered empty). None of these is used as evidence.
- **Contact models:** whether Le Lidec et al. include PyBullet among the engines analysed is not stated in the abstract I read.

---

## 4. What evidence supports clustered resampling or mixed models over objects/scenes in robot evaluation?

### Takeaway
The direct statistical evidence comes from outside robotics. In nested data, tests that ignore the hierarchy inflate false-positive rates far above the nominal α; the hierarchical bootstrap and mixed models keep them near nominal. Evidence from AI-agent evaluation says the cluster bootstrap is better than item-level methods but can be unstable, and hierarchical Bayesian GLMs are more stable.

In robotics:
- standard tests for comparing robot policies assume i.i.d. trials (STEP)
- benchmark protocols report per-object counts but no clustered analysis
- a 2026 manipulation-benchmark preprint (CALVIN-MAX) resamples whole chains

I found no grasping paper that fits a mixed model with object as a random effect, or a bootstrap over objects then scenes.

### Cited findings

**Hierarchical bootstrap in neuroscience (Saravanan, Berman and Sober, *Neurons, Behavior, Data analysis and Theory* 3(5), 2020).** Peer-reviewed, foundational. — [PMC7906290](https://pmc.ncbi.nlm.nih.gov/articles/PMC7906290/) [F: first 100k of 120k characters]
- **Method:** resample the top-level units (subjects) with replacement, then the lower-level units within each sampled unit, about 10⁴ times.
- **False positives with no true group difference:**
  - A conventional test on the pooled lower-level data reached false-positive rates from about 46% up to nearly 96% as the number of lower-level units per subject grew.
  - Summarised (subject-level), hierarchical-bootstrap and linear mixed-model (LMM) analyses stayed near 5%.
- **Caveats:**
  - The bootstrap is **conservative** on independent data: false-positive rate 0.66% against a nominal 5%, with error bars about 1.4 times larger.
  - With one top-level unit it "cannot provide accurate estimates" and inherits the inflated rate.
  - LMMs failed to converge for very small numbers of groups.
- **Recommendation:** resample the highest level first. "in order to truly make sure all points are independent, one must summarize at the highest level".

**Uncertainty in agent benchmarks (Luettgau et al., ICML 2026 workshop "Statistical Frameworks for Uncertainty in Agentic Systems", poster).** Peer-reviewed workshop. — [ICML 2026 virtual page](https://icml.cc/virtual/2026/74534) [A]
- Compares naive CIs, the item-level bootstrap, the cluster bootstrap and hierarchical Bayesian GLMs.
- Methods that ignore hierarchy give biased estimates and "spurious claims" that one model beats another.
- Cluster-bootstrap point estimates "shift substantially across data regimes".
- Hierarchical Bayesian GLMs are about 4 times less sensitive to the data regime. The HiBayES package is released.

**Cluster bootstrap in a manipulation benchmark (CALVIN-MAX, arXiv:2611.31868).** **Preprint.** It uses "95% bootstrap intervals that resample whole chains" because cases on a chain share one base rollout, and pools over policies "weight[ing] each policy equally". — [CALVIN-MAX HTML](https://arxiv.org/html/2611.31868) [F, partial]

**Robot policy comparison assumes i.i.d. trials (STEP, RSS 2025).** "the foundational assumption is that evaluation data are i.i.d."; the hardware tests use "five ID initial conditions repeated 10 times". The analysis read does not examine how much clustering by initial condition matters. — [STEP arXiv v4](https://arxiv.org/html/2503.10966v4) [F, partial]

**Best-practice paper uses no clustered methods (Kress-Gazit et al. 2024, preprint).** Its statistics are binomial or Bernoulli at the trial level, although its own design nests repeated runs within initial conditions (for example, 10 initial conditions × 2). — [Kress-Gazit et al.](https://arxiv.org/html/2409.09491v1) [F]

**The object as the unit of analysis.** EGAD's per-object success grid shows large differences between neighbouring objects, for example C1 and D1 much worse than their neighbours. Object-level variation is therefore substantial, and trials within one object are correlated. — [EGAD](https://arxiv.org/pdf/2003.01314) [F]

**Few-run evaluation in RL (Agarwal et al., NeurIPS 2021).** Recommends interval estimates for aggregate scores computed over tasks with few runs. The abstract read does not specify the resampling scheme, so I do not claim stratified bootstrapping from it. — [arXiv:2108.13264](https://arxiv.org/abs/2108.13264) [A]

**Searches for mixed models in grasping.** A search for GLMMs with object as a random effect (query 14) found only human-subject robotics studies, with participant as the random effect: teleoperation, prosthetics and surgical grasping. — [search results, query 14] [S; those papers were not opened and are not cited individually]

**Equivalence tests (relevant to the TOST design).**
- **Lakens 2017 (*Social Psychological and Personality Science* 8(4):355–362).** Foundational. — [PMC5502906](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906/) [F]
  - Equivalence bounds should be **prespecified**, ideally from the smallest effect size of interest.
  - Use raw-unit bounds when standard deviations vary between studies.
  - Use **90%** CIs for TOST at α = 0.05.
  - Report the bounds alongside any equivalence claim.
  - Equivalence tests need slightly larger samples than ordinary tests. With very small samples "the confidence interval may always be wider than the bounds, so the test cannot be informative".
- **A robotics use of TOST (Real2Render2Real, Yu et al., arXiv:2505.09601).** **Preprint**; no venue on the arXiv page. — [R2R2R HTML](https://arxiv.org/html/2505.09601) [F]
  - Margin ±5 percentage points of success rate, called "a practically insignificant difference".
  - 15 trials per task per policy; 1,050 physical evaluations in all.
  - **No individual task met equivalence.** The overall lower p was 0.4271 and the upper p 0.0497.
  - The appendix concludes "similar but not provably equivalent", while the main text says the differences "fall within a ±5% margin", an overstatement.

### Inferences
- **Justifying the two-stage bootstrap:** the thesis's resampling of objects, then scenes within objects, is the hierarchical bootstrap of Saravanan et al. applied to grasp trials. The citable justification is the false-positive inflation in their nested simulations, together with the robotics-specific observation that standard comparisons assume i.i.d. trials (STEP) and that outcomes vary strongly by object (EGAD).
- **Critiques to state:**
  1. The bootstrap is conservative when lower levels are close to independent, so intervals may be too wide and TOST equivalence may then be harder to establish. This works against claims of equivalence, not in their favour.
  2. With a small number of top-level objects (for example a YCB subset), percentile intervals are coarse and may under-cover. Saravanan's warning about a single top-level unit is the extreme case.
  3. Luettgau et al. report that cluster-bootstrap estimates are unstable across data regimes. A hierarchical GLM (object and scene random effects) is the published alternative, and could serve as a robustness check if the thesis's frozen analysis allows it, labelled post hoc.
- **Fork-restored post-failure states:** trials forked from the same post-failure state share that state. CALVIN-MAX resamples at the level of the shared base rollout for exactly this reason. The analogous unit in the thesis is the failure state, or the scene within an object.
- **Margins and power:** R2R2R shows that a ±5 pp TOST margin with about 15 trials per cell is underpowered. Lakens's guidance supports the thesis's practice of setting margins in advance in raw units (pp or items per shift) from a practical threshold. Large simulated trial counts are what make such margins attainable; clustered intervals reduce the effective sample size.
- **Holm against Bonferroni:** Holm (CALVIN-MAX) is uniformly at least as powerful as Bonferroni (STEP) under the same family-wise control. This is a standard property, but no source opened here states it, so it should be cited to a statistics text.

### Gaps
- I found no robotics or grasping paper that compares clustered and naive intervals on real grasp data, or that reports intraclass correlation by object or scene.
- The classic statistics references were not opened (Field and Welsh 2007 on bootstrapping clustered data; Cameron, Gelbach and Miller 2008 on the wild cluster bootstrap with few clusters, whose NBER page returned 403; Holm 1979). They are not cited as evidence here; the thesis should cite them from the original journals.
- The full Luettgau et al. paper, with its coverage numbers, was not read (abstract only).

---

## 5. What is clearly unaddressed?

### Takeaway
Each of the thesis's methods has published support in some neighbouring area, but in grasping I found no published precedent for:
- a pre-registered evaluation
- object- then scene-clustered resampling
- TOST margins for grasp detectors
- fork-restored post-failure states checked for restore fidelity
- a picks-per-shift metric under battery and time limits
- a sim-versus-real check of any of these on the same objects

The closest analogues are 2026 preprints or pre-2021 foundational papers. These are statements about what my searches found, not proof that nothing exists.

### Cited findings

**Pre-registration in grasping: none found.**
- Pre-registration is recommended for HRI user studies — [Leichtmann et al. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8961736/) [F]
- It has a peer-reviewed ML workshop venue — [PMLR v148](https://proceedings.mlr.press/v148/) [M]
- It appears in a Nov 2026 manipulation-benchmark preprint — [CALVIN-MAX](https://arxiv.org/html/2611.31868) [F, partial]
- Searches without a date filter (queries 3 and 23) found no pre-registered robot grasping study. The 2015–2019 reproducibility initiatives (RAM special issue, R-articles) concern replicability, not pre-registration — [UC3M record](https://researchportal.uc3m.es/display/act445832) [M]

**Statistics in grasping protocols: none prescribed.** YCB, Bekiroglu et al., EGAD and Mahler et al. specify objects, poses, trial counts and reporting but no test or CI method.
- [Calli et al.](https://arxiv.org/pdf/1502.03143) [F]
- [Bekiroglu et al.](https://hangkaiyu.github.io/pdfs/bekiroglu2019a.pdf) [F]
- [EGAD](https://arxiv.org/pdf/2003.01314) [F]
- [Mahler et al. 2018](https://par.nsf.gov/servlets/purl/10104229) [F]

A search aimed at older grasping statistics (query 19) returned only post-2015 papers using Wilson intervals; query 26 (ANOVA, 2009–2013) found none either. — [S]

**Equivalence testing in grasping: none found.** The only robotics TOST found is R2R2R, a preprint on policy success rates, which did not reach equivalence. — [R2R2R](https://arxiv.org/html/2505.09601) [F]. Query 27, aimed at older simulation-validation work, found a 2007 NIST simulation-validation paper without TOST, seen only in the snippet. — [S]

**Fork-restored states.**
- **Restoring states for exploration (Go-Explore, Ecoffet et al., *Nature* 590:580–586, 2021).** It returns to remembered states before exploring and includes a robotic pick-and-place task. — [arXiv:2004.12919](https://arxiv.org/abs/2004.12919) [A]. That the return can be done by restoring saved simulator state is from the search snippet. — [S]
- **2026 preprints that restore failure states:**
  - LIBERO-RECOVER: more than 1,000 recovery scenarios built from real execution failures of models — [arXiv:2609.05178](https://arxiv.org/abs/2609.05178) [A]
  - ActiveMoMa: retries "from saved simulator states" — [arXiv:2612.03729](https://arxiv.org/abs/2612.03729) [A]
- **Restore fidelity:** CALVIN-MAX reports drift of up to 1 cm when restoring a saved state, and avoids restores by replaying from the initial reset — [CALVIN-MAX](https://arxiv.org/html/2611.31868) [F, partial]. The ActiveMoMa abstract does not say whether restored states were checked against the originals. — [A]
- **PyBullet grasping:** none of these is a peer-reviewed PyBullet grasp-detector study.

**Pick-rate metrics.**
- MPPH = ν·q is the published industrial metric — [Mahler et al. 2018](https://par.nsf.gov/servlets/purl/10104229) [F]
- Rodriguez et al. (IROS 2011, foundational) and Sanders et al. (CASE 2020) model time to success and sequential failures. Both are already in `lit_table.md`, with full text read there.
- A search for renewal-reward models of picking throughput (query 20, no date filter) found nothing beyond these and patents. — [S]
- I found no published model that includes both battery and shift-time limits.

**Sim-versus-real for post-failure states: none found.**
- BURG measures per-grasp agreement only in fresh scenes — [BURG](https://arxiv.org/pdf/2205.14099) [F]
- VGN measures only aggregate clutter-removal success — [VGN](https://arxiv.org/pdf/2101.01132) [F]
- The pre-2015 check (query 25) found only work on whether analytic quality metrics predict real success. — [Weisz & Allen 2012](https://www.cs.columbia.edu/~allen/PAPERS/weisz_icra12.pdf) [F]

**Simulated depth noise against real sensors for EGAD-like printed objects: none found.** Dex-Net 2.0's noise parameters are stated, not validated against a sensor — [Dex-Net 2.0](https://arxiv.org/pdf/1703.09312) [F]. The multi-lab benchmark varied camera noise in simulation and on real robots, but I read only its abstract — [Rameshbabu et al.](https://arxiv.org/abs/2307.11622) [A].

### Inferences
- **Novel in method:** the thesis can fairly describe its evaluation as unusually rigorous for grasping (pre-registration, a clustered bootstrap, Holm, TOST). It should not imply that these are established norms in grasping.
- **What to critique openly:**
  1. Results are simulation-only, and per-grasp PyBullet–real agreement in the one direct test was 58–68%. This is a workshop paper with two scenes.
  2. PyBullet contact and friction modelling is the documented weak point, and it matters most for post-failure states where objects touch walls or neighbours (BURG, VGN, Collins).
  3. Restore fidelity of forked states must be demonstrated, not assumed. The thesis should report its own determinism or null-control checks, as CALVIN-MAX does.
  4. Items per shift inherits MPPH's dependence on assumed time costs. Because those costs are modelled, not measured, conclusions about items per shift depend on the modelling assumptions.
- **Strong but still preprint-only:** where the gap claim relies on 2026 preprints (CALVIN-MAX, LIBERO-RECOVER, ActiveMoMa), it should rest equally on the peer-reviewed absence of statistics in the grasping protocols (Mahler, YCB, Bekiroglu, EGAD). No gap should rest on a preprint alone.

### Gaps
- **Coverage of the pre-2015 check:** it was limited to four web queries aimed at older work (19, 25, 26, 27), plus queries without a date filter. Google Scholar and IEEE Xplore were not searched directly, and nothing was searched before 2005 specifically.
- **Not opened:** the OSF Registries and the registered-report lists of robotics journals.
- **Possibly missed:** RL-for-manipulation papers that used state restoration in PyBullet for evaluation and are not indexed under "recovery".

### Future work ideas
(Listed only as ideas, per the owner's rule; not proposals for this thesis.)
- A same-object, same-detector PyBullet-versus-real check on a few EGAD objects, including post-failure states.
- A hierarchical GLM, with object and scene random effects, as a sensitivity analysis alongside the two-stage bootstrap.

---

## Search log

**Tools:**
- **WebSearch:** web search engine; mode "standard" unless marked "extended".
- **WebFetch:** page lookups, listed separately below.
- **`pdftotext`:** local text extraction from PDFs that WebFetch had saved; used to read only, no code was run.
- **Not used:** Google Scholar, IEEE Xplore and OpenAlex were not queried directly in this round.

Useful hits are records that were opened and used, or that pointed to a source that was opened. Snippet-only hits that were not used are not counted.

| # | Tool | Exact query | Useful hits |
|---|---|---|---|
| 1 | WebSearch | `robot learning empirical science best practices policy evaluation statistical` | 1 (Kress-Gazit 2024) |
| 2 | WebSearch | `reproducibility robotics research IEEE Robotics Automation Magazine replicable experiments` | 1 (Nature MI 2019 editorial, snippet only; page 503) |
| 3 | WebSearch | `preregistration robotics experiments confirmatory exploratory` | 0 robotics-specific |
| 4 | WebSearch | `GRASPA benchmarking protocol grasp planning RA-L` | 2 (GRASPA; Bekiroglu 2020) |
| 5 | WebSearch | `SIMPLER evaluating real-world robot manipulation policies in simulation correlation` | 1 (SIMPLER) |
| 6 | WebSearch | `"Robot Learning as an Empirical Science" Kress-Gazit published journal` | 0 (no published version found) |
| 7 | WebSearch | `Cornell grasp dataset rectangle metric limitations Jacquard simulated grasp trial evaluation critique` | 2 (Jacquard; Rameshbabu 2025 via 2503.11163 → 2307.11622) |
| 8 | WebSearch | `EGAD evolved grasping analysis dataset Morrison RA-L 2020 diversity complexity` | 1 (EGAD) |
| 9 | WebSearch (extended) | `sim-to-real grasp success simulation versus real robot same grasp network PyBullet comparison` | 3 (BURG-Toolkit; Collins 2019; R2SGrasp) |
| 10 | WebSearch | `hierarchical bootstrap clustered trials robot evaluation objects scenes confidence intervals` | 1 (Luettgau ICML 2026 workshop) |
| 11 | WebSearch | `human-robot interaction replicability crisis preregistration Frontiers Robotics AI 2022` | 1 (Leichtmann 2022) |
| 12 | WebSearch | `policy comparison near-optimal stopping robot evaluation STEP sequential test success rates` | 1 (STEP, RSS 2025) |
| 13 | WebSearch | `equivalence testing TOST robotics experiment non-inferiority robot` | 1 (Real2Render2Real) |
| 14 | WebSearch | `generalized linear mixed model grasp success random effect object robot experiments` | 0 (participant-level random effects only) |
| 15 | WebSearch | `Kappler leveraging big data grasp planning physics metric real robot comparison ICRA 2015` | 0 used directly (led to query 25) |
| 16 | WebSearch | `Saravanan Berman Sober hierarchical bootstrap multi-level data neuroscience` | 1 (Saravanan 2020) |
| 17 | WebSearch | `"First return, then explore" Nature 2021 restore simulator state` | 1 (Go-Explore) |
| 18 | WebSearch | `Mahler guest editorial open discussion of robot grasping benchmarks protocols and metrics T-ASE` | 1 (Mahler 2018) |
| 19 | WebSearch | `statistical analysis robot grasping experiments number of trials per object confidence interval 2008 2012` (pre-2015 check) | 0 pre-2015 hits |
| 20 | WebSearch | `renewal reward process robot picking throughput expected time per successful pick model` | 0 new (Sanders 2020 already logged) |
| 21 | WebSearch | `restore saved simulator state evaluate recovery after grasp failure counterfactual evaluation manipulation` | 3 (CALVIN-MAX; LIBERO-RECOVER; ActiveMoMa) |
| 22 | WebSearch | `Bonsignorio del Pobil "Toward replicable and measurable robotics research" IEEE Robotics Automation Magazine 2015` | 1 (metadata record) |
| 23 | WebSearch | `preregistered robot manipulation study OSF registered report robotics journal grasping` | 0 robot studies |
| 24 | WebSearch | `Contact models in robotics: a comparative analysis Le Lidec T-RO 2024` | 1 (Le Lidec 2024) |
| 25 | WebSearch | `grasp quality metrics predict real grasp success physical experiments epsilon metric relevance 2012 2017` (pre-2015 check) | 2 (Weisz & Allen 2012; Rubert 2019) |
| 26 | WebSearch | `repeated measures ANOVA grasp success objects robot hand experiment 2009 2013` (pre-2015 check) | 0 |
| 27 | WebSearch | `two one-sided tests equivalence simulation validation robot model 2010` (pre-2015 check) | 0 robotics (R2R2R again) |

### Lookups (WebFetch; not searches)

**Statistics, reproducibility and pre-registration**
- arXiv 2409.09491v1 HTML
- RSS 2025 p077 page
- arXiv 2503.10966v4 HTML
- PMC8961736 (redirected from ncbi.nlm.nih.gov)
- nature.com s42256-019-0066-8, two attempts, HTTP 503
- researchportal.uc3m.es act445832
- proceedings.mlr.press/v148
- arXiv 2108.13264 abstract
- PMC7906290
- icml.cc/virtual/2026/74534
- PMC5502906 (journals.sagepub.com returned 403)
- arXiv 2505.09601 (PDF too large) → HTML
- NBER t0344, 403, not used

**Benchmarks and protocols**
- arXiv 2003.01314 abstract and PDF
- hangkaiyu.github.io bekiroglu2019a.pdf
- arXiv 2002.05017 abstract
- arXiv 1502.03143 PDF
- par.nsf.gov 10104229 PDF
- arXiv 2503.11163 abstract (withdrawn)
- arXiv 2307.11622 abstract
- arXiv 1803.11469 abstract
- arXiv 1909.04810 abstract

**Sim-to-real and physics**
- arXiv 2205.14099 abstract and PDF
- arXiv 2405.05941v1 HTML
- PMLR v270 li25c
- arXiv 2101.01132 abstract and PDF
- arXiv 2104.01542 PDF, too large, not read
- arXiv 1811.01484 abstract and PDF
- arXiv 2410.06521 abstract
- arXiv 1912.06321 abstract
- ieeexplore 9386154, empty page, not used
- homes.cs.washington.edu ErezICRA15.pdf, redirected, not used
- arXiv 1703.09312 abstract and PDF
- arXiv 2304.06372 abstract
- zenodo 10581116
- cs.columbia.edu weisz_icra12.pdf

**Restored states and recovery**
- arXiv 2004.12919 abstract
- arXiv 2611.31868 abstract and HTML
- arXiv 2612.08042 abstract (not used)
- arXiv 2609.05178 abstract
- arXiv 2612.03729 abstract

**Local file read:** the GR-ConvNet text (arXiv 1909.04810v4) already in the session scratchpad.

**Totals:** 27 web searches (1 extended), 4 of them aimed at pre-2015 work; about 45 page lookups.
