"""Étude 6 — Cinq ligues féminines : l'étude 5 (phases et points) refaite partout, et matrice de style.
Télécharge les événements dans donnees/ligues/ (non versionné, environ 2,3 Go).
Sorties : resultats/etude6_equipes_matchs.csv.gz, etude6_phases.csv, etude6_style.csv, etude6_equipes.csv
"""
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from etudes.donnees import BASE, _cached  # noqa: E402
from etudes.penalties import wilson  # noqa: E402
from etudes.phases import lignes_match  # noqa: E402
from etudes.style import DIMENSIONS, comptes_match, lettre, part_ligue  # noqa: E402

LIGUES = {"FA WSL": (37, 281, "wsl_2324"), "Frauen-Bundesliga": (135, 281, "fbl_2324"),
          "Liga F": (182, 281, "ligaf_2324"), "Serie A Women": (131, 281, "seriea_2324"),
          "NWSL 2023": (49, 107, "nwsl_2023")}
CACHE = ROOT / "donnees" / "ligues"
RES = ROOT / "resultats"
N_BOOT = 1000


def evenements(dossier, mid):
    return _cached(CACHE / dossier / f"{mid}.json", f"{BASE}/events/{mid}.json")


def telecharge(args):
    chemin = CACHE / args[0] / f"{args[1]}.json"
    if not chemin.exists():
        evenements(*args)


def un_match(args):
    ligue, dossier, m = args
    ev = evenements(dossier, m["match_id"])
    dom = m["home_team"]["home_team_name"]
    base, ph = [], lignes_match(ev)
    for eq, dims in comptes_match(ev).items():
        bp, bc = (m["home_score"], m["away_score"]) if eq == dom else (m["away_score"], m["home_score"])
        r = {"ligue": ligue, "match": m["match_id"], "equipe": eq, "points": 3 if bp > bc else int(bp == bc)}
        for k, (n, d) in dims.items():
            r[f"{k}_n"], r[f"{k}_d"] = n, d
        for phase in ("Construction", "Progression", "Création", "Contre-attaque", "Ensemble"):
            n, s = ph.get((eq, "B", phase), (0, 0.0))
            r[f"passes_{phase}"], r[f"min_{phase}"] = n, s / 60
        base.append(r)
    return base


