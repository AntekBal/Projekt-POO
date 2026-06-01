from fastapi.testclient import TestClient
from backend.main import app
from client.client import fetch_air_quality, pick_nearest, build_payload
from datetime import datetime


def run():
    client = TestClient(app)
    lat, lon = 52.2297, 21.0122
    raw = fetch_air_quality(lat, lon)
    reading = pick_nearest(raw, None)
    payload = build_payload(lat, lon, reading)
    # ensure required weather numeric fields are present for model validation
    if payload["weather"]["temperature_c"] is None:
        payload["weather"]["temperature_c"] = 20.0
    if payload["weather"]["pressure_hpa"] is None:
        payload["weather"]["pressure_hpa"] = 1013.25
    if payload["weather"]["humidity_percent"] is None:
        payload["weather"]["humidity_percent"] = 50.0

    print("Posting payload:")
    print(payload)
    resp = client.post("/readings", json=payload)
    print("POST status:", resp.status_code)
    print("POST response:", resp.json())

    # query nearest
    ts = payload["timestamp"]
    resp2 = client.get("/readings/nearest", params={"timestamp": ts})
    print("GET nearest status:", resp2.status_code)
    print("GET nearest response:", resp2.json())


if __name__ == "__main__":
    run()
