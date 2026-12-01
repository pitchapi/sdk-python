"""The ``/date`` namespace — the per-day match index."""

from __future__ import annotations

import datetime
from typing import Optional

from ..models import DateMatches, from_dict
from ._base import AsyncResource, MatchStatus, SyncResource, format_date, query


class Date(SyncResource):
    def get(
        self,
        date: "str | datetime.date",
        *,
        status: Optional[MatchStatus] = None,
    ) -> DateMatches:
        """All matches on a given day.

        ``date`` may be a ``datetime.date`` / ``datetime.datetime`` or a string
        already in ``YYYY-MM-DD`` form.

        ``status`` picks which fixtures come back: ``"played"`` (the API's
        default), ``"upcoming"``, or ``"all"``. An upcoming fixture carries a
        kickoff ``time_utc`` and a ``status`` but no score yet.
        """
        data = self._client._get(f"/date/{format_date(date)}", params=query(status=status))
        return from_dict(DateMatches, data)


class AsyncDate(AsyncResource):
    async def get(
        self,
        date: "str | datetime.date",
        *,
        status: Optional[MatchStatus] = None,
    ) -> DateMatches:
        data = await self._client._get(f"/date/{format_date(date)}", params=query(status=status))
        return from_dict(DateMatches, data)
