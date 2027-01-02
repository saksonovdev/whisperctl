# whisperctl

[Русский](README.ru.md) · [v0.3.0](https://github.com/saksonovdev/whisperctl/releases/tag/v0.3.0) · [Issues](https://github.com/saksonovdev/whisperctl/issues) · [Contributor notes](AGENTS.md)

Manage a local whisper.cpp HTTP server independently of any keyboard. The watchdog restarts its own child after an exit, backing off from 2 to 60 seconds. It does not restart hung processes or survive a system-wide Termux stop by itself.

| Goal | Guide |
|---|---|
| Get a transcript without microphone access | [Fresh Termux → sample WAV](docs/termux.md) |
| Control the server from the Android home screen | [Four Termux:Widget shortcuts](docs/termux.md#termuxwidget) |
| Connect a keyboard or diagnose a failure | [SasayakiRU](docs/termux.md#client-and-automatic-start) · [Recovery](docs/termux.md#recovery) |
| Upgrade an existing installation | [Migrate from v0.1.0 / v0.2.0 / v0.2.3 and update](docs/update.md) |
| Ask an agent to update whisperctl in Termux | [Copyable request and verification steps](docs/agent-update.md) |
| Review released work | [Backlog.md tasks and OpenSpec requirements](backlog.md) |

## Setup

[![CI](https://github.com/saksonovdev/whisperctl/actions/workflows/ci.yml/badge.svg)](https://github.com/saksonovdev/whisperctl/actions/workflows/ci.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

Start in Termux's private `$HOME`. Allow several GB of storage and internet access for setup. The manager uses the Python 3.10+ standard library; the installer requests Python via `pkg`. Automatic model installation requires Android 11+ (API 30) or hard-link support. If `command -v whisperctl` already prints a path, use the [update guide](docs/update.md).

```sh
pkg update && pkg install git
git clone --branch v0.3.0 --depth 1 https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh --start
whisperctl status
whisperctl doctor
whisperctl run
```

The installer uses `pkg`, builds [whisper.cpp](https://github.com/ggml-org/whisper.cpp) at a pinned revision if needed, and downloads Small (~190 MB) from Hugging Face. It checks SHA-256 even for existing model files. Use `--start` only on a fresh install.

`whisperctl doctor` checks readiness (four `OK` lines). `whisperctl run` sends the bundled English WAV to the configured loopback port and prints the transcript. Expect a sentence containing “country”. It uses no microphone, proxy or redirects. For a custom build or a missing sample, see [running a local WAV](docs/termux.md#verify-the-server). To dictate with the microphone, use a separate app such as [SasayakiRU](https://github.com/saksonovdev/sasayaki-ru).

- `bash install.sh --boot`: install a Termux:Boot hook that runs `whisperctl boot`. Install the matching [Termux:Boot](https://github.com/termux/termux-boot/releases) and open it once, then run `whisperctl enable`. Android background restrictions may delay startup. After upgrading from v0.2.3 rerun `bash install.sh --boot` once to replace the removed `auto` command.
- `--no-packages`, `--no-build`, `--no-download`: skip individual steps. `--no-download` excludes `--start`. `--turbo --start` selects Turbo during a fresh install. With `--turbo` alone, select it with `whisperctl model turbo` before starting.
- `whisperctl model`: list all official models. Use `whisperctl model --download NAME` to download and verify a model without changing selection; `whisperctl model NAME` selects it. Default model directory: `~/.cache/whisper-models/`.
- `whisperctl uninstall`: stop the service and remove marked scripts, the boot hook and unchanged widget shortcuts while keeping configuration, models, state and `~/whisper.cpp`. `--purge` also removes configuration, state/logs, known models and a clean default `~/whisper.cpp`; add `--yes` in scripts. `bash uninstall.sh` remains the legacy path for old checkouts.

Use `whisperctl restart`, `stop`, `model NAME` or `status --check` (exit code 0 when `watchdog` and `healthy` are ready). `logs -f` follows events. Switching models restarts a running managed server. `whisper-watchdog` runs the supervisor in the foreground. Logs contain lifecycle events, not audio or transcripts.

`enable` starts the service and enables future `whisperctl boot` calls. `disable` disables automatic starts without stopping a running service. `stop` pauses automatic starts until `start` or `enable`. Schedule `whisperctl boot` externally, e.g. via Termux:Boot. No Android boot receiver is installed.

## Configuration

Edit `~/.config/whisperctl/whisper.conf` ([example](whisper.conf.example), plain KEY=value; stop before changing port or state directory). Environment variables override it: `WHISPER_SERVER`, `WHISPER_MODELS`, `WHISPER_STATE` (default `~/.whisper-watchdog`), `WHISPER_PORT` (18765), `WHISPER_LANG` (ru), `WHISPER_THREADS` (6). Keep these consistent across commands. Only one manager can use a given port.

POST multipart `file` to `http://127.0.0.1:18765/v1/audio/transcriptions`. Prefer WAV, 16 kHz mono. The model is selected by the service, not by the API model field. All official `ggml` model variants from `tiny` to `large-v3`/`large-v3-turbo`, including `.en` and quantized files, are listed by `whisperctl model`; `small` remains the default q5_1 preset and `turbo` the large-v3-turbo q5_0 preset. No authentication: other apps on this device may access the server. Do not expose it to a network.

## Testing

Run `bash tests/smoke.sh` with an installed server and Small model; uses separate state and port 28765.

CI: `bash tests/integration.sh` uses a stub server. For installed models and a real build run `bash tests/integration.sh --real "$HOME"`. Both use an isolated home and temporary port.

`python3 tests/transcription.py` checks the installed `whisperctl run` command with synthetic audio and a local HTTP server. `python3 tests/uninstall.py` checks the clean CLI, all model catalog entries, `logs -f` and uninstall modes. `bash tests/bootstrap.sh` builds the engine, downloads Small and checks the real sample in isolation.

[Termux emulator](https://github.com/saksonovdev/whisperctl/actions/workflows/termux.yml) runs on pull requests and pushes to `main` that change launchers, installers, example configuration, packaging, tests or the Android workflow. Manual runs are available for other changes.

Start and model changes verify SHA-256. Custom weights with different digests are not supported. Large models need 1.5–3 GiB of disk space and more RAM.

[Update, migration and clean reinstall](docs/update.md)
