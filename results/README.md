# Results

Score = share of exactly correct lines in owed.csv over 8 hidden datasets (0 if the program crashed or wrote no owed.csv).
LLM cost at list price ($0.06 per million input tokens, $0.75 per million output tokens). Branch `run/<name>` holds each run.

| Run | Series | Score | Crashes (of 8) | Wall time | LLM cost | Agents | Steps |
|---|---|---|---|---|---|---|---|
| `solo-1` | 1 | 0.27 | 0 | 12.1 min | $0.131 | 2 | 62 |
| `solo-2` | 1 | 0.59 | 0 | 10.3 min | $0.163 | 3 | 85 |
| `solo-3` | 1 | 0.13 | 0 | 3.6 min | $0.080 | 2 | 54 |
| `team-1` | 1 | 0.56 | 0 | 19.2 min | $0.319 | 10 | 200 |
| `team-2` | 1 | 0.00 | 8 | 15.8 min | $0.315 | 18 | 329 |
| `team-3` | 1 | 0.00 | 8 | 12.4 min | $0.301 | 10 | 203 |
| `s2-solo-1` | 2 | 0.57 | 1 | 5.9 min | $0.115 | 2 | 45 |
| `s2-solo-2` | 2 | 0.36 | 0 | 10.8 min | $0.149 | 3 | 77 |
| `s2-solo-3` | 2 | 0.64 | 0 | 20.1 min | $0.265 | 6 | 180 |
| `s2-team-1` | 2 | 0.00 | 8 | 34.2 min | $0.465 | 6 | 134 |
| `s2-team-2` | 2 | 0.00 | 8 | 19.4 min | $0.418 | 10 | 235 |
| `s2-team-3` | 2 | 0.16 | 0 | 26.2 min | $0.494 | 10 | 239 |

Series 1, solo: mean score 0.33
Series 1, team: mean score 0.19
Series 2, solo: mean score 0.53
Series 2, team: mean score 0.05

Series 2 adds a CI step for both setups: after every solo session and after every team merge, the orchestrator runs `run.sh` on the example files in a fresh sandbox and passes the result (CI.md) to the next session or role. Fix rounds have 25 steps instead of 15.
