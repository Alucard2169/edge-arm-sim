# Thesis outline: PROPOSED

**Status: proposed.** It stays proposed until the owner's guide approves it.
- Rewritten 2026-12-25, after the final experiment, around the owner's four contributions.
- **All results are frozen.** No new trials, rules or directions.
- **Earlier version:** git history of this file, up to `4e79ef7`.
- **Every number used below, with its source and type:** `thesis_numbers.md`. The types are confirmatory, descriptive or post hoc.

**Title (fixed):** Rule-Based Adaptive Offloading for Energy- and Network-Aware Robotic Arm Manipulation at the Edge

## Abstract (draft)

A mobile robot arm that picks objects can run its grasp-detection network on its own computer or offload it over Wi-Fi to an edge server. We built an open PyBullet simulator of such a robot and asked three questions:
- when offloading pays
- whether a simple energy- and network-aware rule beats strong fixed policies
- what limits recovery after a failed grasp

Results were measured on two robot profiles as items delivered per 8 h shift, with abandoned items capped. The pilot and the final experiment were pre-registered before their trials. The camera, crop and wall checks between them were exploratory, with dated plan changes.

**When offloading pays.** On a light robot whose grasp network needs an add-on GPU, offloading delivered 13.0% more items than the same perception on the robot (95% interval +9.7% to +16.2%).
- Most of that gain is the add-on GPU being allowed to sleep. In the shift model, letting the GPU sleep between uses is worth +10.2% on its own (post hoc).
- Against on-robot perception whose GPU sleeps between uses and is woken 3.5 s ahead (pre-wake), offloading gained only +2.6% (−0.4% to +5.5%).
- On an industrial robot with an integrated GPU, it gained +0.2% (−2.4% to +2.7%).

**The rule-based policy was negative.**
- Its availability threshold was undefined on both robots, so it never switched plans.
- On the light robot it delivered about 8% fewer items than the best fixed policy, with every reported interval below 0. The reason: it kept the GPU awake while offloading.
- On the industrial robot there was no clear difference.

**Diagnosis: a perception-setup error looked like a retry and wall problem.** In the pre-registered pilot, success after a failed grasp fell far below first-attempt success, mostly near the bin walls. The cause was mostly the pilot's own camera view and image crop: objects near a wall were partly out of view.

**Benefit of correcting it.** Correcting the setup (centred crop, raised camera and wall check, changed together) raised items per shift by 14.4% (light) and 14.3% (industrial) on the 48 test objects.
- Most of the gain came from better first grasps: success rose from 0.71 to 0.80. In a post hoc split, first grasps account for about 81% of the gain.
- A smaller part came from retries.
- Because the three changes were made together, the experiment can't show which of them improved first grasps.

The simulator, data, frozen analyses and pre-registrations are public.

## Problem

A mobile manipulator limited by battery and Wi-Fi must decide where to run grasp perception: on its own computer, possibly with an add-on GPU, or on an edge server.
- **The tempting designs:**
  - offload whenever the link is up
  - escalate to a stronger model after a failed grasp
  - adapt the choice to battery and link with a rule
- **The questions:** which of these pay, by how much, and why.

## Research questions

| | Question | Contribution |
|---|---|---|
| RQ1 | When does offloading grasp perception pay for a battery- and Wi-Fi-limited mobile manipulator, and how much of its gain comes from letting an on-robot GPU sleep? | a |
| RQ2 | Does a simple rule-based energy- and network-aware offloading policy deliver more than strong fixed policies? | b |
| RQ3 | What limited recovery after a failed grasp in the pre-registered pilot, and what is correcting it worth on complete items? | c |
| — | Can the whole study be rerun and checked from public code, data and pre-registrations? | d |

## Contributions

### a. When offloading pays off: most of its gain here comes from GPU sleep (RQ1)

