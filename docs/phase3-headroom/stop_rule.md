# Phase 3 headroom check: stop rule and plan (pre-registered)

**Status:** committed and pushed before any simulator code was written and before any run.

**Question:** when the controller or its Wi-Fi link fails, can perfect reallocation between robots beat the best simple fix by at least 5%?

## Dated changes

- **2026-12-25 09:45 IST. The owner's first stop rule was replaced before anything ran.** The first rule (items at 60/80/95% load, 5% on the point estimate) was never committed. No simulator existed and no policy comparison had been seen. The only results read were the frozen Phase 2 setup e grasp rates and durations, which are inputs here and compare no fleet policy. So this rule is **not** a change made after seeing results.
- Any later change to the model (not the rule) made during the checks stage is logged with its time in `HANDOFF_headroom.md`, before the main run.
- **2026-12-25 13:10 IST. Stricter rule for whole-floor Wi-Fi outages (WA), owner's instruction; the main run was in progress.** Details are in §1a and §2 (LOCAL).
  - **No main-run result had been read.** Only the progress log had been looked at.
  - **WA gaps seen before this change, all in development smoke tests:**
    - **Full load, 8 robots, test seed 2000** (items; C1 with queue 8):
      - one 60-min outage: PERFECT 3,219, C1 2,971 (+8.3%), C0 2,838;
      - 15 min × 3: PERFECT 3,219, C1 3,227;
      - 5 min × 10: PERFECT 3,219, C1 3,213.
    - **80% and 95% load, 8 robots, test seed 2000, 15 min × 3** (mean delivery time):
      - 80%: PERFECT 157 s, C1 (queue 8) 300 s, C0 372 s;
      - 95%: PERFECT 206 s, C1 541 s, C0 858 s;
      - no order was late at 30 min in any of these. At 95%, C0 had 876 of 1,393 orders late at 15 min, and the no-disturbance run had none.
    - **60% load, 4 robots, tuning seed 1000, 15 min × 3:** on time at 15 min, PERFECT 455, C0 and C1 451.
  - This change only makes a WA pass harder. Nothing else in the rule changes.

## 1. Stop rule (owner's wording, 2026-12-25; do not change after seeing results)

In each case, compare PERFECT with the best of C1 to C4.

- **Items pass:** PERFECT delivers at least 5% more items than the best simple fix at **full load** (orders always waiting), and the lower 95% bound of the gain is above 0.
- **Service pass:** at 60, 80 or 95% load, PERFECT delivers at least 5 percentage points more of the shift's orders on time, with the lower 95% bound above 0, for **at least two of the three deadlines** (15, 30, 60 min).
- **Neither pass in any case: STOP.**
- **Any pass is "pending":** list the outage length, share of the shift lost and load it needs. The literature session must show that such outages really happen.
- The two kinds of pass are reported separately. A service pass is never described as "more items".
- Items at 60, 80 and 95% load are reported but do not count for the verdict.

**How the thresholds are read:** "at least 5%" and "at least 5 points" apply to the point estimate (the paired mean over test seeds). "Lower 95% bound above 0" is the 2.5th percentile of the paired bootstrap.

**Best simple fix:** chosen separately for each measure (items at full load; on-time share at each deadline) and for each case, on the tuning seeds, among C1 (each queue length), C2, C3 (each queue length) and C4. It is then compared with PERFECT on the test seeds.

### 1a. Whole-floor Wi-Fi outages (WA): stricter (dated change, 2026-12-25 13:10 IST)

- **60/80/95% load:** a WA case passes only if **LOCAL** passes the rule above, against the same best simple fix. If only PERFECT passes, the case is reported as **"needs a surviving link for new orders"**, not as a pass.
- **Full load:** the whole backlog is known before the outage, so LOCAL = PERFECT. A WA items pass must also pass the items rule against **C1 with a queue of 16** and against **C1 with a queue of 32**, each separately, on the same test seeds.
- LOCAL is run only on WA cases, with the same seeds. All other results are reused unchanged.

**Multiplicity:** the rule tests many cases at an unadjusted 95% level. That is the owner's rule. As a description only, the result also says how many passes would survive a Holm correction.

**Secondary, descriptive only (not part of the verdict):**
- PERFECT against the best of C1 to C3, which needs no extra robot.
- For any passing case: C1 and C3 with queues of 16 and 32 tasks, to show whether a longer (no longer "short") queue closes the gap.

