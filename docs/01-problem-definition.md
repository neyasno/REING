# 1. Problem definition

## System context

`t` is an open-source command-line task manager written in Python (upstream: <https://github.com/sjl/t>, MIT licence).
A user keeps one or more task lists as plain-text files and works with them from the shell:

```
t Buy milk            # add a task, prints its short ID
t                     # list unfinished tasks
t -f 3                # finish task 3
t -e 3 s/milk/bread/  # edit a task
```

Task files are human-editable text; many users keep them in Dropbox or a git repository and edit them by hand.

```mermaid
flowchart LR
    U[User in a terminal] -->|command line| T[t.py]
    T -->|read / write| F[(Task files:<br/>tasks, .tasks.done)]
    E[Text editor / Dropbox / git] -->|edit, sync| F
```

## Stakeholders

| Stakeholder | Interest | Influence |
|---|---|---|
| End users (developers using the CLI) | Their task files keep working; commands behave the same | Medium |
| Maintainer (owner of the repository) | Code that is easy to understand and safe to change | High |
| Contributors (15 people in the history) | Clear structure and tests so a pull request can be reviewed quickly | Low |
| Packagers / distributions | Runs on supported Python 3 versions, no deprecated modules | Low |
| Course examiner | Evidence of management and reengineering decisions | High (for this project) |

## Business problem

The tool still works, but the code is legacy:

- it was written for Python 2.5 (2009) and still carries Python 2 code;
- all responsibilities are in one 343-line file, so every change touches the same file (60 of 88 commits);
- it uses the deprecated `optparse` module;
- the only tests are shell (cram) scripts that do not run on Windows and do not measure coverage;
- there are reproducible defects: non-portable file encoding, and crashes with a Python traceback on bad input.

As a result, changes are slow and risky, and new contributors cannot check their changes on every platform.

## Constraints

- **Backward compatibility:** existing task files, task IDs and command-line options must keep working.
- **No new runtime dependencies:** the tool must stay a small, standard-library-only program.
- **Resources:** one developer, part-time, fixed deadline.
- **Scope:** reengineering of the existing tool only; no new features.

## Modernization objectives (SMART)

| ID | Objective | Measure | Target |
|---|---|---|---|
| O1 | Make the code modular and easier to maintain | Number of responsibilities per module; complexity of `_main` | Storage, task logic and CLI in separate modules; `_main` complexity ≤ 5 (was 10) |
| O2 | Add an automated regression safety net | Python tests + line coverage, runs on Windows and Linux | ≥ 90 % coverage; all legacy cram tests still pass |
| O3 | Remove outdated code and known defects | Pylint score; reproducible defects TD6–TD9 | Pylint ≥ 9.5 (was 8.82); 0 of the 5 defects (TD6–TD9, TD12) reproducible |
| O4 | Automate quality and security checks | CI pipeline on every push / pull request | Lint, tests, coverage, bandit, pip-audit run automatically |
| O5 | Safe release | Release tag and tested rollback procedure | `v2.0.0` released; rollback to `legacy-baseline` demonstrated |

All targets are checked in [05-validation-and-rollback.md](05-validation-and-rollback.md) and in [metrics/comparison.md](metrics/comparison.md).
