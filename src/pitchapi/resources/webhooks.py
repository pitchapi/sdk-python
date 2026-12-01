"""The ``/webhook-endpoints`` namespace — outbound webhooks.

Included in the Pro and Data plans. A delivery is a signed POST whose body is
``{"id", "type", "created_at", "api_version", "data"}``, with a
``X-PitchAPI-Signature`` header of ``t=<unix>,v1=<hex>`` over
``"<timestamp>.<body>"``.
"""

from __future__ import annotations

from typing import Any, List, Optional

from ..models import from_dict
from ..models.webhook import (
    Redelivery,
    WebhookDeliveries,
    WebhookEndpoint,
    WebhookEndpoints,
    WebhookEventTypes,
    WebhookSecret,
)
from ._base import AsyncResource, SyncResource

EventName = str
"""One of ``match.finished``, ``match.lineups`` or ``match.status``."""


class Webhooks(SyncResource):
    def event_types(self) -> WebhookEventTypes:
        """The events the API emits, with what each one means."""
        return from_dict(WebhookEventTypes, self._client._get("/webhook-endpoints/event-types"))

    def list(self) -> WebhookEndpoints:
        """Every endpoint on the account, with its health."""
        return from_dict(WebhookEndpoints, self._client._get("/webhook-endpoints"))

    def create(
        self,
        url: str,
        events: List[EventName],
        *,
        description: Optional[str] = None,
    ) -> WebhookEndpoint:
        """Register a URL. The response carries the signing secret once.

        The URL must be HTTPS and publicly routable: loopback, private ranges
        and link-local addresses are rejected, and redirects are never
        followed at delivery time.
        """
        body: dict[str, Any] = {"url": url, "events": events}
        if description is not None:
            body["description"] = description
        return from_dict(WebhookEndpoint, self._client._post("/webhook-endpoints", body))

    def get(self, endpoint_id: str) -> WebhookEndpoint:
        return from_dict(WebhookEndpoint, self._client._get(f"/webhook-endpoints/{endpoint_id}"))

    def update(
        self,
        endpoint_id: str,
        *,
        url: Optional[str] = None,
        description: Optional[str] = None,
        events: Optional[List[EventName]] = None,
        active: Optional[bool] = None,
    ) -> WebhookEndpoint:
        """Change the URL, description, events or active flag.

        Setting ``active=True`` clears the endpoint's failure count.
        """
        body = {
            k: v
            for k, v in {
                "url": url,
                "description": description,
                "events": events,
                "active": active,
            }.items()
            if v is not None
        }
        return from_dict(
            WebhookEndpoint, self._client._patch(f"/webhook-endpoints/{endpoint_id}", body)
        )

    def delete(self, endpoint_id: str) -> None:
        """Remove the endpoint and its delivery history."""
        self._client._delete(f"/webhook-endpoints/{endpoint_id}")

    def rotate_secret(self, endpoint_id: str) -> WebhookSecret:
        """Issue a new signing secret. The old one stops verifying at once."""
        return from_dict(
            WebhookSecret, self._client._post(f"/webhook-endpoints/{endpoint_id}/secret", {})
        )

    def deliveries(self, endpoint_id: str) -> WebhookDeliveries:
        """The last 50 delivery attempts, with the status code each one got."""
        return from_dict(
            WebhookDeliveries,
            self._client._get(f"/webhook-endpoints/{endpoint_id}/deliveries"),
        )

    def redeliver(self, endpoint_id: str, delivery_id: str) -> Redelivery:
        """Queue one delivery for another attempt now."""
        return from_dict(
            Redelivery,
            self._client._post(
                f"/webhook-endpoints/{endpoint_id}/deliveries/{delivery_id}/redeliver", {}
            ),
        )


class AsyncWebhooks(AsyncResource):
    async def event_types(self) -> WebhookEventTypes:
        return from_dict(
            WebhookEventTypes, await self._client._get("/webhook-endpoints/event-types")
        )

    async def list(self) -> WebhookEndpoints:
        return from_dict(WebhookEndpoints, await self._client._get("/webhook-endpoints"))

    async def create(
        self,
        url: str,
        events: List[EventName],
        *,
        description: Optional[str] = None,
    ) -> WebhookEndpoint:
        body: dict[str, Any] = {"url": url, "events": events}
        if description is not None:
            body["description"] = description
        return from_dict(WebhookEndpoint, await self._client._post("/webhook-endpoints", body))

    async def get(self, endpoint_id: str) -> WebhookEndpoint:
        return from_dict(
            WebhookEndpoint, await self._client._get(f"/webhook-endpoints/{endpoint_id}")
        )

    async def update(
        self,
        endpoint_id: str,
        *,
        url: Optional[str] = None,
        description: Optional[str] = None,
        events: Optional[List[EventName]] = None,
        active: Optional[bool] = None,
    ) -> WebhookEndpoint:
        body = {
            k: v
            for k, v in {
                "url": url,
                "description": description,
                "events": events,
                "active": active,
            }.items()
            if v is not None
        }
        return from_dict(
            WebhookEndpoint,
            await self._client._patch(f"/webhook-endpoints/{endpoint_id}", body),
        )

    async def delete(self, endpoint_id: str) -> None:
        await self._client._delete(f"/webhook-endpoints/{endpoint_id}")

    async def rotate_secret(self, endpoint_id: str) -> WebhookSecret:
        return from_dict(
            WebhookSecret,
            await self._client._post(f"/webhook-endpoints/{endpoint_id}/secret", {}),
        )

    async def deliveries(self, endpoint_id: str) -> WebhookDeliveries:
        return from_dict(
            WebhookDeliveries,
            await self._client._get(f"/webhook-endpoints/{endpoint_id}/deliveries"),
        )

    async def redeliver(self, endpoint_id: str, delivery_id: str) -> Redelivery:
        return from_dict(
            Redelivery,
            await self._client._post(
                f"/webhook-endpoints/{endpoint_id}/deliveries/{delivery_id}/redeliver", {}
            ),
        )
