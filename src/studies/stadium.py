"""Study 7 — The big stadium: a good deal for women’s teams? (Women’s Super League)

Method set before looking at the results
----------------------------------------
Big stadium = main stadium of the same club’s men’s team at that date. A club-season is “mixed” if the
team played at least one home league match in the big stadium and one elsewhere: only these club-seasons
say what the big stadium changes, as each team is compared with itself.

1. Stands: log(attendance) ~ club-season + opponent + weekend + big stadium. 2020/21 excluded (closed doors),
   2026/27 excluded (in progress).
   Result: multiplier exp(coefficient).
2. Pitch: goal difference ~ home team strength − opponent strength (one strength per club and season)
   + home advantage + big stadium (mixed club-seasons) + always in the big stadium.
   Same model with points won minus the opponent’s points. Same seasons.
95% intervals: robust standard errors, clustered by home club-season.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

CLOSED_DOORS = 2020
SEASONS = [2018, 2019, 2021, 2022, 2023, 2024, 2025]  # completed seasons, with crowds
BIG_STADIUMS = {  # main stadium of the men’s team; (club, first season, last season)
    "Emirates Stadium": [("Arsenal", 2006, 2099)], "Villa Park": [("Aston Villa", 1897, 2099)],
    "St Andrew's": [("Birmingham City", 1906, 2099)], "Falmer Stadium": [("Brighton & Hove Albion", 2011, 2099)],
    "Ashton Gate": [("Bristol City", 1904, 2099)], "The Valley": [("Charlton Athletic", 1992, 2099)],
    "Stamford Bridge": [("Chelsea", 1905, 2099)], "Selhurst Park": [("Crystal Palace", 1924, 2099)],
    "Goodison Park": [("Everton", 1892, 2024)], "Hill Dickinson Stadium": [("Everton", 2025, 2099)],
    "King Power Stadium": [("Leicester City", 2002, 2099)], "Anfield": [("Liverpool", 1892, 2099)],
    "Etihad Stadium": [("Manchester City", 2003, 2099)], "Old Trafford": [("Manchester United", 1910, 2099)],
    "Madejski Stadium": [("Reading", 1998, 2099)], "Tottenham Hotspur Stadium": [("Tottenham Hotspur", 2018, 2099)],
    "London Stadium": [("West Ham United", 2016, 2099)],
}
ALIAS = {"City of Manchester Stadium": "Etihad Stadium", "AMEX Community Stadium": "Falmer Stadium", "Amex Stadium": "Falmer Stadium",
         "The American Express Community Stadium": "Falmer Stadium", "Madjeski Stadium": "Madejski Stadium",
         "Select Car Leasing Stadium": "Madejski Stadium", "St Andrew's Stadium": "St Andrew's", "St. Andrew's @ Knighthead Park": "St Andrew's",
         "St Andrew's @ Knighthead Park": "St Andrew's", "The Hive Stadium": "The Hive", "St. George's Park": "St George's Park",
         "SportNation.Bet Stadium": "Damson Park", "Automated Technology Group Stadium": "Damson Park", "ARMCO Arena": "Damson Park",
         "The Poundland Bescot Stadium": "Bescot Stadium", "Poundland Bescot Stadium": "Bescot Stadium",
         "The Rush Green Stadium": "Rush Green Stadium", "Rush Green Training Ground": "Rush Green Stadium",
         "London Community Track": "London Stadium Community Track", "High Wycombe": "Adams Park", "Halton Stadium": "Halton Stadium",
         "Select Security Stadium": "Halton Stadium", "DCBL Stadium": "Halton Stadium", "Totally Wicked Stadium": "St Helens Stadium",
         "BrewDog Stadium": "St Helens Stadium", "Merseyrail Community Stadium": "Haig Avenue", "VBS Community Stadium": "Gander Green Lane",
         "Joie Stadium": "Academy Stadium", "Dagenham and Redbridge Stadium": "Victoria Road", "Chigwell Construction Stadium": "Victoria Road",
         "Leigh Sports Village Stadium": "Leigh Sports Village"}
# Wrong stadium on Wikipedia: 27,919 spectators “at Leigh” (12,000 seats); checked against West Ham’s page, ESPN and Sky Sports
CORRECTIONS = {(2022, "Manchester United", "West Ham United"): "Old Trafford"}
CLUBS = {"Brighton": "Brighton & Hove Albion", "West Ham": "West Ham United"}


def stadium(name: str) -> str:
    name = re.sub(r"\s+capacity of.*$", "", name.replace("\u2019", "'").strip())
    return ALIAS.get(name, name)


def is_big(club: str, season: int, name: str) -> bool:
    return any(c == club and a <= season <= b for c, a, b in BIG_STADIUMS.get(name, []))


def consolidate(boxes: pd.DataFrame, grids: dict[int, dict]) -> pd.DataFrame:
    """One row per match played in the league grid.

    Rules: a match box whose score contradicts the grid is dropped (match from another competition);
    if the two clubs’ pages disagree, the home club’s page wins.
    """
    d = boxes.copy()
    for c in ("home", "away"):
        d[c] = d[c].replace(CLUBS)
    d["stadium"] = d.stadium.map(stadium)
    bundles = {k: g for k, g in d.groupby(["season", "home", "away"])}
    rows = []
    for s, grid in grids.items():
        for (home_, away_), (bd, be) in grid.items():
            g = bundles.get((s, home_, away_), d.iloc[:0])
            g = g[(g.home_goals == bd) & (g.away_goals == be)]
            g = g.assign(rank=[0 if key(home_) in key(p) else 1 for p in g.page]).sort_values("rank", kind="stable")
            st, att = [x for x in g.stadium if x], list(g.attendance.dropna())
            if (s, home_, away_) in CORRECTIONS:
                st = [CORRECTIONS[(s, home_, away_)]]
            rows.append({"season": s, "home": home_, "away": away_, "date": next(iter(g.date.dropna()), None),
                         "home_goals": bd, "away_goals": be, "stadium": st[0] if st else "", "attendance": att[0] if att else np.nan,
                         "boxes": len(g), "stadiums_differ": len(set(st)) > 1,
                         "attendances_differ": len(att) > 1 and max(att) > 1.1 * max(min(att), 1)})
    out = pd.DataFrame(rows)
    out["big"] = [is_big(c, s, x) for c, s, x in zip(out.home, out.season, out.stadium)]
    return out


def key(name: str) -> str:
    return re.sub(r"[^a-z]", "", name.lower().replace("&", "").replace(" and ", " "))


def mixed(d: pd.DataFrame) -> pd.Series:
    """True for the home matches of a club-season played in both types of stadium."""
    return d.groupby(["home", "season"]).big.transform(lambda g: g.any() and not g.all())


def ols(y, X, groups) -> tuple[np.ndarray, np.ndarray]:
    """Least squares, clustered standard errors (CR1). Redundant columns allowed (pseudo-inverse)."""
    y, X = np.asarray(y, float), np.asarray(X, float)
    P = np.linalg.pinv(X.T @ X)
    b = P @ X.T @ y
    u, g = y - X @ b, pd.factorize(np.asarray(groups))[0]
    S = np.zeros((g.max() + 1, X.shape[1]))
    np.add.at(S, g, X * u[:, None])
    k, n, G = np.linalg.matrix_rank(X), len(y), g.max() + 1
    V = P @ (S.T @ S) @ P * (G / (G - 1)) * ((n - 1) / (n - k))
    return b, np.sqrt(np.clip(np.diag(V), 0, None))


def _dummies(s: pd.Series) -> np.ndarray:
    return pd.get_dummies(s, dtype=float).to_numpy()


def stands_effect(d: pd.DataFrame, trend: bool = False) -> dict:
    """Attendance multiplier of the big stadium; with trend=True, its change per season for the same clubs."""
    d = d[(d.attendance > 0) & d.season.isin(SEASONS)]
    d = d[mixed(d)]
    cs, big = d.home + d.season.astype(str), d.big.to_numpy(float)
    X = np.column_stack([big, pd.to_datetime(d.date).dt.dayofweek.isin([5, 6]), _dummies(cs), _dummies(d.away)[:, 1:]])
    if trend:   # one multiplier per club, and a common slope per season
        X = np.column_stack([big * (d.season - 2022), _dummies(d.home) * big[:, None], X[:, 1:]])
    b, e = ols(np.log(d.attendance), X, cs)
    return {"matches": len(d), "big_stadium": int(big.sum()), "club_seasons": cs.nunique(),
            "effect": np.exp(b[0]), "low": np.exp(b[0] - 1.96 * e[0]), "high": np.exp(b[0] + 1.96 * e[0])}


def pitch_effect(d: pd.DataFrame, measure: str = "goals") -> dict:
    d = d.dropna(subset=["home_goals"])
    d = d[d.season.isin(SEASONS) & (d.stadium != "")]
    mix, diff = mixed(d), d.home_goals - d.away_goals
    y = diff if measure == "goals" else 3 * (diff > 0).astype(int) - 3 * (diff < 0).astype(int)
    cs, xs = d.home + d.season.astype(str), d.away + d.season.astype(str)
    names = sorted(set(cs) | set(xs))
    i = {n: k for k, n in enumerate(names)}
    F = np.zeros((len(d), len(names)))
    F[np.arange(len(d)), cs.map(i)] += 1
    F[np.arange(len(d)), xs.map(i)] -= 1
    X = np.column_stack([np.ones(len(d)), d.big & mix, d.big & ~mix, F])
    b, e = ols(y, X, cs)
    f = lambda k: {"effect": b[k], "low": b[k] - 1.96 * e[k], "high": b[k] + 1.96 * e[k], "std_error": e[k]}
    return {"matches": len(d), "big_stadium": int((d.big & mix).sum()), "club_seasons": cs[mix].nunique(),
            "usual_advantage": f(0), "big": f(1), "always_big": f(2)}
