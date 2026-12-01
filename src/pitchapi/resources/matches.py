"""The ``/matches`` namespace and all of its sub-routes."""

from __future__ import annotations

from typing import List, Optional

from ..models import (
    H2H,
    AdvancedNetworks,
    AdvancedPlayers,
    AdvancedPlayerStat,
    AdvancedTeams,
    Events,
    Lineups,
    LiveMatch,
    Match,
    MatchHeatmaps,
    MatchPlayerHalves,
    MatchStats,
    Momentum,
    PlayerDetail,
    PlayerHalfDetail,
    PlayerMatchStats,
    PlayerShots,
    Shot,
    Shots,
    from_dict,
)
from ._base import AsyncResource, SyncResource


class Matches(SyncResource):
    def get(self, match_id: str) -> Match:
        """Match summary — league, teams, score, referee, stadium."""
        return from_dict(Match, self._client._get(f"/matches/{match_id}"))

    def live(self, match_id: str) -> LiveMatch:
        """Live snapshot of a match in progress: clock, score, XIs, events, stats.

        Poll no faster than every 10 seconds. Outside the live window the
        stored match comes back with ``live=False``; a snapshot that could not
        be refreshed comes back with ``stale=True`` rather than raising. The
        route allows 60 requests a minute per key and raises
        :class:`~pitchapi.errors.RateLimitError` once it is used up.
        """
        return from_dict(LiveMatch, self._client._get(f"/matches/{match_id}/live"))

    def shots(self, match_id: str) -> Shots:
        """Every shot, grouped by period, with pitch coordinates and xG."""
        return from_dict(Shots, self._client._get(f"/matches/{match_id}/shots"))

    def shot(self, match_id: str, shot_id: str) -> Shot:
        """A single shot by its opaque ID."""
        return from_dict(Shot, self._client._get(f"/matches/{match_id}/shots/{shot_id}"))

    def events(self, match_id: str) -> Events:
        """Match events (goals, cards, subs, ...)."""
        return from_dict(Events, self._client._get(f"/matches/{match_id}/events"))

    def lineups(self, match_id: str) -> Lineups:
        """Starting lineups and substitutes for both sides."""
        return from_dict(Lineups, self._client._get(f"/matches/{match_id}/lineups"))

    def momentum(self, match_id: str) -> Momentum:
        """Possession-momentum timeline."""
        return from_dict(Momentum, self._client._get(f"/matches/{match_id}/momentum"))

    def stats(self, match_id: str) -> MatchStats:
        """Team-level match statistics."""
        return from_dict(MatchStats, self._client._get(f"/matches/{match_id}/stats"))

    def players(self, match_id: str) -> List[PlayerMatchStats]:
        """Per-player match stat lines."""
        data = self._client._get(f"/matches/{match_id}/players")
        return [from_dict(PlayerMatchStats, d) for d in data]

    def player(self, match_id: str, player_id: str) -> PlayerDetail:
        """One player's match stat line."""
        return from_dict(
            PlayerDetail, self._client._get(f"/matches/{match_id}/players/{player_id}")
        )

    def players_halves(self, match_id: str) -> MatchPlayerHalves:
        """Every player's stat line for the first and the second half.

        Raises :class:`~pitchapi.errors.NotFoundError` (code
        ``HALVES_UNAVAILABLE``) for a match without per-half player stats.
        """
        return from_dict(
            MatchPlayerHalves, self._client._get(f"/matches/{match_id}/players/halves")
        )

    def player_halves(self, match_id: str, player_id: str) -> PlayerHalfDetail:
        """One player's stat line for each half they played."""
        return from_dict(
            PlayerHalfDetail,
            self._client._get(f"/matches/{match_id}/players/{player_id}/halves"),
        )

    def player_shots(self, match_id: str, player_id: str) -> PlayerShots:
        """A single player's shots in the match."""
        return from_dict(
            PlayerShots, self._client._get(f"/matches/{match_id}/players/{player_id}/shots")
        )

    def h2h(self, match_id: str) -> H2H:
        """Head-to-head history for the two sides."""
        return from_dict(H2H, self._client._get(f"/matches/{match_id}/h2h"))

    def advanced(self, match_id: str) -> AdvancedTeams:
        """Team advanced rollups (PPDA, field tilt, xG timeline).

        Raises :class:`~pitchapi.errors.NotFoundError` (code
        ``ANALYTICS_UNAVAILABLE``) for a match whose analytics have not run.
        """
        return from_dict(AdvancedTeams, self._client._get(f"/matches/{match_id}/advanced"))

    def advanced_network(self, match_id: str) -> AdvancedNetworks:
        """Pass networks for both sides."""
        return from_dict(
            AdvancedNetworks, self._client._get(f"/matches/{match_id}/advanced/network")
        )

    def advanced_players(self, match_id: str) -> AdvancedPlayers:
        """Player-level advanced rollups."""
        return from_dict(
            AdvancedPlayers, self._client._get(f"/matches/{match_id}/advanced/players")
        )

    def advanced_player(self, match_id: str, player_id: str) -> AdvancedPlayerStat:
        """One player's advanced rollup."""
        return from_dict(
            AdvancedPlayerStat,
            self._client._get(f"/matches/{match_id}/advanced/players/{player_id}"),
        )

    def heatmaps(self, match_id: str, frame: Optional[str] = None) -> MatchHeatmaps:
        """Binned activity for both teams and every player who touched the ball.

        Cells are sparse ``[cell_x, cell_y, actions]`` triples on a 16x12 grid.

        ``frame`` picks the orientation. The default ``acting_ltr`` gives every
        team its own attacking frame, which is what makes a player comparable
        across home and away fixtures. Pass ``"home_ltr"`` to put both teams on
        one pitch for a match view -- the server turns the away side, so there
        is nothing to mirror here.
        """
        params = {"frame": frame} if frame else None
        return from_dict(
            MatchHeatmaps, self._client._get(f"/matches/{match_id}/heatmaps", params=params)
        )


