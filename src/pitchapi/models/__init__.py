"""Response dataclasses, a declarative mirror of the API's JSON shapes.

Build one from a raw ``data`` object with :func:`from_dict`, though most callers
never do so directly — the resource methods return fully built models.
"""

from ._convert import from_dict
from .advanced import (
    AdvancedNetworks,
    AdvancedPlayers,
    AdvancedPlayerStat,
    AdvancedTeams,
    AdvancedTeamStat,
    CarryingStats,
    Goalkeeping,
    NetworkWindow,
    PassingStats,
    PassNetwork,
    PassNetworkEdge,
    PassNetworkNode,
    PlayerCreation,
    PlayerDefending,
    PlayerSCABreakdown,
    PossessionValue,
    TeamCreation,
    TeamDefending,
    TeamSCABreakdown,
    TempoStats,
    TerritoryStats,
)
from .common import (
    AdvancedPlayerRef,
    CoachRef,
    LeagueRef,
    PlayerRef,
    TeamNameRef,
    TeamRef,
)
from .event import Event, Events
from .export import (
    ExportDataset,
    ExportDatasets,
    ExportJob,
    ExportJobs,
    ExportSchedule,
    ExportSchedules,
    QueuedExport,
)
from .h2h import H2H, H2HMatch
from .heatmap import (
    HeatmapGrid,
    MatchHeatmaps,
    PlayerHeatmap,
    TeamHeatmap,
)
from .league import (
    League,
    LeagueMatches,
    LeagueMatchSummary,
    LeagueSeasonRef,
    LeaguesList,
    LeagueSummary,
)
from .lineup import LineupPlayer, Lineups, LineupSide
from .live import (
    LiveClock,
    LiveEvent,
    LiveLineups,
    LiveLineupSide,
    LiveMatch,
    LiveOnPitch,
    LivePlayer,
    LivePlayerRef,
    LivePlayerStat,
    LiveStat,
    LiveStatsHalves,
    LiveTeam,
)
from .match import DateMatches, Match, MatchSummary
from .momentum import Momentum, MomentumPoint
from .player import (
    MatchPlayerHalves,
    PlayerDetail,
    PlayerHalfDetail,
    PlayerHalfStats,
    PlayerHalves,
    PlayerMatchStats,
    PlayerProfile,
    PlayerStat,
    PlayerStatEntry,
    PlayerStatGroup,
)
from .shot import PlayerShots, Shot, ShotPeriod, Shots
from .stats import MatchStatGroup, MatchStatItem, MatchStatPeriod, MatchStats
from .team import Team
from .webhook import (
    Redelivery,
    WebhookDeliveries,
    WebhookDelivery,
    WebhookEndpoint,
    WebhookEndpoints,
    WebhookEventType,
    WebhookEventTypes,
    WebhookSecret,
)

__all__ = [
    "from_dict",
    # common
    "LeagueRef",
    "TeamRef",
    "TeamNameRef",
    "PlayerRef",
    "AdvancedPlayerRef",
    "CoachRef",
    # match / date
    "Match",
    "MatchSummary",
    "DateMatches",
    # live
    "LiveClock",
    "LiveTeam",
    "LivePlayerStat",
    "LivePlayer",
    "LiveLineupSide",
    "LiveLineups",
    "LiveOnPitch",
    "LivePlayerRef",
    "LiveEvent",
    "LiveStat",
    "LiveStatsHalves",
    "LiveMatch",
    # shots
    "Shot",
    "ShotPeriod",
    "Shots",
    "PlayerShots",
    # events
    "Event",
    "Events",
    # lineups
    "LineupPlayer",
    "LineupSide",
    "Lineups",
    # momentum
    "MomentumPoint",
    "Momentum",
    # stats
    "MatchStatItem",
    "MatchStatGroup",
    "MatchStatPeriod",
    "MatchStats",
    # h2h
    "H2HMatch",
    "H2H",
    # leagues
    "League",
    "LeagueSummary",
    "LeaguesList",
    "LeagueSeasonRef",
    "LeagueMatchSummary",
    "LeagueMatches",
    # teams / players
    "Team",
    "PlayerProfile",
    "PlayerMatchStats",
    "PlayerDetail",
    "MatchPlayerHalves",
    "PlayerHalves",
    "PlayerHalfStats",
    "PlayerHalfDetail",
    "PlayerStat",
    "PlayerStatEntry",
    "PlayerStatGroup",
    # advanced
    "PossessionValue",
    "PassingStats",
    "CarryingStats",
    "TeamSCABreakdown",
    "TeamCreation",
    "PlayerSCABreakdown",
    "PlayerCreation",
    "PlayerDefending",
    "TeamDefending",
    "TerritoryStats",
    "TempoStats",
    "Goalkeeping",
    "AdvancedTeamStat",
    "AdvancedTeams",
    "AdvancedPlayerStat",
    "AdvancedPlayers",
    "NetworkWindow",
    "PassNetworkNode",
    "PassNetworkEdge",
    "PassNetwork",
    "AdvancedNetworks",
    # heatmaps
    "HeatmapGrid",
    "TeamHeatmap",
    "PlayerHeatmap",
    "MatchHeatmaps",
    # exports
    "ExportDataset",
    "ExportDatasets",
    "ExportJob",
    "ExportJobs",
    "ExportSchedule",
    "ExportSchedules",
    "QueuedExport",
    # webhooks
    "Redelivery",
    "WebhookDeliveries",
    "WebhookDelivery",
    "WebhookEndpoint",
    "WebhookEndpoints",
    "WebhookEventType",
    "WebhookEventTypes",
    "WebhookSecret",
]
