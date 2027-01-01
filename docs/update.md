# Updating whisperctl (v0.2.3)

[Русский](update.ru.md) · [Agent instructions](agent-update.md) · [Fresh installation](termux.md) · [v0.2.3 release](https://github.com/saksonovdev/whisperctl/releases/tag/v0.2.3)

On **v0.2.1 or v0.2.2**, start with [preview](#preview-without-installing), then run `whisperctl update`. Back up your data and check `whisperctl status` first. A running service briefly restarts during the update.

## First migration from v0.1.0 or v0.2.0

These versions lack the update command and JSON asset. Back up your data and record the service state from `whisperctl status`. Expect a brief interruption if the service is running. Choose an unused directory in Termux's private home. Run each step separately and stop on error:

```sh
cd "$HOME"
git clone --branch v0.2.3 --depth 1 https://github.com/saksonovdev/whisperctl.git whisperctl-v0.2.3
cd whisperctl-v0.2.3
bash install.sh --upgrade
whisperctl version --json
whisperctl status --json
```

Check for `v0.2.3` and the previous service state. The boot hook remains unchanged. `Already migrated` means you can use the installed command below. For `Missing legacy installation`, check the existing commands and `$PREFIX` first.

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
| `whisperctl update --version v0.2.3` | Select a compatible stable tag. Downgrades are refused. |
| `whisperctl update --all` | Also verify installed known weights and build a changed engine revision. |
| `whisperctl update --engine` | Rebuild only the engine pinned in the selected release asset. |
| `whisperctl rollback` | Restore one previous installation from the local backup. |

Builds require Git, CMake, Clang and Make. Custom engine paths and system packages are left alone. `engine_source` identifies the engine source revision, without verifying the binary.

After installing v0.2.3, compare `whisperctl status --json` with the previous state. If the service was running, run `whisperctl doctor` and [check transcription with `whisperctl test`](termux.md#verify-the-server). The asset updates scripts only. If the sample is missing, pass a local WAV path.

## Recovery

`whisperctl rollback` restores the last saved installation and preserves settings, model selection and user data.

Run `whisperctl status` immediately after rollback. The restored CLI handles this command. Use plain text on v0.1.0 and v0.2.0. `whisperctl status --json` is available starting with v0.2.1.

- If the service was stopped, check that `watchdog` is `False` and that `enabled` and `paused` match their previous values.
- If the service was running, check that `watchdog` and `healthy` are both `True`. `whisperctl doctor` is available from v0.2.0 and `whisperctl test` from v0.2.3. On earlier versions use the [two `curl` requests for `/health` and the sample WAV](termux.md#http-checks-for-older-versions).

Check `whisperctl logs` if recovery fails. A crash during multi-file replacement may require manual recovery; retain backups. The updater trusts GitHub and the publisher. It checks the SHA-256 digest provided by GitHub. There is no independent signature.

To migrate again from v0.1.0 or v0.2.0 to v0.2.3, run `bash install.sh --upgrade` from the v0.2.3 checkout.

Maintainers: from a clean reviewed checkout run `python3 scripts/package.py > whisperctl.json`. Verify its version and attach the JSON as a release asset. No asset is published by tests.