## 2. What is simulated

A small discrete-event fleet simulator, CPU only (`scripts/phase3/`). Simulation only.

**Not modelled (stated in every result):** traffic jams, robot-to-robot blocking, battery charging, travel through a dead Wi-Fi zone (connectivity is checked only where a robot needs a new task), and anything a robot does with Wi-Fi other than receiving tasks and reporting.

**Warehouse** ([A] = assumption without data):
- Floor 40 m × 20 m, split into 4 zones (10 m strips) [A]. One pack station per zone on the front edge (x = 5, 15, 25, 35 m; y = 0) [A].
- Pick locations uniform over x 0–40 m, y 2–20 m [A]. Manhattan distance at 0.5 m/s (the repository's AGV cruise speed, `sim/params.py`).
- Robots start the shift at the pack stations, in turn. Shift 8 h.

**Orders** [A]:
- Each order has 1 + Poisson(1.5) items (mean 2.5), all at one pick location, 8 s apart (the repository's 8 s between pick stations).
- It is dropped at a random pack station; unloading takes 10 s.
- At 60, 80 and 95% load, orders arrive as a Poisson process at load × the fleet's saturation throughput. The saturation throughput is measured in the simulator with no disturbance, on calibration seeds.
- **Full load:** a backlog of orders is waiting from the start and never runs out.

**Picks: setup e of the final experiment** (`results/q10-final/`, read only):
- Up to 3 attempts per item. Outcome rates per attempt are pooled over all of e's trial rows:

  | Attempt | Success | Not lifted | Dropped in bin | Lost (item ends) | Timeout | n |
  |---|---|---|---|---|---|---|
  | 1 | 0.8042 | 0.0889 | 0.0120 | 0.0944 | 0.0005 | 2,160 |
  | 2 | 0.5251 | 0.2968 | 0.0228 | 0.1553 | 0 | 219 |
  | 3 | 0.1857 | 0.6286 | 0.0143 | 0.1429 | 0.0286 | 70 |

- Durations by outcome (the frozen analysis's scaled medians): success 12.0 s, not lifted 9.13 s, dropped or lost 13.56 s, timeout 30.11 s.
- An item that is lost or fails three times is abandoned (not delivered). Item success 0.863, as in the final result.
- Each item's attempt outcomes are drawn from the seed, so every policy sees the same outcomes for the same item.

**Task assignment, the same for every policy when connected:**
- First come, first served: a robot that needs a task takes the oldest waiting order.
- When several reachable robots are idle, the order goes to the nearest one.

**Robot breakdown:**
- The robot stops. The failure becomes known **30 s** later in every policy [A], through an alarm that does not need Wi-Fi. Handing out its tasks needs a working coordinator (the controller, the backup, or PERFECT's peers).
- Once known, its current order (re-picked from scratch; items on board are not delivered) and any preloaded orders go back to the waiting list.
- It is repaired after the outage length. If it is repaired before the failure is known, it resumes its order.

**Policies:**
- **C0:** central controller only. A robot that cannot reach the controller finishes its current order, then waits.
- **C1:** C0, plus each robot holds a queue of up to Q preloaded orders, Q tuned over {1, 2, 3, 5, 8}.
  - While connected, the queue changes nothing: the controller may move a queued order at once, so C1 assigns exactly as C0 does.
  - When a robot becomes unreachable, its queue is fixed. It holds the first Q orders the same first-come rule would give it, and no other robot takes them.
  - The robot works through the queue offline. When it reconnects, any left are released.
- **C2:** C0, plus a backup controller with full state that takes over 5, 30 or 60 s after the controller fails. It does not help while Wi-Fi is down. The takeover delay is part of the case, not a tuned value.
- **C3:** C1 + C2.
- **C4:** C0, plus one spare robot. The spare joins from the middle of the front edge once a breakdown is known and a coordinator is up. It leaves at its next task end after the repaired robot is back.
- **PERFECT:** the same assignment, but every robot always has full information instantly, even during an outage. Breakdowns still take 30 s to become known. This is the best any peer-to-peer system could do, not a real method.
- **LOCAL** (added 2026-12-25 13:10, WA cases only): as PERFECT, but during a whole-floor Wi-Fi outage robots share only the orders that arrived before it began. Orders arriving during the outage wait until Wi-Fi returns; their lateness still counts from their arrival.
- **Assumption for controller outages (K, and K within ALL):** the order system stays up and reachable over Wi-Fi. That is how the backup controller (C2, C3) and PERFECT receive new orders while the central controller is down.

## 3. Disturbances and cases

**Types:**
- **B:** one robot breaks down (a random robot for each event).
- **S2, S3:** orders arrive at 2× or 3× the rate for 30 minutes (60/80/95% load only; meaningless at full load).
- **K:** the central controller is down.
- **WP:** Wi-Fi is lost in one zone (a quarter of the floor, a random zone for each event).
- **WA:** Wi-Fi is lost on the whole floor.
- **ALL:** B, K and WP together, each with the same length and share and placed independently; plus S3 at 60/80/95% load.

**Sweep** (swept values, not real failure rates):
- Outage length L: 10 s, 1, 5, 15, 60 min. Share of the shift lost: 0.1, 1, 5, 10%.
- Number of outages k = round(share × 8 h / L).
- A combination is possible only if one whole outage fits in the share (L ≤ share × 8 h). The realised share k × L / 8 h is reported.
- Possible: 10 s at all four shares; 1 min at 1, 5 and 10%; 5 min at 5 and 10%; 15 min at 5 and 10%.
- **No listed share fits a 60-min outage** (one outage is 12.5% of the shift). One extra case is added and counted in the rule: **a single 60-min outage, realised share 12.5%**, marked as outside the share grid.

**Outage start times, spread evenly using the shared seeds:**
- The shift is cut into k equal slots, one outage per slot.
- Within each slot the start is stratified over the seeds: seed j of N gets a start fraction (π(j) + u) / N of the free part of the slot. π is a random permutation for that slot and u is uniform; both come from a shared master seed.
- So, across seeds, starts cover the whole shift evenly. Every policy sees the same starts.
- Outages that start in the last hour are reported separately.

**Fleet sizes:** 4, 8 and 16 robots. **Loads:** 60, 80, 95% and full.

**A case** = fleet size × load × type × (L, share) × takeover delay (only for types that include K).

## 4. Measures

- **Items delivered per 8 h shift:** items picked successfully in orders dropped at a pack station before the shift ends.
- **Share of the shift's orders delivered on time,** at deadlines of 15, 30 and 60 min after arrival [A].
  - Orders still open at the end with their deadline passed count as late.
  - Open orders whose deadline is after the end are reported separately ("undetermined"). They are in the denominator but are not on time.
- **For each outage** (60/80/95% load):
  - the extra late orders it causes against the same seed with no disturbance, at each deadline. Each order that is late only with the disturbance is attributed to the latest outage that started before its deadline; orders late only without it count against that outage;
  - the time from the outage's end until the backlog (open orders) is back within 1 order of the no-disturbance run, censored at the next outage or the shift's end;
  - shown separately for outages starting in the last hour.
  - At full load the backlog never clears by construction, so no recovery time is reported.

## 5. Checks before any result

1. No order is lost or duplicated, in every run: arrived = delivered + open; no order is delivered twice.
2. With no failure, every policy gives the same result (same deliveries, same times), with and without an order spike.
3. A one-robot case matches a hand calculation: mean time per order, saturation throughput and item success.
4. Policies skipped as identical in some types (C2 = C0 and C3 = C1 when the controller never fails; C4 = C0 when no robot breaks; PERFECT = the no-disturbance run when only K, WP or WA occur) are run in full on a subset and must match exactly.

## 6. Seeds and statistics

- Calibration seeds 100–109 (saturation throughput). Tuning seeds 1000–1009 (choice of Q and of the best simple fix). Test seeds 2000–2029 (30, results).
- Orders, items, grasp outcomes and disturbances come from the seed, shared by every policy in a case.
- **Paired differences** per test seed, PERFECT minus the best simple fix:
  - items: relative gain = mean difference / mean of the best simple fix;
  - on time: mean difference in percentage points.
- 95% intervals: paired bootstrap over the 30 test seeds, 10,000 resamples, percentile.

## 7. Deliverables

- `headroom_result.md` (at most 2 pages, verdict first).
- One chart: PERFECT's gain over the best simple fix by outage length and share of the shift lost.
- Raw results, scripts and seeds. `HANDOFF_headroom.md`, updated at each stage.
- No peer-to-peer algorithm, mesh network or AI agent is built.
