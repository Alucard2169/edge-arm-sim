# Is it new? Verdict: PARTLY DONE

**Closest paper:** Habering, Hofmann & Lakemeyer, IJCAI 2021 (doi 10.24963/ijcai.2021/263). A simulated logistics robot with a gripper and cameras explains a failed action from a hardware model, chooses the sensing action with the highest entropy to separate the candidate causes, and then repairs (reset) or disables itself. Its faults include "gripper decalibrated" and camera crashes. Failed plans fell from 37.5% to 10.1% at the highest fault rate [sourced].

**Second closest:** Thierauf & Scheutz, Resilience Week 2024. A real Fetch robot plans self-tests from a fault graph (look at its own gripper; block its own LIDAR), halves the candidate set with each test, and repairs or works around the fault. Demonstrations only, with no measured accuracy [sourced].

## What is already published (parts of the idea)

- **Choosing tests to separate causes, then repairing:** Habering 2021; Thierauf 2024; earlier, Breese & Heckerman 1996 (cost-ordered tests and repairs) and Bongard et al. 2006 (actions that split competing self-models, then compensation) [foundational].
- **Diagnosing while still producing:** Kuhn et al., pervasive diagnosis, DX 2008 [foundational; abstract only].
- **Noisy active testing:** Han et al. 2025 chooses control inputs to isolate perception faults under noise. **Preprint, simulation only, no repair.**
- **Repairs for a camera shift:** EasyHeC (RA-L 2023) recalibrates from the robot's own arm, choosing the most informative arm poses; Limoyo et al. (ICRA 2018) self-calibrate a mobile manipulator without leaving service.
- **Measuring gradual decline:** Ramesh et al. (RA-L 2022) and Qiao & Weiss (JMSE 2019) quantify degradation but do not isolate its cause [abstract only].
- **Learning on the job:** troubleshooters that refine cause frequencies from closed repair cases (Heckerman et al., CACM 1995 [foundational]) and learn test choice online (Chen et al., UAI 2017) exist, but not for robots. O'Keeffe et al. (2018) learn fault types online in a simulated swarm.
- **Explaining single failures:** Diehl & Ramirez-Amaro (RA-L 2022), Mitrevski et al. (ICRA 2021), REFLECT (CoRL 2023), all from logs or learned models, without physical tests.

## What remains (we found no published paper that does this)

1. **Starts from a gradual decline in pick success**, a noisy stream, rather than from one failed action or an injected discrete fault. Every paper above that chooses tests starts from a discrete failure.
2. **Separates causes with nearly the same symptom:** camera shift, parking error, weak grip and worn fingers, at graded severities, in pairs, and against "no fault, just harder objects". The owner's outside check puts all four at 42–52% against 75% healthy (first grasp only; not yet reproduced).
3. **Chooses tests whose outcomes are noisy, weighing test time against picks lost.** Habering assumes perfect sensing and uses entropy only; Thierauf uses a halving rule with pass/fail checks.
4. **Repairs the cause and verifies it,** measured as correct cause, false alarms, downtime, picks lost and success after repair, against fixed-order checks and scheduled recalibration. Habering reports plan failures and game score; Thierauf reports no numbers.
5. **Learns, on one robot, its fault frequencies, its test reliability and its test order, using only whether picking recovers after a repair.** The true cause is never shown to the robot.

## Cautions

- **The novelty is the combination, not any one part.** Each part has published precedents, so the contribution must be shown by measured gains, not claimed from the gap.
- **The gain over "choose the most informative test" may be small.** That baseline is roughly Habering's method. `plan.md` tests this on day 1.
- **The outside check models camera shift and parking error the same way:** both are a 17 mm grasp-point offset, differing only in direction (`scripts/phase4/outside/README.md`). Their near-equal success rates are therefore partly by construction.
- **Limits of the search:** IEEE Xplore, ScienceDirect and ASME were not reachable, and two APIs failed on the day. Ramesh 2022, Qiao & Weiss 2019 and Kuhn 2008 were read as abstracts only. Industrial work kept as trade secret or patents would not appear.
