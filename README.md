# Women’s football studies

Seven short studies on women’s football. Each one asks a question, uses open data, gives an answer with its 95% confidence interval, states its limits, and is published even when the result is null.

| Study | Question | Short answer |
|---|---|---|
| [1](#study-1--which-statistics-are-reliable-over-a-season) | Which per-90 statistics can be trusted over a season? | 22 out of 24 in the WSL, but defensive actions need far more minutes |
| [2](#study-2--what-share-of-chances-comes-from-set-pieces) | What share of xG comes from set pieces? | 39.8%, the same as in men’s football; the definition matters more than gender |
| [3](#study-3--penalties-where-with-which-foot-and-how-often-are-they-scored) | Where do women take their penalties, and do they score as often as men? | Low, rarely in the centre; no measurable difference in conversion |
| [4](#study-4--are-the-most-intense-styles-more-common-in-the-wsl) | Are intense styles more common in the WSL than in the Premier League? | More pressures and recoveries, far fewer progressive carries and aerial duels |
| [5](#study-5--liga-f-does-passing-more-phase-by-phase-go-with-points) | In Liga F, does passing more go with more points? | Not within a team; between teams, unconfirmed |
| [6](#study-6--five-womens-leagues-same-link-everywhere-same-style) | Do five leagues share the same link, and the same style? | The link is weak; style belongs to teams more than to leagues |
| [7](#study-7--the-big-stadium-a-good-deal-for-womens-teams) | What does playing in the men’s stadium change? | Nearly five times the crowd; no visible change on the pitch, without ruling one out |

Data: **StatsBomb Open Data** (https://github.com/statsbomb/open-data), under the terms of the StatsBomb licence; study 7: **English Wikipedia** (CC BY-SA 4.0).

```bash
pip install pandas numpy pytest
python scripts/study2_set_pieces.py         # downloads the events (cached in data/) and computes
python scripts/study2_differences.py        # gaps between groups, 95% CI
python scripts/study3_penalties.py          # study 3 (reads the shots extracted by study 2)
python scripts/study3b_baseline_to_beat.py  # study 3: the baseline to beat when predicting a penalty
python scripts/study1_reliability.py        # study 1 (downloads the full events, ~5 min)
python scripts/study4_top_quarter.py        # study 4 (reads the player-match data from study 1)
python scripts/study5_phases_ligaf.py       # study 5 (downloads the 240 matches of Liga F 2023/24)
python scripts/study6_leagues.py            # study 6 (five leagues, ~2.3 GB the first time)
python scripts/study7_fetch.py              # study 7: Wikipedia pages of the Women’s Super League
python scripts/study7_big_stadium.py        # study 7: stands and pitch
python -m pytest -q tests
```

---

## Study 1 — Which statistics are reliable over a season?

![Minutes needed before a statistic is reliable](figures/study1_reliability.png)

**Question.** Among the per-90 statistics used in recruitment, which ones really describe a player over a season, and which ones change at random from one half of the season to the other?

**Data.** FA WSL 2018/19, 2019/20, 2020/21 and 2023/24 (487 outfield player-seasons ≥ 900 min). Women’s control: Frauen-Bundesliga, Liga F and Serie A Women 2023/24, NWSL 2023 (619). Men’s comparison: Premier League 2015/16 (300), control Liga 2015/16 (320). Goalkeepers excluded.

**Method.**
- Player × match table: minutes played (starts, substitutions, red cards) and 24 statistics taken from the events.
- Split-half reliability: each player’s matches are randomly split into two halves. The per-90 statistic is computed on each half, then correlated between the two halves across all players. The Spearman-Brown formula brings the result back to a full season. 200 splits, median.
- Reading: ≥ 0.7 reliable; 0.5-0.7 use with caution; < 0.5 noise.
- **Comparison at equal minutes**: a WSL season has about 22 matches, against 38 in the Premier League (703 minutes per half-season against 1,080). To compare them, reliability is projected to 1,000 minutes, and the minutes needed to reach 0.7 are given (Spearman-Brown projection).
- Thresholds tested: 600, 900 and 1,500 minutes; detail by position group (defence, midfield, attack).

**Results.**
1. **Over a season, 22 statistics out of 24 are reliable in the WSL**, all positions together. Only interceptions (0.70, borderline) and blocks (0.62) call for caution.
2. **Defensive actions need far more minutes.** Passes, carries, pressures and shots become reliable within 160 to 330 minutes, or 2 to 4 matches. Tackles and ball recoveries need 900 to 1,000 minutes, fouls and interceptions 1,200 to 1,430, and blocks **2,026 minutes, more than a full season as a starter in the WSL**.
3. **At equal minutes, women’s statistics are as reliable as men’s**: average gap of −0.02 at 1,000 minutes. The gap seen over a season mostly comes from season length (22 matches against 38). One clear exception: aerial duels, less reproducible in the WSL (0.82 against 0.93 at 1,000 minutes).
4. **Position by position, fewer statistics are reliable.** At 1,000 minutes, 14 to 18 statistics out of 24 are reliable in the WSL depending on the position group. Defenders’ xG is noise (0.48).

| Statistic (WSL, all positions) | Reliability over a season | At 1,000 min, WSL | At 1,000 min, Premier League | Minutes for 0.7, WSL | Minutes for 0.7, Premier League |
|---|---|---|---|---|---|
| Passes completed | 0.95 | 0.93 | 0.92 | 163 | 197 |
| Long passes | 0.95 | 0.93 | 0.91 | 175 | 240 |
| Passes attempted | 0.95 | 0.93 | 0.92 | 178 | 200 |
| Clearances | 0.93 | 0.91 | 0.93 | 230 | 186 |
| Ball losses | 0.93 | 0.91 | 0.92 | 237 | 192 |
| Carries | 0.93 | 0.90 | 0.91 | 265 | 221 |
| Progressive passes | 0.92 | 0.89 | 0.90 | 281 | 265 |
| Pressures | 0.92 | 0.89 | 0.88 | 292 | 324 |
| Shots (non-penalty) | 0.91 | 0.88 | 0.86 | 327 | 380 |
| Crosses | 0.91 | 0.88 | 0.88 | 331 | 308 |
| Progressive carries | 0.90 | 0.87 | 0.90 | 353 | 257 |
| Dribbles attempted | 0.90 | 0.86 | 0.89 | 375 | 302 |
| Passes into the box | 0.89 | 0.85 | 0.86 | 415 | 367 |
| xG (non-penalty) | 0.88 | 0.84 | 0.79 | 434 | 614 |
| Aerial duels | 0.86 | 0.82 | 0.93 | 513 | 179 |
| Shot assists | 0.86 | 0.81 | 0.81 | 554 | 532 |
| Aerial duels won | 0.85 | 0.80 | 0.91 | 567 | 237 |
| Successful dribbles | 0.83 | 0.78 | 0.81 | 650 | 539 |
| Fouls won | 0.80 | 0.74 | 0.77 | 830 | 710 |
| Ball recoveries | 0.78 | 0.72 | 0.77 | 925 | 705 |
| Tackles | 0.77 | 0.70 | 0.77 | 983 | 697 |
| Fouls committed | 0.73 | 0.66 | 0.65 | 1,212 | 1,280 |
| Interceptions | 0.70 | 0.62 | 0.65 | 1,426 | 1,239 |
| Blocks | 0.62 | 0.54 | 0.48 | 2,026 | 2,536 |

Files: `results/study1_reliability.csv` (all groups, thresholds and position groups), `results/study1_player_matches.csv.gz` (player × match table).

**Limits.**
- “Reliable” means “reproducible from one half of the season to the other”. Part of this stability comes from the team and its playing style (a player in a dominant team makes more passes), not only from the player.
- With all positions together, differences between positions inflate reliability: this is why the detail by position group is given.
- Positions are grouped broadly (a full-back and a centre-back are both in defence).
- The projection to 1,000 minutes assumes that reliability follows the Spearman-Brown formula.
- Men’s comparison on a single season (2015/16).

---

## Study 2 — What share of chances comes from set pieces?

**Question.** What share of non-penalty xG comes from corners, free kicks and throw-ins in women’s competitions, and is it more or less than in men’s football?

**Data.** All the women’s competitions in StatsBomb Open Data: FA WSL 2018/19, 2019/20, 2020/21 and 2023/24; Frauen-Bundesliga, Liga F and Serie A Women 2023/24; NWSL 2018 and 2023; Euros 2022 and 2025; World Cups 2019 and 2023. In total, 1,310 matches and 33,924 shots. Men’s comparison: Premier League, Liga, Serie A and Ligue 1 2015/16, plus the Bundesliga 2015/16 (only 34 matches in the open data), or 1,551 matches and 38,318 shots.

**Definitions, set before looking at the results.**
- Excluded: penalties and shoot-outs.
- A shot comes from a set piece if its possession started with a corner, a free kick or a throw-in (`play_pattern`).
- **Definition used, “opponent’s half”**: the restart that opens the possession is taken in the opponent’s half (x ≥ 60 out of 120). This is what a staff calls an attacking set piece.
- Variants, to measure how sensitive the result is to the definition: broad definition (any restart, anywhere), no throw-ins, and strict window (the shot is one of the first 3 on-ball actions of the possession).
- 95% confidence intervals: bootstrap over matches (1,000 draws per competition, 2,000 for the gaps), because shots from the same match are not independent.

![Share of xG from set pieces](figures/study2_set_pieces.png)

**Results.**

| Definition | Women | Men | Gap, women − men (95% CI) |
|---|---|---|---|
| **Opponent’s half** | **39.8%** | **39.8%** | **0.0 points [−1.3, +1.3]** |
| Strict window (3 actions) | 17.3% | 17.8% | −0.6 [−1.5, +0.3] |
| No throw-ins | 31.1% | 34.5% | −3.4 [−4.7, −2.1] |
| Broad | 50.0% | 51.5% | −1.5 [−2.9, −0.1] |

1. **No difference between women and men** with the definition used: 39.8% on both sides, a gap of 0.0 points [−1.3, +1.3].
2. **The definition matters far more than gender**: from 17% to 50% depending on the definition, while the gap between women and men never exceeds 3.4 points. Any figure for the “share of set pieces” should therefore come with its definition.
3. **Women’s tournaments rely on set pieces more than leagues do**: +4.2 points [+1.6, +7.0] with the definition used (43.4% against 39.2%), and the same direction with the other definitions. World Cup 2023: 46.9% [42.1, 51.8].
4. **The breakdown differs slightly.** Women’s football has slightly more from corners (17.1% of xG against 15.7%) and throw-ins (13.6% against 11.9%), and less from free kicks (9.0% against 12.2%). Direct free kicks make up 12.5% of free-kick xG, against 16.7% for men.

![Share of set pieces by definition, women and men](figures/study2_definitions.png)

**By competition (opponent’s half).**

| Competition | Matches | Shots | Share of xG (95% CI) | Strict window | Broad | Share of goals |
|---|---|---|---|---|---|---|
| FA WSL 2018/19 | 107 | 2,792 | 43.5% [40.1, 46.9] | 19.0% | 53.7% | 38.0% |
| FA WSL 2019/20 | 87 | 2,201 | 39.6% [36.0, 43.2] | 15.6% | 50.4% | 36.7% |
| FA WSL 2020/21 | 131 | 3,212 | 38.3% [35.4, 41.5] | 16.4% | 48.0% | 40.1% |
| FA WSL 2023/24 | 132 | 3,506 | 37.9% [34.8, 40.9] | 16.2% | 48.1% | 37.6% |
| Frauen-Bundesliga 2023/24 | 132 | 3,266 | 40.0% [37.0, 43.2] | 19.3% | 51.5% | 42.1% |
| Liga F 2023/24 | 240 | 6,114 | 38.5% [36.2, 40.7] | 15.4% | 49.2% | 37.1% |
| Serie A Women 2023/24 | 130 | 3,687 | 39.5% [36.4, 42.4] | 19.1% | 49.7% | 36.9% |
| NWSL 2018 | 36 | 1,034 | 36.4% [31.7, 41.4] | 16.5% | 44.5% | 35.1% |
| NWSL 2023 | 137 | 3,490 | 39.3% [36.7, 42.0] | 15.5% | 49.0% | 36.1% |
| Euro 2022 | 31 | 871 | 42.0% [35.5, 48.3] | 21.6% | 51.5% | 47.0% |
| Euro 2025 | 31 | 862 | 37.2% [32.0, 41.9] | 15.2% | 48.8% | 33.7% |
| World Cup 2019 | 52 | 1,281 | 44.7% [40.6, 48.7] | 20.9% | 54.3% | 42.5% |
| World Cup 2023 | 64 | 1,608 | 46.9% [42.1, 51.8] | 20.3% | 54.7% | 40.4% |
| Premier League 2015/16 | 380 | 9,817 | 41.4% [39.4, 43.2] | 18.1% | 51.6% | 41.5% |
| Liga 2015/16 | 380 | 9,071 | 38.5% [36.7, 40.4] | 16.7% | 50.4% | 37.4% |
| Serie A 2015/16 | 380 | 9,877 | 39.8% [38.0, 41.6] | 16.9% | 51.8% | 40.6% |
| Ligue 1 2015/16 | 377 | 8,723 | 39.5% [37.3, 41.5] | 19.6% | 52.1% | 37.1% |
| Bundesliga 2015/16 | 34 | 830 | 39.9% [34.4, 45.4] | 18.6% | 51.4% | 36.6% |

Files: `results/study2_by_competition.csv`, `results/study2_differences.csv`, `results/study2_opponent_half_detail.csv`, raw shots in `results/study2_shots.csv.gz`.

**Limits.**
- `play_pattern` describes the start of the possession: a possession that starts with a corner can last a long time. The strict window bounds this bias, hence the gap between definitions.
- The men’s comparison covers 2015/16, the women’s competitions 2018-2025: football may have changed in between.
- Tournaments and leagues should be compared with care: few matches per tournament and very uneven opposition.
- The open data do not always cover every match of a season (Bundesliga 2015/16: 34 matches).
- Figures published elsewhere (for example about 23% over 12 leagues) rest on other definitions: they cannot be compared directly with these.

---

## Study 3 — Penalties: where, with which foot, and how often are they scored?

![Penalty map](figures/study3_penalties.png)

**Question.** Where do women take their penalties, with which foot, and does conversion change with the zone? Is it different for men?

**Data.** Same competitions as study 2: 362 women’s in-match penalties and 87 in shoot-outs (World Cups and Euros), 410 men’s in-match penalties (2015/16 leagues, no shoot-outs).

**Method.** End zone (`end_location`): three thirds of the goal in width, two halves in height, off target kept apart. On the map, zones are seen **by the goalkeeper**: her right is the shooter’s left. In the result files, sides are seen by the shooter. Natural side: the shooter’s left for a right-footed player, her right for a left-footed one. Conversion = goal. Wilson intervals for rates, Newcombe intervals for gaps. Power calculation: number of penalties needed to detect a 5-point gap (two-sided 5% test, 80% power).

**Results.**
1. **Same in-match conversion for women and men**: 76.2% [71.6, 80.3] against 75.1% [70.7, 79.1], a gap of +1.1 points [−5.0, +7.1]. **A null result, and an expected one**: detecting a 5-point gap would take about 1,070 penalties per group.
2. **Conversion drops in shoot-outs**: 60.9% [50.4, 70.5] over 87 penalties, or −15.3 points [−26.6, −4.7] compared with matches. More shots are also off target (6.9% against 1.9%).
3. **Women shoot low (79%) and rarely in the centre (6%, against 12% for men).** The most common zone is low, to the goalkeeper’s right (45%).
4. **No proven gap by zone or foot.** High shots are scored slightly more often by women (+10.4 points [−0.4, +18.8], 77 high shots), but without certainty. Going for the natural or the opposite side changes nothing measurable (+2.0 points [−6.9, +11.4]).
5. **The baseline to beat when predicting the direction.** Over the 355 on-target in-match women’s penalties, guessing at random gives 33%; guessing in proportion to the usual distribution, 46%; always answering “shooter’s left”, 55%. In shoot-outs (81 on target): 33%, 41% and 48%. A model that claims 17 right out of 20 (85%) has a Wilson interval of 64 to 95%: it should be compared with these rules, not with 33%.

Files: `results/study3_conversion.csv`, `study3_zones.csv`, `study3_side_by_foot.csv`, `study3_comparisons.csv`, `study3_baseline_to_beat.csv`.

**Limits.**
- Small sample: most comparisons cannot settle the question, and that is the result itself.
- For a saved shot, StatsBomb records where the goalkeeper touches the ball, not the zone aimed at.
- Shoot-outs only come from tournaments (World Cups, Euros), in-match penalties mostly from leagues: the pressure differs, but so do the takers.
- No information on the goalkeeper’s position or dive.
- Men’s comparison on 2015/16 only.

---

## Study 4 — Are the most intense styles more common in the WSL?

![Top-quarter test](figures/study4_top_quarter.png)

**Question.** The “SCOUTED Pro: Women’s Football Edition” report (SCOUTED × SkillCorner, December 2026) compares leagues with a simple test: what share of players reaches the level of the top 25% of Premier League players, position by position? Does this test, repeated with StatsBomb event statistics, give the same picture?

**Data.** Player-seasons from study 1 with at least 900 minutes: FA WSL (4 seasons), other women’s leagues (Frauen-Bundesliga, Liga F, Serie A Women 2023/24, NWSL). Reference: Premier League 2015/16. Men’s control group: Liga 2015/16, to see what the test gives between two men’s leagues.

**Method.** Most frequent position group of the season (defence, midfield, attack; goalkeepers excluded). For each per-90 statistic and position group, threshold = 75th percentile of Premier League players. If the style were just as common, 25% of women players would clear it.

**Results.**

| Per-90 statistic | WSL | Other women’s leagues | Liga 2015/16 (control) |
|---|---|---|---|
| Ball recoveries | 42% | 48% | 20% |
| Pressures | 39% | 48% | 28% |
| Progressive carries | 12% | 11% | 24% |
| Aerial duels | 4% | 4% | 23% |

1. **More pressures and ball recoveries** than the men’s threshold: 39% of WSL players clear the top quarter for pressures (65% of attackers), 42% for recoveries.
2. **Far fewer progressive carries and aerial duels**: 12% (4% of midfielders) and 4%.
3. **The men’s control group stays close to 25%** for these four statistics (20 to 28%): the gap seen in women’s leagues is not an artefact of the test.

Files: `results/study4_top_quarter.csv`, `study4_top_quarter_by_position.csv`.

**Limits.**
- Comparison with an old men’s season (2015/16), the only one available in full in the open data.
- A per-90 statistic also depends on possession time and match tempo: more pressures can mean more time spent without the ball, not a chosen style.
- Event data do not measure physical intensity: this test does not replace SkillCorner’s, which is based on tracking.

---

## Study 5 — Liga F: does passing more, phase by phase, go with points?

![Liga F, rank of each team by phase](figures/study5_phases_ligaf.png)

**Question.** Roberto López del Campo (LALIGA, Football Innovation Hub, December 2026) showed that in LALIGA 2025/26 the teams that pass most per minute of possession take more points. What about Liga F, and does it hold within the same team from one match to the next?

**Data.** Liga F 2023/24, 240 matches, 16 teams (StatsBomb Open Data).

**Method.**
- Phases by ball position: build-up (defensive third), progression (middle third), creation (final third), plus the counter-attack.
- Two definitions of the counter-attack, compared: **A**, possession tagged “From Counter” by StatsBomb; **B**, possession that starts in the team’s own half and reaches the final third within 15 seconds.
- Possession time: each action gets the time until the team’s next action, capped at 10 seconds.
- Link with points: between teams (season rate and points), within a team (gaps to its own average, match by match), and head-to-head (does the team that passes more win?).

**Results.**

| Phase | Share of time | Between teams (r) | Within a team (r) | The team that passes more wins |
|---|---|---|---|---|
| Overall | 100% | +0.56 | −0.14 | 51% (196 matches) |
| Build-up | 29% | +0.22 | −0.16 | 46% |
| Progression | 44% | +0.45 | −0.05 | 52% |
| Creation | 26% | +0.77 | −0.10 | 55% |
| Counter-attack A | 0.3% | −0.05 | −0.21 | 6 matches only |
| Counter-attack B | 14% | +0.57 | +0.02 | 53% |

1. **Within a team, no**: a team does not take more points on the days it passes more (−0.14, 95% CI −0.22 to −0.07). Passing more is not a match-by-match recipe.
2. **Between teams, a lead to confirm**: those that pass most took more points (+0.56, and +0.77 in the final third), but with 16 teams the 95% interval of the +0.56 runs from −0.05 to +0.85, and the link does not clearly show up in four other leagues (study 6). *(Reading corrected in December 2026: a first version said “between teams, yes”.)*
3. **The head-to-head is a coin toss**: the team that passes more wins 51% of the 196 decisive matches.
4. **The definition of the counter-attack changes everything**: 0.3% of possession time with A, 14% with B.

Files: `results/study5_results.csv`, `study5_ranks.csv`, `study5_team_matches.csv`.

**Limits.**
- A single season, 16 teams: the between-team correlation rests on 16 points (95% interval of +0.56: −0.05 to +0.85); see study 6, which repeats the calculation on five leagues.
- Possession time is rebuilt from the events, not measured.
- Correlation, not causation: a team in the lead may pass less to manage the game.

---

## Study 6 — Five women’s leagues: same link everywhere? Same style?

![Style matrix of five women’s leagues](figures/study6_league_styles.png)

**Questions.** (1) Does the Liga F result from study 5 hold in other leagues? (2) Does each women’s league have its own style?

**Data.** FA WSL, Frauen-Bundesliga, Liga F and Serie A Women 2023/24, NWSL 2023 (regular season): 766 matches, 62 teams (StatsBomb Open Data).

**Method.**
- Phases: same definitions as study 5 (counter-attack B). Points per match. Five leagues together: gaps to each league’s average. 95% intervals by bootstrap, over teams (between teams) or matches (within a team); Wilson for the head-to-head.
- Style: eight dimensions chosen before looking at the results, one value per team over the season, then the league average. Gap to the average of the five leagues, in standard deviations between teams of the same league. **A** at least +0.5; **B** between 0 and +0.5; **C** between −0.5 and 0; **D** −0.5 or less; **=** when the 95% interval (bootstrap over teams) contains 0. A letter says “more” or “less”, never “better”.
- Layout inspired by the physical matrix of SkillCorner and SCOUTED (December 2026), which is based on tracking data; here, events only.

**Result 1: passing more and taking points.**

| League | Between teams (r) | Within a team (r) | The team that passes more wins |
|---|---|---|---|
| FA WSL | −0.07 [−0.58, +0.58] | −0.02 [−0.13, +0.11] | 44% [35, 54], 108 matches |
| Frauen-Bundesliga | +0.31 [−0.26, +0.86] | −0.19 [−0.30, −0.08] | 45% [36, 55], 108 matches |
| Liga F | +0.56 [−0.05, +0.85] | −0.14 [−0.22, −0.07] | 51% [44, 58], 196 matches |
| Serie A Women | +0.14 [−0.46, +0.65] | +0.00 [−0.12, +0.11] | 54% [45, 63], 107 matches |
| NWSL 2023 | −0.10 [−0.58, +0.35] | −0.09 [−0.19, +0.01] | 45% [36, 55], 99 matches |
| Five leagues | +0.29 [+0.01, +0.51] | −0.10 [−0.14, −0.05] | 49% [45, 52], 618 matches |

1. **The between-team link seen in Liga F does not clearly show up elsewhere**: the intervals are wide (10 to 16 teams per league) and all contain 0, Liga F included. With the five leagues together, it is weak (+0.29 [+0.01, +0.51]), and clearer in the final third (+0.41 [+0.13, +0.60]).
2. **Within a team, the absence of gain is confirmed**: −0.10 [−0.14, −0.05]. Passing more than usual does not go with more points.
3. **The head-to-head is still a coin toss**: 49% of 618 decisive matches. In the defensive third, the team that passes more even wins less often (43% [39, 46]), perhaps because a team that is behind keeps the ball at the back for longer (not tested).

**Result 2: the style matrix.**

| Dimension | WSL | Frauen-Bundesliga | Liga F | Serie A | NWSL | League share |
|---|---|---|---|---|---|---|
| Passes per minute of possession | A | = | = | D | = | 10% |
| Share of long passes (32 m or more) | C | = | = | = | = | 1% |
| Share of forward passes (within 45° of straight ahead) | D | = | = | = | = | 3% |
| Forward carry metres per minute of possession | D | = | C | A | = | 14% |
| Share of possession time in fast transitions | D | = | = | A | = | 14% |
| Crosses per 100 final-third passes | D | A | = | = | = | 15% |
| Pressures per minute of opponent possession | = | = | = | D | = | 1% |
| Share of pressures in the attacking third | = | = | = | = | = | 0% |

“League share”: share of the gaps between teams explained by the league (omega squared).

1. **Style mostly belongs to teams**: the league explains 0 to 15% of the gaps, and 28 cells out of 40 show no clear difference.
2. **The WSL is the most recognisable**: more passes per minute of possession, fewer carries, fast transitions, crosses and forward passes.
3. **Serie A is its opposite**: fewer passes, more carries and transitions, and fewer pressures.
4. **High pressing does not set any league apart.**

Files: `results/study6_phases.csv`, `study6_style.csv`, `study6_teams.csv`, `study6_team_matches.csv.gz`. Command: `python scripts/study6_leagues.py` (downloads about 2.3 GB the first time).

**Limits.**
- One season per league; Serie A ends in two pools, so its schedule is unbalanced.
- 40 comparisons at 95%: one or two letters may be due to chance. “=” means “no clear difference”, not “identical”.
- Grades are relative to the five leagues in the study: they would change with others.
- Event data: no speed, no intensity, no off-ball runs.

---

## Study 7 — The big stadium: a good deal for women’s teams?

![Median attendance by club, usual ground and big stadium](figures/study7_big_stadium.png)

**Questions.** In the Women’s Super League, clubs play some matches in the main stadium of their men’s team. (1) How much bigger is the crowd, for the same team and comparable opponents? (2) Does the team keep its home advantage there?

**Data.** Wikipedia pages of the WSL and its clubs, 2018/19 to 2025/26 without 2020/21 (closed doors): 857 matches played, stadium known for 837, attendance known for 96%. Checked against StatsBomb Open Data (four seasons): identical scores on 457 matches; identical type of stadium on 435 of the 438 with a stadium recorded.

**Method** (set before looking at the results; detail in `src/studies/stadium.py`).
- Big stadium: main stadium of the men’s team at that date. The effect is read in the 52 club-seasons (14 clubs) that played in both types of stadium: each team is compared with itself.
- Stands: logarithm of attendance, adjusted for club-season, opponent and weekend. Result: a multiplier.
- Pitch: difference in goals, then in points, adjusted for the strength of both teams in the same season. 95% intervals, errors clustered by club-season.
- When the two clubs’ pages disagree, the home club’s page wins. One stadium corrected by hand: Manchester United – West Ham on 25 March 2023, played at Old Trafford.

**Results.**

| Measure | Effect of the big stadium | 95% CI | Matches (big stadium) |
|---|---|---|---|
| Attendance | ×4.7 | ×3.9 to ×5.7 | 531 (128) |
| Difference in goals | −0.04 | −0.41 to +0.33 | 837 (128) |
| Difference in points | −0.03 | −0.49 to +0.44 | 837 (128) |

1. **Stands: nearly five times the crowd**, with large gaps between clubs: median attendance of 42,319 for Arsenal, 2,261 for Leicester.
2. **Pitch: no visible change, but no proof that there is none.** The interval is wider than the usual home advantage itself (+0.13 goals, from about 0 to +0.27).
3. **The raw comparison is misleading.** Without adjustment, goal difference falls from +0.49 to −0.02 in the big stadium. The reason: the six most-followed clubs make up 64% of opponents in the big stadium, against 43% elsewhere.
4. **Exploratory: the multiplier is falling**, by about 20% per season for the same clubs (×0.80 [0.74, 0.86]). Two possible explanations, not separated here: crowds at the usual ground have grown, and clubs open the big stadium to more matches.

**Robustness.** The multiplier stays between ×4.4 and ×6.2 without Arsenal, without Chelsea, without Leicester, without the matches at a disputed stadium, or by period. No variant shows a clear effect on the pitch.

**Limits.**
- Clubs choose their fixtures: the adjustment covers the opponent and the weekend, not promotion, ticket prices or stakes. The multiplier is not what a match picked at random would gain.
- Announced attendance may count tickets sold or given away, not people present.
- Revenue and the cost of opening the stadium are not measured: the study does not say whether it pays off.
- Everton 2025/26 plays at Goodison Park, the men’s team’s former stadium, counted as the usual ground; without that season, nothing changes.

Files: `results/study7_results.csv`, `study7_clubs.csv`, `study7_raw.csv`, `study7_matches.csv` (taken from Wikipedia, CC BY-SA 4.0).
