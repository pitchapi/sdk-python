"""Webhook and export resource tests: paths, methods, bodies, models."""

import httpx

from pitchapi import PitchAPI


def make_client(handler, **kwargs):
    transport = httpx.MockTransport(handler)
    http = httpx.Client(transport=transport, headers={"X-API-KEY": "pk_test_x"})
    return PitchAPI(api_key="pk_test_x", _http_client=http, **kwargs)


def test_event_types_and_list():
    seen = []

    def handler(request):
        seen.append((request.method, request.url.path))
        if request.url.path.endswith("/event-types"):
            return httpx.Response(
                200,
                json={
                    "data": {
                        "event_types": [{"type": "match.finished", "description": "Full time."}]
                    }
                },
            )
        return httpx.Response(
            200,
            json={
                "data": {
                    "endpoints": [
                        {
                            "id": "wh_R2mQ7d",
                            "url": "https://example.com/hook",
                            "events": ["match.finished"],
                            "active": True,
                            "consecutive_failures": 0,
                            "created_at": "2026-11-28T12:00:00Z",
                        }
                    ]
                }
            },
        )

    client = make_client(handler)
    types = client.webhooks.event_types()
    assert types.event_types[0].type == "match.finished"

    endpoints = client.webhooks.list()
    assert endpoints.endpoints[0].id == "wh_R2mQ7d"
    assert endpoints.endpoints[0].secret is None
    assert seen == [
        ("GET", "/v1/webhook-endpoints/event-types"),
        ("GET", "/v1/webhook-endpoints"),
    ]


def test_create_posts_the_body_and_returns_the_secret():
    captured = {}

    def handler(request):
        captured["method"] = request.method
        captured["body"] = request.read().decode()
        return httpx.Response(
            201,
            json={
                "data": {
                    "id": "wh_R2mQ7d",
                    "url": "https://example.com/hook",
                    "events": ["match.finished"],
                    "active": True,
                    "consecutive_failures": 0,
                    "created_at": "2026-11-28T12:00:00Z",
                    "secret": "whsec_x",
                }
            },
        )

    client = make_client(handler)
    created = client.webhooks.create("https://example.com/hook", ["match.finished"])

    assert created.secret == "whsec_x"
    assert captured["method"] == "POST"
    assert '"url":"https://example.com/hook"' in captured["body"]
    assert '"events":["match.finished"]' in captured["body"]


def test_update_sends_only_the_named_fields():
    captured = {}

    def handler(request):
        captured["method"] = request.method
        captured["body"] = request.read().decode()
        return httpx.Response(
            200,
            json={
                "data": {
                    "id": "wh_R2mQ7d",
                    "url": "https://example.com/hook",
                    "events": ["match.finished"],
                    "active": False,
                    "consecutive_failures": 0,
                    "created_at": "2026-11-28T12:00:00Z",
                }
            },
        )

    client = make_client(handler)
    endpoint = client.webhooks.update("wh_R2mQ7d", active=False)

    assert endpoint.active is False
    assert captured["method"] == "PATCH"
    assert captured["body"] == '{"active":false}'


def test_delete_accepts_204():
    def handler(request):
        assert request.method == "DELETE"
        return httpx.Response(204)

    client = make_client(handler)
    assert client.webhooks.delete("wh_R2mQ7d") is None


def test_exports_are_queued_then_polled():
    calls = []

    def handler(request):
        calls.append((request.method, request.url.path))
        if request.method == "POST":
            return httpx.Response(
                202,
                json={
                    "data": {
                        "job": {
                            "id": "ex_T4nV8s",
                            "dataset": "shots",
                            "format": "parquet",
                            "status": "queued",
                            "created_at": "2026-11-28T12:00:00Z",
                        },
                        "queue_note": "poll",
                    }
                },
            )
        return httpx.Response(
            200,
            json={
                "data": {
                    "id": "ex_T4nV8s",
                    "dataset": "shots",
                    "format": "parquet",
                    "status": "ready",
                    "created_at": "2026-11-28T12:00:00Z",
                    "download_url": "https://r2/x",
                    "row_count": 10,
                }
            },
        )

    client = make_client(handler)
    queued = client.exports.create("shots", format="parquet", season="2025/2026")
    assert queued.job.status == "queued"

    ready = client.exports.get("ex_T4nV8s")
    assert ready.status == "ready"
    assert ready.download_url == "https://r2/x"
    assert ready.row_count == 10

    assert calls == [
        ("POST", "/v1/exports"),
        ("GET", "/v1/exports/ex_T4nV8s"),
    ]


def test_datasets_model():
    def handler(request):
        return httpx.Response(
            200,
            json={
                "data": {
                    "datasets": [
                        {
                            "name": "matches",
                            "description": "One row per match.",
                            "columns": ["id", "season"],
                        }
                    ],
                    "formats": ["ndjson", "parquet"],
                }
            },
        )

    client = make_client(handler)
    datasets = client.exports.datasets()
    assert datasets.datasets[0].name == "matches"
    assert datasets.formats == ["ndjson", "parquet"]
