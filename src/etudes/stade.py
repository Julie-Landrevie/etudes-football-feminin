"""Étude 7 — Le grand stade, bonne affaire pour les équipes féminines ? (Women's Super League)

Méthode fixée avant de regarder les résultats
---------------------------------------------
Grand stade = stade principal de l'équipe masculine du même club à cette date. Un club-saison est
« mixte » s'il a joué au moins un match de championnat à domicile dans le grand stade et un ailleurs :
seuls ces clubs-saisons disent ce que change le grand stade, chaque équipe étant comparée à elle-même.

1. Tribunes : log(affluence) ~ club-saison + adversaire + week-end + grand stade. 2020/21 exclue (huis clos),
   2026/27 exclue (en cours).
   Résultat : multiplicateur exp(coefficient).
2. Terrain : écart de buts ~ force de l'équipe à domicile − force de l'adversaire (une force par club et
   par saison) + avantage du terrain + grand stade (clubs-saisons mixtes) + toujours en grand stade.
   Même modèle avec les points gagnés moins les points de l'adversaire. Mêmes saisons.
Intervalles à 95 % : erreurs types robustes, groupées par club-saison à domicile.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

HUIS_CLOS = 2020
SAISONS = [2018, 2019, 2021, 2022, 2023, 2024, 2025]  # saisons terminées, avec public
GRANDS = {  # stade principal de l'équipe masculine ; (club, première saison, dernière saison)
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
# Stade erroné sur Wikipédia : 27 919 spectateurs « à Leigh » (12 000 places) ; vérifié sur les pages de West Ham, ESPN et Sky Sports
CORRECTIONS = {(2022, "Manchester United", "West Ham United"): "Old Trafford"}
CLUBS = {"Brighton": "Brighton & Hove Albion", "West Ham": "West Ham United"}


def stade(nom: str) -> str:
    nom = re.sub(r"\s+capacity of.*$", "", nom.replace("\u2019", "'").strip())
    return ALIAS.get(nom, nom)


def est_grand(club: str, saison: int, nom: str) -> bool:
    return any(c == club and a <= saison <= b for c, a, b in GRANDS.get(nom, []))


def consolide(fiches: pd.DataFrame, grilles: dict[int, dict]) -> pd.DataFrame:
    """Une ligne par match joué de la grille du championnat.

    Règles : une fiche dont le score contredit la grille est écartée (match d'une autre compétition) ;
    si les deux pages divergent, celle du club qui reçoit prime.
    """
    d = fiches.copy()
    for c in ("domicile", "exterieur"):
        d[c] = d[c].replace(CLUBS)
    d["stade"] = d.stade.map(stade)
    paquets = {k: g for k, g in d.groupby(["saison", "domicile", "exterieur"])}
    lignes = []
    for s, grille in grilles.items():
        for (dom, ext), (bd, be) in grille.items():
            g = paquets.get((s, dom, ext), d.iloc[:0])
            g = g[(g.buts_dom == bd) & (g.buts_ext == be)]
            g = g.assign(rang=[0 if clef(dom) in clef(p) else 1 for p in g.page]).sort_values("rang", kind="stable")
            st, aff = [x for x in g.stade if x], list(g.affluence.dropna())
            if (s, dom, ext) in CORRECTIONS:
                st = [CORRECTIONS[(s, dom, ext)]]
            lignes.append({"saison": s, "domicile": dom, "exterieur": ext, "date": next(iter(g.date.dropna()), None),
                           "buts_dom": bd, "buts_ext": be, "stade": st[0] if st else "", "affluence": aff[0] if aff else np.nan,
                           "fiches": len(g), "stades_differents": len(set(st)) > 1,
                           "affluences_differentes": len(aff) > 1 and max(aff) > 1.1 * max(min(aff), 1)})
    out = pd.DataFrame(lignes)
    out["grand"] = [est_grand(c, s, x) for c, s, x in zip(out.domicile, out.saison, out.stade)]
    return out


def clef(nom: str) -> str:
    return re.sub(r"[^a-z]", "", nom.lower().replace("&", "").replace(" and ", " "))


def mixtes(d: pd.DataFrame) -> pd.Series:
    """Vrai pour les matchs à domicile d'un club-saison qui a joué dans les deux types de stade."""
    return d.groupby(["domicile", "saison"]).grand.transform(lambda g: g.any() and not g.all())


def mco(y, X, groupes) -> tuple[np.ndarray, np.ndarray]:
    """Moindres carrés, erreurs types groupées (CR1). Colonnes redondantes tolérées (pseudo-inverse)."""
    y, X = np.asarray(y, float), np.asarray(X, float)
    P = np.linalg.pinv(X.T @ X)
    b = P @ X.T @ y
    u, g = y - X @ b, pd.factorize(np.asarray(groupes))[0]
    S = np.zeros((g.max() + 1, X.shape[1]))
    np.add.at(S, g, X * u[:, None])
    k, n, G = np.linalg.matrix_rank(X), len(y), g.max() + 1
    V = P @ (S.T @ S) @ P * (G / (G - 1)) * ((n - 1) / (n - k))
    return b, np.sqrt(np.clip(np.diag(V), 0, None))


def _muettes(s: pd.Series) -> np.ndarray:
    return pd.get_dummies(s, dtype=float).to_numpy()


def effet_tribunes(d: pd.DataFrame, tendance: bool = False) -> dict:
    """Multiplicateur d'affluence du grand stade ; avec tendance=True, son évolution par saison à clubs constants."""
    d = d[(d.affluence > 0) & d.saison.isin(SAISONS)]
    d = d[mixtes(d)]
    cs, grand = d.domicile + d.saison.astype(str), d.grand.to_numpy(float)
    X = np.column_stack([grand, pd.to_datetime(d.date).dt.dayofweek.isin([5, 6]), _muettes(cs), _muettes(d.exterieur)[:, 1:]])
    if tendance:   # un multiplicateur par club, et une pente commune par saison
        X = np.column_stack([grand * (d.saison - 2022), _muettes(d.domicile) * grand[:, None], X[:, 1:]])
    b, e = mco(np.log(d.affluence), X, cs)
    return {"matchs": len(d), "grand_stade": int(grand.sum()), "clubs_saisons": cs.nunique(),
            "effet": np.exp(b[0]), "bas": np.exp(b[0] - 1.96 * e[0]), "haut": np.exp(b[0] + 1.96 * e[0])}


def effet_terrain(d: pd.DataFrame, mesure: str = "buts") -> dict:
    d = d.dropna(subset=["buts_dom"])
    d = d[d.saison.isin(SAISONS) & (d.stade != "")]
    mix, diff = mixtes(d), d.buts_dom - d.buts_ext
    y = diff if mesure == "buts" else 3 * (diff > 0).astype(int) - 3 * (diff < 0).astype(int)
    cs, xs = d.domicile + d.saison.astype(str), d.exterieur + d.saison.astype(str)
    noms = sorted(set(cs) | set(xs))
    i = {n: k for k, n in enumerate(noms)}
    F = np.zeros((len(d), len(noms)))
    F[np.arange(len(d)), cs.map(i)] += 1
    F[np.arange(len(d)), xs.map(i)] -= 1
    X = np.column_stack([np.ones(len(d)), d.grand & mix, d.grand & ~mix, F])
    b, e = mco(y, X, cs)
    f = lambda k: {"effet": b[k], "bas": b[k] - 1.96 * e[k], "haut": b[k] + 1.96 * e[k], "erreur_type": e[k]}
    return {"matchs": len(d), "grand_stade": int((d.grand & mix).sum()), "clubs_saisons": cs[mix].nunique(),
            "avantage_habituel": f(0), "grand": f(1), "toujours_grand": f(2)}
