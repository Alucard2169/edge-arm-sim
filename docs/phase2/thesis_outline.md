# Thesis outline (draft for approval, 2026-12-24)

**Title (fixed):** Rule-Based Adaptive Offloading for Energy- and Network-Aware Robotic Arm Manipulation at the Edge

**Problem.** A mobile manipulator can run grasp perception on its own computer or offload it to an edge server.
- **The tempting design:** after a failed grasp, escalate to a stronger model, perhaps at the edge.
- **The question:** does a second model actually rescue a failed grasp? If not, what should decide where perception runs on a robot limited by battery and Wi-Fi?

**Research questions**

| | Question |
|---|---|
| RQ1, main (study A) | How much does a backup grasp model add after another model's failure? Is the shortfall due to shared scene difficulty or to the failed attempt changing the scene? Does first-attempt overlap predict a backup's value? |
| RQ2 (C1, reported as negative) | Does escalating to an edge model after a failure add at least 3% items per shift over the best on-robot policy? |
| RQ3, application (study B) | When does offloading pay for a battery-limited robot? Does a simple energy- and network-aware rule get within 3% of the best possible adaptive rule, without abandoning more items? |

**Contributions**
1. **A measurement of shared failures between grasp detectors in sequential retries** (RQ1). It covers six methods, splits the effect into scene difficulty and the change made by the failed attempt, and tests whether first-attempt overlap predicts backup value.
   - The principle, that coincident failures limit redundancy, is known from software reliability and ensembles. Its measurement for grasp retries was not found.
2. **A pre-registered negative result on escalation after failure** (RQ2), explained by contribution 1.
3. **An energy account of offloading** (RQ3). The gain comes from not keeping an add-on GPU awake, only while the battery ends the shift, and a simple rule captures it. This covers the boundary between battery-limited and time-limited shifts and the abandonment guardrail.
4. **From Phase 1:**
   - an a-priori fluid bound that predicts the value of battery-aware placement (F8)
   - a training-free deployment rule (F11)
   - a policy ceiling (F12)

**Chapters**
1. Introduction
2. Background: offloading and robot energy; grasp failure and retries; redundancy, ensembles and cascades (where the principle is known)
3. Testbed and methods: PyBullet cell, fork-restored scene trees, shift model, power figures and their sources, pre-registration practice
4. Phase 1: energy- and network-aware placement (F1–F12)
5. **Shared failures between grasp methods (study A; main)**
6. Escalation after failure: the pre-registered C1 pilot (negative)
7. When offloading pays: energy accounting, the simple rule, headroom (study B)
8. Discussion: simulation-only limits, forum-sourced GPU figures, no recharging, one gripper and camera; what transfers
9. Conclusion

**What each finding supports**

| Finding | Status | Supports |
|---|---|---|
| Phase 1: inference energy is negligible; the add-on GPU kept awake is the cost (F1) | Phase 1, measured in simulation | Ch. 4, 7 |
| Phase 1: a battery signal adds ≤ 2.2%; a live link reading adds nothing over a radio map (F2, F4) | **Negative**, Phase 1 | Ch. 4: simple rules suffice |
| Phase 1: fluid bound predicts battery-aware value; deployment rule near the ceiling (F8, F11, F12) | Phase 1, out of sample | Contribution 4; Ch. 4, 7 |
| Retries are hard because the scene is hard: GR-ConvNet's drop after failure is fully scene difficulty; H1 fails | Pilot, pre-registered | RQ1 motivation; Ch. 5–6 |
| Switching network, or the hand-placed grasp, after a failure does 15–23 points worse than predicted | Pilot, **exploratory** | RQ1 hypothesis S1; **confirmed or not by study A** |
| The hand-placed grasp is not an upper limit (networks succeeded in 116 of 147 states where it failed) | Pilot, exploratory | Ch. 3, 6: a measured "ceiling" is not a ceiling |
| Edge-after-failure passes only at the assumed 97.5%; industrial (a) fails at measured rates; light (a) passes mainly through offloading | Pilot, pre-registered plus post hoc | **RQ2 negative**; Ch. 6 |
| Light-robot offloading gain is GPU awake power, only while the shift ends by battery; about 3% once it ends by time | Post hoc, **exploratory** | RQ3; **confirmed or not by study B** |
| Adaptive rules add < 3% over the best fixed rule wherever the link is up ≥ 50% (abandonment cap applied) | Headroom check, **exploratory** | RQ3 (P2 of study B) |
| Edge models that could run on the laptop's CPU: none meets every criterion; Step 4 closed | Decision note | Ch. 8 (scope) |

**Negative results reported as such:** C1 (RQ2); the battery signal and the live link reading (Phase 1); the hand-placed "ceiling"; a stronger edge model with no candidate. If study A or B fails its primary tests, that is reported the same way.
