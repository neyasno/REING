# Changelog

All notable changes. The project uses [semantic versioning](https://semver.org/).

## 2.0.0 — reengineering release

Breaking:

- Requires Python 3.9 or newer (Python 2 is no longer supported).
- Task files are written in UTF-8. Old files in another encoding are still read and are
  converted on the next change. Back up your task directory before upgrading.
- Help and usage texts use the `argparse` format.

Fixed:

- Invalid regular expression in `--edit s/find/replace/` shows an error instead of a traceback.
- A directory with the name of the list shows an error instead of a traceback.
- `:` inside a metadata value and `|` in hand-written task text no longer break the parser.
- An unreadable task file shows an error instead of a traceback.

Changed (no visible effect):

- Code split into `t.py` (command line) and the `t_core` package (`tasks`, `storage`, `errors`).
- `optparse` replaced by `argparse`; command handling uses a command table.
- SHA1 is marked `usedforsecurity=False`; all task IDs stay the same.

Added:

- 37 pytest tests (regression, unit and defect tests), 98 % line coverage.
- GitHub Actions pipeline: pylint, tests on Linux and Windows, original cram tests, bandit, pip-audit.

## 1.2.0 and earlier

See the git history up to the tag `legacy-baseline`.
