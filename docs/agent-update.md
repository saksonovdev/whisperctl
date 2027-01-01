# Updating whisperctl in Termux: agent instructions

[Русский](agent-update.ru.md) · [All update options and rollback](update.md)

**Copy this request:**

```text
In Termux, update only the whisperctl manager to the latest stable version.
Preserve the model, settings and service state.
Report the versions before and after, checks performed and any skipped checks.
Instructions: https://github.com/saksonovdev/whisperctl/blob/main/docs/agent-update.md
```

## 1. Identify the installation

Keep the current `WHISPER_*` values in Termux. Run commands one at a time. On error, stop and go to section 4.

Run `command -v whisperctl`. Expect a regular file at `$PREFIX/bin/whisperctl` with `# installed by whisperctl` on line two. Stop on a different path, a symlink or an incomplete installation. If the command is missing, a [fresh installation](termux.md) requires a separate request.

| `whisperctl --help` | State before updating | Version |
|---|---|---|
| Both `version` and `update` present | `whisperctl status --json` | v0.2.1 onward: `version` field |
| Both absent and no `$PREFIX/bin/whisper-update` | `whisperctl status` | v0.2.0 with `doctor`, v0.1.0 without it |

Record `model`, `port`, `enabled`, `paused`, `watchdog` and `healthy`. Stop if the version is unclear, `watchdog` and `healthy` disagree or a running service has `paused=true`. A failed `version` command alone does not identify a legacy installation.

## 2. Update the manager only

For a check-only request, skip installation and migration. If an update is needed, wait for dictation to finish and back up user data in the private `$HOME`. A running service briefly restarts.

**From v0.2.1 onward.** Run `whisperctl update --check --json`. Compare `installed` with the original version. If `newer=false`, report the result and finish. Proceed only with `newer=true`, `asset=true` and `scope=manager`.

Use the tag from `release` in both commands (`v0.2.3` in this example). Preview the plan first:

```sh
whisperctl update --dry-run --version v0.2.3 --json
```

Proceed only if the user requested an update and all fields match the first check:

```sh
whisperctl update --version v0.2.3
```

The updater checks the package SHA-256 during installation. Never run `whisperctl.json` as a script. Omit `--all` and `--engine`.

**From v0.1.0 or v0.2.0.** Follow the [first migration](update.md#first-migration-from-v010-or-v020): run `bash install.sh --upgrade` once in a new checkout of tag `v0.2.3`. Reserve `--start` for fresh installations.

## 3. Verify the result

Compare `whisperctl version --json` with the chosen tag. All six values recorded earlier should match `whisperctl status --json`.

- **Previously running:** expect `watchdog=true` and `healthy=true`. Run `whisperctl doctor` (four `OK` lines), then `whisperctl test` (nonempty text). If the bundled WAV is missing, use only an [approved test file](termux.md#verify-the-server) or report the skipped check.
- **Previously stopped:** verify `watchdog=false` and `healthy=false`. Leave the service stopped and skip `doctor` and `test`.

## 4. On failure

If you verified the command path and installer marker, run `whisperctl status`. If startup fails, the updater attempts to restore the previous installation. Keep recovery files. Use `whisperctl rollback` only for an [authorized rollback](update.md#recovery): only one previous installation is saved.

Report the failed step, error and current state. Omit personal paths, settings, audio and transcripts.