**Final experiment, confirmatory** (T2-light, objects resampled; Holm family of 3, coverage-corrected):
- Light robot: O vs e +13.0% (+9.7, +16.2) and O vs L +16.2% (+8.0, +24.3). **Passes.**
- **Beside it, always: O vs e with pre-wake: +2.6% (−0.4, +5.5).** Offloading's gain depends on the on-robot GPU staying awake.

**Final experiment, descriptive:**
- Industrial robot (integrated GPU, no gating): O vs e +0.2% (−2.4, +2.7).
- GPU power grid (pre-registered sensitivity): O vs e ranges from +1.9% to +21.4%.
  - Against e with pre-wake, O reaches 3% with an interval above 0 only at 10 W awake with 0.5–1.1 W asleep.

**Post hoc, from existing data:**
- **e with pre-wake against e awake: +10.2% (+10.1, +10.3).** Across the GPU grid it ranges from +1.7% to +16.3%.
  - This is a shift-model result. It assumes the robot predicts each perception 3.5 s ahead.
- **The ideal rule against e with pre-wake** (offload when the link is up; perfect pre-wake only when it is down; all scenes): +1.3%, +2.1% and +2.6% at 50%, 75% and 95% availability. Every interval includes 0.
  - It is a reference, not a proposed method.
- **Reading:** letting the GPU sleep is worth about 10% on its own. Offloading on top of it adds about 1–3%, an amount these data can't tell from zero.

**Supporting earlier work:**
- Phase 1 (F1, F3, F8, F10, F11): inference energy is negligible; the cost is an add-on GPU kept awake. A battery signal adds at most about 2%. A training-free deployment rule comes within 2% of the best table.
- Pilot (post hoc): the light-robot offloading gain is GPU awake power, only while the battery ends the shift. It is about 3% once the shift ends by time.

### b. A rule-based policy tested against strong fixed policies: a negative result (RQ2)

**The rule:**
- link up → offload
- link down, time-limited shift → e with the GPU awake
- link down, battery-limited shift → GG-CNN2 with the GPU asleep if availability ≥ θ, otherwise e awake

**Final experiment, pre-registered secondary analysis.** It is reported as a main finding of the thesis, not only as "secondary".
- **θ was undefined on both robots.** The rule's battery-limited branch (offload when up, GG-CNN2 when down) had to abandon no more than the cap minus the margin on the selection half. That means at most e-e-e's own 13.2%: the cap is +1 point and the margin is at least 1 point.
  - It abandoned 15.8–17.5% (post hoc explanation, selection half). Offloading alone abandons 15.7% there.
  - So the rule never switched plans and always ran its time-limited table: offload when up, e with the GPU awake when down.
- **Light robot, 8 h, evaluation half: about 8% fewer items than the best fixed policy, with all reported intervals below 0.**

  | Availability | Rule vs best fixed (on-robot e-L with pre-wake) | Rule vs e-e-e with pre-wake | Abandoned: rule / best fixed / e-e-e with pre-wake |
  |---|---|---|---|
  | 0.5 | −8.7% (−12.2, −5.7) | −8.1% (−9.9, −6.3) | 13.3% / 15.3% / 14.1% |
  | 0.75 | −8.1% (−12.2, −4.5) | −7.5% (−10.3, −4.8) | 12.9% / 15.3% / 14.1% |
  | 0.95 | −7.6% (−12.4, −3.4) | −7.0% (−10.6, −3.7) | 12.6% / 15.3% / 14.1% |

  - The best fixed policy (e then L, two attempts) abandons more items than the rule on the evaluation half (15.3% against 12.6–13.3%). It was chosen on the selection half under the cap.
- **Industrial robot, 8 h: no clear difference.** Rule vs best fixed (on-robot e-L, GPU awake):
  - +0.6% (−3.0, +3.6) at availability 0.5
  - +1.2% (−3.0, +4.9) at 0.75
  - +1.8% (−3.1, +6.1) at 0.95
  - Abandoned: rule 12.6–13.3%, best fixed 15.3%.
