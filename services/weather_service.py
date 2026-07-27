"""
Live weather via OpenWeatherMap (matches the tech-stack slide).
Also produces a 2-3 day-ahead severe weather early warning, per the
docx requirement: "in severe condition or disaster user will be
informed before 2-3 days based on prediction."
"""
import requests
from flask import current_app

CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

SEVERE_CONDITION_CODES = {
    "Thunderstorm": "Thunderstorm expected",
    "Tornado": "Tornado risk",
}


def get_current_weather(lat, lon):
    api_key = current_app.config.get("OPENWEATHER_API_KEY")
    if not api_key or api_key.startswith("your_"):
        return {
            "temp_c": 28.5,
            "humidity_pct": 65,
            "rain_mm": 0.0,
            "wind_kmh": 12.0,
            "condition": "Clouds",
            "condition_desc": "partly cloudy (demo mode - configure OPENWEATHER_API_KEY in .env for live data)",
        }

    try:
        resp = requests.get(CURRENT_URL, params={
            "lat": lat, "lon": lon, "appid": api_key, "units": "metric",
        }, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        return {
            "temp_c": data.get("main", {}).get("temp"),
            "humidity_pct": data.get("main", {}).get("humidity"),
            "rain_mm": data.get("rain", {}).get("1h", 0.0) if data.get("rain") else 0.0,
            "wind_kmh": round((data.get("wind", {}).get("speed") or 0) * 3.6, 1),
            "condition": (data.get("weather") or [{}])[0].get("main", "Clear"),
            "condition_desc": (data.get("weather") or [{}])[0].get("description", ""),
        }
    except Exception as e:
        current_app.logger.warning(f"[weather_service] OpenWeatherMap request failed: {e}")
        return {
            "temp_c": 28.5,
            "humidity_pct": 65,
            "rain_mm": 0.0,
            "wind_kmh": 12.0,
            "condition": "Clouds",
            "condition_desc": "partly cloudy (fallback)",
        }


def get_severe_forecast(lat, lon, lookahead_days=3):
    """
    Scans the 5-day/3-hour forecast for severe weather in the next
    `lookahead_days` so we can warn the farmer in advance.
    """
    api_key = current_app.config.get("OPENWEATHER_API_KEY")
    if not api_key or api_key.startswith("your_"):
        return False, None

    try:
        resp = requests.get(FORECAST_URL, params={
            "lat": lat, "lon": lon, "appid": api_key, "units": "metric",
        }, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        max_entries = lookahead_days * 8  # forecast is in 3-hour steps
        entries = data.get("list", [])[:max_entries]

        for entry in entries:
            main = (entry.get("weather") or [{}])[0].get("main", "")
            wind_kmh = (entry.get("wind", {}).get("speed") or 0) * 3.6
            rain_3h = entry.get("rain", {}).get("3h", 0.0) if entry.get("rain") else 0.0
            temp = entry.get("main", {}).get("temp")
            dt_txt = entry.get("dt_txt", "")

            if main in SEVERE_CONDITION_CODES:
                return True, f"{SEVERE_CONDITION_CODES[main]} around {dt_txt}"
            if wind_kmh >= 50:
                return True, f"High winds ({round(wind_kmh)} km/h) expected around {dt_txt}"
            if rain_3h >= 25:
                return True, f"Heavy rainfall ({round(rain_3h)}mm/3h) expected around {dt_txt} - flood risk"
            if temp is not None and temp >= 43:
                return True, f"Extreme heat ({round(temp)}°C) expected around {dt_txt}"
    except Exception as e:
        current_app.logger.warning(f"[weather_service] Forecast request failed: {e}")

    return False, None


def get_full_weather_snapshot(lat, lon, lookahead_days=3):
    """Combines current conditions + forward-looking severe check into one dict."""
    current = get_current_weather(lat, lon)
    is_severe, reason = get_severe_forecast(lat, lon, lookahead_days)
    current["is_severe"] = is_severe
    current["severe_reason"] = reason
    return current
