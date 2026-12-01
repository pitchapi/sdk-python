"""Transport and error-mapping tests.

These use httpx's built-in MockTransport (no network, no extra test deps) wired
in through the client's ``_http_client`` seam.
"""

import asyncio
import datetime
import json

import httpx
import pytest

from pitchapi import (
    AsyncPitchAPI,
    AuthError,
    InvalidParameterError,
    NotFoundError,
    PitchAPI,
    PlanUpgradeRequiredError,
    RateLimitError,
)


def make_client(handler, **kwargs):
    transport = httpx.MockTransport(handler)
    http = httpx.Client(transport=transport, headers={"X-API-KEY": "pk_test_x"})
    return PitchAPI(api_key="pk_test_x", _http_client=http, **kwargs)


def ok(data, headers=None):
    return httpx.Response(200, json={"data": data}, headers=headers)


def err(status, code, message, headers=None):
    return httpx.Response(
        status, json={"error": {"code": code, "message": message}}, headers=headers
    )


# ── success paths ──────────────────────────────────────────


def test_get_match_unwraps_envelope_and_builds_model():
    def handler(request):
        assert request.url.path == "/v1/matches/m_1"
        assert request.headers["X-API-KEY"] == "pk_test_x"
        return ok(
            {
                "id": "m_1",
                "league": {"id": "l_1", "name": "PL"},
                "home_team": {"id": "t_1", "name": "Arsenal"},
                "away_team": {"id": "t_2", "name": "Chelsea"},
                "score_home": 2,
                "score_away": 1,
            }
        )

    client = make_client(handler)
    match = client.matches.get("m_1")
    assert match.home_team.name == "Arsenal"
    assert match.score_home == 2


def test_live_snapshot_builds_the_nested_shapes():
    def handler(request):
        assert request.url.path == "/v1/matches/m_1/live"
        return ok(
            {
                "match_id": "m_1",
                "status": "started",
                "live": True,
                "score_home": 1,
                "score_away": 0,
                "home_team": {"id": "t_1", "name": "Arsenal"},
                "away_team": {"id": "t_2", "name": "Chelsea"},
                "clock": {
                    "period": "2H",
                    "minute": 67,
                    "added": 0,
                    "display": "67'",
                    "elapsed_seconds": 4032,
                },
                "lineups": {
                    "home": {
                        "formation": "4-3-3",
                        "confirmed": True,
                        "starters": [
                            {
                                "player_id": "p_1",
                                "name": "B. Saka",
                                "status": "on_pitch",
                                "stats": [
                                    {
                                        "key": "goals",
                                        "title": "Goals",
                                        "type": "integer",
                                        "value": 1,
                                    }
                                ],
                            }
                        ],
                        "subs": [],
                    },
                    "away": {
                        "formation": "4-2-3-1",
                        "confirmed": False,
                        "starters": [],
                        "subs": [],
                    },
                },
                "events": [
                    {"type": "goal", "minute": 22, "added": 0, "player": {"name": "B. Saka"}}
                ],
                "stats": [
                    {
                        "group": "Top stats",
                        "key": "BallPossesion",
                        "title": "Ball possession",
                        "home": "54",
                        "away": "46",
                        "format_type": "integer",
                    }
                ],
                "stats_halves": {"first": [], "second": []},
                "fetched_at": "2026-11-08T16:38:12Z",
                "age_seconds": 4,
                "stale": False,
            }
        )

    client = make_client(handler)
    snap = client.matches.live("m_1")
    assert snap.clock.display == "67'"
    assert snap.lineups.home.starters[0].stats[0].key == "goals"
    assert snap.lineups.away.confirmed is False
    assert snap.events[0].player.name == "B. Saka"
    assert snap.stats_halves is not None and snap.stats_halves.first == []


