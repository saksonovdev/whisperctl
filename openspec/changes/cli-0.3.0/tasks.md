## 1. CLI and models

- [x] 1.1 TASK-20: Replace the flat action parser with subcommands, rename run/boot, remove narrow commands and add `status --check` and `logs -f`.
- [x] 1.2 TASK-20: Add the 33-file official model catalog with SHA-256, sizes, `.en` metadata and `model --download` without selection changes.

## 2. Uninstall and update cleanup

- [x] 2.1 TASK-20: Add safe `whisperctl uninstall` and `--purge --yes`; remove `rollback` and `previous-install` while keeping automatic update recovery.
- [x] 2.2 TASK-20: Migrate owned v0.1.0/v0.2.0 boot hooks to `boot` and document the v0.2.3 manual `install.sh --boot` step.

## 3. Documentation and validation

- [x] 3.1 TASK-20: Update RU/EN guides, Termux:Boot and Termux:Widget migration notes, README, CHANGELOG, Backlog.md and OpenSpec.
- [x] 3.2 TASK-20: Add `tests/uninstall.py`, update unit/integration/emulator tests and CI for v0.3.0.
