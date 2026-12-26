from dataclasses import dataclass
from typing import Optional

@dataclass
class Entity:
    category: str
    label: str
    x: int
    y: int
    width: int = 80
    height: int = 40
    confidence: Optional[float] = None
