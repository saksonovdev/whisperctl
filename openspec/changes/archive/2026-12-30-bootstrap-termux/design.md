## Context

Termux has an app-specific prefix, rolling packages and optional boot integration. Existing paths must continue to work.

## Goals / Non-Goals

Provide a reproducible CPU build, explicit network steps and a useful failure path. No automatic OS changes or data migration.

## Decisions

Keep the pinned upstream commit and model digests. Start only with explicit consent. Use a Python standard-library doctor and a separate downloadable end-to-end test, not a mandatory online check on every launch. Reserve a temporary HOME, PREFIX and loopback port for tests. Never test with real user recordings.

## Risks / Trade-offs

A temporary HOME cannot simulate missing system packages or Android power management. A fresh Termux install and a reboot remain manual release gates. Report a blocked package mirror rather than replacing it automatically.

## Migration Plan

Leave installed v0.1.0 running. Review the branch before installation. Preserve config and models on uninstall. Roll back by reinstalling the previous release against those same paths.
