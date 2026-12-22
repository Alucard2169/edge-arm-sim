"""Phase 2 literature search, round 2 (Q0): grasp retry / failure recovery
combined with cloud, fog, edge or remote inference, plus forward citations.

Round 1 (15 OpenAlex queries, 2026-12-22 13:31 UTC) was run from a scratch
script with the same request format; its raw output is in
results/q0-litsearch/round1/ and its queries are listed in
docs/phase2/search_log.md.

Usage: python -I -m scripts.q0_litsearch --out results/q0-litsearch/round2
Writes one JSON file per query plus summary.json (query, filter, total hits,
records returned, UTC time). Records are metadata only (title, year, venue,
DOI, abstract reconstructed from OpenAlex's inverted index).
"""
import argparse
import datetime as dt
import json
import re
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "lit-search-script"}

# OpenAlex title+abstract queries. No date filter: for checking a gap, a wider
# window is the safer choice; years are recorded per record.
OPENALEX = {
    "R1_retry_x_remote": '(grasp OR grasping OR picking) AND (retry OR regrasp OR "re-grasp" OR "failure recovery" OR "failed grasp" OR "grasp failure" OR "sequential failure") AND (cloud OR fog OR edge OR offloading OR "remote inference" OR server)',
    "R2_binpick_x_remote": '("bin picking" OR "bin-picking") AND (cloud OR "edge computing" OR "edge server" OR offloading OR "remote inference")',
    "R3_cloudrob_x_failure": '("cloud robotics" OR "fog robotics" OR "edge robotics" OR "networked robotics") AND (grasp OR grasping OR manipulation) AND (failure OR retry OR recovery OR fallback)',
    "R4_remoteinf_x_fallback": '("remote inference" OR "edge inference" OR "cloud inference" OR "server-side inference" OR offloading) AND (robot OR manipulator) AND (fallback OR escalation OR "failure recovery" OR retry)',
    "R5_graspnets_x_remote": '("Dex-Net" OR "GQ-CNN" OR "GG-CNN" OR "GR-ConvNet" OR "Contact-GraspNet" OR AnyGrasp) AND (cloud OR edge OR offloading OR server)',
    "R6_failure_memory": '("failure memory" OR "non-Markov" OR "sequential failure" OR "repeated failure" OR "repeated grasp") AND (grasp OR grasping OR picking)',
}

# Forward citations (OpenAlex "cites:" filter).
CITES = {
    "C1_cites_sanders2020": ("W3092569237", None),  # Sanders et al., CASE 2020
    # Chinchali et al. (RSS 2019 / Auton. Robots 2021) citations that mention grasping or failure
    "C2_cites_chinchali_grasp_or_failure": ("W2912912135", "grasp OR grasping OR failure OR retry OR manipulation"),
}

# arXiv API queries (all fields), newest first.
ARXIV = {
    "A1_grasp_remote_failure": "all:grasp AND (all:cloud OR all:edge OR all:offloading OR all:server) AND (all:failure OR all:regrasp OR all:retry)",
    "A2_binpicking_remote": 'all:"bin picking" AND (all:cloud OR all:edge OR all:offloading OR all:server)',
    "A3_sequential_failure": 'all:"sequential failure" OR all:"repeated grasp" OR all:"failure memory"',
}


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode()
        except Exception as e:  # noqa: BLE001 - log and retry
            print("retry", k, e)
            time.sleep(3 * (k + 1))
    raise RuntimeError(url)


def recon(inv):
    if not inv:
        return ""
    pos = {i: w for w, idx in inv.items() for i in idx}
    return " ".join(pos[i] for i in sorted(pos))


def openalex(flt, search_note):
    params = {"filter": flt, "per-page": "100", "select": "id,doi,title,publication_year,type,primary_location,cited_by_count,abstract_inverted_index,locations"}
    if search_note:
        params["sort"] = "relevance_score:desc"
    d = json.loads(get("https://api.openalex.org/works?" + urllib.parse.urlencode(params)))
    hits = []
    for w in d["results"]:
        src = ((w.get("primary_location") or {}).get("source") or {})
        venues = sorted({((l.get("source") or {}).get("display_name") or "") for l in (w.get("locations") or [])} - {""})
        hits.append({"id": w["id"], "title": w["title"], "year": w["publication_year"], "type": w["type"],
                     "venue": src.get("display_name"), "all_venues": venues, "doi": w.get("doi"),
                     "cited": w["cited_by_count"], "abstract": recon(w.get("abstract_inverted_index"))[:2000]})
    return d["meta"]["count"], hits


def arxiv(q):
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": 0, "max_results": 100, "sortBy": "submittedDate", "sortOrder": "descending"})
    d = get(url)
    tot = int(re.search(r"<opensearch:totalResults[^>]*>(\d+)", d).group(1))
    hits = []
    for e in re.findall(r"<entry>(.*?)</entry>", d, re.S):
        g = lambda t: (re.search(rf"<{t}[^>]*>(.*?)</{t}>", e, re.S) or [None, ""])[1]
        hits.append({"id": g("id"), "title": re.sub(r"\s+", " ", g("title")), "published": g("published"),
                     "comment": re.sub(r"\s+", " ", g("arxiv:comment")), "journal_ref": g("arxiv:journal_ref"),
                     "abstract": re.sub(r"\s+", " ", g("summary"))[:2000]})
    return tot, hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = ap.parse_args().out
    summary = {}
    for key, q in OPENALEX.items():
        flt = f"title_and_abstract.search:{q},language:en"
        tot, hits = openalex(flt, True)
        summary[key] = {"source": "OpenAlex", "query": q, "filter": flt, "total": tot, "returned": len(hits)}
        json.dump(hits, open(f"{out}/{key}.json", "w"), indent=1)
        time.sleep(1)
    for key, (wid, extra) in CITES.items():
        flt = f"cites:{wid}" + (f",title_and_abstract.search:{extra}" if extra else "")
        tot, hits = openalex(flt, bool(extra))
        summary[key] = {"source": "OpenAlex forward citations", "query": flt, "filter": flt, "total": tot, "returned": len(hits)}
        json.dump(hits, open(f"{out}/{key}.json", "w"), indent=1)
        time.sleep(1)
    for key, q in ARXIV.items():
        tot, hits = arxiv(q)
        summary[key] = {"source": "arXiv API", "query": q, "total": tot, "returned": len(hits)}
        json.dump(hits, open(f"{out}/{key}.json", "w"), indent=1)
        time.sleep(3)
    for v in summary.values():
        v["run_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    json.dump(summary, open(f"{out}/summary.json", "w"), indent=1)
    for k, v in summary.items():
        print(f"{k}: total {v['total']}, returned {v['returned']}")


if __name__ == "__main__":
    main()
