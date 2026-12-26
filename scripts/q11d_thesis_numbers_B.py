"""POST HOC: build docs/phase2/thesis_numbers_B.md from docs/phase2/thesis_numbers.md (read only, never edited) and the
model files in results/q11-time-check/ (scripts/q11b_model_B_full.py). Each thesis number gets its frozen value, its
value under the corrected model B(k) at k = 0.64, 1 and 2.571 (k = 1.5 and 2 are in the JSON and enter the "holds"
column), and whether the frozen conclusion holds across k = 0.64-2.571. Rows that do not depend on the time model, or
that come from another simulator, are marked so. Model A is computed by the same code and must equal the frozen value."""
from __future__ import annotations

import json
import os
import re

OUT = "results/q11-time-check"
DOC_IN, DOC_OUT = "docs/phase2/thesis_numbers.md", "docs/phase2/thesis_numbers_B.md"
SHOW = ["B0.64", "B1", "B2.571"]
ALL = ["B0.64", "B1", "B1.5", "B2", "B2.571"]
P2KEY = "main (7 W awake, 1.1 W asleep, 3.5 s wake, 0.5 s sleep entry)"
AV3 = ("0.5", "0.75", "0.95")
AV4 = ("0.5", "0.75", "0.95", "0.991")

SAME = {"3", "12x", "14", "15", "16", "17", "18", "19", "20", "21", "22", "35", "36", "37", "38", "39", "40", "54f", "55",
        "59", "60", "61", "62", "66", "67", "68", "69", "70", "71", "72", "75", "76", "83", "88", "89", "90", "91", "93"}
PILOT = {"41", "42", "43", "44", "45", "46", "56", "57", "58", "63", "64", "65", "73", "74", "77", "78"}
PHASE1 = {"79", "80", "81", "82", "84", "85", "86", "87"}


def pct(x, d=1):
    return f"{100 * x:+.{d}f}%"


def gi(v, ci=None):
    return pct(v) + (f" ({pct(ci[0])}, {pct(ci[1])})" if ci else "")


def below(ci):
    return ci[1] < 0


def above(ci):
    return ci[0] > 0


def incl(ci):
    return ci[0] <= 0 <= ci[1]


# each getter: model json -> (display string, reading used for "holds")
def t1(rn):
    def f(r):
        x = r["main"]["tests"][f"T1-{rn}"]
        return (f"{pct(x['estimate'])}; objects fixed {pct(x['ci95_conditional'][0])} to {pct(x['ci95_conditional'][1])}; "
                f"objects resampled {pct(x['ci95_objects_resampled'][0])} to {pct(x['ci95_objects_resampled'][1])}; "
                f"{'passes' if x['passes_3pct_test'] else 'FAILS'}"), x["passes_3pct_test"]
    return f


def t1_upper(r):
    t = r["main"]["tests"]
    return f"{pct(t['T1-light']['upper_bound_holm_level'])} / {pct(t['T1-industrial']['upper_bound_holm_level'])}", None


def t2(part):
    def f(r):
        t = r["main"]["tests"]["T2-light"]
        x = t["parts"][part]
        return (f"{gi(x['estimate'], x['ci95_objects_resampled'])}; Holm bound {pct(x['holm_bound'])}; T2 "
                f"{'passes' if t['passes_3pct_test'] else 'FAILS'} (p = {t['holm']['p_one_sided']:.1g})"), t["passes_3pct_test"]
    return f


def pw(r):
    x = r["main"]["O_vs_e_prewake_light"]
    ci = x["ci95_objects_resampled"]
    words = ("can't be told from zero" if ci[0] <= 0 else
             "a small further gain, every interval above zero, below the pre-registered 3% bar" if x["estimate"] < 0.03 else
             "at least 3%, interval above zero")
    return f"{gi(x['estimate'], ci)}; {words} (pre-wake with retries foreseen)", x["reading"]


def ind(part, rule):
    def f(r):
        x = r["main"]["T2_industrial_descriptive"][part]
        return gi(x["estimate"], x["ci95_objects_resampled"]), rule(x["ci95_objects_resampled"])
    return f


def levels(rn, pols):
    def f(r):
        L = r["main"]["levels"]
        return " / ".join(f"{L[f'{rn}:{p}']['items']:.0f}" for p in pols), None
    return f


def aband(r):
    L = r["main"]["levels"]
    return " / ".join(f"{100 * L[f'light:{p}']['abandoned']:.1f}%" for p in ("aaa", "eee", "LLL", "O")), None


def over1(r):
    v = r["main"]["levels"]["light:O"]["over_1s_share"]
    return f"{100 * v:.1f}%", v <= 0.05


def durs(r):
    return (" / ".join(f"{x:.1f}" for x in (r["t_type"][0], r["t_type"][1], r["t_type"][2], r["t_type"][4])) + " s (arm moving "
            + " / ".join(f"{x:.1f}" for x in (r["mv_type"][0], r["mv_type"][1], r["mv_type"][2], r["mv_type"][4])) + " s)"), None


def gpu_grid(key):
    def f(r):
        G = r["sensitivity"]["gpu"]
        vals = {k: v[key] for k, v in G.items()}
        lo = min(vals.items(), key=lambda kv: kv[1]["estimate"])
        hi = max(vals.items(), key=lambda kv: kv[1]["estimate"])
        s = f"{pct(lo[1]['estimate'])} ({lo[0]}) to {pct(hi[1]['estimate'])} ({hi[0]})"
        if key == "light:O_vs_e_prewake:gain":
            ok = sorted(k for k, v in vals.items() if v["estimate"] >= 0.03 and v["ci95_objects_resampled"][0] > 0)
            s += f"; reaches 3% with an interval above 0 in {len(ok)} of 9 cells"
            return s, len(ok)
        return s, None
    return f


