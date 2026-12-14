# ADR-002: Move to argparse and Python 3.9+

- Status: accepted
- Backlog: B5, B6

## Context
The CLI uses `optparse`, deprecated since Python 3.2 (TD5). The code still contains Python 2 constructs (TD4).
Bandit reports SHA1 (TD11); the hash is only used to build task IDs.

## Decision
- Use `argparse` with `parse_intermixed_args()`, so options and task text can be mixed as before.
- Replace the `if/elif` chain in `_main` with a table of commands.
- Require Python 3.9 or newer and remove Python 2 code. Python 3.9 allows
  `hashlib.sha1(..., usedforsecurity=False)`, which states that SHA1 is not used for security and keeps all existing IDs.

## Consequences
- Python 2 and Python < 3.9 are no longer supported, therefore the release is a major version (`v2.0.0`).
- Help and usage texts look slightly different (argparse format). Normal commands and their output do not change.
