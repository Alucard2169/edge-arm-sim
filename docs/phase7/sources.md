# Phase 7 sources: values used, with provenance

Accessed 2026-12-26. Labels: [S] sourced, [M] measured in this repository's frozen runs, [C] calculated, [A] assumed.
**No PDF is committed** (the repo is public). Each file is identified by its link and SHA-256.

## 1. MiR250 specification
**Official source checked first:**
- **The web page:** <https://mobile-industrial-robots.com/products/robots/mir250/specifications>, footer
  "© Mobile Industrial Robots 2026".
  - The page is generated dynamically, so this hash identifies only the copy saved on 2026-12-26: SHA-256
    `18bcfe85e2d0fb065717ad50e8d5eba2a1efa6f660d3e10a1005be92959ce7e6`.
- **No PDF on MiR's site.** mobile-industrial-robots.com offers no specification-sheet PDF. We checked the page's links,
  the MiR250 product page, the product-documents pages and the English sitemap.
- **The support portal needs sign-in.** The sheets say "The product specifications in English are the most recently
  updated on the Support Portal", but the portal
  (`supportportal.mobile-industrial-robots.com/specifications/mir250-and-top-modules/mir250-specifications`) asks for a
  login. A newer version than the ones below may exist there.

**Values quoted from the official web page:**
- "Positioning accuracy (in controlled conditions)"
- "Docking to VL-marker: ± 3 mm | 0.12 in on X-axis, ± 3 mm | 0.12 in on Y-axis, ± 0.5° yaw"
- "Moving to position: ± 60 mm | 2.36 in on X-axis, ± 85 mm | 3.35 in on Y-axis, ± 4 ° yaw"

The web page gives no docking times. They come from the newest PDF we could reach.

| Copy | Version / date | Host (not MiR) | SHA-256 |
|---|---|---|---|
| **Newest found (used)** | "MiR250 specifications, Date: 2025-04-14", "©Copyright 2025: Mobile Industrial Robots A/S", 13 pages | Elmark (distributor), <https://cdn.elmark.com.pl/34520> | `98ef10ceead3c4e59ec162c2a8e945bfbfc6bd8f64348bc2e54627812274b178` |
| Earlier | File name "MiR250-Specifications-2.96.pdf", date 2025-01-09, ©2025 MiR A/S, 16 pages | SPIE Automation, <https://www.spie-automation.com/wp-content/uploads/MiR250-Specifications-2.96.pdf> | `e84de2a954c19b4d34e0cf2d5c74991115405a70ff6e68f6653b97f931e77593` |

**Quoted from the 2025-04-14 sheet:**
- "Positioning accuracy when docking to VL-marker: X-axis: ± 3 mm, Y-axis: ± 3 mm, Orientation: ± 0.5°"
- "Positioning accuracy when moving to position: X-axis: ± 60 mm, Y-axis: ± 85 mm, Orientation: ± 4°"
- "Time used when docking to or undocking from a VL-marker: Docking time: up to 14 s, Undocking time: up to 11 s"
- The 2025-01-09 sheet adds the offsets used for the VL-marker times: "-0.55 m ... on X-axis, 0.1 m ... on Y-axis, 0°
  yaw".

**Check against the owner's 2023 values: all three match, with no change.**

| Value | Owner (2023 copy) | 2025-04-14 sheet | Official web page |
|---|---|---|---|
| Moving to position | ±60 mm X, ±85 mm Y, ±4° | same | same |
| Docking to VL-marker | ±3 mm X and Y, ±0.5° | same | same |
| VL-marker dock / undock time | up to 14 s / up to 11 s | same | not given |

- **Wording difference:** the web page and the 2025-01-09 sheet say "in controlled conditions". The extracted text of
  the 2025-04-14 sheet does not repeat that phrase.
- **How the values are used:** as the owner states, they are bounds, not distributions.

## 2. Base position error distribution (MiR250)
From arXiv:2609.03794v1 (preprint), Table 4.1 [S, preprint]:
- **Measurement:** "3-D Euclidean error between reported and measured position", laser tracker, MiR250 with LiDAR
  SLAM, n = 249 static poses.
- **Values:** median 24.9 mm; mean 25.6 mm [95% CI 24.0–27.2]; σ₂D 28.4 mm; 95th percentile 48.8 mm; max 61.3 mm;
  88.8% of poses above 10 mm.
- **Check against the spec bounds:** the largest error (61.3 mm) is within the moving-to-position box. The box's corner
  radius is √(60² + 85²) = 104 mm [C], and only X is bound at 60 mm.

## 3. Heading (yaw) values found
- **NIST TN 2108, Table 6** (one AMR, labelled "Lynx" in Fig. 7; 10 trials per goal). Heading of OTS against the robot's
  own log [S]:
  - goal MB1: −0.2° [SD 1.0];
  - goal MB2: −1.7° [SD 0.4].
- **What this does and does not give:** these are not a distribution for the MiR250. The yaw shape stays [A] within the
  sourced ±4° bound.
- **The plan's main yaw SD of 1.3° does not come from these values.** It is the owner's calculation [C]: the ±4° limit
  taken as about 3 SD (`plan.md` §3).

## 4. Fix time costs found

| Fix ingredient | Value | Source |
|---|---|---|
| VL-marker dock / undock | up to 14 s / up to 11 s | MiR250 sheet 2025-04-14 [S] |
| Arm-based registration with laser reflectors | edge method 13.3–22.1 s; bisect method 47.5–54.5 s | NIST AMS 100-45r1, Table 7 [S] |
| Fiducial search after registration, when needed | mean 4.12 s, max 20 s (8 searches in 80) | NIST TN 2108, Table 9 [S] |

## 5. Frozen repository numbers used (not changed)
All values below are [M] from the frozen q10 runs and the frozen phase 4 rows.

| Value | Number | Where |
|---|---|---|
| Items per 8 h shift, light robot, e-e-e with pre-wake | 684.5 (objects-resampled 95% CI 621.3–737.7) | `results/q10-final/analysis.json` (main.levels) |
| Items per shift, light robot: e-e-e (GPU awake) / L-L-L | 621.3 / 604.1 | same |
| Abandoned items: e-e-e / L-L-L | 13.66% / 19.49% | same |
| Paired O vs e, light robot (closest frozen contrast with near-identical grasps) | +2.6%; objects-resampled 95% CI −0.4 to +5.5; conditional CI +0.6 to +4.6 | same (main.O_vs_e_prewake_light) |
| Wall time per scene, 4 arms (stage 0, 20 scenes) | mean 12.7 s, max 20.6 s | `results/q10-final/stage0.json` |
| Scenes | 48 EGAD evaluation objects × 45 placements (seeds 2530–2574) | `results/q10-final/analysis.json` |
| First-grasp success under a parking offset (target shift, random direction, 84 scenes) | 0 mm: .756; 3 mm: .738; 6 mm: .690; 10 mm: .679; 17 mm: .417 | edge-arm-sim-diagnosis `results/phase4/b_signals/rows.jsonl` |
| Share of scenes whose first-grasp outcome differs | 0 vs 3 mm: 13.1%; 3 vs 10 mm: 27.4% | same rows [C] |
