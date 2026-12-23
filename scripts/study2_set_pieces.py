"""Study 2 — share of xG from set pieces, women’s competitions and men’s comparison
(2015/16 leagues). Data: StatsBomb Open Data.

Usage: python scripts/study2_set_pieces.py
Outputs: results/study2_by_competition.csv, results/study2_shots.csv.gz
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from studies.set_pieces import prepare, summary  # noqa: E402
from studies.data import competitions, shots_for_competition  # noqa: E402

WOMEN = [(37, 4), (37, 42), (37, 90), (37, 281), (135, 281), (182, 281), (131, 281),
         (49, 3), (49, 107), (53, 106), (53, 315), (72, 30), (72, 107)]
MEN = [(2, 27), (11, 27), (12, 27), (7, 27), (9, 27)]   # Bundesliga 2015/16: 34 matches only


def main():
    comp = {(c["competition_id"], c["season_id"]): c for c in competitions()}
    rows = []
    for cid, sid in WOMEN + MEN:
        c = comp[(cid, sid)]
        print(f"  {c['competition_name']} {c['season_name']}…", flush=True)
        s = pd.DataFrame(shots_for_competition(cid, sid))
        s["competition"] = f"{c['competition_name']} {c['season_name']}"
        s["gender"] = "women" if c["competition_gender"] == "female" else "men"
        s["type"] = "tournament" if c["competition_international"] else "league"
        rows.append(s)
    shots = pd.concat(rows, ignore_index=True)
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    shots.to_csv(out / "study2_shots.csv.gz", index=False)
    d = prepare(shots)
    res = []
    for (comp_name, gender, typ), g in d.groupby(["competition", "gender", "type"]):
        res.append({"competition": comp_name, "gender": gender, "type": typ, **summary(g)})
    for gender, g in d.groupby("gender"):
        res.append({"competition": f"All {gender}", "gender": gender, "type": "all", **summary(g)})
    f = d[d["gender"] == "women"]
    for typ, g in f.groupby("type"):
        res.append({"competition": f"Women, {typ}s", "gender": "women", "type": "all", **summary(g)})
    tab = pd.DataFrame(res)
    tab.to_csv(out / "study2_by_competition.csv", index=False)
    cols = ["competition", "matches", "shots", "set_piece_xg_share", "set_piece_ci_low", "set_piece_ci_high",
            "set_piece_no_throw_in_xg_share", "set_piece_strict_xg_share", "set_piece_opp_half_xg_share", "set_piece_opp_half_ci_low",
            "set_piece_opp_half_ci_high", "set_piece_opp_half_goal_share"]
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(tab[cols].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
