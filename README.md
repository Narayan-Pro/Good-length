# Good Length

A scouting website for the Indian Premier League (IPL). It gives 199 players a score out of 100 from ball-by-ball data.

![Two players on the Compare page](preview.png)

## Pages

- **Player:** score, pick verdict, 2026 form, strike rate or economy in each over, and every innings
- **Compare:** two batters, bowlers or all-rounders side by side
- **Best for a role:** the top players for each job, or in the best 2026 form
- **Your XI:** build a team of 11 and see its weakest phase
- **Method:** all the rules

## How the score works

1. The innings has four phases: overs 1–6, 7–10, 11–15 and 16–20.
2. In each phase, a player is ranked from 0 to 100 against the other players.
   - Batter: strike rate against the match average 50%, runs per innings 30%, few dot balls 20%
   - Bowler: economy against the match average 50%, wickets per match 35%, dot balls 15%
3. The base score is the mean of his phases, weighted by balls.
4. The role score is the rank of his base score among players with the same role.
5. The 2026 form score uses the same method with only the 2026 balls.

Scores use IPL 2024, 2025 and 2026, and all seasons count the same.

## Limits

- The score describes past results. It is not tested as a prediction.
- It does not include price, injuries, fielding, matchups or matches outside the IPL.

## Run it on your computer

```
python -m http.server
```

Then open http://localhost:8000. The page cannot load its data if you open the file directly.

## Calculate the scores again

1. Download the IPL JSON files from [Cricsheet](https://cricsheet.org/downloads/) and unzip them in one folder.
2. Copy the files from `scripts` into that folder.
3. Run `python scout_scores.py`, then `python player_overs.py`.
4. Copy `scout_players.json` to `data.json` and `player_overs.json` to `overs.json`.

## Data

Contains information from Cricsheet, which is made available under the ODC Attribution License. See `DATA_LICENSE.md`.

This is an independent project. It has no link with the IPL or its teams.
