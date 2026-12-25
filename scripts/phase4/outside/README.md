# Outside fault test: outside check, not yet reproduced

The raw results exist, but nobody has rerun them on this laptop. `fault_test.py` has hard-coded `/tmp/w` paths and needs new paths before it can run. It has not been run in this branch.

**Recount from `fault_test_results.jsonl`** (84 rows = 42 EGAD objects x 2 placements; first grasp only; recounted 2026-12-25 [calculated]):

| Condition | Success |
|---|---|
| healthy | 63/84 = 0.750 |
| camera moved 17 mm | 36/84 = 0.429 |
| bad parking 17 mm | 35/84 = 0.417 |
| force/8 | 56/84 = 0.667 |
| force/20 | 39/84 = 0.464 |
| fric/3 | 44/84 = 0.524 |
| fric/5 | 27/84 = 0.321 |

**What the script actually does** (read, not run):
- Replays arm e's recorded first-attempt grasps from `results/q10-final/trials.jsonl` (EGAD objects only, 2 per object); no new perception.
- "camera moved 17 mm" = the grasp point shifted by (+12 mm, +12 mm), the same direction in every scene. The image is not changed.
- "bad parking 17 mm" = the grasp point shifted 17 mm in a random direction per scene.
- So both faults are modelled as a grasp-point offset of the same size; their near-equal success is partly by construction.
- force/N and fric/N divide the finger force or friction of the default config (friction falls back to 0.3 / 0.2 if unset).
