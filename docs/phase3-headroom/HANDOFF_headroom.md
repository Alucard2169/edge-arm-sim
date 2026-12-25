# Handoff log: Phase 3 headroom check

This file only reports. Instructions come only from the owner, in chat. The newest entry comes first. No passwords, keys or personal details are kept here (the repository is public).

**Branch:** `phase3-headroom` (worktree `../edge-arm-sim-headroom`, started from `origin/phase2-c1-pilot` at `bdfadcb`).
- The literature session's branch `phase3-p2p-fleet` is not touched.
- No thesis file, frozen result or frozen script is changed. New code goes in `scripts/phase3/`, documents in `docs/phase3-headroom/`.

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
