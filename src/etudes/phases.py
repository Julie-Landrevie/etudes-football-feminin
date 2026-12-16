"""Étude 5 — passes par minute de possession selon la phase de jeu (Liga F), d'après l'analyse de
Roberto López del Campo sur LALIGA 2025/26 (Football Innovation Hub, décembre 2026).

Phases définies par la position du ballon (tiers du terrain) ; deux définitions de la contre-attaque :
A = possession étiquetée « From Counter » par StatsBomb ; B = possession commencée dans sa moitié
(x < 60) qui atteint le dernier tiers (x > 80) en 15 secondes au plus.
Temps de possession : chaque action de l'équipe reçoit le temps jusqu'à l'action suivante, plafonné.
"""
from __future__ import annotations

PLAFOND_S = 10.0


def instant(e: dict) -> float:
    h, m, s = e["timestamp"].split(":")
    return e["period"] * 10000 + int(h) * 3600 + int(m) * 60 + float(s)


def tiers(x: float) -> str:
    return "Construction" if x < 40 else ("Progression" if x < 80 else "Création")


def contre_B(actions: list[dict], fenetre_s: float = 15.0) -> bool:
    if not actions:
        return False
    t0, x0 = instant(actions[0]), actions[0]["location"][0]
    arrivees = [instant(e) - t0 for e in actions if e["location"][0] > 80]
    return x0 < 60 and bool(arrivees) and min(arrivees) <= fenetre_s


def lignes_match(evenements: list[dict]) -> dict:
    """{(équipe, définition, phase): [passes, secondes]} pour un match (prolongation comprise)."""
    ev = sorted((e for e in evenements if e["period"] <= 4), key=lambda e: (e["period"], e["index"]))
    possessions: dict[int, list[dict]] = {}
    for e in ev:
        possessions.setdefault(e["possession"], []).append(e)
    acc: dict = {}
    for es in possessions.values():
        equipe = es[0]["possession_team"]["name"]
        actions = [e for e in es if e["team"]["name"] == equipe and "location" in e]
        if not actions:
            continue
        defs = {"A": es[0]["play_pattern"]["name"] == "From Counter", "B": contre_B(actions)}
        for i, e in enumerate(actions):
            suiv = actions[i + 1] if i + 1 < len(actions) else None
            dt = min(PLAFOND_S, max(0.0, instant(suiv) - instant(e))) if suiv and suiv["period"] == e["period"] else 0.0
            passe = e["type"]["name"] == "Pass"
            for d, est_contre in defs.items():
                phase = "Contre-attaque" if est_contre else tiers(e["location"][0])
                for cle in ((equipe, d, phase), (equipe, d, "Ensemble")):
                    a = acc.setdefault(cle, [0, 0.0])
                    a[0] += passe
                    a[1] += dt
    return acc
