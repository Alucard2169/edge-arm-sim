# Thesis summary for the guide (one page): DRAFT with a timing correction

**Title:** Rule-Based Adaptive Offloading for Energy- and Network-Aware Robotic Arm Manipulation at the Edge
**Status:** draft, 26 December 2026, post hoc. It replaces nothing yet: `guide_summary.md` is unchanged until the owner
approves this draft.

## Correction (post hoc, 26 December 2026)
1. **The record.** The results in the summary below are the pre-registered record. They were computed once with the
   frozen time model and are reported unchanged.
2. **A structural correction.**
   - The time each grasp takes in the shift model was set from an earlier simulated cycle of 12 s. That cycle
     included two 4 s drives to deliver the object.
   - Stretching every attempt to match it charged failed grasps part of a delivery drive too.
   - Corrected: the 8 s drive is charged to successful picks only.
3. **The arm-speed range.**
   - How fast the arm moves is an assumption. The xArm 6 is rated up to 180°/s per joint, and the simulator moves at
     about two-thirds of that.
   - The corrected model is reported across arm speeds from the arm's rated maximum to the frozen model's implied
     speed (arm motion 0.64× to 2.57× the simulator's), not at one value.
   - It uses a post hoc fix to how the GPU's sleep and wake are timed: the GPU sleeps only when there is time to wake
     again before the next grasp, so no grasp waits for it.

**What holds across the whole range:**
- all three confirmatory tests pass;
- offloading gives about 13% more items than an always-awake GPU on the light robot, and nothing measurable on the
  industrial robot;
- a GPU that sleeps and wakes 3.5 s ahead, with retries foreseen, gains about 10% (9.9–10.7%) over one that stays
  awake. Against that robot, offloading gives a small further gain, about 2–3% across arm speeds (2.3–2.9%), every
  interval above zero, below the pre-registered 3% bar. The pre-registered record is +2.6% (−0.4% to +5.5%);
- the rule, as registered, loses about 8% to the best fixed choice on the light robot (7.6–9.1%, intervals below
  zero) and shows no clear difference on the industrial robot;
- its threshold still cannot be set.

**What changes:**
- **The setup correction's size.** It gives 7–14% more items (light 7.1–10.5%, industrial 7.0–13.6%) instead of
  about 14%. Its test still passes, and first grasps still give about four-fifths of it.
- **Which pre-wake is meant.**
  - "Offloading pays mostly because the GPU can sleep" refers to pre-wake with every retry foreseen. Against it,
    offloading's gain is about 2–3% (above).
  - Against the cap-compliant speculative variant, the GPU instead starts waking before every attempt that might
    fail. Offloading then gains 4.3–5.6% across arm speeds, with every interval above zero; the frozen model gives
    +5.0% (+1.9% to +8.0%).
  - A rule that sleeps the GPU while offloading, and wakes it only when the Wi-Fi drops, breaks the 1 s limit when
    the link is down a quarter or half of the time.
  - At 95% availability it stays within the limit and comes out 3.6–4.3% ahead of the best fixed choice. But it is
    the same policy as a fixed choice that the pre-registered cap on items given up had excluded, so this is not a
    gain from switching.
  - The rule with perfect foresight of Wi-Fi drops is a reference only.

Details: `time_check.md` (the sources of the 12 s and 8 s), `time_check_sweep.md` and `thesis_numbers_B.md`. The
Phase 1 report's Table 3.3, which the 12 s and 8 s are cited to, is still to be checked.

---

## The summary as pre-registered (numbers are the frozen record; wording changed only where marked ‡)

**The problem.** A battery-powered mobile robot arm picks objects from a bin, and a neural network decides where to grasp. The network can run on the robot, which needs a power-hungry GPU, or on an edge server over Wi-Fi, which is not always available. The thesis asks:
- when sending the work to the server ("offloading") pays
- whether a rule that reacts to battery and Wi-Fi beats a fixed choice
- why grasps recovered poorly after a failure

**What was done.**
- **Simulator:** an open PyBullet simulator with an arm, a gripper, a bin, a depth camera, a battery and Wi-Fi. The measure is items delivered per 8-hour shift, with a limit on items given up.
- **Experiments:**
  - a pilot (about 23,000 grasp attempts)
  - camera and crop checks (about 5,300)
  - a final experiment of 8,640 complete picks (up to three grasps each) on 48 objects, with four perception setups, on a light robot with an add-on GPU and an industrial robot with a built-in GPU
- **Pre-registration:**
  - The pilot and the final experiment were pre-registered: plan, tests and analysis were committed before any trial.
  - The camera and crop checks were exploratory, with dated plan changes.
  - In Phase 1, the objectives, hypotheses and two study protocols were committed before their runs.

**Results** (‡ = changed or qualified by the correction; see above).
1. **Offloading pays mostly because the robot's GPU can sleep.** ‡ (assumes retries are foreseen)
   - On the light robot, offloading gave 13% more items than running the network on the robot (95% interval 10–16%).
   - A robot that sleeps its GPU between grasps and wakes it 3.5 s before each one (retries foreseen) gets about 10% more items than one whose GPU stays awake, with no network. Against that robot, offloading added 2.6% (−0.4% to +5.5%) in the pre-registered record. ‡ With the corrected timing it is a small further gain, about 2–3% across arm speeds, every interval above zero, below the pre-registered 3% bar.
   - On the industrial robot, offloading added nothing measurable.
2. **The battery- and Wi-Fi-aware rule did not beat strong fixed choices.** Its threshold could not be set on either robot, so it never switched plans.
   - Light robot: about 8% fewer items than the best fixed choice, with every interval below zero. It gave up slightly fewer items (13% against 15%).
   - Industrial robot: no clear difference.
   - The reason: it kept the GPU awake while offloading.
3. **Diagnosis: the pilot's drop in grasp success after a failure, near the bin walls, came mostly from our own camera view and image crop.** The camera never saw the walls and the network saw only the image centre, so objects near a wall were partly out of view.
4. **Benefit: correcting the setup gave about 14% more items per shift on these 48 objects, mostly from better first grasps.** ‡ (size)
   - First-grasp success rose from 0.71 to 0.80.
   - First grasps account for about four-fifths of the gain (analysed after the results); retries account for the rest.
   - The camera, crop and wall check were changed together, so the experiment can't say which of them helped.
5. **Open simulator, data and method.** Code, raw data, frozen analyses and plans are public, including the negative results. The two shift models used give the same test outcomes.

**Limits:** simulation only; one bin, gripper and camera, and objects never start near a wall; the GPU power and wake figures come from online forum posts; the "wake 3.5 s ahead" robot assumes each grasp can be predicted that early; result 4 holds only for these 48 objects; no recharging. **Added:** the grasp timing behind the shift model is a simulated assumption, reported across arm speeds after a structural correction and a post hoc fix to GPU sleep timing; the Phase 1 report's Table 3.3, which the 12 s and 8 s are cited to, is still to be checked.

**Proposed chapters:** (1) Introduction; (2) Background; (3) Open testbed and method; (4) Phase 1: energy- and network-aware placement; (5) The pre-registered pilot, and how a camera and crop error looked like a wall problem; (6) Correcting perception on complete items; (7) When offloading pays: GPU sleep; (8) The rule-based policy against strong fixed policies (negative); (9) Discussion and limits; (10) Conclusion and future work.
