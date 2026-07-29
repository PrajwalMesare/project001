"""
Standalone test for logic.py — run directly with plain Python, no Streamlit
needed. Exercises every function against the real uploaded dataset.
"""
import sys
import logic

failures = []

def check(label, condition):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {label}")
    if not condition:
        failures.append(label)


# ---- load_area_data ----
areas = logic.load_area_data()
check("load_area_data returns 10 areas", len(areas) == 10)
check("all adjacency keys exist in area data", all(a in areas for a in logic.ADJACENCY))
check("all area data keys exist in adjacency graph", all(a in logic.ADJACENCY for a in areas))

# ---- adjacency graph symmetry (if A lists B as neighbor, B should list A) ----
asymmetric = []
for a, neighbors in logic.ADJACENCY.items():
    for n in neighbors:
        if a not in logic.ADJACENCY.get(n, []):
            asymmetric.append((a, n))
check("adjacency graph is symmetric", len(asymmetric) == 0)
if asymmetric:
    print("   asymmetric pairs:", asymmetric)

# ---- haversine_km ----
d_self = logic.haversine_km(21.145, 79.09, 21.145, 79.09)
check("haversine of a point to itself is 0", abs(d_self) < 1e-9)
d_known = logic.haversine_km(21.145, 79.09, 21.149, 79.087)  # Sitabuldi -> Kotwali-ish, should be small
check("haversine gives a small plausible distance within Nagpur (<2km)", 0 < d_known < 2)

# ---- find_all_paths / find_routes for every area pair ----
all_names = list(areas.keys())
no_route_pairs = []
for src in all_names:
    for dst in all_names:
        if src == dst:
            continue
        routes = logic.find_routes(src, dst, areas)
        if not routes:
            no_route_pairs.append((src, dst))
check("every area pair has at least one route", len(no_route_pairs) == 0)
if no_route_pairs:
    print("   no-route pairs:", no_route_pairs)

# ---- specific example: Pratap Nagar (High risk) -> Kotwali (Low risk) ----
routes = logic.find_routes("Pratap Nagar", "Kotwali", areas)
check("Pratap Nagar -> Kotwali returns routes", len(routes) > 0)
check("routes are sorted safest-first among top_n", routes[0]["safety_score"] >= routes[min(1, len(routes)-1)]["safety_score"] if len(routes) > 1 else True)
for r in routes:
    check(f"  route path is valid: {' -> '.join(r['path'])} (score {r['safety_score']}, hops {r['hops']})",
          r["path"][0] == "Pratap Nagar" and r["path"][-1] == "Kotwali")

# ---- score_path matches manual average ----
sample_path = ["Kotwali", "Sitabuldi"]
manual_avg = round((areas["Kotwali"]["safety_score"] + areas["Sitabuldi"]["safety_score"]) / 2, 2)
check("score_path matches manual average", logic.score_path(sample_path, areas) == manual_avg)

# ---- nearest_police ----
np_results = logic.nearest_police(21.145, 79.09, areas, limit=3)
check("nearest_police returns 3 results", len(np_results) == 3)
check("nearest_police results sorted by distance ascending",
      all(np_results[i]["distance_km"] <= np_results[i+1]["distance_km"] for i in range(len(np_results)-1)))

# ---- dashboard_stats ----
stats = logic.dashboard_stats(areas)
check("dashboard_stats total_records is a positive int", stats["total_records"] > 0)
check("dashboard_stats safest_area is a valid area name", stats["safest_area"] in areas)
print("   stats:", stats)

# ---- sos log round-trip (uses a temp path so it doesn't touch real data) ----
import tempfile, os
tmp_dir = tempfile.mkdtemp()
tmp_log_path = os.path.join(tmp_dir, "sos_log.json")
entry = {"timestamp": "2026-07-28T00:00:00", "lat": 21.145, "lng": 79.09}
logic.append_sos_log(entry, path=tmp_log_path)
loaded = logic.load_sos_log(tmp_log_path)
check("sos log round-trip works", len(loaded) == 1 and loaded[0]["lat"] == 21.145)

# ---- self-route guard ----
check("find_routes(src, src) returns empty list", logic.find_routes("Kotwali", "Kotwali", areas) == [])

print()
if failures:
    print(f"{len(failures)} CHECK(S) FAILED:")
    for f in failures:
        print("  -", f)
    sys.exit(1)
else:
    print("ALL CHECKS PASSED")
