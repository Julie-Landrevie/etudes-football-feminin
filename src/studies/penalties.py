"""Study 3 — Penalties: where, with which foot, and how often are they scored?

StatsBomb coordinates: 120 × 80 pitch, attacking towards x = 120, y = 0 on the
shooter’s left. The goal runs from y = 36 to y = 44 and from z = 0 to z = 2.67.
Zones (seen by the shooter): thirds of the goal in width (left, centre, right)
× two halves in height (low, high). A shot outside the posts is “off target”.
For a saved shot, StatsBomb records the point where the keeper touches the ball:
an approximation of the zone aimed at.
Natural side: for a right-footed player, her left (she opens up her foot); for a
left-footed player, her right.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

POST_LEFT, POST_RIGHT, BAR = 36.0, 44.0, 8 / 3
WIDTHS = [POST_LEFT + (POST_RIGHT - POST_LEFT) / 3, POST_LEFT + 2 * (POST_RIGHT - POST_LEFT) / 3]


def side(y: float) -> str | None:
    if y is None or (isinstance(y, float) and math.isnan(y)):
        return None
    if y < POST_LEFT or y > POST_RIGHT:
        return "off target"
    return "left" if y < WIDTHS[0] else ("centre" if y <= WIDTHS[1] else "right")


def height(z: float) -> str | None:
    if z is None or (isinstance(z, float) and math.isnan(z)):
        return None
    return "low" if z < BAR / 2 else "high"


def natural(side_: str | None, foot: str | None) -> str | None:
    """Natural side, opposite side or centre, given the kicking foot."""
    if side_ in (None, "off target") or foot not in ("Right Foot", "Left Foot"):
        return None
    if side_ == "centre":
        return "centre"
    nat = "left" if foot == "Right Foot" else "right"
    return "natural" if side_ == nat else "opposite"


def prepare(shots: pd.DataFrame) -> pd.DataFrame:
    p = shots[shots["shot_type"] == "Penalty"].copy()
    p["goal"] = (p["outcome"] == "Goal").astype(int)
    p["shootout"] = p["period"] == 5
    p["side"] = p["end_y"].map(side)
    p["height"] = p["end_z"].map(height)
    p["zone"] = np.where(p["side"] == "off target", "off target",
                         p["side"].fillna("?") + " " + p["height"].fillna("?"))
    p["side_by_foot"] = [natural(s, f) for s, f in zip(p["side"], p["body_part"])]
    return p


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float, float]:
    """Proportion and Wilson interval (suited to small samples)."""
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    ph = k / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return ph, c - h, c + h


def diff_ci(k1: int, n1: int, k2: int, n2: int, z: float = 1.96) -> tuple[float, float, float]:
    """Difference between two proportions, Newcombe interval (combined Wilson intervals)."""
    p1, l1, u1 = wilson(k1, n1, z)
    p2, l2, u2 = wilson(k2, n2, z)
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def n_per_group(p1: float, p2: float, alpha_z: float = 1.96, power_z: float = 0.8416) -> int:
    """Penalties needed per group to detect the gap p1 − p2
    (two-sided 5% test, 80% power)."""
    pb = (p1 + p2) / 2
    num = (alpha_z * math.sqrt(2 * pb * (1 - pb)) + power_z * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / (p1 - p2) ** 2)


def rate_table(p: pd.DataFrame, by: str) -> pd.DataFrame:
    rows = []
    for k, g in p.groupby(by):
        r, lo, hi = wilson(int(g["goal"].sum()), len(g))
        rows.append({by: k, "penalties": len(g), "share": len(g) / len(p), "conversion": r, "ci_low": lo, "ci_high": hi})
    return pd.DataFrame(rows)


def direction_rules(g: pd.DataFrame) -> dict:
    """Share of on-target penalties whose direction (left, centre, right) a simple rule guesses.

    This is the “baseline to beat” for any prediction model: chance (1/3), guessing in proportion
    to the usual distribution (sum of squared shares), and “always the most common side”.
    Sides are seen by the shooter: her left is the keeper’s right.
    """
    c = g[g["side"].isin(["left", "centre", "right"])]["side"].value_counts()
    n = int(c.sum())
    shares = c / n
    return {"on_target": n, "chance": 1 / 3, "proportional": float((shares ** 2).sum()),
            "always_most_common": float(shares.max()), "most_common_side": str(shares.idxmax())}
