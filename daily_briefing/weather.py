"""
Fetches today's weather forecast from Open-Meteo (no API key required).
https://open-meteo.com/en/docs
"""

import sys
import traceback

import requests

# WMO Weather interpretation codes
# https://open-meteo.com/en/docs#weathervariables
WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Icy fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight showers",
    81: "Moderate showers",
    82: "Violent showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail",
}


def _celsius_to_fahrenheit(c: float) -> float:
    return round(c * 9 / 5 + 32, 1)


def fetch_weather(latitude: float, longitude: float, timezone: str) -> str:
    """
    Fetch today's weather forecast from Open-Meteo.

    Returns a formatted string like:
      "☀️ Weather: Clear sky. High 72°F / Low 55°F"
    On error, returns:
      "☀️ Weather: unavailable (reason)"
    """
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "temperature_2m_max,temperature_2m_min,weathercode",
            "timezone": timezone,
            "forecast_days": 1,
        }
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        daily = data.get("daily", {})
        codes = daily.get("weathercode", [None])
        highs = daily.get("temperature_2m_max", [None])
        lows = daily.get("temperature_2m_min", [None])

        code = codes[0] if codes else None
        high_c = highs[0] if highs else None
        low_c = lows[0] if lows else None

        condition = WMO_CODES.get(int(code), f"Code {code}") if code is not None else "Unknown"

        if high_c is not None and low_c is not None:
            high_f = _celsius_to_fahrenheit(high_c)
            low_f = _celsius_to_fahrenheit(low_c)
            return f"☀️ Weather: {condition}. High {high_f}°F / Low {low_f}°F"
        else:
            return f"☀️ Weather: {condition}"

    except Exception as exc:
        print(f"[weather] ERROR: {exc}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return f"☀️ Weather: unavailable ({exc})"
