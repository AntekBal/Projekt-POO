import os
import argparse
from datetime import datetime
import requests

DEFAULT_LAT = float(os.getenv("LATITUDE", "52.2297"))
DEFAULT_LON = float(os.getenv("LONGITUDE", "21.0122"))
DEFAULT_BACKEND = os.getenv("BACKEND_URL", "http://localhost:8000")


def fetch_air_quality(lat: float, lon: float):
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "pm2_5,pm10,temperature_2m,pressure_msl,relativehumidity_2m",
        "timezone": "auto",
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


def pick_nearest(data, target_ts: datetime | None):
    times = [datetime.fromisoformat(t) for t in data["hourly"]["time"]]
    if target_ts is None:
        target_ts = datetime.utcnow()
    nearest_idx = min(range(len(times)), key=lambda i: abs((times[i] - target_ts).total_seconds()))
    return {
        "timestamp": times[nearest_idx].isoformat(),
        "temperature_c": data["hourly"].get("temperature_2m", [None])[nearest_idx],
        "pressure_hpa": data["hourly"].get("pressure_msl", [None])[nearest_idx],
        "humidity_percent": data["hourly"].get("relativehumidity_2m", [None])[nearest_idx],
        "pm2_5": data["hourly"].get("pm2_5", [None])[nearest_idx],
        "pm10": data["hourly"].get("pm10", [None])[nearest_idx],
    }


def send_to_backend(payload: dict, backend_url: str):
    url = backend_url.rstrip("/") + "/readings"
    resp = requests.post(url, json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()


def build_payload(lat, lon, reading):
    return {
        "timestamp": reading["timestamp"],
        "latitude": lat,
        "longitude": lon,
        "weather": {
            "temperature_c": reading["temperature_c"],
            "pressure_hpa": reading["pressure_hpa"],
            "humidity_percent": reading["humidity_percent"],
        },
        "air_quality": {"pm2_5": reading["pm2_5"], "pm10": reading["pm10"]},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lat", type=float, default=DEFAULT_LAT)
    parser.add_argument("--lon", type=float, default=DEFAULT_LON)
    parser.add_argument("--timestamp", type=str, default=None, help="ISO timestamp to select nearest hour")
    parser.add_argument("--backend", type=str, default=DEFAULT_BACKEND)
    args = parser.parse_args()

    raw = fetch_air_quality(args.lat, args.lon)
    target = datetime.fromisoformat(args.timestamp) if args.timestamp else None
    reading = pick_nearest(raw, target)
    payload = build_payload(args.lat, args.lon, reading)
    print("Posting payload:\n", payload)
    resp = send_to_backend(payload, args.backend)
    print("Backend response:", resp)


if __name__ == "__main__":
    main()
