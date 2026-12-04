"""The ``/exports`` namespace — bulk downloads, part of the Data plan.

An export is asynchronous: ``create`` queues a job and answers immediately,
and the file is built by a background worker. Poll ``get`` until ``status`` is
``"ready"``, then read ``download_url``.
"""

from __future__ import annotations

from typing import Any, Optional

from ..models import from_dict
from ..models.export import (
    ExportDatasets,
    ExportJob,
    ExportJobs,
    ExportSchedule,
    ExportSchedules,
    QueuedExport,
)
from ._base import AsyncResource, SyncResource

Dataset = str
"""One of the sixteen exportable tables: ``matches``, ``teams``, ``players``,
``shots``, ``events``, ``lineups``, ``player_stats``, ``match_stats``,
``advanced_teams``, ``advanced_players``, ``player_halves``, ``momentum``,
``heatmaps``, ``pass_networks``, ``pass_network_nodes`` or
``pass_network_edges``."""

Format = str
"""``ndjson`` (gzipped, line-delimited JSON) or ``parquet``."""

Mode = str
"""``full`` (a snapshot) or ``incremental`` (complete match partitions that
changed). An incremental job needs ``since``."""

Cadence = str
"""``hourly``, ``daily``, ``weekly`` or ``monthly``, all in UTC."""


def _body(
    dataset: str,
    fmt: Optional[str],
    mode: Optional[str],
    since: Optional[str],
    league: Optional[str],
    season: Optional[str],
    date_from: Optional[str],
    date_to: Optional[str],
) -> dict[str, Any]:
    body: dict[str, Any] = {"dataset": dataset}
    for key, value in (
        ("format", fmt),
        ("mode", mode),
        ("since", since),
        ("league", league),
        ("season", season),
        ("from", date_from),
        ("to", date_to),
    ):
        if value is not None:
            body[key] = value
    return body


def _schedule_body(
    dataset: str,
    fmt: Optional[str],
    mode: Optional[str],
    cadence: str,
    hour_utc: int,
    weekday: Optional[int],
    day_of_month: Optional[int],
    league: Optional[str],
    season: Optional[str],
    date_from: Optional[str],
    date_to: Optional[str],
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "dataset": dataset,
        "cadence": cadence,
        "hour_utc": hour_utc,
    }
    for key, value in (
        ("format", fmt),
        ("mode", mode),
        ("weekday", weekday),
        ("day_of_month", day_of_month),
        ("league", league),
        ("season", season),
        ("from", date_from),
        ("to", date_to),
    ):
        if value is not None:
            body[key] = value
    return body


