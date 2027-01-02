## MODIFIED Requirements

### Requirement: Local WAV transcription check
`whisperctl run` SHALL submit a short WAV to the configured port on `127.0.0.1` without proxies, redirects, recording, downloads or managed state changes. `doctor` SHALL remain a separate readiness check.

#### Scenario: Bundled sample
- **WHEN** a user runs `whisperctl run` with the installed whisper.cpp sample
- **THEN** the CLI posts `samples/jfk.wav` as English audio to `/v1/audio/transcriptions` and prints the nonempty text returned in a successful JSON response

#### Scenario: Alternate installation
- **WHEN** the default sample is absent
- **THEN** the CLI explains how to supply a local WAV and exits nonzero without contacting the server
- **AND** an explicit supported local WAV can be tested without an engine checkout

#### Scenario: Failed diagnostic
- **WHEN** input is invalid, the deadline expires, the server redirects or fails, or the reply is oversized, malformed or lacks nonblank string text
- **THEN** the check exits nonzero without printing server payloads or writing audio or transcripts to disk

#### Scenario: Timeout scope
- **WHEN** `--timeout` is passed before the CLI command or to a command other than `run`
- **THEN** argument parsing rejects it, while `whisperctl run --timeout SECONDS` applies the request deadline

## ADDED Requirements

### Requirement: Clean command-line interface
The CLI SHALL expose explicit subcommands and reject removed narrow commands rather than keeping hidden aliases.

#### Scenario: Supported commands
- **WHEN** `whisperctl --help` is run
- **THEN** it lists status, version, model, start, stop, restart, enable, disable, boot, doctor, run, logs, update and uninstall
- **AND** removed commands `test`, `health`, `download`, `models`, `auto` and `rollback` return a nonzero argument error

#### Scenario: Status predicate
- **WHEN** `whisperctl status --check` is run
- **THEN** it prints nothing and exits zero only when the managed watchdog and `/health` are ready
- **AND** ordinary `status` remains informative and `status --json` reports both boolean fields

#### Scenario: Logs follow
- **WHEN** `whisperctl logs -f` is run
- **THEN** it prints existing events and new lines, handles rotation to `events.old` and exits cleanly on interrupt

### Requirement: Full official model catalog
`whisperctl model` SHALL expose all 33 official ggml `.bin` files from `ggerganov/whisper.cpp` with pinned SHA-256, size and English-only metadata while preserving the `small` and `turbo` presets.

#### Scenario: Listing and selection
- **WHEN** `whisperctl model` is run without arguments
- **THEN** it lists models with selected, downloaded and English-only state
- **AND** `whisperctl model NAME` selects an already verified model and restarts a running managed service

#### Scenario: Explicit download
- **WHEN** `whisperctl model --download NAME` is run
- **THEN** it downloads and verifies SHA-256 without changing the selected model and refuses when free space is insufficient

#### Scenario: English-only and large models
- **WHEN** an `.en` model is selected
- **THEN** the server receives language `en`; large models document disk and RAM requirements

### Requirement: Safe uninstall and clean reinstall
`whisperctl uninstall` SHALL remove only managed artifacts by default, while `--purge` SHALL prepare a clean environment for installing another version after confirmation or `--yes`.

#### Scenario: Default removal
- **WHEN** `whisperctl uninstall` is run
- **THEN** it stops and pauses the service, removes marked launchers, the managed boot hook and unchanged widget shortcuts
- **AND** it keeps configuration, models, state/logs, `~/whisper.cpp`, custom files and symlinks

#### Scenario: Purge
- **WHEN** `whisperctl uninstall --purge --yes` is run
- **THEN** it also removes configuration, known state/logs and old backup entries, known model files, a marked `~/widget.py` and a clean default upstream `~/whisper.cpp`
- **AND** unknown files, symlinks and custom `WHISPER_SERVER` paths are preserved
- **AND** a non-interactive purge without `--yes` refuses to change anything

#### Scenario: Legacy uninstaller
- **WHEN** `bash uninstall.sh` is run from an older checkout or standalone copy
- **THEN** existing matching-release behavior and helper trust checks remain supported
