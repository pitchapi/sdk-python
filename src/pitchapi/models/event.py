"""Match events (goals, cards, substitutions, ...)."""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import PlayerRef


@dataclass
class Event:
    event_type: str
    minute: int
    minute_added: int
    period: str
    team_id: Optional[str] = None
    player: Optional[PlayerRef] = None
    sub_in_player: Optional[PlayerRef] = None
    score_home: Optional[int] = None
    score_away: Optional[int] = None
    is_own_goal: bool = False
    is_penalty: bool = False


@dataclass
class Events:
    match_id: str
    events: List[Event] = field(default_factory=list)