class Exports(SyncResource):
    def datasets(self) -> ExportDatasets:
        """The exportable datasets and the columns each one contains."""
        return from_dict(ExportDatasets, self._client._get("/exports/datasets"))

    def list(self) -> ExportJobs:
        """The twenty most recent jobs."""
        return from_dict(ExportJobs, self._client._get("/exports"))

    def create(
        self,
        dataset: Dataset,
        *,
        format: Optional[Format] = None,
        mode: Optional[Mode] = None,
        since: Optional[str] = None,
        league: Optional[str] = None,
        season: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> QueuedExport:
        """Queue an export.

        Filters combine freely. ``league`` is an ``l_`` ID, ``season`` is
        ``"2025/2026"`` or ``"2026"``, and the dates are ``YYYY-MM-DD``.
        ``mode="incremental"`` with an RFC 3339 ``since`` sends only complete
        match partitions that changed; replace them by ``match_id``.
        """
        data = self._client._post(
            "/exports",
            _body(dataset, format, mode, since, league, season, date_from, date_to),
        )
        return from_dict(QueuedExport, data)

    def get(self, export_id: str) -> ExportJob:
        """One job, with a signed download URL once it is ready."""
        return from_dict(ExportJob, self._client._get(f"/exports/{export_id}"))

    def delete(self, export_id: str) -> None:
        """Remove the job and the stored file."""
        self._client._delete(f"/exports/{export_id}")

    def schedules(self) -> ExportSchedules:
        """The account's recurring exports, with next slot and cursor."""
        return from_dict(ExportSchedules, self._client._get("/exports/schedules"))

    def create_schedule(
        self,
        dataset: Dataset,
        *,
        cadence: Cadence,
        hour_utc: int,
        format: Optional[Format] = None,
        mode: Optional[Mode] = None,
        weekday: Optional[int] = None,
        day_of_month: Optional[int] = None,
        league: Optional[str] = None,
        season: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> ExportSchedule:
        """Create a recurring export; up to five per account, times in UTC.

        An incremental schedule seeds with a full export, then advances a
        cursor only when a file is published. ``weekday`` is ISO (Monday=1)
        and required for ``weekly``; ``day_of_month`` is 1-28 for ``monthly``.
        """
        data = self._client._post(
            "/exports/schedules",
            _schedule_body(
                dataset,
                format,
                mode,
                cadence,
                hour_utc,
                weekday,
                day_of_month,
                league,
                season,
                date_from,
                date_to,
            ),
        )
        return from_dict(ExportSchedule, data["schedule"])

    def update_schedule(self, schedule_id: str, *, enabled: bool) -> ExportSchedule:
        """Pause or resume a schedule. Resuming recomputes the next slot."""
        data = self._client._patch(f"/exports/schedules/{schedule_id}", {"enabled": enabled})
        return from_dict(ExportSchedule, data["schedule"])

    def delete_schedule(self, schedule_id: str) -> None:
        """Delete a schedule. Jobs it produced stay until they expire."""
        self._client._delete(f"/exports/schedules/{schedule_id}")

    def run_schedule(self, schedule_id: str) -> QueuedExport:
        """Queue one job from a schedule now, without moving its next slot."""
        data = self._client._post(f"/exports/schedules/{schedule_id}/run")
        return from_dict(QueuedExport, data)


class AsyncExports(AsyncResource):
    async def datasets(self) -> ExportDatasets:
        return from_dict(ExportDatasets, await self._client._get("/exports/datasets"))

    async def list(self) -> ExportJobs:
        return from_dict(ExportJobs, await self._client._get("/exports"))

    async def create(
        self,
        dataset: Dataset,
        *,
        format: Optional[Format] = None,
        mode: Optional[Mode] = None,
        since: Optional[str] = None,
        league: Optional[str] = None,
        season: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> QueuedExport:
        data = await self._client._post(
            "/exports",
            _body(dataset, format, mode, since, league, season, date_from, date_to),
        )
        return from_dict(QueuedExport, data)

    async def get(self, export_id: str) -> ExportJob:
        return from_dict(ExportJob, await self._client._get(f"/exports/{export_id}"))

    async def delete(self, export_id: str) -> None:
        await self._client._delete(f"/exports/{export_id}")

    async def schedules(self) -> ExportSchedules:
        return from_dict(ExportSchedules, await self._client._get("/exports/schedules"))

    async def create_schedule(
        self,
        dataset: Dataset,
        *,
        cadence: Cadence,
        hour_utc: int,
        format: Optional[Format] = None,
        mode: Optional[Mode] = None,
        weekday: Optional[int] = None,
        day_of_month: Optional[int] = None,
        league: Optional[str] = None,
        season: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> ExportSchedule:
        data = await self._client._post(
            "/exports/schedules",
            _schedule_body(
                dataset,
                format,
                mode,
                cadence,
                hour_utc,
                weekday,
                day_of_month,
                league,
                season,
                date_from,
                date_to,
            ),
        )
        return from_dict(ExportSchedule, data["schedule"])

    async def update_schedule(self, schedule_id: str, *, enabled: bool) -> ExportSchedule:
        data = await self._client._patch(f"/exports/schedules/{schedule_id}", {"enabled": enabled})
        return from_dict(ExportSchedule, data["schedule"])

    async def delete_schedule(self, schedule_id: str) -> None:
        await self._client._delete(f"/exports/schedules/{schedule_id}")

    async def run_schedule(self, schedule_id: str) -> QueuedExport:
        data = await self._client._post(f"/exports/schedules/{schedule_id}/run")
        return from_dict(QueuedExport, data)
