"""Format results/q2-power-v3/power_v3.jsonl as markdown tables [calc].

Usage: python -m scripts.q2_power_v3_table results/q2-power-v3/power_v3.jsonl
"""
import json
import sys

COMP = {"after_vs_R": "(a) E_after vs R", "all_vs_R": "(b) E_all vs R", "after_vs_all": "H5 E_after vs E_all",
        "R_vs_HHH": "H2 R vs HHH"}


def main(path):
    rows = [json.loads(l) for l in open(path)]
    print("### Step 3 gate (ceiling rows) and Step 4 power, 48 x 10\n")
    print("| Case | Optimal (a) / (b) | Gate passes | (a) passes | (b) passes | Only (b) | Stop, show e* | Both upper bounds < 3% | "
          "H4a power (k=12) | H4b power (k=12) | H5 power (k=6) | H2 power (k=2) | Requests per delivered item (a) / (b) |")
    print("|" + "---|" * 13)
    for r in rows:
        g, s4, o = r["gate"], r["step4"], r["optimal_truth"]
        rq = r["requests_per_delivered_est"]
        print(f"| {r['label']} | {100 * o['after_vs_R']:+.1f}% / {100 * o['all_vs_R']:+.1f}% | {g['p_pass']:.2f} | {g['p_a']:.2f} | "
              f"{g['p_b']:.2f} | {g['p_only_b']:.2f} | {g['p_stop_show_estar']:.2f} | {g['p_no_gain_both_ub_lt3']:.2f} | "
              f"{s4['H4a_power_k12']:.2f} | {s4['H4b_power_k12']:.2f} | {s4['H5_power_k6']:.2f} | {s4['H2_power_k2']:.2f} | "
              f"{rq['after']:.2f} / {rq['all']:.2f} |")
    if "gate_corrected" in rows[0]:
        print("\n### Same, with the coverage correction (alpha halved: cond 97.5% interval where 95% is nominal)\n")
        print("| Case | Gate passes | (a) passes | (b) passes | Only (b) | Stop, show e* | Both upper bounds < 3% | "
              "H4a power (k=12) | H4b power (k=12) | H5 power (k=6) | H2 power (k=2) | H4a upper bound < 3% |")
        print("|" + "---|" * 12)
        for r in rows:
            g, s4 = r["gate_corrected"], r["step4_corrected"]
            print(f"| {r['label']} | {g['p_pass']:.2f} | {g['p_a']:.2f} | {g['p_b']:.2f} | {g['p_only_b']:.2f} | "
                  f"{g['p_stop_show_estar']:.2f} | {g['p_no_gain_both_ub_lt3']:.2f} | {s4['H4a_power_k12']:.2f} | "
                  f"{s4['H4b_power_k12']:.2f} | {s4['H5_power_k6']:.2f} | {s4['H2_power_k2']:.2f} | {s4['H4a_ub_lt3_k12']:.2f} |")
    print("\n### Coverage of the realised truth by nominal 95% intervals, 48 x 10\n")
    print("| Case | Comparison | Estimate mean (SD) | cond | full (v1) | obj (one-stage) | cond 97.5% as 95% |")
    print("|---|---|---|---|---|---|---|")
    mins = {}
    for r in rows:
        for k, lab in COMP.items():
            c = r["coverage"][k]
            print(f"| {r['label']} | {lab} | {100 * c['est_mean']:+.1f}% ({100 * c['est_sd']:.1f}) | {c['cond']:.3f} | "
                  f"{c['full']:.3f} | {c['obj']:.3f} | {c['cond97.5']:.3f} |")
            for meth in ("cond", "full", "obj", "cond97.5"):
                mins.setdefault((k, meth), []).append(c[meth])
    print("\n### H1 (TOST on d), 48 x 10\n")
    print("| Case | True d | Coverage of 90% interval | P(equivalence declared) |")
    print("|---|---|---|---|")
    for r in rows:
        h = r["coverage"]["H1_d"]
        print(f"| {r['label']} | {h['true_d']:+.3f} | {h['cover90']:.3f} | {h['p_equivalent']:.2f} |")
    print("\n### Minimum coverage over cases\n")
    print("| Comparison | cond | full | obj | cond 97.5% as 95% |")
    print("|---|---|---|---|---|")
    for k, lab in COMP.items():
        print(f"| {lab} | " + " | ".join(f"{min(mins[(k, m)]):.3f}" for m in ("cond", "full", "obj", "cond97.5")) + " |")
    print(f"| H1 d (90% nominal) | {min(r['coverage']['H1_d']['cover90'] for r in rows):.3f} | | | |")


if __name__ == "__main__":
    main(sys.argv[1])
