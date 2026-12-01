"""PitchAPI — Python SDK for the PitchAPI football-data API.

Example:
    from pitchapi import PitchAPI

    with PitchAPI(api_key="pk_live_...") as client:
        for m in client.date.get("2026-08-27").matches:
            print(m.home_team.name, m.score_home, "-", m.score_away, m.away_team.name)
"""

from __future__ import annotations

__version__ = "0.1.8"

from . import models
from .client import AsyncPitchAPI, PitchAPI
from .errors import (
    APIConnectionError,
    AuthError,
    InvalidParameterError,
    NotFoundError,
    PitchAPIError,
    PlanUpgradeRequiredError,
    RateLimitError,
    ServerError,
    SubscriptionSuspendedError,
)

__all__ = [
    "__version__",
    "PitchAPI",
    "AsyncPitchAPI",
    "models",
    # errors
    "PitchAPIError",
    "APIConnectionError",
    "InvalidParameterError",
    "AuthError",
    "SubscriptionSuspendedError",
    "PlanUpgradeRequiredError",
    "NotFoundError",
    "RateLimitError",
    "ServerError",
]
