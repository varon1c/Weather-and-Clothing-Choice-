from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Any


class ImageGenerator(ABC):
    @abstractmethod
    def generate(self, outfit: Dict[str, Any], width: int = 768, height: int = 512) -> bytes:
        """Return an image as bytes (PNG)."""
        raise NotImplementedError
