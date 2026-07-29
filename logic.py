"""
logic.py — SafeRoute Nagpur core logic
========================================
Deliberately has NO dependency on Streamlit, so it can be unit-tested on its
own (see test_logic.py) independent of whether Streamlit is installed.
"""

import json
import math
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
AREA_DATA_PATH = os.path.join(DATA_DIR, "area_risk_scores.json")
SOS_LOG_PATH = os.path.join(DATA_DIR, "sos_log.json")

# Area adjacency graph (Nagpur road network approximation) — same graph
# used by the original app.js BFS router.
ADJACENCY = {
    "Dharampeth":   ["Pratap Nagar", "Sadar", "Sitabuldi", "Kotwali"],
    "Pratap Nagar": ["Dharampeth", "Sadar", "Ajni"],
    "Sadar":        ["Dharampeth", "Pratap Nagar", "Sitabuldi", "Kotwali", "Ajni"],
    "Sitabuldi":    ["Dharampeth", "Sadar", "Kotwali", "Ganeshpeth"],
    "Kotwali":      ["Dharampeth", "Sadar", "Sitabuldi", "Ganeshpeth", "Lakadganj", "Nandanvan"],
    "Ganeshpeth":   ["Sitabuldi", "Kotwali", "Lakadganj", "Jaripatka"],
    "Lakadganj":    ["Kotwali", "Ganeshpeth", "Jaripatka", "Nandanvan"],
    "Jaripatka":    ["Ganeshpeth", "Lakadganj", "Nandanvan"],
    "Nandanvan":    ["Kotwali", "Lakadganj", "Jaripatka", "Ajni"],
    "Ajni":         ["Pratap Nagar", "Sadar", "Nandanvan"],
}

# Static reference data for the analytics charts (mirrors app.js's CRIME_DATA / TIME_DATA)
CRIME_DATA = {
    "Eve Teasing": 218, "Molestation": 211,
    "Sexual Harassment": 208, "Stalking": 207,
    "Domestic Violence": 206, "Assault": 195,
    "Kidnapping": 189,
}
TIME_DATA = {"Morning": 348, "Afternoon": 372, "Evening": 356, "Night": 358}


def load_area_data(path=AREA_DATA_PATH):
    """Load the trained model's area risk output from disk."""
    with open(path, "r") as f:
        return json.load(f)


def haversine_km(lat1, lng1, lat2, lng2):
    """Great-circle distance between two lat/lng points, in kilometers."""
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def find_all_paths(src, dst, max_depth=5, adjacency=ADJACENCY):
    """
    Enumerate simple (no-repeat-node) paths from src to dst in the area
    adjacency graph, up to max_depth hops. Small graph (10 nodes), so a
    plain DFS is more than fast enough.
    """
    if src not in adjacency or dst not in adjacency:
        return []

    paths = []

    def dfs(node, path, visited):
        if len(path) - 1 > max_depth:
            return
        if node == dst:
            paths.append(list(path))
            return
        for neighbor in adjacency.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                path.append(neighbor)
                dfs(neighbor, path, visited)
                path.pop()
                visited.discard(neighbor)

    dfs(src, [src], {src})
    return paths


def score_path(path, area_data):
    """Average the model's safety_score (0-100) across every area on the path."""
    scores = [area_data[a]["safety_score"] for a in path if a in area_data]
    return round(sum(scores) / len(scores), 2) if scores else 0.0


def find_routes(src, dst, area_data, max_depth=5, top_n=3):
    """
    Returns up to top_n candidate routes between src and dst, each as:
        { "path": [...area names...], "hops": int, "safety_score": float }
    sorted safest-first. Always includes the shortest-hop path for
    comparison even if it isn't the safest, so the "fast vs safe" tradeoff
    your paper argues for is visible in the results.
    """
    if src == dst:
        return []

    all_paths = find_all_paths(src, dst, max_depth=max_depth)
    if not all_paths:
        return []

    scored = [
        {"path": p, "hops": len(p) - 1, "safety_score": score_path(p, area_data)}
        for p in all_paths
    ]

    # Safest-first ranking
    scored.sort(key=lambda r: -r["safety_score"])
    top = scored[:top_n]

    # Make sure the shortest-hop route is represented too, for contrast
    shortest = min(scored, key=lambda r: r["hops"])
    if shortest["path"] not in [r["path"] for r in top]:
        top.append(shortest)

    return top


def risk_level_for_score(score):
    if score >= 55:
        return "Low"
    if score >= 40:
        return "Medium"
    return "High"


def load_sos_log(path=SOS_LOG_PATH):
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return json.load(f)


def append_sos_log(entry, path=SOS_LOG_PATH):
    log = load_sos_log(path)
    log.append(entry)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(log, f, indent=2)
    return log


def nearest_police(lat, lng, area_data, limit=5):
    stations = []
    for area_name, info in area_data.items():
        ps = info["police_station"]
        dist_km = haversine_km(lat, lng, ps["lat"], ps["lng"])
        stations.append({
            "area": area_name, "name": ps["name"], "phone": ps["phone"],
            "lat": ps["lat"], "lng": ps["lng"], "distance_km": round(dist_km, 2),
        })
    stations.sort(key=lambda s: s["distance_km"])
    return stations[:limit]


def dashboard_stats(area_data):
    total_crimes = sum(a["total_crimes"] for a in area_data.values())
    high_risk_count = sum(1 for a in area_data.values() if a["risk_level"] == "High")
    avg_night_ratio = sum(a["night_crime_ratio"] for a in area_data.values()) / len(area_data)
    safest_area = max(area_data.items(), key=lambda kv: kv[1]["safety_score"])[0]
    return {
        "total_records": total_crimes,
        "high_risk_areas": high_risk_count,
        "avg_night_crime_pct": round(avg_night_ratio * 100, 1),
        "safest_area": safest_area,
    }
