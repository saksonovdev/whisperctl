# whisperctl

[Русский](README.ru.md) · [v0.2.3](https://github.com/saksonovdev/whisperctl/releases/tag/v0.2.3) · [Issues](https://github.com/saksonovdev/whisperctl/issues) · [Contributor notes](AGENTS.md)

Manage a local whisper.cpp HTTP server independently of any keyboard. The watchdog restarts its own child after an exit, backing off from 2 to 60 seconds. It does not restart hung processes or survive a system-wide Termux stop by itself.

| Goal | Guide |
|---|---|
| Get a transcript without microphone access | [Fresh Termux → sample WAV](docs/termux.md) |
| Control the server from the Android home screen | [Four Termux:Widget shortcuts](docs/termux.md#termuxwidget) |
| Connect a keyboard or diagnose a failure | [SasayakiRU](docs/termux.md#client-and-automatic-start) · [Recovery](docs/termux.md#recovery) |
| Upgrade an existing installation | [Migrate from v0.1.0 / v0.2.0, update and roll back](docs/update.md) |
| Ask an agent to update whisperctl in Termux | [Copyable request and verification steps](docs/agent-update.md) |
| Review released work | [Backlog.md tasks and OpenSpec requirements](backlog.md) |

## Setup

[![CI](https://github.com/saksonovdev/whisperctl/actions/workflows/ci.yml/badge.svg)](https://github.com/saksonovdev/whisperctl/actions/workflows/ci.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

Start in Termux's private `$HOME`. Allow several GB of storage and internet access for setup. The manager uses the Python 3.10+ standard library; the installer requests Python via `pkg`. Automatic model installation requires Android 11+ (API 30) or hard-link support. If `command -v whisperctl` already prints a path, use the [update guide](docs/update.md).

```sh
pkg update && pkg install git
git clone --branch v0.2.3 --depth 1 https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh --start
whisperctl status
whisperctl doctor
whisperctl test
```

The installer uses `pkg`, builds [whisper.cpp](https://github.com/ggml-org/whisper.cpp) at a pinned revision if needed, and downloads Small (~190 MB) from Hugging Face. It checks SHA-256 even for existing model files. Use `--start` only on a fresh install.

`whisperctl doctor` checks readiness (four `OK` lines). `whisperctl test` sends the bundled English WAV to the configured loopback port and prints the transcript. Expect a sentence containing “country”. It uses no microphone, proxy or redirects. For a custom build or a missing sample, see [testing a local WAV](docs/termux.md#verify-the-server). To dictate with the microphone, use a separate app such as [SasayakiRU](https://github.com/saksonovdev/sasayaki-ru).

- `bash install.sh --boot`: install a Termux:Boot hook. Install the matching [Termux:Boot](https://github.com/termux/termux-boot/releases) and open it once, then run `whisperctl enable`. Android background restrictions may delay startup.
- `--no-packages`, `--no-build`, `--no-download`: skip individual steps. `--no-download` excludes `--start`. `--turbo --start` selects Turbo during a fresh install. With `--turbo` alone, select it with `whisperctl model turbo` before starting.
- `whisperctl download turbo`: get the optional model (~574 MB). Default model directory: `~/.cache/whisper-models/`.
- `bash uninstall.sh` stops the service and removes marked scripts and the boot hook. It keeps configuration, models, source, build and logs. With `v0.2.3`, [remove the widget shortcuts separately](docs/termux.md#termuxwidget). The full `main` checkout also removes unchanged shortcuts.

Use `whisperctl restart`, `stop`, `model small`, `model turbo`, `models` or `health` (exit code 0 when healthy). Switching models restarts a running managed server. `whisper-watchdog` runs the supervisor in the foreground. Logs contain lifecycle events, not audio or transcripts.

`enable` starts the service and enables future `whisperctl auto` calls. `disable` disables automatic starts without stopping a running service. `stop` pauses automatic starts until `start` or `enable`. Schedule `whisperctl auto` externally, e.g. via Termux:Boot. No Android boot receiver is installed.

## Configuration

Edit `~/.config/whisperctl/whisper.conf` ([example](whisper.conf.example), plain KEY=value; stop before changing port or state directory). Environment variables override it: `WHISPER_SERVER`, `WHISPER_MODELS`, `WHISPER_STATE` (default `~/.whisper-watchdog`), `WHISPER_PORT` (18765), `WHISPER_LANG` (ru), `WHISPER_THREADS` (6). Keep these consistent across commands. Only one manager can use a given port.

POST multipart `file` to `http://127.0.0.1:18765/v1/audio/transcriptions`. Prefer WAV, 16 kHz mono. The model is selected by the service, not by the API model field. No authentication: other apps on this device may access the server. Do not expose it to a network.

## Testing

Run `bash tests/smoke.sh` with an installed server and Small model; uses separate state and port 28765.

CI: `bash tests/integration.sh` uses a stub server. For installed models and a real build run `bash tests/integration.sh --real "$HOME"`. Both use an isolated home and temporary port.

`python3 tests/transcription.py` checks the installed command with synthetic audio and a local HTTP server. `bash tests/bootstrap.sh` builds the engine, downloads Small and checks the real sample in isolation.

[Termux emulator](https://github.com/saksonovdev/whisperctl/actions/workflows/termux.yml) runs on pull requests and pushes to `main` that change launchers, installers, example configuration, packaging, tests or the Android workflow. Manual runs are available for other changes.

Start and model changes verify SHA-256. Custom weights with different digests are not supported.

[Update and rollback](docs/update.md)