- **Light robot, 4 h (time-limited):** the rule is +0.1% to +1.9% against the best fixed policy. No intervals were pre-registered for 4 h.
- **The reason: the rule kept the GPU awake while offloading.** Its link-down branch uses e with the GPU awake, so on a battery-limited shift it pays the awake power all shift. That is the cost contribution (a) identifies.
- **The pilot's prediction did not carry over.** On the pilot setup, the rule was predicted to gain +11.4% and +15.2% over H-H-H at 75% and 95% availability. With the corrected setup's rates, GG-CNN2's branch is never safe.
- **Post hoc** (table P1 below, all scenes):
  - The rule equals e awake at every availability (−0.1%), and is −9.3% against e with pre-wake.
  - Even the ideal rule, a reference only, gains just +1.3% to +2.7% over e with pre-wake, with every interval including 0.
- **Supporting, pilot data, post hoc (headroom check):** adaptive rules add less than 3% over the best fixed rule wherever the link is up at least half the time.

### c. A camera and crop error looked like a retry and wall problem: the diagnosis, and the measured effect of correcting it (RQ3)

These are **two separate findings**. The benefit (c2) is not a near-wall retry fix.
- Most of it is on first attempts, where objects start at least 70 mm from every wall.

#### c1. Diagnosis: the pilot's near-wall retry drop came mostly from the camera view and crop

**Pilot, pre-registered (C1; negative), on the pilot setup:**
- Escalating to an edge model after a failure passes only at an assumed 97.5% edge success.
- Success after a failure is far below first-attempt success: GR-ConvNet 0.402 against 0.731. H1 fails.

**Pilot, exploratory (post hoc; dated plan changes in `crop_wall_checks_plan.md`):**
- The drop after a failure is concentrated near the walls: −36 points within 50 mm, −4 points elsewhere.
- **The cause was mostly the perception setup.**
  - The camera at 0.40 m never saw the walls, and GR-ConvNet saw only the central 224 × 224 crop.
  - In 129 of 152 near-wall states the object's centre was beyond the crop; in 145, part of the object was outside the image.
- On pilot post-failure states, a crop centred on the object, a raised camera (0.495 m) and a wall check raised near-wall success by +0.385 (+0.271, +0.496). The remaining near-wall drop can't be told from zero: −0.082 (−0.224, +0.076).
- **On pilot first attempts the same checks could not detect a gain:** +0.055 (−0.051, +0.172).

**What this changes:** the pilot's after-failure results (retries, switching, masking, hand-placed comparisons, offloading after failure, the q5 rule predictions, the near-wall analysis) apply only to the pilot's perception setup. The frozen numbers stay.

#### c2. Benefit: correcting the setup gave about 14% more items on these 48 objects, mostly from better first grasps

**Final experiment, confirmatory (T1, e vs a):**
- This is the effect of correcting our own setup, not a new method.
- Inference is conditional on the 48 objects, and the claim is limited to them. This choice was made after seeing the power calculation and before any trial.

| Robot | Gain | Objects fixed | Objects resampled | Abandonment change | Result |
|---|---|---|---|---|---|
| Light | +14.4% | +10.9 to +17.9 | +6.1 to +23.0 | −6.5 points | passes |
| Industrial | +14.3% | +11.0 to +17.6 | +6.3 to +22.7 | −6.5 points | passes |

**Where the gain comes from (post hoc split, shift model; table P3 below).** e's rates are swapped into a's policy for the first attempt only, retries only, or both. Light robot:

| Swap | Gain | Objects fixed | Objects resampled |
|---|---|---|---|
| First attempt only | +12.3% | +9.1 to +15.6 | +4.6 to +20.4 |
| Retries only | +3.5% | +1.4 to +5.6 | −0.1 to +8.1 |
| Both (= T1) | +14.4% | +10.9 to +17.9 | +6.1 to +23.0 |