def sleep_entry(r):
    S = r["sensitivity"]["sleep_entry"]
    return " / ".join(pct(S[k]["light:O_vs_e_prewake:gain"]["estimate"]) for k in ("0.0 s", "0.5 s", "2.0 s")), None


def tfac(r):
    T = r["sensitivity"]["timing_factor"]
    return " / ".join(pct(T[k]["light:e_vs_a:gain"]["estimate"]) for k in ("x1", "x5", "x10")), None


def theta(r):
    return f"light {r['rule']['light']['theta']}, industrial {r['rule']['industrial']['theta']}", (r["rule"]["light"]["theta"], r["rule"]["industrial"]["theta"])


def rule_iv(rn, key, rule):
    def f(r):
        iv = r["rule"][rn]["intervals_8h_5s"]
        vals = [iv[f"{A}:{key}"] for A in AV3]
        return " / ".join(gi(v["estimate"], v["ci95_objects_resampled"]) for v in vals), tuple(rule(v["ci95_objects_resampled"]) for v in vals)
    return f


def rule4h(r):
    rows = r["rule"]["light"]["outage 5 s, 4 h"]
    v = [x["rule_vs_best_fixed"] for x in rows.values() if x["rule_vs_best_fixed"] is not None]
    return f"{pct(min(v))} to {pct(max(v))}", None


def rule_ab(r):
    rows = r["rule"]["light"]["outage 5 s, 8 h"]
    ra = [x["rule_abandoned"] for x in rows.values()]
    bf = rows["0.5"]["best_fixed_abandoned"]
    return f"{100 * min(ra):.1f}–{100 * max(ra):.1f}% / {100 * bf:.1f}% (best fixed: {rows['0.5']['best_fixed']})", None


def mc(r):

    n_ok = sum(v["within_0.5pct"] for v in r["mc_check"].values())
    return f"{n_ok} of {len(r['mc_check'])} within 0.5%", n_ok == len(r["mc_check"])


def p2(r):
    x = r["posthoc"]["P2_prewake_vs_awake"][P2KEY]
    return gi(x["estimate"], x["ci95_objects_resampled"]), above(x["ci95_objects_resampled"])


def p2grid(r):
    G = r["posthoc"]["P2_prewake_vs_awake"]["gpu_grid (B = 2,000, objects resampled)"]
    lo = min(G.items(), key=lambda kv: kv[1]["estimate"])
    hi = max(G.items(), key=lambda kv: kv[1]["estimate"])
    return f"{pct(lo[1]['estimate'])} ({lo[0]}) to {pct(hi[1]['estimate'])} ({hi[0]})", None


def p2se(r):
    S = r["posthoc"]["P2_prewake_vs_awake"]["sleep_entry (B = 2,000, objects resampled)"]
    return " / ".join(pct(S[k]["estimate"]) for k in ("0 s", "0.5 s", "2 s")), None


def p1(table, pol, ref, rule):
    def f(r):
        T = r["posthoc"][table]
        vals = [T[A][pol] for A in AV4]
        return " / ".join(gi(v[f"vs {ref}"], v[f"vs {ref} ci95"]) for v in vals), tuple(rule(v[f"vs {ref} ci95"]) for v in vals)
    return f


def p1_rule(r):
    T = r["posthoc"]["P1_all_scenes"]
    a = [T[A]["rule"]["vs e awake"] for A in AV4]
    b = [T[A]["rule"]["vs e pre-wake"] for A in AV4]
    return f"{pct(min(a))} to {pct(max(a))} / {pct(min(b))} to {pct(max(b))}", None


def p1_od(r):
    T = r["posthoc"]["P1_all_scenes"]
    return " / ".join(f"{pct(T[A]['O on-demand']['vs e pre-wake'])} ({100 * T[A]['O on-demand']['over_1s_share']:.1f}% over 1 s)" for A in AV4), None


def p1_items(r):
    T = r["posthoc"]["P1_all_scenes"]
    g = lambda p: [T[A][p]["items"] for A in AV4]   # noqa: E731
    return (f"rule {g('rule')[-1]:.0f}; e awake {g('e awake')[-1]:.0f}; e pre-wake {g('e pre-wake')[-1]:.0f}; ideal "
            f"{min(g('ideal rule')):.0f}–{max(g('ideal rule')):.0f}; O on-demand {min(g('O on-demand')):.0f}–{max(g('O on-demand')):.0f}"), None


def theta_x(r):
    t = r["theta"]
    br = [v for k, v in t.items() if k.startswith("branch")]
    return f"{100 * t['eee_awake']:.1f}% / {100 * t['O_with_e_fallback']:.1f}% / {100 * min(br):.1f}–{100 * max(br):.1f}%", None


def split(rn):
    def f(r):
        s = r["t1_split"]
        e, cf, co = s["estimate"], s["ci95_objects_fixed"], s["ci95_objects_resampled"]
        parts = [f"{pct(e[f'{rn}|{k}|gain'])} (objects {pct(co[f'{rn}|{k}|gain'][0])}, {pct(co[f'{rn}|{k}|gain'][1])})" for k in ("first", "retries", "both")]
        return " / ".join(parts), None
    return f


def share(r):
    s = r["t1_split"]
    e, co = s["estimate"], s["ci95_objects_resampled"]
    return " ; ".join(f"{rn} {100 * e[f'{rn}|first_share']:.1f}% (objects {100 * co[f'{rn}|first_share'][0]:.1f}–{100 * co[f'{rn}|first_share'][1]:.1f})"
                      for rn in ("light", "industrial")), e["light|first_share"] > 0.5


def inputs(r):
    t = r["t_type"]
    return f"8 h; 8 s; success {t[0]:.2f} s (failures {t[1]:.2f}–{t[4]:.2f} s)", None


