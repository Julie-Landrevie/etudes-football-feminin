"""Étude 7 — Le grand stade dans la Women's Super League : tribunes et terrain.

    python scripts/etude7_recuperer.py      # une fois : pages Wikipédia dans donnees/wikipedia
    python scripts/etude7_grand_stade.py
"""
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

import pandas as pd

from etudes import stade as S
from etudes.wikipedia import grille, matchs, nettoie

WIKI = RACINE / "donnees" / "wikipedia"
RES = RACINE / "resultats"
GROS = ["Arsenal", "Chelsea", "Liverpool", "Manchester City", "Manchester United", "Tottenham Hotspur"]


def charge() -> pd.DataFrame:
    grilles, fiches = {}, []
    for f in sorted((WIKI / "championnats" / "Angleterre").glob("*.txt")):
        an, texte = int(f.stem), f.read_text(encoding="utf-8")
        if an < 2018:
            continue
        noms = {k: nettoie(v) for k, v in re.findall(r"\|\s*name_(\w+)\s*=\s*((?:\[\[[^\]]*\]\]|[^|\n])*)", texte)}
        noms = {k: S.CLUBS.get(v, v) for k, v in noms.items()}
        grilles[an] = {(noms[a], noms[b]): v for (a, b), v in grille(texte).items()}
    for f in sorted((WIKI / "clubs").glob("*/*.txt")):
        texte = f.read_text(encoding="utf-8")
        for m in matchs(texte):
            if re.search(r"Super League|WSL", m["section"]) and not re.search(r"Cup|Championship|Super League 2|play-off", m["section"]):
                fiches.append({**m, "saison": int(f.parent.name), "page": texte.split("\n")[0]})
    return S.consolide(pd.DataFrame(fiches), grilles)


def variantes(d: pd.DataFrame) -> dict[str, pd.DataFrame]:
    v = {"Analyse principale": d, "Sans les matchs au stade discuté": d[~d.stades_differents]}
    v |= {f"Sans {c} à domicile": d[d.domicile != c] for c in ("Arsenal", "Chelsea", "Leicester City")}
    v["2018/19 à 2021/22"], v["2022/23 à 2025/26"] = d[d.saison <= 2021], d[d.saison >= 2022]
    v["Sans Everton 2025/26 (reste à Goodison Park)"] = d[~(d.domicile.eq("Everton") & d.saison.eq(2025))]
    return v


def main():
    d = charge()
    print(d.groupby("saison").agg(joues=("stade", "size"), affluence=("affluence", "count"), grand=("grand", "sum"),
                                  sans_stade=("stade", lambda x: (x == "").sum()), discutes=("stades_differents", "sum")).to_string())
    lignes = []
    for nom, x in variantes(d).items():
        lignes.append({"mesure": "affluence (multiplicateur)", "variante": nom, **S.effet_tribunes(x)})
        for mesure in ("buts", "points"):
            r = S.effet_terrain(x, mesure)
            n = {k: r[k] for k in ("matchs", "grand_stade", "clubs_saisons")}
            lignes.append({"mesure": f"écart de {mesure}, grand stade", "variante": nom, **n, **r["grand"]})
            if nom == "Analyse principale":
                lignes.append({"mesure": f"écart de {mesure}, avantage du terrain habituel", "variante": nom, **n, **r["avantage_habituel"]})
    lignes.append({"mesure": "affluence, évolution du multiplicateur par saison", "variante": "Exploratoire, à clubs constants",
                   **S.effet_tribunes(d, tendance=True)})
    r = pd.DataFrame(lignes).drop(columns="erreur_type")
    m = d[d.saison.isin(S.SAISONS)]
    m = m[S.mixtes(m) & (m.stade != "")]
    brut = m.assign(ecart=m.buts_dom - m.buts_ext, points=3 * (m.buts_dom > m.buts_ext) + (m.buts_dom == m.buts_ext),
                    gros=m.exterieur.isin(GROS)).groupby("grand").agg(
        matchs=("ecart", "size"), affluence_mediane=("affluence", "median"), ecart_buts=("ecart", "mean"),
        points=("points", "mean"), part_gros_adversaires=("gros", "mean"))
    clubs = m[m.affluence > 0].groupby(["domicile", "grand"]).affluence.agg(["size", "median"]).unstack()
    clubs.columns = [f"{'matchs' if a == 'size' else 'affluence_mediane'}_{'grand_stade' if g else 'stade_habituel'}" for a, g in clubs.columns]
    print(r.round(2).to_string(index=False), brut.round(2).to_string(), clubs.to_string(), sep="\n\n")
    d.to_csv(RES / "etude7_matchs.csv", index=False)
    r.round(4).to_csv(RES / "etude7_resultats.csv", index=False)
    brut.round(4).to_csv(RES / "etude7_brut.csv")
    clubs.to_csv(RES / "etude7_clubs.csv")


if __name__ == "__main__":
    main()
