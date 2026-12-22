"""Run fixed OpenAlex queries; save raw hits and a screening sheet.
Usage: python -I openalex_search.py OUTDIR"""
import json, sys, time, urllib.parse, urllib.request

OUT = sys.argv[1]
FROM, TO = "2021-01-01", "2026-12-31"
Q = {
 "Q1_robot_manip_offload": '(offloading OR "edge computing" OR "cloud robotics" OR "fog robotics") AND (grasp OR grasping OR "mobile manipulator" OR "robotic arm" OR "robot arm" OR manipulation) AND robot',
 "Q2_multirobot_shared_net": '(offloading OR "edge server") AND ("multi-robot" OR "multiple robots" OR "robot fleet" OR swarm) AND (Wi-Fi OR WLAN OR "access point" OR wireless OR contention)',
 "Q3_cascade_escalation": '("model cascade" OR "cascade inference" OR "early exit" OR "confidence threshold" OR "uncertainty-aware" OR "big-little") AND offloading AND edge',
 "Q4_grasp_failure_retry": '("grasp failure" OR "failed grasp" OR regrasp OR regrasping OR "grasp retry" OR "re-grasp") AND (detection OR recovery OR prediction OR learning)',
 "Q5_grasp_confidence": '(grasp OR grasping) AND ("success prediction" OR "uncertainty estimation" OR calibration OR "failure prediction" OR "grasp quality") AND ("neural network" OR CNN OR "deep learning")',
 "Q6_robot_energy_compute": '("mobile robot" OR "mobile manipulator" OR "autonomous robot") AND (energy OR power) AND (computation OR computing OR GPU OR embedded) AND (measurement OR consumption OR profiling)',
 "Q7_accuracy_aware_multiuser": '(offloading OR "edge inference") AND accuracy AND ("multi-user" OR "multiple users" OR queueing OR "edge server") AND ("model selection" OR DNN OR "deep neural network")',
 "Q8_robot_offload_task_success": 'offloading AND robot AND ("task success" OR "success rate" OR throughput OR "pick rate")',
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
json.dump(summary, open(f"{OUT}/summary.json", "w"), indent=1)
for k, v in summary.items(): print(k, v.get("total"), v.get("screened"))
