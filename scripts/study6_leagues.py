"""Study 6 — Five women’s leagues: study 5 (phases and points) repeated everywhere, and a style matrix.
Downloads the events into data/leagues/ (not versioned, about 2.3 GB).
Outputs: results/study6_team_matches.csv.gz, study6_phases.csv, study6_style.csv, study6_teams.csv
"""
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from studies.data import BASE, _cached  # noqa: E402
from studies.penalties import wilson  # noqa: E402
from studies.phases import match_rows  # noqa: E402
from studies.style import DIMENSIONS, match_counts, letter, league_share  # noqa: E402

LEAGUES = {"FA WSL": (37, 281, "wsl_2324"), "Frauen-Bundesliga": (135, 281, "fbl_2324"),
           "Liga F": (182, 281, "ligaf_2324"), "Serie A Women": (131, 281, "seriea_2324"),
           "NWSL 2023": (49, 107, "nwsl_2023")}
CACHE = ROOT / "data" / "leagues"
RES = ROOT / "results"
N_BOOT = 1000


def events(folder, mid):
    return _cached(CACHE / folder / f"{mid}.json", f"{BASE}/events/{mid}.json")


def download(args):
    path = CACHE / args[0] / f"{args[1]}.json"
    if not path.exists():
        events(*args)


def one_match(args):
    league, folder, m = args
    ev = events(folder, m["match_id"])
    home_ = m["home_team"]["home_team_name"]
    base, ph = [], match_rows(ev)
    for eq, dims in match_counts(ev).items():
        bp, bc = (m["home_score"], m["away_score"]) if eq == home_ else (m["away_score"], m["home_score"])
        r = {"league": league, "match": m["match_id"], "team": eq, "points": 3 if bp > bc else int(bp == bc)}
        for k, (n, d) in dims.items():
            r[f"{k}_n"], r[f"{k}_d"] = n, d
        for phase in ("Build-up", "Progression", "Creation", "Counter-attack", "Overall"):
            n, s = ph.get((eq, "B", phase), (0, 0.0))
            r[f"passes_{phase}"], r[f"min_{phase}"] = n, s / 60
        base.append(r)
    return base


def pearson(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def phases(d, rng):
    out = []
    for phase in ("Overall", "Build-up", "Progression", "Creation", "Counter-attack"):
        x = d.assign(p=d[f"passes_{phase}"], mi=d[f"min_{phase}"])
        eq = x.groupby(["league", "team"]).agg(p=("p", "sum"), mi=("mi", "sum"), pts=("points", "mean")).reset_index()
        eq["rate"] = eq.p / eq.mi
        x = x[x.mi >= 0.5].assign(rate=lambda t: t.p / t.mi)
        g = x.groupby(["league", "team"])
        x = x.assign(tc=x.rate - g.rate.transform("mean"), pc=x.points - g.points.transform("mean"))
        for league in [*LEAGUES, "Five leagues"]:
            pooled = league == "Five leagues"
            e, y = (eq, x) if pooled else (eq[eq.league == league], x[x.league == league])
            if pooled:   # gaps to the league average, so league and team levels are not mixed
                e = e.assign(rate=e.rate - e.groupby("league").rate.transform("mean"), pts=e.pts - e.groupby("league").pts.transform("mean"))
            a, b = e.rate.to_numpy(), e.pts.to_numpy()
            ci = np.percentile([pearson(a[i], b[i]) for i in rng.integers(0, len(a), (N_BOOT, len(a)))], [2.5, 97.5])
            # within a team: bootstrap by match (the two teams of a match go together)
            s = y.assign(xy=y.tc * y.pc, xx=y.tc ** 2, yy=y.pc ** 2).groupby("match")[["xy", "xx", "yy"]].sum().to_numpy()
            t = s[rng.integers(0, len(s), (N_BOOT, len(s)))].sum(axis=1)
            ci2 = np.percentile(t[:, 0] / np.sqrt(t[:, 1] * t[:, 2]), [2.5, 97.5])
            w = y[y.groupby("match").rate.transform("size") == 2].sort_values(["match", "rate"])
            low, high = w.iloc[::2].reset_index(), w.iloc[1::2].reset_index()
            dec = (high.points != 1) & (high.rate != low.rate)
            k, n = int((high.points[dec] == 3).sum()), int(dec.sum())
            lo, hi = wilson(k, n)[-2:]
            out.append({"phase": phase, "league": league, "teams": len(e), "time_share": y.mi.sum() / d.loc[y.index, "min_Overall"].sum(),
                        "r_between": pearson(a, b), "r_between_low": ci[0], "r_between_high": ci[1],
                        "r_within": pearson(y.tc, y.pc), "r_within_low": ci2[0], "r_within_high": ci2[1],
                        "more_passes_wins": k / n, "wins_low": lo, "wins_high": hi, "decisive_matches": n})
    return pd.DataFrame(out)


def style(d, rng):
    eq = d.groupby(["league", "team"])[[c for c in d if c.endswith(("_n", "_d"))]].sum()
    T = pd.DataFrame({k: eq[f"{k}_n"] / eq[f"{k}_d"] for k in DIMENSIONS})
    team_league = T.index.get_level_values(0)
    names, out = list(LEAGUES), []
    for k in DIMENSIONS:
        mean = T[k].groupby(team_league).mean()[names]
        sd = float(np.sqrt(((T[k] - T[k].groupby(team_league).transform("mean")) ** 2).sum() / (len(T) - len(names))))
        # bootstrap over the teams of each league
        b = np.column_stack([v[rng.integers(0, len(v), (N_BOOT, len(v)))].mean(axis=1)
                             for v in (T[k][team_league == n].to_numpy() for n in names)])
        z, bz = (mean - mean.mean()) / sd, (b - b.mean(axis=1, keepdims=True)) / sd
        lo, hi = np.percentile(bz, [2.5, 97.5], axis=0)
        for i, n in enumerate(names):
            out.append({"dimension": k, "league": n, "value": mean.iloc[i], "gap": z.iloc[i], "low": lo[i], "high": hi[i],
                        "grade": letter(z.iloc[i], lo[i], hi[i]), "team_sd": sd, "league_share": league_share(T[k], team_league)})
    return pd.DataFrame(out), T


def main():
    tasks = []
    for league, (c, s, folder) in LEAGUES.items():
        ms = _cached(CACHE / folder / "matches.json", f"{BASE}/matches/{c}/{s}.json")
        if league.startswith("NWSL"):     # regular season only, like the others
            ms = [m for m in ms if m["competition_stage"]["name"] == "Regular Season"]
        tasks += [(league, folder, m) for m in ms]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(download, [(t[1], t[2]["match_id"]) for t in tasks]))
    with ProcessPoolExecutor() as ex:
        d = pd.DataFrame([r for x in ex.map(one_match, tasks, chunksize=8) for r in x])
    print(d.groupby("league").agg(matches=("match", "nunique"), teams=("team", "nunique")).to_string())
    rng = np.random.default_rng(6)
    p = phases(d, rng)
    s, T = style(d, rng)
    d.round(4).to_csv(RES / "study6_team_matches.csv.gz", index=False)
    p.round(4).to_csv(RES / "study6_phases.csv", index=False)
    s.round(4).to_csv(RES / "study6_style.csv", index=False)
    T.round(4).to_csv(RES / "study6_teams.csv")
    print(p.round(2).to_string(index=False))
    print(s.pivot(index="dimension", columns="league", values="grade").loc[list(DIMENSIONS), list(LEAGUES)].to_string())
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
