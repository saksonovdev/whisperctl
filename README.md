# whisperctl

[Русский](README.ru.md) · MIT · Android / Termux · Python 3.10+ standard library

Manage a local whisper.cpp HTTP server independently of any keyboard. The watchdog restarts its own child after an exit, backing off from 2 to 60 seconds. It does not restart hung processes or survive a system-wide Termux stop by itself.

## Setup

Install Python and Git in Termux. Build [whisper.cpp](https://github.com/ggml-org/whisper.cpp) with `WHISPER_BUILD_SERVER=ON`. The default binary is `~/whisper.cpp/build/bin/whisper-server`. Place `ggml-small-q5_1.bin` and optionally `ggml-large-v3-turbo-q5_0.bin` in `~/.cache/whisper-models/`. Models are not included.

```sh
git clone https://github.com/saksonovdev/whisperctl.git
cd whisperctl
for f in bin/*; do sed "1s|/usr/bin/env|$PREFIX/bin/env|" "$f" > "$PREFIX/bin/${f##*/}"; chmod 755 "$PREFIX/bin/${f##*/}"; done
whisperctl start
whisperctl status
whisperctl logs
```

Use `whisperctl restart`, `stop`, `model small`, `model turbo`, `models` or `health` (exit code 0 when healthy). Switching models restarts a running managed server. `whisper-watchdog` runs the supervisor in the foreground. Logs contain lifecycle events, not audio or transcripts.

`enable` starts the service and enables future `whisperctl auto` calls. `disable` disables automatic starts without stopping a running service. `stop` pauses automatic starts until `start` or `enable`. Schedule `whisperctl auto` externally, e.g. via Termux:Boot. No Android boot receiver is installed.

## Configuration

Environment: `WHISPER_SERVER`, `WHISPER_MODELS`, `WHISPER_STATE` (default `~/.whisper-watchdog`), `WHISPER_PORT` (18765), `WHISPER_LANG` (ru), `WHISPER_THREADS` (6). Keep these consistent across commands. Stop other supervisors on the same port first.

POST multipart `file` to `http://127.0.0.1:18765/v1/audio/transcriptions`. Prefer WAV, 16 kHz mono. The model is selected by the service, not by the API model field. No authentication: other apps on this device may access the server. Do not expose it to a network.

Run `bash tests/smoke.sh` with an installed server and Small model; uses separate state and port 28765.
