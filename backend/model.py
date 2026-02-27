"""
CarbonShiftAI — Data & Prediction Layer
Fetches carbon intensity data from ElectricityMaps API,
generates 24-hour forecasts via linear regression, and
identifies optimal low-carbon time windows.
"""

import pathlib
import os
import math
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import requests
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
_PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
load_dotenv(_PROJECT_ROOT / ".env")

# Support both st.secrets (Streamlit Cloud) and .env (local dev)
def _get_api_key():
    # Try Streamlit secrets first
    try:
        import streamlit as st
        return st.secrets.get("ELECTRICITY_API_KEY", os.getenv("ELECTRICITY_API_KEY"))
    except Exception:
        return os.getenv("ELECTRICITY_API_KEY")

API_KEY = _get_api_key()
BASE_URL = "https://api.electricitymaps.com/v3"

# Regions available for multi-region comparison
SUPPORTED_ZONES = {
    "IN": "India",
    "DE": "Germany",
    "FR": "France",
    "US-CAL-CISO": "California (US)",
    "US-NY-NYIS": "New York (US)",
    "GB": "Great Britain",
    "AU-NSW": "Australia (NSW)",
    "JP-TK": "Japan (Tokyo)",
    "BR-S": "Brazil (South)",
    "SE": "Sweden",
}

# ---------------------------------------------------------------------------
# Fallback / synthetic data generators
# ---------------------------------------------------------------------------

def _generate_synthetic_history(zone: str, hours: int = 24) -> list[dict]:
    """Generate realistic-looking synthetic carbon intensity history when
    the API is unavailable (e.g. free-tier key limits)."""
    now = datetime.now(timezone.utc)
    base = hash(zone) % 300 + 300          # zone-dependent baseline 300-600
    amplitude = 80 + hash(zone) % 60       # diurnal swing
    data = []
    for i in range(hours):
        t = now - timedelta(hours=hours - 1 - i)
        # Simulate diurnal pattern: lower at night, higher during day
        hour_of_day = t.hour
        intensity = base + amplitude * math.sin((hour_of_day - 6) * math.pi / 12)
        intensity = max(50, intensity + (hash((zone, i)) % 40 - 20))  # noise
        data.append({
            "datetime": t.isoformat(),
            "carbonIntensity": round(intensity, 1),
        })
    return data


def _synthetic_current(zone: str) -> float:
    """Synthetic current intensity for fallback."""
    history = _generate_synthetic_history(zone, hours=1)
    return history[0]["carbonIntensity"]

# ---------------------------------------------------------------------------
# API fetch functions
# ---------------------------------------------------------------------------

def fetch_current_carbon_intensity(zone: str = "IN") -> float:
    """Fetch the latest carbon intensity (gCO₂/kWh) for a zone."""
    try:
        url = f"{BASE_URL}/carbon-intensity/latest?zone={zone}"
        headers = {"auth-token": API_KEY}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            return resp.json().get("carbonIntensity", _synthetic_current(zone))
        return _synthetic_current(zone)
    except Exception:
        return _synthetic_current(zone)


def fetch_last_24h_data(zone: str = "IN") -> list[dict]:
    """Return list of {datetime, carbonIntensity} dicts for the last 24 h."""
    try:
        end = datetime.now(timezone.utc)
        start = end - timedelta(hours=24)
        url = (
            f"{BASE_URL}/carbon-intensity/history?"
            f"zone={zone}&start={start.isoformat()}&end={end.isoformat()}"
        )
        headers = {"auth-token": API_KEY}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            history = data.get("history", [])
            if history:
                return [
                    {"datetime": e["datetime"], "carbonIntensity": e["carbonIntensity"]}
                    for e in history
                ]
        # Fallback to synthetic data
        return _generate_synthetic_history(zone)
    except Exception:
        return _generate_synthetic_history(zone)


def fetch_multi_region_data(zones: list[str], energy: float = 0) -> list[dict]:
    """Fetch current carbon intensity for multiple zones in parallel."""
    results = []

    def _fetch(z):
        intensity = fetch_current_carbon_intensity(z)
        emission = (energy * intensity) / 1000 if energy else 0
        return {
            "zone": z,
            "zone_name": SUPPORTED_ZONES.get(z, z),
            "carbon_intensity": round(intensity, 1),
            "emission_kg": round(emission, 2),
        }

    with ThreadPoolExecutor(max_workers=min(len(zones), 6)) as pool:
        futures = {pool.submit(_fetch, z): z for z in zones}
        for future in as_completed(futures):
            results.append(future.result())

    results.sort(key=lambda r: r["carbon_intensity"])
    return results

# ---------------------------------------------------------------------------
# Prediction
# ---------------------------------------------------------------------------

def predict_next_24h(history: list[dict]) -> list[dict]:
    """Predict the next 24 hours of carbon intensity using linear regression
    on the most recent historical data.

    Returns list of {datetime, predicted_intensity} dicts at 1-hour intervals.
    """
    if not history:
        return []

    intensities = [h["carbonIntensity"] for h in history]
    n = len(intensities)
    x = np.arange(n, dtype=float)
    y = np.array(intensities, dtype=float)

    # Fit degree-2 polynomial for slightly better trend capture
    coeffs = np.polyfit(x, y, deg=min(2, n - 1))
    poly = np.poly1d(coeffs)

    # Also compute a simple diurnal bias from the last data
    if n >= 12:
        hourly_avg = {}
        for i, h in enumerate(history):
            dt = datetime.fromisoformat(h["datetime"].replace("Z", "+00:00"))
            hr = dt.hour
            hourly_avg.setdefault(hr, []).append(h["carbonIntensity"])
        hourly_avg = {hr: sum(v) / len(v) for hr, v in hourly_avg.items()}
    else:
        hourly_avg = {}

    # Predict forward
    last_dt_str = history[-1]["datetime"]
    last_dt = datetime.fromisoformat(last_dt_str.replace("Z", "+00:00"))
    predictions = []
    for i in range(1, 25):
        future_x = n - 1 + i
        trend_val = poly(future_x)
        future_dt = last_dt + timedelta(hours=i)

        # Blend with diurnal pattern if available
        if hourly_avg and future_dt.hour in hourly_avg:
            diurnal = hourly_avg[future_dt.hour]
            predicted = 0.6 * trend_val + 0.4 * diurnal
        else:
            predicted = trend_val

        predicted = max(30, predicted)  # floor at 30 gCO₂/kWh
        predictions.append({
            "datetime": future_dt.isoformat(),
            "predicted_intensity": round(predicted, 1),
        })

    return predictions


def find_best_window(predictions: list[dict]) -> dict | None:
    """Find the hour with the lowest predicted carbon intensity."""
    if not predictions:
        return None
    best = min(predictions, key=lambda p: p["predicted_intensity"])
    return {
        "best_time": best["datetime"],
        "best_intensity": best["predicted_intensity"],
    }


def find_best_time(intensity_list: list) -> float | None:
    """Legacy helper — find min intensity from a flat list."""
    if not intensity_list:
        return None
    if isinstance(intensity_list[0], dict):
        return min(h["carbonIntensity"] for h in intensity_list)
    return min(intensity_list)