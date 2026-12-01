"""Shared reference objects embedded across many responses.

These mirror the small ``*Ref`` schemas in the API's OpenAPI description. Every
model in the package is a plain dataclass; call :func:`~pitchapi.models._convert.from_dict`
(or the resource methods, which do it for you) to build one from an API payload.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class LeagueRef:
    id: str
    name: str
    image_url: Optional[str] = None


@dataclass
class TeamRef:
    id: str
    name: str
    image_url: Optional[str] = None


@dataclass
class TeamNameRef:
    """A team reference without an image, used by the advanced endpoints."""

    id: str
    name: str


@dataclass
class PlayerRef:
    id: str
    name: str
    position_id: Optional[int] = None
    image_url: Optional[str] = None


@dataclass
class AdvancedPlayerRef:
    id: str
    name: str
    shirt_number: Optional[int] = None


@dataclass
class CoachRef:
    name: str
