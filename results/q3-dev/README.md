# Q3 development runs (excluded from all results; development seeds 1700-1799)

- `restore_check_dev_replay_1730-1739.json`: the four restore checks of pre-registration §3 item 2 for the
  candidate replay method (`--restore replay`), 6 YCB objects x seeds 1730-1739. All 60 scenes passed;
  every pose difference 0.0 mm. Attempt 1 failed with the object in bin A in 5 scenes, so checks (ii) and
  (iii) ran on 5.
- One scene tree (YcbFoamBrick, seed 1740) under both methods, `saveState` 57 trials in 114 s (2.00 s per
  trial), replay 65 trials in 275 s (4.23 s per trial), 0 errors, so all 89 replayed post-failure attempts
  reproduced their recorded outcome and pose (0.1 mm, 0.1 deg). Rows kept in the scratchpad, not here.
- `egad_rule_dev_1720-1729.json`: hand-placed band search only (no grasps) for EGAD's own gripper rule
  (longest side 6 cm, smallest at most 4.8 cm), seeds 1720-1729: 46 of 49 have a band on >= 8 of 10.
- Fork restore (owner's decision 2, Addendum 5), integrated as `--restore fork`, development seeds:
  - `fork_check_dev_YcbFoamBrick_1740.json`: the full scene tree run twice with fork and once
    uninterrupted (replay): 70 trials per run, 57 after a failure, 32 at attempt 3, 32 masked after a
    failure; every row identical in every recorded field except timing and labels (70/70 fork vs fork,
    70/70 fork vs uninterrupted), pose differences 0.0, start controller state identical; 714 s for
    the three runs including temperature pauses.
  - `fork_check_dev_YcbFoamBrick_1748_objindex0.json`: same check, object index 0 (noise seeds differ
    from the pilot formula's index 1); 13 trials, no failure left the object in bin A, 13/13 identical.
