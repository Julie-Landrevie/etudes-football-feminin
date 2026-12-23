"""Study 4 — top-quarter test (SCOUTED × SkillCorner method, “SCOUTED Pro: Women’s Football Edition”
report, December 2026), applied to per-90 event statistics.

For each statistic and position group, take the score that only the best 25% of players in the
reference group reach (75th percentile), then count the share of each other group above it.
If the style were just as common, 25% would clear it.
"""
from __future__ import annotations

import pandas as pd

POSITION_GROUPS = ["defence", "midfield", "attack"]


def player_seasons(d: pd.DataFrame, stats: list[str], min_minutes: int = 900) -> pd.DataFrame:
    """One row per player-season: minutes, most frequent position group, per-90 statistics."""
    d = d.dropna(subset=["position_group"])
    agg = (d.groupby(["unit", "group", "season"])
           .agg(minutes=("minutes", "sum"), position_group=("position_group", lambda s: s.mode().iat[0]),
                **{s: (s, "sum") for s in stats})
           .reset_index())
    agg = agg[agg["minutes"] >= min_minutes].copy()
    for s in stats:
        agg[s] = agg[s] / agg["minutes"] * 90
    return agg


def top_quarter_test(agg: pd.DataFrame, stats: list[str], reference: str,
                     groups: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (result by statistic, result by statistic and position group)."""
    ref = agg[agg["group"] == reference]
    rows = []
    for s in stats:
        for p in POSITION_GROUPS:
            threshold = ref[ref["position_group"] == p][s].quantile(0.75)
            r = {"stat": s, "position_group": p, "reference_top25_threshold": threshold}
            for g in groups:
                x = agg[(agg["group"] == g) & (agg["position_group"] == p)][s]
                r[g] = (x > threshold).mean() if len(x) else float("nan")
                r["n_" + g] = len(x)
            rows.append(r)
    by_position = pd.DataFrame(rows)
    tot = []
    for s in stats:
        sub = by_position[by_position["stat"] == s]
        tot.append({"stat": s, **{g: (sub[g] * sub["n_" + g]).sum() / sub["n_" + g].sum() for g in groups}})
    return pd.DataFrame(tot), by_position


top_quarter_test.__test__ = False  # not a pytest test
