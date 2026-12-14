# 2. Current-state assessment (reverse engineering)

Analysed version: git tag `legacy-baseline` (commit `815ccaf`). Raw evidence: [metrics/baseline/](metrics/baseline/).

## Software life cycle

| Period | What happened (from `git log`) |
|---|---|
| 2009 | Initial development: 48 commits, first releases `v1.0.0`–`v1.2.0`, cram tests added |
| 2010–2014 | Small fixes, 33 commits |
| 2016–2020 | Maintenance mode: 16 commits, mostly merged pull requests from outside contributors |
| 2020–today | No activity |

The project followed an informal, ad-hoc process: no issue tracker in the repository (a `bugs` file was used),
no CI, no changelog. One maintainer made 73 of 88 non-merge commits (**bus factor = 1**).
`t.py` changed in 60 of 88 non-merge commits, but only 6 of those 60 also changed tests:
the code grew without matching tests.

## Current architecture

Everything is in one module. Static structure recovered from the code (`pyreverse` + manual reading):

```mermaid
flowchart TB
    subgraph t.py [t.py — 343 lines]
        CLI["CLI<br/>_build_parser() — optparse<br/>_main() — if/elif chain, error messages"]
        TD["TaskDict class<br/>add / edit / finish / remove / print_list<br/>__init__ reads files · write() writes files"]
        FMT["File format helpers<br/>_task_from_taskline · _tasklines_from_tasks"]
        ID["IDs<br/>_hash (SHA1) · _prefixes"]
        EXC["Exceptions<br/>InvalidTaskfile · AmbiguousPrefix · UnknownPrefix · BadFile"]
    end
    CLI --> TD
    TD --> FMT
    TD --> ID
    TD --> EXC
    CLI --> EXC
    TD -->|open / os.path| FS[(task files)]
    CLI -->|optparse, sys| STD[standard library]
```

Problems in this structure:

- `TaskDict` mixes **domain logic** (tasks, prefixes) with **storage** (paths, file I/O) and **presentation** (`print_list`, `print` in `add_task`).
- The path-building and directory check is **duplicated** in `TaskDict.__init__` and `TaskDict.write`.
- `_main` handles every command in one `if/elif` chain and also does the error formatting.

## Dependencies

- Runtime: standard library only (`os`, `re`, `sys`, `hashlib`, `operator`, `optparse`). `optparse` is deprecated since Python 3.2.
- Development: `cram` (shell-based test runner, only works on Unix-like systems).
- `pip-audit`: no known vulnerabilities.

## Quality metrics (baseline)

| Metric | Value |
|---|---|
| LOC / SLOC | 343 / 218 |
| Average cyclomatic complexity | 3.87 (A) |
| Highest complexity | `_prefixes` 11 (C), `_main` 10 (B), `TaskDict.__init__` 9, `TaskDict.write` 9 |
| Maintainability index | 43.19 |
| Pylint | 8.82 / 10 (24 messages) |
| Bandit | 1 High (B324: SHA1) |
| Python tests / coverage | 0 / not measurable |

## Technical debt and hotspots

The single hotspot is `t.py` (most changes × highest complexity). Inside it, the debt items are:

| # | Finding | Type | Priority (impact × effort) |
|---|---|---|---|
| TD1 | All responsibilities in one module | Architecture | High |
| TD2 | Duplicated path / file logic | Duplication | High |
| TD3 | Long `_main` if/elif chain | Long method | Medium |
| TD4 | Python 2 leftovers | Outdated code | Low |
| TD5 | Deprecated `optparse` | Outdated dependency | Medium |
| TD6 | Task files written in the OS code page (cp1251 on Windows), not portable | Defect | High |
| TD7 | Invalid regex in `--edit` crashes with a traceback | Defect | Medium |
| TD8 | Directory used as list name crashes with a traceback | Defect | Low |
| TD9 | `:` inside metadata crashes the parser | Defect | Medium |
| TD10 | Tests only in cram: no Windows, no coverage | Test debt | High |
| TD11 | Bandit flags SHA1 (used only for IDs, not for security) | Security finding | Low |
| TD12 | Unreadable task file crashes with a traceback (found later by the regression tests, B2) | Defect | Medium |

Reproduction of TD6–TD9 on the baseline (Python 3.12, Windows 11):

```
$ t -e 1 "s/(/x/"           -> re.error: missing ), unterminated subpattern
$ t --list <directory>      -> Traceback ... InvalidTaskfile
$ echo "abc | id:1, note:a:b" > broken; t --list broken
                            -> ValueError: too many values to unpack
$ t "Задача"; file tasks    -> ISO-8859 text (cp1251), not UTF-8
```
