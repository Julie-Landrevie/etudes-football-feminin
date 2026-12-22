"""Étude 6 — style de jeu des équipes et des ligues féminines (données d'événements).

Huit dimensions fixées avant de regarder les résultats. Chaque valeur est un rapport
(numérateur, dénominateur) par équipe et par match : on additionne avant de diviser.
Les lettres décrivent une QUANTITÉ (plus ou moins que les autres ligues), pas une qualité.
"""
from __future__ import annotations

import math

import numpy as np

from .phases import lignes_match

ARRETS = {"Corner", "Free Kick", "Goal Kick", "Kick Off", "Throw-in"}
LONG = 35.0        # yards (32 m)
HAUT_X = 80.0      # tiers offensif
DIMENSIONS = {
    "rythme": "Passes par minute de possession",
    "long": "Part de passes longues (32 m et plus)",
    "avant": "Part de passes vers l'avant (à 45° ou moins de l'axe)",
    "conduites": "Mètres de conduite vers l'avant par minute de possession",
    "transitions": "Part du temps de possession en transition rapide",
    "centres": "Centres pour 100 passes dans le dernier tiers",
    "pressions": "Pressions par minute de possession adverse",
    "pressing_haut": "Part des pressions dans le tiers offensif",
}


def comptes_match(evenements: list[dict]) -> dict[str, dict[str, tuple[float, float]]]:
    """{équipe: {dimension: (numérateur, dénominateur)}}. Passes et centres : jeu courant."""
    ev = [e for e in evenements if e["period"] <= 4]
    equipes = [e["team"]["name"] for e in ev if e["type"]["name"] == "Starting XI"]
    c = {t: dict.fromkeys(("passes", "long", "avant", "dernier", "centres", "metres", "press", "haut"), 0.0) for t in equipes}
    for e in ev:
        t, d = e["type"]["name"], c[e["team"]["name"]]
        if t == "Pass" and e["pass"].get("type", {}).get("name") not in ARRETS:
            p = e["pass"]
            d["passes"] += 1
            d["long"] += p["length"] >= LONG
            d["avant"] += abs(p["angle"]) <= math.pi / 4
            d["centres"] += bool(p.get("cross"))
            d["dernier"] += e["location"][0] >= HAUT_X
        elif t == "Carry":
            d["metres"] += max(0.0, e["carry"]["end_location"][0] - e["location"][0]) * 0.9144
        elif t == "Pressure":
            d["press"] += 1
            d["haut"] += e["location"][0] >= HAUT_X
    ph = lignes_match(ev)
    out = {}
    for t in equipes:
        adv = next(x for x in equipes if x != t)
        d = c[t]
        passes_tot, s = ph[(t, "B", "Ensemble")]
        s_adv = ph[(adv, "B", "Ensemble")][1]
        s_trans = ph.get((t, "B", "Contre-attaque"), (0, 0.0))[1]
        out[t] = {"rythme": (passes_tot, s / 60), "long": (d["long"], d["passes"]), "avant": (d["avant"], d["passes"]),
                  "conduites": (d["metres"], s / 60), "transitions": (s_trans, s),
                  "centres": (100 * d["centres"], d["dernier"]), "pressions": (d["press"], s_adv / 60),
                  "pressing_haut": (d["haut"], d["press"])}
    return out


def lettre(z: float, bas: float, haut: float) -> str:
    """A nettement plus, B un peu plus, C un peu moins, D nettement moins ; « = » si l'IC contient 0."""
    if bas <= 0 <= haut:
        return "="
    return "A" if z >= 0.5 else "B" if z > 0 else "C" if z > -0.5 else "D"


def part_ligue(valeurs, ligues) -> float:
    """Part de la variance entre équipes expliquée par la ligue, corrigée du hasard (oméga carré)."""
    v, g = np.asarray(valeurs, float), np.asarray(ligues)
    noms = np.unique(g)
    inter = sum((g == k).sum() * (v[g == k].mean() - v.mean()) ** 2 for k in noms)
    intra = sum(((v[g == k] - v[g == k].mean()) ** 2).sum() for k in noms)
    ms = intra / (len(v) - len(noms))
    return max(0.0, (inter - (len(noms) - 1) * ms) / (inter + intra + ms))
