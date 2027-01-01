## Context
The installer normally leaves `samples/jfk.wav` under `~/whisper.cpp`. A custom engine, `--no-build` or a removed source tree may leave no sample there. The manager update asset contains only scripts.

## Goals / Non-Goals
Verify a short recording against the configured loopback port using the same API as a client. Keep `doctor` a readiness check. Do not record, start services, fetch samples, log transcripts or support remote endpoints.

## Decisions
- Use the default sample in English. Accept a local file argument with automatic language detection for alternate installations. Validate and bound input before connecting.
- Use a direct HTTP connection, a fixed multipart filename, a deadline and a bounded JSON reply. Print the recognized text on success. Never copy server error bodies into diagnostics. Check the word “country” in the real sample tests only.
- Trigger the disposable Android job for runtime, installer, configuration, test and workflow changes. Keep documentation-only changes in fast CI. Cancel superseded PR runs. Use `pull_request`, read-only permissions and checkout without persisted credentials.

## Risks / Trade-offs
Other apps can listen on loopback. Recommend the public sample and checking the managed service first. A nonempty reply tests inference, not transcription accuracy. AVDs take several minutes and use external package mirrors.

## Migration Plan
Test fresh and migrated installs, then verify the published asset, a real v0.2.2 update and rollback in isolation. Keep manual HTTP steps for older versions.
