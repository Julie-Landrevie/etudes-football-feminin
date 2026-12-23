"""Study 7 — The big stadium in the Women’s Super League: stands and pitch.

    python scripts/study7_fetch.py      # once: Wikipedia pages into data/wikipedia
    python scripts/study7_big_stadium.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd

from studies import stadium as S
from studies.wikipedia import grid, matches, clean

WIKI = ROOT / "data" / "wikipedia"
RES = ROOT / "results"
BIG_SIX = ["Arsenal", "Chelsea", "Liverpool", "Manchester City", "Manchester United", "Tottenham Hotspur"]


def load() -> pd.DataFrame:
    grids, boxes = {}, []
    for f in sorted((WIKI / "leagues" / "England").glob("*.txt")):
        year, text = int(f.stem), f.read_text(encoding="utf-8")
        if year < 2018:
            continue
        names = {k: clean(v) for k, v in re.findall(r"\|\s*name_(\w+)\s*=\s*((?:\[\[[^\]]*\]\]|[^|\n])*)", text)}
        names = {k: S.CLUBS.get(v, v) for k, v in names.items()}
        grids[year] = {(names[a], names[b]): v for (a, b), v in grid(text).items()}
    for f in sorted((WIKI / "clubs").glob("*/*.txt")):
        text = f.read_text(encoding="utf-8")
        for m in matches(text):
            if re.search(r"Super League|WSL", m["section"]) and not re.search(r"Cup|Championship|Super League 2|play-off", m["section"]):
                boxes.append({**m, "season": int(f.parent.name), "page": text.split("\n")[0]})
    return S.consolidate(pd.DataFrame(boxes), grids)


def variants(d: pd.DataFrame) -> dict[str, pd.DataFrame]:
    v = {"Main analysis": d, "Without matches at a disputed stadium": d[~d.stadiums_differ]}
    v |= {f"Without {c} at home": d[d.home != c] for c in ("Arsenal", "Chelsea", "Leicester City")}
    v["2018/19 to 2021/22"], v["2022/23 to 2025/26"] = d[d.season <= 2021], d[d.season >= 2022]
    v["Without Everton 2025/26 (still at Goodison Park)"] = d[~(d.home.eq("Everton") & d.season.eq(2025))]
    return v


def main():
    d = load()
    print(d.groupby("season").agg(played=("stadium", "size"), attendance=("attendance", "count"), big=("big", "sum"),
                                  no_stadium=("stadium", lambda x: (x == "").sum()), disputed=("stadiums_differ", "sum")).to_string())
    rows = []
    for name, x in variants(d).items():
        rows.append({"measure": "attendance (multiplier)", "variant": name, **S.stands_effect(x)})
        for measure in ("goals", "points"):
            r = S.pitch_effect(x, measure)
            n = {k: r[k] for k in ("matches", "big_stadium", "club_seasons")}
            rows.append({"measure": f"difference in {measure}, big stadium", "variant": name, **n, **r["big"]})
            if name == "Main analysis":
                rows.append({"measure": f"difference in {measure}, usual home advantage", "variant": name, **n, **r["usual_advantage"]})
    rows.append({"measure": "attendance, change in the multiplier per season", "variant": "Exploratory, same clubs",
                 **S.stands_effect(d, trend=True)})
    r = pd.DataFrame(rows).drop(columns="std_error")
    m = d[d.season.isin(S.SEASONS)]
    m = m[S.mixed(m) & (m.stadium != "")]
    raw = m.assign(gap=m.home_goals - m.away_goals, points=3 * (m.home_goals > m.away_goals) + (m.home_goals == m.away_goals),
                   big_six=m.away.isin(BIG_SIX)).groupby("big").agg(
        matches=("gap", "size"), median_attendance=("attendance", "median"), goal_difference=("gap", "mean"),
        points=("points", "mean"), big_six_share_of_opponents=("big_six", "mean"))
    clubs = m[m.attendance > 0].groupby(["home", "big"]).attendance.agg(["size", "median"]).unstack()
    clubs.columns = [f"{'matches' if a == 'size' else 'median_attendance'}_{'big_stadium' if g else 'usual_ground'}" for a, g in clubs.columns]
    print(r.round(2).to_string(index=False), raw.round(2).to_string(), clubs.to_string(), sep="\n\n")
    d.to_csv(RES / "study7_matches.csv", index=False)
    r.round(4).to_csv(RES / "study7_results.csv", index=False)
    raw.round(4).to_csv(RES / "study7_raw.csv")
    clubs.to_csv(RES / "study7_clubs.csv")


if __name__ == "__main__":
    main()
