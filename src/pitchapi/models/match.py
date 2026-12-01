"""Match summary and the per-day match index."""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import LeagueRef, TeamRef


@dataclass
class Match:
    """Full match summary, from ``GET /v1/matches/{id}``."""

    id: str
    league: LeagueRef
    home_team: TeamRef
    away_team: TeamRef
    # Season is a property of the match, not of the competition, so it sits at
    # the root rather than inside ``league``.
    season: Optional[str] = None
    date: Optional[str] = None
    time_utc: Optional[str] = None
    status: Optional[str] = None
    score_home: Optional[int] = None
    score_away: Optional[int] = None
    round_name: Optional[str] = None
    has_playoff: bool = False
    referee: Optional[str] = None
    stadium: Optional[str] = None


@dataclass
class MatchSummary:
    """A row in the per-day index (``GET /v1/date/{date}``)."""

    id: str
    league: LeagueRef
    home_team: TeamRef
    away_team: TeamRef
    time_utc: Optional[str] = None
    status: Optional[str] = None
    score_home: Optional[int] = None
    score_away: Optional[int] = None


@dataclass
class DateMatches:
    date: str
    matches: List[MatchSummary] = field(default_factory=list)
