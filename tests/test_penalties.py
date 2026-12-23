import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from studies.penalties import diff_ci, height, n_per_group, natural, prepare, side, wilson  # noqa: E402


def test_goal_zones():
    assert side(36.5) == "left" and side(40.0) == "centre" and side(43.9) == "right"
    assert side(35.0) == "off target" and side(45.0) == "off target"
    assert height(0.3) == "low" and height(2.0) == "high"


def test_natural_side_by_foot():
    assert natural("left", "Right Foot") == "natural"
    assert natural("right", "Right Foot") == "opposite"
    assert natural("right", "Left Foot") == "natural"
    assert natural("centre", "Left Foot") == "centre"
    assert natural("off target", "Right Foot") is None


def test_wilson_known_values():
    p, lo, hi = wilson(8, 10)
    assert p == pytest.approx(0.8)
    assert lo == pytest.approx(0.4902, abs=1e-3) and hi == pytest.approx(0.9433, abs=1e-3)
    assert wilson(0, 5)[1] == pytest.approx(0.0, abs=1e-9)   # never negative


def test_gap_and_power():
    d, lo, hi = diff_ci(75, 100, 75, 100)
    assert d == pytest.approx(0.0) and lo < 0 < hi
    # detecting 75% against 80% takes more than 1,000 penalties per group
    assert 1000 < n_per_group(0.75, 0.80) < 1200


def test_prepare_splits_match_and_shootout():
    s = pd.DataFrame([
        {"shot_type": "Penalty", "outcome": "Goal", "period": 2, "end_y": 37.0, "end_z": 0.4, "body_part": "Right Foot"},
        {"shot_type": "Penalty", "outcome": "Saved", "period": 5, "end_y": 42.0, "end_z": 2.0, "body_part": "Left Foot"},
        {"shot_type": "Penalty", "outcome": "Off T", "period": 1, "end_y": 46.0, "end_z": 1.0, "body_part": "Right Foot"},
        {"shot_type": "Open Play", "outcome": "Goal", "period": 1, "end_y": 40.0, "end_z": 0.5, "body_part": "Head"},
    ])
    p = prepare(s)
    assert len(p) == 3
    assert list(p["zone"]) == ["left low", "right high", "off target"]
    assert list(p["shootout"]) == [False, True, False]
    assert list(p["side_by_foot"][:2]) == ["natural", "natural"] and pd.isna(p["side_by_foot"].iloc[2])
