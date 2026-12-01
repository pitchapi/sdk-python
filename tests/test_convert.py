"""Unit tests for the from_dict converter and model shapes."""

from pitchapi.models import (
    AdvancedNetworks,
    AdvancedTeams,
    LeaguesList,
    Match,
    MatchHeatmaps,
    Shots,
    from_dict,
)


def test_match_nested_and_nullable():
    m = from_dict(
        Match,
        {
            "id": "m_1",
            "league": {"id": "l_1", "name": "PL"},
            "home_team": {"id": "t_1", "name": "Arsenal"},
            "away_team": {"id": "t_2", "name": "Chelsea"},
            "score_home": 2,
            "score_away": 1,
        },
    )
    assert m.league.name == "PL"
    assert m.home_team.name == "Arsenal"
    assert m.score_home == 2
    # Absent keys default to None / their declared default.
    assert m.stadium is None
    assert m.has_playoff is False


def test_unknown_keys_are_ignored():
    m = from_dict(
        Match,
        {
            "id": "m_1",
            "league": {"id": "l_1", "name": "PL"},
            "home_team": {"id": "t_1", "name": "A"},
            "away_team": {"id": "t_2", "name": "B"},
            "brand_new_server_field": {"nested": True},
        },
    )
    assert m.id == "m_1"


def test_list_nesting():
    s = from_dict(
        Shots,
        {
            "match_id": "m_1",
            "periods": [
                {
                    "period": "FIRST_HALF",
                    "shots": [
                        {
                            "id": "s_1",
                            "player": {"id": "p_1", "name": "Saka"},
                            "team_id": "t_1",
                            "x": 88.0,
                            "y": 40.0,
                            "expected_goals": 0.12,
                            "is_on_target": True,
                            "is_inside_box": True,
                            "shot_type": "RightFoot",
                            "situation": "OpenPlay",
                            "minute": 23,
                            "event_type": "Goal",
                        }
                    ],
                }
            ],
        },
    )
    shot = s.periods[0].shots[0]
    assert shot.player.name == "Saka"
    assert shot.keeper is None
    assert shot.expected_goals == 0.12


def test_reserved_word_from_alias():
    net = from_dict(
        AdvancedNetworks,
        {
            "match_id": "m_1",
            "networks": [
                {
                    "team": {"id": "t_1", "name": "Arsenal"},
                    "window": {"kind": "first_sub", "until_seconds": 3600.0},
                    "centralization": 0.21,
                    "nodes": [
                        {
                            "player": {"id": "p_1", "name": "Saka", "shirt_number": 7},
                            "passes": 30,
                            "passes_received": 25,
                        }
                    ],
                    "edges": [
                        {
                            "from": {"id": "p_1", "name": "Saka"},
                            "to": {"id": "p_2", "name": "Odegaard"},
                            "passes": 9,
                        }
                    ],
                }
            ],
        },
    )
    edge = net.networks[0].edges[0]
    assert edge.from_.name == "Saka"
    assert edge.to.name == "Odegaard"
    assert edge.passes == 9
    # Optional centrality group stays None when absent.
    assert net.networks[0].nodes[0].degree is None


def test_advanced_team_defaults():
    adv = from_dict(
        AdvancedTeams,
        {
            "match_id": "m_1",
            "teams": [
                {
                    "team": {"id": "t_1", "name": "Arsenal"},
                    "actions": 812,
                    "possession_value": None,
                    "defending": {"tackles": 14, "ppda": 9.3},
                }
            ],
        },
    )
    team = adv.teams[0]
    assert team.actions == 812
    assert team.possession_value is None
    assert team.defending.tackles == 14
    assert team.defending.ppda == 9.3
    # A nested object present but partial keeps declared defaults elsewhere.
    assert team.passing.passes == 0


def test_a_dict_where_a_list_belongs_raises_rather_than_iterating_keys():
    """The failure mode behind the 0.1.1 leagues.list bug.

    A dict handed to a List[...] field was iterated as its keys, so a mismatched
    response yielded ["leagues"] instead of an error. It must fail loudly.
    """
    import pytest

    with pytest.raises(TypeError, match="does not match this model"):
        from_dict(LeaguesList, {"leagues": {"leagues": [{"id": "l_1", "name": "PL"}]}})


def test_leagues_list_builds_from_the_real_envelope():
    res = from_dict(
        LeaguesList,
        {"leagues": [{"id": "l_1", "name": "PL", "country_code": "ENG", "is_free": True}]},
    )
    assert len(res.leagues) == 1
    assert res.leagues[0].country_code == "ENG"


def test_match_heatmaps_cells_stay_int_triples():
    """Cells are the one field that is a bare nested list rather than a model.

    from_dict has to walk List[List[int]] without trying to build a dataclass
    out of the inner arrays, and the team grid must keep its null player_id
    distinct from a player grid.
    """
    hm = from_dict(
        MatchHeatmaps,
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
                    "side": "home",
                    "actions": 812,
                    "cells": [[3, 6, 14], [4, 6, 11]],
                }
            ],
            "players": [
                {
                    "player": {"id": "p_1", "name": "Kirian Rodríguez", "shirt_number": 20},
                    "team": {"id": "t_1", "name": "Las Palmas"},
                    "side": "home",
                    "actions": 125,
                    "cells": [[3, 6, 2], [5, 4, 9]],
                }
            ],
        },
    )
    assert hm.grid.frame == "acting_ltr"
    assert hm.grid.length == 16
    assert hm.teams[0].cells == [[3, 6, 14], [4, 6, 11]]
    assert hm.players[0].player.shirt_number == 20
    assert hm.players[0].cells == [[3, 6, 2], [5, 4, 9]]
    assert hm.players[0].actions == 125
    # side is what makes a match view possible: both grids are in their own
    # attacking frame, so one of them has to be mirrored to share a pitch.
    assert hm.teams[0].side == "home"
    assert hm.players[0].side == "home"


def test_match_heatmaps_empty_collections():
    """A rated match with nothing to report still returns arrays, not null."""
    hm = from_dict(
        MatchHeatmaps,
        {
            "match_id": "m_1",
            "grid": {
                "length": 16,
                "width": 12,
                "frame": "acting_ltr",
                "cell_length_m": 6.5625,
                "cell_width_m": 5.6667,
            },
            "teams": [],
            "players": [],
        },
    )
    assert hm.teams == []
    assert hm.players == []
