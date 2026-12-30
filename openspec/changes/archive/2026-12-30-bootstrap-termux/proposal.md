## Why

The existing test skips package installation, compilation and download. A fresh Termux user needs a verifiable route from an empty home to a local transcription.

## What Changes

- Add a guided first-run path and offline-safe diagnostics.
- Test a real build and inference separately from fast fixture tests.
- Track release gates in Backlog.md. Do not migrate existing data, add GPU support or make Node a runtime dependency.

## Capabilities

### New Capabilities
- `bootstrap`: install, verify and troubleshoot the local service.

### Modified Capabilities

None.

## Impact

Installer, CLI, documentation, GitHub Actions. No changes to the wire protocol or implicit system-wide upgrades.
