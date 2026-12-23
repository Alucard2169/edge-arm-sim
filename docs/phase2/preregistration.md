# Pre-registration: Phase 2 headroom pilot (C1)

Version 0.4, written 2026-12-22. The owner gave "go" for Step 3 only, after the v0.4 edits below. Step 4 is not approved. No pilot trial has been run when this version is committed.

**Frozen at commit:** v0.3 at `31baa947ce72ea1e41ef994b0cf31074fe6b432a`; **v0.4 at the commit recorded in `docs/phase2/FROZEN_COMMIT.md`** (written right after this file is committed), on branch `phase2-c1-pilot`.

**Changes in 0.4** (owner's "go" message, 2026-12-22):
1. A restore check on seeds 1800–1809 (§3, item 2).
2. The A2 problem statement corrected (§1).
3. Phase 1's 1 s limit on 95th-percentile perception latency kept for every policy; for real edge models, a published GPU latency with its source (§5, §7).
4. Break-even success for both ways and both robots, at 3% and at the detectable gain (§7).
5. Object movement after every failure logged, and repeat failures reported separately for moved and unmoved objects (§3, §7).
6. Robot profiles that do not reach Step 4 are decided from their ceiling upper bounds (§1).
7. "3–7 times" corrected to about 4–9 (§8).
8. At most two edge models in Step 4; B = 50,000 (§4.3b, §7).
9. The origin of the 0.11 margin stated (§2).
10. Literature fixes.

Also: the compute estimate in §9 is corrected with a measurement, and development seeds 1700–1799 are reserved (§4.2).

**Changes in 0.3** (owner's review of v0.2):
1. The Step 3 gate tests the ceiling model two ways, after a failure and on every attempt, in one Holm family.
2. Step 4 measures each real edge model both ways, including its first attempts and its own retries.
3. B and C need the upper bound below 3% for both ways; A2 needs edge-on-every-attempt to pass, and its problem statement is fixed in advance.
4. Edge requests per delivered item are reported.
5. Interval coverage is given for every confirmatory comparison, with a correction where it is below 0.93.
6. No trials are added after results are seen.
7. Aborted attempts are charged their measured duration and motion energy, and the retry calculation has a battery-limited version.
8. Literature corrections.
9. The frozen commit is recorded above.

Changes in 0.2 (owner's review of v0.1): an edge-on-every-attempt comparison and outcome A2; outcome D (inconclusive) and the upper-bound rule for "no gain"; the power table rechecked; guardrail baselines named; a stricter Step 3 gate; the hand-placed grasp on post-failure states as a secondary result; measured failed-attempt durations; EGAD screening counts; 10 and 30 mm mask sensitivity.

After approval this file is frozen. Any later change goes into an addendum at the end, with its date and reason. Any analysis not listed here is labelled post hoc wherever it is reported.

Labels: **[measured]** = from a simulation run in this repository; **[calc]** = computed from measured or sourced values; **[source]** = taken from a cited paper or datasheet; **[choice]** = a decision fixed here.

## 1. Question, policy families and outcomes

**Question.** After a failed grasp, does a grasp model that only the edge server can run add at least 3% items per shift over the best policy that runs entirely on the robot? Switching between the two on-robot networks needs no network, so it counts as on-robot.

**Policy families** (§5 defines them exactly):

| Family | Contents |
|---|---|
| R (robot only) | Sequences of GR-ConvNet (H) and GG-CNN2 (L), with masking and stopping early |
| O (Phase 1 offload) | R plus the same GR-ConvNet on the edge where the link is up |
| E_after (edge after failure) | O plus the edge-only model at attempts 2–3, where the link is up |
| E_all (edge on every attempt) | O plus the edge-only model at every attempt, including the first, where the link is up |

**"The 3% test"** is defined in §7: estimate ≥ 3%, Holm-adjusted lower bound > 0, and the guardrail holds.

**The two ways of using an edge model**, tested side by side everywhere:
- **(a) E_after:** the edge model only after a failure (attempts 2–3), where the link is up.
- **(b) E_all:** the edge model on every attempt where the link is up.

**"Way (a) passes"** (and likewise (b)) means three things, for one real edge model and one robot profile:
1. it passes the 3% test against R
2. it passes its conservative check (§7)
3. it is ≥ 3% (point estimate) against O

**Outcomes** (Step 4, real edge models, §5):
- **A — C1 supported as an offloading study.** For at least one real model and robot profile, way (a) passes **and** E_after against E_all passes the 3% test (H5). Using the previous outcome must add 3% over simply using the edge model on every attempt where the link is up.
- **A2 — offloading helps, but the previous outcome does not.** A does not hold, and for at least one real model and robot profile **way (b) passes**.
- **B — no offloading gain of 3%; on-robot recovery helps.** For every real model and both robot profiles, the Holm-adjusted **upper** 95% bound is below 3% for **both** (a) and (b) against R. And the best R policy passes the 3% test against HHH (Phase 1 practice).
- **C — no gain of 3% from either.** As in B for (a) and (b), and the upper bound of R against HHH is also below 3%.
- **D — inconclusive.** Every other case. This includes way (a) passing while H5 fails and way (b) does not pass. The report names the bounds that left it open.

"No gain of 3%" is concluded **only** from upper bounds below 3%. A failed 3% test alone gives D.

**If the outcome is A2, the problem statement changes as follows** (fixed now; the title stays as it is):

> A mobile manipulator should run grasp detection on a stronger edge-hosted model at every attempt where the radio map shows the link is up, and fall back to an on-robot policy elsewhere. That fallback includes failure memory, model switching and giving up early. The readable rule chooses the path from the **link state** (network-aware) and the **add-on GPU's power state**. **Energy per delivered item is reported** alongside items per shift. The offloading decision does not use whether the previous grasp failed.

**A2 means only that the previous outcome was not shown to add 3%** over using the edge on every covered attempt. It does not mean the previous outcome adds nothing. The estimate and its interval for E_after against E_all are reported with the A2 outcome.

**Step 3 gate** (hypothetical ceiling model, §5). The gate tests (a) and (b) against R for both robot profiles: **4 tests in one Holm family**. A way passes the gate when its Holm-adjusted lower 95% bound exceeds 3% **and** its conservative check is ≥ 3%.
- **(a) passes for at least one robot:** continue to Step 4.
- **Only (b) passes:** continue to Step 4, where **A2 is the best possible outcome**.
- **Neither passes, but some estimate is ≥ 3%:** stop and show e\* (§7) to the owner. Step 4 waits for the owner's decision.
- **The upper bounds of (a) and (b) are both below 3% for both robots:** no offloading gain of 3% even at the ceiling. Then B or C, according to H2.
- **Otherwise D.**

Step 4 runs only for robot profiles where (a) or (b) passed the gate.

**A robot profile that does not reach Step 4** (owner, item 6) is decided from its **ceiling** bounds. If the ceiling's Holm-adjusted upper bounds for (a) and (b) are both below 3%, there is no offloading gain of 3% for that profile, and it is B or C by H2. Otherwise it is D for that profile. Outcomes are reported per robot profile.

## 2. Hypotheses

**Confirmatory.** Each line is its own Holm family. "Robot" means the two robot profiles.

| | Comparison | Test | Holm family |
|---|---|---|---|
| H1 | Post-failure success of GR-ConvNet (same network, unmasked, from the saved state) against its first-attempt success | Equivalence (TOST), margin ±0.11; the 90% interval must lie inside (−0.11, +0.11). The margin was derived from the **time-only model with 12 s failed attempts** (`retry_calc.md`); it is kept unchanged even though failed attempts are now charged their measured duration | 1 test |
| H2 | Best R against HHH | 3% test; and the upper bound, for outcome C | 2 (robots) |
| H3a, H3b | Ceiling model, (a) E_after and (b) E_all, against R | Gate rule (§1) | **4 together** (2 ways × 2 robots) |
| H4a, H4b | Real model, (a) E_after and (b) E_all, against R | 3% test; upper bound < 3% for B and C | **together**: models × robots × 2 ways (up to 8; at most two models) |
| H5 | E_after against E_all (real model) | 3% test, guardrail against E_all | models × robots (up to 4) |

**Secondary** (estimates with 95% intervals; no outcome rests on them):
- H1 for GG-CNN2 (margin ±0.07).
- Decomposition of the retry effect into scene difficulty and the effect of the failed attempt itself (§6).
- Option contrasts from the same saved states: masked against unmasked; other network against same network. Exact McNemar per pair, plus bootstrap intervals.
- O against R, and E_after against O.
- At the ceiling: E_after against E_all.
- **Edge requests per delivered item** for the selected (a) and (b) policies, ceiling and real models (owner, item 4).
- **The hand-placed grasp on post-failure states.** Its measured success rate is reported. If it is below 0.975, the Step 3 gate is also reported with the edge model at the measured rate.
- Break-even e\* (§7).
- **Mask radius 10 mm and 30 mm** instead of 20 mm: whether the best R policy and the gains change.
- **Guardrail baselines** (§7): whether the best R policy changes when the baseline is none, H (stop after one attempt), LLL or HLH instead of HHH.
- Failed attempts charged the full 12 s instead of their measured duration.
- Other access-point layouts, the four NIST channel fits, and the 4.5 h battery-limited budget.
- Per-object results for every quantity above.

**Exploratory, labelled as such:** the cluttered-scene condition beyond its direction check (§4.5).

**No trials or objects are added after any result has been seen** (owner, item 6). The sample in §4 is fixed. If a run is interrupted, it resumes the pre-registered list; it is not extended.

## 3. Cell, models and changes for the pilot

The cell and models are unchanged from Phase 1 P1-2 final:
- PyBullet; xArm 6 on the AGV; 6 cm parallel-jaw gripper holding by friction (finger friction 1.0); overhead camera at 0.40 m.
- GG-CNN2 on the 300×300 frame; GR-ConvNet on the central 224×224 crop.
- Depth noise and inpainting as in `sim/grasp_perception.py`.
- Sources: `results/p1-2-final-ceffbec/README.md`, `sim/grasp_trial.py`.

**Changes for the pilot** [choice]:
1. **Failure detection.** At the end of LIFT the robot checks whether the object rose (`_object_lifted`, ≥ 5 cm).
   - If it did not, the attempt aborts: the gripper opens, the arm returns to the camera-clear pose, and the world settles for 2 s. The robot does not drive to bin B. This is a *post-failure state*.
   - If the object was lifted but not delivered, its final pose is recorded. If it rests inside bin A, the arm returns, the world settles, and this is a post-failure state. Otherwise the item is **lost**: a failure that cannot be retried, which the shift model treats as abandoned.
2. **Saved states.** `pybullet.saveState` is taken after settling. Every option is run from `restoreState` of that same state.
   - The saved state also includes the **controller state** that PyBullet does not hold: the gripper's drive-constraint parameters and opening target, the arm's joint targets, the AGV's waypoint and dwell state, and the grasp state machine (reset to idle). All of these are re-applied after every restore.
   - **Restore check** (owner, item 1), run before any pilot trial:
     - **Scenes:** placement seeds **1800–1809** on the 6 YCB objects, 60 scenes, using noise seeds of the same formula. These scenes are excluded from all results.
     - **(i) Repeatability:** restoring the initial state twice and running H with the same noise seed must give the same outcome and the same final object pose.
     - **(ii) Repeatability after a failure:** the same check from every saved post-failure state.
     - **(iii) Restored against uninterrupted:** a fresh world that runs attempt 1 and then attempt 2 directly, with no save or restore, must match the restored path. It must give the same attempt-2 outcome and final object pose, and the same arm, finger and gripper-constraint state at the start of attempt 2.
     - **(iv) Restored against fresh:** a first attempt from the restored initial state must match one in a freshly built world.
     - **Tolerance:** outcomes identical; object position within 0.1 mm and orientation within 0.1°; joint positions within 1e-6 rad.
     - **If any check fails, the pilot stops and the owner is told.**
   - **Object movement after every failed attempt** (owner, item 5): the object's translation (mm) and rotation (°) between its pose before the attempt and its settled pose afterwards are logged. A failure counts as **"moved"** if the translation exceeds 5 mm or the rotation exceeds 5° [choice]; otherwise **"unmoved"**.
3. **Masking.** In the next network's quality map, pixels within the mask radius (world, at the bin floor) of every earlier failed grasp centre on this item are set to −∞ before the argmax, for all angles.
   - Radius 20 mm (primary); 10 mm and 30 mm (sensitivity).
   - If no pixel remains, the mask is dropped and this is logged.
   - The rule follows Sanders et al. (CASE 2020) [source]; the radii are [choice].
4. **Attempt durations, measured** (owner, item 7). The pilot records the simulated duration of three attempt types: a successful attempt; an attempt aborted at the lift; an attempt where the object was lifted and then dropped. Each runs from the start of APPROACH to the end of the retract, without AGV transit.
   - In the shift model, a successful attempt keeps Phase 1's 12 s [source: Phase 1 Table 3.3].
   - A failed attempt of type *x* costs 12 s × (median measured duration of type *x*) / (median measured duration of a successful attempt) [calc].
   - **Energy of an aborted or failed attempt** (owner, item 7) is charged from what was measured, not only from its time:
     - base and standby power (and the add-on GPU's state) × the attempt's measured duration
     - plus arm-motion power × the **measured arm-moving time** in that attempt (time with any joint speed above 1e-3 rad/s), scaled by the same 12 s normalisation
     - plus inference and radio as in Phase 1
   - Sensitivity: every failed attempt charged the full 12 s and the full motion energy, as in Phase 1.

## 4. Design

### 4.1 Objects
- **6 YCB objects from Phase 1:** banana, foam brick, gelatin box, medium clamp, scissors, strawberry.
- **42 EGAD objects**, for **K = 48 objects in total** (§8). Source: the EGAD evaluation set (49 meshes), topped up from the training set (2,282 meshes) if needed [source; licence to be confirmed and recorded at download]. Selection rule, fixed now:
  1. Scale each mesh so its longest dimension is 8 cm.
  2. Mass = mesh volume × 400 kg/m³, clipped to 0.02–0.20 kg. Lateral friction 0.5. Collision shape from V-HACD.
  3. On screening placement seeds 1900–1909 (never used again), keep objects for which the hand-placed oracle finds a graspable band on ≥ 8 of 10 placements. Grasps are not executed in screening, so grasp success plays no part in selection.
  4. Take every qualifying evaluation-set object, up to 42. If more qualify, draw 42 with seed 1999, stratified over EGAD's complexity × difficulty grid. If fewer qualify, top up with training-set objects that pass the same screen, drawn with seed 1998.
- **Reported** (owner, item 8): how many EGAD objects were screened and how many rejected, separately for the evaluation and training sets, with each rejected object's grid cell and its number of placements with a band (0–10).
- If fewer than 36 objects in total can be obtained, the power table in §8 is re-read for the actual K before any run, and this is recorded as an addendum.
- The object mix defines the population the results generalise to (mostly adversarial EGAD shapes, 6 household objects). Per-object results let a reader re-weight them.

### 4.2 Scenes
- *m* = 10 placements per object: seeds 2000–2009, a range not used before.
- Seeds 2000–2004 are each object's **selection** set; 2005–2009 its **evaluation** set.
- Seeds **1700–1799** are reserved for developing and timing the pilot code, and **1800–1809** for the restore check. Both are excluded from all results.

### 4.3 Attempts and depth-noise seeds (per scene)
- **First attempt:** each network (H, L) on the initial scene, R0 = 4 noise seeds.
- **Attempt 2:**
  - from the state after the first failing seed of each network: each option in {H, L, Hm20, Lm20}, R1 = 4 noise seeds
  - Hm10, Lm10, Hm30 and Lm30, 2 noise seeds each, for the radius sensitivity
  - the hand-placed oracle, once per state
- **Attempt 3:** from the state after the first failing seed of each attempt-2 option in {H, L, Hm20, Lm20}: each option in {H, L, Hm20, Lm20}, R2 = 2 noise seeds. The mask accumulates both failed centres.
- **Noise seed formula:** 10⁶·(object index) + 10⁴·(placement seed − 2000) + 100·(node index) + r. Node indices are numbered in a fixed tree order defined in the pilot script.

### 4.3b Step 4 attempt tree for each real edge model (owner, item 2)

Same 480 scenes and the same saved on-robot states as above. E = the edge model; Em = the edge model with the 20 mm mask.
- **First attempt:** E on the initial scene, R0 = 4 noise seeds. Used by (b).
- **After E's own failure:** the state after E's first failing seed is saved. From it: {E, Em, H, L}, R1 = 4. From the first failing seed of E and of Em: {E, Em}, R2 = 2. So E's retries after its own failures are **measured, not assumed independent**.
- **After on-robot failures** (used by (a)):
  - from every saved attempt-2 state of the on-robot tree: {E, Em}, R1 = 4
  - from every saved attempt-3 state: {E}, R2 = 2
  - from the first failing seed of E at attempt 2: {E, Em}, R2 = 2
- Noise seeds follow the same formula, with node indices continuing the tree order.
- **At most two edge models** (owner, item 8). Before Step 4 runs, the owner approves the specific models (§5). Their laptop CPU time sets only the compute budget. **In the shift model, a real edge model's latency is a published GPU latency, with its source**, not laptop CPU time (owner, item 3). The tree above is fixed.

### 4.4 Shift-level evaluation
- Robot profiles: industrial and light (`sim/params.py`, unchanged).
- **Primary scenario:** mid-aisle access point, 3GPP InF channel, 8 h shift from a full battery.
- **Secondary scenarios:** end-of-aisle and two access points; the four NIST channel fits; the 4.5 h budget.
- Shift seeds: tuning 0–29; evaluation 1000–1029 (new).

### 4.5 Cluttered-scene condition
- 30 scenes of 3 objects each, drawn from the same object pool by seed (placement seeds 3000–3029).
- Same attempt tree, with success = any object delivered.
- **Feasibility gate:** ≥ 90% of scenes settle with all 3 objects inside bin A and the camera view clear. This is checked first.
- If the gate fails, the problem statement changes from bin picking to single-object picking, and this is recorded.
- If it passes, the clutter estimates are reported, and the clutter point estimate of the ceiling gain must be ≥ 0. If it is negative, that is reported next to the outcome.

## 5. Policies

**R (robot only).**
- First attempt: H or L.
- Attempts 2 and 3: stop, H, L, Hm or Lm. Attempt 3 is allowed only if attempt 2 did not stop.
- That gives 42 sequences, which include failure memory (masking), model switching and giving up early.
- **Reference:** HHH.

**O.** R plus "offload": GR-ConvNet on the edge, on JPEG-quality-20 depth, where the radio map says the link is up. Outside coverage it is replaced by a fixed on-robot fallback that is part of the policy. Its success comes from the same saved states, with GR-ConvNet run on the compressed frame.

**E_after, way (a).** O plus the edge model at attempts 2–3 where the link is up, with an on-robot fallback outside coverage.
- **Ceiling (Step 3):** success 0.975 [source: Phase 1 hand-placed grasps, 117/120] on every post-failure state; an attempt-3 call after an edge failure also succeeds with 0.975; latency and radio as Phase 1's offload path.
- **Real model (Step 4):** success measured from the saved states (§4.3b), including retries after its own failures; latency from a **published GPU inference time with its source**, plus Phase 1's upload and round-trip model; energy as Phase 1's offload path.

**E_all, way (b).** The edge model at every attempt where the link is up, with an on-robot fallback outside coverage.
- **Ceiling:** 0.975 at every attempt.
- **Real model:** first attempts and retries measured as in §4.3b.
- Within coverage, attempts 2–3 may use E, Em, or (after an E failure) H or L, as measured. These choices are part of the policy and are selected like the R sequences.

**GPU on the light robot.** Phase 1's model unchanged: the heavy network wakes the add-on GPU (3.5 s), which sleeps after the idle timeout.

## 6. Estimators

- **First-attempt rate** of network *m*: the mean over scenes of each scene's success fraction over R0 seeds.
- **Post-failure success** of option *o* after network *m* failed, failure-weighted:
  r = Σ_s (1 − p̂_s,m) · r̂_s,o / Σ_s (1 − p̂_s,m),
  where r̂_s,o is the success fraction from scene *s*'s saved state.
- **Prediction from scene difficulty alone:**
  r_pred = Σ_s k_s(R0 − k_s) / (R0(R0 − 1)) / Σ_s (R0 − k_s)/R0,
  where k_s is the number of first-attempt successes on scene *s*. This is unbiased for E[p(1 − p)] / E[1 − p].
- **Repeat effect** = r(same, unmasked) − r_pred.
- **Items per shift.** The shift simulator's retry model becomes an *empirical scene tree*:
  - each item draws a scene from the evaluation set
  - attempt outcomes are Bernoulli with that scene's node estimates
  - attempt durations follow §3, item 4
  - aborted and lost outcomes are handled as in §3
  - point estimates come from the shift simulator, averaged over the 30 evaluation shift seeds

## 7. Analysis

### Guardrail baselines (owner, item 4)

Every comparison has a named baseline. A policy's abandonment may exceed its baseline's by at most 1 percentage point (point estimate; the upper 95% bound is reported).

| Step or comparison | Baseline for the 1-point guardrail |
|---|---|
| Selecting the best R | HHH |
| Selecting the best O, E_after and E_all | The selected R |
| H2: R against HHH | HHH |
| H3, H4a: E_after against R | The selected R |
| H4b: E_all against R | The selected R |
| H5: E_after against E_all | The selected E_all (checked in the test; if E_after exceeds it by more than 1 point, H5 fails) |
| Conservative check: E_after against the best R on the evaluation half | That R (reported) |

**Sensitivity of the baseline.** The best R policy is also reported when the R selection uses no guardrail, or the baselines H (stop after one attempt), LLL or HLH. With strong repeats, giving up after the first failure can maximise items per shift by abandoning more items, so the choice of baseline matters. The planning model's version is in §8.

### Policy selection
- **Latency limit** (owner, item 3): **every policy must keep the 95th-percentile perception latency at or below 1 s**, as in Phase 1. Perception latency runs from image to grasp pose, including GPU wake-up on the light robot and any upload. It is computed in the shift simulator for each policy and robot, and a policy that exceeds 1 s is excluded from selection and listed as excluded.
- Policies are chosen on the selection placements and tuning shift seeds, with the guardrails above.
- They are evaluated on the evaluation placements and evaluation shift seeds.
- Point estimates use only the evaluation placements.

### Intervals — the method follows the recheck in §8
- **Primary interval: "cond" bootstrap.** The selected policies are kept fixed. Objects are resampled with replacement, then evaluation placements within each object. **B = 50,000** (owner, item 8), seed 20261222. B is large so that the most extreme Holm level (α/16 with the coverage correction and at most 8 tests) is read from enough replicates. Fallback, decided now on runtime alone: if one bootstrap family needs more than 2 h of CPU, B = 10,000 for that family, and this is logged.
- This interval targets the true value of the policies the pilot selected. Selection bias is handled by the conservative check, not by the interval.
- **Also reported, alongside every primary interval:** the v1 "full" bootstrap, which re-selects the policies in each replicate (B = 2000).
- **Coverage correction** (owner, item 5; evidence in §8):
  - The recheck at 48 × 10 found the cond 95% interval's coverage below 0.93 for one confirmatory comparison: (b) E_all against R, **0.920** at edge success 0.55. Way (a) and H5 reached 0.930 at that case.
  - **Correction, applied to every confirmatory comparison except H1:** every bound is read from the cond bootstrap at **α/2 instead of α**, with Holm applied on top. In other words, the 97.5% interval is used wherever a 95% one is nominal; equivalently, the Holm number of tests is doubled.
  - Under every planning truth this gives coverage of **0.956–0.998**.
  - The v1 "full" bootstrap does not fix it (minimum 0.926), and an object-only bootstrap is worse (minimum 0.886).
  - H1 uses a 90% interval (TOST at α = 0.05). Its coverage is 0.922–0.984, above the nominal 0.90, so it is left as it is.
- Items per shift inside the bootstrap use the renewal–reward closed form, which extends `scripts/closed_form.py` to sequence policies, with separate durations for successful and failed attempts. Before the bootstrap, it must match the shift simulator within 0.5% on the point estimates of every reported policy. If it doesn't, the bootstrap uses the simulator with B = 500.
- Shift-seed variance is added: the half-width becomes √(h_boot² + (z·SE_shift)²).

### The tests
- **3% test.** Passes when (1) the estimate is ≥ 3%, (2) the Holm-adjusted lower bound is > 0, and (3) the guardrail holds. With the coverage correction, a family of k tests compares its smallest p-value at α/(2k), the next at α/(2(k−1)), and so on, with α = 0.05. Whether the lower bound also exceeds 3% is reported separately.
- **Gate rule (H3a, H3b).** The lower bound, Holm-adjusted across the 4 gate tests, exceeds 3%.
- **Upper-bound rule** (for B, C and D). The Holm-adjusted upper bound is below 3%.
- **Conservative check** (required for every "way passes" and for the gate, for (a) and (b) separately). The edge policy's gain is also ≥ 3% (point estimate) against the R policy that does best on the evaluation half. That is the most favourable comparator for R.
- **Equivalence (H1).** TOST on the bootstrap 90% interval of the difference.

### Other outputs
- **Break-even success** (owner, item 4), computed per bootstrap replicate and reported with 95% intervals, for **both ways and both robot profiles**:
  - **(a) e\*_after:** the constant success of an edge model at attempts 2–3 where the link is up.
  - **(b) e\*_all:** the constant success of an edge model at every attempt where the link is up.
  - Each is computed for two targets: a **3%** point-estimate gain against R, and the **detectable gain of 8.0%** (80% power for H4a with the correction, §8).
- **Edge requests per delivered item** for the selected (a) and (b) policies, with 95% intervals.
- **Reporting.** Every result pooled and per object; the number of saved states per object; failures by type (not lifted / dropped in bin A / lost); measured attempt durations and arm-moving times by type; EGAD screening counts (§4.1).
- **Repeat failures by movement** (owner, item 5): post-failure success per option, reported separately for "moved" and "unmoved" failures, with the distributions of translation and rotation.
- The 95th-percentile perception latency of every selected policy, and the list of policies excluded by the 1 s limit.

## 8. Sample size (power recheck)

### v0.3 additions: the two-way gate, Step 4 families, coverage (owner's items 1, 4, 5)

**Method** [calc]. `scripts/q2_power_v3.py`; output `results/q2-power-v3/power_v3.jsonl`; tables `results/q2-power-v3/tables.md`.
- Same planning model as v2, at 48 × 10.
- 500 simulated pilots per case; B = 1,000 bootstrap replicates (vectorised; two-stage: objects, then placements).
- Holm-adjusted bounds are approximated by scaling each pilot's 95% lower or upper distance by z(1 − α/(2k)) / z(0.975). The pilot itself reads percentile bounds from B = 10,000.
- A rerun with the same seeds reproduced the first run exactly.

**Step 3 gate and Step 4, with the coverage correction** (α/2; the gate family has 4 tests, H4 12, H5 6, H2 2):

| Planning truth | Optimal gain (a) / (b) | Gate passes | via (a) | Only via (b) | Stop, show e\* | Both upper bounds < 3% | H4a power | H5 power | H2 power | Edge requests per delivered item (a) / (b) |
|---|---|---|---|---|---|---|---|---|---|---|
| Ceiling, scene difficulty only | +17.2% / +32.2% | 1.00 | 0.94 | 0.06 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 0.24 / 0.95 |
| Ceiling, strong repeats | +17.1% / +32.1% | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.24 / 0.95 |
| Ceiling, Phase 1's model right | +3.4% / +15.0% | 1.00 | 0.00 | **1.00** | 0.00 | 0.00 | 0.89 | 0.00 | 0.00 | 0.21 / 0.92 |
| Real e = 0.7, strong repeats | +11.4% / +8.2% | 0.71 | 0.71 | 0.00 | 0.29 | 0.00 | 0.99 | 0.05 | 0.99 | 0.31 / 1.32 |
| Real e = 0.6 | +8.1% / −2.8% | 0.22 | 0.22 | 0.00 | 0.77 | 0.00 | 0.83 | 0.69 | 0.99 | 0.35 / 1.53 |
| Real e = 0.55 | +6.6% / −8.4% | 0.06 | 0.06 | 0.00 | 0.89 | 0.00 | 0.49 | 0.95 | 1.00 | 0.36 / 1.66 |
| Real e = 0.5 | +3.9% / −16.6% | 0.01 | 0.01 | 0.00 | 0.75 | 0.00 | 0.16 | 1.00 | 0.99 | 0.38 / 1.81 |
| Real e = 0.45 | +2.3% / −22.0% | 0.00 | 0.00 | 0.00 | 0.36 | 0.01 | 0.01 | 1.00 | 0.99 | 0.35 / 1.95 |
| Real e = 0.3, scene difficulty only | −1.7% / −52.7% | 0.00 | 0.00 | 0.00 | 0.00 | 0.40 | 0.00 | 1.00 | 0.00 | 0.29 / 2.61 |

The gate columns on the "real e" rows show what the gate rule would do to such a model; the gate itself is applied only to the ceiling. "Edge requests per delivered item" is the estimate mean.

**What this means:**
1. **The ceiling passes the two-way gate in every simulated pilot,** even when Phase 1's independent-retry model is right. In that case it passes **only through (b)**, because a 97.5% model used from the first attempt gains about 15% regardless of how retries behave. So the gate rarely stops the pilot. When only (b) passes, Step 4 runs with A2 as its best possible outcome.
2. **Detectable gain for H4a** (12 tests, with the correction): 80% power at a true gain of about **8.0%**. Without the correction it is about 7.5%; with only 2 tests it was about 5.3% (§8 v2 below).
3. **H5** (E_after against E_all) has power 0.69 at a true +11.7% (e = 0.6). It fails by design whenever the edge model is uniformly strong (the ceiling rows).
4. **Concluding "no gain of 3%" for both ways** succeeds in 40% of pilots at a true (a) gain of −1.7%, and almost never at +2% or more. D stays likely for small true gains.
5. **Edge requests per delivered item:** about 0.2–0.4 for (a) against 0.9–2.6 for (b), so (b) uses the edge about 4–9 times as often.

**The cost of the correction** (uncorrected → corrected):

| Quantity | Uncorrected | Corrected |
|---|---|---|
| H4a power at a true +8.1% | 0.91 | 0.83 |
| H4a power at a true +6.6% | 0.63 | 0.49 |
| Gate passing via (a) at the ceiling, scene difficulty only | 0.96 | 0.94 |
| "Both upper bounds < 3%" at a true −1.7% | 0.50 | 0.40 |

**Coverage of the realised truth by nominal 95% intervals** (minimum over the 9 planning truths; 500 pilots each, SE ≈ 0.01):

| Confirmatory comparison | cond (primary) | full (v1) | obj (one-stage) | **cond at α/2 (correction)** |
|---|---|---|---|---|
| (a) E_after against R | 0.930 | 0.944 | 0.886 | **0.964** |
| (b) E_all against R | **0.920** | 0.926 | 0.904 | **0.956** |
| H5 E_after against E_all | 0.930 | 0.934 | 0.906 | **0.958** |
| H2 R against HHH | 0.946 | 0.942 | 0.912 | **0.962** |
| H1 d, 90% nominal (TOST) | 0.922 | — | — | not applied |

Per-case coverage is in `results/q2-power-v3/tables.md`.

### v0.2 recheck (diagnostics retained)

**Method** [calc]. `scripts/q2_power_v2.py`; output `results/q2-power-v2/power_v2.jsonl`; tables `results/q2-power-v2/tables.md`. It simulates the whole pilot and analysis under a planning model:
- object rates resampled from Phase 1's YCB objects with logit jitter
- scene difficulty on the logit scale (SD 1.0) plus a network term (SD 0.5)
- post-failure success reduced by a repeat strength ρ
- the edge model at success e, with the link up for 90% of items
- time-only items per hour: 8 s travel, 12 s per attempt unless stated

There are 200 simulated pilots per case and B = 300 bootstrap replicates per pilot. A rerun with the same seeds reproduced the first run exactly. The v1 table (`results/q2-power/`) is superseded.

**Why v1 looked inconsistent (owner, item 3).**
1. v1 half-widths came from a bootstrap that **re-selected the policies in every replicate** (the "full" method in the tables). So they did **not** use only the evaluation placements; the point estimates did.
2. The intervals are **asymmetric**: gains are ratios, with a long upper tail. The mean half-width overstates the distance from the estimate down to the lower bound, and that lower distance is what the 3% test uses.
3. Power depends on the **spread of the estimate across pilots** and on that lower distance, not on the mean half-width.

Worked examples at 48 × 10:

| Case | True gain | Estimate (mean ± SD) | Lower distance (95% / 97.5%) | Upper distance | Old v1 half-width | Power |
|---|---|---|---|---|---|---|
| Edge success 0.6, strong repeats | +7.6% | +8.2% ± 2.2 | 4.3 / 4.8 points | 5.6 points | 6.0 points | 0.99: estimates rarely fall below 4.8% |
| Ceiling, Phase 1's model right | +3.4% | +3.5% ± 0.4 | 0.9 / 1.1 points | — | 1.2 points | 0.93 = P(estimate ≥ 3%) ≈ P(Z ≥ −1.25) |

In the first example, the 4.3-point lower distance ≈ 1.96 × 2.2, so the lower side is about right; the upper side is wider.

**Primary interval: "cond".** The selected policies are kept fixed and only evaluation placements are resampled (two-stage: objects, then placements). This is the method fixed in §7. It is 0.5–1 point narrower than "full", with similar coverage.

**Diagnostics, E_after against R, 48 × 10** (cond intervals; truths from the planning model):

| Planning truth | Optimal truth | Estimate mean | Estimate SD | Bias vs realised / vs optimal | Coverage of realised / optimal | Power (3% test) | P(lower bound > 3%) | P(upper bound < 3%) |
|---|---|---|---|---|---|---|---|---|
| Ceiling, scene difficulty only (ρ = 0) | +15.7% | +16.7% | 4.0 | +0.5 / +0.9 | 0.98 / 0.98 | 1.00 | 1.00 | 0.00 |
| Ceiling, strong repeats (ρ = 0.6) | +16.3% | +17.2% | 4.3 | +0.6 / +1.0 | 0.93 / 0.92 | 1.00 | 1.00 | 0.00 |
| Ceiling, Phase 1's model right | +3.4% | +3.5% | 0.4 | +0.0 / +0.0 | 0.99 / 0.99 | 0.93 | 0.04 | 0.00 |
| e = 0.7, strong repeats | +11.3% | +11.3% | 3.1 | −0.4 / +0.0 | 0.93 / 0.94 | 0.99 | 0.90 | 0.00 |
| e = 0.6, strong repeats | +7.6% | +8.2% | 2.2 | +0.2 / +0.6 | 0.97 / 0.96 | 0.99 | 0.55 | 0.00 |
| e = 0.55, strong repeats | +6.0% | +6.1% | 2.2 | −0.1 / +0.2 | 0.96 / 0.95 | 0.88 | 0.20 | 0.00 |
| e = 0.5, strong repeats | +4.1% | +4.6% | 2.0 | +0.1 / +0.5 | 0.95 / 0.94 | 0.66 | 0.07 | 0.00 |
| e = 0.45, strong repeats | +2.3% | +2.9% | 1.9 | +0.2 / +0.6 | 0.99 / 0.97 | 0.27 | 0.00 | 0.04 |
| e = 0.3, scene difficulty only | −1.9% | −2.3% | 1.5 | −0.7 / −0.3 | 0.95 / 0.97 | 0.00 | 0.00 | 0.63 |

Estimate SD and bias are in percentage points. "Realised" = the true value of the policies the pilot actually selected. "Lower" and "upper bound" are the Holm worst-case 97.5% bounds.

**Corrected detectable gain.**
- With heterogeneous objects and strong repeats, the 3% test has **80% power at a true gain of about 5.3%** and 90% at about 6.3% (interpolated between the e = 0.5, 0.55 and 0.6 cases).
- v1's "about 7%" was too conservative.
- The **gate rule** (lower bound > 3%) needs much more: power is 0.55 at +7.6% and 0.90 at +11.3%. The ceiling (+15.7% or more in these truths) passes in every simulated pilot. Under Phase 1's model (+3.4%) it fails, as it should, and the pilot stops to show e\*.
- **"No gain of 3%" is hard to conclude.** At a true gain of −1.9%, only 63% of pilots bound it below 3%; at +2.3%, only 4%. Outcome D (inconclusive) is therefore likely whenever true gains are between 0% and about 4%.

**Selection bias.** Against the optimal truth, the estimate runs +0.0 to +1.0 point high for E_after against R. Against the realised truth it is within ±0.7 point. The conservative check averages 0.3–1.4 points below the estimate; for example, at e = 0.6 it averages +7.9% and is ≥ 3% in all 200 pilots. Coverage of the cond interval is 0.89–0.99 across all cases. The exception is E_after against E_all at e = 0.45, a heavily skewed ratio, where coverage of the optimal truth is 0.60 because of selection bias.

**Other comparisons (48 × 10, cond):**
- **H5, E_after against E_all:** power 0.93 at a true +11.7% (e = 0.6); 0.14 at +2.6% (e = 0.7). At the ceiling, E_all is better by about 11%, so H5 fails there by design. A model that is uniformly strong gives A2.
- **H2, R against HHH:**
  - power 0.98–1.00 under strong repeats (true +12.8% to +14.0%)
  - under scene difficulty only (true +0.5% to +0.7%): 0.00, and the upper bound is below 3% in only 26–28% of pilots, so that case gives D
  - under Phase 1's model (true 0.0%, SD 0.4): the upper bound is below 3% in 99%

**Design check.** At e = 0.6:

| Design | Estimate SD | Coverage | Power |
|---|---|---|---|
| 48 × 10 | 2.2 points | 0.97 | 0.99 |
| 24 × 20 | 3.6 points | 0.89 | 0.88 |

So **48 × 10 stays**.

**Failed attempts at 6 s instead of 12 s** (item 7 sensitivity):
- ceiling gain +16.3% → +11.6%
- e = 0.6 gain +7.6% → +6.4%; power still 0.99; P(lower bound > 3%) 0.55 → 0.48
- R against HHH +13.7% → +8.1%

Shorter failures make retries cheaper, so every gain shrinks. The measured durations (§3, item 4) matter.

**Guardrail baselines in the planning model** (best R in the true population; item 4):

| Baseline | Strong repeats (ρ = 0.6) | Scene difficulty only (ρ = 0) | Phase 1's model |
|---|---|---|---|
| None, H (stop after one) or LLL | **H**: give up after the first failure; about 25% abandoned | **H** (LLL: HH) | HHH |
| **HHH** (pre-registered) | **HLm**: H, then L masked, stop; about 15–16% abandoned | **HHL**; about 9% abandoned | HHH |
| HLH | HLmHm; about 11–12% abandoned | HHL | HHH |

The best R policy does change with the baseline. Without a guardrail, giving up early wins by abandoning about a quarter of items. This is why the baseline is fixed at HHH, Phase 1's practice, and the alternatives are reported only as sensitivity.

**Limits of the calculation.**
- ρ, the scene SD and the object mix are planning assumptions. The pilot measures them.
- The real edge model's first-attempt success is assumed equal to its post-failure success e.
- The offload path O was not simulated: in a time-only model it equals R.
- The time-only model has no energy or battery.
- 200 pilots per case give coverage estimates with an SE of about ±0.015.

## 9. Compute and pacing

- **Size.** About 24,000 single-object trials (48 objects × 10 placements × about 50 trials per scene), plus about 8,000 for the 10 and 30 mm mask sensitivity and about 1,800 clutter trials [calc]. Screening runs no grasps.
- **Time, corrected in v0.4.** The v0.3 figure of 0.33 s per trial was wrong: Phase 1's 1,260 trials in 409 s used **10 worker processes**.
  - Measured on development seeds 1700–1705: **1.76 s per trial** with one process [measured, 2026-12-22], including building the world.
  - About 31,000 trials therefore need roughly 10–15 CPU-hours.
  - The CPU passes 75 °C within about 2 s of single-process load, so under the pacing below the wall time is estimated at **2–4 days**.
  - The owner decides whether to change the pacing; the design is unchanged either way.
- **Pacing** (owner's rule, 2026-12-22) [choice]:
  - one process, single-threaded, at `nice 19`
  - each piece is one object's 10 scenes, and starts when Tctl < 75 °C and the laptop is on AC power
  - inside a piece, work pauses only when Tctl reaches 75 °C, and resumes below 70 °C
  - no fixed rest between pieces
  - results are written after every piece, so a stop loses nothing; jobs are never paused with SIGSTOP
- **Pilot order:**
  0. restore check (seeds 1800–1809); stop if it fails
  1. EGAD download and screening; stop if fewer than 36 objects in total
  2. clutter feasibility gate
  3. single-object tree
  4. clutter tree
  5. closed-form validation
  6. shift-level analysis, Step 3 gate
  7. stop and report to the owner

## 10. What this pilot cannot support

- Real sequential-failure rates: PyBullet friction contact, rigid objects, synthetic depth noise.
- Absolute items per shift or energy: datasheet power figures; GPU sleep and wake values from forum posts only.
- Wi-Fi behaviour beyond the 3GPP and NIST fits.
- Any gripper other than the 6 cm parallel jaw, or any camera other than one fixed overhead camera.
- The ceiling model is hypothetical. The pilot only tests whether such a model *could* matter.

## 11. Outputs

The pre-registration, the `scripts/q*` scripts and `results/q*` are committed before the first trial; the commit hash is at the top of this file. The pilot's manifest records the commit it ran from.


- `scripts/q3_pilot_tree.py` (trials)
- `scripts/q3_pilot_shift.py` (shift-level analysis)
- `results/q3-pilot-<hash>/`: raw trial rows, saved-state index, measured durations, screening log, manifest with commit and file hashes
- `docs/phase2/pilot_report.md`

## Addenda

### Addendum 1 — 2026-12-22 23:51 IST: EGAD source, non-watertight meshes, selection thresholds (owner's instruction; before screening)

**Source.** The official QUT data server for EGAD (`data.researchdatafinder.qut.edu.au`) was unreachable on 2026-12-22: connections timed out from the owner's network, and a second network path got "connection refused". On the owner's instruction, the 49 evaluation meshes come from a copy in **github.com/pearl-robot-lab/neugraspnet**:
- commit `baf9dc14041459b7831d9a2273a56c2805ca84b6`, path `neugraspnet/data/egad_eval_set`, checked out into `ext/neugraspnet`; the source copy is not committed. *Corrected in Addendum 7 (2026-12-23):* the 42 prepared objects the pilot uses are committed, with EGAD's BSD 3-Clause licence, as `results/q3-pilot/egad_eval_42_prepared.tar.gz`. Only that folder is checked out; the work tree is not a sparse checkout. The original text of this line said "sparse checkout into `ext/neugraspnet` (not committed)".
- 49 `.obj` files, A0 to G6, as expected
- the SHA-256 of each file is in `docs/phase2/egad_eval_set_sha256.txt`
- the repository is used as data only; none of its code was run
- **the owner reports** that its shapes match a second copy in `Hongyoungjin/posenet-datagen-isaac` apart from scale and position (the owner's check; not re-run here)
- licence (corrected in Addendum 5, 2026-12-23): **BSD 3-Clause**. The dataset's official record at researchdata.edu.au points to the `LICENSE` file in github.com/dougsm/egad, which is the BSD 3-Clause licence (Copyright (c) 2020, Doug Morrison, Australian Centre for Robotic Vision, QUT; file read 2026-12-23). The original text of this line said the copy carried no licence file and the licence could not be read.

If the official server returns, its evaluation files will be compared with this copy and the result reported. The object list will not change once trials have started.

**Meshes that are not watertight.** B4, B5, C5 and D4 have non-manifold edges (1, 3, 1 and 1; no boundary edges; counted by `scripts/q3_prepare_egad.py`); the other 45 are watertight.
- For these four, **volume, and so mass, comes from the V-HACD collision shape** (the sum of its convex pieces) instead of the mesh (owner's instruction).
- Their **centre of mass** also comes from the V-HACD shape. This is my choice, for the same reason: the mesh-based centroid of an open mesh is unreliable.

**Selection, replacing §4.1 step 4 and the training-set top-up** (owner's instruction):
- **42 or more** evaluation objects qualify: continue with 42 (stratified draw, seed 1999, if more than 42) plus the 6 YCB objects, K = 48.
- **30 to 41** qualify: continue with all of them plus the 6 YCB objects. Before any trial, the power table is re-read for that K, and the reading is recorded in a further addendum.
- **Fewer than 30:** stop and wait for the owner.
- The training set is not used.

### Addendum 2 — 2026-12-22 23:51 IST: the restore check failed; trials on hold

The pre-registered restore check (§3, item 2; seeds 1800–1809) was started on 2026-12-22 and stopped after 20 of 60 scenes.
- **YcbBanana passed all 10 scenes. YcbFoamBrick failed 8 of 10:** the outcome or final object pose after a restore did not match.
- The run also lacked the temperature pause and reached 84 °C. The pause has since been added to every stage.

Diagnosis on development seeds (1710–1716; excluded from all results):
- **Two freshly built worlds running the same attempts are exactly deterministic:** 0 mismatches in 8 comparisons.
- `pybullet.restoreState` does not reproduce runs exactly, whether it restores in place or into a freshly built world; for example, 5 of 6 first attempts differed after restoring the initial state. One restored post-failure attempt lost the object where the uninterrupted run did not.
- `deterministicOverlappingPairs = 1` (added to the trial code) and disabling sleeping each reduced the mismatches but did not remove them.
- PyBullet's saved state evidently omits some solver state (contact or warm-start caches).

**No pilot trial has run.** A different restore method (rebuild the world and replay the attempt history, which is exact because fresh worlds are deterministic) would change §3 item 2. It waits for the owner's decision.

**Open issue for the owner.** §5 says the offload path O takes its success from "the same saved states, with GR-ConvNet run on the compressed frame", but the §4.3 tree has no compressed-frame option. Either an option (GR-ConvNet on JPEG-20 depth) is added to the tree, or O's success is taken as equal to H's (Phase 1: compression made no detectable difference, p = 0.75). The owner decides.

### Addendum 3 — 2026-12-23 00:18 IST: the EGAD screen failed the selection rule; stopped for the owner

The screen ran as pre-registered (§4.1 steps 1–3 with Addendum 1): 49 evaluation meshes, longest dimension scaled to 8 cm, screening seeds 1900–1909, hand-placed oracle band search only, no grasp executed. Output: `results/q3-pilot/screening.json` and `objects.json`.
- **6 of 49 qualify** (band on ≥ 8 of 10 placements): E1, E2, E4, F2, F6, G2. Band counts: 0 on 42 objects, 2 on B1, 9 on E1, 10 on the other five.
- That is **fewer than 30**, so by Addendum 1 the work stops and waits for the owner. `select` exited with code 3 as designed.
- A first run was interrupted by me after 25 objects to inspect the meshes. The full rerun reproduced those 25 counts exactly.

**Cause.** The gripper opens to 6 cm in total (the oracle needs a band at least 0.5 cm narrower). Most EGAD shapes are compact: at 8 cm longest, the median smallest extent is 7.4 cm and only 11 of 49 have any extent under 5.5 cm. The 8 cm rule in §4.1 step 1 was my choice in v0.2 and does not fit this gripper. EGAD's own preparation script scales each mesh to the gripper: longest dimension equal to the gripper width, then, if the smallest dimension exceeds 80% of that width, down until it equals 80% (Morrison et al., `scripts/prepare_meshes.py` in the EGAD repository).

**No plan change has been made.** Any change of scale rule, and whether the screening seeds 1900–1909 may be reused for a second screen, wait for the owner. No pilot trial has run.

### Addendum 4 — 2026-12-23 01:35 IST: analysis code (not yet frozen), replay candidate, decisions for the owner

**Analysis code, written on made-up data only.** `sim/scene_tree.py` (the empirical scene tree in the shift simulator, and the closed form) and `scripts/q3_pilot_shift.py` (every Step 3 output in §2 and §7, the gate decision, and the secondary analyses). Tests: `tests/test_q3_analysis.py` with `tests/q3_synthetic.py`, which generates rows in the pilot's format from known node probabilities. All 24 tests pass:
- **Planted gain** (strong repeat failures): the estimates of (a) and (b) are within 3 points of the true gain of the selected policies, the truth lies inside the corrected interval, and the gate passes.
- **Planted zero gain** (edge success set so that the best (a) policy has zero true gain): the estimate is within 3 points of zero, the truth lies inside the interval, and the gate test is not passed.
- **Planted repeat failures**: the repeat effect and the scene-difficulty part are recovered within 0.05 and 0.04, and with independent retries the repeat effect's interval covers zero.
- **Phase 1**: with independent retries the scene tree reproduces Phase 1's published items per shift (`results/p0-5-e5c2dd8`) run for run (difference 0.0%) for always-heavy, always-light and always-offload, both robots, all three access-point layouts, measured and household objects.
- Closed form against the simulator, Holm step-down, the two-stage bootstrap weights, and the loader.

The commit of the analysis code will be recorded in a later addendum, after the decisions below, and only then will pilot results be opened. No pilot result exists.

**Choices fixed in the analysis code before any result** (listed in its docstring): 'error' rows count as lost; a reachable node without trials would take the scene's first-attempt rates and is reported (none expected); the closed form takes two GPU quantities per policy from the simulator run of that policy; break-even and the v1 full bootstrap select with the closed form; the conservative comparator uses the same selection rule on the evaluation half; the clutter direction check evaluates the policies selected on single objects; the break-even grid is 0.00–1.00 in steps of 0.01 and a crossing whose previous grid point has no policy passing the guardrail is reported as left-censored.

**Finding about the pre-registered closed-form check (§7).** Against the simulator's point estimates on the 30 evaluation shift seeds, the closed form differed by up to 0.54% on made-up data, which would send that robot's bootstrap to the simulator with B = 500. Against 300 extra shift seeds (5000–5299) it agrees within 0.1% for every policy on both robots. The 30-seed gaps are the simulator's own Monte Carlo error (standard error 0.25–0.5% per policy). The code implements the pre-registered check as the default and the 300-seed check as an option; the owner decides.

**Replay restore, candidate.** Implemented in `scripts/q3_pilot_tree.py` behind `--restore replay`; the default is still the pre-registered `saveState`. Every trial builds a fresh world and re-runs the attempts that led to its post-failure state, and each replayed attempt must reproduce its recorded outcome and pose. Development results (`results/q3-dev/`): the four restore checks pass on all 60 development scenes (seeds 1730–1739) with zero pose difference; one development scene tree ran 65 trials with 0 replay mismatches. Cost 4.23 s per trial against 2.00 s, about 2.1 times; for about 33,800 pilot trials, roughly 40 CPU hours before temperature pauses.

**Temperature.** The first test run had no temperature pause and reached 85.2 °C. The pause (75 °C, resume below 70 °C) has been added before every test and inside every long analysis stage.

**Decisions for the owner** (no plan change has been made):
1. EGAD scale (Addendum 3): keep 8 cm (6 objects qualify, so stop), or EGAD's own rule for this gripper (longest side 6 cm, smallest side at most 4.8 cm) with a second screen. On development seeds, 46 of 49 had a band with that rule. Its masses would be 20–35 g at 400 kg/m³, with 24 of 49 at the 20 g floor. The density, and whether seeds 1900–1909 may be reused, are part of this decision.
2. Restore method (Addendum 2): replay, as above, or another method.
3. O (Addendum 2): its success taken as H's, or a GR-ConvNet-on-JPEG-20 option added to the tree. Related: whether E_after's first attempt inside coverage is on the robot (as in the power analysis, `scripts/q2_power_v2.py`, and as implemented) or offloaded ("O plus").
4. Closed-form check: as pre-registered (30 evaluation seeds) or against 300 extra shift seeds.

### Addendum 5 — 2026-12-23 08:10 IST: the owner's decisions on Addenda 3 and 4 (before any pilot trial)

Recorded before any trial of any kind under these decisions. **No pilot trial has run** (the only trials so far are on development seeds 1700–1799 and the failed restore check of Addendum 2, all excluded from results). Decision 3 is the owner's corrected version, which replaced a first version before anything was run; the first version's claim that equal success for O favours the baseline is withdrawn (see the table under 3).

**1. Object size (replaces §4.1 step 1).** Each EGAD mesh is scaled by EGAD's own rule for this gripper (Morrison et al., `scripts/prepare_meshes.py`): longest dimension 6 cm (the full opening); then, if the smallest dimension exceeds 4.8 cm (80% of the opening), scaled down until it equals 4.8 cm. Density stays 400 kg/m³ with the 0.02–0.20 kg clip; masses are reported per object. The second screen reuses screening seeds 1900–1909 (screening runs no grasp, so it holds no outcome). The selection thresholds of Addendum 1 stand: 42 or more qualify → 42 plus the 6 YCB; 30–41 → all of them plus the 6 YCB, after the power table is re-read and recorded; fewer than 30 → stop.

**2. Restore method (replaces §3 item 2's `saveState`).** `os.fork()`: every trial runs in a forked copy of the process that holds the state the trial starts from, and the parent waits for it, so exactly one process works at a time. The owner's `fork_scene_tree.py` was reviewed and added as `--restore fork`. Check, before any other stage, on seeds 1800–1809 with the 6 YCB objects (60 scenes): the full scene tree (attempts 1–3, every masked option, the hand-placed grasps, the O option) is run **twice with fork** and **once uninterrupted** (a fresh world that runs the recorded attempt history in order, then the trial; this is the replay method). Pass, for every trial: (i)/(ii) the two fork runs agree; (iii)/(iv) fork agrees with the uninterrupted run; the same trials exist in all three runs; outcome identical, final object pose within 0.1 mm and 0.1°, and the controller state at the start of every trial within 1e-6 (§3 item 2's tolerances); no error rows. Exact agreement of every recorded field except timing and labels is also reported. If any check fails, replay (approved as the fallback) is used, after its own check (§3 item 2's four checks) on the same seeds. Under fork no state outlives its scene; Step 4 (§4.3b) would rebuild a post-failure state by replaying its recorded history, which the replay checks show is exact.

**3. The offload path O (replaces Addendum 2's open issue and Addendum 4 decision 3).**
- **Measured.** New first-attempt option **O = GR-ConvNet on JPEG-quality-20 depth** (Phase 1's codec, `sim/depth_codec.py`; as in Phase 1, the network and the grasp pose both use the decoded depth). R0 = 4 noise seeds per scene, **the same depth-noise seeds as H's first attempts**, recorded under a new node number (52), so no existing node or noise seed changes. Run on all 480 scenes, and also on the 30 clutter scenes (my addition, so that the clutter check can evaluate the same policies). No post-failure state is kept from an O trial.
- **Offloaded first attempt:** O's measured outcome rates on that scene.
- **Offloaded attempts 2 and 3:** H's measured node at that state, with success shifted by d = min(0, mean O − mean H at attempt 1), pooled over the scenes of the same tree (the selection half for selection, the evaluation half for evaluation). If O measures better than H, d = 0. Success does not go below 0; the amount removed is spread over the failure types in proportion to that node's own failure shares (the pooled failure mix if the node has none) [my choice].
- **After an offloaded attempt fails, the next attempt starts from H's saved failure state at the same depth** [assumption].
- **d is recomputed in every bootstrap replicate** from the resampled objects and placements (cond and full bootstrap, break-even), so its uncertainty reaches the intervals.
- **Sensitivity:** the gate and every edge comparison are repeated with O = H (O's first attempt = H's, d = 0) and with O 1.7 points below H at every offloaded attempt (Phase 1's measured difference). A pass that changes between the three versions is flagged next to the result.
- **E_after may offload its first attempt** (the plan's "O plus" wording): for every R sequence that starts with H and each choice of E or E-E, the family adds a variant whose first attempt inside coverage is O; selection chooses among all of them. E_after then has 126 policies (84 + 42). Outside coverage every variant runs its R sequence. E_all is unchanged: every attempt it makes inside coverage is the edge model.

Which side each part helps, per test (the measured O first attempt carries no assumption):

| Test | O used? | Attempts 2–3 at H + d (cap at 0) | H's failure states after an O failure |
|---|---|---|---|
| H1, the retry decomposition, option contrasts, H2 (best R vs HHH) | no | — | — |
| Gate (b), H3b: E_all vs R; its conservative check and break-even | no | — | — |
| Gate (a), H3a: E_after vs R; its conservative check and break-even | only if the selected E_after offloads its first attempt | not used | used only for a light-local fallback after an upload timeout that follows an O failure (the edge model's success does not depend on the state). Direction unknown: it helps E_after if O's failures really leave harder states than H's, and helps R if easier |
| At the ceiling: E_after vs E_all | as gate (a) | not used | as gate (a): helps E_after if O's failure states are really harder, E_all if easier |
| O vs R | yes | the cap helps R; carrying the first-attempt gap unchanged to post-failure states: direction unknown | direction unknown |
| E_after vs O | yes | the cap helps E_after; otherwise direction unknown | direction unknown |

**4. Closed-form check (replaces the §7 rule).** Against the simulator on 300 extra shift seeds, 5000–5299, with the same 0.5% limit; the simulator's point estimates on the evaluation seeds 1000–1029 remain the reported estimates.

**5. New secondary measurement.** The hand-placed grasp once on each initial scene (node 53; 480 scenes and the 30 clutter scenes). Its success rate is reported. If it is below 0.975, gate (b) is also reported with the edge model's first-attempt success at the measured rate (attempts 2–3 unchanged).

**6. Object movement.** The 5 mm / 5° split stays. Repeat failures are also reported by the distance the object moved in the failure that made the state: under 5 mm, 5–20 mm, over 20 mm (20 mm is the mask radius). Each group's count of failures is given, and no conclusion is drawn from a group with fewer than 30. No other cut-off is tested.

**7. EGAD licence.** Addendum 1 corrected: BSD 3-Clause (github.com/dougsm/egad `LICENSE`, the file the dataset's researchdata.edu.au record points to).

**8. Order.** Restore check → second screen → frozen object list → clutter gate → commit and push the final trial code → freeze the analysis code with its tests passing and record its commit here → run the trials blinded → open the results.

**9. Pacing.** One process at a time (fork children run one at a time while the parent waits), single-threaded, pause at Tctl ≥ 75 °C until below 70 °C, AC power.

**10. Status.** `docs/phase2/STATUS.md` is pushed after every stage, every 2 hours during trials, and whenever work stops: stage, trials done, errors, temperature, time left, questions for the owner. No grasp outcome appears in it until all trials are finished.

Stop conditions: the restore check fails for both fork and replay; fewer than 30 EGAD objects qualify; or the plan or the frozen code must change.

### Addendum 6 — 2026-12-23 15:40 IST: checks passed, frozen object list, final trial code and frozen analysis code (before any pilot trial)

*(header first said 15:45 IST; corrected after the trials began: commit `502d0d5`, 15:40:14 IST, was pushed before the first pilot trial started at 15:40:41 IST)*

**No pilot trial has run.** The steps below followed the order of Addendum 5 item 8.

**Restore check (fork): passed.**
- Run from commit `4864347` (clean tree), 08:33–14:53 IST, on seeds 1800–1809 × the 6 YCB objects (60 scenes).
- Each run had 2,026 trials: 1,246 after a failure, 496 at attempt 3 and 728 masked after a failure. 24 scenes had a failure subtree.
- Checks (i)–(iv) passed in every scene. Every row matched exactly, in all fields except timing and labels, between the two fork runs and between fork and the uninterrupted run. The largest pose difference was 0 mm and 4×10⁻⁶°.
- Start controller states and object poses matched. There were 0 error rows.
- Replay was not needed.
- Files: `results/q3-pilot/restore_check.json`, `restore_check_rows.jsonl`, `restore_check_fork.log`.

**Second EGAD screen.**
- The 49 meshes were re-prepared with EGAD's rule (Addendum 5 item 1).
- Screening seeds 1900–1909, 15:03–15:19 IST. Hand-placed band search only; no grasp was executed.
- **42 of 49 qualify.** Rejected, with placements that had a band out of 10: C1 0, F0 1, G1 0, G3 0, G4 0, G5 0, G6 6.
- By Addendum 1, exactly 42 qualifying means all 42 plus the 6 YCB objects, so K = 48 as in §8. No draw was made, and since K is unchanged the power table needs no re-reading.
- Masses of the 42: 20.0–45.7 g, median 22.0 g; 15 sit at the 20 g floor (20 of all 49). Per-object masses are in `results/q3-pilot/egad_eval_meta.json` and will be in the final report's per-object table.
- For comparison, on development seeds (Addendum 4) 46 of 49 had a band under this rule.

**Limitation (owner, 2026-12-23).**
- In EGAD's names, the letter (A–G) is grasp difficulty and the number (0–6) is shape complexity. Source: the EGAD project page, "A note on naming conventions", checked 2026-12-23.
- Only 2 of the 7 hardest-to-grasp objects (G0, G2) qualified. The other two rejected objects are F0 (also hard to grasp) and C1.
- **The pilot's results may understate failures on hard-to-grasp objects.**

**Correction of my reading of the labels.**
- My status messages, and a comment in `scripts/q3_prepare_egad.py` (`select`: "stratified over the complexity letter"), read the letter as complexity. It is grasp difficulty.
- The draw in `select` also stratifies on the letter alone, not on the complexity × difficulty grid that §4.1 step 4 describes.
- Neither affected anything: exactly 42 qualified, so no draw was made.
- The code is unchanged (frozen). No text in this pre-registration or in the analysis code uses the reversed reading.

**Clutter settling gate: passed.**
- 15:20–15:22 IST. 30 of 30 scenes (seeds 3000–3029) settled in bin A with the view clear; the rule is at least 90%.
- The scenes use 41 of the 48 objects; 82 of the 90 object slots are EGAD.
- File: `results/q3-pilot/clutter_gate.json`.

**Load check (owner, 2026-12-23).**
- All 48 objects were loaded once on development seed 1750 with `EDGE_ARM_YCB_ROOT=ext/pilot_objects`. No grasp was run.
- 48 built, 0 missing files, 48 settled in bin A, and both networks loaded.
- 42 objects resolve to `ext/pilot_objects` and the 6 YCB objects, through their links, to `ext/pybullet-object-models`.
- Simulator masses equal the prepared masses within 0.005 g.
- Files: `scripts/q3_load_check.py`, `results/q3-pilot/load_check.json`.

**Final trial code.**
- Commit `c3afac5`, pushed. `scripts/q3_pilot_tree.py`, `scripts/q3_prepare_egad.py` and `sim/` are identical to `4864347`, the commit that passed the restore check. `c3afac5` adds the frozen object list and the gate results.
- The trials run from the commit that carries this addendum, with no change to the trial code:
  - `EDGE_ARM_YCB_ROOT=ext/pilot_objects OMP_NUM_THREADS=1 nice -n 19 python -m scripts.q3_pilot_tree --stage tree --out results/q3-pilot`
  - then `--stage clutter-tree`.

**Frozen analysis code.**
- Commit **`9f8628b`**, pushed. It contains `scripts/q3_pilot_shift.py` and `sim/scene_tree.py` (both identical to `4864347`), `tests/q3_synthetic.py` and `tests/test_q3_analysis.py`.
- 31 tests pass on made-up data (797 s; `results/q3-pilot/analysis_tests_freeze.txt`).
- One test changed since `4864347`, before any pilot result existed:
  - The old `test_o_penalty_uncertainty_reaches_intervals` checked interval width only when the selected O policy offloads attempts 2–3, so it could pass without checking anything.
  - It now compares O|H-H-H with H-H-H directly. The penalty grid must reproduce the point estimate within 1e-4, and resampling the penalty must widen the spread by more than 5%.
- The analysis will run once, as committed: `python -m scripts.q3_pilot_shift --trials results/q3-pilot/trials --out results/q3-analysis-9f8628b`.

**During and after the trials (owner, 2026-12-23).**
- The pushed STATUS shows scenes done, not trials done, because trials per scene would show how often grasps failed.
- A watcher reads the trial files for scene errors and error rows only. If any `scene_error` appears, or error rows pass 1% of trials, it creates the trial code's PAUSE file and work stops for the owner. The trial code checks that file before every trial, and rows are written only when a scene is complete, so nothing is left half written.
- After the last trial, before any result is opened:
  1. The raw trial files are backed up and their SHA-256 recorded.
  2. The inputs are hashed again (Addendum 7).
  3. The frozen analysis runs once.
- Minor: the STATUS pushed at 15:20 IST gave the screen's end as 15:30 and the update time as 15:35. Both were wrong (15:19 and 15:20) and were corrected at 15:25.

### Addendum 7 — 2026-12-23 15:40 IST: fingerprints of every trial input (owner's instruction; before any pilot trial)

*(header first said 15:45 IST; corrected after the trials began: commit `502d0d5`, 15:40:14 IST, was pushed before the first pilot trial started at 15:40:41 IST)*

Recorded before the first pilot trial by `scripts/q3_fingerprint_inputs.py`, which reads files only. This changes neither the plan nor the trial code.

- **Objects** (`results/q3-pilot/input_objects_sha256.txt`): SHA-256 of all 234 files under `ext/pilot_objects`, with links followed.
  - The 42 EGAD objects: `visual.obj`, `collision_vhacd.obj`, `model.urdf` and `vhacd.log` for each.
  - The 6 YCB objects: meshes, collision shapes, textures, materials and `model.urdf`.
  - The preparation metadata.
  - The list is identical to the output of the owner's `find -L . -type f | sort | sha256sum` command.
- **Weights** (`results/q3-pilot/input_weights_sha256.txt`):
  - GR-ConvNet, `jacquard-d-grconvnet3-drop0-ch32/epoch_50_iou_0.94`: `67d8d2a9…`.
  - GG-CNN2, `ggcnn2_weights_cornell/epoch_50_cornell_statedict.pt`: `865d538a…`.
  - The released GG-CNN2 archive: `f71e3575…`, as in `ext/grasp_model_hashes.txt`.
- **Code and object repositories** (`results/q3-pilot/input_environment.json`):
  - ggcnn `0c50aa76`, robotic-grasping `183c6f68` and pybullet-object-models (YCB) `57cc4007`, each with a clean work tree.
  - The two network architectures are copied into `sim/grasp_nets.py`; nothing under `ext/` is imported.
  - EGAD source copy, neugraspnet `baf9dc14`: only the evaluation set is checked out, and its 49 files match `docs/phase2/egad_eval_set_sha256.txt`.
- **Versions:**
  - Python 3.11.8; PyBullet 3.2.7 (API 202010061, built Jan 29 2025); PyTorch 2.15.0+cpu; NumPy 2.4.6; trimesh 5.2.6.
  - OpenCV 5.1.0, which provides O's JPEG codec; SciPy 1.17.1; pandas 3.1.1.
  - Linux 7.3.6-arch1-1.
- **V-HACD:** `pybullet.vhacd` with pybullet's defaults, read from each `vhacd.log` and identical for all 42 objects:
  - resolution 1,000,000; max. depth 20; max. concavity 0.001; gamma 0.0005
  - plane down-sampling 4; convex-hull down-sampling 4; alpha 0.05; beta 0.05
  - pca 0; mode 0; max. vertices per convex hull 64; min. volume to add vertices 0.0001
  - convex-hull approximation 1; OpenCL off
- **Prepared EGAD files saved:** `results/q3-pilot/egad_eval_42_prepared.tar.gz`, 5.2 MB. Its SHA-256 is `ecb18e6ee96bfbc049a2d34aac830432f65eaaad8fe5d0937dbf921622412184`, also in the `.sha256` file next to it.
  - Contents: the 42 selected objects exactly as loaded (all 168 files identical to the fingerprint), their metadata, a README describing the source and the changes, and EGAD's BSD 3-Clause `LICENSE` from github.com/dougsm/egad (SHA-256 `3fa99635…`).
  - Built reproducibly: sorted names, fixed times, no owner.
  - The YCB files are not committed; their hashes and source commit are recorded.
- Addendum 1's line saying the meshes are not committed is corrected.
- **After the last trial**, before any result is opened, the same script runs into a new folder with `--compare results/q3-pilot`. If anything differs, work stops for the owner.

### Addendum 8 — 2026-12-23 15:46 IST: the watcher's pause rule (owner's instruction; an operational change made after the trials started)

The pilot trials started at 15:40:41 IST. This change was made at 15:44–15:46 IST, with 4 of 480 pilot scenes done, 0 scene errors and 0 error rows. **No grasp outcome had been seen by anyone.**

It changes only the watcher outside the trial process, which reads the trial files for scene errors and error rows. The trials were neither touched nor restarted, and the trial code and the frozen analysis code (`9f8628b`) are unchanged.

New pause rule, replacing the "any scene error or error rows above 1%" rule of Addendum 6:
1. **Any `scene_error`:** pause at once (unchanged).
2. **Error rows:** while fewer than 1,000 trials are done, pause only at 10 or more error rows. From 1,000 trials on, pause if error rows exceed 1% of all trials done.
3. **A single error row does not stop the run.** For every error row the watcher records its scene (object and placement seed), node, option, repeat, error message and time in `results/q3-pilot/error_rows_record.jsonl`, for the final report.
   - The record copies no history and no other outcome field.
   - It is not opened or pushed until all trials are finished, because a node number shows that an earlier attempt in that scene failed.
   - STATUS shows the error count.
4. **Error rows are never deleted or rerun.** The frozen analysis counts them as lost.

"Pause" means the trial code's PAUSE file. The trial code checks it before every trial, and rows are written only when a scene is complete, so nothing is left half written. The watcher then stops and the owner is told.

The rule was tested on made-up trial files before use:
- 9 error rows in 500 trials: no pause. 10 in 500 or in 999: pause.
- 10 in 1,000: no pause. 15 in 1,500: no pause. 16 in 1,500: pause.
- Any scene error: pause.
