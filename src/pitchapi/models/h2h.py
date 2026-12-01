"""Head-to-head history between two sides."""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import TeamRef


@dataclass
class H2HMatch:
    """One previous meeting. Scores are null for a fixture not yet played."""

    home: TeamRef
    away: TeamRef
    time_utc: Optional[str] = None
    score_home: Optional[int] = None
    score_away: Optional[int] = None
    finished: bool = False


@dataclass
class H2H:
    match_id: str
    home_team: TeamRef
    away_team: TeamRef
    home_wins: int
    draws: int
    away_wins: int
    total_matches: int
    recent_matches: List[H2HMatch] = field(default_factory=list)
