# coding-team-bench

Does a team of AI agents write better software than a single agent?

This repository is a public, reproducible experiment. A small piece of software is
described the way a non-programmer would describe it ([BRIEF.md](BRIEF.md)). Two setups
build it from that description:

- **Solo:** one coding agent in one sandbox.
- **Team:** one agent per role, each in its own sandbox: analyst (writes the spec),
  architect (modules and interfaces), three developers working in parallel, and a tester.

Both setups use the same model (Qwen3.6 35B-A3B, served next to the sandboxes, no external
API keys), the same brief, and the same token and time budget. Each setup runs three times.

## How it is scored

The only fixed interface is in the brief: given a member file and a bank file, the program
must write `owed.csv` with the columns `member_id` and `amount`.

Every run is scored against hidden acceptance datasets that no agent sees. Each dataset
covers special cases from the brief (family cap, joining after June, split payments,
overpayments, misspelled names, member numbers in the payment text, one parent paying for
the family, honorary members, unmatched payments). The score is the share of exactly
correct amounts per dataset, plus whether the program crashed.

**The hidden datasets and the scoring script are published here only after all runs are
finished**, so no later run can learn from them.

We also record wall time, tokens, sandbox minutes, cost, tester and developer rounds, merge
conflicts, and how many special cases the written spec covered.

## Repository layout

| Path | Content |
|---|---|
| `BRIEF.md` | The task, exactly as every run receives it |
| `examples/` | The example files attached to the brief |
| `run/<setup>-<n>` branches | One branch per run, with the full git history the agents wrote |
| `results/` | Scores and measurements (after the runs) |
| `hidden/` | Hidden datasets and scorer (after all runs) |

## Rules for the runs

- Each role commits under its own author name (`analyst-agent`, `architect-agent`,
  `dev-agent-a`, `dev-agent-b`, `dev-agent-c`, `tester-agent`, `solo-agent`).
- Sandboxes have no internet access. Agents cannot read this repository or earlier runs.
- Agents never hold a GitHub credential. An orchestrator outside the sandboxes pushes each
  run branch after the run has ended.
- Logs are published with infrastructure details (host names, addresses) removed and
  nothing else changed.
- `main` is protected. Runs only ever push their own `run/...` branch.

## Status

Setup in progress. Runs are planned for the end of December 2026. The write-up will be
published on [dev.to/thomasmetz](https://dev.to/thomasmetz) and linked here.

Sandboxes and model are provided by [getrollouts.dev](https://getrollouts.dev).

## License

MIT, see [LICENSE](LICENSE).
