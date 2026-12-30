# updates Specification

## Purpose

Provide verified updates and recoverable migration while preserving configuration, weights and service state.

## Requirements

### Requirement: Safe update planning
The CLI SHALL report version/status as JSON, check stable releases without credentials, and reject incompatible flags.

#### Scenario: Preview
- **WHEN** update --check or --dry-run is used
- **THEN** no managed files or running services change

### Requirement: Versioned installation
The updater SHALL verify release digest and version and refuse foreign files, unsupported releases and implicit downgrades.

#### Scenario: Invalid artifact
- **WHEN** integrity verification fails
- **THEN** the current executable and process remain untouched

### Requirement: Recoverable switch
The updater SHALL keep one backup and preserve configuration, selected model, boot and running state.

#### Scenario: Health failure
- **WHEN** the replacement cannot start
- **THEN** restore old binaries and attempt to restore the prior running state, returning failure

#### Scenario: Legacy migration
- **WHEN** a managed v0.1.0 or v0.2.0 installation is upgraded and rolled back
- **THEN** the original commands are restored without rewriting model files or preferences
