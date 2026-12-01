"""Base classes tying a resource namespace to its client.

A resource never touches HTTP directly: it builds a path, hands it to the
client's ``_get`` (which owns headers, retries, and envelope unwrapping), and
converts the returned ``data`` into models. The sync and async variants differ
only in whether that call is awaited.
"""

from __future__ import annotations

import datetime
from typing import TYPE_CHECKING, Literal, Optional

if TYPE_CHECKING:
    from ..client import AsyncPitchAPI, PitchAPI

MatchStatus = Literal["played", "upcoming", "all"]
"""Which fixtures a match listing should return.

Mirrors the API's ``status`` query parameter: ``played`` (the API's default)
returns only matches that have kicked off, ``upcoming`` only future fixtures,
and ``all`` both.
"""


def format_date(value: "str | datetime.date") -> str:
    """Accept a ``date``/``datetime`` or an already-formatted ``YYYY-MM-DD``."""
    if isinstance(value, datetime.date):  # datetime.datetime is a subclass
        return value.strftime("%Y-%m-%d")
    return value


def query(**params: Optional[str]) -> Optional[dict[str, str]]:
    """Build a query string from the parameters that were actually given.

    An unset parameter has to be left out of the request entirely rather than
    sent empty: the API applies its own default (``status=played``, the latest
    season with data) only when the key is absent, and rejects an empty
    ``status`` as invalid.
    """
    given = {k: v for k, v in params.items() if v is not None}
    return given or None


class SyncResource:
    def __init__(self, client: "PitchAPI") -> None:
        self._client = client


class AsyncResource:
    def __init__(self, client: "AsyncPitchAPI") -> None:
        self._client = client
