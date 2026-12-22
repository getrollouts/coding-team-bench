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
| `s3-solo-1` | 3 | 0.66 | 0 | 6.2 min | $0.124 | 2 | 53 |
| `s3-solo-2` | 3 | 0.53 | 0 | 3.3 min | $0.078 | 1 | 31 |
| `s3-solo-3` | 3 | 0.59 | 0 | 6.1 min | $0.119 | 2 | 62 |
| `s3-team-1` | 3 | 0.64 | 0 | 19.5 min | $0.448 | 17 | 285 |
| `s3-team-2` | 3 | 0.45 | 0 | 18.1 min | $0.452 | 17 | 282 |
| `s3-team-3` | 3 | 0.64 | 0 | 20.5 min | $0.498 | 17 | 305 |

Series 1, solo: mean score 0.33, mean cost $0.124, mean wall time 8.7 min
Series 1, team: mean score 0.19, mean cost $0.312, mean wall time 15.8 min
Series 2, solo: mean score 0.53, mean cost $0.176, mean wall time 12.3 min
Series 2, team: mean score 0.05, mean cost $0.459, mean wall time 26.6 min
Series 3, solo: mean score 0.59, mean cost $0.107, mean wall time 5.2 min
Series 3, team: mean score 0.57, mean cost $0.466, mean wall time 19.4 min

Series 1: solo agent vs. a team of analyst, architect and three developers, no coordinating role.
Series 2 adds a CI step for both setups: after every solo session and after every team merge, the orchestrator runs `run.sh` on the example files in a fresh sandbox and passes the result (CI.md) to the next session or role. Fix rounds have 25 steps instead of 15.
Series 3 adds a lead to the team (`harness/orchestrate3.py`). The lead writes no code. After each round the orchestrator builds a review packet (`harness/lead_packet.py`: run.sh output, interface test, unimplemented stubs, the SPEC table) and the lead turns it into TASKS.md with one task list per developer (`harness/lead_single.py`, one model call, no tools). Developers fix only the files they own. At most 3 fix rounds, team budget $0.50, per-role cost caps, 8192 max output tokens per call. The solo agent runs with the same model settings and a $0.10 cap per session.
