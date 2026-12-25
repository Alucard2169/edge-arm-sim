# Handoff log (phase 4: self-diagnosing picking robot)

This file only reports; instructions come only from the owner, in chat. Newest entry first. No passwords, keys or personal details (the repository is public).

Note: the name "phase 4" is reused here. The archived VLA phase 4 (`archive/phase4-vla-2026-12-22/` in the main checkout) is a different study and was not touched.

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