def pearson(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def phases(d, rng):
    out = []
    for phase in ("Ensemble", "Construction", "Progression", "Création", "Contre-attaque"):
        x = d.assign(p=d[f"passes_{phase}"], mi=d[f"min_{phase}"])
        eq = x.groupby(["ligue", "equipe"]).agg(p=("p", "sum"), mi=("mi", "sum"), pts=("points", "mean")).reset_index()
        eq["taux"] = eq.p / eq.mi
        x = x[x.mi >= 0.5].assign(taux=lambda t: t.p / t.mi)
        g = x.groupby(["ligue", "equipe"])
        x = x.assign(tc=x.taux - g.taux.transform("mean"), pc=x.points - g.points.transform("mean"))
        for ligue in [*LIGUES, "Cinq ligues"]:
            tout = ligue == "Cinq ligues"
            e, y = (eq, x) if tout else (eq[eq.ligue == ligue], x[x.ligue == ligue])
            if tout:   # écarts à la moyenne de la ligue, pour ne pas mélanger niveaux de ligue et d'équipe
                e = e.assign(taux=e.taux - e.groupby("ligue").taux.transform("mean"), pts=e.pts - e.groupby("ligue").pts.transform("mean"))
            a, b = e.taux.to_numpy(), e.pts.to_numpy()
            ic = np.percentile([pearson(a[i], b[i]) for i in rng.integers(0, len(a), (N_BOOT, len(a)))], [2.5, 97.5])
            # au sein d'une équipe : bootstrap par match (les deux équipes d'un match vont ensemble)
            s = y.assign(xy=y.tc * y.pc, xx=y.tc ** 2, yy=y.pc ** 2).groupby("match")[["xy", "xx", "yy"]].sum().to_numpy()
            t = s[rng.integers(0, len(s), (N_BOOT, len(s)))].sum(axis=1)
            ic2 = np.percentile(t[:, 0] / np.sqrt(t[:, 1] * t[:, 2]), [2.5, 97.5])
            w = y[y.groupby("match").taux.transform("size") == 2].sort_values(["match", "taux"])
            bas, haut = w.iloc[::2].reset_index(), w.iloc[1::2].reset_index()
            dec = (haut.points != 1) & (haut.taux != bas.taux)
            k, n = int((haut.points[dec] == 3).sum()), int(dec.sum())
            lo, hi = wilson(k, n)[-2:]
            out.append({"phase": phase, "ligue": ligue, "equipes": len(e), "part_du_temps": y.mi.sum() / d.loc[y.index, "min_Ensemble"].sum(),
                        "r_entre": pearson(a, b), "r_entre_bas": ic[0], "r_entre_haut": ic[1],
                        "r_au_sein": pearson(y.tc, y.pc), "r_au_sein_bas": ic2[0], "r_au_sein_haut": ic2[1],
                        "plus_de_passes_gagne": k / n, "gagne_bas": lo, "gagne_haut": hi, "matchs_decisifs": n})
    return pd.DataFrame(out)


def style(d, rng):
    eq = d.groupby(["ligue", "equipe"])[[c for c in d if c.endswith(("_n", "_d"))]].sum()
    T = pd.DataFrame({k: eq[f"{k}_n"] / eq[f"{k}_d"] for k in DIMENSIONS})
    ligue_eq = T.index.get_level_values(0)
    noms, out = list(LIGUES), []
    for k in DIMENSIONS:
        moy = T[k].groupby(ligue_eq).mean()[noms]
        sd = float(np.sqrt(((T[k] - T[k].groupby(ligue_eq).transform("mean")) ** 2).sum() / (len(T) - len(noms))))
        # bootstrap sur les équipes de chaque ligue
        b = np.column_stack([v[rng.integers(0, len(v), (N_BOOT, len(v)))].mean(axis=1)
                             for v in (T[k][ligue_eq == n].to_numpy() for n in noms)])
        z, bz = (moy - moy.mean()) / sd, (b - b.mean(axis=1, keepdims=True)) / sd
        lo, hi = np.percentile(bz, [2.5, 97.5], axis=0)
        for i, n in enumerate(noms):
            out.append({"dimension": k, "ligue": n, "valeur": moy.iloc[i], "ecart": z.iloc[i], "bas": lo[i], "haut": hi[i],
                        "note": lettre(z.iloc[i], lo[i], hi[i]), "ecart_type_equipes": sd, "part_ligue": part_ligue(T[k], ligue_eq)})
    return pd.DataFrame(out), T


def main():
    taches = []
    for ligue, (c, s, dossier) in LIGUES.items():
        ms = _cached(CACHE / dossier / "matchs.json", f"{BASE}/matches/{c}/{s}.json")
        if ligue.startswith("NWSL"):     # saison régulière seulement, comme les autres
            ms = [m for m in ms if m["competition_stage"]["name"] == "Regular Season"]
        taches += [(ligue, dossier, m) for m in ms]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(telecharge, [(t[1], t[2]["match_id"]) for t in taches]))
    with ProcessPoolExecutor() as ex:
        d = pd.DataFrame([r for x in ex.map(un_match, taches, chunksize=8) for r in x])
    print(d.groupby("ligue").agg(matchs=("match", "nunique"), equipes=("equipe", "nunique")).to_string())
    rng = np.random.default_rng(6)
    p = phases(d, rng)
    s, T = style(d, rng)
    d.round(4).to_csv(RES / "etude6_equipes_matchs.csv.gz", index=False)
    p.round(4).to_csv(RES / "etude6_phases.csv", index=False)
    s.round(4).to_csv(RES / "etude6_style.csv", index=False)
    T.round(4).to_csv(RES / "etude6_equipes.csv")
    print(p.round(2).to_string(index=False))
    print(s.pivot(index="dimension", columns="ligue", values="note").loc[list(DIMENSIONS), list(LIGUES)].to_string())
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
