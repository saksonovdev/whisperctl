# Updating whisperctl (v0.3.0)

[Русский](update.ru.md) · [Agent instructions](agent-update.md) · [Fresh installation](termux.md) · [v0.3.0 release](https://github.com/saksonovdev/whisperctl/releases/tag/v0.3.0)

On **v0.2.1 or newer**, start with [preview](#preview-without-installing), then run `whisperctl update`. Back up your data and check `whisperctl status` first. A running service briefly restarts during the update.

## First migration from v0.1.0 or v0.2.0

These versions lack the update command and JSON asset. Back up your data and record the service state from `whisperctl status`. Expect a brief interruption if the service is running. Choose an unused directory in Termux's private home. Run each step separately and stop on error:

```sh
cd "$HOME"
git clone --branch v0.3.0 --depth 1 https://github.com/saksonovdev/whisperctl.git whisperctl-v0.3.0
cd whisperctl-v0.3.0
bash install.sh --upgrade
whisperctl version --json
whisperctl status --json
```

Check for `v0.3.0` and the previous service state. The migration updates an owned Termux:Boot hook from `whisperctl auto` to `whisperctl boot` and preserves configuration, models and user data. `Already migrated` means you can use the installed command below. For `Missing legacy installation`, check the existing commands and `$PREFIX` first.

## Migration from v0.2.3

`whisperctl update` installs the v0.3.0 scripts. The old `v0.2.3` updater cannot rewrite its boot hook, so after updating run once from the v0.3.0 checkout:

```sh
bash install.sh --boot
grep 'whisperctl" boot' "$HOME/.termux/boot/90-whisperctl"
whisperctl doctor
```

The `auto` command was renamed to `boot` and is no longer accepted. Existing Termux:Widget shortcuts call the unchanged `start`, `status`, `restart` and `stop` commands and keep working; `whisperctl uninstall` removes unchanged shortcuts, while `--purge` also removes a marked `~/widget.py`. The old `whisperctl rollback` command and `previous-install` snapshots are no longer used; `whisperctl uninstall --purge` cleans leftover snapshots.

## Preview without installing

```sh
whisperctl update --check --json
whisperctl update --dry-run
```

Both query GitHub metadata without modifying managed files or the running service. Compare `installed` with `release` and check `newer`. If `asset` is false, verify that the selected stable release includes `whisperctl.json` with SHA-256 metadata. Never execute the JSON as a script. After migration, updates require neither a manager checkout nor `gh` or a token.

## Choose one action

| Command | Effect |
|---|---|
| `whisperctl update` | Install a newer stable CLI. |
| `whisperctl update --version v0.3.0` | Select a compatible stable tag. Downgrades are refused; use `whisperctl uninstall --purge --yes` and install the desired version for a clean downgrade. |
| `whisperctl update --all` | Also verify installed known weights and build a changed engine revision. |
| `whisperctl update --engine` | Rebuild only the engine pinned in the selected release asset. |

Builds require Git, CMake, Clang and Make. Custom engine paths and system packages are left alone. `engine_source` identifies the engine source revision, without verifying the binary.

After installing v0.3.0, compare `whisperctl status --json` with the previous state. If the service was running, run `whisperctl doctor` and [check transcription with `whisperctl run`](termux.md#verify-the-server). The update asset contains scripts only; `model --download` handles model files. If the sample is missing, pass a local WAV path to `run`.

## Recovery

A failed replacement automatically restores the files staged before the update and attempts to restore the prior running state. No user-facing rollback command or previous-install snapshot is retained.

Run `whisperctl status` after a failure and check `whisperctl logs`. A crash during multi-file replacement may require manual recovery; retain backups. The updater trusts GitHub and the publisher. It checks the SHA-256 digest provided by GitHub. There is no independent signature.

If an update succeeds but the new version does not fit, prepare a clean environment for the desired release:

```sh
whisperctl uninstall --purge --yes
git clone --branch v0.2.3 --depth 1 https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh --start
```

`whisperctl uninstall` alone keeps models, configuration, state and `~/whisper.cpp`. The legacy `bash uninstall.sh` from a matching checkout remains available for older versions.

Maintainers: from a clean reviewed checkout run `python3 scripts/package.py > whisperctl.json`. Verify its version and attach the JSON as a release asset. No asset is published by tests.
