"""
DHT Sensor Data Receiver Server
---------------------------------
Run this script on your PC. Your NodeMCU will POST data to this server.
It stores data in a JSON file which the Streamlit dashboard reads from.

Usage:
    python sensor_server.py

Then configure your NodeMCU to POST to:
    http://<YOUR_PC_LOCAL_IP>:5050/data
    e.g., http://192.168.1.10:5050/data

POST body (JSON):
    {"temperature": 28.5, "humidity": 65.2}
"""

from flask import Flask, request, jsonify
import json
import os
from datetime import datetime, timezone, timedelta

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(__file__), "sensor_data.json")
MAX_RECORDS = 200  # Keep only the latest 200 readings

IST = timezone(timedelta(hours=5, minutes=30))


def load_data():
    """Load existing sensor readings from file."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []


def save_data(records):
    """Save sensor readings back to file."""
    with open(DATA_FILE, "w") as f:
        json.dump(records, f, indent=2)


@app.route("/data", methods=["POST"])
def receive_data():
    """Endpoint for NodeMCU to POST sensor data."""
    payload = request.get_json(force=True, silent=True)
    if not payload:
        return jsonify({"error": "Invalid or missing JSON body"}), 400

    temperature = payload.get("temperature")
    humidity = payload.get("humidity")

    if temperature is None or humidity is None:
        return jsonify({"error": "Missing 'temperature' or 'humidity' fields"}), 400

    now_utc = datetime.now(timezone.utc)

    record = {
        "id": int(now_utc.timestamp() * 1000),  # Unique millisecond timestamp
        "created_at": now_utc.isoformat(),
        "temperature": float(temperature),
        "humidity": float(humidity),
    }

    records = load_data()
    records.append(record)
    # Keep only the latest MAX_RECORDS
    if len(records) > MAX_RECORDS:
        records = records[-MAX_RECORDS:]
    save_data(records)

    print(
        f"[{now_utc.strftime('%H:%M:%S')} UTC] "
        f"Received → Temp: {temperature}°C | Humidity: {humidity}%"
    )

    return jsonify({"status": "ok", "received": record}), 200


@app.route("/data", methods=["GET"])
def get_data():
    """Returns all stored sensor readings as JSON (for debugging)."""
    return jsonify(load_data()), 200


@app.route("/latest", methods=["GET"])
def get_latest():
    """Returns only the most recent sensor reading."""
    records = load_data()
    if records:
        return jsonify(records[-1]), 200
    return jsonify({"error": "No data available"}), 404


@app.route("/clear", methods=["POST"])
def clear_data():
    """Clears all stored sensor data."""
    save_data([])
    return jsonify({"status": "cleared"}), 200


@app.route("/", methods=["GET"])
def index():
    """Simple health check endpoint."""
    records = load_data()
    return jsonify({
        "status": "running",
        "total_records": len(records),
        "latest": records[-1] if records else None,
        "endpoints": {
            "POST /data": "Send sensor data (JSON: {temperature, humidity})",
            "GET /data": "Get all stored readings",
            "GET /latest": "Get most recent reading",
            "POST /clear": "Clear all stored data",
        }
    }), 200


if __name__ == "__main__":
    print("=" * 55)
    print("  DHT Sensor Data Receiver Server")
    print("=" * 55)
    print(f"  Data stored in: {DATA_FILE}")
    print(f"  Max records kept: {MAX_RECORDS}")
    print()
    print("  Share the following URL with your NodeMCU:")
    print("  → http://<YOUR_PC_LOCAL_IP>:5050/data")
    print()
    print("  To find your PC's local IP, run:")
    print("  → ipconfig   (look for IPv4 Address)")
    print("=" * 55)
    app.run(host="0.0.0.0", port=5050, debug=False)
