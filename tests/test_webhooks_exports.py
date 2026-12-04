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


def test_incremental_export_sends_mode_and_since():
    captured = {}

    def handler(request):
        captured["body"] = request.read().decode()
        return httpx.Response(
            202,
            json={
                "data": {
                    "job": {
                        "id": "ex_T4nV8s",
                        "dataset": "shots",
                        "format": "parquet",
                        "mode": "incremental",
                        "status": "queued",
                        "created_at": "2026-12-04T00:00:00Z",
                        "window_start": "2026-12-03T00:00:00Z",
                        "window_end": "2026-12-04T00:00:00Z",
                    }
                }
            },
        )

    client = make_client(handler)
    queued = client.exports.create(
        "shots", format="parquet", mode="incremental", since="2026-12-03T00:00:00Z"
    )
    assert queued.job.mode == "incremental"
    assert queued.job.window_start == "2026-12-03T00:00:00Z"
    import json

    body = json.loads(captured["body"])
    assert body["mode"] == "incremental"
    assert body["since"] == "2026-12-03T00:00:00Z"


def test_export_schedules_crud():
    calls = []

    def handler(request):
        calls.append((request.method, request.url.path, request.read().decode()))
        if request.method == "POST" and request.url.path == "/v1/exports/schedules":
            return httpx.Response(
                201,
                json={
                    "data": {
                        "schedule": {
                            "id": "es_T4nV8s",
                            "dataset": "shots",
                            "format": "parquet",
                            "mode": "incremental",
                            "cadence": "daily",
                            "hour_utc": 3,
                            "enabled": True,
                            "cursor_at": None,
                            "next_run_at": "2026-12-05T03:00:00Z",
                            "created_at": "2026-12-04T00:00:00Z",
                            "updated_at": "2026-12-04T00:00:00Z",
                        }
                    }
                },
            )
        if request.method == "GET":
            return httpx.Response(
                200,
                json={
                    "data": {
                        "schedules": [
                            {
                                "id": "es_T4nV8s",
                                "dataset": "shots",
                                "format": "parquet",
                                "mode": "incremental",
                                "cadence": "daily",
                                "hour_utc": 3,
                                "enabled": True,
                                "next_run_at": "2026-12-05T03:00:00Z",
                                "created_at": "2026-12-04T00:00:00Z",
                                "updated_at": "2026-12-04T00:00:00Z",
                            }
                        ]
                    }
                },
            )
        if request.method == "PATCH":
            return httpx.Response(
                200,
                json={
                    "data": {
                        "schedule": {
                            "id": "es_T4nV8s",
                            "dataset": "shots",
                            "format": "parquet",
                            "mode": "incremental",
                            "cadence": "daily",
                            "hour_utc": 3,
                            "enabled": False,
                            "next_run_at": "2026-12-05T03:00:00Z",
                            "created_at": "2026-12-04T00:00:00Z",
                            "updated_at": "2026-12-04T00:00:00Z",
                        }
                    }
                },
            )
        if request.method == "DELETE":
            return httpx.Response(204)
        return httpx.Response(
            202,
            json={
                "data": {
                    "job": {
                        "id": "ex_Q1pR6z",
                        "dataset": "shots",
                        "format": "parquet",
                        "status": "queued",
                        "created_at": "2026-12-04T00:00:00Z",
                    }
                }
            },
        )

    client = make_client(handler)
    created = client.exports.create_schedule("shots", format="parquet", cadence="daily", hour_utc=3)
    assert created.id == "es_T4nV8s"
    assert created.mode == "incremental"

    listed = client.exports.schedules()
    assert listed.schedules[0].cursor_at is None

    updated = client.exports.update_schedule("es_T4nV8s", enabled=False)
    assert updated.enabled is False

    run = client.exports.run_schedule("es_T4nV8s")
    assert run.job.status == "queued"

    client.exports.delete_schedule("es_T4nV8s")

    assert [c[0] for c in calls] == ["POST", "GET", "PATCH", "POST", "DELETE"]
    assert calls[2][1] == "/v1/exports/schedules/es_T4nV8s"
    assert calls[3][1] == "/v1/exports/schedules/es_T4nV8s/run"
    import json

    assert json.loads(calls[2][2])["enabled"] is False
