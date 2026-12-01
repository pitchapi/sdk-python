"""Team profile."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Team:
    """Response of ``GET /v1/teams/{id}``."""

    id: str
    name: str
    image_url: Optional[str] = None
