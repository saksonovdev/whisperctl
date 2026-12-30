# Updating whisperctl (v0.2.1 preview)

Old versions lack the update command. From a trusted new release checkout run `bash install.sh --upgrade` once. Back up your data and expect a brief interruption if running. The boot hook remains unchanged. This is not a clean installation.

- `whisperctl version --json` and `whisperctl status --json` report the manager version, engine source revision (not binary provenance) and pin. Status adds service state.
- `whisperctl update --check` or `whisperctl update --dry-run --all` previews release metadata without installing. Add `--json` for scripts.
- `whisperctl update` updates the CLI. `--version v0.2.1` selects a specific compatible stable tag; older releases lack the required asset.
- `--all` also checks installed known weights and builds changed engine pins. `--engine` rebuilds only the pinned engine. Custom engine paths are not overwritten. Builds require git, CMake, Clang and Make. No system package upgrades.
- `whisperctl rollback` restores one previous installation, not settings, models or history. After rolling back to a legacy CLI use the migration command again.

The updater trusts GitHub and the publisher. It validates GitHub's SHA-256, not an independent signature. A crash during multi-file replacement may require manual recovery; retain backups. Use `whisperctl status`, `whisperctl logs` and `whisperctl doctor` (v0.2.0+) to investigate failures.

Maintainers: from a clean reviewed checkout run `python3 scripts/package.py > whisperctl.json`. Verify its version and attach the JSON as a release asset. No asset is published by tests.
