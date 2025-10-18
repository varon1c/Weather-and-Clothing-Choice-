from __future__ import annotations

import os
from datetime import datetime
from typing import Optional, Dict, Any

import requests
from app.config import OPENWEATHER_API_KEY as CONFIG_OPENWEATHER_API_KEY


DEFAULT_COUNTRY = "PH"


def get_api_key() -> Optional[str]:
    # Prefer key from config; fallback to environment for compatibility.
    if CONFIG_OPENWEATHER_API_KEY:
        return CONFIG_OPENWEATHER_API_KEY
    return os.environ.get("OPENWEATHER_API_KEY")


def _infer_tod(now: Optional[datetime] = None) -> str:
    now = now or datetime.now()
    hour = now.hour
    if hour < 12:
        return "morning"
    if hour < 18:
        return "afternoon"
    return "evening"


def fetch_current_weather(city: str, province: Optional[str] = None, api_key: Optional[str] = None, country: str = DEFAULT_COUNTRY) -> Dict[str, Any]:
    api_key = api_key or get_api_key()
    if not api_key:
        return {"error": "Missing OpenWeatherMap API key. Set OPENWEATHER_API_KEY."}

    queries = []
    if province:
        queries.append(f"{city},{province},{country}")
    queries.append(f"{city},{country}")

    data = None
    last_err: Optional[Exception] = None
    for q in queries:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={q}&appid={api_key}&units=metric"
        try:
            r = requests.get(url, timeout=8)
            r.raise_for_status()
            data = r.json()
            break
        except requests.RequestException as e:
            last_err = e
            continue
    if data is None:
        return {"error": f"Weather fetch failed: {last_err}"}
    temp = float(data["main"]["temp"])  # type: ignore[index]
    humidity = int(data["main"]["humidity"])  # type: ignore[index]
    wind_kmh = float(data["wind"]["speed"]) * 3.6  # m/s -> km/h
    precip = "none"
    if "rain" in data and data["rain"].get("1h", 0) > 0:
        precip = "light" if data["rain"]["1h"] < 5 else "heavy"

    # UV index would require One Call API; keep placeholder but allow override via env
    uv = int(os.environ.get("FAKE_UV_INDEX", "8"))
    return {
        "temp": temp,
        "humidity": humidity,
        "wind": wind_kmh,
        "precip": precip,
        "tod": _infer_tod(),
        "uv": uv,
    }


def fetch_next_6h_insights(city: str, province: Optional[str] = None, api_key: Optional[str] = None, country: str = DEFAULT_COUNTRY):
    api_key = api_key or get_api_key()
    if not api_key:
        return None
    queries = []
    if province:
        queries.append(f"{city},{province},{country}")
    queries.append(f"{city},{country}")
    data = None
    for q in queries:
        url = f"https://api.openweathermap.org/data/2.5/forecast?q={q}&appid={api_key}&units=metric"
        try:
            r = requests.get(url, timeout=8)
            r.raise_for_status()
            data = r.json()
            break
        except requests.RequestException:
            continue
    if data is None:
        return None
    items = data.get("list", [])[:2]
    insights = []
    for f in items:
        try:
            time_str = datetime.fromtimestamp(f["dt"]).strftime("%I:%M %p")
            temp = f["main"]["temp"]
            hum = f["main"]["humidity"]
            wind = f["wind"]["speed"] * 3.6
            rain = "none"
            if "rain" in f and f["rain"].get("3h", 0) > 0:
                rain = "light" if f["rain"]["3h"] < 5 else "heavy"
            desc = f["weather"][0]["description"].capitalize()
            insights.append(f"At {time_str}: {desc}, {temp}°C, {hum}% humidity, wind {wind:.1f} km/h, rain: {rain}")
        except Exception:
            continue
    return insights
