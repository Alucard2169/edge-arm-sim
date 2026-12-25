# Handoff log (phase 4: self-diagnosing picking robot)

This file only reports; instructions come only from the owner, in chat. Newest entry first. No passwords, keys or personal details (the repository is public).

Note: the name "phase 4" is reused here. The archived VLA phase 4 (`archive/phase4-vla-2026-12-22/` in the main checkout) is a different study and was not touched.

---

## 2026-12-25, evening. Status: STOPPED. Step c stopped for futility; NO-GO for the combined method; simple alarms kept

**Branch:** `phase4-selfdiagnosis` (worktree `../edge-arm-sim-diagnosis`). Thesis files, frozen results and existing scripts are unchanged. Details: `one_day_check.md` (all results), `solved.md` (one page), `dataset_plan.md` (plan only).

**Done**
- **Step a: PASS.** The outside check reproduced exactly: 588/588 outcome cells identical [M].
- **Step b0: bin edges reliable.** All 4 walls were found in 168/168 images, also with the object against a wall [M].
- **Step b:** 1,680 rows, 0 errors [M]. **Gate at MAIN without force: narrow to position.**
  - The camera is seen at 6 mm and picks fail at 10 mm. Parking is seen at 6 mm and picks fail at 6 mm [C].
  - Weak grip and worn fingers are not seen before picks fail.
  - Position-error tolerance: slow wander below 2 mm per axis [C].
  - A moved bin is not harmless: 37/84 succeed [M].
- **Grip check (post hoc, owner): FAIL.** The healthy width and slip spread (14 / 13 mm) is mostly within the same
  object, not between objects. A same-object reference did not help, so grip faults go to future work.
- **Step c: stopped for futility by the owner; not a completed pre-registered test.**
  - On the same data (tuned and scored on the same 84 scenes), picks lost per fault were: M 49.0, simple alarms
    (B2) 16.2, pass/fail alarm (B1) 22.0, no detection (B0) 604 [C].
  - B0's 604 assumes nobody notices for a full shift (2,400 picks at 12 s [A]).
  - Without camera + parking, M lost 11.4 against B2's 12.2: 7% fewer, not 30% [C, post hoc].
  - **Verdict: NO-GO for M. The simple alarms (B2) are kept as the method.**
- **Splits 0–3 on new objects** (partial; mean of 8 folds) [C]:
  - With thresholds re-tuned on the new objects' healthy picks: B2 16.1, M 64.1, B1 32.3.
  - With healthy references also re-tuned (a change made after results were seen; **not used**): B2 14.6, M 53.5.
  - The B1 figure under that change is 5.6, pulled down by negative picks lost on harmless faults.
- **Without re-tuning on the new objects, false alarms ran 0.6–316 per 24,000 picks for B2** (target 1) [C].
  - The two object halves differ in healthy failure rate (0.19–0.30) and in width and slip spread.
  - Which alarm fired was not recorded; only per-method totals were stored.
  - So "camera and parking work in simulation" holds only **if the robot first records normal picks of the objects
    it will handle** (`solved.md`).
- **Dataset plan** (`dataset_plan.md`): 1,848 real picks over 22 conditions, about 42 robot hours [C from A].
  - Re-check of datasets: ARMBench, RoboFail and FAILURE do not label the hidden cause.
  - **FactoryNet / FactoryBench (arXiv preprints) do label injected faults** on real UR3 and KUKA arms. They have
    time series only, and none of our faults. So the earlier claim in `plan.md` §9 was too broad; it is corrected.

**What was seen when (step c)**
- A bug was fixed before any step-c run (`1d51e0c`).
- Seen first: the same-data result. Then a post-hoc diagnosis (no bug).
  - Camera + parking was partly a design artefact: measured at one size only, so its signals stay healthy until the
    drift ends.
  - M has no "every check" fallback for unexplained failures.
