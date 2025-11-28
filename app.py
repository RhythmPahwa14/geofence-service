from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

ZONES = [
    {
        "id": "zone1",
        "polygon": [
            (28.7000, 77.1000),
            (28.7000, 77.2000),
            (28.8000, 77.2000),
            (28.8000, 77.1000),
        ],
    },
    {
        "id": "zone2",
        "polygon": [
            (28.6000, 77.0000),
            (28.6000, 77.0500),
            (28.6500, 77.0500),
            (28.6500, 77.0000),
        ],
    },
]

vehicle_state = {}
events_log = []


def parse_timestamp(ts_str):
    if ts_str is None:
        return None
    ts_str = ts_str.strip()
    if ts_str.endswith("Z"):
        ts_str = ts_str[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(ts_str)
    except Exception:
        return None


def point_in_polygon(lat, lon, polygon):
    inside = False
    n = len(polygon)
    j = n - 1
    for i in range(n):
        yi, xi = polygon[i]
        yj, xj = polygon[j]
        intersects = ((yi > lat) != (yj > lat)) and \
                     (lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-9) + xi)
        if intersects:
            inside = not inside
        j = i
    return inside


def zones_for_point(lat, lon):
    result = set()
    for z in ZONES:
        if point_in_polygon(lat, lon, z["polygon"]):
            result.add(z["id"])
    return result


@app.route("/events/location", methods=["POST"])
def ingest_location():
    data = request.get_json(force=True, silent=True)
    if data is None:
        return jsonify({"error": "Invalid JSON"}), 400

    vehicle_id = data.get("vehicleId")
    lat = data.get("lat")
    lon = data.get("lon")
    ts_str = data.get("timestamp")

    if not vehicle_id or not isinstance(vehicle_id, str):
        return jsonify({"error": "vehicleId is required"}), 400

    try:
        lat = float(lat)
        lon = float(lon)
    except (TypeError, ValueError):
        return jsonify({"error": "lat and lon must be numbers"}), 400

    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return jsonify({"error": "lat or lon out of range"}), 400

    ts = parse_timestamp(ts_str)
    if ts is None:
        return jsonify({"error": "timestamp must be ISO 8601"}), 400

    prev = vehicle_state.get(vehicle_id)
    if prev:
        last_ts = prev["lastLocation"]["timestamp"]
        if ts <= last_ts:
            return jsonify({
                "status": "ignored_out_of_order",
                "vehicleId": vehicle_id
            }), 200

    new_zones = zones_for_point(lat, lon)
    old_zones = prev["zones"] if prev else set()

    entered = new_zones - old_zones
    exited = old_zones - new_zones

    for z in entered:
        events_log.append({
            "vehicleId": vehicle_id,
            "type": "ENTER",
            "zoneId": z,
            "timestamp": ts.isoformat()
        })

    for z in exited:
        events_log.append({
            "vehicleId": vehicle_id,
            "type": "EXIT",
            "zoneId": z,
            "timestamp": ts.isoformat()
        })

    vehicle_state[vehicle_id] = {
        "lastLocation": {
            "lat": lat,
            "lon": lon,
            "timestamp": ts
        },
        "zones": new_zones
    }

    return jsonify({
        "status": "ok",
        "vehicleId": vehicle_id,
        "currentZones": sorted(new_zones),
        "enteredZones": sorted(entered),
        "exitedZones": sorted(exited)
    }), 200


@app.route("/vehicles/<vehicle_id>/status", methods=["GET"])
def get_status(vehicle_id):
    state = vehicle_state.get(vehicle_id)
    if not state:
        return jsonify({"error": "Vehicle not found"}), 404

    last = state["lastLocation"]
    return jsonify({
        "vehicleId": vehicle_id,
        "lastLocation": {
            "lat": last["lat"],
            "lon": last["lon"],
            "timestamp": last["timestamp"].isoformat()
        },
        "currentZones": sorted(state["zones"])
    }), 200


@app.route("/vehicles/<vehicle_id>/events", methods=["GET"])
def get_events(vehicle_id):
    result = [e for e in events_log if e["vehicleId"] == vehicle_id]
    return jsonify(result), 200


if __name__ == "__main__":
    app.run(debug=True)
