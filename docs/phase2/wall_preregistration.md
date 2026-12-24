# Pre-registration (draft for approval), final experiment: objects near the bin wall after a failed grasp

**Status: DROPPED PERMANENTLY** (owner, 2026-12-24 ~21:00 IST). It will not be run, revised or replaced by a near-wall study. The file is kept as a record.
- **The final experiment** is the one in `final_preregistration.md` (draft for approval).
- **Why:** with a crop centred on the object, a wall check and a raised camera, the pilot's near-wall drop after a failure can't be told from zero (`crop_wall_result.md`).
- **Future work:** objects that start near walls stay listed under future work in `thesis_outline.md`. Nothing is proposed for this thesis.

*Earlier status, kept as a record:*

**Status: ON HOLD** (owner, 2026-12-24, after the draft). It must not be run.
- **Why:** the owner found that the pilot's GR-ConvNet sees only the central 224 × 224 crop, and that the camera does not see the bin walls.
- **Checks first:** exploratory checks on pilot seeds come first (`crop_wall_result.md`).
- **Before any use, these must be revised:**
  - the predictions in §1, which use pilot rates from that setup
  - the setup in §2
  - the options in §4

*Original status line:* DRAFT, 2026-12-24. No trial has been run for it.
- **Freezing:** on approval, the push primitive (after stage 0, §5), the trial script and the analysis script are committed and their hash recorded here, **before any trial on the new seeds**.
- **Final experiment:** this is the thesis's last experiment (owner, 2026-12-24). After it:
  - every result is frozen
  - no new direction is proposed
  - other ideas go under future work (`thesis_outline.md`)
- **Dropped:** studies A (`failure_overlap_preregistration.md`) and B (`confirm_preregistration.md`).
- **Evidence it rests on:** `wall_effect_result.md`, which is exploratory and uses pilot data only.

## 0. Fixed before any trial: bin size (owner, 2026-12-24)

1. **Two quantities are reported separately:**
   - (a) how much success drops near a wall
   - (b) how often failures end near a wall

   The report will state that (b) depends on the bin's size relative to the objects and on how far failed grasps move the object.
2. **The main result is a curve.** Items per shift for each option, against the share of failures that end near a wall, from 0% to 60%, with the **measured** success rates of this experiment.
   - The 30 × 30 cm bin is marked at its measured share, with an interval.
   - The share at which pushing gains 3% is given, for the measured push and for the free best case.
3. **A geometric estimate** of the share for a 60 × 40 cm bin, by the method in `wall_effect_result.md` §5 with this experiment's displacements. It is labelled **an estimate, not a result**.
4. **No claim for other bins.** The measured gain is not claimed for any other bin. The report states these limitations:
   - the bin size
   - in the standard spawn, objects never start near a wall (§3 places them there on purpose, only to test the cause)
5. **No second bin and no trials beyond this plan.**

## 1. Questions and predictions

**Cause: is the drop due to the wall or to the failure?**
- **C1.** With no earlier failure, is success lower for fresh placements near a wall than for fresh placements in the centre?
- **C2.** Near a wall, is success after a failure the same as success on a fresh placement at the same distance?
  - If yes, the wall alone explains the drop.
  - If it is lower, the failure adds something, such as tilt or contact.

**Remedy: after a near-wall failure, what is best?** Options:
- (a) retry the same network
- (b) switch network
- (c) the hand-placed grasp, standing in for a stronger model
- (d) push the object towards the centre, then retry; executed in physics, with its time and energy charged
- (e) best case: place the object in the centre at no cost, then retry. This shows the most a push could gain.

