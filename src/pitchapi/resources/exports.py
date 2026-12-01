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
    QueuedExport,
)
from ._base import AsyncResource, SyncResource

Dataset = str
"""One of ``matches``, ``teams``, ``players``, ``shots``, ``events``,
``lineups``, ``player_stats`` or ``match_stats``."""

Format = str
"""``ndjson`` (gzipped, line-delimited JSON) or ``parquet``."""


def _body(
    dataset: str,
    fmt: Optional[str],
    league: Optional[str],
    season: Optional[str],
    date_from: Optional[str],
    date_to: Optional[str],
) -> dict[str, Any]:
    body: dict[str, Any] = {"dataset": dataset}
    for key, value in (
        ("format", fmt),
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
        league: Optional[str] = None,
        season: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> QueuedExport:
        """Queue an export.

        Filters combine freely. ``league`` is an ``l_`` ID, ``season`` is
        ``"2025/2026"`` or ``"2026"``, and the dates are ``YYYY-MM-DD``.
        """
        data = self._client._post(
            "/exports", _body(dataset, format, league, season, date_from, date_to)
        )
        return from_dict(QueuedExport, data)

    def get(self, export_id: str) -> ExportJob:
        """One job, with a signed download URL once it is ready."""
        return from_dict(ExportJob, self._client._get(f"/exports/{export_id}"))

    def delete(self, export_id: str) -> None:
        """Remove the job and the stored file."""
        self._client._delete(f"/exports/{export_id}")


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
        league: Optional[str] = None,
        season: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> QueuedExport:
        data = await self._client._post(
            "/exports", _body(dataset, format, league, season, date_from, date_to)
        )
        return from_dict(QueuedExport, data)

    async def get(self, export_id: str) -> ExportJob:
        return from_dict(ExportJob, await self._client._get(f"/exports/{export_id}"))

    async def delete(self, export_id: str) -> None:
        await self._client._delete(f"/exports/{export_id}")
