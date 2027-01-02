## MODIFIED Requirements

### Requirement: Recoverable switch
The updater SHALL verify release integrity and preserve configuration, selected model, boot and running state. Failed replacement SHALL restore pre-update files automatically; no user-facing rollback command or retained `previous-install` snapshot is provided.

#### Scenario: Health failure
- **WHEN** the replacement cannot start or a staged write fails
- **THEN** restore old binaries and attempt to restore the prior running state, returning failure
- **AND** no `previous-install` directory is retained

#### Scenario: Legacy migration
- **WHEN** a managed v0.1.0 or v0.2.0 installation is upgraded from a v0.3.0 checkout
- **THEN** the original commands are replaced without rewriting model files or preferences
- **AND** an owned Termux:Boot hook calling `auto` is migrated to `boot`

#### Scenario: Version change
- **WHEN** the user wants an older or different version
- **THEN** implicit downgrade remains refused and the documented path is `whisperctl uninstall --purge --yes` followed by installing the desired tag
