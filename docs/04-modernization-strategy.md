# 4. Modernization strategy

## Alternatives

| ID | Alternative | Short description |
|---|---|---|
| A1 | Patch only | Keep one file, fix the four defects, nothing else |
| A2 | **Incremental refactoring into modules** | Tests first, then split `t.py` into storage / task logic / CLI, migrate to `argparse`, fix defects, keep file format and CLI |
| A3 | Rewrite from scratch | New implementation (for example with SQLite storage), new tests |
| A4 | Replace with an existing tool | Move users to another task manager (for example todo.txt CLI) |
| A5 | Service extraction | Expose tasks through a small web API service and make the CLI a client |

## Decision matrix

Scores from 1 (bad) to 5 (good). Weights reflect the constraints in [01-problem-definition.md](01-problem-definition.md):
compatibility and low risk matter most because users' files must keep working.

| Criterion | Weight | A1 | A2 | A3 | A4 | A5 |
|---|---|---|---|---|---|---|
| Cost / effort (business) | 0.25 | 5 | 4 | 1 | 3 | 1 |
| Regression risk (technical) | 0.25 | 4 | 4 | 1 | 2 | 2 |
| Maintainability gain (technical) | 0.20 | 1 | 4 | 5 | 3 | 2 |
| Compatibility of files and CLI (business) | 0.20 | 5 | 5 | 2 | 1 | 3 |
| Time to value (business) | 0.10 | 5 | 4 | 1 | 3 | 1 |
| **Weighted score** | 1.00 | 3.95 | **4.20** | 2.00 | 2.35 | 1.85 |

**Selected: A2 — incremental refactoring into modules.**

Rationale:

- A1 is cheap but does not meet objectives O1 and O2 (no modular structure, no test safety net), so its debt would come back.
  The scores of A1 and A2 are close; A2 wins because it is the only option that meets all objectives at an acceptable cost.
- A3 and A5 give a clean design but put the whole behaviour at risk and cost several times more.
  A web service (A5) also adds a server, a network and deployment that a single-user command-line tool does not need.
- A4 removes the code but breaks users' files and habits; the problem is the code, not the product.

## Target design

```mermaid
flowchart TB
    CLI["t.py — CLI only<br/>argparse parser · command table · error messages"]
    subgraph t_core [package t_core]
        TASKS["tasks.py<br/>TaskDict: add / edit / finish / remove / list<br/>prefixes"]
        STORAGE["storage.py<br/>task-file format · paths · read / write (UTF-8)"]
        ERR["errors.py<br/>all exceptions"]
    end
    CLI --> TASKS
    CLI --> ERR
    TASKS --> STORAGE
    TASKS --> ERR
    STORAGE --> ERR
    STORAGE --> FS[(task files — same format)]
```

Design rules:

- Dependencies go one way: CLI → tasks → storage. Storage knows nothing about the CLI.
- `TaskDict` no longer prints; it returns data and the CLI prints it.
- The file format, task IDs and command-line options stay the same.
- Only the standard library is used.

## Roadmap

Each step is small, keeps all tests green and can be released or reverted on its own.

| Step | Backlog | Change | Safety net |
|---|---|---|---|
| 1 | B2 | Python regression tests of current behaviour | Tests pass on legacy code |
| 2 | B3 | CI pipeline | Runs all checks on every push |
| 3 | B4 | Split modules (move code, no behaviour change) | Same tests, unchanged |
| 4 | B5, B6 | `argparse`, command table, Python 3 cleanup | Same tests, unchanged |
| 5 | B7, B8 | Defect fixes, UTF-8 files with legacy fallback | New tests for each defect |
| 6 | B9 | Release `v2.0.0`, rollback test | Release checklist |

Architecture decisions are recorded in [adr/](adr/).
