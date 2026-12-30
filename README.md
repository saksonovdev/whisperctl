# whisperctl

Automatic model installation in Termux requires Android 11+ (API 30) or hard-link support. Existing models can still be verified without either.

[Fresh Termux guide](docs/termux.md) · [Roadmap](backlog.md)


[Русский](README.ru.md) · MIT · Android / Termux · Python 3.10+ standard library

Manage a local whisper.cpp HTTP server independently of any keyboard. The watchdog restarts its own child after an exit, backing off from 2 to 60 seconds. It does not restart hung processes or survive a system-wide Termux stop by itself.

## Setup

[![CI](https://github.com/saksonovdev/whisperctl/actions/workflows/ci.yml/badge.svg)](https://github.com/saksonovdev/whisperctl/actions/workflows/ci.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

```sh
pkg install git
git clone --branch v0.2.0 --depth 1 https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh
whisperctl start
whisperctl status
```

The installer uses `pkg`, builds [whisper.cpp](https://github.com/ggml-org/whisper.cpp) at a pinned revision if needed, and downloads Small (~190 MB) from Hugging Face. It checks SHA-256 even for existing model files. Stop other managers on the same port before starting. No audio is needed for setup.

- `bash install.sh --boot`: install a Termux:Boot hook. Install the matching [Termux:Boot](https://github.com/termux/termux-boot/releases) and open it once, then run `whisperctl enable`. Android background restrictions may delay startup.
- `--no-packages`, `--no-build`, `--no-download`: skip individual steps. `--turbo` downloads Turbo instead; select it with `whisperctl model turbo` before starting.
- `whisperctl download turbo`: get the optional model (~574 MB). Default model directory: `~/.cache/whisper-models/`.
- `bash uninstall.sh`: stop managed service and remove marked scripts and boot hook. Keeps config, models, source, build and logs.

Use `whisperctl restart`, `stop`, `model small`, `model turbo`, `models` or `health` (exit code 0 when healthy). Switching models restarts a running managed server. `whisper-watchdog` runs the supervisor in the foreground. Logs contain lifecycle events, not audio or transcripts.

`enable` starts the service and enables future `whisperctl auto` calls. `disable` disables automatic starts without stopping a running service. `stop` pauses automatic starts until `start` or `enable`. Schedule `whisperctl auto` externally, e.g. via Termux:Boot. No Android boot receiver is installed.

## Configuration

Edit `~/.config/whisperctl/whisper.conf` (plain KEY=value; stop before changing port or state directory). Environment variables override it: `WHISPER_SERVER`, `WHISPER_MODELS`, `WHISPER_STATE` (default `~/.whisper-watchdog`), `WHISPER_PORT` (18765), `WHISPER_LANG` (ru), `WHISPER_THREADS` (6). Keep these consistent across commands. Stop other supervisors on the same port first.

POST multipart `file` to `http://127.0.0.1:18765/v1/audio/transcriptions`. Prefer WAV, 16 kHz mono. The model is selected by the service, not by the API model field. No authentication: other apps on this device may access the server. Do not expose it to a network.

Run `bash tests/smoke.sh` with an installed server and Small model; uses separate state and port 28765.

CI: `bash tests/integration.sh` uses a stub server. For installed models and a real build run `bash tests/integration.sh --real "$HOME"`. Both use an isolated home and temporary port.

Use `whisperctl doctor` for diagnostics. Start and model changes verify SHA-256. Custom weights with different digests are not supported.

[Update and rollback (preview)](docs/update.md)
