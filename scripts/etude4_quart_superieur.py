"""Étude 4 — test du quart supérieur : WSL (et autres ligues féminines) contre Premier League 2015/16,
avec LaLiga 2015/16 comme groupe témoin masculin.
Lit resultats/etude1_joueuses_matchs.csv.gz (produit par etude1_fiabilite.py).
Sorties : resultats/etude4_quart_superieur.csv et resultats/etude4_quart_superieur_par_poste.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from etudes.quart_superieur import saisons_joueuses, test_quart_superieur  # noqa: E402

STATS = ["pressions", "tacles", "interceptions", "recuperations", "duels_aeriens", "passes",
         "passes_progressives", "passes_longues", "centres", "passes_cles", "conduites",
         "conduites_progressives", "dribbles", "dribbles_reussis", "tirs", "xg", "pertes", "fautes_subies"]
REFERENCE = "Premier League 2015/16"
GROUPES = ["WSL", "Autres championnats féminins", "Liga 2015/16"]


def main():
    d = pd.read_csv(ROOT / "resultats" / "etude1_joueuses_matchs.csv.gz")
    tot, par_poste = test_quart_superieur(saisons_joueuses(d, STATS), STATS, REFERENCE, GROUPES)
    tot = tot.sort_values("WSL", ascending=False)
    tot.round(4).to_csv(ROOT / "resultats" / "etude4_quart_superieur.csv", index=False)
    par_poste.round(4).to_csv(ROOT / "resultats" / "etude4_quart_superieur_par_poste.csv", index=False)
    print(tot.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
