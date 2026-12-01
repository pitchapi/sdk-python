"""Live snapshot of one match, from ``GET /v1/matches/{id}/live``."""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import CoachRef


@dataclass
class LiveClock:
    """The in-play clock. ``added`` is stoppage time on top of ``minute``."""

    period: str
    minute: int
    added: int
    display: str
    elapsed_seconds: int


@dataclass
class LiveTeam:
    """One side of the live snapshot.

    ``id`` is omitted when the side has no mapped team ID, which happens for a
    competition participant we have not linked.
    """

    name: str
    id: Optional[str] = None
    image_url: Optional[str] = None


@dataclass
class LivePlayerStat:
    """One figure of a player's live stat line, keyed as ``/players`` keys it.

    ``type`` is ``integer`` for a count, ``double`` for a rating or expected
    goals, or ``fractionWithPercentage`` for ``value`` successes out of
    ``total`` attempts.
    """

    key: str
    title: str
    type: str
    value: float
    total: Optional[int] = None


@dataclass
class LivePlayer:
    """A team-sheet player, either in the XI, the bench, or on the pitch.

    ``status`` is one of ``on_pitch``, ``bench``, ``subbed_off`` or
    ``sent_off``. ``player_id`` is omitted when the player has no mapped ID.
    """

    name: str
    is_captain: bool = False
    status: str = ""
    player_id: Optional[str] = None
    shirt_number: Optional[str] = None
    position_id: Optional[int] = None
    subbed_off_minute: Optional[int] = None
    subbed_on_minute: Optional[int] = None
    red_card_minute: Optional[int] = None
    #: The stat line so far: on ``lineups`` entries only, listing only what
    #: has happened so far.
    stats: List[LivePlayerStat] = field(default_factory=list)


@dataclass
class LiveLineupSide:
    """One side's team sheet.

    ``confirmed`` is False while this is still the pre-match predicted lineup;
    ``lineup_type`` carries the source's label for a prediction and is absent
    for a confirmed lineup.
    """

    starters: List[LivePlayer] = field(default_factory=list)
    subs: List[LivePlayer] = field(default_factory=list)
    confirmed: bool = False
    formation: Optional[str] = None
    lineup_type: Optional[str] = None
    coach: Optional[CoachRef] = None


@dataclass
class LiveLineups:
    home: LiveLineupSide
    away: LiveLineupSide


@dataclass
class LiveOnPitch:
    """Each side's current XI, after substitutions and red cards."""

    home: List[LivePlayer] = field(default_factory=list)
    away: List[LivePlayer] = field(default_factory=list)


@dataclass
class LivePlayerRef:
    """A player named by an event; ``player_id`` may be absent."""

    name: str
    player_id: Optional[str] = None


@dataclass
class LiveEvent:
    """A normalized match event.

    ``type`` is one of ``goal``, ``own_goal``, ``yellow_card``,
    ``second_yellow``, ``red_card`` or ``substitution``. A substitution names
    ``player_in`` and ``player_out`` instead of ``player``.
    """

    type: str
    minute: int
    added: int = 0
    team_id: Optional[str] = None
    player: Optional[LivePlayerRef] = None
    assist: Optional[LivePlayerRef] = None
    player_in: Optional[LivePlayerRef] = None
    player_out: Optional[LivePlayerRef] = None
    score_home: Optional[int] = None
    score_away: Optional[int] = None
    detail: Optional[str] = None


@dataclass
class LiveStat:
    """One team statistic to date, e.g. ``key="BallPossesion"`` or ``key="ppda"``.

    Each key appears once, under its primary group (Top stats, Shots, Passes,
    Territory, Pressing, Defence, Duels, Discipline).
    """

    group: str
    key: str
    title: str
    home: str
    away: str
    format_type: str


@dataclass
class LiveStatsHalves:
    """Team stats for each half, where they are split per half.

    ``second`` is empty until the second half has begun. The figures are for
    that half alone, not a running total.
    """

    first: List[LiveStat] = field(default_factory=list)
    second: List[LiveStat] = field(default_factory=list)


@dataclass
class LiveMatch:
    """A live snapshot, from ``GET /v1/matches/{id}/live``.

    ``fetched_at`` / ``age_seconds`` / ``stale`` report the freshness of the
    snapshot. Outside the live window the stored match is returned with
    ``live=False``, no clock, and no ``fetched_at``; when fresh data cannot be
    fetched, the newest snapshot is served with ``stale=True``.

    Poll no faster than every 10 seconds: the route allows 60 requests a
    minute per key.
    """

    match_id: str
    status: str
    live: bool
    home_team: LiveTeam
    away_team: LiveTeam
    events: List[LiveEvent] = field(default_factory=list)
    stats: List[LiveStat] = field(default_factory=list)
    stats_halves: Optional[LiveStatsHalves] = None
    stale: bool = False
    clock: Optional[LiveClock] = None
    score_home: Optional[int] = None
    score_away: Optional[int] = None
    lineups: Optional[LiveLineups] = None
    on_pitch: Optional[LiveOnPitch] = None
    fetched_at: Optional[str] = None
    age_seconds: Optional[int] = None
