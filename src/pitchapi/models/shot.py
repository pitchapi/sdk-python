"""Shots, grouped by period, plus a player's shots."""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import PlayerRef


@dataclass
class Shot:
    id: str
    player: PlayerRef
    team_id: str
    x: float
    y: float
    expected_goals: float
    is_on_target: bool
    is_inside_box: bool
    shot_type: str
    situation: str
    minute: int
    event_type: str
    expected_goals_on_target: Optional[float] = None
    goal_crossed_y: Optional[float] = None
    goal_crossed_z: Optional[float] = None
    is_blocked: bool = False
    blocked_x: Optional[float] = None
    blocked_y: Optional[float] = None
    is_own_goal: bool = False
    is_saved_off_line: bool = False
    minute_added: Optional[int] = None
    keeper: Optional[PlayerRef] = None


@dataclass
class ShotPeriod:
    period: str
    shots: List[Shot] = field(default_factory=list)


@dataclass
class Shots:
    """Response of ``GET /v1/matches/{id}/shots``."""

    match_id: str
    periods: List[ShotPeriod] = field(default_factory=list)


@dataclass
class PlayerShots:
    """Response of ``GET /v1/matches/{id}/players/{pid}/shots``."""

    player: PlayerRef
    shots: List[Shot] = field(default_factory=list)
