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
- **Provisional direction (owner): (i)**, when offloading pays off for battery-limited robots. Step 4 is on hold.
- **Headroom check:** `docs/phase2/headroom_result.md`. It is exploratory, ran no grasp trials, and has the abandonment guardrail applied.
  - Wherever the link is up at least half the time, even the upper limit adds less than 3% over the best fixed rule: at most +2.2%.
  - Larger headroom appears only where the abandonment cap binds for fixed offload rules. It does not hold up out of sample.
- **Questions for the owner:** none open.
