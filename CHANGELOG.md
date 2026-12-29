# Unreleased · 0.2.0

- Add `whisperctl doctor`, explicit `install.sh --start`, model selection and build preflight checks.
- Verify model SHA-256 before launch and switching. Publish downloads without replacing concurrent files.
- Reject health redirects; keep diagnostic probes on loopback.
- Add English and Russian guides, OpenSpec, Backlog.md and disposable Android CI covering installation, transcription, boot recovery and removal.
- Automatic downloads on Termux require Android 11+ or hard links. Existing verified files remain usable.

# 0.1.0

- Termux installer, pinned whisper.cpp build and optional Termux:Boot hook.
- Standalone supervisor with restart backoff and lifecycle logs.
- Config file, Small and Turbo downloads with SHA-256 verification.
- Isolated integration tests, English and Russian documentation.
