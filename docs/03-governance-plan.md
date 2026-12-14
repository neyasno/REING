# 3. Project governance plan

## SDLC choice

| Approach | Fits this project? | Reason |
|---|---|---|
| Predictive (waterfall) | Partly | The deadline and the deliverables are fixed, but the amount of debt and the effect of each change are only known after analysis |
| Iterative / Agile (Scrum) | Partly | Short cycles and working software after each change are useful, but a full Scrum process (roles, ceremonies) is too heavy for one developer |
| **Hybrid (chosen)** | **Yes** | Fixed phases with a gate at the end of each phase (predictive), and inside the implementation phase short 1-week iterations with a prioritized backlog (iterative) |

Phases and gates:

1. **Analysis** → gate: baseline metrics and debt list accepted.
2. **Design** → gate: strategy and ADRs accepted.
3. **Implementation** (2 iterations) → gate: CI green, all tests pass.
4. **Evaluation & release** → gate: success criteria met, rollback tested.

## Scope

In scope: tests, CI pipeline, modular refactoring of `t.py`, removal of Python 2 code, `optparse` → `argparse`, fixes for TD6–TD9, release `v2.0.0`, rollback procedure.
Out of scope: new features, new storage format, packaging to PyPI, GUI.

## Prioritized backlog

Priority uses MoSCoW. Each item links to the debt items from [02-current-state.md](02-current-state.md).
Every commit message refers to its backlog ID (for example `B4: ...`), which gives traceability from requirement to code.

| ID | Backlog item (user story) | Debt | MoSCoW | Acceptance criteria |
|---|---|---|---|---|
| B1 | As a maintainer I want baseline metrics and a debt list, so that improvements can be measured | — | Must | Metrics stored in `docs/metrics/baseline` |
| B2 | As a maintainer I want Python regression tests of the current behaviour, so that refactoring cannot silently change it | TD10 | Must | Tests pass on the legacy code; run on Windows and Linux |
| B3 | As a contributor I want CI on every push and pull request, so that broken changes are visible | TD10 | Must | Workflow runs lint, tests, coverage, bandit, pip-audit, legacy cram tests |
| B4 | As a maintainer I want storage, task logic and CLI in separate modules | TD1, TD2 | Must | 3 modules + thin CLI; all tests unchanged and green |
| B5 | As a maintainer I want a simple CLI dispatcher on `argparse` | TD3, TD5 | Must | `_main` complexity ≤ 5; all CLI tests green |
| B6 | As a maintainer I want Python 2 leftovers removed | TD4, TD11 | Should | No `__future__`, `object` base, old `super()`; bandit 0 High |
| B7 | As a user I want clear error messages instead of tracebacks | TD7, TD8, TD9, TD12 | Should | Each case returns `error: ...` and exit code 1 |
| B8 | As a user I want UTF-8 task files that work on every OS, with old files still readable | TD6 | Should | New files are UTF-8; old cp1251 files are still read |
| B9 | As a user I want a versioned release and a way back | — | Must | Tag `v2.0.0`, CHANGELOG, rollback procedure tested |
| B10 | As the examiner I want before/after evidence and a report | — | Must | Comparison table, report, slides |

## Change control

- `master` holds released code only. Every change is made on a branch named after its backlog item
  (for example `refactor/B4-split-modules`) and merged with a merge commit (`--no-ff`), which plays the role of a pull request.
- On GitHub `master` is protected: merge only when the CI pipeline is green.
- A change that is not in the backlog is first added to the backlog with a priority; *Must* items cannot be dropped without changing the plan.
- Releases use semantic versioning. `v2.0.0` is a major version because the minimum Python version changes.

## Effort estimation (PERT, hours)

Three-point estimate: E = (O + 4M + P) / 6, standard deviation σ = (P − O) / 6.

