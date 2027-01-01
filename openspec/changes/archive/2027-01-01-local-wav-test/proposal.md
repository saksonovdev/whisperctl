## Why
`doctor` checks readiness, but users currently need to construct a multipart request to find out whether the local server can transcribe a recording. The Android workflow still watches a retired feature branch.

## What Changes
- Add `whisperctl test` for the English WAV from the pinned whisper.cpp checkout and accept an explicit local WAV for other installations.
- Run the command in the real bootstrap and Termux tests. Exercise relevant pull requests and pushes to `main`, and keep manual runs.
- Document verification, older clients and rollback in English and Russian for v0.2.3.

## Capabilities
### New Capabilities
None.

### Modified Capabilities
- `bootstrap`: test inference separately from readiness and check it on a disposable Android emulator.

## Impact
The CLI stays within the four existing release launchers and Python 3.10+ standard library. No extra files are installed, packaged or downloaded by the diagnostic. No changes to the engine pin, updater or service lifecycle.
