"""The ``/teams`` namespace."""

from __future__ import annotations

from ..models import Team, from_dict
from ._base import AsyncResource, SyncResource


class Teams(SyncResource):
    def get(self, team_id: str) -> Team:
        """Team profile."""
        return from_dict(Team, self._client._get(f"/teams/{team_id}"))


class AsyncTeams(AsyncResource):
    async def get(self, team_id: str) -> Team:
        return from_dict(Team, await self._client._get(f"/teams/{team_id}"))