- Then v1 splits 0–3.
- Then the re-tune change. Of its v2 rerun, the same-data result and splits 0 and 9 were seen; later splits 0–3 were
  read at the owner's request. v2 splits 4–11 are unread.

**Problems and limits**
- **Force reading:** in simulation it returns the limit we set. A real gripper can weaken while reporting normal
  force.
- **Assumed:** position noise and wander; one camera direction; no tilt; parking modelled as a target shift; one
  object set and bin.
- **The "picks lost" measure** goes negative for faults that do not hurt, which rewards never acting (B0, B1).
- **Bin moved:** picks lost were not reported.

**Future work (owner)**
- How many normal picks of new objects are needed before false alarms reach the target.
- Whether alarms on arm and bin position alone avoid the new-object problem.
- Weak grip and worn fingers.

**Decisions needed:** none requested; stopped as instructed.

---

## 2026-12-25. Status: waiting for decision (Stage 1 done, Stage 2 plan written; nothing built or run)

**Branch:** `phase4-selfdiagnosis`, from `origin/phase2-c1-pilot` (`b386214`); worktree `../edge-arm-sim-diagnosis`. Thesis files, frozen results and existing scripts are unchanged.

**Done**
- **Outside fault test:** `fault_test.py` and `fault_test_results.jsonl` were committed to `scripts/phase4/outside/` (`e417c21`) with a README labelled "outside check, not yet reproduced".
  - The recount matches the owner's numbers: healthy 63/84 = 0.750, camera 36/84 = 0.429, parking 35/84 = 0.417, force/20 39/84 = 0.464, fric/3 44/84 = 0.524. Also force/8 0.667 and fric/5 0.321.
  - The script was read, not run. It has hard-coded `/tmp/w` paths.
- **Stage 1:** 61 logged queries (`search_log.md`); 17 peer-reviewed papers, 7 foundational and 11 preprints (`papers.md`).
- **Verdict (`novelty.md`): PARTLY DONE.**
  - Closest paper: Habering, Hofmann & Lakemeyer, IJCAI 2021. It chooses tests by entropy and repairs, but in simulation, with discrete faults and perfect sensing.
  - Second closest: Thierauf & Scheutz 2024, with self-tests on a real Fetch but no measured results.
  - What remains: starting from a gradual decline; separating four look-alike causes plus "harder objects"; noisy tests weighed against picks lost; measured repair outcomes; and learning on the job from recovery feedback alone.
- **Stage 2 (`plan.md`):** fault, test and repair table; 5 comparisons (B2′ added); a one-day check; run times; a learning part; the demo; and a one-page "Where the data comes from" section with public datasets and an optional real-robot test.

**Problems**
- **Camera shift and parking error are the same fault in the outside check.** Both are a 17 mm grasp-point offset that differs only in direction, so their equal rates are partly by construction. The plan models a real camera move.
- **No published sizes** were found for camera-mount drift, gripper force loss or finger-pad wear in mm, N or μ. Parking sizes rest on a snippet (Hifi et al. 2025, full text not read).
- **We found no public real-robot dataset that labels the hidden cause** of a grasp failure. ARMBench, RoboFail and FAILURE label outcomes only.
- **Read only as abstracts:** Ramesh 2022 (404), Qiao & Weiss 2019 (403), Kuhn 2008 and Chen 2017. OpenAlex and Semantic Scholar keyword search failed on the day (503 and 429). The outside arm-view check (37 → 0.6 mm) has no files in the repo.

**Decisions needed**
1. **The 30% stop rule against "run every check" is almost free.** Stopping at the first positive already gives about 50% on the assumed durations [calculated]. Keep it as the stop rule but also pre-register M against B2′ and B4? If so, what margin?
2. Accept the accuracy margin (−3 points) and the assumed fault sizes and durations?
3. Approve the one-day check (`plan.md` §3), starting with reproducing the outside check?
4. Is the optional real-robot test wanted, and is there lab access?
