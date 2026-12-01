"""Transport-level helpers shared by the sync and async clients.

Keeping envelope handling, error mapping, and the retry policy here means the
two clients differ only in how they run the HTTP call itself, not in how they
interpret the result.
"""

from __future__ import annotations

import random
from typing import Any, Optional

from . import __version__
from .errors import (
    PitchAPIError,
    RateLimitError,
    ServerError,
    exception_for_code,
)

DEFAULT_BASE_URL = "https://api.pitchapi.dev"
API_PREFIX = "/v1"

# Statuses that a GET may safely be replayed on. Everything else (400/401/403/
# 404) is a deterministic client error and is surfaced immediately.
_RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})


def user_agent() -> str:
    return f"pitchapi-python/{__version__}"


def build_headers(api_key: str, extra: Optional[dict[str, str]] = None) -> dict[str, str]:
    headers = {
        "X-API-KEY": api_key,
        "Accept": "application/json",
        "User-Agent": user_agent(),
    }
    if extra:
        headers.update(extra)
    return headers


def should_retry(status: int, attempt: int, max_retries: int, replayable: bool = True) -> bool:
    """Whether the request may be sent again.

    ``replayable`` is False for POST: creating a webhook endpoint twice is two
    endpoints, so a POST is replayed only on 429, where the server has
    explicitly asked for it.
    """
    if attempt >= max_retries:
        return False
    if status == 429:
        return True
    return replayable and status in _RETRY_STATUSES


def backoff_seconds(attempt: int, retry_after: Optional[int]) -> float:
    """Delay before the next attempt.

    Honours a server-provided ``Retry-After`` exactly; otherwise falls back to
    exponential backoff with full jitter so retried clients do not synchronise.
    """
    if retry_after is not None and retry_after >= 0:
        return float(retry_after)
    base = min(2.0**attempt, 8.0)
    return random.uniform(0.0, base)


def parse_retry_after(value: Optional[str]) -> Optional[int]:
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def unwrap(status: int, payload: Any, request_id: Optional[str], retry_after: Optional[int]) -> Any:
    """Return the ``data`` object on success, or raise the mapped exception.

    ``payload`` is the already-decoded JSON body, or ``None`` when the body was
    absent or not JSON (which is itself an error for this API).
    """
    if 200 <= status < 300:
        # 204 is the documented answer for a delete.
        if status == 204:
            return None
        if isinstance(payload, dict) and "data" in payload:
            return payload["data"]
        # A 2xx without the envelope should not happen; surface it rather than
        # hand back a shape the models cannot parse.
        raise PitchAPIError(
            "malformed success response: missing 'data' envelope",
            status_code=status,
            request_id=request_id,
        )

    code: Optional[str] = None
    message = f"HTTP {status}"
    if isinstance(payload, dict):
        err = payload.get("error")
        if isinstance(err, dict):
            code = err.get("code")
            message = err.get("message", message)

    exc_cls = exception_for_code(code, status)
    if exc_cls is RateLimitError:
        raise RateLimitError(
            message, retry_after=retry_after, code=code, status_code=status, request_id=request_id
        )
    if exc_cls is ServerError and code is None:
        message = f"server error (HTTP {status})"
    raise exc_cls(message, code=code, status_code=status, request_id=request_id)
