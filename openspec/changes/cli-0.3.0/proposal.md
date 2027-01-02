## Why

The CLI grew narrow implementation commands and special cases: `health` duplicated `status`, `download`/`models` duplicated `model`, `auto` leaked a boot-hook detail, and `rollback` kept a one-slot backup with surprising swap semantics. Users also need a safe way to remove a mismatched installation and reinstall any version, and the project should support the full official whisper.cpp model catalog.

## What Changes

- Replace the flat action parser with explicit subcommands and command-scoped options.
- Rename `test` to `run` and `auto` to `boot`; remove `health`, `download`, `models` and `rollback`.
- Fold health checks into `status --check`, model listing/download into `model [--download]`, and add `logs -f`.
- Add all 33 official `ggml-*.bin` model files with pinned SHA-256, sizes and English-only metadata; preserve `small` and `turbo` presets.
- Add `whisperctl uninstall` with a safe default and `--purge`/`--yes` for clean reinstall.
- Keep automatic recovery inside the update transaction, but stop creating `previous-install` snapshots.
- Update guides, migration instructions for Termux:Boot and Termux:Widget in v0.3.0, tests and CI.

## Capabilities

### Modified Capabilities

- `bootstrap`: clean CLI, full model catalog, safe uninstall and validation.
- `updates`: automatic recovery without a user-facing rollback command; boot-hook migration during legacy upgrade.

## Impact

Breaking CLI changes are included in v0.3.0 without hidden aliases for removed commands. Existing Termux:Widget shortcuts keep working; v0.2.3 Termux:Boot hooks must be regenerated with `bash install.sh --boot`. Custom model digests and custom engine paths remain unsupported for automatic replacement.
