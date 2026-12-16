"""Étude 3 (suite) — la barre à battre pour prédire la direction d'un penalty.
Lit resultats/etude2_tirs.csv.gz (produit par etude2_cpa.py). Sortie : resultats/etude3_barre_a_battre.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from etudes.penalties import prepare, regles_direction, wilson  # noqa: E402


def main():
    p = prepare(pd.read_csv(ROOT / "resultats" / "etude2_tirs.csv.gz"))
    rows = []
    for nom, g in {"femmes, en match": p[(p.genre == "femmes") & ~p.seance],
                   "femmes, séances de tirs au but": p[(p.genre == "femmes") & p.seance]}.items():
        rows.append({"groupe": nom, **regles_direction(g)})
    t = pd.DataFrame(rows)
    t.to_csv(ROOT / "resultats" / "etude3_barre_a_battre.csv", index=False)
    print(t.round(3).to_string(index=False))
    _, lo, hi = wilson(17, 20)
    print(f"Exemple : 17 bons sur 20 = 85 %, IC 95 % de Wilson {100 * lo:.0f} à {100 * hi:.0f} %")


if __name__ == "__main__":
    main()
