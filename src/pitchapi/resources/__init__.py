"""Resource namespaces exposed on the clients as ``client.<namespace>``."""

from .date import AsyncDate, Date
from .exports import AsyncExports, Exports
from .leagues import AsyncLeagues, Leagues
from .matches import AsyncMatches, Matches
from .players import AsyncPlayers, Players
from .teams import AsyncTeams, Teams
from .webhooks import AsyncWebhooks, Webhooks

__all__ = [
    "Date",
    "AsyncDate",
    "Leagues",
    "AsyncLeagues",
    "Matches",
    "AsyncMatches",
    "Players",
    "AsyncPlayers",
    "Teams",
    "AsyncTeams",
    "Webhooks",
    "AsyncWebhooks",
    "Exports",
    "AsyncExports",
]
