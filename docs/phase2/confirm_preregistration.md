# Pre-registration (draft for approval), study B: the energy- and network-aware rule, a smaller confirming test

**Status: DROPPED** (owner, 2026-12-24). It will not be run.
- **Why it is kept:** the rule's choices and predictions in §1 and §3 remain an **exploratory** pilot-data result (`results/q5-rule-predictions/`).
- **Its use now:** `wall_preregistration.md` §10 states how the rule combines with the wall decision.
- **Future work:** its confirmation is listed there in `thesis_outline.md`.

*Original status line:* DRAFT, 2026-12-24. No trial has been run for it.
- **Scope:** study B is the application of the main study A (`failure_overlap_preregistration.md`). Step 4 and C1 are closed.
- **Where its choices come from:** the rule's threshold, its retry steps and the predictions below come from **existing pilot data only**. Script: `scripts/q5_rule_predictions.py`; output: `results/q5-rule-predictions/`; no trial.
- **History:** this replaces the first draft of this file, written earlier the same day for a rule without an availability condition.

## 1. The rule, fixed exactly

**What the robot measures.**
- **Link state:** a heartbeat to the edge every 1 s. The link counts as up if the last heartbeat returned within 0.2 s and is at most 1 s old.
- **Link availability Â:** the share of heartbeats up over the last **1,800 s**, rolling. In the first 1,800 s of a shift, Â comes from a one-time **radio map** of the work area: the share of pick stations with the link up.
- **Battery and time:** `E_rem` from the fuel gauge; the time left `T_rem`; power `P10`, the mean over the last 600 s. `ΔP_gpu` is the GPU's awake-minus-asleep power, measured at start-up.

**Mode,** decided at every item start; a switch needs the condition at 3 consecutive item starts:
- **Battery-limited** if the projected life `E_rem / P̂` is shorter than `T_rem`, where `P̂` is the projected power with the GPU awake: P10 + (1 − Â)·ΔP_gpu while in GG-CNN2 mode, otherwise P10.
- **Time-limited** otherwise.

**Each attempt (1, 2 and 3 alike),** chosen by the link state at that moment. **θ = 0.75.**

| Link | Time-limited | Battery-limited, Â ≥ θ | Battery-limited, Â < θ |
|---|---|---|---|
| Up | offload GR-ConvNet | offload GR-ConvNet | offload GR-ConvNet |
| Down | GR-ConvNet on the robot | **GG-CNN2 on the robot** | GR-ConvNet on the robot |
| GPU | awake | asleep, never woken | awake |
| Upload over the 1 s timeout | falls back to GR-ConvNet on the robot | falls back to GG-CNN2 | falls back to GR-ConvNet on the robot |

- **Masks:** none.
- **Attempts:** up to 3 per item. The item is abandoned after 3 failures or at once if the object is lost. The rule never waits for the link.

**How θ and the retry steps were chosen.** Pilot data only; abandonment cap: at most HHH + 1 point.
- **Candidates:** 9 retry variants:
  - offloaded attempts: O-O-O, O-Om-Om or O-O
  - GG-CNN2 attempts: L-L-L, L-Lm-Lm or L-L
- **Safety margin:** for each variant, 2 × the bootstrap SE of (variant − HHH) abandonment on the pilot's evaluation half. The SE was 1.52–1.64 points, so the margin is 3.05–3.27 points.
- **θ:** the lowest availability on a grid from 0.25 to 0.95 such that, at every availability ≥ θ, the GG-CNN2 branch abandons at most HHH + 1 − margin on the **selection** half. For 8 h shifts with base figures, that means at least 2.1 points *below* HHH.
- **Variant:** the one with the most items averaged over the grid with its θ. The winner is O-O-O / L-L-L, θ = 0.75.
  - A first criterion, items at 95% alone, picked O-Om-Om / L-L with θ = 0.90 on a 0.3% difference. It was replaced before anything was frozen; both are in `rule_predictions.json`.
  - The two-attempt offload variants had no safe θ at all.
