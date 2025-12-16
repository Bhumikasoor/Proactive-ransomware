from flask import Flask, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)  # allow requests from React (localhost:3000)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_PATH = os.path.join(BASE_DIR, "entropy_results.json")


def enrich_record(raw):
    """
    Take one item from entropy_results.json and add:
    - file_name
    - ml_anomaly
    - ml_score
    - final_level
    - timestamp (if missing)
    This is a MANUAL heuristic ML layer.
    """
    name = raw.get("name") or raw.get("file") or "unknown"
    entropy = raw.get("entropy", 0.0) or 0.0
    level = raw.get("level", "safe").lower()

    # ----- Simple heuristic logic -----
    # danger if:
    #   - rule says danger
    #   - OR entropy >= 7.8
    if level == "danger" or entropy >= 7.8:
        final_level = "danger"
        ml_anomaly = True
        ml_score = -1.0

    # suspicious if:
    #   - entropy in [6.7, 7.8)
    #   - OR "safe" but entropy is on higher side
    elif entropy >= 6.7:
        final_level = "suspicious"
        ml_anomaly = True
        ml_score = -0.4

    # otherwise safe
    else:
        final_level = "safe" if level not in ("danger", "suspicious") else level
        ml_anomaly = False
        ml_score = 0.2

    # build enriched record
    enriched = dict(raw)  # copy original keys (name, size, entropy, level, quarantined, ...)
    enriched["file_name"] = name
    enriched["ml_anomaly"] = ml_anomaly
    enriched["ml_score"] = ml_score
    enriched["final_level"] = final_level

    # add timestamp if not present
    if "timestamp" not in enriched or not enriched["timestamp"]:
        enriched["timestamp"] = datetime.now().isoformat(timespec="seconds")

    return enriched


@app.route("/api/threats", methods=["GET"])
def get_threats():
    """
    Return the latest entropy/AI results.

    We read entropy_results.json (old format),
    then manually add ML / final_level fields so the React dashboard
    can display AI anomalies and suspicious counts.
    """
    if not os.path.exists(RESULTS_PATH):
        return jsonify([])

    try:
        with open(RESULTS_PATH, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
    except Exception as e:
        print(f"[API] Error reading JSON: {e}")
        return jsonify([])

    # Ensure it's a list
    if not isinstance(raw_data, list):
        raw_data = []

    enriched_data = [enrich_record(item) for item in raw_data]

    return jsonify(enriched_data)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
