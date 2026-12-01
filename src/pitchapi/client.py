"""Synchronous and asynchronous entry-point clients.

Both wrap an :mod:`httpx` client and share every policy decision through
:mod:`pitchapi._transport`. Resource namespaces hang off each instance:

    >>> from pitchapi import PitchAPI
    >>> client = PitchAPI(api_key="pk_live_...")
    >>> match = client.matches.get("m_4DP2fy")

Prefer a context manager (or call :meth:`close` / :meth:`aclose`) so the
underlying connection pool is released.
"""

from __future__ import annotations

import asyncio
import os
import time
from typing import Any, Optional

import httpx

from . import resources
from ._transport import (
    API_PREFIX,
    DEFAULT_BASE_URL,
    backoff_seconds,
    build_headers,
    parse_retry_after,
    should_retry,
    unwrap,
)
from .errors import APIConnectionError

_ENV_API_KEY = "PITCHAPI_API_KEY"
_ENV_BASE_URL = "PITCHAPI_BASE_URL"


def _resolve_api_key(api_key: Optional[str]) -> str:
    key = api_key or os.environ.get(_ENV_API_KEY)
    if not key:
        raise ValueError(
            "an API key is required: pass api_key=... or set the "
            f"{_ENV_API_KEY} environment variable"
        )
    return key


def _resolve_base_url(base_url: Optional[str]) -> str:
    return (base_url or os.environ.get(_ENV_BASE_URL) or DEFAULT_BASE_URL).rstrip("/")


def _decode_json(response: httpx.Response) -> Any:
    try:
        return response.json()
    except ValueError:
        return None


class PitchAPI:
    """Synchronous PitchAPI client.

    Args:
        api_key: A ``pk_live_`` / ``pk_test_`` key. Falls back to the
            ``PITCHAPI_API_KEY`` environment variable.
        base_url: Override the API host (mainly for testing / self-hosting).
        timeout: Per-request timeout in seconds.
        max_retries: How many times to replay a request on 429/5xx and network
            errors. ``0`` disables retries.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: float = 30.0,
        max_retries: int = 2,
        _http_client: Optional[httpx.Client] = None,
    ) -> None:
        self._api_key = _resolve_api_key(api_key)
        self._base_url = _resolve_base_url(base_url)
        self._max_retries = max_retries
        self._http = _http_client or httpx.Client(
            timeout=timeout, headers=build_headers(self._api_key)
        )

        self.matches = resources.Matches(self)
        self.leagues = resources.Leagues(self)
        self.teams = resources.Teams(self)
        self.players = resources.Players(self)
        self.date = resources.Date(self)
        self.webhooks = resources.Webhooks(self)
        self.exports = resources.Exports(self)

    # ── transport ──────────────────────────────────────────
    def _get(self, path: str, params: Optional[dict[str, str]] = None) -> Any:
        return self._request("GET", path, params=params)

    def _post(self, path: str, json_body: Optional[dict[str, Any]] = None) -> Any:
        return self._request("POST", path, json_body=json_body, replayable=False)

    def _patch(self, path: str, json_body: Optional[dict[str, Any]] = None) -> Any:
        return self._request("PATCH", path, json_body=json_body)

    def _delete(self, path: str) -> Any:
        return self._request("DELETE", path)

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[dict[str, str]] = None,
        json_body: Optional[dict[str, Any]] = None,
        replayable: bool = True,
    ) -> Any:
        url = self._base_url + API_PREFIX + path
        attempt = 0
        while True:
            try:
                response = self._http.request(method, url, params=params, json=json_body)
            except httpx.RequestError as exc:
                if replayable and attempt < self._max_retries:
                    time.sleep(backoff_seconds(attempt, None))
                    attempt += 1
                    continue
                raise APIConnectionError(f"request failed: {exc}") from exc

            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After"))
            if should_retry(status, attempt, self._max_retries, replayable):
                time.sleep(backoff_seconds(attempt, retry_after))
                attempt += 1
                continue

            request_id = response.headers.get("X-Request-ID")
            return unwrap(status, _decode_json(response), request_id, retry_after)

    # ── lifecycle ──────────────────────────────────────────
    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "PitchAPI":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


class AsyncPitchAPI:
    """Asynchronous PitchAPI client — the async twin of :class:`PitchAPI`."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: float = 30.0,
        max_retries: int = 2,
        _http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        self._api_key = _resolve_api_key(api_key)
        self._base_url = _resolve_base_url(base_url)
        self._max_retries = max_retries
        self._http = _http_client or httpx.AsyncClient(
            timeout=timeout, headers=build_headers(self._api_key)
        )

        self.matches = resources.AsyncMatches(self)
        self.leagues = resources.AsyncLeagues(self)
        self.teams = resources.AsyncTeams(self)
        self.players = resources.AsyncPlayers(self)
        self.date = resources.AsyncDate(self)
        self.webhooks = resources.AsyncWebhooks(self)
        self.exports = resources.AsyncExports(self)

    async def _get(self, path: str, params: Optional[dict[str, str]] = None) -> Any:
        return await self._request("GET", path, params=params)

    async def _post(self, path: str, json_body: Optional[dict[str, Any]] = None) -> Any:
        return await self._request("POST", path, json_body=json_body, replayable=False)

    async def _patch(self, path: str, json_body: Optional[dict[str, Any]] = None) -> Any:
        return await self._request("PATCH", path, json_body=json_body)

    async def _delete(self, path: str) -> Any:
        return await self._request("DELETE", path)

    async def _request(
        self,
        method: str,
        path: str,
        params: Optional[dict[str, str]] = None,
        json_body: Optional[dict[str, Any]] = None,
        replayable: bool = True,
    ) -> Any:
        url = self._base_url + API_PREFIX + path
        attempt = 0
        while True:
            try:
                response = await self._http.request(method, url, params=params, json=json_body)
            except httpx.RequestError as exc:
                if replayable and attempt < self._max_retries:
                    await asyncio.sleep(backoff_seconds(attempt, None))
                    attempt += 1
                    continue
                raise APIConnectionError(f"request failed: {exc}") from exc

            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After"))
            if should_retry(status, attempt, self._max_retries, replayable):
                await asyncio.sleep(backoff_seconds(attempt, retry_after))
                attempt += 1
                continue

            request_id = response.headers.get("X-Request-ID")
            return unwrap(status, _decode_json(response), request_id, retry_after)

    async def aclose(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> "AsyncPitchAPI":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.aclose()
