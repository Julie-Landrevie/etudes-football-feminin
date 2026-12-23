"""Study 5 — Liga F 2023/24: passes per minute of possession by phase, and the link with points.
Downloads the events (competition 182, season 281) into data/ligaf_2324/ (not versioned).
Outputs: results/study5_team_matches.csv, study5_results.csv, study5_ranks.csv
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from studies.data import BASE, _cached  # noqa: E402
from studies.phases import match_rows  # noqa: E402

CACHE = ROOT / "data" / "ligaf_2324"


def pearson(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def main():
    matches = _cached(CACHE / "matches.json", f"{BASE}/matches/182/281.json")
    with ThreadPoolExecutor(8) as ex:
        evs = list(ex.map(lambda m: _cached(CACHE / f"{m['match_id']}.json", f"{BASE}/events/{m['match_id']}.json"), matches))
    rows = []
    for m, ev in zip(matches, evs):
        home_, away_ = m["home_team"]["home_team_name"], m["away_team"]["away_team_name"]
        for (eq, d, ph), (n, s) in match_rows(ev).items():
            bp, bc = (m["home_score"], m["away_score"]) if eq == home_ else (m["away_score"], m["home_score"])
            rows.append({"match": m["match_id"], "team": eq, "definition": d, "phase": ph, "passes": n,
                         "minutes": s / 60, "points": 3 if bp > bc else (1 if bp == bc else 0)})
    d = pd.DataFrame(rows)
    d.to_csv(ROOT / "results" / "study5_team_matches.csv", index=False)
    pts = d[(d.definition == "A") & (d.phase == "Overall")].groupby("team").points.sum()
    out, ranks = [], {}
    total = d[d.phase == "Overall"].groupby("definition").minutes.sum()
    for (df_, ph), g in d.groupby(["definition", "phase"]):
        s = g.groupby("team")[["passes", "minutes"]].sum()
        s["rate"] = s.passes / s.minutes
        ranks[f"{df_}_{ph}"] = s.rate.rank(ascending=False).astype(int)
        g = g[g.minutes >= 0.5].assign(rate=lambda x: x.passes / x.minutes)
        g = g.assign(tc=g.rate - g.groupby("team").rate.transform("mean"),
                     pc=g.points - g.groupby("team").points.transform("mean"))
        wins = losses = 0
        for _, mm in g.groupby("match"):
            if len(mm) != 2:
                continue
            a, b = mm.iloc[0], mm.iloc[1]
            if a.points == b.points or a.rate == b.rate:
                continue
            high = a if a.rate > b.rate else b
            wins += high.points == 3
            losses += high.points == 0
        out.append({"definition": df_, "phase": ph, "time_share": g.minutes.sum() / total[df_],
                    "r_between_teams": pearson(s.rate, pts.loc[s.index]), "r_within_team": pearson(g.tc, g.pc),
                    "more_passes_wins": wins / (wins + losses) if wins + losses else np.nan,
                    "decisive_matches": wins + losses})
    r = pd.DataFrame(out)
    r.round(3).to_csv(ROOT / "results" / "study5_results.csv", index=False)
    R = pd.DataFrame(ranks)
    R.insert(0, "points", pts)
    R.sort_values("points", ascending=False).to_csv(ROOT / "results" / "study5_ranks.csv")
    print(r.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
