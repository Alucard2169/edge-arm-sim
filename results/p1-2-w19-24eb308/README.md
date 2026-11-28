# W19: does the chosen path change physical delivery? Commit 24eb308

Command: `python -m scripts.p12_w19_s8 --out results/p1-2-w19-24eb308` (70 s). s8's phase-5 modules (15 J demo battery at 50%, `NetworkChannel` seed 42, `Decision` rule table, path stubs with seeds 1/2/3) drive the grasp FSM in the P1-2 cell (camera 0.40 m). INFER picks the path; that path's network supplies the grasp: light-local = GG-CNN2, heavy-local = GR-ConvNet (centre crop), offload = GR-ConvNet on jpeg20 depth. 20 single-object cycles per run over the six YCB objects (placement seeds 400-419, fresh), identical across runs. Only the hold mode differs between the two halves: `constraint` is s8's weld on CLOSE; `friction` holds by finger contact only.

## Result [observed, `summary.csv`, `cycles.csv`]

| Decision | Weld (s8 as before) | Friction |
| --- | --- | --- |
| always light-local | 20/20 | 16/20 (80%) |
| always heavy-local | 19/20 | 18/20 (90%) |
| always offload | 20/20 | 16/20 (80%) |
| s8 rule | 20/20 | 17/20 (85%) |
| all | 79/80 | 67/80 |

1. With the weld, delivery is near 100% whatever the path and whatever grasp the network returns: on the same cycles, 13 objects were delivered only with the weld and 1 only with friction (exact McNemar p = 0.002, pooled over decisions). This is W19: the weld carried objects the fingers did not hold.
2. With friction, the path stub's success draw no longer decides the outcome: of 67 cycles where the stub drew success, 8 failed physically; of 13 where it drew failure, 10 were delivered. Delivery now comes from the grasp the chosen path's network produced.
3. Path dependence: friction-mode delivery is heavy 90%, light 80%, offload 80%, the same order as the measured rates (`results/p1-2-final-ceffbec/`: 76.7%, 65.8%, 75.0% on YCB). With 20 cycles per arm the differences are not significant here (paired p >= 0.6); the significant light-vs-heavy difference is the 120-trial one in `p1-2-final-ceffbec` (p = 0.041). Rates are higher than there because this run has about three cycles per object and different placements.

The rule run chose offload in 16 of 20 cycles under friction (the network was good at the pick station), heavy-local and light-local twice each.
