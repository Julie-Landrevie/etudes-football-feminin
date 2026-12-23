import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from studies.set_pieces import bootstrap_share, prepare, shares, summary  # noqa: E402
from studies.data import extract_shots  # noqa: E402


def shot(match, pattern, xg, outcome="Off T", stype="Open Play", period=1, rank=5, rx=None):
    if rx is None and pattern != "Regular Play":
        rx = 110.0
    return {"match_id": match, "period": period, "minute": 10, "team": "A", "play_pattern": pattern,
            "shot_type": stype, "outcome": outcome, "body_part": "Right Foot", "xg": xg,
            "rank_in_possession": rank, "restart_x": rx}


def base():
    return pd.DataFrame([
        shot(1, "Regular Play", 0.3, "Goal"),
        shot(1, "From Corner", 0.1, rank=2),
        shot(1, "From Corner", 0.2, "Goal", rank=8),          # corner, outside the strict window
        shot(1, "Regular Play", 0.79, "Goal", stype="Penalty"),  # excluded
        shot(2, "From Throw In", 0.1, rank=1, rx=30.0),       # throw-in in own half
        shot(2, "From Free Kick", 0.1, "Goal", stype="Free Kick", rank=1),  # direct free kick
        shot(2, "Regular Play", 0.2),
        shot(2, "Regular Play", 0.9, "Goal", period=5),        # shoot-out, excluded
    ])


def test_penalties_and_shootouts_excluded():
    d = prepare(base())
    assert len(d) == 6
    assert (d["shot_type"] != "Penalty").all() and (d["period"] != 5).all()


def test_xg_shot_and_goal_shares():
    d = prepare(base())
    s = shares(d, "set_piece")
    assert s["xg_share"] == pytest.approx(0.5 / 1.0)      # 0.1+0.2+0.1+0.1 out of 1.0
    assert s["shot_share"] == pytest.approx(4 / 6)
    assert s["goal_share"] == pytest.approx(2 / 3)


def test_no_throw_in_and_strict():
    d = prepare(base())
    assert shares(d, "set_piece_no_throw_in")["xg_share"] == pytest.approx(0.4)
    assert shares(d, "set_piece_strict")["xg_share"] == pytest.approx(0.3)   # the corner at rank 8 drops out


def test_bootstrap_brackets_estimate():
    d = prepare(pd.concat([base().assign(match_id=base()["match_id"] + 10 * k) for k in range(30)]))
    est, lo, hi = bootstrap_share(d, "set_piece", "xg", n_boot=300)
    assert est == pytest.approx(0.5)
    assert lo <= est <= hi
    assert hi - lo < 0.2


def test_summary_direct_free_kick_detail():
    s = summary(prepare(base()), n_boot=50)
    assert s["direct_share_of_free_kick_xg"] == pytest.approx(1.0)
    assert s["matches"] == 2 and s["shots"] == 6 and s["goals"] == 3


def test_extract_shots_rank_in_possession():
    team, opp = {"id": 1, "name": "A"}, {"id": 2, "name": "B"}
    ev = [
        {"id": "a", "type": {"name": "Pass"}, "possession": 3, "possession_team": team, "team": team},
        {"id": "b", "type": {"name": "Ball Receipt*"}, "possession": 3, "possession_team": team, "team": team},
        {"id": "c", "type": {"name": "Pressure"}, "possession": 3, "possession_team": team, "team": opp},
        {"id": "d", "type": {"name": "Shot"}, "possession": 3, "possession_team": team, "team": team,
         "period": 1, "minute": 4, "play_pattern": {"name": "From Corner"},
         "shot": {"type": {"name": "Open Play"}, "outcome": {"name": "Goal"},
                  "body_part": {"name": "Head"}, "statsbomb_xg": 0.12}},
    ]
    s = extract_shots(ev)
    assert len(s) == 1
    assert s[0]["rank_in_possession"] == 2   # pass then shot; ball receipt and opponent pressure not counted
    assert s[0]["xg"] == pytest.approx(0.12) and s[0]["outcome"] == "Goal"


def test_opponent_half():
    d = prepare(base())
    assert shares(d, "set_piece_opp_half")["xg_share"] == pytest.approx(0.4)   # the throw-in at x = 30 drops out


def test_extract_shots_restart_location():
    team = {"id": 1, "name": "A"}
    ev = [
        {"id": "a", "type": {"name": "Pass"}, "possession": 7, "possession_team": team, "team": team,
         "location": [118.0, 0.5], "pass": {"type": {"name": "Corner"}}},
        {"id": "b", "type": {"name": "Shot"}, "possession": 7, "possession_team": team, "team": team,
         "period": 1, "minute": 9, "play_pattern": {"name": "From Corner"},
         "shot": {"type": {"name": "Open Play"}, "outcome": {"name": "Saved"}, "statsbomb_xg": 0.05}},
    ]
    assert extract_shots(ev)[0]["restart_x"] == pytest.approx(118.0)


def test_direct_free_kick_without_a_pass():
    team = {"id": 1, "name": "A"}
    ev = [{"id": "a", "type": {"name": "Shot"}, "possession": 4, "possession_team": team, "team": team,
           "location": [95.0, 40.0], "period": 2, "minute": 70, "play_pattern": {"name": "From Free Kick"},
           "shot": {"type": {"name": "Free Kick"}, "outcome": {"name": "Goal"}, "statsbomb_xg": 0.07}}]
    s = extract_shots(ev)[0]
    assert s["restart_x"] == pytest.approx(95.0) and s["rank_in_possession"] == 1