def test_players_list_endpoint_returns_list():
    """`stats` is a list of labelled groups, not a flat mapping.

    The mock asserted a flat dict until a live call showed otherwise; the
    converter passed it through untouched because the field was typed Dict.
    """

    def handler(request):
        assert request.url.path == "/v1/matches/m_1/players"
        return ok(
            [
                {
                    "player": {"id": "p_1", "name": "Saka"},
                    "team_id": "t_1",
                    "stats": [
                        {
                            "key": "top_stats",
                            "title": "Top stats",
                            "stats": {
                                "Goals": {"key": "goals", "stat": {"type": "integer", "value": 1}},
                                "Accurate passes": {
                                    "key": "accurate_passes",
                                    "stat": {
                                        "type": "fractionWithPercentage",
                                        "value": 9,
                                        "total": 21,
                                    },
                                },
                            },
                        }
                    ],
                },
                {"player": {"id": "p_2", "name": "Rice"}, "team_id": "t_1", "stats": []},
            ]
        )

    client = make_client(handler)
    players = client.matches.players("m_1")
    assert len(players) == 2

    group = players[0].stats[0]
    assert group.key == "top_stats"
    # Keyed by display label, but the stable identifier is on the entry.
    goals = group.stats["Goals"]
    assert goals.key == "goals"
    assert goals.stat is not None
    assert goals.stat.type == "integer"
    assert goals.stat.value == 1
    # Only fraction types carry a denominator.
    assert group.stats["Accurate passes"].stat.total == 21
    assert goals.stat.total is None
    assert players[1].stats == []


def test_league_matches_forwards_season_param():
    def handler(request):
        assert request.url.path == "/v1/leagues/l_1/matches"
        assert request.url.params.get("season") == "2025/2026"
        return ok({"league": {"id": "l_1", "name": "PL", "season": "2025/2026"}, "matches": []})

    client = make_client(handler)
    res = client.leagues.matches("l_1", season="2025/2026")
    assert res.league.season == "2025/2026"


def test_leagues_list_reads_the_leagues_envelope():
    """`data` is an object keyed by `leagues`, not a bare array.

    This test asserted the bare-array shape until a live call proved otherwise:
    the converter, handed a dict where it expected a list, iterated the dict's
    keys and produced `["leagues"]` rather than failing.
    """

    def handler(request):
        assert request.url.path == "/v1/leagues"
        return ok(
            {"leagues": [{"id": "l_1", "name": "PL", "country_code": "ENG", "is_free": True}]}
        )

    client = make_client(handler)
    res = client.leagues.list()
    assert len(res.leagues) == 1
    assert res.leagues[0].name == "PL"
    assert res.leagues[0].is_free is True


# ── error mapping ──────────────────────────────────────────


def test_404_maps_to_not_found_with_code():
    client = make_client(lambda r: err(404, "RESOURCE_NOT_FOUND", "match not found"))
    with pytest.raises(NotFoundError) as exc:
        client.matches.get("m_missing")
    assert exc.value.code == "RESOURCE_NOT_FOUND"
    assert exc.value.status_code == 404


def test_analytics_unavailable_maps_to_not_found():
    client = make_client(lambda r: err(404, "ANALYTICS_UNAVAILABLE", "no analytics"))
    with pytest.raises(NotFoundError) as exc:
        client.matches.advanced("m_1")
    assert exc.value.code == "ANALYTICS_UNAVAILABLE"


def test_403_plan_upgrade_required():
    client = make_client(lambda r: err(403, "PLAN_UPGRADE_REQUIRED", "Pro plan"))
    with pytest.raises(PlanUpgradeRequiredError):
        client.matches.get("m_1")


def test_401_unauthorized():
    client = make_client(lambda r: err(401, "UNAUTHORIZED", "invalid API key"))
    with pytest.raises(AuthError):
        client.matches.get("m_1")


def test_request_id_is_surfaced():
    client = make_client(
        lambda r: err(404, "RESOURCE_NOT_FOUND", "nope", headers={"X-Request-ID": "req_abc"})
    )
    with pytest.raises(NotFoundError) as exc:
        client.matches.get("m_1")
    assert exc.value.request_id == "req_abc"


# ── retry behaviour ────────────────────────────────────────


def test_429_retries_then_succeeds_and_reads_retry_after():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            return err(429, "RATE_LIMIT_EXCEEDED", "slow down", headers={"Retry-After": "0"})
        return ok({"id": "t_1", "name": "Arsenal"})

    client = make_client(handler, max_retries=2)
    team = client.teams.get("t_1")
    assert team.name == "Arsenal"
    assert calls["n"] == 2


