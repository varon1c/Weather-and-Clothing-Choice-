from __future__ import annotations

from typing import Dict, Any, Optional
from urllib.parse import urlencode

import requests

from .base import ImageGenerator
from .prompt_builder import outfit_to_caption
from app.config import GOOGLE_CSE_API_KEY as CFG_GOOGLE_KEY, GOOGLE_CSE_CX as CFG_GOOGLE_CX


class WebImageGenerator(ImageGenerator):

    def __init__(self, *, google_api_key: Optional[str] = None, google_cx: Optional[str] = None):
        self.google_api_key = google_api_key
        self.google_cx = google_cx
    pass

    def _query(self, caption: str) -> Optional[Dict[str, Any]]:
        if not _google_ready(self.google_api_key or CFG_GOOGLE_KEY, self.google_cx or CFG_GOOGLE_CX):
            return None
        return _google_first_image(caption, self.google_api_key or CFG_GOOGLE_KEY, self.google_cx or CFG_GOOGLE_CX)

    def generate(self, outfit: Dict[str, Any], width: int = 768, height: int = 512) -> bytes:
        # Build a descriptive query tuned to the input
        if "name" in outfit:
            name = outfit.get("name") or "clothing"
            category = outfit.get("category") or "clothing"
            # Favor product-only shots: isolated, no models, white bg keywords and negatives
            caption = (
                f"{name} {category} \"product photo\" \"isolated on white background\" packshot flat lay \"ghost mannequin\""
                f" -model -person -people -man -woman -boy -girl -human -face -on-body -onperson -worn"
            )
            simple_caption = f"{name} {category} product photo white background"
        else:
            base = outfit_to_caption(outfit)
            caption = (
                f"{base} \"product photo\" \"isolated on white background\" packshot flat lay \"ghost mannequin\""
                f" -model -person -people -man -woman -boy -girl -human -face -on-body -onperson -worn"
            )
            simple_caption = f"{base} product photo white background"
        info = self._query(caption)
        if not info:
            # Retry with a simpler query if the strict one yields no results
            info = self._query(simple_caption)
        if not info:
            raise RuntimeError("No web image provider configured or no results found")
        url = info.get("imageUrl")
        thumb = info.get("thumbnailUrl")
        if not url and not thumb:
            raise RuntimeError("No image URL from provider")

        # fetch image bytes with thumbnail fallback
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OutfitApp/1.0)"}
        last_exc = None
        for candidate in [url, thumb]:
            if not candidate:
                continue
            try:
                r = requests.get(candidate, headers=headers, timeout=15)
                r.raise_for_status()
                return r.content
            except Exception as e:
                last_exc = e
        raise RuntimeError(f"Failed to fetch image: {last_exc}")


def _google_ready(api_key: Optional[str] = None, cx: Optional[str] = None) -> bool:
    return bool(api_key and cx)


def _google_first_image(query: str, api_key: Optional[str] = None, cx: Optional[str] = None) -> Optional[Dict[str, Any]]:
    key = api_key
    cx = cx
    if not key or not cx:
        return None
    params = {
        "key": key,
        "cx": cx,
        "q": query,
        "searchType": "image",
        "num": 1,
        "safe": "active",
        # Prefer photo type, large size, and white-dominant backgrounds
        "imgType": "photo",
        "imgSize": "large",
        "imgDominantColor": "white",
    }
    url = f"https://www.googleapis.com/customsearch/v1?{urlencode(params)}"
    r = requests.get(url, timeout=15)
    if r.status_code != 200:
        return None
    data = r.json()
    items = data.get("items") or []
    if not items:
        return None
    it = items[0]
    link = it.get("link")
    title = it.get("title")
    image_obj = it.get("image") if isinstance(it.get("image"), dict) else {}
    ctx = image_obj.get("contextLink") if isinstance(image_obj, dict) else None
    thumb = image_obj.get("thumbnailLink") if isinstance(image_obj, dict) else None
    return {"imageUrl": link, "thumbnailUrl": thumb, "title": title, "source": ctx or link, "provider": "google"}


# Bing support removed
