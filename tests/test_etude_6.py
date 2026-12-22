"""Tests de l'étude 6 (style des ligues), sur données synthétiques."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from etudes.style import comptes_match, lettre, part_ligue  # noqa: E402


def _e(i, typ, equipe, t, x=50, poss=1, poss_eq="A", **k):
    return {"index": i, "period": 1, "timestamp": f"00:00:{t:02d}.000", "type": {"name": typ}, "team": {"name": equipe},
            "possession": poss, "possession_team": {"name": poss_eq}, "play_pattern": {"name": "Regular Play"},
            "location": [x, 40], **k}


def test_comptes_match():
    ev = [_e(0, "Starting XI", "A", 0), _e(1, "Starting XI", "B", 0),
          _e(2, "Pass", "A", 0, x=90, **{"pass": {"length": 40, "angle": 0.1, "cross": True}}),
          _e(3, "Pass", "A", 6, x=50, **{"pass": {"length": 10, "angle": 3.0}}),
          _e(4, "Pass", "A", 6, x=50, **{"pass": {"length": 60, "angle": 0.0, "type": {"name": "Corner"}}}),
          _e(5, "Carry", "A", 6, x=50, carry={"end_location": [60, 40]}),
          _e(6, "Carry", "A", 12, x=60, carry={"end_location": [50, 40]}),      # vers l'arrière : 0
          _e(7, "Pressure", "B", 12, x=85), _e(8, "Pressure", "B", 12, x=30),
          _e(9, "Pass", "B", 20, poss=2, poss_eq="B", **{"pass": {"length": 10, "angle": 0.0}})]
    r = comptes_match(ev)
    assert r["A"]["long"] == (1, 2) and r["A"]["avant"] == (1, 2)      # le corner ne compte pas
    assert r["A"]["centres"] == (100, 1)
    assert r["A"]["conduites"][0] == pytest.approx(9.144) and r["A"]["conduites"][1] == pytest.approx(0.2)
    assert r["B"]["pressing_haut"] == (1, 2)
    assert r["B"]["pressions"] == (2, pytest.approx(0.2))              # rapporté à la possession de A


def test_lettre_et_part_ligue():
    assert [lettre(0.6, .1, 1), lettre(0.3, .1, .5), lettre(-0.3, -.5, -.1), lettre(-0.6, -1, -.1)] == list("ABCD")
    assert lettre(0.6, -.1, 1.2) == "="
    assert part_ligue([1, 2, 3, 1, 2, 3], list("aaabbb")) == 0
    assert part_ligue([1, 1.1, 0.9, 9, 9.1, 8.9], list("aaabbb")) > 0.95
