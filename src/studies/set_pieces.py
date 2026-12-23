"""Study 2 — What share of xG comes from set pieces?

Definitions (set before looking at the results):
- penalties (shot type “Penalty”) and shoot-outs (period 5) are excluded;
- a shot comes from a set piece if its possession started with a corner, a free
  kick or a throw-in (StatsBomb `play_pattern`);
- “no throw-ins” version: corners and free kicks only;
- strict window: the shot is one of the team’s first 3 on-ball actions in the
  possession (otherwise, a goal scored 20 seconds after a cleared corner would
  count as a “corner”);
- “opponent’s half” version: the restart (corner, free kick, throw-in) that opens
  the possession is taken in the opponent’s half (x ≥ 60 on a 120 × 80 StatsBomb
  pitch). This is the definition closest to what a staff calls an “attacking set
  piece”;
- detail: direct free kick (shot type “Free Kick”) and direct corner (shot type
  “Corner”).
95% confidence interval: bootstrap over matches (matches are drawn with
replacement, not shots, because shots from the same match are not independent).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

SET_PIECES = {"From Corner": "corner", "From Free Kick": "free_kick", "From Throw In": "throw_in"}
STRICT_ACTIONS = 3
HALF_X = 60


def prepare(shots: pd.DataFrame) -> pd.DataFrame:
    """Filter the shots and add the categories."""
    d = shots[(shots["shot_type"] != "Penalty") & (shots["period"] != 5)].copy()
    d["goal"] = (d["outcome"] == "Goal").astype(int)
    d["origin"] = d["play_pattern"].map(SET_PIECES).fillna("open_play")
    d["set_piece"] = d["origin"] != "open_play"
    d["set_piece_no_throw_in"] = d["origin"].isin(["corner", "free_kick"])
    strict = d["rank_in_possession"].notna() & (d["rank_in_possession"] <= STRICT_ACTIONS)
    d["set_piece_strict"] = d["set_piece"] & strict
    rx = d["restart_x"] if "restart_x" in d else pd.Series(np.nan, index=d.index)
    d["set_piece_opp_half"] = d["set_piece"] & (rx >= HALF_X)
    d["direct_free_kick"] = d["shot_type"] == "Free Kick"
    d["direct_corner"] = d["shot_type"] == "Corner"
    return d


def shares(d: pd.DataFrame, flag: str = "set_piece") -> dict:
    """Share of xG, shots and goals carried by `flag`."""
    xg = d["xg"].sum()
    goals = d["goal"].sum()
    return {
        "xg_share": d.loc[d[flag], "xg"].sum() / xg if xg > 0 else np.nan,
        "shot_share": d[flag].mean() if len(d) else np.nan,
        "goal_share": d.loc[d[flag], "goal"].sum() / goals if goals > 0 else np.nan,
    }


def bootstrap_share(d: pd.DataFrame, flag: str = "set_piece", value: str = "xg",
                    n_boot: int = 1000, seed: int = 1) -> tuple[float, float, float]:
    """Share of `value` (xg or goal) carried by `flag`, with a 95% CI from a bootstrap
    over matches. Returns (estimate, lower bound, upper bound)."""
    g = d.groupby("match_id").apply(
        lambda x: pd.Series({"num": x.loc[x[flag], value].sum(), "den": x[value].sum()}),
        include_groups=False)
    num, den = g["num"].to_numpy(), g["den"].to_numpy()
    est = num.sum() / den.sum() if den.sum() > 0 else np.nan
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), size=(n_boot, len(g)))
    bn, bd = num[idx].sum(axis=1), den[idx].sum(axis=1)
    boot = np.where(bd > 0, bn / np.where(bd > 0, bd, 1), np.nan)
    lo, hi = np.nanpercentile(boot, [2.5, 97.5])
    return float(est), float(lo), float(hi)


def summary(d: pd.DataFrame, n_boot: int = 1000) -> dict:
    """Full summary for a group of matches (a competition, or several together)."""
    out = {"matches": d["match_id"].nunique(), "shots": len(d), "goals": int(d["goal"].sum()),
           "xg_total": d["xg"].sum()}
    for flag, name in [("set_piece", "set_piece"), ("set_piece_no_throw_in", "set_piece_no_throw_in"), ("set_piece_strict", "set_piece_strict"),
                       ("set_piece_opp_half", "set_piece_opp_half")]:
        est, lo, hi = bootstrap_share(d, flag, "xg", n_boot)
        out[f"{name}_xg_share"], out[f"{name}_ci_low"], out[f"{name}_ci_high"] = est, lo, hi
        s = shares(d, flag)
        out[f"{name}_shot_share"], out[f"{name}_goal_share"] = s["shot_share"], s["goal_share"]
    for o in ["corner", "free_kick", "throw_in"]:
        out[f"xg_share_{o}"] = d.loc[d["origin"] == o, "xg"].sum() / d["xg"].sum()
    cf = d[d["origin"] == "free_kick"]
    out["direct_share_of_free_kick_xg"] = cf.loc[cf["direct_free_kick"], "xg"].sum() / cf["xg"].sum() if len(cf) else np.nan
    co = d[d["origin"] == "corner"]
    out["direct_share_of_corner_xg"] = co.loc[co["direct_corner"], "xg"].sum() / co["xg"].sum() if len(co) else np.nan
    out["xg_per_shot_set_piece"] = d.loc[d["set_piece"], "xg"].mean()
    out["xg_per_shot_open_play"] = d.loc[~d["set_piece"], "xg"].mean()
    return out
