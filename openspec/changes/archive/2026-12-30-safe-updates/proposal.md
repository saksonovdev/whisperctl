## Why
Installed commands can lag behind a checkout. Users need an upgrade without losing models, configuration or startup state.

## What Changes
Add release checks, a verified updater, one-generation rollback, legacy migration and machine-readable reporting.

## Capabilities
### New Capabilities
- `updates`: manage a local installation independently of Git checkout state.

### Modified Capabilities
None.

## Impact
Termux CLI, opt-in engine compilation, release packaging and emulator tests. No automatic periodic update or package upgrades.
