"""Format results/q2-power-v2/power_v2*.jsonl as markdown tables for the pre-registration [calc].

Usage: python -m scripts.q2_power_v2_table results/q2-power-v2/power_v2.jsonl
"""
import json
import sys

COMP = {"after_vs_R": "E_after vs R", "all_vs_R": "E_all vs R", "after_vs_all": "E_after vs E_all", "R_vs_HHH": "R vs HHH"}


def pct(x, d=1):
    return f"{100 * x:+.{d}f}%"


def main(path):
    rows = [json.loads(l) for l in open(path)]
    print("| Case | Design | Comparison | Optimal truth | Realised truth (mean) | Estimate mean | Estimate SD | "
          "Bias vs realised | Bias vs optimal | Half-width 95% full / basic / cond | Lower / upper distance 95% (cond) | Lower distance 97.5% (cond) | Coverage of realised full / basic / cond | "
          "Power 3% test full / cond | P(LB>3%) cond | P(UB<3%) cond |")
    print("|" + "---|" * 16)
    for r in rows:
        for k, lab in COMP.items():
            d = r[k]
            f, b, c = d["full"], d["basic"], d["cond"]
            print(f"| {r['label']} | {r['K']}x{r['m']} | {lab} | {pct(r['optimal_truth'][k])} | {pct(d['realised_mean'])} | "
                  f"{pct(d['est_mean'])} | {100 * d['est_sd']:.1f} pts | {100 * d['bias_vs_realised']:+.1f} pts | "
                  f"{100 * d['bias_vs_optimal']:+.1f} pts | {100 * f['halfwidth95']:.1f} / {100 * b['halfwidth95']:.1f} / "
                  f"{100 * c['halfwidth95']:.1f} | {100 * c['lower_dist95']:.1f} / {100 * c['upper_dist95']:.1f} | {100 * c['lower_dist975']:.1f} | {f['cover95_realised']:.2f} / {b['cover95_realised']:.2f} / "
                  f"{c['cover95_realised']:.2f} | {f['power_3pct_test']:.2f} / {c['power_3pct_test']:.2f} | "
                  f"{c['p_lb975_gt3']:.2f} | {c['p_ub975_lt3']:.2f} |")
    print()
    print("| Case | Design | Conservative check mean | P(conservative >= 3%) | H5 guardrail passes |")
    print("|---|---|---|---|---|")
    for r in rows:
        cc = r["conservative_check"]
        print(f"| {r['label']} | {r['K']}x{r['m']} | {pct(cc['est_mean'])} | {cc['p_ge_3pct']:.2f} | {r['guard_after_vs_all_pass']:.2f} |")
    print()
    print("| Case | Guardrail baseline | Best R in the true population | Items/hour | Abandoned |")
    print("|---|---|---|---|---|")
    for r in rows:
        if r["K"] != 48:
            continue
        for b, g in r["guardrail_baselines_truth"].items():
            print(f"| {r['label']} | {b} | {g['policy']} | {g['items_per_hour']:.1f} | {100 * g['abandoned']:.1f}% |")


if __name__ == "__main__":
    main(sys.argv[1])