GET = {"1": t1("light"), "2": t1("industrial"), "4": t1_upper, "5": t2("O vs e"), "6": t2("O vs L"), "7": pw,
       "8": ind("O vs e", incl), "9": ind("O vs L", above),
       "10": levels("light", ("aaa", "eee", "eee_prewake", "LLL", "O")), "11": levels("industrial", ("aaa", "eee", "LLL", "O")),
       "12": aband, "13": over1, "23": durs, "24": gpu_grid("light:O_vs_e:gain"), "25": gpu_grid("light:O_vs_e_prewake:gain"),
       "26": sleep_entry, "27": tfac, "28": theta,
       "29": rule_iv("light", "rule_vs_best_fixed", below), "30": rule_iv("light", "rule_vs_e_prewake", below),
       "31": rule_iv("industrial", "rule_vs_best_fixed", incl), "32": rule4h, "33": rule_ab, "34": mc,
       "47": p2, "48": p2grid, "49": p2se,
       "50": p1("P1_all_scenes", "ideal rule", "e pre-wake", incl), "51": p1("P1_evaluation_half", "ideal rule", "e pre-wake", above),
       "52": p1_rule, "53": p1_od, "54": p1_items, "54b": theta_x, "54c": split("light"), "54d": split("industrial"),
       "54e": share, "92": inputs}

NEW = [("N1", "Offload vs pre-wake with cap-compliant retries (speculative wake before every non-final attempt ends), light",
        "O_vs_e_prewake_spec:gain", "reading"),
       ("N2", "Pre-wake with cap-compliant retries vs e awake, light", "e_prewake_spec_vs_e_awake:gain", above),
       ("N3", "Pre-wake with cap-compliant retries vs frozen pre-wake (foresight), light", "e_prewake_spec_vs_e_prewake:gain", None),
       ("N4", "Rule (as run) vs pre-wake with cap-compliant retries, light, all scenes", "rule_vs_e_prewake_spec:gain", below)]


def reading_of(est, ci):
    return ("depends on the GPU staying awake" if (est < 0.03 or ci[0] <= 0) else "gains ≥ 3%, interval above 0")


_EF = os.path.join(OUT, "rule_gr_convnet_only.json")
EONLY = json.load(open(_EF)) if os.path.exists(_EF) else None
_FF = os.path.join(OUT, "rule_forms.json")
FORMS = json.load(open(_FF)) if os.path.exists(_FF) else None
_PF = os.path.join(OUT, "rule_prewake.json")
PREW = json.load(open(_PF)) if os.path.exists(_PF) else None
PREWAKE_TABLE = """**Pre-wake used by each comparison** (light robot; the industrial robot has no GPU gating, so every industrial row runs
with the GPU awake). Every B(k) column uses the q11e controller: the GPU sleeps only if the gap is at least 4 s.

| Rows | Pre-wake on each side |
|---|---|
| 5, 24 (O vs e), 8 | O: GPU asleep, woken on demand for an on-robot fallback; e-e-e: GPU always awake |
| 6 (O vs L) | O as above; L-L-L: GPU asleep (no on-robot GR-ConvNet) |
| 7, 25, 26 (O vs e with pre-wake) | O as above; e-e-e: frozen pre-wake, retries foreseen (best case) |
| 29, 31, 33 (rule vs best fixed) | rule as registered: GPU awake; best fixed chosen from frozen candidates (GPU awake, on-demand or frozen pre-wake); chosen: e-L [frozen pre-wake] |
| 30 (rule vs e with pre-wake) | rule: GPU awake; e-e-e: frozen pre-wake (best case) |
| 50-54 (table P1) | ideal rule: frozen pre-wake, link drops and retries foreseen (reference); e-e-e: frozen pre-wake |
| N1-N3 | e-e-e: cap-compliant pre-wake (speculative wake for retries) against O (on demand), GPU awake, or frozen pre-wake |
| N4 | rule: GPU awake; e-e-e: cap-compliant pre-wake |
| N5-N7 | implementable rule: GPU sleeps while offloading, wake starts at an unforeseen drop; best fixed: frozen candidates plus implementable baselines |
| N8 | ideal-rule reference: frozen pre-wake, drops foreseen |
| N9, N11-N13, N17-N19 | rule: GPU awake; plan: frozen pre-wake (best case for the plan) |
| N14-N16 | rule: GPU awake; edge only: GPU asleep |
| N29-N31 | rule form (i) and e-e-e both cap-compliant pre-wake (the rule's GPU is woken before every attempt, since link drops cannot be foreseen) |
| N32-N34 | rule: cap-compliant; e-e-e: frozen pre-wake, retries foreseen (UPPER BOUND for e-e-e) |
| N35 | both best case: rule with drops and retries foreseen; e-e-e with retries foreseen |
| N36-N49 (main statement: N41-N43, N47-N49) | rule forms (NOT the pre-registered rule): (i) GPU woken before every attempt; (ii) GPU asleep while offloading, wake at the drop, cap-compliant pre-wake for on-robot retries; fixed plans in their best cap-compliant form (GPU awake, cap-compliant pre-wake, on demand, (i) or (ii)); e-e-e cap-compliant |
"""
_MF = os.path.join(OUT, "mixed_retry_bracket.json")
MIXB = json.load(open(_MF)) if os.path.exists(_MF) else None
MIX_NOTE = ("**Modelling assumption (mixed retries; applies to the frozen rule evaluation too):** a retry by a different method "
            "or location than the failed attempt (edge after on-robot, on-robot after edge, GG-CNN2 after GR-ConvNet) is "
            "given the retrying method's own retry rate. No trial ran a mixed retry, so this is unmeasured. Rows N11-N28 "
            "bracket it: (a) as modelled; (b) the retrying method's first-attempt rate; (c) the lower of the two methods' "
            "retry rates (scripts/q11g_mixed_retry_bracket.py). **What the bracket tests:** the edge/robot switches. For "
            "GG-CNN2 after a GR-ConvNet failure it is no two-sided test: on these data GG-CNN2's own attempt-2 retry rate "
            "(0.477) is already below GR-ConvNet's (0.525), so (c) equals (a) at the step e-L and e-L-L use, and (b) only "
            "raises it (to GG-CNN2's first-attempt rate). Plans that switch to GG-CNN2 after a failure (e-L, e-L-L) are "
            "therefore sensitivity only, labelled 'assumes GG-CNN2 after a GR-ConvNet failure performs as after its own "
            "failures (unmeasured)'.")


