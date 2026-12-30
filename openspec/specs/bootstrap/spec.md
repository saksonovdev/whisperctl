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