def test_429_exhausts_retries_and_raises_with_retry_after():
    def handler(request):
        return err(429, "RATE_LIMIT_EXCEEDED", "slow down", headers={"Retry-After": "0"})

    client = make_client(handler, max_retries=1)
    with pytest.raises(RateLimitError) as exc:
        client.teams.get("t_1")
    assert exc.value.retry_after == 0


# ── async parity ───────────────────────────────────────────


def test_async_client_parity():
    async def run():
        def handler(request):
            assert request.url.path == "/v1/date/2026-08-27"
            return ok(
                {
                    "date": "2026-08-27",
                    "matches": [
                        {
                            "id": "m_1",
                            "league": {"id": "l_1", "name": "PL"},
                            "home_team": {"id": "t_1", "name": "A"},
                            "away_team": {"id": "t_2", "name": "B"},
                        }
                    ],
                }
            )

        http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        client = AsyncPitchAPI(api_key="pk_test_x", _http_client=http)
        res = await client.date.get("2026-08-27")
        await client.aclose()
        return res

    res = asyncio.run(run())
    assert res.date == "2026-08-27"
    assert res.matches[0].home_team.name == "A"


def test_missing_api_key_raises():
    import os

    saved = os.environ.pop("PITCHAPI_API_KEY", None)
    try:
        with pytest.raises(ValueError):
            PitchAPI()
    finally:
        if saved is not None:
            os.environ["PITCHAPI_API_KEY"] = saved


# ── status filter (upcoming fixtures) ──────────────────────


def test_date_forwards_status_param():
    def handler(request):
        assert request.url.path == "/v1/date/2026-09-01"
        assert request.url.params.get("status") == "upcoming"
        return ok(
            {
                "date": "2026-09-01",
                "matches": [
                    {
                        "id": "m_1",
                        "league": {"id": "l_1", "name": "PL"},
                        "home_team": {"id": "t_1", "name": "A"},
                        "away_team": {"id": "t_2", "name": "B"},
                        "time_utc": "2026-09-01T18:30:00Z",
                        "status": "upcoming",
                        "score_home": None,
                        "score_away": None,
                    }
                ],
            }
        )

    client = make_client(handler)
    res = client.date.get("2026-09-01", status="upcoming")
    assert res.matches[0].status == "upcoming"
    assert res.matches[0].time_utc == "2026-09-01T18:30:00Z"
    # An upcoming fixture has no score; the model must surface that as None
    # rather than coercing it to 0.
    assert res.matches[0].score_home is None


def test_status_is_omitted_entirely_when_unset():
    """The API defaults to `played` on an absent key and 400s on an empty one."""

    def handler(request):
        assert "status" not in request.url.params
        assert request.url.query == b""
        return ok({"date": "2026-09-01", "matches": []})

    client = make_client(handler)
    client.date.get("2026-09-01")


def test_date_accepts_a_date_object_with_status():
    def handler(request):
        assert request.url.path == "/v1/date/2026-09-01"
        assert request.url.params.get("status") == "all"
        return ok({"date": "2026-09-01", "matches": []})

    client = make_client(handler)
    client.date.get(datetime.date(2026, 9, 1), status="all")


def test_league_matches_forwards_season_and_status_together():
    def handler(request):
        assert request.url.path == "/v1/leagues/l_1/matches"
        assert request.url.params.get("season") == "2025/2026"
        assert request.url.params.get("status") == "all"
        return ok({"league": {"id": "l_1", "name": "PL", "season": "2025/2026"}, "matches": []})

    client = make_client(handler)
    client.leagues.matches("l_1", season="2025/2026", status="all")


def test_league_matches_sends_status_without_season():
    def handler(request):
        assert "season" not in request.url.params
        assert request.url.params.get("status") == "upcoming"
        return ok({"league": {"id": "l_1", "name": "PL", "season": "2025/2026"}, "matches": []})

    client = make_client(handler)
    client.leagues.matches("l_1", status="upcoming")


def test_invalid_status_surfaces_the_api_error():
    """The SDK forwards `status` rather than validating it, so a bad value is
    the API's 400 mapped onto InvalidParameterError."""
    client = make_client(
        lambda r: err(
            400, "INVALID_PARAMETER", "invalid status, expected one of: played, upcoming, all"
        )
    )
    with pytest.raises(InvalidParameterError):
        client.date.get("2026-09-01", status="bogus")  # type: ignore[arg-type]


