from __future__ import annotations

from typing import List, Tuple, Dict


def clothing_recommendations_ph(
    temp: float,
    precip: str,
    wind: float,
    hum: int,
    tod: str,
    age: int,
    gender: str,
) -> Tuple[List[Dict[str, str]], str, List[str]]:
    """Generate a list of individual clothing items suitable for PH climate.
    Returns (items, health_level, addons).
    items: list of { name: str, category: str }
    """
    items: List[Dict[str, str]] = []

    # health/addons logic mirrors outfit logic
    candidates = []
    if precip == "heavy":
        candidates += ["raincoat", "waterproof bag cover", "umbrella"]
    elif precip == "light":
        candidates += ["umbrella", "lightweight rain poncho"]
    if temp >= 30 or (hum >= 65 and temp >= 32):
        candidates += ["sunscreen", "hat or cap", "sunglasses"]
    if temp >= 35 and hum >= 70:
        candidates += ["electrolyte powder", "cooling towel"]
    candidates += ["refillable water bottle", "powerbank"]

    seen = set()
    addons: List[str] = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            addons.append(c)
        if len(addons) >= 3:
            break

    if temp >= 35 and hum >= 70:
        health = "high"
    elif temp >= 32 and hum >= 60:
        health = "medium"
    elif temp <= 18:
        health = "medium"
    else:
        health = "low"

    def add(name: str, category: str):
        items.append({"name": name, "category": category})

    # Core clothing suggestions by temperature and gender
    if gender == "Male":
        if temp <= 20:
            add("knit beanie", "headwear")
            add("wool coat", "outerwear")
            add("turtleneck sweater", "top")
            add("dark jeans", "bottom")
            add("warm socks", "socks")
            add("Chelsea boots", "shoes")
            add("scarf", "accessory")
        elif temp <= 28:
            add("linen blend shirt", "top")
            add("light jacket (bomber/blazer)", "outerwear")
            add("chinos", "bottom")
            add("loafers", "shoes")
            add("no-show socks", "socks")
            add("baseball cap", "headwear")
        else:
            add("linen short-sleeve shirt", "top")
            add("tailored shorts", "bottom")
            add("espadrilles or sandals", "shoes")
            add("straw hat", "headwear")
            add("breathable cotton tee", "top")
    else:
        if temp <= 20:
            add("wool beret", "headwear")
            add("tailored coat", "outerwear")
            add("cashmere knit", "top")
            add("high-waist jeans or wide-leg trousers", "bottom")
            add("warm tights", "socks")
            add("ankle boots", "shoes")
            add("scarf", "accessory")
        elif temp <= 28:
            add("wrap blouse or puff-sleeve top", "top")
            add("cropped blazer (light)", "outerwear")
            add("midi skirt or culottes", "bottom")
            add("ballet flats or loafers", "shoes")
            add("hairband or cap", "headwear")
        else:
            add("linen sundress or sleeveless blouse", "top")
            add("flowy maxi skirt or tailored shorts", "bottom")
            add("flat sandals", "shoes")
            add("straw hat or visor", "headwear")

    # Rain-aware additions
    if precip == "light":
        add("compact umbrella", "rain gear")
    elif precip == "heavy":
        add("waterproof raincoat", "rain gear")

    # De-duplicate while keeping order by name+category
    seen_pair = set()
    unique_items: List[Dict[str, str]] = []
    for it in items:
        key = (it["name"].lower(), it["category"].lower())
        if key not in seen_pair:
            seen_pair.add(key)
            unique_items.append(it)

    return unique_items, health, addons
