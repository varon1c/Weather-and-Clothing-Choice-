from typing import Dict, Any


def outfit_to_caption(outfit: Dict[str, Any]) -> str:
    parts = []
    head = outfit.get("head")
    top = outfit.get("top")
    bottom = outfit.get("bottom")
    socks = outfit.get("socks")
    shoes = outfit.get("shoes")
    if head and head != "none":
        parts.append(head)
    if top:
        parts.append(top)
    if bottom and bottom != "—":
        parts.append(bottom)
    if socks:
        parts.append(socks)
    if shoes:
        parts.append(shoes)
    return ", ".join(parts)
