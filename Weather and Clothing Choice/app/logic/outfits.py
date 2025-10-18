from __future__ import annotations

from typing import List, Tuple


def full_outfit_recommendations_ph(
    temp: float,
    precip: str,
    wind: float,
    hum: int,
    tod: str,
    age: int,
    gender: str,
) -> Tuple[List[dict], str, List[str]]:
    """
    Generate outfit options tuned for gender (Male/Female).
    Female options emphasize tasteful, stylish combinations.
    Returns: (outfits_list, health_level, addons_list[1..3])
    """
    outfits: List[dict] = []

    # Build prioritized candidate addons then limit to 1-3 items
    candidates = []
    # rain-related
    if precip == "heavy":
        candidates += ["raincoat", "waterproof_bag_cover", "umbrella"]
    elif precip == "light":
        candidates += ["umbrella", "lightweight_rain_poncho"]
    # heat / sun
    if temp >= 30 or (hum >= 65 and temp >= 32):
        candidates += ["sunscreen", "hat_or_cap", "sunglasses"]
    # high humidity / heat risk
    if temp >= 35 and hum >= 70:
        candidates += ["electrolyte_powder", "cooling_towel"]
    # general useful items
    candidates += ["refillable_water_bottle", "powerbank"]

    # preserve order and unique, then limit to max 3
    seen = set()
    addons = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            addons.append(c)
        if len(addons) >= 3:
            break

    # Health risk determination
    if temp >= 35 and hum >= 70:
        health = "high"
    elif temp >= 32 and hum >= 60:
        health = "medium"
    elif temp <= 18:
        health = "medium"
    else:
        health = "low"

    # Rain indicator to modify shoes/etc.
    rain_item = None
    if precip == "light":
        rain_item = "umbrella"
    elif precip == "heavy":
        rain_item = "raincoat"

    # Male wardrobe — more fashionable / modern
    if gender == "Male":
        if temp <= 20:
            outfits += [
                {"head": "knit beanie", "top": "fitted turtleneck + tailored wool coat", "bottom": "slim-fit dark jeans", "socks": "warm socks", "shoes": "Chelsea boots"},
                {"head": "flat cap", "top": "layered button-up + bomber jacket", "bottom": "chinos", "socks": "neutral socks", "shoes": "derby shoes"},
                {"head": "beanie", "top": "oversized knit sweater", "bottom": "corduroy trousers", "socks": "cozy socks", "shoes": "chunky sneakers"},
            ]
        elif temp <= 28:
            outfits += [
                {"head": "baseball cap", "top": "linen blend shirt (untucked)", "bottom": "slim chinos", "socks": "no-show socks", "shoes": "loafers"},
                {"head": "panama hat", "top": "short-sleeve button shirt (patterned)", "bottom": "tailored shorts", "socks": "no-show", "shoes": "minimal sneakers"},
                {"head": "none", "top": "light knit polo", "bottom": "tapered slacks", "socks": "thin socks", "shoes": "derby shoes"},
            ]
        else:
            outfits += [
                {"head": "straw hat", "top": "breathable linen shirt (half-sleeve)", "bottom": "tailored shorts", "socks": "no socks", "shoes": "espadrilles"},
                {"head": "cap", "top": "premium cotton tee + open shirt layer", "bottom": "light linen trousers", "socks": "no-show", "shoes": "rubber-soled loafers"},
                {"head": "bucket hat", "top": "relaxed-fit polo", "bottom": "culotte-style shorts", "socks": "no socks", "shoes": "slide sandals"},
            ]

    # Female wardrobe — stylish, eye-appealing, practical
    else:
        if temp <= 20:
            outfits += [
                {"head": "wool beret", "top": "silk blouse + tailored coat", "bottom": "high-waist tapered jeans", "socks": "warm tights", "shoes": "ankle boots"},
                {"head": "felt hat", "top": "cashmere knit + longline blazer", "bottom": "pleated midi skirt", "socks": "cozy tights", "shoes": "block-heel boots"},
                {"head": "beanie", "top": "layered knit + statement scarf", "bottom": "wide-leg trousers", "socks": "warm socks", "shoes": "sleek sneakers"},
            ]
        elif temp <= 28:
            outfits += [
                {"head": "wide-brim hat", "top": "wrap blouse or puff-sleeve top", "bottom": "midi skirt (pleated or A-line)", "socks": "no-show", "shoes": "ballet flats"},
                {"head": "hairband", "top": "light knit top + cropped blazer", "bottom": "high-waist culottes", "socks": "thin socks", "shoes": "loafers"},
                {"head": "cap", "top": "breathable blouse with subtle print", "bottom": "tailored jeans", "socks": "no-show", "shoes": "clean white sneakers"},
            ]
        else:
            outfits += [
                {"head": "straw fedora", "top": "linen wrap dress (midi) with belt", "bottom": "—", "socks": "no socks", "shoes": "espadrille wedges"},
                {"head": "hair scarf", "top": "sleeveless blouse (breathable)", "bottom": "flowy maxi skirt", "socks": "no socks", "shoes": "flat sandals"},
                {"head": "visor", "top": "light printed sundress", "bottom": "—", "socks": "no socks", "shoes": "minimal sandals"},
            ]

    if rain_item:
        for o in outfits:
            o["shoes"] = f"{o['shoes']} + {rain_item}"

    return outfits, health, addons
