"""Team-level match statistics, grouped by period and group."""

from dataclasses import dataclass, field
from typing import List

from .common import TeamRef


@dataclass
class MatchStatItem:
    title: str
    key: str
    home: str
    away: str
    format_type: str


@dataclass
class MatchStatGroup:
    group_name: str
    items: List[MatchStatItem] = field(default_factory=list)


@dataclass
class MatchStatPeriod:
    period: str
    groups: List[MatchStatGroup] = field(default_factory=list)


@dataclass
class MatchStats:
    match_id: str
    home_team: TeamRef
    away_team: TeamRef
    periods: List[MatchStatPeriod] = field(default_factory=list)
