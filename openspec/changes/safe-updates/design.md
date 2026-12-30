## Context
Existing installations have three marked launchers, a pinned engine and optional boot hook. Old tags have no update artifact.

## Goals / Non-Goals
Migrate v0.1.0 and v0.2.0 once via `bash install.sh --upgrade`. New installations use public stable releases. Do not fetch arbitrary source branches, update system packages or take over unmanaged services.

## Decisions
Use an explicit GitHub release JSON asset with GitHub-reported SHA-256, strict names and version. Trust the publishing repository and GitHub, not an independent signature. Engine revisions are pinned, compiled separately before the switch. Snapshot managed files; replace via sibling temp files with a control lock. Restore on ordinary failure. Configuration, flags and models are not update targets.

## Risks / Trade-offs
Per-file atomicity is not crash atomicity. A failed manual rollback to a legacy version may require the checkout for another upgrade. Custom engines stay external. No AVD reboot or migration on the owner's phone during development.

## Migration Plan
Test against real legacy tags in disposable environments. Never start a previously stopped service. Gate release on CI and human approval.
