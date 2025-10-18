from __future__ import annotations

import argparse
from pprint import pprint

from app.services.weather import fetch_current_weather, fetch_next_6h_insights
from app.logic.outfits import full_outfit_recommendations_ph
from app.logic.reminders import generate_reminders


def main():
    p = argparse.ArgumentParser(description="PH Weather Clothing CLI")
    p.add_argument("city", help="City in the Philippines, e.g., Manila")
    p.add_argument("--age", type=int, default=25)
    p.add_argument("--gender", choices=["Male", "Female"], default="Male")
    p.add_argument("--api-key", dest="api_key", default=None, help="OpenWeather API key (optional if env set)")
    args = p.parse_args()

    res = fetch_current_weather(args.city, api_key=args.api_key)
    if isinstance(res, dict) and res.get("error"):
        print("Error:", res["error"])
        return 2

    temp = res["temp"]
    precip = res["precip"]
    wind = res["wind"]
    hum = res["humidity"]
    tod = res["tod"]
    uv = res.get("uv", 0)

    outfits, health, addons = full_outfit_recommendations_ph(temp, precip, wind, hum, tod, args.age, args.gender)
    reminders = generate_reminders(temp, precip, wind, hum, uv, args.age, health)
    forecast_insights = fetch_next_6h_insights(args.city, api_key=args.api_key)

    print(f"Weather in {args.city}")
    print(f"- Temperature: {temp} °C\n- Humidity: {hum}%\n- Wind: {wind:.1f} km/h\n- Precip: {precip}\n- Time of day: {tod}")

    print("\nOutfit Suggestions:")
    for i, o in enumerate(outfits, start=1):
        print(f"Option {i}: {o}")

    print("\nAdd-ons:")
    print(addons)

    print("\nHealth Risk:")
    print(health)

    print("\nReminders:")
    for r in reminders:
        print("-", r)

    if forecast_insights:
        print("\nNext 6 Hours — Quick Insights:")
        for insight in forecast_insights:
            print("-", insight)


if __name__ == "__main__":
    main()
