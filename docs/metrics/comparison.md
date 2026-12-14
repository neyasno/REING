# Before / after comparison

Before: tag `legacy-baseline` ([baseline/](baseline/)). After: tag `v2.0.0` ([after/](after/)).
Same tools and versions ([baseline/tools.txt](baseline/tools.txt)), Windows 11, Python 3.12.

## Metrics

| Metric | Before | After | Change |
|---|---|---|---|
| Production modules | 1 (`t.py`) | 4 (`t.py`, `t_core/tasks.py`, `storage.py`, `errors.py`) | responsibilities separated |
| SLOC (all production code) | 218 | 253 | +16 % (new error handling, module headers) |
| Average cyclomatic complexity | 3.87 | 2.78 | −28 % |
| Complexity of `_main` | 10 | 3 | −70 % |
| Highest complexity | 11 (`_prefixes`) | 11 (`_prefixes`, algorithm kept on purpose) | unchanged |
| Maintainability index | 43.19 (one file) | 61.18 – 100 (lowest: `t.py`) | +42 % for the lowest module |
| Pylint | 8.82 / 10 (24 messages) | 10.00 / 10 (0 messages) | +1.18 |
| Bandit High / Medium | 1 / 0 | 0 / 0 | fixed (TD11) |
| pip-audit vulnerabilities | 0 | 0 | — |
| Python tests | 0 | 37 (23 regression, 7 unit, 7 defect) | +37 |
| Line coverage | not measurable (93 % reached by the new regression tests on the legacy code) | 98 % | — |
| Reproducible defects | 5 (TD6, TD7, TD8, TD9, TD12) | 0 | all fixed |

## Success criteria (from [05-validation-and-rollback.md](../05-validation-and-rollback.md))

| ID | Target | Result | Status |
|---|---|---|---|
| S1 | All regression tests and legacy cram tests pass | 23 / 23 regression tests pass unchanged before and after. Legacy cram tests: in the CI job `legacy-cram` (Linux); they could not run locally because the work machine has no working Linux environment | Met for pytest; cram: **check in the first GitHub Actions run** |
| S2 | Coverage ≥ 90 % | 98 % | Met |
| S3 | Separate modules; `_main` complexity ≤ 5 | 3 modules + CLI; `_main` = 3 | Met |
| S4 | Pylint ≥ 9.5; no function above 11 | 10.00; maximum 11 | Met |
| S5 | TD6–TD9, TD12 not reproducible | 7 defect tests: fail on `legacy-baseline`, pass on `v2.0.0` ([evidence](../evidence/defect-tests-on-legacy.txt)) | Met |
| S6 | Bandit 0 High/Medium; pip-audit 0 | 0 / 0; 0 | Met |
| S7 | Legacy files read with the same IDs | `test_legacy_file_keeps_its_ids`, `test_task_file_format`, rollback drill step 3 | Met |
| S8 | Rollback verified in < 5 minutes | Code + data rollback and check in about 1 s of commands ([rollback drill](../evidence/rollback-drill.txt)) | Met |

## Interpretation

- Maintainability improved where the change hotspot was: the long command handler and the mixed
  storage / logic / output code. The price is slightly more code in total (+35 SLOC), mostly explicit error handling.
- `_prefixes` keeps complexity 11. It is a small, well-tested algorithm that has not changed since 2009;
  rewriting it would add risk without a maintenance benefit.
- The rollback drill confirmed the main migration risk (R2): after a code rollback, non-English text in
  migrated files is shown incorrectly by 1.x, and restoring the backup fixes it. The backup step is therefore mandatory in the upgrade notes.
