"""Study 3 (continued) — the baseline to beat when predicting the direction of a penalty.
Reads results/study2_shots.csv.gz (written by study2_set_pieces.py). Output: results/study3_baseline_to_beat.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from studies.penalties import prepare, direction_rules, wilson  # noqa: E402


def main():
    p = prepare(pd.read_csv(ROOT / "results" / "study2_shots.csv.gz"))
    rows = []
    for name, g in {"women, in match": p[(p.gender == "women") & ~p.shootout],
                    "women, shoot-outs": p[(p.gender == "women") & p.shootout]}.items():
        rows.append({"group": name, **direction_rules(g)})
    t = pd.DataFrame(rows)
    t.to_csv(ROOT / "results" / "study3_baseline_to_beat.csv", index=False)
    print(t.round(3).to_string(index=False))
    _, lo, hi = wilson(17, 20)
    print(f"Example: 17 right out of 20 = 85%, 95% Wilson interval {100 * lo:.0f} to {100 * hi:.0f}%")


if __name__ == "__main__":
    main()
