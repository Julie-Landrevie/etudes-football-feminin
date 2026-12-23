"""Study 6 — playing style of women’s teams and leagues (event data).

Eight dimensions set before looking at the results. Each value is a ratio (numerator, denominator)
per team and match: sums are taken before dividing.
Letters describe a QUANTITY (more or less than the other leagues), not a quality.
"""
from __future__ import annotations

import math

import numpy as np

from .phases import match_rows

RESTARTS = {"Corner", "Free Kick", "Goal Kick", "Kick Off", "Throw-in"}
LONG = 35.0        # yards (32 m)
ATTACKING_X = 80.0      # attacking third
DIMENSIONS = {
    "tempo": "Passes per minute of possession",
    "long": "Share of long passes (32 m or more)",
    "forward": "Share of forward passes (within 45° of straight ahead)",
    "carries": "Forward carry metres per minute of possession",
    "transitions": "Share of possession time in fast transitions",
    "crosses": "Crosses per 100 final-third passes",
    "pressures": "Pressures per minute of opponent possession",
    "high_press": "Share of pressures in the attacking third",
}


def match_counts(events: list[dict]) -> dict[str, dict[str, tuple[float, float]]]:
    """{team: {dimension: (numerator, denominator)}}. Passes and crosses: open play."""
    ev = [e for e in events if e["period"] <= 4]
    teams = [e["team"]["name"] for e in ev if e["type"]["name"] == "Starting XI"]
    c = {t: dict.fromkeys(("passes", "long", "forward", "final_third", "crosses", "metres", "press", "high"), 0.0) for t in teams}
    for e in ev:
        t, d = e["type"]["name"], c[e["team"]["name"]]
        if t == "Pass" and e["pass"].get("type", {}).get("name") not in RESTARTS:
            p = e["pass"]
            d["passes"] += 1
            d["long"] += p["length"] >= LONG
            d["forward"] += abs(p["angle"]) <= math.pi / 4
            d["crosses"] += bool(p.get("cross"))
            d["final_third"] += e["location"][0] >= ATTACKING_X
        elif t == "Carry":
            d["metres"] += max(0.0, e["carry"]["end_location"][0] - e["location"][0]) * 0.9144
        elif t == "Pressure":
            d["press"] += 1
            d["high"] += e["location"][0] >= ATTACKING_X
    ph = match_rows(ev)
    out = {}
    for t in teams:
        opp = next(x for x in teams if x != t)
        d = c[t]
        passes_tot, s = ph[(t, "B", "Overall")]
        s_opp = ph[(opp, "B", "Overall")][1]
        s_trans = ph.get((t, "B", "Counter-attack"), (0, 0.0))[1]
        out[t] = {"tempo": (passes_tot, s / 60), "long": (d["long"], d["passes"]), "forward": (d["forward"], d["passes"]),
                  "carries": (d["metres"], s / 60), "transitions": (s_trans, s),
                  "crosses": (100 * d["crosses"], d["final_third"]), "pressures": (d["press"], s_opp / 60),
                  "high_press": (d["high"], d["press"])}
    return out


def letter(z: float, low: float, high: float) -> str:
    """A clearly more, B a bit more, C a bit less, D clearly less; “=” if the CI contains 0."""
    if low <= 0 <= high:
        return "="
    return "A" if z >= 0.5 else "B" if z > 0 else "C" if z > -0.5 else "D"


def league_share(values, leagues) -> float:
    """Share of the variance between teams explained by the league, corrected for chance (omega squared)."""
    v, g = np.asarray(values, float), np.asarray(leagues)
    names = np.unique(g)
    between = sum((g == k).sum() * (v[g == k].mean() - v.mean()) ** 2 for k in names)
    within = sum(((v[g == k] - v[g == k].mean()) ** 2).sum() for k in names)
    ms = within / (len(v) - len(names))
    return max(0.0, (between - (len(names) - 1) * ms) / (between + within + ms))
