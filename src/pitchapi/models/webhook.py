"""Response models for the ``/webhook-endpoints`` namespace.

Every field is optional-tolerant: an unknown key is ignored and a missing key
defaults to ``None``, so a server-side addition never breaks an older client.
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class WebhookEventType:
    """One event the API emits."""

    type: str
    description: str


@dataclass
class WebhookEventTypes:
    event_types: List[WebhookEventType]


@dataclass
class WebhookEndpoint:
    """A registered delivery URL.

    ``secret`` is present only in the response that creates or rotates it.
    """

    id: str
    url: str
    events: List[str]
    active: bool
    consecutive_failures: int
    created_at: str
    description: Optional[str] = None
    disabled_at: Optional[str] = None
    secret: Optional[str] = None


@dataclass
class WebhookEndpoints:
    endpoints: List[WebhookEndpoint]


@dataclass
class WebhookDelivery:
    """One delivery attempt."""

    id: str
    event_type: str
    status: str
    attempts: int
    created_at: str
    last_status_code: Optional[int] = None
    last_error: Optional[str] = None
    delivered_at: Optional[str] = None


@dataclass
class WebhookDeliveries:
    deliveries: List[WebhookDelivery]


@dataclass
class WebhookSecret:
    secret: str


@dataclass
class Redelivery:
    queued: bool
