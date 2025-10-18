from __future__ import annotations

from io import BytesIO
from typing import Dict, Any

from PIL import Image, ImageDraw, ImageFont

from .base import ImageGenerator
from .prompt_builder import outfit_to_caption


class CardImageGenerator(ImageGenerator):
    def __init__(self):
        # Use a basic font; system default if truetype not available
        self.font = None
        try:
            self.font = ImageFont.truetype("arial.ttf", 22)
        except Exception:
            self.font = ImageFont.load_default()

    def generate(self, outfit: Dict[str, Any], width: int = 768, height: int = 512) -> bytes:
        caption = outfit_to_caption(outfit)
        bg = (246, 248, 250)  # light gray-blue
        fg = (33, 37, 41)

        img = Image.new("RGB", (width, height), color=bg)
        draw = ImageDraw.Draw(img)

        # Title
        title = "Outfit Suggestion"
        draw.text((24, 24), title, font=self.font, fill=fg)

        # Wrap caption roughly
        max_width = width - 48
        words = caption.split()
        lines = []
        line = ""
        for w in words:
            test = (line + " " + w).strip()
            wlen = draw.textlength(test, font=self.font)
            if wlen <= max_width:
                line = test
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)

        y = 70
        for ln in lines:
            draw.text((24, y), ln, font=self.font, fill=fg)
            y += 28

        bio = BytesIO()
        img.save(bio, format="PNG")
        return bio.getvalue()
