"""Leagues: detail, listing, and per-league match index."""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import TeamRef


@dataclass
class League:
    """Response of ``GET /v1/leagues/{id}``."""

    id: str
    name: str
    country_code: str
    season: str
    image_url: Optional[str] = None


@dataclass
class LeagueSummary:
    """A row in ``GET /v1/leagues``. ``is_free`` marks free-tier coverage."""

    id: str
    name: str
    country_code: str
    is_free: bool
    image_url: Optional[str] = None
    seasons: List[str] = field(default_factory=list)


@dataclass
class LeaguesList:
    leagues: List[LeagueSummary] = field(default_factory=list)


@dataclass
class LeagueSeasonRef:
    id: str
    name: str
    season: str
    image_url: Optional[str] = None


@dataclass
class LeagueMatchSummary:
    id: str
    home_team: TeamRef
    away_team: TeamRef
    date: Optional[str] = None
    time_utc: Optional[str] = None
    status: Optional[str] = None
    score_home: Optional[int] = None
    score_away: Optional[int] = None


@dataclass
class LeagueMatches:
    """Response of ``GET /v1/leagues/{id}/matches``."""

    league: LeagueSeasonRef
    matches: List[LeagueMatchSummary] = field(default_factory=list)
