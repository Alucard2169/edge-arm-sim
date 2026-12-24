# Phase 2 Step 3 pilot: status

Updated 2026-12-24, after the headroom check. **Step 3 is finished, and work has stopped for the owner. Step 4 has not been started. No new direction is proposed.**

- **Trials.** All are finished. The last trial ended at 12:42:26 IST; 0 scene errors and 8 error rows, which are counted as lost.
- **Frozen analysis `9f8628b`** (the main result). It ran once, from 12:45:02 to 13:00:12 IST. Output: `results/q3-analysis-9f8628b/`.
- **Report:** `docs/phase2/pilot_report.md`.
  - **Gate.** All four tests pass only when the edge model is assumed to succeed at 97.5% after failures. At the measured rates, industrial (a) fails, with or without EGAD E0.
  - **Light robot's (a) pass.** It comes mostly from offloading GR-ConvNet's first attempt (O), not from the edge model after failures (§3.6).
  - **O's gain.** Over HHH it is mostly GPU power; over L-L-L, mostly grasp success (§3.8).
  - **When it shrinks.** O's gain falls to about 3–8% when R becomes a GR-ConvNet policy, which happens when the GPU's awake power is low or the shift ends by time (§3.9, §3.10).
  - **Battery.** Both robots' shifts end by battery. Recharging during the shift is not modelled.
  - **EGAD E0** changes the ceiling gains by only 1.8–3.4 points (§3.11). An earlier claim that it adds a large share was wrong.
- **Post hoc checks** (the owner's requests, made after the frozen result): report section 3, five sets, in `results/q3-posthoc-*/`.
- **Decision note:** `docs/phase2/decision_note.md`.
  - Parts: literature with a search log, Jetson AGX Orin power sources with a recompute, and Step 4 feasibility.
  - It sets out evidence for and against (i) offloading for battery-limited robots and (ii) a stronger edge model on every attempt. No direction is chosen.
  - No trials were run.
- **Direction (owner, 2026-12-24):**
  - **Study A, main:** shared failures between grasp methods; a backup model helps less than its first-attempt accuracy suggests.
  - **Study B, application:** a simple energy- and network-aware rule.
  - **Closed:** Step 4 and C1. C1 is reported as a negative result.
- **Drafts for approval; no trial has been run:**
  - `docs/phase2/failure_overlap_preregistration.md` (A): 6 methods with weights on disk; about 51,000 trials, about 2 days.
  - `docs/phase2/confirm_preregistration.md` (B): rule fixed from pilot data, θ = 0.75; about 29,000 trials, about 25 h.
  - `docs/phase2/thesis_outline.md`.
- **Literature for A:** the principle (coincident failures limit redundancy) is known from software reliability and ensembles. Its measurement for grasp retries was not found (`search_log.md`).
- **EGAD training set:** unreachable (QUT server timed out on 2026-12-24 at 15:27 IST).
- **Questions for the owner:**
  - approval of A and B
  - copying GG-CNN's architecture into our code from `ext/ggcnn`, already on disk (BSD-3)
  - the novelty judgement for A
