# Updating whisperctl (v0.2.1)

[Русский](update.ru.md) · [Fresh installation](termux.md) · [v0.2.1 release](https://github.com/saksonovdev/whisperctl/releases/tag/v0.2.1)

## First migration from v0.1.0 or v0.2.0

These versions lack the update command and JSON asset. Back up your data and expect a brief interruption if running. Choose an unused directory in Termux's private home. Run each step separately and stop on error:

```sh
cd "$HOME"
git clone --branch v0.2.1 --depth 1 https://github.com/saksonovdev/whisperctl.git whisperctl-v0.2.1
cd whisperctl-v0.2.1
bash install.sh --upgrade
whisperctl version --json
whisperctl status --json
```

Check for `v0.2.1` and the previous service state. The boot hook remains unchanged. `Already migrated` means you can use the installed command below. For `Missing legacy installation`, check the existing commands and `$PREFIX` first.

## Preview without installing

```sh
whisperctl update --check --json
whisperctl update --dry-run --all
```

Both query GitHub metadata without modifying managed files or the running service. Compare `installed` with `release` and check `newer`. If `asset` is false, verify that the selected stable release includes `whisperctl.json` with SHA-256 metadata. Never execute the JSON as a script. After migration, updates require neither a manager checkout nor `gh` or a token.

## Choose one action

| Command | Effect |
|---|---|
| `whisperctl update` | Install a newer stable CLI. |
| `whisperctl update --version v0.2.1` | Select a compatible stable tag. Downgrades are refused. |
| `whisperctl update --all` | Also verify installed known weights and build a changed engine revision. |
| `whisperctl update --engine` | Rebuild only the engine pinned in the selected release asset. |
| `whisperctl rollback` | Restore one previous installation from the local backup. |

Builds require Git, CMake, Clang and Make. Custom engine paths and system packages are left alone. `engine_source` identifies the engine source revision, without verifying the binary.

## Recovery

Rollback preserves settings, model selection and user data. After rolling back to a legacy CLI use the migration command again. If the service was active, [repeat the WAV test](termux.md#verify-the-server); otherwise confirm it stayed stopped with `whisperctl status --json` on v0.2.1.

The updater trusts GitHub and the publisher. It validates GitHub's SHA-256, not an independent signature. A crash during multi-file replacement may require manual recovery; retain backups. Use `whisperctl status`, `whisperctl logs` and `whisperctl doctor` (v0.2.0+) to investigate failures.

Maintainers: from a clean reviewed checkout run `python3 scripts/package.py > whisperctl.json`. Verify its version and attach the JSON as a release asset. No asset is published by tests.
