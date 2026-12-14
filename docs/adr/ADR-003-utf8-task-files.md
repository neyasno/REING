# ADR-003: UTF-8 task files with fallback for old files

- Status: accepted
- Backlog: B8

## Context
Task files are opened without an explicit encoding (TD6). On Windows they are written in the system code page
(for example cp1251), on Linux and macOS in UTF-8, so the same file breaks when it is synced between systems.

## Decision
- Always write task files in UTF-8.
- Read as UTF-8; if the file is not valid UTF-8, read it with the system's default encoding (the old behaviour).
  The next write saves it as UTF-8, so old files are migrated automatically and without user action.

## Consequences
- Files become portable between operating systems.
- Data migration is one-way: after a rollback to the legacy version on Windows, non-ASCII text in migrated files
  would be shown incorrectly. The rollback procedure therefore requires a backup of the task files before the upgrade
  (see `05-validation-and-rollback.md`). ASCII-only files are identical in both encodings and are not affected.