- The industrial robot is almost the same: +12.3%, +3.4% and +14.3%.
- **First grasps account for about 81% of the gain**, averaged over both swap orders: light 80.8% (objects fixed 70–92%; objects resampled 58–101%), industrial 81.3%.
- **Measured rates:**
  - First-attempt success rose from 0.709 to 0.804.
  - Attempt-2 success rose from 0.373 to 0.525, but few items reach a retry: 402 of 2,160 for a and 219 for e.
- **The retry part is not a clean measure of better retry perception.** It mixes better perception with different leftover states, because each setup retries from its own failures.
- **The final experiment changed the crop, the camera height and the wall check together.** It can't show which of them improved first grasps.

**Final experiment, descriptive:**
- e beats a on 35 of 48 objects and loses on 9 (scissors 0.91 → 0.60, EGAD G0 0.76 → 0.51).
- Near-wall share of retriable failures: a 48%, e 35%.

### d. Open simulator, data and pre-registered method

**Code:** PyBullet cell (xArm 6, parallel gripper, bin), shift models, frozen analysis scripts.

**Data:**
- the pilot: 22,955 rows
- crop and wall checks: 5,341 rows
- the final experiment: 8,640 complete items, every attempt row
- quiet-CPU timing

**What was pre-registered:**
- the pilot (`preregistration.md` v0.4 with addenda) and the final experiment (`final_preregistration.md`), each committed and frozen before its trials
- **not** the crop, camera and wall checks: they were exploratory on pilot seeds, with dated plan changes (`crop_wall_checks_plan.md`)
- Phase 1, as the repository records it:
  - the objective and hypotheses (`docs/objective.md`) were written before any P0-2 to P0-5 result
  - the grasp measurement (`docs/p1-2_scale_study.md`) and the bound validation (`docs/p22_bound_validation.md`) had protocols committed before their runs. The bound hypothesis H2c itself was added after earlier results.
  - no advance protocol is recorded for the P3 studies. The deployment rule's first step was added after a first run.

**Pre-registrations, frozen commits and decision trail:**
- `preregistration.md` with addenda, and `final_preregistration.md`
- `FROZEN_COMMIT.md`
- `HANDOFF.md`, newest first

**Checks of the method:**
- Closed forms are checked against Monte Carlo within 0.5%.
- Stage 0 reproduced the pilot's grasps 20 of 20.
- Shift-model check (added after the freeze, before final results were seen):
  - The new model reproduces the frozen pilot within 0.8% (items) and 1.0 point (gains).
  - The pilot's frozen simulator gives the same pass/fail on all three final tests.

**Limits of openness:** simulation only. GPU figures come from forum posts.

## Post hoc results (labelled; from existing data; added 2026-12-25)

**POST HOC.** These were computed after the results were frozen, with the frozen shift model, from the final experiment's data only.
- Script: `scripts/q10d_posthoc_tables.py`. Output: `results/q10-posthoc/posthoc_tables.json`.
- Nothing here is a test or a proposed method.

**P1. Light robot, 8 h shift, mean outage 5 s.**
- All 2,160 scenes; 95% intervals with objects resampled, B = 10,000.
- Abandonment is beside every row; it differs from e with pre-wake by +0.2 to +0.5 points.

