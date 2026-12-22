"""Run fixed OpenAlex queries; save raw hits and a screening sheet.
Usage: python -I openalex_search.py OUTDIR"""
import json, sys, time, urllib.parse, urllib.request

OUT = sys.argv[1]
FROM, TO = "2021-01-01", "2026-12-31"
Q = {
 "Q9_grasp_edge_offload": '(grasp OR grasping OR "bin picking") AND (offloading OR "edge server" OR "cloud robotics" OR "fog robotics" OR "edge computing")',
 "Q10_binpick_throughput": '("bin picking" OR "bin-picking" OR "pick and place") AND (throughput OR "picks per hour" OR "cycle time") AND (failure OR retry OR "success rate")',
 "Q11_robot_uncertainty_offload": '(robot OR robotic) AND (offloading OR "cloud inference" OR "edge inference") AND (uncertainty OR confidence) AND (perception OR detection OR grasp)',
 "Q12_multirobot_wifi": '("mobile robots" OR AMR OR AGV OR "multi-robot") AND (Wi-Fi OR WLAN OR "IEEE 802.11") AND (latency OR contention OR "network load" OR throughput)',
 "Q13_jetson_energy": '(Jetson OR "embedded GPU") AND (energy OR power) AND inference AND (idle OR "power mode" OR DVFS OR sleep)',
}

def recon(inv):
    if not inv: return ""
    pos = {}
    for w, idx in inv.items():
        for i in idx: pos[i] = w
    return " ".join(pos[i] for i in sorted(pos))

summary = {}
for key, q in Q.items():
    flt = f"title_and_abstract.search:{q},from_publication_date:{FROM},to_publication_date:{TO},language:en"
    params = {"filter": flt, "per-page": "50", "sort": "relevance_score:desc",
              "select": "id,doi,title,publication_year,type,primary_location,cited_by_count,abstract_inverted_index,open_access,locations"}
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "lit-search-script"}), timeout=60) as r:
                d = json.load(r); break
        except Exception as e:
            print(key, "retry", e); time.sleep(3)
    else:
        summary[key] = {"query": q, "error": True}; continue
    hits = []
    for w in d["results"]:
        src = ((w.get("primary_location") or {}).get("source") or {})
        venues = sorted({((l.get("source") or {}).get("display_name") or "") for l in (w.get("locations") or [])} - {""})
        hits.append({"title": w["title"], "year": w["publication_year"], "type": w["type"],
                     "venue": src.get("display_name"), "all_venues": venues, "doi": w.get("doi"),
                     "cited": w["cited_by_count"], "oa_url": (w.get("open_access") or {}).get("oa_url"),
                     "abstract": recon(w.get("abstract_inverted_index"))[:1500], "id": w["id"]})
    summary[key] = {"query": q, "filter": flt, "total": d["meta"]["count"], "screened": len(hits)}
    json.dump(hits, open(f"{OUT}/{key}.json", "w"), indent=1)
    time.sleep(1)
json.dump(summary, open(f"{OUT}/summary2.json", "w"), indent=1)
for k, v in summary.items(): print(k, v.get("total"), v.get("screened"))
