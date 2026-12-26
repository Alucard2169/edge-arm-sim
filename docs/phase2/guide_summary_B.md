# Thesis summary for the guide (one page): DRAFT with a timing correction

**Title:** Rule-Based Adaptive Offloading for Energy- and Network-Aware Robotic Arm Manipulation at the Edge
**Status:** draft, 26 December 2026, post hoc. It replaces nothing yet: `guide_summary.md` is unchanged until the owner
approves this draft.

## Correction (post hoc, 26 December 2026)

> **Under review (post hoc modelling fix in progress).**
> - **The problem:** at the fastest arm speed, the frozen pre-wake timing rule makes every pre-woken grasp wait 1.43 s,
>   which is over the 1 s limit.
> - **What this draft therefore omits:** results at that arm speed for pre-wake, and for the rule against the best
>   fixed choice. In particular, it makes no claim that the rule ties there.
> - **What happens next:** they will be replaced once the per-attempt timing fix is rerun.
1. **The record.** The results in the summary below are the pre-registered record. They were computed once with the
   frozen time model and are reported unchanged.
2. **A structural correction.**
   - The time each grasp takes in the shift model was set from an earlier simulated cycle of 12 s. That cycle
     included two 4 s drives to deliver the object.
   - Stretching every attempt to match it charged failed grasps part of a delivery drive too.
   - Corrected: the 8 s drive is charged to successful picks only.
3. **The arm-speed range.**
   - How fast the arm moves is an assumption. The xArm 6 is rated up to 180°/s per joint, and the simulator moves
     at about two-thirds of that.
   - The corrected model is therefore reported across arm speeds from the arm's rated maximum to the frozen model's
     implied speed (arm motion 0.64× to 2.57× the simulator's), not at one value.

**What holds across the whole range:**
- all three confirmatory tests still pass;
- offloading still gives about 13% more items than an always-awake GPU on the light robot, and nothing measurable on
  the industrial robot;
- the rule's threshold still cannot be set;
- the setup correction still helps, mostly through first grasps.

**What depends on arm speed** (corrected model, 95% intervals with objects resampled):

| Claim | Pre-registered record | Corrected, across arm speeds |
|---|---|---|
| Setup correction (camera, crop, wall check), light / industrial | +14.4% / +14.3% | +7.1% to +10.5% / +7.0% to +13.6%; test passes throughout |
| GPU sleep with wake 3.5 s ahead vs GPU always awake, light | +10.2% | +7.3% to +10.7% at arm speeds from the simulator's down to the slowest; fastest arm under review |
| Offloading vs the GPU-sleeping robot, light | +2.6% (−0.4 to +5.5) | +5.3% at the simulator's arm speed; +2.3% to +2.6% at slower ones; fastest arm under review |
| The same, if retries cannot be foreseen but no grasp waits more than 1 s | +5.0% (+1.9 to +8.0) | +4.3% to +7.9%, every interval above 0, at the simulator's speed and slower; fastest arm under review |
| Rule vs best fixed choice, light | −7.6% to −8.7%, all intervals below 0 | −5.6% to −9.1%, intervals below 0, at the simulator's speed and slower; fastest arm under review |

**Reading:**
- "Offloading pays mostly because the GPU can sleep" holds only if the robot foresees every retry, and only at the
  slower arm speeds checked so far.
- With retries that cannot be foreseen, offloading keeps a gain of its own at every arm speed checked so far.
- The fastest arm speed is under review.

Details: `time_check.md` (the sources of the 12 s and 8 s), `time_check_sweep.md` and `thesis_numbers_B.md`.

---

## The summary as pre-registered (unchanged text; numbers are the frozen record)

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

**Results** (‡ = depends on arm speed after the correction; see above).
1. **Offloading pays mostly because the robot's GPU can sleep.** ‡
   - On the light robot, offloading gave 13% more items than running the network on the robot (95% interval 10–16%).
   - A robot that sleeps its GPU between grasps and wakes it 3.5 s before each one gets about 10% more items than one whose GPU stays awake, with no network. ‡ Against that robot, offloading added only 2.6%, which the data can't tell from zero (−0.4% to +5.5%). ‡
   - On the industrial robot, offloading added nothing measurable.
2. **The battery- and Wi-Fi-aware rule did not beat strong fixed choices.** Its threshold could not be set on either robot, so it never switched plans.
   - Light robot: about 8% fewer items than the best fixed choice, with every interval below zero. ‡ It gave up slightly fewer items (13% against 15%).
   - Industrial robot: no clear difference.
   - The reason: it kept the GPU awake while offloading.
3. **Diagnosis: the pilot's drop in grasp success after a failure, near the bin walls, came mostly from our own camera view and image crop.** The camera never saw the walls and the network saw only the image centre, so objects near a wall were partly out of view.
4. **Benefit: correcting the setup gave about 14% more items per shift on these 48 objects, mostly from better first grasps.** ‡ (size)
   - First-grasp success rose from 0.71 to 0.80.
   - First grasps account for about four-fifths of the gain (analysed after the results); retries account for the rest.
   - The camera, crop and wall check were changed together, so the experiment can't say which of them helped.
5. **Open simulator, data and method.** Code, raw data, frozen analyses and plans are public, including the negative results. The two shift models used give the same test outcomes.

**Limits:** simulation only; one bin, gripper and camera, and objects never start near a wall; the GPU power and wake figures come from online forum posts; the "wake 3.5 s ahead" robot assumes each grasp can be predicted that early; result 4 holds only for these 48 objects; no recharging. **Added:** the grasp timing behind the shift model is a simulated assumption, reported across arm speeds; the Phase 1 report's Table 3.3, which the 12 s and 8 s are cited to, is still to be checked.

**Proposed chapters:** (1) Introduction; (2) Background; (3) Open testbed and method; (4) Phase 1: energy- and network-aware placement; (5) The pre-registered pilot, and how a camera and crop error looked like a wall problem; (6) Correcting perception on complete items; (7) When offloading pays: GPU sleep; (8) The rule-based policy against strong fixed policies (negative); (9) Discussion and limits; (10) Conclusion and future work.
