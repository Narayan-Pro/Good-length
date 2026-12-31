# Good Length

A scouting website for cricket. It gives players a score out of 100 from ball-by-ball data, in three formats:

| Format | Players | Matches used for the score |
|---|---|---|
| IPL | 199 | 219 matches, 2024 to 2026 |
| Men's T20 Internationals | 245 | 288 matches between 11 teams, January 2024 to 13 December 2026 |
| Men's One-Day Internationals | 287 | 395 matches between 11 teams, January 2021 to December 2026 |

**Open the site:** https://narayan-pro.github.io/Good-length/

![Two players on the Compare page](preview.png)

## Pages

- **Player:** score, verdict, recent form, his score in the other formats, strike rate or economy in each over, and every innings
- **Compare:** two batters, bowlers or all-rounders side by side
- **Teams:** open a team, for example England, and see its players by role
- **Roles:** the top players for each job, or in the best recent form
- **Your XI:** build a team of 11 and see its weakest phase
- **Method:** all the rules for each format

## How the score works

1. The innings has phases. IPL and T20 Internationals: overs 1–6, 7–10, 11–15 and 16–20. One-Day Internationals: overs 1–10, 11–40 and 41–50.
2. In each phase, a player is ranked from 0 to 100 against the other players in the same format.

| | IPL and T20 International | One-Day International |
|---|---|---|
| Batter | strike rate 50%, runs per innings 30%, few dot balls 20% | batting average 50%, strike rate 35%, few dot balls 15% |
| Bowler | economy 50%, wickets per match 35%, dot balls 15% | economy 40%, wickets per match 40%, dot balls 20% |

3. Strike rate and economy are compared with the average of the same phase in the same match. For internationals, this is also changed for the strength of both teams.
4. The base score is the mean of his phases, weighted by balls.
5. The role score is the rank of his base score among players with the same role.
6. The form score uses the same method with only the recent balls: 2026, or 2025 and 2026 for One-Day Internationals.

A score compares players in one format only. You cannot subtract an IPL score from a One-Day International score.

## Limits

- The score describes past results. It is not a prediction.
- It does not include price, injuries, fielding, or pace and spin matchups.
- Afghanistan is not in the international data, because Cricsheet withholds its matches.

## Run it on your computer

```
python -m http.server
```

Then open http://localhost:8000. The page cannot load its data if you open the file directly.

## Calculate the scores again

Download the JSON files from [Cricsheet](https://cricsheet.org/downloads/). Use one folder for each format, and copy the files from `scripts` into it.

| Format | Run these | Then copy |
|---|---|---|
| IPL | `scout_scores.py`, `player_overs.py` | `scout_players.json` to `data/ipl.json`, `player_overs.json` to `data/ipl-overs.json` |
| T20 International | `t20i_scores.py`, `t20i_overs.py` | `t20i_players.json` to `data/t20i.json`, `t20i_overs.json` to `data/t20i-overs.json` |
| One-Day International | `odi_scores.py`, `odi_overs.py` | `odi_players.json` to `data/odi.json`, `odi_overs.json` to `data/odi-overs.json` |

## Data

Contains information from Cricsheet, which is made available under the ODC Attribution License. See `DATA_LICENSE.md`.

This is an independent project. It has no link with the IPL, the ICC, a team or a cricket board.
