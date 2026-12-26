# Phase 7 related work: parking or docking error, mobile manipulation and grasping

Searched 2026-12-26 (web search, Crossref, OpenAlex, arXiv API, full texts where open). Every reference below was checked
against Crossref or the publisher or NIST page. "Read" means the full text was read; "abstract" means only the abstract.
Peer-reviewed work is listed first and preprints separately. Labels: [S] sourced, [C] calculated.

## 1. Items the owner named

| # | Reference (verified) | Read | What it does | What it does not cover |
|---|---|---|---|---|
| 1 | K. Mandel, N. A. Duffie, "On-line compensation of mobile robot docking errors", *IEEE Journal on Robotics and Automation* 3(6):591–598, Dec 1987. DOI 10.1109/JRA.1987.1087139. Listed on the Nokia Bell Labs publications page. | abstract | **The origin of the idea:** "modifying the task of the robot arm according to the docking error ... The docking error is sensed by a sensor mounted on the robot arm: it can be either a vision system or a touch trigger probe" (abstract). | Learned grasping; comparing fixes by throughput |
| 2a | R. Bostelman, R. Eastman, T. Hong, O. Aboul-Enein, S. Legowik, S. Foufou, "Comparison of registration methods for mobile manipulators", in *Advances in Cooperative Robotics* (CLAWAR 2016, London), World Scientific, pp. 205–213, 2016. DOI 10.1142/9789813149137_0026. NIST lists it under the CLAWAR 2016 Workshop on Collaborative Robots for Industrial Applications. | abstract (NIST page) | How "quickly, repeatably, and accurately a mobile manipulator end effector can be aligned with a known physical target" for peg-in-hole, comparing registration strategies and sensors | Grasping; picking throughput |
| 2b | O. Aboul-Enein, R. Bostelman, Y.-S. Li-Baboud, M. Shah, *Performance Measurement of a Mobile Manipulator-on-a-Cart and Coordinate Registration Methods for Manufacturing Applications*, NIST AMS 100-45r1, April 2022. DOI 10.6028/NIST.AMS.100-45r1. The original AMS 100-45 (Nov 2021, DOI 10.6028/NIST.AMS.100-45) was not read. | read (r1) | Compares two arm-based registration methods by time and accuracy. Registration took 13.3–22.1 s with the edge method and 47.5–54.5 s with the bisect method (Table 7) [S] | Grasping; throughput |
| 2c | R. Bostelman, Y.-S. Li-Baboud, S. Yoon, M. Shah, O. Aboul-Enein, *Towards Measurement of Advanced Mobile Manipulator Performance for Assembly Applications*, NIST TN 2108, Aug 2020. DOI 10.6028/NIST.TN.2108. | read | Base pose against the commanded goal and the propagation to the tool. Heading offset between the OTS and the robot's own log: −0.2° [SD 1.0] and −1.7° [SD 0.4] (Table 6). Fiducial searches, when needed, took 4.12 s on average and up to 20 s (Table 9) [S] | Grasping; throughput |
| 3 | A. Hifi, W. Jackson, C. Loukas, M. Shields, A. Poole, E. Mohseni, S. G. Pierce, C. N. MacLeod, G. Dobie, T. O'Hare, G. Munro, J. O'Brian-O'Reilly, R. W. K. Vithanage, "A quantitative investigation of accuracy and repeatability for deployment of mobile collaborative robots in high-value manufacturing", *Measurement Science and Technology* 36(8):085006, 2025. DOI 10.1088/1361-6501/adf3d4. | read | Laser-tracker accuracy and repeatability of a KUKA KMR iiwa platform. With feature mapping, repeatability error is under 7 mm (abstract) [S] | Combined platform-and-arm error; grasping |
| 4 | S. Nabi Pour, S. G. Pierce, R. Vithanage, E. Mohseni, D. Carswell, M. Shields, "A comparative study on the accuracy & repeatability of mobile robotic platforms for the delivery of precision NDE measurement", arXiv:2609.03794v1, 3 Sep 2026. **Preprint; no journal reference.** | read | Laser-tracker static accuracy of 5 platforms. **MiR250 (LiDAR SLAM): median 24.9 mm, mean 25.6 [95% CI 24.0–27.2], 95th percentile 48.8, max 61.3, n = 249; 88.8% of poses above 10 mm** (Table 4.1) [S, preprint] | It says so itself: "it does not claim to measure end effector or probe accuracy" (§1). No yaw distribution. |

**Hifi et al. list combined error as future work** (§5, verbatim): "Additionally, upcoming projects can focus on
analyzing and understanding the errors associated with moving to a designated position and then operating the arm,
allowing for a more in-depth comprehension of the combined errors in mobile manipulation."

**Two notes on reference 4:**
- **Error character.** It describes the MiR250 as "consistently offset by ~2.5 cm rather than usually accurate with
  occasional errors", "implying per placement verification for the former and a uniform correction for the latter".
  - If the offset has a fixed direction, a one-time correction would remove much of it.
  - Its table also gives a planar dispersion of 28.4 mm. The paper does not say whether the offset direction is fixed.
    The plan therefore runs both readings (`plan.md` §3).
- **Measured quantity.** It measures the robot's reported position against the measured one, which is what a parking
  error is.

## 2. Search for 2018-onward work (owner item 5)
Queries covered: parking or docking error with learned grasp detection; base-placement uncertainty in mobile
picking; tolerance of GG-CNN and GR-ConvNet to pose or calibration error; marker and camera registration costs; and
throughput against docking or calibration time.

### Peer-reviewed

