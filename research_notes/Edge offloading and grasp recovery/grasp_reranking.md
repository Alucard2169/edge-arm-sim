# Learned re-ranking and scoring of candidate grasps (state as of 24 Dec 2026)

Scope: learned re-rankers and evaluators that choose among a grasp detector's or sampler's own candidates, how much they gain over the base's top-ranked grasp, their data and compute needs, held-out-object protocols, and how "room for improvement" (oracle / best-of-N) has been measured, including luck effects. Thesis context: a picker that chooses among 10 well-separated candidates from GR-ConvNet's quality map is tested against GR-ConvNet's top-ranked grasp on 100 first-attempt scenes, with fresh repeated runs.

Access labels used on every citation:
- **full text read**: the paper itself was opened (arXiv/ar5iv HTML or PDF). Pages were read through a fetch tool that answers specific questions against the page, so details I did not ask about may be missed. Partial reads are stated.
- **abstract only**, **search snippet only**, **metadata only** (Crossref record; the publisher page itself was not readable).

Status labels: **peer-reviewed**, **preprint** (arXiv, no published version found), and **foundational** (before 2021). Existing project files `docs/phase2/lit_table.md` and `docs/phase2/search_log.md` were read first. Neither covers grasp re-ranking; the only overlap is ECNNs (an ensemble of GQ-CNN 4.0, GG-CNN and a variant, +6% on Cornell), already logged in `lit_table.md` and not re-read here.

---

## Q1. Which works re-rank or evaluate candidate grasps from a base detector or sampler, and what gains over the base's top choice do they report?

### Takeaway
How much a learned evaluator or re-ranker gains over the base's own top choice depends mainly on how good the base's ranking already is:
- **Weak base or no scorer:** large gains. GraRe on GraspNet-Baseline raises top-1 frame success from 38.3% to 58.0%. Get a Grip goes from 43% to 81% on hardware. Aktas et al. go from 57.1% to 75.5% on hardware.
- **Strong base:** small gains. GraRe on RNGNet gains +1.9 AP. Aktas et al.'s stronger generator goes from 81.6% to 87.8%, on n = 49.

No peer-reviewed paper was found that re-ranks the top peaks of a planar quality-map detector (GR-ConvNet or GG-CNN) with a learned local-depth-crop scorer and reports the gain over its top peak. The closest is GraRe, a 6-DoF preprint from 2026.

### Cited Findings

