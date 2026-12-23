"""Study 4 — top-quarter test: WSL (and other women’s leagues) against the Premier League 2015/16,
with LaLiga 2015/16 as the men’s control group.
Reads results/study1_player_matches.csv.gz (written by study1_reliability.py).
Outputs: results/study4_top_quarter.csv and results/study4_top_quarter_by_position.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from studies.top_quarter import player_seasons, top_quarter_test  # noqa: E402

STATS = ["pressures", "tackles", "interceptions", "recoveries", "aerial_duels", "passes",
         "progressive_passes", "long_passes", "crosses", "shot_assists", "carries",
         "progressive_carries", "dribbles", "successful_dribbles", "shots", "xg", "ball_losses", "fouls_won"]
REFERENCE = "Premier League 2015/16"
GROUPS = ["WSL", "Other women’s leagues", "Liga 2015/16"]


def main():
    d = pd.read_csv(ROOT / "results" / "study1_player_matches.csv.gz")
    tot, by_position = top_quarter_test(player_seasons(d, STATS), STATS, REFERENCE, GROUPS)
    tot = tot.sort_values("WSL", ascending=False)
    tot.round(4).to_csv(ROOT / "results" / "study4_top_quarter.csv", index=False)
    by_position.round(4).to_csv(ROOT / "results" / "study4_top_quarter_by_position.csv", index=False)
    print(tot.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