| ID | Optimistic | Most likely | Pessimistic | Expected E | σ |
|---|---|---|---|---|---|
| B1 | 3 | 5 | 8 | 5.2 | 0.8 |
| B2 | 4 | 6 | 10 | 6.3 | 1.0 |
| B3 | 2 | 3 | 6 | 3.3 | 0.7 |
| B4 | 4 | 6 | 10 | 6.3 | 1.0 |
| B5 | 2 | 4 | 6 | 4.0 | 0.7 |
| B6 | 1 | 2 | 3 | 2.0 | 0.3 |
| B7 | 2 | 3 | 5 | 3.2 | 0.5 |
| B8 | 2 | 3 | 6 | 3.3 | 0.7 |
| B9 | 1 | 2 | 4 | 2.2 | 0.5 |
| B10 | 8 | 12 | 18 | 12.3 | 1.7 |
| **Total** | 29 | 46 | 76 | **48.1** | **2.7** |

Total σ = √(Σσ²) ≈ 2.7 h, so the 95 % estimate is about 48 + 2 × 2.7 ≈ **54 hours**.
With about 8 hours per week this fits the 6-week schedule below.

## Schedule

Planned in weeks from the project start (about 8 hours per week).

| Week | Phase | Backlog items | Gate at the end |
|---|---|---|---|
| 1 | Analysis | B1 | Baseline metrics and debt list |
| 2 | Design | strategy, ADRs | Strategy accepted |
| 3 | Iteration 1 | B2, B3 | Tests green on legacy code, CI running |
| 4 | Iteration 2 | B4, B5, B6, B7, B8 | All tests green, quality gates raised |
| 5 | Evaluation and release | B9 | Success criteria met, rollback tested, `v2.0.0` |
| 6 | Reporting | B10 | Report and slides |

**Plan vs actual.** The implementation was done with AI assistance (see the report's appendix on AI use), so the
actual elapsed time was much shorter than the plan: all project commits are dated 2026-12-14.
The order of the work, the gates and the branch per backlog item followed the plan.

## Responsibilities (RACI)

The project has one developer, so one person holds several roles. R = responsible, A = accountable, C = consulted, I = informed.

| Activity | Developer (student) | Maintainer / product owner role | Examiner | Users |
|---|---|---|---|---|
| Analysis and metrics | R, A | C | I | — |
| Strategy and ADRs | R | A | C | I |
| Implementation and tests | R, A | C | — | — |
| Release and rollback | R | A | I | I |
| Report and defence | R, A | — | C | — |

## Risk register

Score = probability (1–3) × impact (1–3).

| ID | Risk | P | I | Score | Response | Owner |
|---|---|---|---|---|---|---|
| R1 | Refactoring changes behaviour and breaks users' workflows | 2 | 3 | 6 | Mitigate: write regression tests first (B2), keep legacy cram tests in CI | Developer |
| R2 | Encoding change makes old non-ASCII task files unreadable | 2 | 3 | 6 | Mitigate: read UTF-8 with fallback to the old encoding; back up files before upgrade | Developer |
| R3 | `argparse` parses some command lines differently from `optparse` | 2 | 2 | 4 | Mitigate: use intermixed parsing; all CLI tests must pass unchanged | Developer |
| R4 | Schedule overrun (one part-time developer) | 2 | 2 | 4 | Mitigate: MoSCoW, *Should* items can move to a later release | Developer |
| R5 | Tests pass on one OS but not on another | 2 | 2 | 4 | Mitigate: run tests on Windows locally and on Linux in CI | Developer |
| R6 | Security tools report false positives (SHA1) | 3 | 1 | 3 | Accept / document: SHA1 is used only for IDs; mark it `usedforsecurity=False` | Developer |

## Stakeholder communication

| Stakeholder | What | Channel | When |
|---|---|---|---|
| Maintainer | Backlog status, merged changes | GitHub Issues / Project board, merge commits | Each iteration |
| Users | What changed, how to upgrade or roll back | `CHANGELOG.md`, README, release notes | At release |
| Contributors | How to run tests, branch rules | README, CI results on pull requests | Continuous |
| Examiner | Evidence and decisions | Technical report, slides, repository | At submission and defence |
