"""Study 1 — Which per-90 statistics are reliable over a season?

1. Player × match table: minutes played (starts, substitutions, red cards) and
   action counts taken from StatsBomb events.
2. Split-half reliability: for each player (≥ `min_minutes` over the season),
   matches are randomly split into two halves; the per-90 statistic is computed
   on each half, then correlated between halves across all players. The
   Spearman-Brown formula brings this correlation back to a full season.
   200 splits, median.
3. Reading: ≥ 0.7 reliable; 0.5-0.7 use with caution; < 0.5 noise.
4. Minutes needed to reach 0.7: Spearman-Brown projection from the reliability
   of a half-season and its average minutes.
"""
from __future__ import annotations

from collections import defaultdict

import numpy as np
import pandas as pd

STATS = {
    "passes": "Passes attempted",
    "passes_completed": "Passes completed",
    "progressive_passes": "Progressive passes",
    "passes_into_box": "Passes into the box",
    "long_passes": "Long passes",
    "crosses": "Crosses",
    "shot_assists": "Shot assists",
    "carries": "Carries",
    "progressive_carries": "Progressive carries",
    "dribbles": "Dribbles attempted",
    "successful_dribbles": "Successful dribbles",
    "shots": "Shots (non-penalty)",
    "xg": "xG (non-penalty)",
    "pressures": "Pressures",
    "tackles": "Tackles",
    "interceptions": "Interceptions",
    "recoveries": "Ball recoveries",
    "clearances": "Clearances",
    "blocks": "Blocks",
    "aerial_duels": "Aerial duels",
    "aerial_duels_won": "Aerial duels won",
    "fouls_committed": "Fouls committed",
    "fouls_won": "Fouls won",
    "ball_losses": "Ball losses",
}


def position_group(position: str | None) -> str | None:
    if not position:
        return None
    if position == "Goalkeeper":
        return "goalkeeper"
    if "Back" in position:
        return "defence"
    if "Midfield" in position:
        return "midfield"
    if "Wing" in position or "Forward" in position or "Striker" in position:
        return "attack"
    return None


def _t(e) -> float:
    return e["minute"] + e.get("second", 0) / 60


def player_match_table(events: list[dict]) -> list[dict]:
    """One row per player who took part: minutes, main position, counts."""
    end = max((_t(e) for e in events), default=0.0)
    on, off, team, name = {}, {}, {}, {}
    for e in events:
        t = e["type"]["name"]
        if t == "Starting XI":
            for l in e["tactics"]["lineup"]:
                pid = l["player"]["id"]
                on[pid], team[pid], name[pid] = 0.0, e["team"]["name"], l["player"]["name"]
        elif t == "Substitution":
            out_id, in_p = e["player"]["id"], e["substitution"]["replacement"]
            off[out_id] = _t(e)
            on[in_p["id"]], team[in_p["id"]], name[in_p["id"]] = _t(e), e["team"]["name"], in_p["name"]
        else:
            card = (e.get("foul_committed", {}).get("card") or e.get("bad_behaviour", {}).get("card") or {}).get("name")
            if card in ("Red Card", "Second Yellow") and "player" in e:
                off[e["player"]["id"]] = min(off.get(e["player"]["id"], end), _t(e))
    c = defaultdict(lambda: defaultdict(float))
    pos = defaultdict(lambda: defaultdict(int))
    for e in events:
        if "player" not in e:
            continue
        pid, t = e["player"]["id"], e["type"]["name"]
        if "position" in e:
            pos[pid][e["position"]["name"]] += 1
        k = c[pid]
        x0 = (e.get("location") or [None])[0]
        if t == "Pass":
            p = e.get("pass", {})
            ok = "outcome" not in p
            k["passes"] += 1
            if p.get("type", {}).get("name") == "Throw-in":
                k["passes"] -= 1          # throw-ins do not count as passes
                continue
            ex, ey = (p.get("end_location") or [x0 or 0, 40])[:2]
            k["passes_completed"] += ok
            k["progressive_passes"] += ok and x0 is not None and ex - x0 >= 10 and ex >= 60
            k["passes_into_box"] += ok and ex >= 102 and 18 <= ey <= 62 and not (x0 >= 102 and 18 <= e["location"][1] <= 62)
            k["long_passes"] += p.get("length", 0) >= 35
            k["crosses"] += bool(p.get("cross"))
            k["shot_assists"] += bool(p.get("shot_assist") or p.get("goal_assist"))
            k["aerial_duels_won"] += bool(p.get("aerial_won"))
            k["aerial_duels"] += bool(p.get("aerial_won"))
        elif t == "Carry":
            k["carries"] += 1
            ex = (e.get("carry", {}).get("end_location") or [x0 or 0])[0]
            k["progressive_carries"] += x0 is not None and ex - x0 >= 10 and ex >= 60
        elif t == "Dribble":
            k["dribbles"] += 1
            k["successful_dribbles"] += e.get("dribble", {}).get("outcome", {}).get("name") == "Complete"
        elif t == "Shot":
            s = e.get("shot", {})
            if s.get("type", {}).get("name") != "Penalty":
                k["shots"] += 1
                k["xg"] += s.get("statsbomb_xg", 0) or 0
            k["aerial_duels_won"] += bool(s.get("aerial_won"))
            k["aerial_duels"] += bool(s.get("aerial_won"))
        elif t == "Pressure":
            k["pressures"] += 1
        elif t == "Duel":
            dt = e.get("duel", {}).get("type", {}).get("name")
            k["tackles"] += dt == "Tackle"
            k["aerial_duels"] += dt == "Aerial Lost"
        elif t == "Interception":
            k["interceptions"] += 1
        elif t == "Ball Recovery":
            k["recoveries"] += not e.get("ball_recovery", {}).get("recovery_failure", False)
        elif t == "Clearance":
            k["clearances"] += 1
            k["aerial_duels_won"] += bool(e.get("clearance", {}).get("aerial_won"))
            k["aerial_duels"] += bool(e.get("clearance", {}).get("aerial_won"))
        elif t == "Block":
            k["blocks"] += 1
        elif t == "Foul Committed":
            k["fouls_committed"] += 1
        elif t == "Foul Won":
            k["fouls_won"] += 1
        elif t in ("Dispossessed", "Miscontrol"):
            k["ball_losses"] += 1
            if t == "Miscontrol":
                k["aerial_duels_won"] += bool(e.get("miscontrol", {}).get("aerial_won"))
                k["aerial_duels"] += bool(e.get("miscontrol", {}).get("aerial_won"))
    rows = []
    for pid, start in on.items():
        minutes = max(0.0, off.get(pid, end) - start)
        if minutes <= 0:
            continue
        main = max(pos[pid], key=pos[pid].get) if pos[pid] else None
        row = {"player_id": pid, "player": name[pid], "team": team[pid], "minutes": round(minutes, 2),
               "position": main, "position_group": position_group(main)}
        row.update({s: float(c[pid].get(s, 0.0)) for s in STATS})
        rows.append(row)
    return rows


