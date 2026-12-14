# Baseline (before reengineering)

Snapshot of the legacy system at git tag `legacy-baseline` (commit `815ccaf`, upstream `sjl/t`, 2020-04-11).
Raw tool output is in this folder; tool versions are in `tools.txt`.

## Code metrics (`t.py`)

| Metric | Value | Tool |
|---|---|---|
| Lines of code (LOC / SLOC) | 343 / 218 | radon raw |
| Files with production code | 1 (`t.py`) | — |
| Average cyclomatic complexity | 3.87 (A) | radon cc |
| Most complex blocks | `_prefixes` 11 (C), `_main` 10 (B), `TaskDict.__init__` 9, `TaskDict.write` 9 | radon cc |
| Maintainability index | 43.19 (A) | radon mi |
| Pylint score | 8.82 / 10, 24 messages | pylint |
| Security findings | 1 High (B324: SHA1 used for IDs) | bandit |
| Dependency vulnerabilities | 0 | pip-audit |
| Automated Python tests / coverage | 0 / not measurable (only cram shell tests) | — |

## Repository history

- 97 commits (88 non-merge) from 2009-08-26 to 2020-04-11; 48 of them in 2009, then a long tail of small fixes.
- 15 authors; one maintainer made 73 of 88 non-merge commits (bus factor = 1).
- `t.py` is the hotspot: 60 of 88 non-merge commits change it. Only 6 of those 60 also changed tests.
- Released versions: `v1.0.0`, `v1.1.0`, `v1.2.0` (semantic versioning already in use).

## Technical debt found

| # | Finding | Type | Evidence |
|---|---|---|---|
| TD1 | All responsibilities (parsing the file format, storage, task logic, CLI) in one module | Architecture | `t.py` |
| TD2 | Duplicated path/file logic in `TaskDict.__init__` and `TaskDict.write` | Code smell (duplication) | `t.py:138-142`, `t.py:242-246` |
| TD3 | `_main` is a long if/elif chain handling every command | Code smell (long method) | radon cc = 10 |
| TD4 | Python 2 leftovers: `__future__`, `object` base, `super(Cls, self)`, `sys.exc_info()` | Outdated code | pylint R1725, R0205 |
| TD5 | `optparse` is deprecated (superseded by `argparse`) | Outdated dependency | `t.py:9` |
| TD6 | Files opened without encoding: task files are written in the OS code page (cp1251 on Windows), so the same list is not portable between systems | Bug / portability | pylint W1514; manual test |
| TD7 | Invalid regex in `--edit s/(/x/` crashes with a traceback | Bug / error handling | manual test |
| TD8 | A directory used as list name crashes with `InvalidTaskfile` traceback (not handled in `_main`) | Bug / error handling | manual test |
| TD9 | Metadata containing `:` crashes the parser (`ValueError`) | Bug / robustness | `t.py:67`, manual test |
| TD10 | Tests are cram shell scripts: they do not run on Windows and give no coverage | Test debt | cram fails on Windows |
| TD11 | SHA1 flagged by bandit (used only as an ID, not for security) | Security finding (false positive to document) | bandit B324 |
| TD12 | An unreadable task file crashes with a `BadFile` traceback: `TaskDict` is created outside the `try` block in `_main` | Bug / error handling | found by the new regression tests (B2) |
