"""Advanced analytics: team & player rollups and pass networks.

Mirrors the ``Advanced*`` schemas in the API's OpenAPI description at
https://pitchapi.dev/openapi.json. Distances are metres on a 105 x 68 pitch,
times are seconds, percentages run 0-100. A quantity that is undefined for a
match (a rate on an empty denominator, a model that did not run) is ``None`` —
deliberately distinct from a real zero. Counts are plain ints because zero is a
genuine answer for them.

Every field carries a default so the dataclasses stay declarative regardless of
the required/optional split; :func:`~pitchapi.models._convert.from_dict` fills in
only the keys actually present in the payload.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from .common import AdvancedPlayerRef, TeamNameRef


@dataclass
class PossessionValue:
    """Null as a whole object when no model ran; members omitted when their
    model did not run (an unrated action differs from one worth nothing)."""

    xt_total: Optional[float] = None
    vaep_total: Optional[float] = None
    vaep_offensive: Optional[float] = None
    vaep_defensive: Optional[float] = None
    pv_total: Optional[float] = None
    pv_offensive: Optional[float] = None
    pv_defensive: Optional[float] = None


@dataclass
class PassingStats:
    """``passes`` already includes ``crosses``; the two must never be summed."""

    passes: int = 0
    pass_accuracy: Optional[float] = None
    progressive_passes: int = 0
    progressive_pass_distance: float = 0.0
    passes_into_box: int = 0
    key_passes: int = 0
    assists: int = 0
    through_balls: int = 0
    crosses: int = 0
    switches: int = 0


@dataclass
class CarryingStats:
    carries: int = 0
    carry_distance: float = 0.0
    progressive_carries: int = 0
    progressive_carry_distance: float = 0.0
    carries_into_final_third: int = 0
    carries_into_box: int = 0
    take_ons: int = 0
    take_ons_won: int = 0
    miscontrols: int = 0
    dispossessed: int = 0


@dataclass
class TeamSCABreakdown:
    pass_live: int = 0
    pass_dead: int = 0
    take_on: int = 0
    shot: int = 0
    foul_drawn: int = 0
    defensive: int = 0


@dataclass
class TeamCreation:
    """``chances_created`` equals ``passing.key_passes`` — one number under two
    names; never sum them."""

    sca: int = 0
    gca: int = 0
    chances_created: int = 0
    second_assists: int = 0
    sca_breakdown: TeamSCABreakdown = field(default_factory=TeamSCABreakdown)
    xag: Optional[float] = None


@dataclass
class PlayerSCABreakdown:
    pass_live: int = 0
    pass_dead: int = 0
    take_on: int = 0
    shot: int = 0
    defensive: int = 0


@dataclass
class PlayerCreation:
    """``xag`` is the xG of shots this player's passes created — not xA.

    ``xg_chain`` credits the full xG of every possession the player touched;
    ``xg_buildup`` is the same with terminal actions removed, so it is always
    ``<= xg_chain``.
    """

    sca: int = 0
    gca: int = 0
    chances_created: int = 0
    second_assists: int = 0
    sca_breakdown: PlayerSCABreakdown = field(default_factory=PlayerSCABreakdown)
    xag: Optional[float] = None
    xg_chain: Optional[float] = None
    xg_buildup: Optional[float] = None


@dataclass
class PlayerDefending:
    tackles: int = 0
    interceptions: int = 0
    blocks: int = 0
    clearances: int = 0
    duels_won: int = 0
    aerials: int = 0
    aerials_won: int = 0


@dataclass
class TeamDefending:
    """The Go struct embeds ``PlayerDefending``, so those fields are flattened
    here alongside the team-only pressing and transition measures."""

    tackles: int = 0
    interceptions: int = 0
    blocks: int = 0
    clearances: int = 0
    duels_won: int = 0
    aerials: int = 0
    aerials_won: int = 0
    ppda: Optional[float] = None
    opponent_passes: int = 0
    defensive_actions: int = 0
    challenges: int = 0
    avg_defensive_action_x: Optional[float] = None
    high_turnovers: int = 0
    counterpress_regains_5s: int = 0
    ball_recovery_time: Optional[float] = None


@dataclass
class TerritoryStats:
    possession_pct: Optional[float] = None
    field_tilt: Optional[float] = None
    final_third_entries: int = 0
    box_entries: int = 0
    avg_action_x: Optional[float] = None


@dataclass
class TempoStats:
    passes_per_sequence: Optional[float] = None
    sequence_time: Optional[float] = None
    direct_speed: Optional[float] = None
    buildup_attacks: int = 0
    direct_attacks: int = 0


@dataclass
class Goalkeeping:
    """Present only for the two starting keepers; rates null on an empty
    denominator."""

    claims: int = 0
    claims_won: int = 0
    claim_rate: Optional[float] = None
    sweeper_actions: int = 0
    distributions: int = 0
    launches: int = 0
    launch_pct: Optional[float] = None
    avg_pass_length: Optional[float] = None
    distribution_accuracy: Optional[float] = None


@dataclass
class AdvancedTeamStat:
    team: TeamNameRef
    actions: int = 0
    possession_value: Optional[PossessionValue] = None
    passing: PassingStats = field(default_factory=PassingStats)
    carrying: CarryingStats = field(default_factory=CarryingStats)
    creation: TeamCreation = field(default_factory=TeamCreation)
    defending: TeamDefending = field(default_factory=TeamDefending)
    territory: TerritoryStats = field(default_factory=TerritoryStats)
    tempo: TempoStats = field(default_factory=TempoStats)


@dataclass
class AdvancedTeams:
    """Response of ``GET /v1/matches/{id}/advanced``."""

    match_id: str
    teams: List[AdvancedTeamStat] = field(default_factory=list)


@dataclass
class AdvancedPlayerStat:
    player: AdvancedPlayerRef
    team_id: str
    minutes_played: Optional[int] = None
    actions: int = 0
    possession_value: Optional[PossessionValue] = None
    passing: PassingStats = field(default_factory=PassingStats)
    carrying: CarryingStats = field(default_factory=CarryingStats)
    creation: PlayerCreation = field(default_factory=PlayerCreation)
    defending: PlayerDefending = field(default_factory=PlayerDefending)
    goalkeeping: Optional[Goalkeeping] = None


@dataclass
class AdvancedPlayers:
    """Response of ``GET /v1/matches/{id}/advanced/players``.

    ``sorted_by`` names the ordering actually used, falling back to ``actions``
    when VAEP did not run.
    """

    match_id: str
    sorted_by: str
    players: List[AdvancedPlayerStat] = field(default_factory=list)


# ── Pass networks ──────────────────────────────────────────


@dataclass
class NetworkWindow:
    kind: str
    # Null when the network covers the full match.
    until_seconds: Optional[float] = None


@dataclass
class PassNetworkNode:
    player: AdvancedPlayerRef
    # avg_x / avg_y are the mean location the player passed FROM; null for a
    # player who received passes but never played one.
    avg_x: Optional[float] = None
    avg_y: Optional[float] = None
    passes: int = 0
    passes_received: int = 0
    # This group is null together when centrality was not computed.
    degree: Optional[int] = None
    strength: Optional[int] = None
    betweenness: Optional[float] = None
    clustering: Optional[float] = None


@dataclass
class PassNetworkEdge:
    # ``from`` is a reserved word in Python; the JSON key is aliased.
    from_: AdvancedPlayerRef = field(metadata={"json": "from"})
    to: AdvancedPlayerRef = field(default=None)  # type: ignore[assignment]
    passes: int = 0


@dataclass
class PassNetwork:
    team: TeamNameRef
    window: NetworkWindow
    # Null when the graph had no edges to measure.
    centralization: Optional[float] = None
    nodes: List[PassNetworkNode] = field(default_factory=list)
    edges: List[PassNetworkEdge] = field(default_factory=list)


@dataclass
class AdvancedNetworks:
    """Response of ``GET /v1/matches/{id}/advanced/network``."""

    match_id: str
    networks: List[PassNetwork] = field(default_factory=list)
