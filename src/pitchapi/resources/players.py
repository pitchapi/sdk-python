"""The ``/players`` namespace (profiles).

Per-match player stats live under :mod:`pitchapi.resources.matches`; this is the
standalone player profile.
"""

from __future__ import annotations

from ..models import PlayerProfile, from_dict
from ._base import AsyncResource, SyncResource


class Players(SyncResource):
    def get(self, player_id: str) -> PlayerProfile:
        """Player profile."""
        return from_dict(PlayerProfile, self._client._get(f"/players/{player_id}"))


class AsyncPlayers(AsyncResource):
    async def get(self, player_id: str) -> PlayerProfile:
        return from_dict(PlayerProfile, await self._client._get(f"/players/{player_id}"))
