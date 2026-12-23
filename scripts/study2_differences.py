"""Differences in xG share (set pieces) between groups, 95% CI from a bootstrap
over matches (2,000 draws). Reads results/study2_shots.csv.gz."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from studies.set_pieces import prepare  # noqa: E402


def per_match(g, flag):
    m = g.groupby("match_id").apply(lambda x: pd.Series({"n": x.loc[x[flag], "xg"].sum(), "d": x["xg"].sum()}),
                                    include_groups=False)
    return m["n"].to_numpy(), m["d"].to_numpy()


def diff(a, b, flag, n_boot=2000, seed=2):
    na, da = per_match(a, flag)
    nb, db = per_match(b, flag)
    r = np.random.default_rng(seed)
    ia, ib = r.integers(0, len(na), (n_boot, len(na))), r.integers(0, len(nb), (n_boot, len(nb)))
    boot = na[ia].sum(1) / da[ia].sum(1) - nb[ib].sum(1) / db[ib].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return na.sum() / da.sum() - nb.sum() / db.sum(), lo, hi


def main():
    d = prepare(pd.read_csv(ROOT / "results" / "study2_shots.csv.gz"))
    F, H = d[d.gender == "women"], d[d.gender == "men"]
    FC, FT = F[F.type == "league"], F[F.type == "tournament"]
    rows = []
    for flag in ["set_piece", "set_piece_no_throw_in", "set_piece_strict", "set_piece_opp_half"]:
        for name, a, b in [("women − men", F, H), ("women’s leagues − men", FC, H),
                           ("women’s tournaments − leagues", FT, FC)]:
            est, lo, hi = diff(a, b, flag)
            rows.append({"definition": flag, "comparison": name, "gap_points": 100 * est,
                         "ci_low": 100 * lo, "ci_high": 100 * hi})
    det = []
    for name, g in [("women", F), ("men", H)]:
        t, a = g["xg"].sum(), g[g.set_piece_opp_half]
        cf = a[a.origin == "free_kick"]
        det.append({"gender": name, **{f"xg_share_{o}": 100 * a.loc[a.origin == o, "xg"].sum() / t
                                       for o in ["corner", "free_kick", "throw_in"]},
                    "direct_share_of_free_kick_xg": 100 * cf.loc[cf.direct_free_kick, "xg"].sum() / cf["xg"].sum(),
                    "xg_per_shot_set_piece_opp_half": a["xg"].mean(), "xg_per_shot_open_play": g.loc[~g.set_piece, "xg"].mean()})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "results" / "study2_differences.csv", index=False)
    pd.DataFrame(det).to_csv(ROOT / "results" / "study2_opponent_half_detail.csv", index=False)
    print(out.round(1).to_string(index=False))
    print(pd.DataFrame(det).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
