# What carries over from the thesis work (one page)

Follow-on study, branch `phase3-p2p-fleet`, 2026-12-25. Literature stage only. Sources: `docs/phase2/HANDOFF.md`, `docs/phase2/final_result.md` and `docs/phase2/headroom_result.md`. The thesis files are unchanged.

## Code we can reuse

- **Battery and energy accounting** (`sim/battery.py`, `sim/params.py`). Two robot profiles, with power figures and their sources:
  - an industrial MiR250-class base with an xArm 6 (no GPU gating)
  - a light Stretch-class robot with an add-on GPU
- **Wi-Fi models.** Two exist, and both describe one robot's link to one access point. Neither has robot-to-robot links.
  - `sim/radio.py`: a signal map along an aisle, using the 3GPP indoor-factory path loss, correlated shadowing and NIST-fitted variants.
  - `scripts/q10b_final_analysis.py`: a two-state up/down link in time (availability A, mean outage D). It plugs straight into a controller-outage model.
- **Shift models.**
  - `sim/shift.py` and `sim/scene_tree.py`: a Monte Carlo shift simulator with a closed form.
  - `q10b`: an exact renewal–reward closed form, checked against its own Monte Carlo, with items per shift = delivery rate × min(shift, battery / power).
  - Both were checked against each other (`docs/phase2/model_check.md`).
- **Measured pick data. These come from physics simulation (PyBullet), not real robots.**
  - Per-attempt outcome rates for four perception setups: for example, the fixed setup's first attempt succeeds 0.804 of the time, and 13.7% of items are abandoned.
  - Durations by outcome type, scaled so a success takes 12 s.
  - 8 s of travel between pick stations. This is an assumption: 4 m at 0.5 m/s.
- **Method tooling:**
  - pre-registration templates and freezing
  - bootstrap with objects resampled
  - Holm with the coverage correction
  - `HANDOFF.md` and `thesis_numbers.md` as audit trails

## Lessons

1. **A simple fixed policy beat our adaptive rule.**
   - The rule lost about 8% on the light robot (all intervals below 0) and showed no clear difference on the industrial one. Its threshold was never usable, and it carried a hidden cost: the GPU stayed awake.
   - The headroom check had already shown that adaptive rules add less than 3% over the best fixed rule wherever the link is up at least half the time.
   - **For a fleet: compute a perfect reallocator's ceiling against the strongest simple fix before building anything peer-to-peer.**
2. **A simple fix explained most of the gain.**
   - Offloading's +13% on the light robot was mostly GPU sleep: pre-wake alone gives +10.2%, and offloading adds +2.6% (−0.4, +5.5) on top of it.
   - The perception gain was mostly better first grasps (about 81%), not a retry fix.
   - **For a fleet:** "peer-to-peer recovers lost work" must be compared with:
     - a backup controller
     - a short offline task queue on each robot
     - better Wi-Fi coverage
     - a spare robot
3. **Check what a baseline is allowed to do.** Our first comparisons hid the GPU's sleep policy in the baseline. For fleets, the equivalent questions about a central baseline are whether it has a backup and whether robots can keep working while offline.
4. **Pre-register, freeze, check the model against an independent one, and label post hoc work.** This caught errors twice: the camera and crop flaw, and the swapped robot computers.

## What is missing

- **One robot only.** There is no fleet, no shared aisles and no traffic, so no congestion, deadlock or path conflicts.
- **No vehicle breakdowns** and no repair process. We have no measured failure data of our own.
- **No central controller in the model, and no controller or server failures.**
- **No robot-to-robot communication.** There is no mesh, no message loss between peers, no partitions and no handover between access points across a fleet.
- **No order arrival process:** no demand, spikes or backlog. Items are always waiting.
- **No real hardware.** Every pick time and failure rate comes from simulation, and the GPU power figures come from forum posts.

**So the follow-on would reuse:**
- the per-robot energy and pick-time model, as the service time of each vehicle
- the two-state link model, for controller and link outages

**It would need new parts:** a fleet layer, breakdowns, an order process and peer-to-peer messaging.