| Availability | Policy | Items per shift (95%) | Abandoned | vs e with pre-wake | vs e awake | Attempts over 1 s |
|---|---|---|---|---|---|---|
| 50% | the rule (GPU awake) | 621 (563–670) | 13.9% | −9.3% (−10.6, −8.0) | −0.1% (−1.6, +1.4) | 0 |
| | offloading, on-demand wake | 636 (575–688) | 13.9% | −7.1% (−8.6, −5.7) | +2.4% (+0.7, +3.9) | **49.9%: breaks the 5% limit** |
| | ideal rule (reference only) | 694 (629–748) | 13.9% | +1.3% (−0.2, +2.8) | +11.7% (+10.0, +13.3) | 0 |
| 75% | the rule | 621 (562–671) | 14.0% | −9.3% (−11.3, −7.4) | −0.1% (−2.3, +2.1) | 0 |
| | offloading, on-demand wake | 668 (604–723) | 14.0% | −2.4% (−4.6, −0.3) | +7.5% (+5.1, +9.9) | **24.9%: breaks the limit** |
| | ideal rule | 699 (632–755) | 14.0% | +2.1% (−0.2, +4.2) | +12.4% (+9.9, +14.9) | 0 |
| 95% | the rule | 621 (561–672) | 14.1% | −9.3% (−11.9, −6.8) | −0.1% (−2.9, +2.6) | 0 |
| | offloading, on-demand wake | 696 (629–754) | 14.1% | +1.7% (−1.2, +4.5) | +12.0% (+8.8, +15.1) | 4.9% |
| | ideal rule | 702 (635–760) | 14.1% | +2.6% (−0.3, +5.4) | +13.1% (+9.8, +16.1) | 0 |
| 99.1% | the rule | 621 (561–672) | 14.1% | −9.3% (−12.0, −6.7) | −0.1% (−3.1, +2.7) | 0 |
| | offloading, on-demand wake (= the main O) | 702 (634–761) | 14.1% | +2.6% (−0.5, +5.5) | +13.0% (+9.6, +16.2) | 0.9% |
| | ideal rule | 703 (635–762) | 14.1% | +2.7% (−0.3, +5.6) | +13.2% (+9.8, +16.4) | 0 |
| any | e awake | 621 (566–669) | 13.7% | −9.2% | — | 0 |
| any | e with pre-wake | 685 (623–737) | 13.7% | — | +10.2% (+10.1, +10.3) | 0 |

- **The rule equals e awake** at every availability (−0.1%). Offloading changes nothing while the GPU stays awake, because O and e succeed about equally often. That is the reason for its −9% against e with pre-wake.
- **The ideal rule** offloads when the link is up and uses e with perfect pre-wake only when it is down. It gains +1.3%, +2.1% and +2.6% over e with pre-wake at 50%, 75% and 95%, and every interval includes 0. These agree with the outside check.
  - It is a post hoc reference, not a proposed method.
  - It assumes the robot knows 3.5 s ahead that it will perceive on the robot.
- **Offloading with on-demand wake breaks the latency limit** at 50% and 75% availability: each link-down attempt waits 3.5 s for the GPU.
- **On the evaluation half only** (odd placement seeds, the half the rule comparison used), O does better than on all scenes:
  - the ideal rule vs e with pre-wake: +2.7% (+0.6, +4.8), +4.1% (+1.0, +7.3), +5.3% (+1.2, +9.3) and +5.5% (+1.3, +9.7)
  - the rule vs e with pre-wake: −8.1%, −7.5%, −7.0% and −6.9%. These are the frozen rule comparison's values.
  - **The all-scene panel is the primary post hoc estimate:** twice the data, as in the main analysis. The difference between the halves shows how uncertain this small margin is.

