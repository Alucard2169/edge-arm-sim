"""P0-5: main evaluation on fresh seeds, hypothesis tests, figures (W6, docs/objective.md).

Inputs: results/p0-4-*/ (selections made on tuning seeds 0-29) and
results/p0-2-*/fast_lean_gap.csv (regime of each scenario).

Evaluates on seeds 30-59:
    - every policy selected in P0-4, the fixed paths and the thesis rule
    - all 81 tables at the default thresholds (rank of the rule)
    - the RQ1 sweep: best live-reading vs best radio-map battery-blind table
      over a grid of reading quality (temporal share, staleness, noise)

Outputs (in --out): eval_runs.csv.gz, attempts_seed30.csv.gz, scenario_summary.csv,
rule_rank.csv, hypotheses.csv, rq1.csv, figures (*.png/*.pdf), summary.txt, manifest.json

Usage:
    python -m scripts.p05_main_eval --p04 results/p0-4-<h> --p02 results/p0-2-<h> --out results/p0-5-<h>
"""

from __future__ import annotations

import argparse
import datetime
import itertools
import json
import math
import multiprocessing as mp
import os

import numpy as np
import pandas as pd
from scipy import stats

from sim import plotting
from sim.experiment import (
    EVAL_SEEDS, PRACTICAL, RATE_THRS, TUNING_SEEDS, feasible, holm, paired, per_seed, scenario_grid, t_ci,
)
from sim.metrics import git_state, write_manifest
from sim.params import RadioParams, with_values
from sim.policies import REFERENCE, RULE_CODE, Policy, all_codes, canonical
from sim.shift import make_scenario, make_world, simulate

ROLES = ["rule_default", "rule_hysteresis", "rule_tuned", "best_fixed", "best_table_default", "best_table",
         "best_battery_blind", "best_battery_soc", "best_battery_pacing", "best_network_reading",
         "best_network_map", "best_network_blind", "oracle"]


def policy_from(d: dict) -> Policy:
    return Policy(**d)


def default_tables() -> list[Policy]:
    return canonical([Policy(code=c) for c in all_codes()])


# --------------------------------------------------------------- main grid

def _eval_env(args):
    profile, env, objects, scenarios, sel, pol_lookup, singles = args
    w = make_world(make_scenario(profile, env, objects, 8.0, 1.0), EVAL_SEEDS)
    runs, logs = [], []
    for scn in scenarios:
        s = sel[scn.scenario_id]
        pols = {pid: pol_lookup[pid] for pid in s.values() if pid}
        for p in list(REFERENCE.values()) + default_tables():
            pols[p.policy_id] = p
        pols[singles[profile]] = pol_lookup[singles[profile]]
        plist = list(pols.values())
        log_ids = {i for i, p in enumerate(plist) if p.policy_id in (s["rule_default"], s["best_table"])}
        res = simulate(scn, plist, EVAL_SEEDS, w, log_policies=log_ids, log_seeds={EVAL_SEEDS[0]})
        df = res.runs_frame()
        ex = dict(zip([p.policy_id for p in plist], res.pooled_exceed_share()))
        df["pooled_over_cap_share"] = df.policy_id.map(ex)
        runs.append(df)
        if res.attempts_log is not None:
            logs.append(res.attempts_log)
        print("eval", scn.scenario_id, flush=True)
    return pd.concat(runs, ignore_index=True), (pd.concat(logs, ignore_index=True) if logs else None)


