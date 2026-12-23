"""Tests for study 7 (big stadium), on synthetic data."""
import sys
from datetime import date as day
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from studies import stadium as S  # noqa: E402
from studies.wikipedia import grid, matches, clean  # noqa: E402

PAGE = """==Competitions==
===Women's Super League===
{{football box collapsible
| date = 1 October 2023
| team1 = [[Arsenal W.F.C.|Arsenal]]
| score = 0\u20131 <ref>{{cite web|url=x|title=2\u20132}}</ref>
| team2 = [[Liverpool F.C. Women|Liverpool]]
| goals2 = *[[Miri Taylor|Taylor]] {{goal|48}}
| stadium = [[Emirates Stadium]]
| attendance = 54,115
}}
===FA Cup===
{{Football box|date={{Start date|2024|1|14|df=y}}|team1=Arsenal|score=5\u20131|team2=Watford|stadium=Meadow Park|attendance=}}
"""


def test_match_boxes():
    a, b = matches(PAGE)
    assert (a["date"], a["home"], a["away"]) == (day(2023, 10, 1), "Arsenal", "Liverpool")
    assert (a["home_goals"], a["away_goals"], a["stadium"], a["attendance"]) == (0, 1, "Emirates Stadium", 54115)
    assert a["section"].endswith("Women's Super League") and b["section"].endswith("FA Cup")
    assert b["date"] == day(2024, 1, 14) and b["attendance"] is None


def test_grid_score_inside_a_link():
    t = "| match_ARS_CHE = [[Arsenal F.C.\u2013Chelsea F.C. rivalry|4\u20131]]\n| match_ARS_BHA = 5\u20130<ref>x 9\u20139</ref>\n| match_ARS_TOT = \n"
    assert grid(t) == {("ARS", "CHE"): (4, 1), ("ARS", "BHA"): (5, 0)}


def test_clean():
    assert clean("'''[[A|B]]''' {{small|c}}<ref name=x/>") == "B c"


def _box(page, score, stadium, att, **k):
    return {"season": 2023, "page": page, "date": day(2023, 10, 1), "home": "Arsenal", "away": "Liverpool",
            "home_goals": score[0], "away_goals": score[1], "stadium": stadium, "attendance": att, **k}


def test_consolidate_home_club_page_first():
    f = pd.DataFrame([_box("2023\u201324 Liverpool F.C. Women season", (0, 1), "Meadow Park", 3000),
                      _box("2023\u201324 Arsenal W.F.C. season", (0, 1), "Emirates Stadium", 54115),
                      _box("2023\u201324 Liverpool F.C. Women season", (3, 3), "Meadow Park", 10)])   # another competition
    d = S.consolidate(f, {2023: {("Arsenal", "Liverpool"): (0, 1)}})
    r = d.iloc[0]
    assert len(d) == 1 and r.boxes == 2 and r.stadium == "Emirates Stadium" and r.attendance == 54115 and r.big and r.stadiums_differ


def test_big_stadium_depends_on_date():
    assert S.is_big("Everton", 2024, "Goodison Park") and not S.is_big("Everton", 2025, "Goodison Park")
    assert S.stadium("Amex Stadium") == "Falmer Stadium" and not S.is_big("Chelsea", 2023, "Emirates Stadium")


def _league(multiplier, bonus, seed=0):
    """Clubs of known strength; the big stadium is kept for big opponents, as in real life."""
    rng, rows = np.random.default_rng(seed), []
    clubs = [f"C{i}" for i in range(12)]
    for s in S.SEASONS:
        for i, a in enumerate(clubs):
            for j, b in enumerate(clubs):
                if a == b:
                    continue
                g = j >= 8 and i < 8 and rng.random() < 0.6
                rows.append({"season": s, "home": a, "away": b, "date": day(2023, 10, 1), "stadium": "G" if g else "P", "big": g,
                             "attendance": 2000 * (1 + i / 10) * (1 + j / 10) * (multiplier if g else 1) * np.exp(rng.normal(0, 0.2)),
                             "home_goals": 5 + (i - j) * 0.3 + 0.3 + (bonus if g else 0) + rng.normal(0, 1), "away_goals": 5.0})
    return pd.DataFrame(rows)


def test_recovers_effects_despite_fixture_choice():
    d = _league(4, 0)
    t, r = S.stands_effect(d), S.pitch_effect(d)
    assert t["low"] < 4 < t["high"] and t["effect"] == pytest.approx(4, rel=0.1)
    assert r["usual_advantage"]["effect"] == pytest.approx(0.3, abs=0.15) and abs(r["big"]["effect"]) < 0.35
    x = d[S.mixed(d)].assign(e=d.home_goals - d.away_goals).groupby("big").e.mean()
    assert x[True] < x[False] - 1          # the raw comparison gets it wrong


def test_excludes_closed_doors_and_current_season():
    d = _league(4, 0)
    fake = d[d.season == 2023].assign(attendance=1.0)
    e = pd.concat([d, fake.assign(season=2020), fake.assign(season=2026)])
    assert S.stands_effect(e) == S.stands_effect(d)
