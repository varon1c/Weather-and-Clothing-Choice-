from __future__ import annotations

from io import BytesIO
import json

import streamlit as st
from PIL import Image
from app.config import (
    OPENWEATHER_API_KEY,
    GOOGLE_CSE_API_KEY,
    GOOGLE_CSE_CX,
)

from app.logic.reminders import generate_reminders
from app.logic.utils import format_item
from app.logic.clothing import clothing_recommendations_ph
from app.services.weather import fetch_current_weather, fetch_next_6h_insights
from app.imagery.placeholder import CardImageGenerator
from app.imagery.web_search import WebImageGenerator


def run():
    st.set_page_config(page_title="PH Weather Clothing App", layout="centered")
    st.title("🇵🇭 Philippines Weather Clothing Guide")

    try:
        with open("province_cities.json", "r", encoding="utf-8") as f:
            provinces_map = json.load(f)
    except Exception as e:
        st.error(f"Failed to load province_cities.json: {e}")
        return

    with st.sidebar:
        st.header("Inputs")
        all_provs = sorted(provinces_map.keys())
        province = st.selectbox("Province (PH)", all_provs, index=0)
        city_list = sorted(provinces_map.get(province, []))
        city = st.selectbox("City/Municipality", city_list, index=0)
        age = st.number_input("Age", min_value=1, max_value=120, value=25)
        gender = st.selectbox("Gender", options=["Male", "Female"])

    if st.button("Get Clothing Recommendation"):
        with st.spinner("Fetching weather..."):
            # Prefer key from config; weather service still falls back to env if empty
            res = fetch_current_weather(city.strip(), province.strip(), api_key=OPENWEATHER_API_KEY or None)

        if isinstance(res, dict) and res.get("error"):
            st.error(res["error"])
            st.info("Set the OpenWeather API key in app/config.py (OPENWEATHER_API_KEY).")
            return

        temp = res["temp"]
        precip = res["precip"]
        wind = res["wind"]
        hum = res["humidity"]
        tod = res["tod"]
        uv = res.get("uv", 0)

        items, health, addons = clothing_recommendations_ph(temp, precip, wind, hum, tod, age, gender)
        reminders = generate_reminders(temp, precip, wind, hum, uv, age, health)
        forecast_insights = fetch_next_6h_insights(city.strip(), province.strip())

        def _desc_temp(t: float) -> str:
            if t < 20:
                return "cool"
            if t < 27:
                return "comfortable"
            if t < 32:
                return "warm"
            return "hot"

        def _desc_hum(h: int) -> str:
            if h < 40:
                return "dry"
            if h > 70:
                return "humid"
            return "moderate humidity"

        def _desc_wind(w: float) -> str:
            if w < 10:
                return "calm winds"
            if w < 20:
                return "a light breeze"
            return "windy conditions"

        def _desc_precip(p: str) -> str:
            if p == "heavy":
                return "heavy rain"
            if p == "light":
                return "light rain"
            return "no rain"

        st.markdown(f"### 🌤 Weather in {city}, {province}")
        st.write(f"It feels {_desc_temp(temp)} this {tod} with {_desc_wind(wind)} and {_desc_precip(precip)}.")
        st.write(f"Air feels {_desc_hum(hum)}.")

        generator = WebImageGenerator(
            google_api_key=GOOGLE_CSE_API_KEY or None,
            google_cx=GOOGLE_CSE_CX or None,
        )
        cols = st.columns(3)
        st.markdown("### 👕 Clothing Items")

        def show_image(img_obj, *, caption: str = ""):
            try:
                st.image(img_obj, caption=caption, use_container_width=True)
            except TypeError:
                try:
                    st.image(img_obj, caption=caption, use_column_width=True)
                except TypeError:
                    st.image(img_obj, caption=caption)

        for i, it in enumerate(items, start=1):
            with cols[(i - 1) % 3]:
                query = {"name": it["name"], "category": it["category"]}
                try:
                    img_bytes = generator.generate(query, width=384, height=256)
                    img = Image.open(BytesIO(img_bytes))
                    caption = f"Item {i} ({it['category']})"
                    show_image(img, caption=caption)
                except Exception:
                    st.info("Showing a placeholder image.")
                    card = CardImageGenerator()
                    img_bytes = card.generate({"top": it["name"]}, width=384, height=256)
                    show_image(Image.open(BytesIO(img_bytes)), caption=f"Item {i} ({it['category']})")
                st.write(f"- {format_item(it['name'])}")
                st.caption(f"Category: {it['category']}")

        st.markdown("### 🎒 Add-ons you might bring")
        if addons:
            st.info(", ".join(format_item(a) for a in addons))
        else:
            st.write("- None suggested")

        st.markdown("### ⚠ Health Risk")
        if health == "high":
            st.error("High risk — avoid prolonged outdoor activity.")
        elif health == "medium":
            st.warning("Medium risk — take precautions.")
        else:
            st.success("Low risk — safe conditions.")

        st.markdown("### 📝 Reminders")
        for r in reminders:
            st.write(f"- {r}")

        if forecast_insights:
            st.markdown("### ⏳ Next few hours — What to expect")
            for insight in forecast_insights:
                try:
                    after_colon = insight.split(":", 1)[1].strip()
                    parts = [p.strip() for p in after_colon.split(",")]
                    desc = parts[0] if parts else "Similar conditions"
                    rain_token = next((p for p in parts if p.lower().startswith("rain:")), None)
                    if rain_token:
                        rain_val = rain_token.split(":", 1)[1].strip().lower()
                        if rain_val != "none":
                            st.write(f"- Later: {desc} with possible rain")
                        else:
                            st.write(f"- Later: {desc}")
                    else:
                        st.write(f"- Later: {desc}")
                except Exception:
                    st.write("- Later: Similar conditions")
        else:
            st.write("No short-term forecast right now.")
