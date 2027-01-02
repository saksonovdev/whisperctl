## Why

Starting dictation or freeing memory currently requires opening a shell and typing a command. Termux:Widget can expose the same controls on Android's home screen.

## What Changes

- Provide an optional helper to install and remove four foreground shortcuts for an existing installation, including v0.2.3.
- Show command output and errors in Termux. Keep service lifecycle, locking, model verification and boot policy in the installed manager.

## Capabilities

### Modified Capabilities

- `bootstrap`: optional home screen controls and safe removal.

## Impact

The helper lives in the source checkout. The four-command update bundle, default setup and Android permissions stay unchanged. Users install the matching Termux:Widget app separately.
