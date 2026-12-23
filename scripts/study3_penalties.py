"""Study 3 — penalties: zones, foot, conversion, women and men.
Reads results/study2_shots.csv.gz (written by study2_set_pieces.py, which holds every shot).
Outputs: results/study3_*.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from studies.penalties import diff_ci, n_per_group, prepare, rate_table, wilson  # noqa: E402


def pct(x):
    return f"{100 * x:.1f}%"


def main():
    out = ROOT / "results"
    p = prepare(pd.read_csv(out / "study2_shots.csv.gz"))
    groups = {"women, in match": p[(p.gender == "women") & ~p.shootout],
              "women, shoot-outs": p[(p.gender == "women") & p.shootout],
              "men, in match": p[(p.gender == "men") & ~p.shootout]}
    rows, zones, by_foot = [], [], []
    for name, g in groups.items():
        r, lo, hi = wilson(int(g.goal.sum()), len(g))
        rows.append({"group": name, "penalties": len(g), "conversion": r, "ci_low": lo, "ci_high": hi,
                     "off_target": (g.side == "off target").mean(), "left_foot": (g.body_part == "Left Foot").mean(),
                     "low": (g.height == "low").mean(), "centre": (g.side == "centre").mean()})
        zones.append(rate_table(g, "zone").assign(group=name))
        by_foot.append(rate_table(g.dropna(subset=["side_by_foot"]), "side_by_foot").assign(group=name))
    tab = pd.DataFrame(rows)
    z = pd.concat(zones)
    pi = pd.concat(by_foot)
    f, h = groups["women, in match"], groups["men, in match"]
    d, lo, hi = diff_ci(int(f.goal.sum()), len(f), int(h.goal.sum()), len(h))
    fs = groups["women, shoot-outs"]
    d2, lo2, hi2 = diff_ci(int(fs.goal.sum()), len(fs), int(f.goal.sum()), len(f))
    fh, fb = f[f.height == "high"], f[f.height == "low"]
    d3, lo3, hi3 = diff_ci(int(fh.goal.sum()), len(fh), int(fb.goal.sum()), len(fb))
    hh, hb = h[h.height == "high"], h[h.height == "low"]
    d4, lo4, hi4 = diff_ci(int(hh.goal.sum()), len(hh), int(hb.goal.sum()), len(hb))
    fn, fo = f[f.side_by_foot == "natural"], f[f.side_by_foot == "opposite"]
    d5, lo5, hi5 = diff_ci(int(fn.goal.sum()), len(fn), int(fo.goal.sum()), len(fo))
    base = (f.goal.mean() + h.goal.mean()) / 2
    need = n_per_group(base, base + 0.05)
    comp = pd.DataFrame([
        {"comparison": "women − men (in match)", "gap": d, "ci_low": lo, "ci_high": hi},
        {"comparison": "shoot-outs − match (women)", "gap": d2, "ci_low": lo2, "ci_high": hi2},
        {"comparison": f"high − low, women in match ({len(fh)} against {len(fb)})", "gap": d3, "ci_low": lo3, "ci_high": hi3},
        {"comparison": f"high − low, men in match ({len(hh)} against {len(hb)})", "gap": d4, "ci_low": lo4, "ci_high": hi4},
        {"comparison": "natural side − opposite side, women in match", "gap": d5, "ci_low": lo5, "ci_high": hi5},
        {"comparison": "penalties needed per group to detect 5 points", "gap": need, "ci_low": None, "ci_high": None},
    ])
    tab.to_csv(out / "study3_conversion.csv", index=False)
    z.to_csv(out / "study3_zones.csv", index=False)
    pi.to_csv(out / "study3_side_by_foot.csv", index=False)
    comp.to_csv(out / "study3_comparisons.csv", index=False)
    with pd.option_context("display.width", 200):
        print(tab.round(3).to_string(index=False))
        print(comp.round(3).to_string(index=False))
        print(z.round(3).to_string(index=False))
        print(pi.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
