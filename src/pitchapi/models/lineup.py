"""Starting lineups and substitutes."""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import CoachRef, TeamRef


@dataclass
class LineupPlayer:
    player_id: str
    name: str
    shirt_number: str
    position_id: int
    is_captain: bool
    pitch_x: float
    pitch_y: float


@dataclass
class LineupSide:
    formation: str
    # ``confirmed`` is False while this is still the pre-match predicted lineup
    # and True once the real one is published, so it is the flag to branch on
    # before trusting an upcoming fixture's XI. ``lineup_type`` carries the
    # source's own label for a prediction (e.g. ``"lastStarting11"``) and the
    # API omits it entirely for a confirmed lineup, hence the None default.
    confirmed: bool = False
    lineup_type: Optional[str] = None
    coach: Optional[CoachRef] = None
    starters: List[LineupPlayer] = field(default_factory=list)
    subs: List[LineupPlayer] = field(default_factory=list)


@dataclass
class Lineups:
    match_id: str
    home_team: TeamRef
    away_team: TeamRef
    home: LineupSide
    away: LineupSide
