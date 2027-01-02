# 0.3.0 · 2027-01-02

- Rework the CLI around subcommands: rename `test` to `run` and `auto` to `boot`, remove `health`, `download`, `models` and `rollback`, add `status --check` and `logs -f`.
- Add all 33 official whisper.cpp ggml model files with pinned SHA-256, sizes and `.en` handling; `model --download` checks free space and does not change selection.
- Add safe `whisperctl uninstall` and `uninstall --purge --yes` for clean reinstall; remove `previous-install` snapshots while keeping automatic recovery for failed updates.
- Migrate owned v0.1.0/v0.2.0 Termux:Boot hooks to `boot`; v0.2.3 users rerun `bash install.sh --boot`. Existing Termux:Widget shortcuts and `uninstall.sh` remain compatible.
- Add optional [Termux:Widget controls](docs/termux.md#termuxwidget) for an installed `whisperctl`. Start, check, restart or stop the managed server from the Android home screen.

# 0.2.3 · 2027-01-01

- Add `whisperctl test [WAV] [--timeout SECONDS]` to check local transcription independently of `doctor`. Use the bundled English sample by default. No recording, downloads, redirects or proxies.
- Exercise the installed command in bootstrap and disposable Termux tests. Run Android validation on relevant pull requests and pushes to `main`; keep manual dispatch with an optional published-release update and rollback check.
- Update the English and Russian setup and recovery guides, including SasayakiRU links and the connectivity check in older client builds.

# 0.2.2 · 2027-01-01

- Refresh the English and Russian guides and link them from the release.
- Verify rollback checks with plain `whisperctl status` on v0.1.0 and v0.2.0; `--json` and `doctor` depend on the restored version.
- Extend offline migration checks to compare the service state before and after rollback.
- No runtime behavior other than the version string changed.

# 0.2.1 · 2026-12-30

- Add `version`, `status --json`, `update --check`, `update --dry-run` and verified GitHub release assets.
- Support manager updates, pinned engine builds (`--engine`, `--all`) and one-generation `rollback`.
- Stage replacements and recovery files before stopping the service. Keep configuration, models and the existing boot hook.
- **From v0.1.0 or v0.2.0:** run `bash install.sh --upgrade` once from a trusted v0.2.1 checkout. Do not pipe the JSON asset into a shell.
- Verified on a disposable Android emulator with both legacy versions. Multi-file updates are not power-loss atomic. Back up important data first.

# 0.2.0 · 2026-12-30

- Add `whisperctl doctor`, explicit `install.sh --start`, model selection and build preflight checks.
- Verify model SHA-256 before launch and switching. Publish downloads without replacing concurrent files.
- Reject health redirects; keep diagnostic probes on loopback.
- Add English and Russian guides, OpenSpec, Backlog.md and disposable Android CI covering installation, transcription, boot recovery and removal.
- Automatic downloads on Termux require Android 11+ or hard links. Existing verified files remain usable.

# 0.1.0

- Termux installer, pinned whisper.cpp build and optional Termux:Boot hook.
- Standalone supervisor with restart backoff and lifecycle logs.
- Config file, Small and Turbo downloads with SHA-256 verification.
- Isolated integration tests, English and Russian documentation.
