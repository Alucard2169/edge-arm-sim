# Thesis summary for the guide (one page)

**Title:** Rule-Based Adaptive Offloading for Energy- and Network-Aware Robotic Arm Manipulation at the Edge
**Status:** all experiments are finished and frozen. The chapter plan below is *proposed*, for your approval. 25 December 2026.

**The problem.** A mobile robot arm picks objects from a bin. A neural network decides where to grasp. The network can run on the robot, which needs a power-hungry GPU, or on an edge server over Wi-Fi. The robot runs on a battery, and Wi-Fi is not always available. The thesis asks:
- when sending the work to the server ("offloading") pays
- whether a simple rule that reacts to battery and Wi-Fi does better than a fixed choice
- why grasps fail to recover after a first failure

**What was done.**
- **Simulator:** I built an open robot simulator (PyBullet: a 6-axis arm, a two-finger gripper, a bin, a depth camera, a battery and Wi-Fi model). The main measure is items delivered per 8-hour shift, with a limit on how many items may be given up.
- **Pre-registration:** every experiment had its plan, tests and analysis committed before any trial was run.
- **Pilot:** about 23,000 grasp attempts.
- **Checks of the camera and crop:** about 5,300 grasp attempts.
- **Final experiment:** 8,640 complete pick attempts (each up to three grasps), on 48 objects, comparing four perception setups on two robot types:
  - a light robot whose network needs an add-on GPU
  - an industrial robot whose GPU is built in

**Results.**
1. **When offloading pays: mostly because the robot's GPU can sleep.**
   - On the light robot, offloading delivered 13% more items than running the same network on the robot (95% interval 10–16%).
   - But a robot that lets its GPU sleep between grasps, and wakes it 3.5 s before each one, gets about 10% more items than an always-awake GPU, with no network at all. Against that robot, offloading added only 2.6%, an amount the data can't tell from zero (−0.4% to +5.5%).
   - On the industrial robot, offloading added nothing measurable (+0.2%).
2. **The battery- and Wi-Fi-aware rule did not beat strong fixed choices.**
   - Its switching threshold could not be set on either robot, so it never switched plans.
   - On the light robot it delivered about 8% fewer items than the best fixed choice, and every interval was below zero. It did give up slightly fewer items (about 13% against 15%).
   - On the industrial robot there was no clear difference.
   - The reason: while offloading, it kept the robot's GPU awake.
3. **A camera and crop error in my own pilot looked like a "retry near the wall" problem.**
   - In the pilot, grasps after a failure succeeded much less often, mostly near the bin walls. That looked like a physical wall problem.
   - The cause was mostly the setup: the camera never saw the walls, and the network looked only at the middle of the image, so objects near a wall were partly out of view.
   - Correcting this (camera raised, image centred on the object, a check that the arm will not hit the wall) gave about 14% more items per shift on both robots, for these 48 objects.
4. **Open simulator, data and pre-registered method.** Code, raw data, frozen analyses and plans are public, including the negative results. A separate check showed that the two shift models used give the same test outcomes.

**Limits.**
- Simulation only.
- One bin, one gripper and one camera; objects never start near a wall.
- The GPU power and wake-up figures come from online forum posts.
- The "wake 3.5 s ahead" baseline assumes the robot can predict each grasp that early.
- Result 3 is claimed only for these 48 objects.
- No recharging during a shift.

**Proposed chapters.**
1. Introduction
2. Background
3. Open testbed and method
4. Phase 1: energy- and network-aware placement
5. The pre-registered pilot, and how a camera and crop error looked like a wall problem
6. Correcting perception on complete items
7. When offloading pays: GPU sleep
8. The rule-based policy against strong fixed policies (negative)
9. Discussion and limits
10. Conclusion and future work