**Predictions from pilot data** (exploratory; `results/q6-wall-effect/`; 8 h shift; at the pilot's 40.1% near-wall share):

| Option | Light robot | Industrial robot | Abandoned |
|---|---|---|---|
| (a) Retry GR-ConvNet | 570 items | 781 items | 17.5% |
| (b) Switch to GG-CNN2 | −1.3% | −1.3% | 17.7% |
| (c) Hand-placed grasp | **+5.0%** | **+4.6%** | 14.0% |
| (d) Push, 4 / 8 / 16 s | +1.1 / −0.5 / −3.5% | +0.4 / −1.7 / −5.5% | 15.5% |
| (e) Free relocation | **+2.7%** | **+2.5%** | 15.5% |

- **Thresholds for pushing:**
  - Free relocation gains 3% only at a share of 43.9% (light) or 48.1% (industrial).
  - A push of 4 s or more never gains 3%.
  - It breaks even at **6.8 s** (light) and **4.7 s** (industrial).
- **Predicted outcome:** pushing does not reach +3% in this bin. A stronger model would.

## 2. Setup

| Item | Value |
|---|---|
| Objects | The 48 pilot objects, hash-checked against `egad_eval_set_sha256.txt` and the pilot meshes |
| Bin | Bin A as in the pilot: 30 × 30 cm inner floor, one object at a time. **No second bin** |
| Methods | GR-ConvNet (H) and GG-CNN2 (L) unmasked; the hand-placed grasp; the push primitive (§5) |
| Code | `sim/` and the frozen scripts unchanged. New code goes only in new files: `scripts/q7_wall_trials.py` (trials, push) and `scripts/q7_wall_analysis.py` |
| Restore | Fork-restore as in the pilot. Attempt 2 starts from the **first failing seed's** saved state (lowest repeat); attempt 3 likewise |
| New seeds | Cause: 2300–2311. Remedy: 2320–2335, plus 2336–2343 only under stop rule S4. Noise seeds by the pilot's scheme. Monte Carlo check of the shift model: 9300–9309. None overlaps the pilot or the dropped studies |
| Robots | Light and industrial, as in the pilot. 8 h shift, also 4 h. No recharging |
| Pacing | One process, `nice -n 19`, `OMP_NUM_THREADS=1`. Pause at Tctl 75 °C and resume below 70 °C, between trials; no SIGSTOP. AC power |

## 3. Cause part: fresh placements, no earlier failure

**Placements.** For each object, 6 near the wall (seeds 2300–2305) and 6 in the centre (seeds 2306–2311).
- **Near the wall:**
  - **Distance:** draw a target centre distance d* from the 138 pilot near-wall states that touch one wall only (20–50 mm).
  - **Position:** choose the wall uniformly. The position along the wall is uniform, keeping 60 mm from the other walls, so there are no corners. Yaw is uniform.
  - **Fit check:** if the object's half-extent along the wall normal at that yaw, plus 2 mm, exceeds d*, redraw the yaw (up to 20 times), then d* (up to 20 times).
  - **Objects that cannot be placed** this way are listed and excluded from C1 and C2.
  - **Drop and settle** as in the standard spawn. The analysis uses the **settled** distance. Placements that settle at 50 mm or more are reported and excluded from C1 and C2.
- **Centre:** the standard spawn region restricted to at least 75 mm from every wall.
- **Trials per placement:** H × 4 and L × 4 noise repeats, plus 1 hand-placed grasp, so 9 trials.
  - **Total:** 48 × 12 × 9 = **5,184**.

**C1.**
- **Measure:** for each method m in {H, L}, Δm is the mean over objects of (near success − centre success).
- **Interval:** two-stage bootstrap over objects, then placements; B = 5,000.
- **Pass:** the one-sided 97.5% upper bound is below 0, with Holm over the two methods.
- **Prediction:** pass. If the wall alone explains the pilot's effect, Δm is about −25 points (the pilot's wall effect against the scene's own first attempt).

**C2.**
- **Measure:** D = success after a failure near a wall − fresh near-wall success, for the same network.
  - Post-failure: remedy part, options (a) H and (b) L, from H-failure states touching one wall only.
  - Fresh: the cause part's H and L.
- **Matching:** pooled over the two networks, using only objects that appear in both. Fresh placements are reweighted to the post-failure distance distribution in 10 mm bands (20–30, 30–40, 40–50 mm).
- **Equivalence test:** 90% interval (two one-sided tests) with margin **±15 points**.
- **Reading:**

| Result | Conclusion |
|---|---|
| Inside ±15 | "the wall alone explains the drop, to within 15 points" |
| Upper bound below −15 | "the failure adds to the wall" |
| Lower bound above +15 | "fresh near-wall placements are harder" |
| Otherwise | inconclusive |

- **Secondary:** the difference-in-differences, (post near − post far) − (fresh near − fresh centre), with far at 75 mm or more; and the corner states, descriptive.
- **No prediction.** The pilot cannot separate the two.

## 4. Remedy part: post-failure states

**Generating failures.**
- 48 objects × 16 standard placements (2320–2335) = 768 scenes.
- Attempt 1: GR-ConvNet × 4 repeats, so **3,072 trials**.
- **Expected yield** (pilot rates): about 266 post-failure states, of which about 119 are near a wall (one wall or a corner) and about 147 away.

**Near-wall classification: what the robot sees.**
- The depth image the retry uses anyway gives the object points (inside bin A, more than 5 mm above the floor).
- **Near** means their centroid is within 50 mm of a wall.
- **Primary analysis:** by this depth-based class. **Secondary:** by the true settled centre. The agreement between the two is reported.
- Options (d) and (e) run on every state that either classification places within **60 mm**, so both analyses are possible.

**Attempt 2** from the saved state:

| State | (a) retry H | (b) switch L | (c) hand-placed | (d) push, then H | (e) relocate to centre, then H |
|---|---|---|---|---|---|
| Near (≤ 60 mm by either class) | × 4 | × 4 | × 1 | × 4 | × 4 |
| Away | × 4 | × 4 | × 1 | none | none |

- **(e) Relocate:**
  - set the object's xy to the bin centre (1.5, 0.0), keeping its orientation, lifted 5 mm
  - settle 1 s, as the spawn does
  - no time or energy charged

**Attempt 3**, from the first failing seed of attempt 2, same option again × 2:
- near states: (a), (b), (d)
- away states: (a), (b)
- For (d), the push is repeated only if the new state is near by depth; otherwise it is a plain retry.
- (c) and (e) have no attempt 3. Their attempt-2 rates are reused [A], as in the pilot curve.

**Size:**

| Item | Trials (a push counts as 1.5) |
|---|---|
| Generating failures | 3,072 |
| Near states | about 125 × 19 = 2,375 |
| Away states | about 141 × 9 = 1,269 |
| Attempt 3 | about 1,240 |
| **Remedy part total** | **about 7,960** |

## 5. The push, executed in physics

**Stage 0: development, before freezing, on pilot states only.**
- **States:** the pilot's first 60 near-wall states in sorted (object, seed, first) order. Each is restored from its `final_pose` and settled for 1 s.
- **Budget:** at most **400 push executions, about 0.5 h**.
- **What may be tuned:**
  - the contact height clamp
  - the clearance
  - the overshoot
  - the speed
  - the press depth for the top drag
- **Targets:**
  - relocation (centroid at least 60 mm from every wall after the push) **≥ 70%**
  - object lost **≤ 2%**
- **If the targets are not met within 400 executions:** stop and report to the owner. The push would then be infeasible in this design. Running the remedy without (d) needs the owner's approval.
- **Status of the data:** stage-0 outcomes are reported but are **not** data for any test.

**The primitive** (frozen after stage 0):

**1. Perception** (from the post-failure depth image):
- **Footprint:** the object points (as above), their centroid c and their convex hull.
- **Direction u:** the inward normal of the nearest wall. In a corner (two walls within 50 mm), the normalised sum of both inward normals.
- **Length:** L = (80 mm − d(c)) + 10 mm, capped at 100 mm.

**2. Contact,** the first feasible of:
- **(i) Push from behind:**
  - closed gripper, fingers vertical, the 25 mm finger width across u
  - start 8 mm behind the footprint's wall-side extreme, at a height of 0.5 × the object's top height, clamped to 10–30 mm
  - move along u by L, then lift
  - feasible if the gap to the wall at least equals the closed fingers' thickness along u plus 6 mm
- **(ii) Top drag:**
  - the closed fingertips descend onto the top surface, one third of the footprint's depth from the wall side
  - stop at contact, or 5 mm below the measured top
  - move along u by L, then lift

**3. Motion:** the arm's existing Cartesian control, at grasp-approach speed.

**4. Cost charged:**
- **Time:** the push's simulated time, plus the measured time to segment the depth image on the robot.
- **Power:** the attempt power model, meaning base (+ GPU) power for the whole push, plus motion power for its moving time on the industrial robot.
- **Logged per push:** the variant used, contact strategy, time, moving time, energy, the distance before and after, and whether the object was lost.

## 6. Main result

**Items per shift for each option, on both robots, with the abandonment limit.**

**Inputs** (all measured in this experiment):
- **Attempt 1:** GR-ConvNet's first-attempt success and its lost share (generating stage).
- **Attempts 2 and 3:** success and lost shares per option and near/away class.
- **Push:** mean time, moving time and energy.
- **Near-wall share:** the measured share s of first failures (depth class).

**Model:** the renewal-reward model of `scripts/q6b_wall_curve.py`.
- 8 h shift (4 h secondary).
- Light robot (43.2 W + 7 W GPU, 216 Wh) and industrial robot.
- No recharging.
- **Cap:** abandonment at most retry (a) + 1 point at the same share.

**Outputs:**
- **Curve:** items per shift for (a)–(e) and "give up near a wall", from 0% to 60%. The 30 × 30 cm bin is marked at the measured s, with its bootstrap interval.
- **Thresholds:**
  - the share at which (d) and (e) gain 3% over the better of (a) and (b)
  - the break-even push time
- **Geometric estimate** for 60 × 40 cm, labelled as an estimate.
- **Two quantities:** (a) the near-wall drop and (b) the near-wall share, reported separately (§0).

**Intervals:** two-stage bootstrap over objects, then states, B = 2,000. The share s is resampled together with the rates.

## 7. Tests

| Test | Passes when | Predicted |
|---|---|---|
| **C1** | Fresh near − centre < 0 for H and L (Holm, one-sided 97.5%) | Pass |
| **C2** | Equivalence within ±15 points (90%) | No prediction |
| **R1** | Near-wall success of (d) push + retry − (a) retry: lower 97.5% bound > 0 | Pass (+20 to +31 points if the push relocates) |
| **R2 (main)** | At the measured s, on each robot (Holm over 2): gain of (d) over the better of (a) and (b). Lower 95% bound > 3% → "push pays"; upper bound < 3% → "push does not gain 3%"; otherwise inconclusive | "Does not gain 3%" |
| **R3** | Abandonment of (d) ≤ (a) + 1 point (point estimate; upper bound reported) | Pass |

**Descriptive** (no test; compared with the predictions in §1, where a match is within ±2 points of gain):
- (c)'s gain
- (e)'s gain, and its 3% share
- (b)
- "give up near a wall"
- the 4 h shift
- the light robot with the GPU asleep

## 8. Power

All values are approximate and come from pilot interval widths.

| Test | Standard error | Power |
|---|---|---|
| **C1** | Per method about 3.5 points (288 placements per arm, 4 repeats, clustered by object) | 0.73 at −10 points; 0.98 at −15; about 1 at −25 |
| **C2** | Pooled about 4 points (about 119 post-failure near states × 2 networks against 288 fresh × 2) | 0.96 at a true difference of 0; 0.80 at 5 points. It cannot detect a failure effect smaller than about 15 points |
| **R1** | About 5 points | About 1 at +20 |
| **R2** | Gain about 0.4–0.5% (near-state rate difference about 4 points, scaled by the share of items that reach attempt 2, about 0.17 × 0.40; plus the share's own uncertainty) | About 1 that the upper bound is below 3% if the true gain is +1%; 0.64 to show "pays" if the true gain is +4% |

## 9. Run time and stop rules

| Stage | Trials (a push counts as 1.5) | Hours at the pilot's 1,190 trials/h (paced) |
|---|---|---|
| 0: push development (pilot states) | ≤ 400 pushes | 0.5 |
| Cause | 5,184 | 4.4 |
| Generating failures | 3,072 | 2.6 |
| Remedy, attempt 2 | about 3,640 | 3.1 |
| Remedy, attempt 3 | about 1,240 | 1.0 |
| Analysis (one run) | none | 0.3 |
| **Total** | **about 13,500** | **about 11.9 h** (target under 15 h) |

**Stop rules**

| Rule | Trigger | Action |
|---|---|---|
| S1 Temperature | Tctl ≥ 75 °C | Pause between trials; resume below 70 °C |
| S2 Integrity | Any scene error, or error rows > 2% in any 500 consecutive trials | Stop, debug and fix; rerun the affected part from scratch on the same seeds; log the deviation |
| S3 Push defect (not outcome-based) | After the first 100 pushes in the main run: relocation < 50% or lost > 5% | Stop and report |
| S4 Too few near states | Fewer than 90 near states after generating failures | Add placements 2336–2343 once, generation only. Fixed before any remedy outcome is seen |
| S5 Time | Projected total > 15 h after 25% of trials | Drop, in this order: away-state attempt 3, then away-state hand-placed. Never a near-state or cause arm |
| S6 No interim looks | — | Primary outcomes are not examined before the end. The analysis runs once, as the frozen pilot analysis did |

## 10. How the offloading rule combines with this (owner item 5)

The pilot's rule (exploratory, θ = 0.75; study B dropped) decides **where perception runs**: offload GR-ConvNet when the link is up; otherwise GR-ConvNet or GG-CNN2 on the robot, by battery mode and availability. The wall decision concerns **what the arm does before the retry**. The two are made separately, at each retry:

1. **Give up** if the object is lost, or after 3 failed attempts, as now.
   - Giving up at once on near-wall items would gain +2.0% (light) and +3.0% (industrial) at 40%.
   - But it raises abandonment to 20.5%, which **breaks the cap** (18.5%) at any share of 15% or more. So it is not allowed.
2. **Push** when the object is near a wall (depth class, 50 mm) **and** the robot's measured mean push time is below its break-even time.
   - The break-even is computed from this experiment's rates. With pilot rates it is 6.8 s (light) and 4.7 s (industrial).
   - It is one yes/no per robot, fixed from the final experiment's measurements, not chosen per state.
   - On the light robot, the break-even does not depend on where perception runs. Its power is the same whether the arm pushes or waits, so the trade is time against items (6.8 s with the GPU awake or asleep).
   - On the industrial robot, a push costs motion power, so its break-even is shorter.
3. **Use the server** for the retry only when the rule says so for energy: link up and GPU asleep.
   - Today the server runs the same GR-ConvNet as the robot. Offloading a retry therefore changes energy, not success, and does nothing for a near-wall object.
   - A stronger model would be worth +4.6% to +5.0% at every share (hand-placed stand-in), more than any push. **No such model exists** (decision note §3), so a wall is **not** a reason to escalate to the server.
4. **Switch to GG-CNN2 after a failure:** never. It is below retry at every share and exceeds the cap at 0%.

**Reported, not tested:** the combined rule's items per shift, using this experiment's rates in the q6b model with the rule's perception placement.

## 11. Exploratory or confirmatory

**Exploratory:**
- everything in `wall_effect_result.md`
- the 50 mm cut-off
- every prediction in §1

**This experiment would confirm, on new seeds with everything fixed in advance:**
- whether a wall lowers success with no earlier failure (C1)
- whether the failure adds to the wall effect (C2)
- what a push executed in physics is worth in success (R1) and in items per shift, against retry, switch, a stronger-model stand-in and free relocation (R2, descriptive)

**It would not confirm:**
- other bins (the 60 × 40 cm share is an estimate)
- objects that start near walls in normal operation
- real-robot behaviour
- the GPU power figures (forum-sourced)
