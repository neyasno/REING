# ADR-001: Incremental refactoring into modules

- Status: accepted
- Backlog: B4

## Context
`t.py` holds storage, task logic and the CLI in one file (TD1, TD2). It is the change hotspot.
Users depend on the file format and the command-line options.

## Decision
Refactor incrementally (alternative A2 in the strategy): first add regression tests, then move code into
`t_core/storage.py`, `t_core/tasks.py` and `t_core/errors.py`, keeping `t.py` as the command-line entry point.
No rewrite, no new storage, no service.

## Consequences
- Each module has one responsibility; changes to the file format no longer touch the CLI.
- The file format, IDs and options stay the same, so users do not need to migrate.
- Three new modules must be packaged (`setup.py` lists the `t_core` package).
