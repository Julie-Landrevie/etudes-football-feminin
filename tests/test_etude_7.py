"""Tests de l'étude 7 (grand stade), sur données synthétiques."""
import sys
from datetime import date as jour
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from etudes import stade as S  # noqa: E402
from etudes.wikipedia import grille, matchs, nettoie  # noqa: E402

PAGE = """==Competitions==
===Women's Super League===
{{football box collapsible
| date = 1 October 2023
| team1 = [[Arsenal W.F.C.|Arsenal]]
| score = 0\u20131 <ref>{{cite web|url=x|title=2\u20132}}</ref>
| team2 = [[Liverpool F.C. Women|Liverpool]]
| goals2 = *[[Miri Taylor|Taylor]] {{goal|48}}
| stadium = [[Emirates Stadium]]
| attendance = 54,115
}}
===FA Cup===
{{Football box|date={{Start date|2024|1|14|df=y}}|team1=Arsenal|score=5\u20131|team2=Watford|stadium=Meadow Park|attendance=}}
"""


def test_fiches_de_match():
    a, b = matchs(PAGE)
    assert (a["date"], a["domicile"], a["exterieur"]) == (jour(2023, 10, 1), "Arsenal", "Liverpool")
    assert (a["buts_dom"], a["buts_ext"], a["stade"], a["affluence"]) == (0, 1, "Emirates Stadium", 54115)
    assert a["section"].endswith("Women's Super League") and b["section"].endswith("FA Cup")
    assert b["date"] == jour(2024, 1, 14) and b["affluence"] is None


def test_grille_score_dans_un_lien():
    t = "| match_ARS_CHE = [[Arsenal F.C.\u2013Chelsea F.C. rivalry|4\u20131]]\n| match_ARS_BHA = 5\u20130<ref>x 9\u20139</ref>\n| match_ARS_TOT = \n"
    assert grille(t) == {("ARS", "CHE"): (4, 1), ("ARS", "BHA"): (5, 0)}


def test_nettoie():
    assert nettoie("'''[[A|B]]''' {{small|c}}<ref name=x/>") == "B c"


def _fiche(page, score, stade, aff, **k):
    return {"saison": 2023, "page": page, "date": jour(2023, 10, 1), "domicile": "Arsenal", "exterieur": "Liverpool",
            "buts_dom": score[0], "buts_ext": score[1], "stade": stade, "affluence": aff, **k}


def test_consolide_priorite_au_club_qui_recoit():
    f = pd.DataFrame([_fiche("2023\u201324 Liverpool F.C. Women season", (0, 1), "Meadow Park", 3000),
                      _fiche("2023\u201324 Arsenal W.F.C. season", (0, 1), "Emirates Stadium", 54115),
                      _fiche("2023\u201324 Liverpool F.C. Women season", (3, 3), "Meadow Park", 10)])   # autre compétition
    d = S.consolide(f, {2023: {("Arsenal", "Liverpool"): (0, 1)}})
    r = d.iloc[0]
    assert len(d) == 1 and r.fiches == 2 and r.stade == "Emirates Stadium" and r.affluence == 54115 and r.grand and r.stades_differents


def test_grand_stade_selon_la_date():
    assert S.est_grand("Everton", 2024, "Goodison Park") and not S.est_grand("Everton", 2025, "Goodison Park")
    assert S.stade("Amex Stadium") == "Falmer Stadium" and not S.est_grand("Chelsea", 2023, "Emirates Stadium")


def _championnat(multiplicateur, bonus, graine=0):
    """Clubs de forces connues ; le grand stade est réservé aux gros adversaires, comme en vrai."""
    rng, lignes = np.random.default_rng(graine), []
    clubs = [f"C{i}" for i in range(12)]
    for s in S.SAISONS:
        for i, a in enumerate(clubs):
            for j, b in enumerate(clubs):
                if a == b:
                    continue
                g = j >= 8 and i < 8 and rng.random() < 0.6
                lignes.append({"saison": s, "domicile": a, "exterieur": b, "date": jour(2023, 10, 1), "stade": "G" if g else "P", "grand": g,
                               "affluence": 2000 * (1 + i / 10) * (1 + j / 10) * (multiplicateur if g else 1) * np.exp(rng.normal(0, 0.2)),
                               "buts_dom": 5 + (i - j) * 0.3 + 0.3 + (bonus if g else 0) + rng.normal(0, 1), "buts_ext": 5.0})
    return pd.DataFrame(lignes)


def test_retrouve_les_effets_malgre_le_choix_des_affiches():
    d = _championnat(4, 0)
    t, r = S.effet_tribunes(d), S.effet_terrain(d)
    assert t["bas"] < 4 < t["haut"] and t["effet"] == pytest.approx(4, rel=0.1)
    assert r["avantage_habituel"]["effet"] == pytest.approx(0.3, abs=0.15) and abs(r["grand"]["effet"]) < 0.35
    x = d[S.mixtes(d)].assign(e=d.buts_dom - d.buts_ext).groupby("grand").e.mean()
    assert x[True] < x[False] - 1          # la comparaison brute, elle, se trompe


def test_exclut_huis_clos_et_saison_en_cours():
    d = _championnat(4, 0)
    faux = d[d.saison == 2023].assign(affluence=1.0)
    e = pd.concat([d, faux.assign(saison=2020), faux.assign(saison=2026)])
    assert S.effet_tribunes(e) == S.effet_tribunes(d)
