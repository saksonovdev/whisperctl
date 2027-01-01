## ADDED Requirements

### Requirement: Local WAV transcription check
`whisperctl test` SHALL submit a short WAV to the configured port on `127.0.0.1` without proxies, redirects, recording, downloads or managed state changes. `doctor` SHALL remain a separate readiness check.

#### Scenario: Bundled sample
- **WHEN** a user runs `whisperctl test` with the installed whisper.cpp sample
- **THEN** the CLI posts `samples/jfk.wav` as English audio to `/v1/audio/transcriptions` and prints the nonempty text returned in a successful JSON response

#### Scenario: Alternate installation
- **WHEN** the default sample is absent
- **THEN** the CLI explains how to supply a local WAV and exits nonzero without contacting the server
- **AND** an explicit supported local WAV can be tested without an engine checkout

#### Scenario: Failed diagnostic
- **WHEN** input is invalid, the deadline expires, the server redirects or fails, or the reply is oversized, malformed or lacks nonblank string text
- **THEN** the check exits nonzero without printing server payloads or writing audio or transcripts to disk

### Requirement: Termux emulator coverage
The project SHALL run disposable Termux validation for relevant pushes to `main` and pull requests, with manual dispatch available.

#### Scenario: Runtime or test changes
- **WHEN** the launchers, installers, example configuration, tests or Android workflow change
- **THEN** a GitHub-hosted AVD exercises real sample recognition via the installed command, migration, boot recovery and removal

#### Scenario: Fork contribution
- **WHEN** the workflow runs on a pull request from a fork
- **THEN** it uses the pull request event, read-only repository access, no persisted checkout credentials and no repository secrets

#### Scenario: Documentation only
- **WHEN** a change only edits guides
- **THEN** Android validation remains available manually without starting a new emulator automatically
