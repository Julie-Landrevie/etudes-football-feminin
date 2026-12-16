"""Étude 4 — test du quart supérieur (méthode SCOUTED × SkillCorner, rapport « SCOUTED Pro:
Women’s Football Edition », décembre 2026), appliqué à des statistiques par 90 d'événements.

Pour chaque statistique et chaque poste, on fixe le score que seuls les 25 % meilleurs joueurs du groupe
de référence atteignent (75e centile), puis on compte la part de chaque autre groupe au-dessus.
Si le style était aussi fréquent, 25 % le dépasseraient.
"""
from __future__ import annotations

import pandas as pd

POSTES = ["défense", "milieu", "attaque"]


def saisons_joueuses(d: pd.DataFrame, stats: list[str], min_minutes: int = 900) -> pd.DataFrame:
    """Une ligne par joueuse-saison : minutes, poste le plus fréquent, statistiques par 90."""
    d = d.dropna(subset=["poste"])
    agg = (d.groupby(["unit", "groupe", "saison"])
             .agg(minutes=("minutes", "sum"), poste=("poste", lambda s: s.mode().iat[0]),
                  **{s: (s, "sum") for s in stats})
             .reset_index())
    agg = agg[agg["minutes"] >= min_minutes].copy()
    for s in stats:
        agg[s] = agg[s] / agg["minutes"] * 90
    return agg


def test_quart_superieur(agg: pd.DataFrame, stats: list[str], reference: str,
                         groupes: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Renvoie (résultat par statistique, résultat par statistique et poste)."""
    ref = agg[agg["groupe"] == reference]
    rows = []
    for s in stats:
        for p in POSTES:
            seuil = ref[ref["poste"] == p][s].quantile(0.75)
            r = {"stat": s, "poste": p, "seuil_top25_reference": seuil}
            for g in groupes:
                x = agg[(agg["groupe"] == g) & (agg["poste"] == p)][s]
                r[g] = (x > seuil).mean() if len(x) else float("nan")
                r["n_" + g] = len(x)
            rows.append(r)
    par_poste = pd.DataFrame(rows)
    tot = []
    for s in stats:
        sub = par_poste[par_poste["stat"] == s]
        tot.append({"stat": s, **{g: (sub[g] * sub["n_" + g]).sum() / sub["n_" + g].sum() for g in groupes}})
    return pd.DataFrame(tot), par_poste


test_quart_superieur.__test__ = False  # pas un test pytest, malgré son nom
