"""
SafeRoute Nagpur — Flask Backend
=================================
Serves the frontend (static/index.html, app.js, style.css) and exposes a
small API on top of the trained model's output (data/area_risk_scores.json,
produced by model.ipynb).

Run:
    pip install flask --break-system-packages   # if not already installed
    python app.py

Then open http://localhost:5000 in a browser.
"""

import json
import math
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request, send_from_directory

# ------------------------------------------------------------------
# App setup
# ------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DATA_DIR = os.path.join(BASE_DIR, "data")
AREA_DATA_PATH = os.path.join(DATA_DIR, "area_risk_scores.json")
SOS_LOG_PATH = os.path.join(DATA_DIR, "sos_log.json")

app = Flask(__name__, static_folder=STATIC_DIR, static_url_path="")


def load_area_data():
    """Load the trained model's area risk output from disk."""
    with open(AREA_DATA_PATH, "r") as f:
        return json.load(f)


def haversine_km(lat1, lng1, lat2, lng2):
    """Great-circle distance between two lat/lng points, in kilometers."""
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def load_sos_log():
    if not os.path.exists(SOS_LOG_PATH):
        return []
    with open(SOS_LOG_PATH, "r") as f:
        return json.load(f)


def save_sos_log(entries):
    with open(SOS_LOG_PATH, "w") as f:
        json.dump(entries, f, indent=2)


# ------------------------------------------------------------------
# Frontend routes — serve index.html and its static assets
# ------------------------------------------------------------------
@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


# app.js, style.css, and any other files placed in /static are served
# automatically by Flask at the root URL because static_url_path="" above.


# ------------------------------------------------------------------
# API — area risk data (from the trained model)
# ------------------------------------------------------------------
@app.route("/api/areas")
def get_areas():
    """Return risk data for every Nagpur area covered by the model."""
    return jsonify(load_area_data())


@app.route("/api/areas/<area_name>")
def get_area(area_name):
    """Return risk data for a single area (case-insensitive match)."""
    areas = load_area_data()
    match = next((v for k, v in areas.items() if k.lower() == area_name.lower()), None)
    if match is None:
        return jsonify({"error": f"Area '{area_name}' not found"}), 404
    return jsonify(match)


# ------------------------------------------------------------------
# API — nearest police station(s) to a given lat/lng
# ------------------------------------------------------------------
@app.route("/api/nearest-police")
def nearest_police():
    try:
        lat = float(request.args.get("lat"))
        lng = float(request.args.get("lng"))
    except (TypeError, ValueError):
        return jsonify({"error": "Query params 'lat' and 'lng' are required and must be numeric"}), 400

    areas = load_area_data()
    stations = []
    for area_name, info in areas.items():
        ps = info["police_station"]
        dist_km = haversine_km(lat, lng, ps["lat"], ps["lng"])
        stations.append({
            "area": area_name,
            "name": ps["name"],
            "lat": ps["lat"],
            "lng": ps["lng"],
            "phone": ps["phone"],
            "distance_km": round(dist_km, 2),
        })

    stations.sort(key=lambda s: s["distance_km"])
    limit = int(request.args.get("limit", 5))
    return jsonify({"results": stations[:limit]})


# ------------------------------------------------------------------
# API — SOS logging
# ------------------------------------------------------------------
@app.route("/api/sos", methods=["POST"])
def sos():
    """
    Log an SOS trigger event (lat/lng + optional area/user info) and return
    the nearest police station plus standard emergency numbers.

    Body (JSON): { "lat": 21.14, "lng": 79.08, "area": "Sitabuldi" (optional),
                    "user_id": "..." (optional) }

    NOTE: this only logs the event to data/sos_log.json for later review.
    Actually notifying anyone (SMS/call) needs a provider like Twilio wired
    in here — that integration is intentionally left as a clear next step.
    """
    payload = request.get_json(silent=True) or {}
    lat = payload.get("lat")
    lng = payload.get("lng")

    nearest = None
    if lat is not None and lng is not None:
        areas = load_area_data()
        best_dist = float("inf")
        for area_name, info in areas.items():
            ps = info["police_station"]
            d = haversine_km(lat, lng, ps["lat"], ps["lng"])
            if d < best_dist:
                best_dist = d
                nearest = {"area": area_name, "name": ps["name"], "phone": ps["phone"],
                           "distance_km": round(d, 2)}

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "lat": lat,
        "lng": lng,
        "area": payload.get("area"),
        "user_id": payload.get("user_id"),
        "nearest_police": nearest,
    }

    log = load_sos_log()
    log.append(entry)
    save_sos_log(log)

    return jsonify({
        "status": "logged",
        "nearest_police": nearest,
        "emergency_numbers": {"police": "100", "women_helpline": "1091", "ambulance": "108"},
    })


@app.route("/api/sos/history")
def sos_history():
    """Returns all logged SOS events — useful for a future admin dashboard."""
    return jsonify(load_sos_log())


# ------------------------------------------------------------------
# API — dashboard summary stats (mirrors what the Analytics tab shows)
# ------------------------------------------------------------------
@app.route("/api/stats")
def stats():
    areas = load_area_data()
    total_crimes = sum(a["total_crimes"] for a in areas.values())
    high_risk_count = sum(1 for a in areas.values() if a["risk_level"] == "High")
    avg_night_ratio = sum(a["night_crime_ratio"] for a in areas.values()) / len(areas)
    safest_area = max(areas.items(), key=lambda kv: kv[1]["safety_score"])[0]

    return jsonify({
        "total_records": total_crimes,
        "high_risk_areas": high_risk_count,
        "avg_night_crime_pct": round(avg_night_ratio * 100, 1),
        "safest_area": safest_area,
    })


# ------------------------------------------------------------------
# Health check
# ------------------------------------------------------------------
@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "areas_loaded": len(load_area_data())})


if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    app.run(debug=True, host="0.0.0.0", port=5000)
