# Handoff log: Phase 3 headroom check

This file only reports. Instructions come only from the owner, in chat. The newest entry comes first. No passwords, keys or personal details are kept here (the repository is public).

**Branch:** `phase3-headroom` (worktree `../edge-arm-sim-headroom`, started from `origin/phase2-c1-pilot` at `bdfadcb`).
- The literature session's branch `phase3-p2p-fleet` is not touched.
- No thesis file, frozen result or frozen script is changed. New code goes in `scripts/phase3/`, documents in `docs/phase3-headroom/`.

---

## 2026-12-25 13:15 IST. Stage 3: stricter WA rule added during the main run

- **Rule change** (owner, logged in `stop_rule.md` as dated and stricter, `55634eb`):
  - WA passes need LOCAL. If only PERFECT passes, the case is reported as "needs a surviving link for new orders".
  - At full load, a WA pass must also beat C1 with queues of 16 and 32.
  - Controller outages assume the order system stays up and reachable over Wi-Fi.
  - The WA gaps seen in smoke tests are listed in `stop_rule.md`. No main-run result had been read.
- **Code** (`1bb5911`): LOCAL policy, check `6_local`, runner `--local` (WA only), analysis applies the WA rule. The main run is unaffected.
- **Queued after the main run, one job at a time:**
  1. check `6_local`;
  2. LOCAL on WA at 60/80/95% → `runs_local.jsonl.gz`;
  3. C1 with queues 16/32 on WA at full load → `runs_long.jsonl.gz`;
  4. analysis, chart, result.

---

## 2026-12-25 (afternoon). Stage 2: simulator built, all checks pass; main run launched

**Study notes (Part A):** `study_notes.md`, pushed in `e683995`. Both papers opened and were read in full.

**Simulator:** `scripts/phase3/` (`fleet_sim.py`, `scenarios.py`, `run_headroom.py`, `checks.py`, `calibrate.py`, `pacing.py`).
- Single thread, niced, paced by the owner's rule (pause at 75 °C until below 70 °C; pause on battery below 50%).
- One run takes 3–20 ms. The main run is about 480 units (fleet × load × seed) of 3–15 s each.

**Calibration** (`results/phase3-headroom/calibration.json`, seeds 100–109): saturation throughput is about 152 s per order per robot for 4, 8 and 16 robots. Load ρ means orders arrive at ρ × that rate.

**Checks** (`results/phase3-headroom/checks.json`); no policy comparison is reported there:
- **Inputs:** setup e counts and durations equal the frozen files. Pass.
- **No lost or duplicated orders:** 3,000 random stress scenarios with overlapping disturbances, 12,000 runs, invariant check after every run. Pass.
- **Identity with no failure:** 63 cases × 35 policy variants give identical delivery times, with and without 2×/3× spikes. Pass.
- **Skipped policies really identical:** 2,928 comparisons. Pass.
- **Determinism:** pass.
- **One robot vs hand calculation: failed at first, then passed.**
  - First run (200 seeds): items per order +1.15%, over the 1% limit.
  - Cause: those seeds drew larger orders (2.515 items per order over all their orders, vs 2.5). The pick draws match the chain exactly (2,000,000 items: success 0.8636 vs 0.8634; 13.433 s vs 13.433 s).
  - Re-run with 2,000 seeds, limits unchanged, plus values conditional on the drawn order sizes (limit 0.5%): time per order 152.085 s vs 152.082 s by hand; items per order +0.11%; conditional −0.03%. Pass.
  - The first run is kept in `checks_first_run_one_robot_failed.json`.

**Model details fixed while building** (before any policy comparison; none changes a value in `stop_rule.md`):
- A robot's Wi-Fi zone is checked only where it needs a new task (at a task end, or while idle). A robot that drives off with a preloaded order is reconnected and releases the rest of its queue, unless the controller or the whole floor is down.
- A repaired robot whose failure was already known restarts from where it last stood (its last pack station).
- C1's queue while connected is only a projection, so C1 assigns exactly as C0. When a robot breaks down, its projected queue is locked for the 30 s detection delay (a small cost of C1, by design).
- For K, WP and WA, PERFECT is the no-disturbance run, measured against that case's outage windows.

**Main run:** `python -m scripts.phase3.run_headroom` (tuning seeds 1000–1009, then test seeds 2000–2029). Output `results/phase3-headroom/runs.jsonl.gz`, log `run.log`.

**Decisions needed:** none.

---

## 2026-12-25 09:45 IST. Stage 0: stop rule replaced and pushed before anything ran

**Owner's instruction (09:40):** replace the stop rule before running anything. Confirm that no policy comparison has been seen.

**Confirmation:** none had been seen.
- The simulator did not exist yet, and nothing had run.
- Read so far: the frozen final experiment's setup e rates and durations (`results/q10-final/trials.jsonl`, `analysis.json`), which are inputs and compare no fleet policy. The two study papers were downloaded but not yet read.
- The first rule was never committed. So the new rule is recorded as a dated change made **before** any result.

**Done:**
- `stop_rule.md`: the owner's new rule (items at full load; on-time share at 60/80/95% load for deadlines of 15, 30 and 60 min; best simple fix chosen per measure on tuning seeds), plus the model, cases, checks and statistics it depends on.

**Choices made without the owner (flagged in `stop_rule.md`):**
- **No listed share fits a 60-min outage** (one outage is 12.5% of an 8 h shift). One extra case is added and counted: a single 60-min outage, realised share 12.5%.
- The backup's takeover delay (5, 30, 60 s) is part of the case, not a tuned value. Tuning it would always pick 5 s.
- C1's queue length is tuned over {1, 2, 3, 5, 8} ("short"). Queues of 16 and 32 are a descriptive check for passing cases only.
- C4's spare is a standby that joins once a breakdown is known, so with no failure every policy gives the same result.
- Breakdowns become known after 30 s in every policy, by an alarm that does not need Wi-Fi.
- The "ALL" type combines a breakdown, a controller outage and a one-zone Wi-Fi outage, plus a 3× spike at 60/80/95% load.

**Next:** Part A study notes, then the simulator and its checks.

**Decisions needed:** none now.
