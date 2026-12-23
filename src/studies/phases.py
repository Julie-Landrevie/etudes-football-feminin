"""Study 5 — passes per minute of possession by phase of play (Liga F), after Roberto López del
Campo’s analysis of LALIGA 2025/26 (Football Innovation Hub, December 2026).

Phases are defined by the position of the ball (thirds of the pitch); two definitions of the counter-attack:
A = possession tagged “From Counter” by StatsBomb; B = possession that starts in the team’s own half
(x < 60) and reaches the final third (x > 80) within 15 seconds.
Possession time: each action of the team gets the time until its next action, capped.
"""
from __future__ import annotations

CAP_S = 10.0


def instant(e: dict) -> float:
    h, m, s = e["timestamp"].split(":")
    return e["period"] * 10000 + int(h) * 3600 + int(m) * 60 + float(s)


def third(x: float) -> str:
    return "Build-up" if x < 40 else ("Progression" if x < 80 else "Creation")


def counter_B(actions: list[dict], window_s: float = 15.0) -> bool:
    if not actions:
        return False
    t0, x0 = instant(actions[0]), actions[0]["location"][0]
    arrivals = [instant(e) - t0 for e in actions if e["location"][0] > 80]
    return x0 < 60 and bool(arrivals) and min(arrivals) <= window_s


def match_rows(events: list[dict]) -> dict:
    """{(team, definition, phase): [passes, seconds]} for one match (extra time included)."""
    ev = sorted((e for e in events if e["period"] <= 4), key=lambda e: (e["period"], e["index"]))
    possessions: dict[int, list[dict]] = {}
    for e in ev:
        possessions.setdefault(e["possession"], []).append(e)
    acc: dict = {}
    for es in possessions.values():
        team = es[0]["possession_team"]["name"]
        actions = [e for e in es if e["team"]["name"] == team and "location" in e]
        if not actions:
            continue
        defs = {"A": es[0]["play_pattern"]["name"] == "From Counter", "B": counter_B(actions)}
        for i, e in enumerate(actions):
            nxt = actions[i + 1] if i + 1 < len(actions) else None
            dt = min(CAP_S, max(0.0, instant(nxt) - instant(e))) if nxt and nxt["period"] == e["period"] else 0.0
            is_pass = e["type"]["name"] == "Pass"
            for d, is_counter in defs.items():
                phase = "Counter-attack" if is_counter else third(e["location"][0])
                for key in ((team, d, phase), (team, d, "Overall")):
                    a = acc.setdefault(key, [0, 0.0])
                    a[0] += is_pass
                    a[1] += dt
    return acc
