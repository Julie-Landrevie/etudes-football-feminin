import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from etudes.penalties import regles_direction  # noqa: E402
from etudes.phases import contre_B, lignes_match, tiers  # noqa: E402
from etudes.quart_superieur import saisons_joueuses, test_quart_superieur  # noqa: E402


def test_barre_a_battre_penalties():
    g = pd.DataFrame({"cote": ["gauche"] * 6 + ["droite"] * 3 + ["centre"] + ["hors cadre"]})
    r = regles_direction(g)
    assert r["cadres"] == 10
    assert r["toujours_le_plus_vise"] == pytest.approx(0.6) and r["cote_le_plus_vise"] == "gauche"
    assert r["proportionnel"] == pytest.approx(0.36 + 0.09 + 0.01)


def test_quart_superieur_meme_distribution_donne_25_pourcent():
    rows = []
    for groupe in ["ref", "autre"]:
        for i in range(100):
            rows.append({"unit": f"{groupe}{i}", "groupe": groupe, "saison": "s", "poste": "milieu",
                         "minutes": 900, "pressions": float(i)})
    agg = saisons_joueuses(pd.DataFrame(rows), ["pressions"])
    tot, par_poste = test_quart_superieur(agg, ["pressions"], "ref", ["autre"])
    assert tot.loc[0, "autre"] == pytest.approx(0.25, abs=0.01)
    assert par_poste.loc[par_poste.poste == "milieu", "n_autre"].iat[0] == 100


def test_saisons_joueuses_par_90_et_seuil_de_minutes():
    d = pd.DataFrame({"unit": ["a", "a", "b"], "groupe": "g", "saison": "s", "poste": "défense",
                      "minutes": [450, 450, 300], "tacles": [3, 3, 9]})
    agg = saisons_joueuses(d, ["tacles"])
    assert list(agg["unit"]) == ["a"] and agg["tacles"].iat[0] == pytest.approx(6 / 900 * 90)


def _ev(i, t, x, team="A", typ="Pass", poss=1, pattern="Regular Play"):
    return {"index": i, "period": 1, "timestamp": f"00:00:{t:06.3f}", "location": [x, 40],
            "team": {"name": team}, "possession_team": {"name": team}, "possession": poss,
            "play_pattern": {"name": pattern}, "type": {"name": typ}}


def test_phases_et_contre_attaque():
    assert tiers(10) == "Construction" and tiers(60) == "Progression" and tiers(100) == "Création"
    rapide = [_ev(1, 0, 30), _ev(2, 5, 70), _ev(3, 9, 95)]
    lente = [_ev(1, 0, 30), _ev(2, 10, 70), _ev(3, 20, 95)]
    assert contre_B(rapide) and not contre_B(lente)
    acc = lignes_match(lente)
    assert acc[("A", "B", "Ensemble")][0] == 3
    assert acc[("A", "B", "Construction")][1] == pytest.approx(10.0)   # temps plafonné à 10 s