def summarise(runs: pd.DataFrame, sel: dict, regimes: pd.DataFrame, singles: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, rank_rows = [], []
    reg = regimes.set_index("scenario_id")
    for sid, g in runs.groupby("scenario_id", sort=False):
        piv = g.pivot(index="seed", columns="policy_id", values="n_delivered")
        s = sel[sid]
        prof = sid.split("/")[0]
        blind = piv[s["best_battery_blind"]]
        row = {"scenario_id": sid, "regime": int(reg.loc[sid, "regime"]),
               "mix_gain_bound_pct": float(reg.loc[sid, "mix_gain_pct"])}
        for role in ROLES + ["single_table"]:
            pid = singles[prof] if role == "single_table" else s[role]
            m, hw = t_ci(piv[pid])
            pr = paired(piv[pid], blind)
            row[f"{role}__policy"] = pid
            row[f"{role}__mean"] = m
            row[f"{role}__ci"] = hw
            row[f"{role}__vs_blind_pct"] = 100 * pr["diff"] / blind.mean()
            row[f"{role}__vs_blind_ci_pct"] = 100 * (pr["ci_high"] - pr["diff"]) / blind.mean()
            row[f"{role}__over_cap"] = float(g[g.policy_id == pid].pooled_over_cap_share.iloc[0])
        rows.append(row)
        # Rank of the rule among the 81 default-threshold tables.
        tabs = [p.policy_id for p in default_tables()]
        means = piv[tabs].mean().sort_values(ascending=False)
        best = means.index[0]
        tied = [pid for pid in tabs if paired(piv[pid], piv[best])["ci_high"] >= 0]
        rule = s["rule_default"]
        prb = paired(piv[rule], piv[best])
        rank_rows.append({"scenario_id": sid, "rule_rank": int(list(means.index).index(rule)) + 1,
                          "n_tables": len(tabs), "best_default_table": best,
                          "rule_gap_pct": 100 * prb["diff"] / means.iloc[0],
                          "rule_gap_ci_pct": 100 * (prb["ci_high"] - prb["diff"]) / means.iloc[0],
                          "rule_tied_with_best": rule in tied, "n_tied_with_best": len(tied)})
    return pd.DataFrame(rows), pd.DataFrame(rank_rows)


# ------------------------------------------------------------------ RQ1

RQ1_GRID = list(itertools.product((0.0, 0.3, 0.7), (0.5, 30.0), (2.0, 6.0)))
RQ1_SCN = [("industrial", "end-ap"), ("industrial", "mid-ap"), ("light", "end-ap"), ("light", "mid-ap")]


def rq1_policies() -> list[Policy]:
    out = []
    for c in all_codes():
        if c[:2] != c[2:]:
            continue
        for net in ("reading", "map"):
            for r in RATE_THRS:
                out.append(Policy(code=c, battery="none", network=net, rate_thr_mbps=r))
    return canonical(out)


def _rq1_one(args):
    prof, env, share, stale, noise = args
    rd = with_values(RadioParams(), temporal_share=share, staleness_s=stale, meas_noise_db=noise)
    scn = make_scenario(prof, env, "household", 8.0, 1.0, radio=rd)
    pols = rq1_policies()
    out = {}
    for name, seeds in (("tune", TUNING_SEEDS), ("eval", EVAL_SEEDS)):
        res = simulate(scn, pols, seeds, make_world(scn, seeds))
        out[name] = (per_seed(res), feasible(res))
    d_t, f_t = out["tune"]
    ids = [p.policy_id for p in pols]
    is_map = np.array([p.network == "map" for p in pols])
    is_read = np.array([p.network == "reading" and not p.network_blind for p in pols])
    m_t = d_t.mean(axis=1)
    pick = lambda mask: int(np.argmax(np.where(mask & f_t, m_t, -np.inf)))
    kr, km = pick(is_read), pick(is_map | np.array([p.network_blind for p in pols]))
    d_e = out["eval"][0]
    pr = paired(d_e[kr], d_e[km])
    sig, tau = rd.sigma_db.value, rd.temporal_tau_s.value
    rho = ((1 - share) + share * math.exp(-stale / tau)) * sig ** 2 / math.sqrt((sig ** 2 + noise ** 2) * sig ** 2)
    base = d_e[km].mean()
    thr_p = float(stats.t.sf((pr["diff"] - PRACTICAL * base) / (np.std(d_e[kr] - d_e[km], ddof=1) / math.sqrt(len(EVAL_SEEDS)) + 1e-12), len(EVAL_SEEDS) - 1))
    return {"profile": prof, "env": env, "temporal_share": share, "staleness_s": stale, "meas_noise_db": noise,
            "rho_reading_upload": rho, "rho_temporal_part": share * math.exp(-stale / tau) * sig ** 2 / math.sqrt((sig ** 2 + noise ** 2) * sig ** 2),
            "best_reading": ids[kr], "best_map": ids[km], "gain_pct": 100 * pr["diff"] / base,
            "gain_ci_pct": 100 * (pr["ci_high"] - pr["diff"]) / base, "p_gain_above_1pct": thr_p}


# ------------------------------------------------------------- hypotheses

def hypotheses(summary: pd.DataFrame, rq1: pd.DataFrame, runs: pd.DataFrame, sel: dict) -> pd.DataFrame:
    rows = []
    for _, r in rq1.iterrows():
        rows.append({"hypothesis": "H1", "unit": f"{r.profile}/{r.env}/share={r.temporal_share}/stale={r.staleness_s}/noise={r.meas_noise_db}",
                     "estimate_pct": r.gain_pct, "ci_pct": r.gain_ci_pct, "p": r.p_gain_above_1pct,
                     "test": "reading beats radio map by >= 1%"})
    for sid, g in runs.groupby("scenario_id", sort=False):
        s = sel[sid]
        piv = g.pivot(index="seed", columns="policy_id", values="n_delivered")
        reg = int(summary.set_index("scenario_id").loc[sid, "regime"])
        blind = piv[s["best_battery_blind"]]
        cands = [s["best_battery_soc"], s["best_battery_pacing"]]
        best_c = max(cands, key=lambda pid: piv[pid].mean())
        d = piv[best_c] - blind
        n = len(d)
        se = d.std(ddof=1) / math.sqrt(n)
        tval = (d.mean() - PRACTICAL * blind.mean()) / se if se > 0 else -np.inf
        p = float(stats.t.sf(tval, n - 1)) if np.isfinite(tval) else 1.0
        h = "H2a" if reg in (1, 2) else "H2b"
        rows.append({"hypothesis": h, "unit": sid, "estimate_pct": 100 * d.mean() / blind.mean(),
                     "ci_pct": 100 * stats.t.ppf(0.975, n - 1) * se / blind.mean(), "p": p,
                     "test": "battery-conditioned beats best battery-blind by >= 1%"
                             + (" (significant = H2a violated)" if h == "H2a" else ""),
                     "battery_policy": best_c})
    hy = pd.DataFrame(rows)
    sig = holm({str(i): p for i, p in zip(hy.index, hy.p)})
    hy["holm_significant"] = [sig[str(i)] for i in hy.index]
    return hy


def h3_table(summary: pd.DataFrame) -> pd.DataFrame:
    s = summary.copy()
    gap = s["oracle__mean"] - s["best_fixed__mean"]
    s["oracle_gain_over_fixed_pct"] = 100 * gap / s["best_fixed__mean"]
    s["capture_best_table"] = np.where(gap > 0, (s["best_table__mean"] - s["best_fixed__mean"]) / gap, np.nan)
    s["capture_rule_default"] = np.where(gap > 0, (s["rule_default__mean"] - s["best_fixed__mean"]) / gap, np.nan)
    return s[["scenario_id", "regime", "oracle_gain_over_fixed_pct", "capture_best_table", "capture_rule_default"]]


# ----------------------------------------------------------------- figures

def fig_roles(summary: pd.DataFrame, stem: str):
    import matplotlib.pyplot as plt
    plotting.style()
    roles = [("rule_default", "thesis rule HHLO"), ("best_fixed", "best fixed path"),
             ("best_battery_soc", "best battery-aware table"), ("best_table", "best 2-bit table (tuned)"),
             ("oracle", "oracle (reference)")]
    fig, axes = plt.subplots(2, 1, figsize=(7.6, 6.2), sharex=False)
    for ax, prof in zip(axes, ("industrial", "light")):
        g = summary[summary.scenario_id.str.startswith(prof)].reset_index(drop=True)
        x = np.arange(len(g))
        for k, (role, lab) in enumerate(roles):
            off = (k - 2) * 0.13
            ax.errorbar(x + off, g[f"{role}__vs_blind_pct"], yerr=g[f"{role}__vs_blind_ci_pct"], fmt="o",
                        ms=3.5, color=plotting.SERIES[k], elinewidth=0.8, capsize=0, label=lab)
        ax.axhline(0, color=plotting.TEXT2, linewidth=0.8)
        ax.set_xticks(x, [s.split("/", 1)[1].replace("/T", " T").replace("/s0=", " s0=") for s in g.scenario_id],
                      rotation=90, fontsize=6)
        ax.set_ylabel("items vs best battery-blind table (%)")
        ax.set_title(f"{prof} robot: items per shift on evaluation seeds (95% CI)")
    axes[0].legend(ncol=3, fontsize=7, loc="lower left")
    fig.tight_layout()
    return plotting.save(fig, stem)


def fig_rq1(rq1: pd.DataFrame, stem: str):
    import matplotlib.pyplot as plt
    plotting.style()
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    for k, ((prof, env), g) in enumerate(rq1.groupby(["profile", "env"])):
        g = g.sort_values("rho_temporal_part")
        ax.errorbar(g.rho_temporal_part, g.gain_pct, yerr=g.gain_ci_pct, fmt="o-", ms=4, linewidth=1.2,
                    color=plotting.SERIES[k], elinewidth=0.8, label=f"{prof}, {env}")
    ax.axhline(0, color=plotting.TEXT2, linewidth=0.8)
    ax.axhline(100 * PRACTICAL, color=plotting.TEXT2, linewidth=0.8, linestyle=":")
    ax.text(ax.get_xlim()[1], 100 * PRACTICAL, " 1%", va="center", fontsize=7, color=plotting.TEXT2)
    ax.set_xlabel("information in the reading beyond the radio map (temporal correlation term)")
    ax.set_ylabel("live reading vs radio map (% items)")
    ax.set_title("RQ1: value of measuring the link, household objects, 8 h")
    ax.legend(fontsize=7)
    return plotting.save(fig, stem)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--p04", required=True)
    ap.add_argument("--p02", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    started = datetime.datetime.now(datetime.timezone.utc)
    git0 = git_state()
    os.makedirs(args.out, exist_ok=True)
    sel_all = json.load(open(f"{args.p04}/selections.json"))
    sel = sel_all["per_scenario"]
    singles = {k: v["policy_id"] for k, v in sel_all["per_profile_single"].items()}
    lookup = {pid: policy_from(d) for pid, d in json.load(open(f"{args.p04}/policies.json")).items()}
    regimes = pd.read_csv(f"{args.p02}/fast_lean_gap.csv")

    jobs = {}
    for s in scenario_grid():
        jobs.setdefault((s.profile.name, s.env.name, s.objects.name), []).append(s)
    tasks = [(p, e, o, sc, sel, lookup, singles) for (p, e, o), sc in jobs.items()]
    with mp.get_context("fork").Pool(args.workers) as pool:
        out = pool.map(_eval_env, tasks, chunksize=1)
        rq1 = pd.DataFrame(pool.map(_rq1_one, [(p, e, a, s, n) for (p, e) in RQ1_SCN for (a, s, n) in RQ1_GRID]))
    runs = pd.concat([o[0] for o in out], ignore_index=True)
    logs = pd.concat([o[1] for o in out if o[1] is not None], ignore_index=True)
    runs.to_csv(f"{args.out}/eval_runs.csv.gz", index=False)
    logs.to_csv(f"{args.out}/attempts_seed30.csv.gz", index=False)
    summary, rank = summarise(runs, sel, regimes, singles)
    summary.to_csv(f"{args.out}/scenario_summary.csv", index=False)
    rank.to_csv(f"{args.out}/rule_rank.csv", index=False)
    rq1.to_csv(f"{args.out}/rq1.csv", index=False)
    hy = hypotheses(summary, rq1, runs, sel)
    hy.to_csv(f"{args.out}/hypotheses.csv", index=False)
    h3 = h3_table(summary)
    h3.to_csv(f"{args.out}/h3_capture.csv", index=False)
    files = [f"{args.out}/{n}" for n in ("eval_runs.csv.gz", "attempts_seed30.csv.gz", "scenario_summary.csv",
                                         "rule_rank.csv", "rq1.csv", "hypotheses.csv", "h3_capture.csv")]
    files += fig_roles(summary, f"{args.out}/fig_policies_vs_blind") + fig_rq1(rq1, f"{args.out}/fig_rq1")

    L = []
    for prof in ("industrial", "light"):
        sp = summary[summary.scenario_id.str.startswith(prof)]
        rp = rank[rank.scenario_id.str.startswith(prof)]
        L.append(f"[{prof}] rule HHLO vs best battery-blind: mean {sp['rule_default__vs_blind_pct'].mean():+.2f}% "
                 f"(range {sp['rule_default__vs_blind_pct'].min():+.2f} to {sp['rule_default__vs_blind_pct'].max():+.2f}); "
                 f"rule rank among 81 default tables: median {rp.rule_rank.median():.0f}, "
                 f"tied with best in {int(rp.rule_tied_with_best.sum())}/{len(rp)} scenarios; "
                 f"rule gap to best default table: mean {rp.rule_gap_pct.mean():+.2f}%")
        L.append(f"[{prof}] best battery-aware (SoC) vs best battery-blind: mean "
                 f"{sp['best_battery_soc__vs_blind_pct'].mean():+.2f}%, max {sp['best_battery_soc__vs_blind_pct'].max():+.2f}%; "
                 f"pacing: mean {sp['best_battery_pacing__vs_blind_pct'].mean():+.2f}%, max {sp['best_battery_pacing__vs_blind_pct'].max():+.2f}%")
        L.append(f"[{prof}] oracle vs best battery-blind: mean {sp['oracle__vs_blind_pct'].mean():+.2f}%, "
                 f"max {sp['oracle__vs_blind_pct'].max():+.2f}%; best fixed path: mean {sp['best_fixed__vs_blind_pct'].mean():+.2f}%")
        L.append(f"[{prof}] rule over-cap share: max {100 * sp['rule_default__over_cap'].max():.2f}% of attempts; "
                 f"best fixed over-cap max {100 * sp['best_fixed__over_cap'].max():.2f}%")
    for hname, g in hy.groupby("hypothesis"):
        L.append(f"{hname}: {int(g.holm_significant.sum())}/{len(g)} Holm-significant (gain >= 1%); "
                 f"estimate range {g.estimate_pct.min():+.2f}% to {g.estimate_pct.max():+.2f}%")
    h3v = h3[h3.oracle_gain_over_fixed_pct >= 1]
    L.append(f"H3: scenarios with oracle gain over best fixed >= 1%: {len(h3v)}; best tuned table captures "
             f">= 90% in {int((h3v.capture_best_table >= 0.9).sum())}; rule captures >= 90% in "
             f"{int((h3v.capture_rule_default >= 0.9).sum())}")
    rho_s = rq1.groupby(["profile", "env"]).apply(lambda g: stats.spearmanr(g.rho_temporal_part, g.gain_pct)[0])
    L.append("RQ1 Spearman(gain, temporal information) per scenario: " + ", ".join(f"{k[0]}/{k[1]} {v:+.2f}" for k, v in rho_s.items()))
    with open(f"{args.out}/summary.txt", "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    files.append(f"{args.out}/summary.txt")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   extra={"eval_seeds": EVAL_SEEDS, "rq1_grid": RQ1_GRID, "rq1_scenarios": RQ1_SCN}, git_at_start=git0)


if __name__ == "__main__":
    main()
