"""Étude 5 — Liga F 2023/24 : passes par minute de possession selon la phase, et lien avec les points.
Télécharge les événements (competition 182, saison 281) dans donnees/ligaf_2324/ (non versionné).
Sorties : resultats/etude5_equipes_matchs.csv, etude5_resultats.csv, etude5_rangs.csv
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from etudes.donnees import BASE, _cached  # noqa: E402
from etudes.phases import lignes_match  # noqa: E402

CACHE = ROOT / "donnees" / "ligaf_2324"


def pearson(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def main():
    matchs = _cached(CACHE / "matchs.json", f"{BASE}/matches/182/281.json")
    with ThreadPoolExecutor(8) as ex:
        evs = list(ex.map(lambda m: _cached(CACHE / f"{m['match_id']}.json", f"{BASE}/events/{m['match_id']}.json"), matchs))
    rows = []
    for m, ev in zip(matchs, evs):
        dom, ext = m["home_team"]["home_team_name"], m["away_team"]["away_team_name"]
        for (eq, d, ph), (n, s) in lignes_match(ev).items():
            bp, bc = (m["home_score"], m["away_score"]) if eq == dom else (m["away_score"], m["home_score"])
            rows.append({"match": m["match_id"], "equipe": eq, "definition": d, "phase": ph, "passes": n,
                         "minutes": s / 60, "points": 3 if bp > bc else (1 if bp == bc else 0)})
    d = pd.DataFrame(rows)
    d.to_csv(ROOT / "resultats" / "etude5_equipes_matchs.csv", index=False)
    pts = d[(d.definition == "A") & (d.phase == "Ensemble")].groupby("equipe").points.sum()
    out, rangs = [], {}
    total = d[d.phase == "Ensemble"].groupby("definition").minutes.sum()
    for (df_, ph), g in d.groupby(["definition", "phase"]):
        s = g.groupby("equipe")[["passes", "minutes"]].sum()
        s["taux"] = s.passes / s.minutes
        rangs[f"{df_}_{ph}"] = s.taux.rank(ascending=False).astype(int)
        g = g[g.minutes >= 0.5].assign(taux=lambda x: x.passes / x.minutes)
        g = g.assign(tc=g.taux - g.groupby("equipe").taux.transform("mean"),
                     pc=g.points - g.groupby("equipe").points.transform("mean"))
        gagne = perd = 0
        for _, mm in g.groupby("match"):
            if len(mm) != 2:
                continue
            a, b = mm.iloc[0], mm.iloc[1]
            if a.points == b.points or a.taux == b.taux:
                continue
            haut = a if a.taux > b.taux else b
            gagne += haut.points == 3
            perd += haut.points == 0
        out.append({"definition": df_, "phase": ph, "part_du_temps": g.minutes.sum() / total[df_],
                    "r_entre_equipes": pearson(s.taux, pts.loc[s.index]), "r_au_sein_equipe": pearson(g.tc, g.pc),
                    "plus_de_passes_gagne": gagne / (gagne + perd) if gagne + perd else np.nan,
                    "matchs_decisifs": gagne + perd})
    r = pd.DataFrame(out)
    r.round(3).to_csv(ROOT / "resultats" / "etude5_resultats.csv", index=False)
    R = pd.DataFrame(rangs)
    R.insert(0, "points", pts)
    R.sort_values("points", ascending=False).to_csv(ROOT / "resultats" / "etude5_rangs.csv")
    print(r.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