def test_async_date_forwards_status():
    async def run():
        def handler(request):
            assert request.url.params.get("status") == "upcoming"
            return ok({"date": "2026-09-01", "matches": []})

        http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        client = AsyncPitchAPI(api_key="pk_test_x", _http_client=http)
        res = await client.date.get("2026-09-01", status="upcoming")
        await client.aclose()
        return res

    assert asyncio.run(run()).date == "2026-09-01"


def test_async_league_matches_forwards_status():
    async def run():
        def handler(request):
            assert request.url.params.get("season") == "2026"
            assert request.url.params.get("status") == "upcoming"
            return ok({"league": {"id": "l_1", "name": "MLS", "season": "2026"}, "matches": []})

        http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        client = AsyncPitchAPI(api_key="pk_test_x", _http_client=http)
        res = await client.leagues.matches("l_1", season="2026", status="upcoming")
        await client.aclose()
        return res

    assert asyncio.run(run()).league.season == "2026"


def test_predicted_lineups_expose_confirmed_flag():
    def handler(request):
        assert request.url.path == "/v1/matches/m_1/lineups"
        return ok(
            {
                "match_id": "m_1",
                "home_team": {"id": "t_1", "name": "A"},
                "away_team": {"id": "t_2", "name": "B"},
                # A predicted side carries lineup_type; the API omits the key
                # entirely once the lineup is confirmed.
                "home": {
                    "formation": "4-3-3",
                    "confirmed": False,
                    "lineup_type": "lastStarting11",
                    "starters": [],
                    "subs": [],
                },
                "away": {"formation": "4-2-3-1", "confirmed": True, "starters": [], "subs": []},
            }
        )

    client = make_client(handler)
    lineups = client.matches.lineups("m_1")
    assert lineups.home.confirmed is False
    assert lineups.home.lineup_type == "lastStarting11"
    assert lineups.away.confirmed is True
    assert lineups.away.lineup_type is None


# Referenced to keep the imports meaningful under linters.
_ = json


def test_heatmaps_hits_the_route_and_builds_the_model():
    def handler(request):
        assert request.url.path == "/v1/matches/m_1/heatmaps"
        return ok(
            {
                "match_id": "m_1",
                "grid": {
                    "length": 16,
                    "width": 12,
                    "frame": "acting_ltr",
                    "cell_length_m": 6.5625,
                    "cell_width_m": 5.6667,
                },
                "teams": [
                    {
                        "team": {"id": "t_1", "name": "Las Palmas"},
                        "actions": 812,
                        "cells": [[3, 6, 14]],
                    }
                ],
                "players": [
                    {
                        "player": {"id": "p_1", "name": "Kirian Rodríguez", "shirt_number": 20},
                        "team": {"id": "t_1", "name": "Las Palmas"},
                        "actions": 125,
                        "cells": [[3, 6, 2], [5, 4, 9]],
                    }
                ],
            }
        )

    hm = make_client(handler).matches.heatmaps("m_1")
    assert hm.grid.frame == "acting_ltr"
    assert hm.teams[0].team.name == "Las Palmas"
    assert hm.players[0].cells == [[3, 6, 2], [5, 4, 9]]


def test_heatmaps_unrated_match_maps_to_not_found():
    """An unrated match answers ANALYTICS_UNAVAILABLE, same as the other
    analytics routes -- the SDK must surface it as NotFoundError, not a crash."""

    def handler(request):
        return err(404, "ANALYTICS_UNAVAILABLE", "no advanced analytics for this match")

    with pytest.raises(NotFoundError) as excinfo:
        make_client(handler).matches.heatmaps("m_1")
    assert excinfo.value.code == "ANALYTICS_UNAVAILABLE"


def test_heatmaps_forwards_the_frame_param():
    """The frame is the server's job, not the caller's: asking for home_ltr has
    to reach the API rather than be applied client-side."""

    def handler(request):
        assert request.url.params.get("frame") == "home_ltr"
        return ok({"match_id": "m_1", "grid": {"frame": "home_ltr"}, "teams": [], "players": []})

    hm = make_client(handler).matches.heatmaps("m_1", frame="home_ltr")
    assert hm.grid.frame == "home_ltr"