- **Why the margin is this large:** abandonment differences drift between placement sets. In the headroom check, a rule chosen at the cap broke it out of sample by up to 2.5 points.
  - At θ = 0.75, the pilot's **evaluation** half shows the GG-CNN2 branch 0.38 points *below* HHH, so the cap is met with 1.4 points to spare.
  - The simple 58% crossover from averaging abandonment rates is **not** used.

**If Â is wrong** (predictions from pilot data, 8 h, base figures):
- **Â overestimates** (GG-CNN2 branch used while the true A < 0.75): abandonment 19.25% at A = 0.50, which is at the cap of 19.26%. At A = 0.25 it is **20.87%, which breaks the cap**. The gain rises by only +0.4 to +5 points.
- **Â underestimates** (GPU-awake branch used while the true A ≥ 0.75): the cap is met, but most of the gain is lost: +1.7% instead of +11.4% at A = 0.75.
- **Outages of 120 s:** a 1,800 s window holds a few up-and-down cycles, so Â is noisy near θ. The share of misclassified items is a measured secondary outcome.

## 2. Baselines

- **B1, HHH.**
- **B2, the best on-robot policy:** the 27 unmasked on-robot sequences over {H, L} × 2 GPU settings.
- **B3, always offload with one fixed fallback:** unmasked offload sequences × on-robot fallbacks × GPU settings.
- **B4, the adaptive upper limit:** the dual bound and the best mix, with the cap; actions: offload, GR-ConvNet, GG-CNN2, wait, give up.
- **B2 and B3** are chosen on **pilot** data with the same 2-SE margin. All baselines are evaluated on the new data.

## 3. Predictions, made in advance

The predictions come from the pilot's evaluation half, with cond-bootstrap 95% intervals. Light robot, base 43.2 W, awake 7 W. Every cap below is HHH + 1 = 19.26%.

