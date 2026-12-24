# Thesis outline (draft for approval; revised 2026-12-24 after the near-wall finding)

**Title (fixed):** Rule-Based Adaptive Offloading for Energy- and Network-Aware Robotic Arm Manipulation at the Edge

**Scope (owner, 2026-12-24):**
- The near-wall study (`wall_preregistration.md`) is the **final experiment**.
- After it, every result is frozen and no new direction is proposed. Other ideas are listed under future work below.
- Studies A (shared failures) and B (confirming the rule) are **dropped**.

**Update, 2026-12-24 ~21:00 IST (for the owner's decision; nothing below is changed until then):**
- **The near-wall experiment is ON HOLD** (owner). The exploratory checks on pilot seeds (`crop_wall_result.md`) found that most of the near-wall drop comes from the pilot's crop and camera view.
- **Step 3 was a go by the owner's rule,** but only just: there is room for a better grasp choice on first attempts.
- **A step-5 scorer plan** is drafted (`scorer_plan_draft.md`), not run.
- **Waiting on the owner:** RQ3, contribution 3, chapter 7 and the rows marked † below.

**Problem.** A mobile manipulator can run grasp perception on its own computer or offload it to an edge server.
- **The tempting design:** after a failed grasp, escalate to a stronger model, perhaps at the edge.
- **The question:** when does offloading pay for a robot limited by battery and Wi-Fi? And what actually limits recovery after a failed grasp?

**Research questions**

| | Question |
|---|---|
| RQ1 (C1, pre-registered; negative) | Does escalating to an edge model after a failure add at least 3% items per shift over the best on-robot policy? |
| RQ2 (pilot data; exploratory) | When does offloading pay for a battery-limited robot, and can a simple energy- and network-aware rule capture it within the abandonment limit? |
| RQ3 (final experiment; pre-registered) | After a failure, how much does ending near a bin wall lower success? Is that caused by the wall or by the failure? Which remedy pays in items per shift: retry, switch model, a stronger model, or a push executed in physics? |

**Contributions**
1. **A pre-registered negative result on escalation after failure** (RQ1).
2. **An energy account of offloading** (RQ2, exploratory).
   - The gain comes from not keeping an add-on GPU awake, and only while the battery ends the shift.
   - The headroom over the best fixed rule is small wherever the link is up at least 50% of the time.
   - A simple rule (θ = 0.75) is predicted to capture the gain within the abandonment limit.
3. **The near-wall effect after a failed grasp and its remedies** (RQ3).
   - The size of the effect and its cause, the wall or the failure.
   - The share of failures that end near a wall, reported separately and tied to bin size.
   - Items per shift for retry, switch, a stronger-model stand-in, a push with its time and energy charged, and free relocation, on two robots with the abandonment limit.
4. **From Phase 1:**
   - an a-priori fluid bound that predicts the value of battery-aware placement (F8)
   - a training-free deployment rule (F11)
   - a policy ceiling (F12)

**Chapters**
1. Introduction
2. **Background:**
   - offloading and robot energy
   - grasp failure and retries
   - grasping near bin walls and pushing for grasp access
   - redundancy and cascades
3. **Testbed and methods:**
   - the PyBullet cell, fork-restored scene trees and the shift model
   - power figures and their sources
   - pre-registration practice
4. Phase 1: energy- and network-aware placement (F1–F12)
5. Escalation after failure: the pre-registered C1 pilot (negative)
6. When offloading pays: energy accounting, headroom, the simple rule (exploratory)
7. **After a failure near a wall: cause and remedies (final experiment)**
8. **Discussion:**
   - simulation-only limits
   - one 30 × 30 cm bin, with objects that never start near a wall
   - forum-sourced GPU figures
   - no recharging
   - one gripper and camera
   - what transfers
9. Conclusion and future work

**What each finding supports**

| Finding | Status | Supports |
|---|---|---|
| Phase 1: inference energy is negligible; the add-on GPU kept awake is the cost (F1) | Phase 1, measured in simulation | Ch. 4, 6 |
| Phase 1: a battery signal adds ≤ 2.2%; a live link reading adds nothing over a radio map (F2, F4) | **Negative**, Phase 1 | Ch. 4: simple rules suffice |
| Phase 1: the fluid bound predicts battery-aware value; the deployment rule is near the ceiling (F8, F11, F12) | Phase 1, out of sample | Contribution 4; Ch. 4, 6 |
| Success after a failure is far below first-attempt success (H1 fails). GR-ConvNet matches its scene-difficulty prediction **only on average**: −16 points near a wall, +21 away (**corrected 2026-12-24**) | Pilot pre-registered; split post hoc | Ch. 5, 7 |
| † The drop after a failure is concentrated near the walls: −36 points within 50 mm (40% of states), −4 points elsewhere. Not explained by corners, tilt, failure type, distance moved or initial difficulty. **Mostly the pilot's crop and camera view:** with the fixes the remaining drop can't be told from zero (`crop_wall_result.md`) | Pilot, **exploratory** (q6, q8) | RQ3; final experiment on hold |
| † Switching network, or the hand-placed grasp, after a failure does 15–23 points worse than predicted, mostly near the walls (pilot perception setup) | Pilot, **exploratory** | Ch. 5, 7 |
| The hand-placed grasp is a reference, not a strict upper limit: where its single (deterministic) try failed, the networks still succeeded 0.30 per try (1,050 / 3,528) after failure; per try it is better on average (0.612 against 0.34–0.50). *Corrected 2026-12-24: the earlier "116 of 147 states" compared any success in 24 tries with 1 try* | Pilot, exploratory | Ch. 3, 5 |
| Edge-after-failure passes only at the assumed 97.5%; industrial (a) fails at measured rates; light (a) passes mainly through offloading | Pilot, pre-registered plus post hoc | **RQ1 negative**; Ch. 5 |
| Light-robot offloading gain is GPU awake power, only while the shift ends by battery; about 3% once it ends by time | Post hoc, **exploratory** | RQ2; Ch. 6 |
| Adaptive rules add < 3% over the best fixed rule wherever the link is up ≥ 50% (abandonment cap applied) | Headroom check, **exploratory** | RQ2; Ch. 6 |
| The rule (θ = 0.75) is predicted to gain +11.4% / +15.2% at 75% / 95% availability on 8 h battery-limited shifts, within the cap | Pilot data, **exploratory** (q5); confirmation dropped | RQ2; Ch. 6 |
| † At the pilot's 40% near-wall share, pushing gains < 3% even at no cost (+2.7% light, +2.5% industrial). A stronger-model stand-in gains +4.6% to +5.0%. With the fixed setup, the stand-in gains nothing on retries (−1.1% / −1.0%) | Pilot data, **exploratory** (q6b, q8b) | RQ3 predictions; final experiment on hold |
| Edge models that could run on the laptop's CPU: none meets every criterion; Step 4 closed | Decision note | Ch. 8 (scope) |
| Crop, camera and wall checks: the fixes add +0.385 [+0.271, +0.496] near-wall success on retries and +6.5% / +6.0% items per shift used on retries; first attempts +0.055 (can't tell). Room for a better first-attempt grasp choice: +10.3 points [+4.2, +17.4] (go by the rule, by one run of 400) | Exploratory, pilot seeds (q8) | † Ch. 7 or 8, owner to decide |

**Negative results reported as such:**
- C1 (RQ1)
- the battery signal and the live link reading (Phase 1)
- the hand-placed "ceiling"
- a stronger edge model with no candidate
- if the final experiment's push does not reach +3%, as predicted

**Future work** (not proposed for this thesis; listed only)
1. Shared failures between grasp methods: the dropped study A. How much a backup model adds after another model's failure, across six methods; whether first-attempt overlap predicts backup value.
2. Confirming the energy- and network-aware rule on new placements: the dropped study B, including the loss cases (congested link, upload energy, compression).
3. Other bins and clutter. Measure the near-wall share and the push's value in larger bins (for example 60 × 40 cm, where §5 of `wall_effect_result.md` only estimates the share) and with several objects per bin.
4. Objects that start near walls in normal operation, and corner-specific handling.
5. Other grippers near walls (suction, multi-mode), and learned push policies in place of the scripted push.
6. A stronger grasp model that could run at the edge, if one meets the decision note's criteria. The hand-placed stand-in suggests about +5% items per shift.
7. Real-robot validation: Jetson power measured on hardware, a real Wi-Fi link, and in-shift recharging.
8. Fleets sharing one edge server and one link.
