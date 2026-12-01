"""The ``/leagues`` namespace."""

from __future__ import annotations

from typing import Optional

from ..models import League, LeagueMatches, LeaguesList, from_dict
from ._base import AsyncResource, MatchStatus, SyncResource, query


class Leagues(SyncResource):
    def list(self) -> LeaguesList:
        """All leagues, each annotated with free-tier coverage.

        The endpoint's ``data`` is already ``{"leagues": [...]}``, so it maps
        onto the model directly — wrapping it again would nest the list a level
        too deep and silently yield the dict's keys instead of its leagues.
        """
        return from_dict(LeaguesList, self._client._get("/leagues"))

    def get(self, league_id: str) -> League:
        """League detail."""
        return from_dict(League, self._client._get(f"/leagues/{league_id}"))

    def matches(
        self,
        league_id: str,
        season: Optional[str] = None,
        *,
        status: Optional[MatchStatus] = None,
    ) -> LeagueMatches:
        """Matches in a league.

        ``season`` selects a specific campaign. The accepted form depends on
        the competition: ``"2025/2026"`` — with a slash — for a fall-spring
        league, ``"2026"`` for a calendar-year one. Anything else is rejected
        as ``INVALID_PARAMETER``. The values a league accepts are listed in its
        entry from :meth:`list`. Omitted, the API returns the latest season it
        has data for.

        ``status`` picks which fixtures come back: ``"played"`` (the API's
        default), ``"upcoming"``, or ``"all"``. The season is resolved before
        the filter applies, so ``status="upcoming"`` on a finished season is an
        empty list rather than next season's fixtures.
        """
        data = self._client._get(
            f"/leagues/{league_id}/matches", params=query(season=season, status=status)
        )
        return from_dict(LeagueMatches, data)


class AsyncLeagues(AsyncResource):
    async def list(self) -> LeaguesList:
        return from_dict(LeaguesList, await self._client._get("/leagues"))

    async def get(self, league_id: str) -> League:
        return from_dict(League, await self._client._get(f"/leagues/{league_id}"))

    async def matches(
        self,
        league_id: str,
        season: Optional[str] = None,
        *,
        status: Optional[MatchStatus] = None,
    ) -> LeagueMatches:
        data = await self._client._get(
            f"/leagues/{league_id}/matches", params=query(season=season, status=status)
        )
        return from_dict(LeagueMatches, data)