class AsyncMatches(AsyncResource):
    async def get(self, match_id: str) -> Match:
        return from_dict(Match, await self._client._get(f"/matches/{match_id}"))

    async def live(self, match_id: str) -> LiveMatch:
        return from_dict(LiveMatch, await self._client._get(f"/matches/{match_id}/live"))

    async def shots(self, match_id: str) -> Shots:
        return from_dict(Shots, await self._client._get(f"/matches/{match_id}/shots"))

    async def shot(self, match_id: str, shot_id: str) -> Shot:
        return from_dict(Shot, await self._client._get(f"/matches/{match_id}/shots/{shot_id}"))

    async def events(self, match_id: str) -> Events:
        return from_dict(Events, await self._client._get(f"/matches/{match_id}/events"))

    async def lineups(self, match_id: str) -> Lineups:
        return from_dict(Lineups, await self._client._get(f"/matches/{match_id}/lineups"))

    async def momentum(self, match_id: str) -> Momentum:
        return from_dict(Momentum, await self._client._get(f"/matches/{match_id}/momentum"))

    async def stats(self, match_id: str) -> MatchStats:
        return from_dict(MatchStats, await self._client._get(f"/matches/{match_id}/stats"))

    async def players(self, match_id: str) -> List[PlayerMatchStats]:
        data = await self._client._get(f"/matches/{match_id}/players")
        return [from_dict(PlayerMatchStats, d) for d in data]

    async def player(self, match_id: str, player_id: str) -> PlayerDetail:
        return from_dict(
            PlayerDetail, await self._client._get(f"/matches/{match_id}/players/{player_id}")
        )

    async def players_halves(self, match_id: str) -> MatchPlayerHalves:
        return from_dict(
            MatchPlayerHalves, await self._client._get(f"/matches/{match_id}/players/halves")
        )

    async def player_halves(self, match_id: str, player_id: str) -> PlayerHalfDetail:
        return from_dict(
            PlayerHalfDetail,
            await self._client._get(f"/matches/{match_id}/players/{player_id}/halves"),
        )

    async def player_shots(self, match_id: str, player_id: str) -> PlayerShots:
        return from_dict(
            PlayerShots,
            await self._client._get(f"/matches/{match_id}/players/{player_id}/shots"),
        )

    async def h2h(self, match_id: str) -> H2H:
        return from_dict(H2H, await self._client._get(f"/matches/{match_id}/h2h"))

    async def advanced(self, match_id: str) -> AdvancedTeams:
        return from_dict(AdvancedTeams, await self._client._get(f"/matches/{match_id}/advanced"))

    async def advanced_network(self, match_id: str) -> AdvancedNetworks:
        return from_dict(
            AdvancedNetworks, await self._client._get(f"/matches/{match_id}/advanced/network")
        )

    async def advanced_players(self, match_id: str) -> AdvancedPlayers:
        return from_dict(
            AdvancedPlayers, await self._client._get(f"/matches/{match_id}/advanced/players")
        )

    async def advanced_player(self, match_id: str, player_id: str) -> AdvancedPlayerStat:
        return from_dict(
            AdvancedPlayerStat,
            await self._client._get(f"/matches/{match_id}/advanced/players/{player_id}"),
        )

    async def heatmaps(self, match_id: str, frame: Optional[str] = None) -> MatchHeatmaps:
        params = {"frame": frame} if frame else None
        return from_dict(
            MatchHeatmaps,
            await self._client._get(f"/matches/{match_id}/heatmaps", params=params),
        )
