import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from studies.penalties import direction_rules  # noqa: E402
from studies.phases import counter_B, match_rows, third  # noqa: E402
from studies.top_quarter import player_seasons, top_quarter_test  # noqa: E402


def test_penalty_baseline_to_beat():
    g = pd.DataFrame({"side": ["left"] * 6 + ["right"] * 3 + ["centre"] + ["off target"]})
    r = direction_rules(g)
    assert r["on_target"] == 10
    assert r["always_most_common"] == pytest.approx(0.6) and r["most_common_side"] == "left"
    assert r["proportional"] == pytest.approx(0.36 + 0.09 + 0.01)


def test_top_quarter_same_distribution_gives_25_percent():
    rows = []
    for group in ["ref", "other"]:
        for i in range(100):
            rows.append({"unit": f"{group}{i}", "group": group, "season": "s", "position_group": "midfield",
                         "minutes": 900, "pressures": float(i)})
    agg = player_seasons(pd.DataFrame(rows), ["pressures"])
    tot, by_position = top_quarter_test(agg, ["pressures"], "ref", ["other"])
    assert tot.loc[0, "other"] == pytest.approx(0.25, abs=0.01)
    assert by_position.loc[by_position.position_group == "midfield", "n_other"].iat[0] == 100


def test_player_seasons_per_90_and_minutes_threshold():
    d = pd.DataFrame({"unit": ["a", "a", "b"], "group": "g", "season": "s", "position_group": "defence",
                      "minutes": [450, 450, 300], "tackles": [3, 3, 9]})
    agg = player_seasons(d, ["tackles"])
    assert list(agg["unit"]) == ["a"] and agg["tackles"].iat[0] == pytest.approx(6 / 900 * 90)


def _ev(i, t, x, team="A", typ="Pass", poss=1, pattern="Regular Play"):
    return {"index": i, "period": 1, "timestamp": f"00:00:{t:06.3f}", "location": [x, 40],
            "team": {"name": team}, "possession_team": {"name": team}, "possession": poss,
            "play_pattern": {"name": pattern}, "type": {"name": typ}}


def test_phases_and_counter_attack():
    assert third(10) == "Build-up" and third(60) == "Progression" and third(100) == "Creation"
    fast = [_ev(1, 0, 30), _ev(2, 5, 70), _ev(3, 9, 95)]
    slow = [_ev(1, 0, 30), _ev(2, 10, 70), _ev(3, 20, 95)]
    assert counter_B(fast) and not counter_B(slow)
    acc = match_rows(slow)
    assert acc[("A", "B", "Overall")][0] == 3
    assert acc[("A", "B", "Build-up")][1] == pytest.approx(10.0)   # time capped at 10 s