| Shift | Link up | Branch used | Gain vs HHH [95%] | Abandoned | Shortfall from B4 |
|---|---|---|---|---|---|
| 8 h (ends by battery) | 25% | GR-ConvNet, GPU awake | +0.6% [−0.5, +1.7] | 17.9% | 2.1% |
| | 50% | GR-ConvNet, GPU awake | +1.2% [−1.0, +3.3] | 17.5% | **6.6%** (the margin's cost) |
| | 75% | GG-CNN2 | **+11.4%** [+6.2, +16.4] | 17.9% | 1.7% |
| | 95% | GG-CNN2 | **+15.2%** [+10.4, +19.7] | 17.0% | 1.4% |
| 4 h (ends by time) | 25 / 50 / 75 / 95% | GR-ConvNet, GPU awake | +0.6 / +1.2 / +1.7 / +2.2% | 16.8–17.9% | 0.8–1.3% |

- **Where the gain is 3% or more:** only on battery-limited shifts with A ≥ θ = 0.75. Below θ, the rule gives the gain up to protect the cap. On time-limited shifts it is never 3% or more.
- **A safe threshold with at least a 3% gain exists:** θ = 0.75, with +11.4% and +15.2% at 75% and 95% availability.
- **Outages of 120 s:** within 0.4 points of the 5 s values.

**Without the availability condition** (GG-CNN2 whenever battery-limited; a comparison, not a candidate):
- It **breaks the cap at 25%** (20.9% with 5 s outages, 21.0% with 120 s).
- It **breaks the cap at 50% with 120 s outages** (19.5%), and sits exactly at it with 5 s outages (19.25%).
- Its gains are +1.0% at 25% and +6.3% at 50%. At 75% and up it is the rule itself.

**Awake power and base draw** (8 h, A = 0.75 / 0.95):

| Base draw | Awake power | Gain at A = 0.75 / 0.95 | Below θ |
|---|---|---|---|
| 43.2 W | 3.5 W | +3.6% / +7.2% | +0.6% to +1.2% |
| 43.2 W | 12 W | +22.5% / +26.7% | +0.6% to +1.2% |
| 30 W | 3.5 W | +6.0% / +9.6% | +0.6% to +1.2% |
| 30 W | 7 W | +17.0% / +21.0% | +0.6% to +1.2% |
| 30 W | 12 W | +32.8% / +37.3% | +0.6% to +1.2% |

- The cap is met in every case.
- At 12 W, the version without the condition would gain +11% to +27% below θ, but it breaks the cap at 25%.

**Industrial robot** (secondary; its GPU cannot sleep):
- Gains from −1.8% (A = 0.75, 8 h; the GG-CNN2 branch hurts there) to +2.5% (4 h, 95%). **Never 3% or more.** The cap is met.

**Loss cases** (assumptions [A]; 8 h unless stated):

| Case | Prediction |
|---|---|
| Congested link (1.5 s uploads) | **Fails the latency limit and the cap**; −9.6% to −19.4% |
| 200 J per upload | −6.8% (95%), −8.7% (50%) |
| 50 J per upload | +8.8% (95%), −1.5% (50%) |
| Slow link | +13.4% (95%) |
| Compression costing O 5 points | +9.7% at 95%, but **breaks the cap** |
| Compression costing O 10 points | **Breaks the cap** everywhere |

## 4. Design

**Objects.** The 48 pilot objects, hash-checked; the EGAD training set rule as in study A (unreachable on 2026-12-24).

**Placements.** New seeds **2160–2169**, 10 per object, so 480 scenes, all for evaluation. They do not overlap study A's 2140–2155.

**Trial tree.** {O, H, L} at every attempt; O at retries is now measured, where the pilot assumed it.
- Attempt 1: 4 seeds per option.
- Attempt 2: from the first failing seed of each first option, {O, H, L} × 4.
- Attempt 3: from the first failing seed of each attempt-2 option, {O, H, L} × 2.
- **Size:** about 61 trials per scene, so about 29,000 trials, **about 25 h** paced.

**Shift model.** As in study A's §6 inputs:
- availability 0.25 / 0.50 / 0.75 / 0.95
- outages 5 s and 120 s
- shifts of 8 h and 4 h
- awake power 3.5 / 7 / 12 W
- base draw 43.2 / 30 W
- no recharging

**Evaluation.**
- **The rule:** a Monte Carlo of the exact rule (heartbeats, Â window, projection, hysteresis) on fresh shift seeds **9100–9199**.
- **The baselines:** closed form, checked against Monte Carlo.
- **Intervals:** two-stage cond bootstrap, B = 2,000, plus the shift-seed SE.

## 5. Tests

Light robot, 8 h, base 43.2 W, awake 7 W, outages 5 s; Holm within each test:

| Test | Passes when | Predicted |
|---|---|---|
| **P1** | Rule vs HHH at A = 0.95 and 0.75: Holm lower bound > 3% | Pass |
| **P2** | At A = 0.95 and 0.75: shortfall from B4 below 3% (upper bound) | Pass |
| **P3** | At every A: the rule's abandonment ≤ HHH + 1 point on the new evaluation data (point estimate; upper bound reported) | Pass |

**Prediction checks** (descriptive; a match is within ±3 points of gain or ±1 point of abandonment):
- every row of §3
- the version without the condition breaking the cap at 25%
- the 6.6% shortfall at 50%
- the industrial robot
- the loss cases

## 6. Power

**P1.**
- On the pilot's evaluation half, the 95% half-width of the gain was 5.1 points at A = 0.75, so SE ≈ 2.6. With Holm over 2 tests (z = 2.24), the predicted +11.4% gives power ≈ 0.84 at 0.75. At 0.95 (+15.2%) power is about 0.99.

**P2.**
- Paired SE about 0.2–0.8 points, from the headroom check.
- At A = 0.75 (predicted shortfall 1.7%): power about 0.6–0.99.
- At A = 0.95 (1.4%): power about 0.75–0.99.

## 7. Exploratory or confirmatory

**Exploratory:**
- everything in the pilot report §3 and the headroom check
- θ, the retry steps and every prediction in §3, chosen or made on pilot data

**This test would confirm, on new placements with the rule fixed in advance:**
- the gain where shifts end by battery and the link is up ≥ 75% (P1)
- closeness to the adaptive upper limit (P2)
- that the rule stays within the abandonment cap (P3)
- the predicted failures: the version without the condition, and the loss cases

**It would not confirm:** absolute items per shift, real-robot behaviour, or the GPU power figures, which are still forum-sourced (decision note §2).
