"""Exception hierarchy for the PitchAPI SDK.

Every error the API returns carries a stable ``error.code`` string in its
envelope. Exceptions are mapped from that code first and the HTTP status second,
so callers can branch on a semantic type rather than parsing status numbers.
"""

from __future__ import annotations

from typing import Optional


class PitchAPIError(Exception):
    """Base class for every error raised by the SDK.

    Attributes:
        message: Human-readable description from the API (or the SDK).
        code: The stable ``error.code`` string, when the failure came from the
            API envelope. ``None`` for transport-level failures.
        status_code: The HTTP status, when there was a response.
        request_id: The ``X-Request-ID`` echoed by the API, useful in support.
    """

    def __init__(
        self,
        message: str,
        *,
        code: Optional[str] = None,
        status_code: Optional[int] = None,
        request_id: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.request_id = request_id

    def __str__(self) -> str:
        parts = [self.message]
        if self.code:
            parts.append(f"code={self.code}")
        if self.status_code:
            parts.append(f"status={self.status_code}")
        if self.request_id:
            parts.append(f"request_id={self.request_id}")
        return " ".join(parts) if len(parts) == 1 else f"{parts[0]} ({', '.join(parts[1:])})"


class APIConnectionError(PitchAPIError):
    """The request never produced a response (network error, timeout, DNS)."""


class InvalidParameterError(PitchAPIError):
    """400 INVALID_PARAMETER — a malformed ID, date, or season."""


class AuthError(PitchAPIError):
    """401 UNAUTHORIZED — the API key is missing, malformed, or revoked."""


class SubscriptionSuspendedError(PitchAPIError):
    """403 SUBSCRIPTION_SUSPENDED — the account's subscription is not active."""


class PlanUpgradeRequiredError(PitchAPIError):
    """403 PLAN_UPGRADE_REQUIRED — the resource is not on the account's plan.

    A season older than the free window (the current season and the one before
    it), a competition not served on the free tier, or a feature such as
    webhooks, bulk exports or the live push stream. The message names the season
    that was refused and the oldest one that is free.
    """


class NotFoundError(PitchAPIError):
    """404 — the resource does not exist, or its analytics or halves are unavailable.

    ``code`` distinguishes ``RESOURCE_NOT_FOUND`` from ``ANALYTICS_UNAVAILABLE``
    and ``HALVES_UNAVAILABLE``.
    """


class RateLimitError(PitchAPIError):
    """429 RATE_LIMIT_EXCEEDED — the per-user fair-use ceiling was hit.

    ``retry_after`` is the number of seconds the API asked the client to wait,
    taken from the ``Retry-After`` header. ``None`` if the header was absent.
    """

    def __init__(
        self, message: str, *, retry_after: Optional[int] = None, **kwargs: object
    ) -> None:
        super().__init__(message, **kwargs)  # type: ignore[arg-type]
        self.retry_after = retry_after


class ServerError(PitchAPIError):
    """5xx — the API failed to serve the request."""


# Maps the API's stable error.code onto an exception class. HTTP status is the
# fallback when a code is absent or unrecognised (see _transport.raise_for).
_CODE_MAP = {
    "INVALID_PARAMETER": InvalidParameterError,
    "UNAUTHORIZED": AuthError,
    "SUBSCRIPTION_SUSPENDED": SubscriptionSuspendedError,
    "PLAN_UPGRADE_REQUIRED": PlanUpgradeRequiredError,
    "RESOURCE_NOT_FOUND": NotFoundError,
    "ANALYTICS_UNAVAILABLE": NotFoundError,
    "HALVES_UNAVAILABLE": NotFoundError,
    "RATE_LIMIT_EXCEEDED": RateLimitError,
    "INTERNAL_SERVER_ERROR": ServerError,
}


def exception_for_code(code: Optional[str], status_code: int) -> type[PitchAPIError]:
    """Pick the exception class for an error response.

    Prefers the semantic ``code``; falls back to a coarse mapping by HTTP status
    so an unrecognised code still lands on a sensible type.
    """
    if code and code in _CODE_MAP:
        return _CODE_MAP[code]
    if status_code == 400:
        return InvalidParameterError
    if status_code == 401:
        return AuthError
    if status_code == 403:
        return PlanUpgradeRequiredError
    if status_code == 404:
        return NotFoundError
    if status_code == 429:
        return RateLimitError
    if status_code >= 500:
        return ServerError
    return PitchAPIError
