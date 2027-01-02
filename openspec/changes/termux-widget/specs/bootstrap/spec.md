## ADDED Requirements

### Requirement: Optional Termux:Widget controls

The project SHALL provide opt-in foreground shortcuts for `start`, `status`, `restart` and `stop` that delegate to the installed `whisperctl` and preserve its exit status.

#### Scenario: Existing installation

- **WHEN** a user installs or reinstalls the shortcuts
- **THEN** the four executable scripts appear under `~/.shortcuts/whisperctl/` without changing the service, configuration, selected model or boot hook
- **AND** ordinary setup and manager updates do not opt users in

#### Scenario: Controlling the managed server

- **WHEN** a user taps a shortcut
- **THEN** Termux displays the result of the corresponding manager command, including failures
- **AND** repeated starts reuse the managed service, status does not start it and stop preserves the manager's pause behavior

#### Scenario: Conflict

- **WHEN** setup encounters a conflicting file or symbolic link
- **THEN** it refuses to overwrite it or follow it to another location

#### Scenario: Write failure

- **WHEN** writing a new shortcut fails
- **THEN** setup cleans up its own new files so the user can retry

#### Scenario: Removal

- **WHEN** the user removes shortcuts
- **THEN** the helper deletes only unchanged generated scripts and leaves the server and unrelated shortcuts alone

#### Scenario: Uninstall cleanup

- **WHEN** `uninstall.sh` runs from a complete source checkout with the marked widget helper and shortcuts exist
- **THEN** it removes unchanged generated shortcuts and preserves modified shortcuts and unrelated files

#### Scenario: Standalone uninstaller

- **WHEN** `uninstall.sh` is invoked from a standalone copy without the other checkout files
- **THEN** it skips automatic shortcut cleanup and leaves existing shortcuts untouched

#### Scenario: Uninstall through a symbolic link

- **WHEN** the uninstaller is invoked through a symbolic link
- **THEN** it uses the widget helper from the actual checkout and ignores scripts next to the link
- **AND** if the helper is missing, unmarked or linked elsewhere, it skips automatic shortcut cleanup
