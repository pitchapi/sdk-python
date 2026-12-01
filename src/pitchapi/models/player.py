"""Player profile and per-match player stat lines."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .common import PlayerRef


@dataclass
class PlayerProfile:
    """Response of ``GET /v1/players/{id}``."""

    id: str
    name: str
    short_name: Optional[str] = None
    shirt_number: Optional[str] = None
    position_id: Optional[int] = None
    country_code: Optional[str] = None
    image_url: Optional[str] = None


@dataclass
class PlayerStat:
    """One measured value from a player's stat line.

    ``type`` says how to read it: ``integer`` and ``double`` carry a ``value``
    alone; ``fractionWithPercentage`` carries ``value`` out of ``total``;
    ``boolean`` uses ``value`` as 0 or 1. Integers arrive as ``int`` and doubles
    as ``float`` — the annotation is the wider of the two.
    """

    type: str
    value: Optional[float] = None
    total: Optional[float] = None


@dataclass
class PlayerStatEntry:
    """A single named stat. Branch on ``key``, which is stable."""

    key: str
    stat: Optional[PlayerStat] = None


@dataclass
class PlayerStatGroup:
    """One category of a stat line — ``top_stats``, ``attack``, ``defense``, ``duels``.

    ``stats`` is keyed by display label ("Goals", "Accurate passes"). That label
    is presentation text and may change, so read each entry's ``key`` instead of
    the mapping key. Which groups appear depends on position and involvement.
    """

    key: str
    title: Optional[str] = None
    stats: Dict[str, PlayerStatEntry] = field(default_factory=dict)


@dataclass
class PlayerMatchStats:
    """A row of ``GET /v1/matches/{id}/players``."""

    player: PlayerRef
    team_id: str
    stats: List[PlayerStatGroup] = field(default_factory=list)


@dataclass
class PlayerDetail:
    """Response of ``GET /v1/matches/{id}/players/{pid}``."""

    player: PlayerRef
    team_id: str
    position_id: Optional[int] = None
    stats: List[PlayerStatGroup] = field(default_factory=list)


@dataclass
class PlayerHalfStats:
    """One half of a player's match.

    ``period`` is ``"FirstHalf"`` or ``"SecondHalf"``. ``stats`` has the grouped
    shape of :class:`PlayerMatchStats`, though not every stat is available per
    half — the rating, for one, is match-level only.
    """

    period: str
    stats: List[PlayerStatGroup] = field(default_factory=list)


@dataclass
class PlayerHalves:
    """A row of ``GET /v1/matches/{id}/players/halves``.

    ``periods`` lists only the halves the player took part in, first half
    first, so a half-time substitute has just the second.
    """

    player: PlayerRef
    team_id: str
    periods: List[PlayerHalfStats] = field(default_factory=list)


@dataclass
class MatchPlayerHalves:
    """Response of ``GET /v1/matches/{id}/players/halves``."""

    match_id: str
    players: List[PlayerHalves] = field(default_factory=list)


@dataclass
class PlayerHalfDetail:
    """Response of ``GET /v1/matches/{id}/players/{pid}/halves``."""

    match_id: str
    player: PlayerRef
    team_id: str
    periods: List[PlayerHalfStats] = field(default_factory=list)
