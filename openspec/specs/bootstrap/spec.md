# bootstrap Specification

## Purpose

Provide a reproducible Termux installation with verified models, local diagnostics, boot recovery and safe removal.

## Requirements

### Requirement: Reproducible installation
The installer SHALL obtain pinned sources, verify the selected model and preserve user configuration on repeat runs.

#### Scenario: Clean install
- **WHEN** a user follows the quick start on a fresh Termux with network access
- **THEN** the service starts on loopback and returns text for a bundled WAV file without root or a cloud API key

#### Scenario: Existing data
- **WHEN** the installer encounters an existing configuration or a model with an unexpected digest
- **THEN** it preserves both files and reports any digest mismatch without starting an unverified model

#### Scenario: Another writer creates the destination
- **WHEN** a file or dangling symlink appears before the verified model is published
- **THEN** publication fails atomically without replacing that entry, even if the writer ignores advisory locks

### Requirement: Diagnose without repair
The doctor command SHALL check the local executable, selected model, supervisor and loopback health without starting services or downloading files.

#### Scenario: Missing executable
- **WHEN** the configured server does not exist
- **THEN** doctor exits nonzero and describes how to restore the executable

#### Scenario: Healthy installation
- **WHEN** a managed server is ready and its model checksum matches
- **THEN** doctor exits zero even if optional boot integration is absent

### Requirement: Safe validation
Automated bootstrap tests SHALL isolate service state from the host installation.

#### Scenario: Existing production instance
- **WHEN** integration checks run on a phone with whisperctl already running
- **THEN** the tests use temporary directories and another port and leave the production process untouched

#### Scenario: Boot recovery and confirmed shutdown
- **WHEN** a disposable Android emulator with Termux:Boot and an enabled service completes a real reboot
- **THEN** the boot count increases and doctor confirms the managed server without a manual start or a simulated broadcast
- **AND** uninstall removes launchers and the boot hook, with only TCP connection refusal accepted as evidence of a closed port, never a timeout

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