| Reference (verified) | Read | Relevance | Gap |
|---|---|---|---|
| H. Zhou, W. Chou, W. Tuo, Y. Rong, S. Xu, "Mobile manipulation integrating enhanced AMCL high-precision location and dynamic tracking grasp", *Sensors* 20(22):6697, 2020. DOI 10.3390/s20226697 | abstract | Better base localisation (laser reflectors) plus learned detection and visual servoing to grasp | It does not vary base error to measure its effect on grasp success, and does not compare fixes by throughput |
| J. Xu, K. Harada, W. Wan, T. Ueshiba, Y. Domae, "Planning an efficient and robust base sequence for a mobile manipulator performing multiple pick-and-place tasks", ICRA 2020, pp. 11018–11024. DOI 10.1109/ICRA40945.2020.9196999 | abstract | Base positions chosen to be robust to "base positioning uncertainty" for picking from trays | Analytic IK reachability, not learned grasps; no fix comparison |
| Y. Oba, K. Weaver, A. Parwal, H. Nagasue, M. Fujishima, "High-accuracy pose estimation method for workpiece exchange automation by a mobile manipulator", *CIRP Annals* 70(1):357–360, 2021. DOI 10.1016/j.cirp.2021.04.050 | search snippet only: **content unverified, not cited** | Per the snippet: a marker on the machine plus an arm camera corrects AGV positioning error (target about 1 mm) | Machine tending; no learned grasps; no throughput comparison |
| H.-C. Kim, I.-H. Yoon, J.-B. Song, "Target position estimation for pick-and-place tasks using a mobile manipulator", 18th Int. Conf. on Ubiquitous Robots (UR), 2021, pp. 494–498. DOI 10.1109/UR52253.2021.9494680 | abstract | Marker detection and hand-eye calibration to compensate base position error in pick-and-place; "an error occurs due to the limitation of camera calibration" | No learned grasp networks; no time charge |
| M. Shah, R. Bostelman, S. Legowik, T. Hong, "Calibration of mobile manipulators using 2D positional features", *Measurement* 124:322–328, 2018. DOI 10.1016/j.measurement.2018.04.024 | metadata only: **content unverified, not cited** | Title: calibration of a mobile manipulator using 2D features | Same gaps as the NIST items |
| N. Guo, H. Jin, J. Jing, J. Wang, G. Dai, J. Chen, "Trajectory-level performance modelling and docking-error compensation for multi-placement mobile-manipulator cylindrical spraying", *Modelling* 7(6):264, 2026. DOI 10.3390/modelling7060264 | abstract | Docking-error compensation by bounded path reshaping | Spraying, not grasping |
| N. Núñez-Calvo, G. Sorrosal, I. Cabanes, A. Mancisidor, J. Rodríguez-Guerra, "Enhancing accuracy in mobile manipulators: challenges, current solutions and future needs", *Robotics and Computer-Integrated Manufacturing* 96:103041, 2025. DOI 10.1016/j.rcim.2025.103041 | **not read** (paywalled; no open abstract) | A review of accuracy in mobile manipulators | **Unknown.** This is the one item that could already cover part of the question. **We found no author copy** (searched 2026-12-26): OpenAlex lists it as closed access with no repository full text; the ResearchGate entry (publication 392337517) blocks automated access with a CAPTCHA; and the UPV/EHU repository search could not be reached. **The owner is asked to get it through the institute.** |

**Older work, flagged as pre-2015 foundational:**
- F. Stulp, A. Fedrizzi, L. Mösenlechner, M. Beetz, "Learning and reasoning with action-related places for robust
  mobile manipulation", *JAIR* 43:1–42, 2012. DOI 10.1613/jair.3451. It picks base places by grasp-success probability
  under pose uncertainty, in simulation.
- S. Legowik, R. Bostelman, T. Hong, "Sensor calibration and registration for mobile manipulators", VEHICULAR 2016
  (NIST pub. 921474). Read. It notes: "The spiral grid search increases in time proportional to the square of the
  initial error."

### Preprints (listed separately; none cited as the basis of a gap)

| Reference | Relevance | Gap |
|---|---|---|
| M. S. Sarowar, S. Kim, "Pose accuracy is not grasp reliability: residual pose posteriors improve simulated robotic grasp planning", arXiv:2609.13235, Sep 2026 | Small object-pose errors cut simulated grasp success (model-based planning on meshes) | Object pose error, not base error; no learned grasp networks of our kind; no fix comparison |
| C. Wu et al., "Synergizing efficiency and reliability for continuous mobile manipulation", arXiv:2604.05430, Apr 2026 | Efficiency against reliability in mobile manipulation | No parking-error sweep; no learned grasp networks; no items-per-shift comparison of fixes |

## 3. What is left for us (wording for the report)
- **Nothing found answers the question.** We found no published paper that compares parking-error fixes for a mobile
  picking robot by items per shift with each fix's time and energy charged. We also found none that measures how
  tolerant the grasps chosen by learned grasp networks (GR-ConvNet, GG-CNN2) are to a measured base offset. Among
  preprints, we found none either.
- **One review was not read.** Núñez-Calvo et al. (2025) could not be checked, and no author copy was found. The owner
  will try to get it through the institute, and it must be read before any claim.
- **The claim is limited to three things:**
  1. Grasp tolerance: the station-fixed camera sees the same image whatever the parking error, so this measures how
     tolerant each network's chosen grasp is to the offset, not how the network reacts to the error.
  2. For the robot-mounted camera only, how the networks respond when the view changes. Reported separately.
  3. The fix comparison by items per shift. This is the main result.
- **The idea of correcting the arm task by a sensed docking error goes back to Mandel and Duffie (1987)** and is cited
  as such. The NIST work and Hifi et al. measure accuracy and registration, not grasp outcomes or throughput.