def spearman_brown(r: float, k: float) -> float:
    return k * r / (1 + (k - 1) * r) if r is not None and not np.isnan(r) else np.nan


def minutes_needed(r_half: float, minutes_half: float, target: float = 0.7) -> float:
    """Minutes needed to reach `target`, projected from a half-season."""
    if r_half is None or np.isnan(r_half) or r_half <= 0:
        return np.nan
    return target * (1 - r_half) / (r_half * (1 - target)) * minutes_half


def reliability_at(r_half: float, minutes_half: float, minutes: float = 1000) -> float:
    """Projected reliability for `minutes` played (Spearman-Brown from a half-season).
    Makes it possible to compare leagues whose seasons differ in length."""
    if r_half is None or np.isnan(r_half) or not minutes_half:
        return np.nan
    return spearman_brown(r_half, minutes / minutes_half)


def split_half(df: pd.DataFrame, stat: str, n_splits: int = 200, seed: int = 1,
               unit: str = "unit") -> dict:
    """Split-half reliability of a per-90 statistic.
    `df`: one row per unit (player-season) and match, with columns `unit`, minutes, stat."""
    rng = np.random.default_rng(seed)
    groups = [(g["minutes"].to_numpy(), g[stat].to_numpy()) for _, g in df.groupby(unit)]
    rs, mins = [], []
    for _ in range(n_splits):
        a, b, ma = [], [], []
        for m, v in groups:
            idx = rng.permutation(len(m))
            h1, h2 = idx[: len(m) // 2], idx[len(m) // 2:]
            m1, m2 = m[h1].sum(), m[h2].sum()
            if m1 <= 0 or m2 <= 0:
                continue
            a.append(v[h1].sum() / m1 * 90)
            b.append(v[h2].sum() / m2 * 90)
            ma.append((m1 + m2) / 2)
        a, b = np.array(a), np.array(b)
        if len(a) < 10 or a.std() == 0 or b.std() == 0:
            continue
        rs.append(np.corrcoef(a, b)[0, 1])
        mins.append(np.mean(ma))
    if not rs:
        return {"r_half": np.nan, "season_reliability": np.nan, "minutes_half": np.nan, "players": len(groups)}
    r = float(np.median(rs))
    return {"r_half": r, "season_reliability": spearman_brown(r, 2), "minutes_half": float(np.mean(mins)),
            "players": len(groups), "minutes_for_0_7": minutes_needed(r, float(np.mean(mins))),
            "reliability_1000_min": reliability_at(r, float(np.mean(mins)), 1000)}


def verdict(f: float) -> str:
    if f is None or np.isnan(f):
        return "?"
    return "reliable" if f >= 0.7 else ("caution" if f >= 0.5 else "noise")
