# 5. Validation and rollback

## Success criteria

The release `v2.0.0` is accepted only if all criteria hold. Results: [metrics/comparison.md](metrics/comparison.md).

| ID | Criterion | Target | How it is checked |
|---|---|---|---|
| S1 | Behaviour unchanged | 100 % of legacy cram tests and Python regression tests pass | CI jobs `tests` and `legacy-cram` |
| S2 | Test coverage | ≥ 90 % line coverage | `pytest --cov` in CI |
| S3 | Modularity | Storage, task logic, CLI in separate modules; `_main` complexity ≤ 5 | Code structure, `radon cc` |
| S4 | Code quality | Pylint ≥ 9.5; no function worse than the baseline maximum (11) | `pylint`, `radon cc` |
| S5 | Defects | TD6–TD9 and TD12 not reproducible | Dedicated regression tests |
| S6 | Security | Bandit: 0 High / Medium; pip-audit: 0 known vulnerabilities | CI job `security` |
| S7 | Compatibility | Task files written by the legacy version are read with the same IDs | Regression tests with legacy files |
| S8 | Recoverability | Rollback to `legacy-baseline` done and verified in under 5 minutes | Rollback drill, log in `docs/evidence/` |

## Quality and security checks (CI pipeline)

File: `.github/workflows/ci.yml`. Runs on every push and pull request.

| Job | Checks | Fails when |
|---|---|---|
| `lint` | `pylint` | score < 9.5 |
| `tests` | `pytest` with coverage on Ubuntu and Windows | any test fails or coverage < 90 % |
| `legacy-cram` | original cram tests of the legacy project (Ubuntu) | any output differs |
| `security` | `bandit` (code), `pip-audit` (dependencies) | any finding |

## Release procedure

1. All backlog items of the release merged into `master`, CI green.
2. Version in `setup.py` and `CHANGELOG.md` updated.
3. Annotated tag `vX.Y.Z` created and pushed.

## Rollback procedure

When to roll back: a user reports lost or unreadable tasks, or a defect that blocks daily use and cannot be fixed within one day.

**Before upgrading (users):** copy the task directory, for example `cp -r ~/tasks ~/tasks-backup-before-v2`
(needed because of the one-way UTF-8 migration, see ADR-003).

**Code rollback (installed from the repository):**

```
git fetch --tags
git checkout legacy-baseline        # or the previous release tag
pip install .                       # reinstall the old version
t                                   # the old version lists the tasks
```

**Repository rollback (maintainer)**, when a merged change must be undone on `master` without rewriting history:

```
git revert -m 1 <merge-commit>      # creates a new commit that undoes the merge
git push                            # CI runs again on the reverted code
```

**Data rollback:** restore the backup copy of the task directory if non-ASCII text looks wrong in the old version.

**Verification after rollback:**

1. `t` lists the same tasks as before the upgrade (compare with the backup).
2. The legacy cram tests pass on the checked-out code.

## Limitations

- The rollback of data is manual (backup copy); there is no automatic down-migration of the file encoding.
- Help and usage texts differ slightly after the move to `argparse`.
- The legacy cram tests only run on Unix-like systems; on Windows the Python tests are used.
