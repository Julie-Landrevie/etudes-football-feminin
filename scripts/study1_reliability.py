"""Study 1 — reliability of per-90 statistics over a season.
Main group: FA WSL (4 seasons). Women’s control: the other leagues in 2023/24
+ NWSL 2023. Men’s comparison: Premier League 2015/16 (control: Liga 2015/16).
Data: StatsBomb Open Data.
Outputs: results/study1_*.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from studies.data import competitions, player_matches_for_competition  # noqa: E402
from studies.reliability import STATS, verdict, split_half  # noqa: E402

GROUPS = {
    "WSL": [(37, 4), (37, 42), (37, 90), (37, 281)],
    "Other women’s leagues": [(135, 281), (182, 281), (131, 281), (49, 107)],
    "Premier League 2015/16": [(2, 27)],
    "Liga 2015/16": [(11, 27)],
}
THRESHOLDS = [600, 900, 1500]
N_SPLITS = 200


def load(pairs, comp):
    rows = []
    for cid, sid in pairs:
        c = comp[(cid, sid)]
        print(f"  {c['competition_name']} {c['season_name']}…", flush=True)
        d = pd.DataFrame(player_matches_for_competition(cid, sid))
        d["season"] = f"{c['competition_name']} {c['season_name']}"
        rows.append(d)
    d = pd.concat(rows, ignore_index=True)
    d = d[d["position_group"] != "goalkeeper"]
    d["unit"] = d["season"] + "|" + d["player_id"].astype(str)
    return d


def reliability(d, min_minutes, label, position_group_=None):
    tot = d.groupby("unit")["minutes"].sum()
    keep = tot[tot >= min_minutes].index
    x = d[d["unit"].isin(keep)]
    if position_group_:
        main = x.groupby(["unit", "position_group"])["minutes"].sum().reset_index().sort_values("minutes").drop_duplicates("unit", keep="last")
        x = x[x["unit"].isin(main.loc[main["position_group"] == position_group_, "unit"])]
    rows = []
    for s, lab in STATS.items():
        r = split_half(x, s, n_splits=N_SPLITS)
        rows.append({"group": label, "min_minutes": min_minutes, "position_group": position_group_ or "all", "stat": s, "label": lab,
                     **r, "verdict": verdict(r["season_reliability"])})
    return rows


def main():
    comp = {(c["competition_id"], c["season_id"]): c for c in competitions()}
    data = {g: load(p, comp) for g, p in GROUPS.items()}
    out = ROOT / "results"
    rows = []
    for g, d in data.items():
        for m in THRESHOLDS:
            rows += reliability(d, m, g)
    for p in ["defence", "midfield", "attack"]:
        rows += reliability(data["WSL"], 900, "WSL", p)
        rows += reliability(data["Premier League 2015/16"], 900, "Premier League 2015/16", p)
    res = pd.DataFrame(rows)
    res.to_csv(out / "study1_reliability.csv", index=False)
    pd.concat([d.assign(group=g) for g, d in data.items()]).to_csv(out / "study1_player_matches.csv.gz", index=False)
    main_ = res[(res.min_minutes == 900) & (res.position_group == "all")]
    print("average minutes per half-season:", main_.groupby("group")["minutes_half"].mean().round(0).to_dict())
    w = main_.pivot(index="label", columns="group", values="reliability_1000_min").round(2)
    w = w[list(GROUPS)].sort_values("WSL", ascending=False)
    print(main_.groupby("group")["players"].max())
    with pd.option_context("display.width", 200):
        print(w.to_string())
        for g in GROUPS:
            x = main_[main_.group == g]
            print(g, "(season) reliable:", (x.verdict == "reliable").sum(), "/", len(x), "· caution:", (x.verdict == "caution").sum(),
                  "· noise:", (x.verdict == "noise").sum())


if __name__ == "__main__":
    main()