**P3. Split of T1 (e vs a) in the shift model** (`results/q10-posthoc/posthoc_t1_split.json`; B = 50,000 with the main analysis's weights).
- e's rates and CPU work are swapped into a's policy (GPU awake) for the first attempt only (e-a-a), for retries only (a-e-e), or for both (e-e-e).

| Robot | Swap | Gain (objects fixed; objects resampled) | Abandonment change |
|---|---|---|---|
| Light | First only | +12.3% (+9.1, +15.6; +4.6, +20.4) | −5.4 points |
| Light | Retries only | +3.5% (+1.4, +5.6; −0.1, +8.1) | −1.9 points |
| Light | Both | +14.4% (+10.9, +17.9; +6.1, +23.0) | −6.5 points |
| Industrial | First only | +12.3% (+9.2, +15.5; +4.7, +20.3) | −5.4 points |
| Industrial | Retries only | +3.4% (+1.4, +5.3; +0.0, +7.7) | −1.9 points |
| Industrial | Both | +14.3% (+11.0, +17.6; +6.3, +22.7) | −6.5 points |

- **First-attempt share**, averaged over both swap orders: light 80.8% (objects fixed 70.0–91.9%; objects resampled 58.2–100.8%); industrial 81.3% (71.1–91.6%; 60.1–99.7%).
- These agree with the outside check: light, objects fixed, +12.3% (9.0 to 15.6), +3.5% (1.4 to 5.5) and +14.4% (10.9 to 17.8); about 81%.
- **The parts add to more than the total** (12.3 + 3.5 > 14.4). With better first grasps, fewer items need a retry, so better retries matter less.
- **The retry part mixes better perception with different leftover states,** because each setup retries from its own failures [A].
- **The crop, camera and wall check were changed together,** so the split can't show which of them improved first grasps.

**P2. e with pre-wake against e awake (light robot).**
- **Main GPU figures:** **+10.2%**; 95% interval +10.1% to +10.3% (objects resampled, B = 50,000). The interval is narrow because both use e's same rates; only the power differs.
- Items: 685 against 621. Abandonment is equal (13.7%). No attempt is over 1 s.
- GPU grid (B = 2,000):

  | Awake \ asleep | 0.5 W | 1.1 W | 3 W |
  |---|---|---|---|
  | 4 W | +6.2% | +5.1% | +1.7% |
  | 7 W | +11.3% | **+10.2%** | +6.7% |
  | 10 W | +16.3% | +15.1% | +11.5% |

  Every interval is within ±0.2 points.
- **Sleep entry** 0 / 0.5 / 2 s: +10.5% / +10.2% / +9.1%.
- **This is a shift-model result.** No pre-wake was run in physics. It assumes the robot predicts each perception 3.5 s ahead and wakes the GPU during the motion before it. The 7 W, 1.1 W and 3.5 s figures come from forum posts.

## Results chapter summary (for chapters 5–8)

1. **Offloading** (RQ1): +13.0% over e on the light robot. **Beside it, always:** +2.6% (−0.4, +5.5) over e with pre-wake. Offloading's gain depends on the on-robot GPU staying awake. On the industrial robot: +0.2%.
2. **The rule** (RQ2): θ undefined on both robots; it never switched plans.
   - Light robot: about 8% fewer items than the best fixed policy, all intervals below 0. It abandons fewer items: 12.6–13.3% against 15.3%.
   - Industrial robot: no clear difference.
   - The reason: the GPU stayed awake while offloading.
3. **Perception setup** (RQ3): two findings.
   - **Diagnosis (exploratory):** the pilot's near-wall retry drop came mostly from the camera view and crop.
   - **Benefit (T1, confirmatory):** +14.4% / +14.3% items per shift on the 48 objects (objects resampled +6.1 to +23.0 and +6.3 to +22.7), with abandonment −6.5 points.
     - It comes mostly from better first grasps (success 0.71 → 0.80; about 81% of the gain, post hoc), with a smaller part from retries.
     - The crop, camera and wall check were changed together.
4. **The pre-registered pilot (C1):** negative on its own setup. Its after-failure findings apply only to that setup.

## Conclusions (draft)

1. **Offloading pays on a battery-limited robot mainly because it lets an add-on GPU sleep.** A robot that sleeps its GPU between perceptions keeps most of that gain without a network. Offloading then adds +2.6% (−0.4, +5.5). With an integrated GPU, offloading adds nothing measurable.
2. **The simple rule-based policy did not beat strong fixed policies.**
   - On the light robot it lost about 8%, with every interval below 0. On the industrial robot there was no clear difference.
   - Its threshold was undefined on both robots, so it never switched plans, and its link-down branch kept the GPU awake while offloading.
   - It abandons fewer items than the best fixed policy (12.6–13.3% against 15.3%).
3. **Our own pilot's camera view and crop made a perception problem look like a retry-near-the-wall problem** (diagnosis). Claims about recovery after failure made on the pilot setup do not transfer.
4. **Correcting the setup is worth about 14% items per shift on these 48 objects** (benefit).
   - It comes mostly through better first grasps (about 81%, post hoc), with a smaller part from retries.
   - Which of the three changes improved first grasps can't be told, because they were made together.
5. **Pre-registration of the pilot and the final experiment, frozen analyses and public data made these findings checkable,** including the negative ones.

## Chapters (proposed)

1. **Introduction:** the problem, RQ1–RQ3, contributions a–d.
2. **Background:**
   - offloading and robot energy
   - GPU power gating
   - grasp detection (GR-ConvNet, GG-CNN2)
   - grasp failure and retries
   - pre-registration in robotics
3. **Open testbed and method (d):**
   - the PyBullet cell and complete items
   - the two shift models, with the model check
   - power figures and their sources
   - pre-registration, freezing and the decision trail
4. **Phase 1: energy- and network-aware placement (a, background).** F1–F12. Inference energy is negligible; the add-on GPU is the cost; simple rules suffice.
5. **The pre-registered escalation pilot (C1, negative), and how a camera and crop error looked like a retry and wall problem (c1, diagnosis).**
   - The pilot's tests, the near-wall drop, the crop flaw, and the crop, camera and wall checks.
   - The step-3 grasp-choice check and the scorer screen as development notes.
6. **Correcting perception on complete items: about 14%, mostly from better first grasps (c2, final experiment T1, with the post hoc split).**
7. **When offloading pays: GPU sleep and the pre-wake baseline (a, final experiment T2).** Includes:
   - the GPU grid and sleep entry
   - the industrial robot
   - e with pre-wake against e awake (post hoc)
   - the model check
8. **The rule-based policy against strong fixed policies (b, negative).**
   - θ, the comparisons with abandonment, and the reason.
   - The pilot's predictions and the headroom check.
   - The post hoc table with the ideal rule as a reference only.
9. **Discussion:**
   - simulation-only limits
   - one bin, one gripper and one camera
   - objects that never start near a wall
   - forum-sourced GPU figures
   - pre-wake's prediction assumption
   - no recharging
   - T1 limited to 48 objects
   - the crop, camera and wall check changed together, so which of them improved first grasps can't be told
   - mixed items assumed to keep each method's own rates
   - what transfers
10. **Conclusion and future work.**

## Negative results reported as such

- C1, escalation after failure (pilot setup)
- the rule-based policy against strong fixed policies (final experiment)
- offloading against e with pre-wake (+2.6%, interval includes 0)
- offloading on the industrial robot (+0.2%)
- Phase 1: the battery signal and the live link reading
- the hand-placed "ceiling"
- no edge-model candidate (decision note)
- the scorer screen (no-go)

## Future work (listed only; not proposed for this thesis)

1. Shared failures between grasp methods (the dropped study A).
2. Confirming an energy- and network-aware rule whose link-down branch lets the GPU sleep, on new placements (the dropped study B).
3. Other bins, clutter, and objects that start near walls.
4. Other grippers near walls, and learned push policies.
5. A stronger grasp model that could run at the edge.
6. Real-robot validation:
   - Jetson power and wake time measured on hardware
   - whether perceptions can be predicted 3.5 s ahead for pre-wake
   - a real Wi-Fi link
   - in-shift recharging
7. Fleets sharing one edge server and one link.
8. The dropped near-wall study, under a setup that sees the walls.
9. A learned grasp scorer that re-ranks the network's candidates.
   - A small screen did not show enough gain to justify a full test.
   - Step 3 found room on first attempts: +10.3 points (+4.2, +17.4).