def test_heatmaps_omits_the_frame_param_when_unset():
    """Default callers must send no frame at all, so the parameter stays
    invisible to clients written before it existed."""

    def handler(request):
        assert "frame" not in request.url.params
        return ok({"match_id": "m_1", "grid": {"frame": "acting_ltr"}, "teams": [], "players": []})

    assert make_client(handler).matches.heatmaps("m_1").grid.frame == "acting_ltr"


# ── player halves ──────────────────────────────────────────

_HALF_STATS = [
    {
        "key": "top_stats",
        "title": "Top stats",
        "stats": {
            "Minutes played": {
                "key": "minutes_played",
                "stat": {"type": "integer", "value": 45},
            },
            "Accurate passes": {
                "key": "accurate_passes",
                "stat": {"type": "fractionWithPercentage", "value": 9, "total": 12},
            },
        },
    }
]


def test_players_halves_hits_the_route_and_builds_the_model():
    def handler(request):
        assert request.url.path == "/v1/matches/m_1/players/halves"
        return ok(
            {
                "match_id": "m_1",
                "players": [
                    {
                        "player": {"id": "p_1", "name": "E. Haaland"},
                        "team_id": "t_1",
                        "periods": [
                            {"period": "FirstHalf", "stats": _HALF_STATS},
                            {"period": "SecondHalf", "stats": _HALF_STATS},
                        ],
                    },
                    {
                        "player": {"id": "p_2", "name": "Half-time Sub"},
                        "team_id": "t_1",
                        "periods": [{"period": "SecondHalf", "stats": []}],
                    },
                ],
            }
        )

    halves = make_client(handler).matches.players_halves("m_1")
    assert halves.match_id == "m_1"
    assert [p.player.id for p in halves.players] == ["p_1", "p_2"]
    first = halves.players[0].periods[0]
    assert first.period == "FirstHalf"
    assert first.stats[0].stats["Minutes played"].stat.value == 45
    assert first.stats[0].stats["Accurate passes"].stat.total == 12
    assert [p.period for p in halves.players[1].periods] == ["SecondHalf"]


def test_player_halves_hits_the_route_and_builds_the_model():
    def handler(request):
        assert request.url.path == "/v1/matches/m_1/players/p_1/halves"
        return ok(
            {
                "match_id": "m_1",
                "player": {"id": "p_1", "name": "E. Haaland"},
                "team_id": "t_1",
                "periods": [{"period": "FirstHalf", "stats": _HALF_STATS}],
            }
        )

    half = make_client(handler).matches.player_halves("m_1", "p_1")
    assert half.match_id == "m_1"
    assert half.player.name == "E. Haaland"
    assert half.team_id == "t_1"
    assert half.periods[0].stats[0].key == "top_stats"


def test_halves_unavailable_maps_to_not_found():
    """A match without per-half stats answers HALVES_UNAVAILABLE; the SDK must
    surface it as NotFoundError with the code, so a caller can tell it from a
    bad match ID."""

    def handler(request):
        return err(404, "HALVES_UNAVAILABLE", "no per-half player statistics for this match")

    with pytest.raises(NotFoundError) as excinfo:
        make_client(handler).matches.players_halves("m_1")
    assert excinfo.value.code == "HALVES_UNAVAILABLE"
    with pytest.raises(NotFoundError):
        make_client(handler).matches.player_halves("m_1", "p_1")


def test_async_player_halves_parity():
    async def run():
        def handler(request):
            if request.url.path.endswith("/players/halves"):
                return ok({"match_id": "m_1", "players": []})
            assert request.url.path == "/v1/matches/m_1/players/p_1/halves"
            return ok(
                {
                    "match_id": "m_1",
                    "player": {"id": "p_1", "name": "A"},
                    "team_id": "t_1",
                    "periods": [],
                }
            )

        http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        client = AsyncPitchAPI(api_key="pk_test_x", _http_client=http)
        all_halves = await client.matches.players_halves("m_1")
        one = await client.matches.player_halves("m_1", "p_1")
        await client.aclose()
        return all_halves, one

    all_halves, one = asyncio.run(run())
    assert all_halves.players == []
    assert one.player.id == "p_1"