**Re-rankers of a frozen detector's candidates**
- **GraRe: method.** Re-ranks the candidates of five frozen 6-DoF detectors without changing the poses. Inputs to the score:
  - a 14-D candidate vector (rotation, translation, width, detector confidence);
  - scene points in the gripper frame, split into radial shells at 0/5/15/25/40 mm;
  - object points from a MobileSAM mask, encoded by a frozen Point-MAE with an adapter.

  The final score blends z-scored detector confidence and predicted quality with λ = 1.0 (GN), 0.8 (SBG, EG, HGGD) and 0.5 (RNGNet). — [Yuan et al., *GraRe*, arXiv:2608.00946v3, Oct 2026](https://arxiv.org/html/2608.00946v3). Preprint, full text read (about the first 75% of the HTML).
- **GraRe: AP on GraspNet-1Billion, RealSense, base → re-ranked:**

  | Detector | Base AP | GraRe AP | Gain |
  |---|---|---|---|
  | GraspNet-Baseline (GN) | 35.86 | 49.42 | +13.56 |
  | SBG | 47.66 | 52.75 | +5.09 |
  | EconomicGrasp (EG) | 52.03 | 56.14 | +4.11 |
  | HGGD | 46.49 | 49.53 | +3.04 |
  | RNGNet | 58.10 | 59.98 | +1.88 |

  Kinect: GN 30.60 → 38.80; EG 45.26 → 49.75; HGGD 42.13 → 44.94; RNGNet 53.05 → 54.26. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **GraRe: top-1 frame success (FS@1, whether the single top-ranked grasp succeeds).** GN goes from 38.32% to 57.96% (RealSense) and from 36.56% to 49.73% (Kinect). EG gains 5.17 and 5.71 points. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **GraRe: real robot.** Ten cluttered scenes, up to 30 attempts per trial, outcomes checked from recordings:

  | Detector | Grasp success, base → GraRe | Scenes cleared | Max consecutive failures |
  |---|---|---|---|
  | GN | 73.4% → 88.9% | 1 → 10 | 4 → 2 |
  | SBG | 70.4% → 87.2% | 3 → 9 | 6 → 2 |
  | EG | 68.2% → 91.0% | 7 → 10 | 4 → 2 |

  Of 37 candidates promoted from rank ≥ 10 into the top three, 35 succeeded. No confidence intervals are given for the robot results. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **GraRe: published latency.** Detector inference takes 2.03–2.33 s; GraRe adds 0.50–0.84 s on an RTX 2060. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **GraRe: v1 transitions.** On degraded RealSense EG scenes, re-ranking turned failures into successes in 14.12% of cases and successes into failures in 26.90%, so re-ranking also loses grasps. — [GraRe v1, via search engine](https://arxiv.org/html/2608.00946v1) (search snippet only; not checked in v3)

**Generator (sampler) plus learned evaluator pipelines**
- **Aktas et al. (generative–evaluative dexterous grasping): simulation, top-ranked grasp.**
  - Generator GM1 alone: 69.53% (1,539 test scenes). With learned evaluator re-ranking: 87.85–89.54%.
  - Generator GM2 alone: 79.05% (988 scenes). With re-ranking: 89.78–90.49%.
  - The authors say re-ranking removes "more than half the residual grasp failures". The failure rate falls from 30.47% (V1) to 12.15% (V3).

  — [Aktas, Zhao, Kopicki, Leonardis, Wyatt, *Int. J. Humanoid Robotics* 19, 2022, doi:10.1142/S0219843622500116; text of arXiv:1908.04293](https://ar5iv.labs.arxiv.org/html/1908.04293). Peer-reviewed, full text read.
- **Aktas et al.: real robot**, 49 object–pose pairs per variant, 40 novel objects:
  - GM1 alone 57.1% (28/49) → GM1 + evaluator EM2 75.5% (37/49);
  - GM2 alone 81.6% (40/49) → GM2 + evaluator EM3 87.8% (43/49).

  As read, the paper reports p < 0.01 (McNemar) for V11 against V2 and V1. — [Aktas et al. 2022](https://ar5iv.labs.arxiv.org/html/1908.04293) (peer-reviewed, full text read)
- **Get a Grip: hardware**, multi-finger hand, 100 trials per method (20 objects × 5 grasps):

  | Method | Success |
  |---|---|
  | Diffusion sampler, no evaluator | 43/100 |
  | Diffusion + BPS evaluator | 81/100 |
  | Diffusion + NeRF evaluator | 76/100 |
  | Fixed sampler + BPS evaluator | 80/100 |
  | FRoGGeR | 51/100 |

  On hard objects, success is 20% without an evaluator and 62–65% with one. In simulation, methods with learned evaluators "outperform the methods that do not by a large margin" (violin plots; no numbers in the text). — [Lum et al., *Get a Grip*, CoRL 2024, PMLR 270:5405–5433](https://proceedings.mlr.press/v270/lum25b.html); [text](https://arxiv.org/html/2410.23701). Peer-reviewed, full text read (about 90%).
- **6-DoF GraspNet: method.** A VAE sampler, a PointNet++ evaluator, then gradient-based refinement using the evaluator. — [Mousavian, Eppner, Fox, ICCV 2019, pp. 2901–2910, doi:10.1109/ICCV.2019.00299](https://arxiv.org/pdf/1905.10520). Foundational, full text read (pp. 4–9).
- **6-DoF GraspNet: simulation ablations** on 10 held-out objects (success–coverage AUC):
  - refinement: AUC 0.04 with 0 refinement iterations, 0.11 after 10;
  - sampler: VAE + evaluator 0.18 against a geometric sampler + evaluator 0.07.

  — [6-DoF GraspNet](https://arxiv.org/pdf/1905.10520) (foundational, full text read pp. 4–9)
- **6-DoF GraspNet: real robot.** 88% against 47% for GPD (51 trials per method, 17 objects × 3 poses). There is no "sampler without evaluator" row on the robot. — [6-DoF GraspNet](https://arxiv.org/pdf/1905.10520) (foundational, full text read pp. 4–9)
- **Murali et al. (learned CollisionNet in clutter).** CollisionNet ranks and filters 6-DoF GraspNet's object-centric grasps.
  - Real robot, 51 picks, 9 scenes, 23 unknown objects; a pick counts as a success if it succeeds within two attempts:

    | Setting | Success |
    |---|---|
    | Object instance only | 60.7% (31/51) |
    | 6-DoF GraspNet + instance segmentation | 62.7% (32/51) |
    | Object instance + CollisionNet | 80.3% (41/51) |

  - Simulation: AUC 0.22 against 0.02 for an instance-agnostic single-stage model.
  - CollisionNet is 89.7% accurate on cases where voxel-based checking fails.

  — [Murali, Mousavian, Eppner, Paxton, Fox, ICRA 2020, pp. 6232–6238, doi:10.1109/ICRA40945.2020.9197318](https://arxiv.org/html/1912.03628v2). Foundational, full text read.
- **GraspGen.**
  - A discriminator trained on the generator's own samples ("on-generator") beats one trained offline; the offline one has 6.5% lower AUC.
  - No comparison of the generator alone against discriminator re-ranking is reported.
  - Real robot: 81.3% against AnyGrasp 63.7% and M2T2 52.6%. Trial counts are not stated.

  — [GraspGen, arXiv:2507.13097, 2025](https://arxiv.org/html/2507.13097). Preprint, full text read (partly).
- **FPTE ("First Plan Then Evaluate").** A learned evaluator scores grasps after multi-target motion planning.
  - Real robot, 55 attempts on 11 novel objects: 80% against 22% for a generate–evaluate–plan baseline.
  - The baseline found no trajectory in 23/55 attempts; among the attempts it executed, it succeeded 38% of the time.

  — [Matak, Shanthi, Van Wyk, Hermans, arXiv:2509.07162v2](https://arxiv.org/html/2509.07162). Preprint, full text read (partly).

**Planar, preference and cascade selectors**
- **Fleytoux et al. (LGPS).** A Gaussian-process classifier on a learned grasp latent space picks the preferred grasp among a grasp generator's proposals.
  - It needs "typically 1 to 4" labels per object.
  - 80 labels are enough to choose correctly for 80% of grasps on Cornell (885 scenes, 244 objects).
  - It outperforms GR-ConvNet and GG-CNN, "especially with few labels".
  - The target is expert preference (physics or task constraints), not plain success. The abstract gives no number against the generator's top choice.

  — [Fleytoux, Ma, Ivaldi, Mouret, ICRA 2022, pp. 6337–6343, doi:10.1109/ICRA46639.2022.9811760](https://arxiv.org/abs/2203.00384). Peer-reviewed, abstract only.
- **Lenz, Lee, Saxena (two-network cascade).** A smaller, faster network prunes candidates; a larger network re-evaluates only the top detections. No numbers in the abstract. — [Lenz, Lee, Saxena, RSS 2013; accepted to the IJRR Special Issue on Robot Vision (2014), per arXiv:1301.3592](https://arxiv.org/abs/1301.3592). Foundational (pre-2015), abstract only.
- **Jiang, Moseson, Saxena.** A "two step process": a first step prunes the grasp-rectangle search space with fast features before the expensive inference. — [Jiang, Moseson, Saxena, ICRA 2011, IEEE Xplore 5980145](https://ieeexplore.ieee.org/document/5980145). Foundational, search snippet only.
- **Contact-GraspNet.**
  - An end-to-end network trained on 17 million simulated grasps.
  - Over 90% success on unseen objects in structured clutter; failure rate halved against a recent state-of-the-art method.
  - The abstract mentions no separate evaluator stage.

  — [Sundermeyer, Mousavian, Triebel, Fox, ICRA 2021, arXiv:2103.14127](https://arxiv.org/abs/2103.14127). Peer-reviewed, abstract only.

### Inferences
- **The weaker the base ranker, the larger the gain.** GraRe gains +13.56 AP on GN but +1.88 on RNGNet. Aktas gains +18.4 points with the weaker generator (real robot) and +6.1 with the stronger one. GR-ConvNet's quality map is itself trained to score grasps, so a re-ranker on top of it is closer to the "strong base" case. A ≥ 10-point gain over its top peak would sit at the high end of what has been reported for bases that already rank well.
- **Large headline gains often compare against a base with no scorer.** Get a Grip's 43% is a diffusion sampler with no evaluator, not a trained detector's top choice. Murali's gain comes mostly from scene collision reasoning, and FPTE's from reachability. Neither is a pure quality re-ranking of the same candidates.
- **Real-robot sample sizes are small** (49–100 trials per arm; GraRe 10 scenes), and only Aktas reports a significance test.
  - On the real robot, 40/49 against 43/49 cannot reach p < 0.01 under McNemar's test: at most 3 discordant pairs gives an exact two-sided p ≥ 0.25 (my calculation).
  - So the p < 0.01 statement probably refers to the simulation comparison (988 scenes). I did not verify the exact sentence.
- **Re-ranking moves grasps both ways.** The GraRe v1 snippet (successes turned into failures as well as the reverse) means net gain is the balance of wins and losses, not only wins.

### Gaps
- **Planar detector re-ranked by a learned crop scorer:** not found. Searches: S1, S5, S7, S10; pre-2015 check S14. Cascaded pruning and re-ranking is old (Jiang 2011; Lenz 2013/2014), but those re-rank candidates from their own first stage.
- **GQ-CNN used as a re-scorer of another detector's candidates:** not found.
- **Not opened, so not used:** GPD (ten Pas et al., IJRR 2017), PointNetGPD, Dex-Net 4.0, Dex-Net 1.0, Oberlin et al. ISRR 2015.

---

## Q2. How much data and compute do small grasp scorers need; any CPU-only or few-thousand-sample results?

### Takeaway
Published grasp evaluators are trained on 10^5–10^7+ simulated labels with GPUs:
- GQ-CNN: 6.7M samples, 18M parameters, about 48 h on a GTX 1080;
- 6-DoF GraspNet: 7.07M simulated grasps;
- Aktas et al.: 2.4M;
- Get a Grip: 3.5M;
- FPTE: 28.9M;
- GraspGen: 53.1M.

The smallest-data results found:
- Dex-Net-Small (670k samples): 8 points lower than full data on both known and novel objects;
- GQ-CNN trained on 400 physical outcomes: 80%;
- an equivariant planar grasp learner: about 600 real attempts in 1.5 h, but trained with a GPU;
- a GP preference selector: 1–4 labels per object (abstract only).

No published CPU-only training run of a grasp-quality scorer was found.

### Cited Findings
- **GQ-CNN (Dex-Net 2.0).**
  - Input: a 32×32 depth crop centred on the grasp and aligned with its axis, plus gripper depth. About 18M parameters.
  - Data and compute: 6.7M synthetic datapoints (about 21.2% positive), trained about 48 h on a GTX 1080.
  - At planning time it scores about 1,000 sampled antipodal candidates and executes the best one that is reachable and collision-free. Planning takes about 0.8 s, or about 2.5 s with CEM.

  — [Mahler et al., *Dex-Net 2.0*, RSS 2017, arXiv:1703.09312](https://ar5iv.labs.arxiv.org/html/1703.09312). Foundational, full text read.
- **Dex-Net 2.0: data-size effects.**
  - Dex-Net-Small (150 models, 670k datapoints): 85% on known objects against 93% for full data; 72% against 80% on novel objects.
  - Training on only 400 physical grasp outcomes (GQ-Adv-Phys) reached 80%, which the authors attribute to the small dataset.
  - There is no controlled CEM-against-plain-ranking ablation.

  — [Dex-Net 2.0](https://ar5iv.labs.arxiv.org/html/1703.09312) (foundational, full text read)
- **Zhu et al. (SE(2)-equivariant planar grasp learner).**
  - About 600 physical grasp attempts and about 1.5 h of robot time; 1,500 attempts in simulation.
  - Hardware: an Intel i7-7800X CPU **and** a GTX 1080 GPU. Training time is 1.11 s per grasp against 1.55 s for FC-GQ-CNN.
  - Physical evaluation, 100 grasps × 4 runs on novel objects:

    | Test set | Equivariant | 8×RAD FC-GQ-CNN |
    |---|---|---|
    | Easy (15 objects) | 95.0 ± 1.47% | 82.8 ± 1.65% |
    | Hard (20 objects) | 87.0 ± 1.87% | 74.3 ± 3.04% |

  - Simulation: 93.9 ± 0.4% after 1,500 grasps.
  - Zhu et al. cite earlier physical datasets of 50k attempts over 700 h and 580k over 800 h.
  - Parameter counts are not reported.

  — [Zhu, Wang, Biza, Su, Walters, Platt, RSS 2022 (journal version *Autonomous Robots* 2023)](https://ar5iv.labs.arxiv.org/html/2202.09468). Peer-reviewed, full text read.
- **6-DoF GraspNet: training data and compute.**
  - 10,816,720 candidates sampled; 7,074,038 simulated in FleX; 2,104,894 successful (19.4%); 206 ShapeNet objects.
  - Hard negatives: positives perturbed by ±0.6 rad and ±3 cm. Batches are 30% positive, 30% negative and 40% hard negative.
  - Titan XP: the VAE + evaluator forward pass takes 0.04 s, and each refinement iteration 0.3 s, for 200 grasps.

  — [6-DoF GraspNet](https://arxiv.org/pdf/1905.10520) (foundational, full text read pp. 4–9)
- **Aktas et al.: data and models.** 1.28M + 1.136M simulated grasps on 294 objects. The evaluators are ImageNet-initialised VGG-16 or ResNet-50 networks. Training hardware and time are not reported. — [Aktas et al. 2022](https://ar5iv.labs.arxiv.org/html/1908.04293) (peer-reviewed, full text read)
- **Get a Grip: data and scaling.**
  - 3,531,098 grasps on 4,305 meshes; data generation took about 4 days on 4 A100 GPUs.
  - A dataset-size ablation (1%, 5%, 25%, 50%, 100%) shows a "strong correlation" between data size and planner performance, but gives no numbers.
  - The abstract says evaluators need datasets "on the order of millions of grasps", including negatives.

  — [Get a Grip](https://arxiv.org/html/2410.23701) (peer-reviewed, full text read)
- **GraRe: data and model.**
  - Trained on the 100 GraspNet-1Billion training scenes (10% held out for validation). Labels come from the analytic GraspNet evaluator, not physical trials.
  - Small heads (128-D features; one Transformer layer with 4 heads and a 256-D feed-forward layer) on a frozen Point-MAE. Parameter count and compute are not reported.

  — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **GraspGen: data and model.** About 53.1M grasps on 8,515 objects. The discriminator is an MLP on a frozen encoder embedding and uses 21× less memory than the 6-DoF GraspNet discriminator. — [GraspGen](https://arxiv.org/html/2507.13097) (preprint, full text read partly)
- **FPTE: data.** About 28.9M simulated attempts, giving about 180k successes. Model size is not reported. — [FPTE](https://arxiv.org/html/2509.07162) (preprint, full text read partly)
- **GG-CNN.** "Orders of magnitude smaller" than contemporary methods (no count in the abstract); closed-loop control at up to 50 Hz; 83% on unseen adversarial objects. — [Morrison, Corke, Leitner, RSS 2018, arXiv:1804.05172](https://arxiv.org/abs/1804.05172). Foundational, abstract only.
- **GR-ConvNet.** About 20 ms inference; 97.7% on Cornell and 94.6% on Jacquard; 95.4% on household and 93% on adversarial objects on a 7-DoF arm. No parameter count in the abstract. — [Kumra, Joshi, Sahin, IROS 2020, arXiv:1909.04810](https://arxiv.org/abs/1909.04810). Foundational, abstract only.
- **Laskey et al. (multi-armed bandits).**
  - Monte-Carlo estimation of each candidate's probability of force closure under uncertainty is "computationally expensive".
  - Thompson sampling needed 10× fewer samples than uniform allocation and 5× fewer than iterative pruning to find a grasp within 3% of the best of 1,000 candidates, averaged over 100 objects.

  — [Laskey et al., *Multi-Armed Bandit Models for 2D Grasp Planning with Uncertainty*, IEEE CASE 2015, doi:10.1109/COASE.2015.7294140](https://people.eecs.berkeley.edu/~pabbeel/papers/2015-CASE-bandits.pdf). Foundational, full text read (pp. 1–2).

### Inferences
- **A few-thousand-label crop scorer is about three orders of magnitude below GQ-CNN's data.** The nearest data points (Dex-Net-Small, −8 points; 400 physical outcomes, 80%) show that less data costs accuracy when the network must rank about 1,000 raw candidates. Choosing among 10 candidates that a trained detector has already filtered, in one simulator, is a narrower task. No paper measures how much data that narrower task needs.
- **CPU-only training remains an open question.** GQ-CNN's input is only 32×32, and GG-CNN is described as orders of magnitude smaller than its contemporaries, so a crop scorer of similar size is plausibly CPU-trainable. No paper reports CPU-only training time, so this is untested in the literature.
- **Label noise matters for training data.** Get a Grip smooths every label over 5 perturbed re-simulations, and GraRe uses deterministic analytic labels. A scorer trained on single executed outcomes learns partly from chance successes and failures.

### Gaps
- **CPU-only training times** for any grasp scorer: not found.
- **Parameter counts for GG-CNN and GR-ConvNet:** not in the abstracts read, so not verified here.
- **Evaluator data-scaling curves with numbers** below about 10^5 labels: none found, apart from Dex-Net-Small and Zhu et al., which is not a re-ranker.

---

## Q3. How do papers measure the potential of better candidate selection (oracle or best-of-N), and do any discuss selection bias or luck in best-of-N oracles?

### Takeaway
"Room for improvement" is measured with an **oracle**: would any of the top-K candidates have succeeded?
- GraRe: oracle FS@1 is 95.88–99.93%, against a base FS@1 of 36.6–38.3% for GN.
- Ghazaei et al.: an upper limit of 98.4% against a top-1 of 90.1% (10 hypotheses, object-wise split, rectangle metric).

Both oracles use **deterministic annotation labels**, so they contain no execution luck. When the oracle is instead computed from noisy executed outcomes, the best of N is biased upward:
- the statistics literature on the winner's curse (Andrews et al., QJE 2024) shows this;
- best-of-n selection with a learned proxy scorer can exploit the scorer's errors (Gao et al., ICML 2023).

Bandit grasp-planning work (Laskey et al. 2015; LEGS 2022) handles noisy evaluation of candidates explicitly. No grasp re-ranking paper was found that re-tests oracle-chosen candidates on fresh runs to measure how much of the oracle gap is luck.

### Cited Findings
- **GraRe: oracle definition and size.** Top-K frame success counts a frame as a hit if any of its top K candidates succeeds. Oracle FS@1 is 95.88–99.93%, "so most frames contain at least one success". GraRe's FS@50 is 93.62–98.41%. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **GraRe: frames with few successes.** For GN on RealSense, when 0 < ρ ≤ 0.05 (ρ = share of the frame's candidates that succeed), FS@1 is 3.74% → 8.91%. When ρ > 0.15, it is 53.49% → 77.19%. Re-ranking helps least where good candidates are rare. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **GraRe: weights tuned on the test scenes.**
  - The fusion weights are "empirical choices". The λ sweep is reported on the same GraspNet test scenes, and the fixed weights lie within 0.20 AP of the grid maximum.
  - Across three training runs, Average AP varies by an SD of 0.06–0.22.
  - A paired scene bootstrap gives Δ = 13.57 AP (CI 12.65–14.52) for GN on RealSense, with 90/90 scenes improved. Other settings improve 75–90 of 90 scenes.

  — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **Ghazaei et al.: multiple-hypothesis grasp prediction on Cornell** (rectangle metric: IoU > 25% and orientation within 30°):

  | Setting | Top-1 | Upper limit (any of M correct) | Lower limit (all hypotheses) |
  |---|---|---|---|
  | M = 10, object-wise | 90.1% | 98.4% | 73.3% |
  | M = 10, image-wise | 91.5% | 99.2% | 76.5% |
  | M = 5, object-wise | 90.6% | 98.5% | 77.4% |

  The authors: "the top-ranked prediction is not necessarily the best one in terms of grasping performance". No robot success rates are reported. — [Ghazaei et al., ACCV 2018, LNCS (2019) pp. 38–55, doi:10.1007/978-3-030-20870-7_3](https://arxiv.org/html/1811.00793). Foundational, full text read.
- **6-DoF GraspNet: success–coverage curves.** These are used as the analogue of precision–recall, and coverage rises as more grasps are sampled (Fig. 10, up to 2,000 samples). — [6-DoF GraspNet](https://arxiv.org/pdf/1905.10520) (foundational, full text read pp. 4–9)
- **GraspGen: oracle planner on FetchBench** (clutter, 100 scenes, 6K executions): 65% grasp success and 49.2% task success. The authors attribute the remaining failures to reachability and planning, not ranking. — [GraspGen](https://arxiv.org/html/2507.13097) (preprint, full text read partly)
- **Laskey et al.: selection under noisy estimates.**
  - Grasp selection among 1,000 candidates, under shape, pose and friction uncertainty, is framed as a multi-armed bandit.
  - Earlier iterative pruning "pruned grasps using only the sample mean, which could discard good grasps in practice".
  - Their related work notes that Weisz et al. found grasps ranked by probability of force closure under pose uncertainty succeeded more often on a physical robot than grasps ranked by deterministic metrics. That earlier paper was not opened.

  — [Laskey et al., CASE 2015](https://people.eecs.berkeley.edu/~pabbeel/papers/2015-CASE-bandits.pdf) (foundational, full text read pp. 1–2)
- **LEGS (exploratory grasping).**
  - Keeps small active sets of promising grasps and decides when to stop exploring "with high confidence".
  - It is evaluated by the gap between the success probability of the best grasp found and the verified most-robust grasp. Ground-truth probabilities serve as the oracle, not observed best-of-N outcomes.
  - After 3,000 steps it beats baselines on 10/14 Dex-Net Adversarial objects and 25/39 EGAD objects.

  — [Fu et al., *LEGS*, ICRA 2022, arXiv:2111.15002](https://arxiv.org/abs/2111.15002). Peer-reviewed, abstract only.
- **Get a Grip: label noise handling.** Each training label is averaged over 5 re-simulations with ±5 mm and ±2.5° wrist perturbations. In evaluation, each grasp is simulated 5 times with wrist noise (25 trials per object). — [Get a Grip](https://arxiv.org/html/2410.23701) (peer-reviewed, full text read)
- **Andrews, Kitagawa, McCloskey (winner's curse).**
  - Estimating "the true average effect of the treatment that performed best", the conventional estimate "will be biased upwards" and the conventional confidence interval "will under-cover, particularly when the number of treatments considered is large".
  - As a result, "follow-up trials will be systematically disappointing". They derive conditional confidence intervals and median-unbiased estimators for the selected winner.

  — [Andrews, Kitagawa, McCloskey, *Inference on Winners*, Quarterly Journal of Economics 139:305–358 (2024), doi:10.1093/qje/qjad043; working-paper text dated 22 Dec 2021](https://ies.keio.ac.jp/upload/InfOp.pdf). Peer-reviewed, full text read (pp. 1–2 only). QJE volume and pages from Crossref metadata.
- **Gao, Schulman, Hilton (best-of-n against a learned proxy).**
  - Optimising against a learned proxy reward, including by best-of-n sampling, eventually "hinder[s] ground truth performance" (Goodhart's law).
  - The relation between the gold score and the amount of optimisation has a different functional form for best-of-n than for RL. Its coefficients scale smoothly with reward-model size; reward-model dataset size is also studied.

  — [Gao, Schulman, Hilton, ICML 2023, PMLR 202:10835–10866](https://proceedings.mlr.press/v202/gao23h.html). Peer-reviewed, abstract only.
- **Chou et al. (sample splitting).**
  - In many low signal-to-noise A/B tests, the naive plug-in estimate of a decision rule's returns is biased. A cross-validation (sample-splitting) estimator is "much less biased".
  - On 123 Netflix A/B tests, the new rule's estimated gain in cumulative returns was about 33%.

  — [Chou, Gray, Kallus, Bibaut, Ejdemyr, KDD 2025, arXiv:2502.08763](https://arxiv.org/abs/2502.08763). Peer-reviewed (per the arXiv comments field), abstract only.
- **Smith & Winkler (optimizer's curse).** The classic decision-analysis statement of the effect: "The Optimizer's Curse: Skepticism and Postdecision Surprise in Decision Analysis". — [Smith & Winkler, Management Science 52(3):311–322, 2006, doi:10.1287/mnsc.1050.0451](https://doi.org/10.1287/mnsc.1050.0451). Foundational, **metadata only** (publisher page returned HTTP 403). No claims beyond the title are used.

### Inferences
- **An "any of 10 succeeded" oracle measured from single noisy executions can be close to 100% even when all candidates are equally good.**
  - If each of 10 candidates has a true success rate p = 0.6 and each is tried once, P(at least one success) = 1 − 0.4^10 ≈ 99.99%.
  - Re-running the "winning" candidate would still succeed only 60% of the time.

  This is my calculation and the winner's-curse mechanism in Andrews et al. The size of the inflation grows with the number of candidates and the per-trial noise, and shrinks when candidates' true rates differ a lot.
- **GraRe's 95.9–99.9% oracle carries no execution luck**, because its labels are deterministic analytic annotations. It does, however, count success among very many candidates (up to 1,024 per frame in degraded scenes), so it is a loose ceiling, not an achievable target for picking among 10.
- **A learned scorer that takes the argmax over candidates is a best-of-n optimiser against a proxy.** Gao et al. show that the proxy score of the chosen item overstates its true value. So the scorer's own predicted success for its pick is not evidence of a gain; only fresh executions are.
- **In a deterministic simulator, repeated runs differ only through injected noise.** If the simulator returns the same outcome for the same scene and grasp, "fresh repeated runs" measure luck only to the extent that noise is injected; Get a Grip's wrist perturbations are one published scheme.

### Gaps
- **Luck in best-of-N oracles in grasping:** no grasping paper found that quantifies how much an oracle over executed (noisy) outcomes overstates the achievable re-ranking gain, or that re-tests oracle-picked candidates on fresh runs. Searches: S7, S12 (pre-2015 check), S13.
  - The 2015–2022 bandit work (Laskey; LEGS) treats noisy candidate evaluation, but for analytic Monte-Carlo quality or exploratory grasping of one object, not for re-ranking a learned detector's proposals.
  - The pre-2015 search (S12) turned up only active-learning work on grasp points (Kroemer et al., IROS 2009, not opened), nothing on oracle inflation.
- **Oracle gain for exactly 10 well-separated candidates** from a planar quality map: not found.

---

## Q4. What evaluation protocols avoid overfitting to objects (held-out object splits)?

### Takeaway
The standard practice is **object-level splits**:
- GraspNet-1Billion: seen / similar / novel test scenes;
- Cornell: object-wise against image-wise splits;
- Dex-Net 2.0: known against novel objects;
- simulation: held-out test meshes; hardware: physically novel objects.

Re-ranker gains shrink on novel objects. For GraRe on GN, the gain is +16.5 AP on seen objects and +8.5 on novel ones; for RNGNet, +2.4 on seen and +0.6 on novel. The authors note that ranking on quality alone can hurt the novel split.

Protocol pitfalls found:
- fusion weights swept on the test scenes (GraRe);
- simulation evaluation on training shapes (FPTE);
- a "novel" set not explicitly confirmed as excluded from training (Dex-Net 2.0, 40 objects);
- per-object labels re-used on new views of the same objects (Fleytoux).

### Cited Findings
- **GraspNet-1Billion layout.** 190 scenes, 88 object models, 256 frames per camera from two cameras (Kinect, RealSense). Separate `test_seen`, `test_similar` and `test_novel` archives. — [GraspNet-1Billion dataset page](https://graspnet.net/datasets.html) (page read; the CVPR 2020 paper PDF returned HTTP 403). GraRe states 100 training scenes and 90 test scenes of 256 frames each. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **GraRe by split (RealSense AP, base → GraRe):**

  | Detector | Seen | Similar | Novel |
  |---|---|---|---|
  | GN | 47.83 → 64.36 | 42.79 → 58.44 | 16.94 → 25.45 |
  | EG | 69.31 → 74.92 | 61.49 → 65.16 | 25.28 → 28.35 |
  | RNGNet | 75.32 → 77.67 | 66.95 → 69.64 | 32.03 → 32.63 |

  The authors note that quality-only ranking can hurt the novel split for some detectors. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **Ghazaei et al.: image-wise against object-wise Cornell splits.** Top-1 is 91.5% against 90.1% (M = 10); upper limit 99.2% against 98.4%. — [Ghazaei et al.](https://arxiv.org/html/1811.00793) (foundational, full text read)
- **Dex-Net 2.0: known against novel objects.**
  - 8 known (training) objects: 93% success over 80 trials.
  - 10 novel objects: 80% success and 100% precision over 50 trials.
  - 40 novel objects with CEM: 94% success and 99% precision over 100 trials. The paper does not explicitly confirm that these 40 were excluded from the 1,500 training models.

  — [Dex-Net 2.0](https://ar5iv.labs.arxiv.org/html/1703.09312) (foundational, full text read)
- **Zhu et al.** 15 training objects; separate "easy" (15) and "hard" (20) novel test sets. The authors attribute the lower hard-set result to limited training diversity. No held-out split is described for simulation (86 GraspNet-1Billion objects). — [Zhu et al.](https://ar5iv.labs.arxiv.org/html/2202.09468) (peer-reviewed, full text read)
- **6-DoF GraspNet.** Ablations use 10 objects held out from training. Robot tests use 17 objects whose 3D models are unknown, in categories (boxes, cylinders, bowls, mugs) that were in training. — [6-DoF GraspNet](https://arxiv.org/pdf/1905.10520) (foundational, full text read pp. 4–9)
- **Aktas et al.** Simulation: 250 objects for training and validation, 44 held-out test objects from 19 classes. Real robot: 40 novel objects, 35 of them in simulation classes and 5 not. — [Aktas et al. 2022](https://ar5iv.labs.arxiv.org/html/1908.04293) (peer-reviewed, full text read)
- **Get a Grip.** 212 unseen test objects in simulation. Hardware: 20 objects grouped into easy, medium and hard. Motion-planning failures are discarded. — [Get a Grip](https://arxiv.org/html/2410.23701) (peer-reviewed, full text read)
- **Murali et al.** 126 training objects; 15 unseen objects across 100 simulated scenes; 23 unknown objects on the real robot. — [Murali et al.](https://arxiv.org/html/1912.03628v2) (foundational, full text read)
- **FPTE.** Real tests on 11 novel objects. Simulation uses 20 object shapes **from the training dataset**. — [FPTE](https://arxiv.org/html/2509.07162) (preprint, full text read partly)
- **Fleytoux et al.** Learns from 1–4 labels per object and "generalizes to new views" of those objects; this is not held-out-object generalisation. — [Fleytoux et al.](https://arxiv.org/abs/2203.00384) (peer-reviewed, abstract only)

### Inferences
- **Most of the reported re-ranking gain is on seen or similar objects;** on novel objects it is smaller and sometimes absent (RNGNet +0.6). A scorer trained on crops from the same meshes that appear in its test scenes could learn object identity rather than grasp quality. The literature's protocol is to split by object (mesh) and report seen and novel results separately.
- **Tuning on test scenes inflates results.** GraRe's λ sweep and FPTE's simulation evaluation on training shapes show the same selection-on-test problem as the winner's curse in Q3, at the level of hyperparameters.

### Gaps
- No standard for the number of trials per object, or for paired per-scene analysis, when evaluating re-rankers. GraRe's paired scene bootstrap is the only per-scene statistical treatment found.

---

## Q5. What is clearly unaddressed?

### Takeaway
Re-ranking a detector's candidates with a learned evaluator is well established for 6-DoF and dexterous pipelines. Four things were not found:
- (i) a learned local-crop re-ranker over a planar quality-map detector's top peaks, measured against its top peak with physics-simulated executions;
- (ii) any treatment of how much a best-of-N oracle over noisy executions is inflated by luck;
- (iii) CPU-only, few-thousand-label scorers with measured training cost;
- (iv) the gain reported in throughput terms such as items per shift.

### Cited Findings
- **Closest work to each item.**
  - (i) GraRe: 6-DoF; analytic labels for training and AP; a preprint. — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
  - (i) Fleytoux et al.: preference selection, not success. — [Fleytoux et al.](https://arxiv.org/abs/2203.00384) (peer-reviewed, abstract only)
  - (ii) Bandit candidate selection under noisy quality estimates. — [Laskey et al. 2015](https://people.eecs.berkeley.edu/~pabbeel/papers/2015-CASE-bandits.pdf) (foundational, full text read pp. 1–2); [LEGS, ICRA 2022](https://arxiv.org/abs/2111.15002) (peer-reviewed, abstract only)
  - (ii) Winner's curse outside robotics. — [Andrews et al., QJE 2024](https://ies.keio.ac.jp/upload/InfOp.pdf) (peer-reviewed, full text read pp. 1–2); [Gao et al., ICML 2023](https://proceedings.mlr.press/v202/gao23h.html) (peer-reviewed, abstract only)
  - (iii) Smallest-data results. — [Dex-Net 2.0](https://ar5iv.labs.arxiv.org/html/1703.09312) (foundational, full text read): 670k samples and 400 physical outcomes. [Zhu et al. 2022](https://ar5iv.labs.arxiv.org/html/2202.09468) (peer-reviewed, full text read): about 600 attempts, with a GPU.
  - (iv) Closest throughput-like measures: GraRe reports scenes cleared and maximum consecutive failures, plus the scoring latency it adds (+0.50–0.84 s on an RTX 2060). — [GraRe](https://arxiv.org/html/2608.00946v3) (preprint, full text read)
- **Learned re-ranker against a simple geometric rule over the same candidates.** Direct comparisons are rare. The closest found is CollisionNet against voxel collision checking: 89.7% accurate on the cases where voxel checking fails. — [Murali et al.](https://arxiv.org/html/1912.03628v2) (foundational, full text read)

### Inferences
- **Any gap claim here rests partly on a preprint.** The thesis-relevant gap (planar quality-map detector, small crop scorer, held-out objects, fresh-run validation of the oracle gap) is supported by peer-reviewed work for the components, but its sharpest neighbour (GraRe) is a preprint. Under the project's literature rule, GraRe should not be the sole basis of the claim.
- **GraRe's halving of maximum consecutive failures (4–6 → 2) is relevant to the project's repeat-failure question.** It suggests re-ranking can break runs of repeated failures. This is from 10 scenes on one robot, without intervals.

### Gaps
- None of the gap statements above means that no such paper exists.
  - **Not searched directly:** IEEE Xplore and Google Scholar.
  - **Blocked:** dblp (bot check) and the CVPR, INFORMS and NBER publisher pages (HTTP 403).
  - **Pre-2015 searches run:** S12, S14.
  - **Candidates not opened:** GPD (IJRR 2017), PointNetGPD, Dex-Net 1.0/4.0, Oberlin et al. (ISRR 2015), Kroemer et al. (IROS 2009), and the earlier works cited by Laskey et al. (Kehoe et al. on iterative pruning; Weisz et al. 2012; Brook, Ciocarlie & Hsiao).

---

## Search log

All searches were run on 24 Dec 2026. "Useful" means the hit was opened and used, or used for a venue check. Search queries contained no personal names, institutions or e-mail addresses of the thesis author. Author names in queries are those of published papers.

### Web searches (WebSearch tool)

| # | Mode | Exact query | Useful hits | Notes |
|---|---|---|---|---|
| S1 | extended | `grasp evaluator re-rank candidate grasps improves success over sampler top grasp` | 4 | GraRe, Get a Grip, Aktas (1908.04293), 6-DoF GraspNet; one patent ignored |
| S2 | standard | `6-DOF GraspNet variational grasp generation evaluator refinement ablation success rate` | 2 | 6-DoF GraspNet arXiv PDF; Murali (1912.03628) |
| S3 | standard | `Dex-Net 2.0 GQ-CNN training dataset size parameters training time novel objects success` | 1 | Dex-Net 2.0 |
| S4 | standard | `optimizer's curse winner's curse best of N noisy estimates selection bias inference on winners` | 1 | Andrews et al.; pointer to Smith & Winkler 2006; arXiv preprints not used |
| S5 | extended | `re-ranking planar grasp candidates GR-ConvNet GG-CNN quality map second-stage evaluator depth patch` | 1 | Fleytoux (2203.00384); GitHub repos and an overview page not used; pointer to the Lenz cascade (followed up in S14) |
| S6 | standard | `sample efficient grasp learning equivariant models RSS 2022 grasp attempts hours` | 1 | Zhu et al. |
| S7 | extended | `oracle upper bound grasp success if best candidate selected among top-k proposals grasp detection analysis` | 2 | GraRe (duplicate, v1 snippet on transitions); Ghazaei et al. |
| S8 | standard | `scaling laws reward model overoptimization best-of-n proxy gold reward Gao Schulman Hilton ICML 2023` | 1 | Gao et al. (title lookup) |
| S9 | standard | `multi-armed bandit grasp planning uncertainty best arm identification candidate grasps Laskey Mahler` | 1 | Laskey et al. 2015; Dex-Net 1.0 and Oberlin et al. ISRR 2015 found but not opened |
| S10 | extended | `grasp generator with learned evaluator ablation without evaluator success rate real robot 2022 2023 2024 RA-L ICRA` | 2 | FPTE (2509.07162), GraspGen (2507.13097); Get a Grip duplicate; a ResearchGate figure for 6-DoF GraspNet not used (not in the text read) |
| S11 | standard | `"Get a Grip" multi-finger grasp evaluation CoRL 2024 Proceedings of Machine Learning Research` | 1 | Venue: PMLR 270 |
| S12 | standard | `grasp selection noisy success estimates repeated trials Bernoulli beta active learning grasp candidates 2009 2010 2012` | 1 | **Pre-2015 check.** LEGS (ICRA 2022). The only pre-2015 hit (Kroemer et al., IROS 2009, active learning of grasp points) is not about selection bias and was not opened, so 0 pre-2015 hits were useful |
| S13 | standard | `winner's curse robot policy evaluation selecting best of many noisy trials regression to the mean re-evaluation fresh trials` | 1 | Chou et al. KDD 2025; 0 robotics hits |
| S14 | standard | `Jiang Moseson Saxena efficient grasping RGBD rectangle representation SVM ranking two-step candidates` | 2 | **Pre-2015 check.** Jiang et al. ICRA 2011 (snippet); Lenz et al. (1301.3592) |

### Metadata lookups (Bash with curl; metadata only, no code downloaded or run)

- **dblp publication-search API: 10 title queries, 0 results.** Every query returned a bot-check HTML page. The titles queried were Get a Grip, Fleytoux, Murali, Ghazaei, Laskey, GraRe, GraspGen, FPTE, Aktas and Zhu.
- **Crossref `works` API (`query.bibliographic`): 13 queries.** They confirmed venue, pages and DOI for:
  - Andrews et al. (QJE 139:305–358);
  - Fleytoux (ICRA 2022);
  - Murali (ICRA 2020);
  - Ghazaei (LNCS, ACCV 2018);
  - Laskey (CASE 2015);
  - Aktas (IJHR 19, 2022);
  - 6-DoF GraspNet (ICCV 2019);
  - Contact-GraspNet (ICRA 2021);
  - GraspNet-1Billion (CVPR 2020; IJRR 2023 version);
  - GG-CNN (RSS 2018);
  - GR-ConvNet (IROS 2020);
  - Smith & Winkler (Management Science 2006).

  Get a Grip was not found in Crossref; its venue was taken from the PMLR page instead.

### Pages opened (WebFetch tool or the Read tool on a fetched PDF)

| Status | Pages |
|---|---|
| Opened and used | arXiv HTML 2608.00946v3 (GraRe); arXiv PDF 1905.10520 pp. 4–9 (6-DoF GraspNet); arXiv HTML 2410.23701 (Get a Grip); PMLR v270/lum25b; ar5iv 2202.09468 (Zhu); arXiv HTML 1912.03628v2 (Murali); arXiv abs 2203.00384 (Fleytoux); ar5iv 1703.09312 (Dex-Net 2.0); arXiv abs 1908.04293 and ar5iv 1908.04293 (Aktas); arXiv HTML 1811.00793 (Ghazaei); arXiv HTML 2507.13097 (GraspGen); arXiv HTML 2509.07162 (FPTE); PMLR v202/gao23h (Gao); Keio copy of *Inference on Winners* pp. 1–2; Berkeley PDF of Laskey et al. pp. 1–2; arXiv abs 2111.15002 (LEGS); arXiv abs 2502.08763 (Chou); arXiv abs 1804.05172 (GG-CNN); arXiv abs 1909.04810 (GR-ConvNet); arXiv abs 2103.14127 (Contact-GraspNet); arXiv abs 1301.3592 (Lenz); graspnet.net/datasets.html |
| Opened, not used | arXiv abs 2003.01649 (Yang et al.: no venue, no relevant numbers in the abstract) |
| Failed | 2410.23701 PDF (over the size limit); nber.org/papers/w25456 (403); pubsonline.informs.org Smith & Winkler (403); CVF GraspNet-1Billion PDF (403); par.nsf.gov biblio 10484900 (not found); KTH abstract page for Laskey (404); first fetches of the Keio and Laskey PDFs (binary; read afterwards with the PDF reader) |

---

## Future work ideas

These are listed only as ideas, not proposals; per the project rules, no new experiments are proposed in the sections above.
- Some studies separate the runs used to choose a candidate from fresh runs used to score it (sample splitting, as in Chou et al.). For an oracle gap, the same separation would show how much of the gap is luck.
- The scorer's predicted success for its chosen grasp could be reported next to the realised success, as a check on the best-of-n proxy gap (Gao et al.).
- Results could be reported separately for objects seen and not seen by the scorer, as GraspNet-1Billion and GraRe do.