def SW_TXT(SWV, gs):
    """Where the switching gain's interval is above 0, against the pre-registered 3% bar (generated from the data)."""
    pos = [(k, v) for k, v in SWV.items() if v is not None and v["ci95_objects_resampled"][0] > 0]
    pa = [(k, v) for k, v in pos if k[3] == "a"]
    txt = ("Under (a) the switching gain's interval is above 0 only for "
           + ", ".join(f"{k[0]}, {k[1]}, availability {k[2]}: {gs(*k)}" for k, v in pa) if pa else "Under (a) no switching-gain interval is above 0")
    big = [k for k, v in pa if v["estimate"] >= 0.03]
    txt += ("; " + ("none of these reaches" if not big else "some reach") + " the pre-registered 3% bar.")
    pb = [(k, v) for k, v in pos if k[3] == "b" and v["estimate"] >= 0.03]
    if pb:
        txt += (" Only under (b), the unmeasured optimistic end, does it reach 3% with an interval above 0: "
                + ", ".join(f"{k[0]}, {k[1]}, availability {k[2]}: {gs(*k)}" for k, v in pb) + ".")
    return txt


def main():
    R = {m: json.load(open(os.path.join(OUT, f"model_{m}.json"))) for m in ["A"] + ALL}
    rows = []
    for ln in open(DOC_IN):
        ln = ln.rstrip("\n").replace("\\|", "\x00")          # keep escaped pipes inside cells
        if not re.match(r"^\| \d+[a-z]? \|", ln):
            continue
        cells = [c.strip().replace("\x00", "\\|") for c in ln.strip().strip("|").split("|")]
        rows.append(tuple(cells[:5]) if len(cells) >= 5 else tuple(cells + [""] * (5 - len(cells))))
    out = []
    for rid, name, val, typ, note in rows:
        if rid in GET:
            fA = GET[rid](R["A"])
            vals = {k: GET[rid](R[k]) for k in ALL}
            if fA[1] is None:
                verdict = "descriptive (values change with k; no test or reading attached)"
            else:
                bad = [k[1:] for k in ALL if vals[k][1] != fA[1]]
                verdict = "**holds** across k = 0.64–2.571" if not bad else f"**changes** at k = {', '.join(bad)}"
                if rid in ("29", "31") and EONLY is not None:
                    rn = "light" if rid == "29" else "industrial"
                    bf = {k: EONLY["models"][k]["rows"][rn]["0.5"]["best_fixed_frozen_candidates"] for k in ["A"] + ALL}
                    sw = [k for k, n in bf.items() if "L" in n.split("[")[0]]
                    desc = "; ".join(f"{n} ({', '.join(('frozen and A' if k == 'A' else 'k ' + k[1:]) for k in bf if bf[k] == n)})"
                                     for n in dict.fromkeys(bf.values()))
                    verdict += (f"; best fixed here: {desc}"
                                + (f"; where it switches to GG-CNN2 after a GR-ConvNet failure ({', '.join(('A' if k == 'A' else 'k ' + k[1:]) for k in sw)}), it "
                                   "**assumes GG-CNN2 after a GR-ConvNet failure performs as after its own failures (unmeasured)**" if sw else "")
                                + "; so this row is SENSITIVITY; the robust comparison is the rule vs the never-switching "
                                  f"on-robot plan ({'N11-N13' if rid == '29' else 'N20-N22'}); best GR-ConvNet-only: {'N9' if rid == '29' else 'N10'}")
                if rid == "7":
                    verdict += ("; the pre-registered wording rule's reading (below the 3% bar) holds, but unlike the record "
                                "(interval including zero) every B(k) interval is above zero")
            out.append(f"| {rid} | {name} | {val} | {fA[0]} | " + " | ".join(vals[k][0] for k in SHOW) + f" | {verdict} |")
        elif rid in SAME:
            out.append(f"| {rid} | {name} | {val} | — | same | same | same | does not depend on the time model |")
        elif rid in PILOT:
            out.append(f"| {rid} | {name} | {val} | — | not recomputed | not recomputed | not recomputed | pilot data or the pilot's shift simulator; not rerun under B(k) |")
        elif rid in PHASE1:
            out.append(f"| {rid} | {name} | {val} | — | not recomputed | not recomputed | not recomputed | Phase 1 simulator (uses the same 12 s and 8 s); not rerun |")
        else:
            out.append(f"| {rid} | {name} | {val} | — | ? | ? | ? | unclassified |")
    new = []
    for rid, name, A_, ver in (("N5", "Implementable rule (GPU sleeps, wake at an unforeseen drop) vs best fixed incl. implementable baselines, light, 8 h", "0.5", "implementable"),
                                ("N6", "Same, availability 0.75", "0.75", "implementable"), ("N7", "Same, availability 0.95", "0.95", "implementable"),
                                ("N8", "Ideal-rule reference (drops foreseen; not a method) vs the same best fixed, availability 0.95", "0.95", "ideal-rule reference")):
        def cellr(r, A_=A_, ver=ver):
            if "rule_impl" not in r:
                return "—"
            x = r["rule_impl"]["light"][f"{A_}:{ver}_vs_best_fixed"]
            o = r["rule_impl"]["light"]["point"][A_][f"{ver}: over_1s"]
            return gi(x["estimate"], x["ci95_objects_resampled"]) + f"; {100 * o:.1f}% over 1 s"
        new.append(f"| {rid} | {name} | (new) | {cellr(R['A'])} | " + " | ".join(cellr(R[k]) for k in SHOW)
                   + " | post hoc; "
                   + ("over the 5% latency limit at every k (excluded from best-policy claims)" if A_ in ("0.5", "0.75") and ver == "implementable"
                      else "within the latency limit; identical to an outage-fallback baseline that the cap excluded on the selection half" if ver == "implementable"
                      else "reference only") + " |")
    for rid, name, key, rule in NEW:
        def cell(r, key=key):
            x = r["spec_prewake"][key]
            return gi(x["estimate"], x["ci95_objects_resampled"])
        def rd(r, key=key, rule=rule):
            x = r["spec_prewake"][key]
            if rule == "reading":
                return reading_of(x["estimate"], x["ci95_objects_resampled"])
            return None if rule is None else rule(x["ci95_objects_resampled"])
        a, ks = rd(R["A"]), {k: rd(R[k]) for k in ALL}
        verdict = ("descriptive" if a is None else ("**holds** across k" if all(v == a for v in ks.values())
                                                    else "**changes** at k = " + ", ".join(k[1:] for k, v in ks.items() if v != a)))
        if rule == "reading":
            verdict += f" (A: {a}; " + "; ".join(f"k {k[1:]}: {v}" for k, v in ks.items()) + ")"
        new.append(f"| {rid} | {name} | (new) | {cell(R['A'])} | " + " | ".join(cell(R[k]) for k in SHOW) + f" | {verdict} |")
    if EONLY is not None:
        for rid, rn, rule in (("N9", "light", below), ("N10", "industrial", incl)):
            def celle(m, rn=rn):
                rr = EONLY["models"][m]["rows"][rn]
                best = sorted({rr[A]["best_fixed_gr_convnet_only"] for A in AV3})
                return (" / ".join(gi(rr[A]["gr_convnet_only:rule_vs_best_fixed"]["estimate"], rr[A]["gr_convnet_only:rule_vs_best_fixed"]["ci95_objects_resampled"])
                                   for A in AV3) + f"; best: {' / '.join(best)}")
            def rde(m, rn=rn, rule=rule):
                rr = EONLY["models"][m]["rows"][rn]
                return tuple(rule(rr[A]["gr_convnet_only:rule_vs_best_fixed"]["ci95_objects_resampled"]) for A in AV3)
            a = rde("A")
            bad = [k[1:] for k in ALL if rde(k) != a]
            verdict = (("**holds** across k" if not bad else "**changes** at k = " + ", ".join(bad))
                       + "; post hoc; candidates restricted to GR-ConvNet only (robot e or edge O, never GG-CNN2); "
                       + ("the rule loses (interval below 0)" if rn == "light" else "no clear difference (interval includes 0)")
                       + " is the reading tested; the chosen plan (robot e-e, never switches) needs no mixed-retry assumption; "
                         "the rule's own edge/robot switches are bracketed in N11-N28")
            new.append(f"| {rid} | Rule vs best GR-ConvNet-only fixed policy, {rn}, 8 h, availability 0.5 / 0.75 / 0.95 | (new; "
                       f"frozen comparison is row {'29' if rn == 'light' else '31'}) | {celle('A')} | " + " | ".join(celle(k) for k in SHOW) + f" | {verdict} |")
    if MIXB is not None:
        n = 11
        BR = {"a": "(a) as modelled", "b": "(b) first-attempt rate", "c": "(c) lower retry rate"}
        for rn, rule in (("light", below), ("industrial", incl)):
            for lab, short in (("robot e-e-e (never switches)", "robot e-e-e with pre-wake (never switches; no mixed-retry assumption on this side)"
                                if rn == "light" else "robot e-e-e (never switches; no mixed-retry assumption on this side)"),
                               ("edge only (waits at the station for the link)", "edge only, waiting for the link (never switches)"),
                               ("best fixed", "best fixed re-chosen, SENSITIVITY: may switch to GG-CNN2 after a failure (e-L, e-L-L); "
                                "assumes GG-CNN2 after a GR-ConvNet failure performs as after its own failures (unmeasured)")):
                for br in ("a", "b", "c"):
                    def cellm(m, rn=rn, lab=lab, br=br):
                        t = MIXB["models"][m][br]
                        iv = t["intervals"]
                        parts = [gi(iv[f"{rn}:{A}:rule_vs_{lab}:gain"]["estimate"], iv[f"{rn}:{A}:rule_vs_{lab}:gain"]["ci95_objects_resampled"]) for A in AV3]
                        extra = ""
                        if lab == "best fixed":
                            extra = "; best: " + " / ".join(sorted({t[rn]["rows"][A]["best_fixed"] for A in AV3}))
                        else:
                            extra = ("; plan abandons " + " / ".join(f"{100 * iv[f'{rn}:{A}:rule_vs_{lab}:other_abandoned']['estimate']:.1f}%" for A in AV3)
                                     + "; plan's attempts over 1 s " + " / ".join(f"{100 * iv[f'{rn}:{A}:rule_vs_{lab}:other_over_1s']['estimate']:.1f}%" for A in AV3))
                        return " / ".join(parts) + extra
                    def rdm(m, rn=rn, lab=lab, br=br, rule=rule):
                        iv = MIXB["models"][m][br]["intervals"]
                        return tuple(rule(iv[f"{rn}:{A}:rule_vs_{lab}:gain"]["ci95_objects_resampled"]) for A in AV3)
                    a = rdm("A")
                    bad = [k[1:] for k in ALL if rdm(k) != a]
                    verdict = (("**holds** across k" if not bad else "**changes** at k = " + ", ".join(bad))
                               + f"; post hoc; mixed-retry bracket {BR[br]}; reading tested: "
                               + ("the rule loses (interval below 0)" if rn == "light" else "no clear difference (interval includes 0)"))
                    new.append(f"| N{n} | Rule vs {short}, {rn}, 8 h, availability 0.5 / 0.75 / 0.95, {BR[br]} | (new) | {cellm('A')} | "
                               + " | ".join(cellm(k) for k in SHOW) + f" | {verdict} |")
                    n += 1
    if PREW is not None:
        n = 29
        BRP = {"a": "(a) as modelled", "b": "(b) first-attempt rate", "c": "(c) lower retry rate"}
        rowsp = [("MAIN", "Rule form (i) wake before every attempt vs e-e-e, both with the cap-compliant pre-wake", "abc"),
                 ("e-e-e upper bound", "Rule (cap-compliant pre-wake) vs e-e-e with the frozen pre-wake, retries foreseen (UPPER BOUND for e-e-e)", "abc"),
                 ("both best case", "Rule vs e-e-e, both best case (rule: link drops and retries foreseen; e-e-e: retries foreseen)", "a")]
        for key, name, brs in rowsp:
            for br in brs:
                def cellp(m, key=key, br=br):
                    iv = PREW["models"][m][br]
                    return " / ".join(gi(iv[f"light:{A}:{key}:gain"]["estimate"], iv[f"light:{A}:{key}:gain"]["ci95_objects_resampled"]) for A in AV3) + \
                        "; rule over 1 s " + " / ".join(f"{100 * iv[f'light:{A}:{key}:x_over_1s']['estimate']:.1f}%" for A in AV3)
                def rdp(m, key=key, br=br):
                    iv = PREW["models"][m][br]
                    return tuple(("below" if below(iv[f"light:{A}:{key}:gain"]["ci95_objects_resampled"]) else
                                  "above" if above(iv[f"light:{A}:{key}:gain"]["ci95_objects_resampled"]) else "includes 0") for A in AV3)
                a = rdp("A")
                bad = [k[1:] for k in ALL if rdp(k) != a]
                verdict = (("**holds** across k" if not bad else "**changes** at k = " + ", ".join(bad))
                           + f" (A: interval {' / '.join(a)}); post hoc; mixed-retry bracket {BRP[br]}")
                new.append(f"| N{n} | {name}, light, 8 h, availability 0.5 / 0.75 / 0.95, {BRP[br]} | (new) | {cellp('A')} | "
                           + " | ".join(cellp(k) for k in SHOW) + f" | {verdict} |")
                n += 1
    if FORMS is not None:
        n = 36
        BRF = {"a": "(a) as modelled", "b": "(b) first-attempt rate", "c": "(c) lower retry rate"}
        for form in ("(i) wake before every attempt", "(ii) wake at the drop"):
            def cello(m, form=form):
                iv = FORMS["models"][m]["a"]["intervals"]
                return "attempts over 1 s " + " / ".join(f"{100 * iv[f'light:{A}:rule form {form}:over_1s']['estimate']:.1f}%" for A in AV3)
            new.append(f"| N{n} | Rule form {form} (NOT the pre-registered rule), light, availability 0.5 / 0.75 / 0.95 | (new) | {cello('A')} | "
                       + " | ".join(cello(k) for k in SHOW) + " | post hoc; a form counts only where at most 5% of attempts exceed 1 s |")
            n += 1
        for rn, rule in (("light", None), ("industrial", None)):
            for other in ("best fixed (best cap-compliant forms)", "cap-compliant e-e-e"):
                for br in "abc":
                    def cellf(m, rn=rn, other=other, br=br):
                        t = FORMS["models"][m][br]
                        iv, rows = t["intervals"], t[rn]["rows"]
                        parts = []
                        for A in AV3:
                            k = f"{rn}:{A}:rule best form vs {other}:gain"
                            parts.append(gi(iv[k]["estimate"], iv[k]["ci95_objects_resampled"]) if k in iv else "no compliant form")
                        forms_ = "/".join((rows[A]["rule_best_form"] or "none").split(" ")[0] for A in AV3)
                        extra = f"; rule form {forms_}"
                        if other.startswith("best fixed"):
                            extra += "; best fixed " + " / ".join(" ".join(rows[A]["best_fixed"]) if rows[A]["best_fixed"] else "none" for A in AV3)
                        return " / ".join(parts) + extra
                    def rdf(m, rn=rn, other=other, br=br):
                        iv = FORMS["models"][m][br]["intervals"]
                        out_ = []
                        for A in AV3:
                            k = f"{rn}:{A}:rule best form vs {other}:gain"
                            out_.append("n/a" if k not in iv else "below" if below(iv[k]["ci95_objects_resampled"])
                                        else "above" if above(iv[k]["ci95_objects_resampled"]) else "includes 0")
                        return tuple(out_)
                    a = rdf("A")
                    bad = [k[1:] for k in ALL if rdf(k) != a]
                    verdict = (("**holds** across k" if not bad else "**changes** at k = " + ", ".join(bad))
                               + f" (A: interval {' / '.join(a)}); post hoc; NOT the pre-registered rule; mixed-retry bracket {BRF[br]}")
                    new.append(f"| N{n} | Rule's best cap-compliant form vs {other}, {rn}, 8 h, availability 0.5 / 0.75 / 0.95, {BRF[br]} | (new) | "
                               f"{cellf('A')} | " + " | ".join(cellf(k) for k in SHOW) + f" | {verdict} |")
                    n += 1
    head = open(os.path.join(os.path.dirname(__file__), "q11d_header.md")).read()
    if MIXB is not None:
        lab = "robot e-e-e (never switches)"
        b1 = MIXB["models"]["B1"]["a"]["intervals"]
        ROB_REF = ("**For reference (light robot, B(1), (a)): the rule as registered (GPU awake) against robot e-e-e with the frozen "
               "pre-wake, retries foreseen (rows N11-N13):** " + " / ".join(
                   gi(b1[f"light:{A}:rule_vs_{lab}:gain"]["estimate"], b1[f"light:{A}:rule_vs_{lab}:gain"]["ci95_objects_resampled"]) for A in AV3)
               + " at availability 0.5 / 0.75 / 0.95. It compares a GPU-awake rule with a best-case pre-wake plan. The frozen "
               "comparison against the best fixed policy (rows 29, 31; e-L or e-L-L) is sensitivity: it assumes GG-CNN2 after a "
               "GR-ConvNet failure performs as after its own failures (unmeasured).")
        ROB = ROB_REF
        FORMS_TXT = ""
        if FORMS is not None:
            fb = FORMS["models"]["B1"]["a"]
            k95 = "light:0.95:rule best form vs best fixed (best cap-compliant forms):gain"
            row95 = fb["light"]["rows"]["0.95"]
            tw = row95["rule_twin_among_fixed_plans"].get(row95["rule_best_form"], {})
            FORMS_TXT = ("**Rule forms (rows N36-N49; post hoc; NOT the pre-registered rule, which keeps the GPU awake).** (i) wakes the "
                         "GPU before every attempt; (ii) sleeps while offloading and starts the wake on a link drop. Share of attempts "
                         "over 1 s (B(1)): (i) " + " / ".join(f"{100 * fb['intervals'][f'light:{A}:rule form (i) wake before every attempt:over_1s']['estimate']:.1f}%" for A in AV3)
                         + "; (ii) " + " / ".join(f"{100 * fb['intervals'][f'light:{A}:rule form (ii) wake at the drop:over_1s']['estimate']:.1f}%" for A in AV3)
                         + " at availability 0.5 / 0.75 / 0.95; a form counts only where at most 5% exceed 1 s. Against the best "
                         f"fixed plan in its best cap-compliant form ({' '.join(row95['best_fixed'])}, which switches to GG-CNN2: "
                         f"unmeasured), the rule's best form at availability 0.95 (form (ii)), B(1), (a): "
                         f"{gi(fb['intervals'][k95]['estimate'], fb['intervals'][k95]['ci95_objects_resampled'])}. Its identical fixed twin "
                         f"(offload O x3 | down e-e-e, form (ii)) was excluded by the abandonment cap on the selection half "
                         f"({100 * tw.get('abandoned', float('nan')):.1f}% against {100 * row95['abandonment_cap']:.1f}%), while the rule is "
                         "not held to that cap, so this is not a gain from switching. At 0.5 and 0.75 (form (i)) the intervals include 0.")
            # MAIN statement: B(1), (a), both robots, base mix and 0.61, each availability; (b), (c) beside
            F61p = os.path.join(OUT, "phase9_rule_forms_0.61_B1.json")
            F61 = json.load(open(F61p)) if os.path.exists(F61p) else None
            mixes = [("base mix", FORMS["models"]["B1"])] + ([("0.61 (phase 9)", F61)] if F61 else [])
            key = lambda rn, A: f"{rn}:{A}:rule best form vs cap-compliant e-e-e:gain"          # noqa: E731
            FN = {"(i)": "wake before every attempt", "(ii)": "wake on link drop"}
            SWp, SW61p = os.path.join(OUT, "rule_switching_gain.json"), os.path.join(OUT, "phase9_switching_gain_0.61_B1.json")
            SWD = {"base mix": json.load(open(SWp)) if os.path.exists(SWp) else None,
                   "0.61 (phase 9)": json.load(open(SW61p)) if os.path.exists(SW61p) else None}
            T = ["| Robot | Mix | Availability | Rule form used (its best cap-compliant form) | Rule vs cap-compliant e-e-e: (a); (b); (c) "
                 "| Rule vs edge only, waiting for the link: (a); (b); (c) | Better never-switching baseline (meets the 1 s cap; chosen on the "
                 "selection half) | **Switching gain** (rule vs the better baseline): (a); (b); (c) |",
                 "|---|---|---|---|---|---|---|---|"]
            V, SWV = {}, {}
            abc = lambda f_: "; ".join(f"({br}) {f_(br)}" for br in "abc")        # noqa: E731
            for rn in ("light", "industrial"):
                for mn, D in mixes:
                    for A in AV3:
                        for br in "abc":
                            V[(rn, mn, A, br)] = D[br]["intervals"][key(rn, A)]
                        c_ee = abc(lambda br: gi(V[(rn, mn, A, br)]["estimate"], V[(rn, mn, A, br)]["ci95_objects_resampled"]))
                        S_ = SWD.get(mn)
                        if S_ is not None:
                            ivs = {br: S_[br]["intervals"] for br in "abc"}
                            ke, ks = f"{rn}:{A}:vs edge only, waiting for the link:gain", f"{rn}:{A}:switching gain:gain"
                            for br in "abc":
                                SWV[(rn, mn, A, br)] = ivs[br].get(ks)
                            eo = ivs["a"][f"{rn}:{A}:vs edge only, waiting for the link:other_over_1s"]["estimate"]
                            c_eo = abc(lambda br: gi(ivs[br][ke]["estimate"], ivs[br][ke]["ci95_objects_resampled"])) + f" [edge only: {100 * eo:.1f}% of attempts over 1 s]"
                            bb = S_["a"][rn]["rows"][A]["better_baseline"] or "none"
                            ksq = ks.replace(":gain", ":gain_equal_abandonment")
                            c_sw = ("**" + abc(lambda br: gi(ivs[br][ks]["estimate"], ivs[br][ks]["ci95_objects_resampled"])) + "**"
                                    + f" [at equal abandonment (a): {gi(ivs['a'][ksq]['estimate'], ivs['a'][ksq]['ci95_objects_resampled'])}]")
                        else:
                            c_eo = bb = c_sw = "not computed"
                        frm = D["a"][rn]["rows"][A]["rule_best_form"].split(" ")[0]
                        ov = D["a"]["intervals"][f"{rn}:{A}:rule best form vs cap-compliant e-e-e:rule_over_1s"]["estimate"]
                        fdesc = (f"{frm} {FN[frm]}; {100 * ov:.1f}% of attempts over 1 s" if rn == "light"
                                 else "no GPU gating: both forms run with the GPU awake")
                        T.append(f"| {rn} | {mn} | {A} | {fdesc} | {c_ee} | {c_eo} | {bb} | {c_sw} |")
            gs = lambda rn, mn, A, br: gi(SWV[(rn, mn, A, br)]["estimate"], SWV[(rn, mn, A, br)]["ci95_objects_resampled"])   # noqa: E731
            g = lambda rn, mn, A, br: gi(V[(rn, mn, A, br)]["estimate"], V[(rn, mn, A, br)]["ci95_objects_resampled"])   # noqa: E731
            rec = R["A"]["rule"]["light"]["intervals_8h_5s"]
            recs = " / ".join(gi(rec[f"{A}:rule_vs_best_fixed"]["estimate"], rec[f"{A}:rule_vs_best_fixed"]["ci95_objects_resampled"]) for A in AV3)
            m61 = "0.61 (phase 9)"
            ROB = ("**Main statement: the rule against the never-switching on-robot plan e-e-e, both with the cap-compliant pre-wake "
                   "of the final time model; time model B(1); mixed-retry case (a), with (b) and (c) beside it as the bracket.** "
                   "Each cell uses the rule's best cap-compliant form at that availability (rows N41-N43 and N47-N49; the 0.61 mix is "
                   "phase 9's object reweighting, results/q11-time-check/phase9_rule_forms_0.61_B1.json and "
                   "phase9_switching_gain_0.61_B1.json; edge only and the switching gain: scripts/q11j_switching_gain.py).\n\n" + "\n".join(T) + "\n\n"
                   + "Under the corrected time model and a cap-compliant, never-switching baseline, the rule is not distinguishable "
                   f"from on-robot e-e-e at availability 0.5 and 0.75 (light robot, base mix: {g('light', 'base mix', '0.5', 'a')} and "
                   f"{g('light', 'base mix', '0.75', 'a')}; industrial: {g('industrial', 'base mix', '0.5', 'a')} and {g('industrial', 'base mix', '0.75', 'a')}); "
                   f"it comes out ahead there only if a retry after switching method succeeds as often as a first attempt (unmeasured; "
                   f"case (b): light {g('light', 'base mix', '0.5', 'b')} and {g('light', 'base mix', '0.75', 'b')}). At availability 0.95 "
                   f"the light robot's best cap-compliant form wakes the GPU only on a link drop, and the rule is ahead in every case "
                   f"({g('light', 'base mix', '0.95', 'a')} under (a) at the base mix"
                   + (f"; {g('light', m61, '0.95', 'a')} at 0.61" if F61 else "")
                   + "): the rule then almost always offloads with the GPU asleep, so this is offloading's gain over an on-robot "
                   f"GPU kept ready, not a gain from switching; the industrial robot (no GPU gating) shows no difference there "
                   f"({g('industrial', 'base mix', '0.95', 'a')}). The pre-registered result (rule vs best fixed policy, about -8%: "
                   f"{recs} at availability 0.5 / 0.75 / 0.95) is kept as the record; it was measured against a baseline using "
                   "best-case pre-wake or a GG-CNN2 switch."
                   + ("\n\n**Only the switching-gain column measures what switching adds;** the rule-vs-e-e-e column at high "
                      "availability measures offloading over on-robot execution. The better never-switching baseline is chosen by the "
                      "1 s latency cap only: edge only fails the abandonment cap for the same reason as the rule's own fixed twin (GR-ConvNet "
                      "on the edge loses more objects), and the rule is not held to that cap, so abandonment is handled by the "
                      "equal-abandonment gain shown beside it. Switching gain, B(1), (a), light robot: "
                      + " / ".join(gs("light", "base mix", A, "a") for A in AV3) + " at availability 0.5 / 0.75 / 0.95 (base mix)"
                      + ("; " + " / ".join(gs("light", m61, A, "a") for A in AV3) + " at 0.61" if (rn and SWD.get(m61)) else "")
                      + "; industrial robot: " + " / ".join(gs("industrial", "base mix", A, "a") for A in AV3) + " (base mix). "
                      + SW_TXT(SWV, gs) if SWD.get("base mix") else ""))
            ROB = (ROB + "\n\n" + FORMS_TXT + "\n\n" + "**Reference:** rule form (i) at every availability against cap-compliant e-e-e "
                   "(rows N29-N31), and against e-e-e at its best case (frozen pre-wake, retries foreseen; an upper bound for e-e-e; "
                   "rows N32-N34). " + ROB_REF)
        head = head.rstrip("\n") + "\n\n" + ROB + "\n\n" + MIX_NOTE + "\n"
        if PREW is not None:
            head = head + "\n" + PREWAKE_TABLE
    tab = ("| # | Number | Frozen value (thesis_numbers.md) | Model A recomputed | B(k = 0.64) | B(k = 1) | B(k = 2.571) | Conclusion across k = 0.64–2.571 |\n"
           "|---|---|---|---|---|---|---|---|\n")
    open(DOC_OUT, "w").write(head + "\n## Every thesis number\n\n" + tab + "\n".join(out) + "\n\n## New numbers (post hoc)\n\n" + tab + "\n".join(new) + "\n")
    print(f"wrote {DOC_OUT}: {len(out)} rows + {len(new)} new; reproduces frozen: {R['A'].get('reproduces_frozen_all')}")


if __name__ == "__main__":
    main()
