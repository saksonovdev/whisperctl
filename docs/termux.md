# whisperctl on a fresh Termux installation

[Русский](termux.ru.md) · [Commands](../README.md#setup) · [Upgrade an existing installation](update.md)

Automatic model installation in Termux requires Android 11+ (API 30) or hard-link support. Existing models can still be verified without either.

Release `v0.2.1`. Open the [official Termux app](https://github.com/termux/termux-app/releases) once. Run inside private HOME, not shared Android storage. Packages, GitHub and Hugging Face need internet during setup. Inference is local; root, microphone access, an agent app, Node and pip packages are not required.

## First start

Stop on errors and review package prompts. Allow several GB for dependencies and compilation. The installer checks for at least 1 GiB before compiling. `JOBS=2 bash install.sh --start` limits compiler parallelism. Default Small is ~190 MB; add `--turbo` to install Turbo (~574 MB) instead. Omit `--start` on repeat installs.

```sh
pkg update && pkg install git
mkdir -p ~/devel/projects/gh/saksonovdev
cd ~/devel/projects/gh/saksonovdev
git clone --branch v0.2.1 --depth 1 https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh --start
```

## Verify the server

```sh
whisperctl status
whisperctl doctor
curl --noproxy '*' -fsS --max-time 4 http://127.0.0.1:18765/health
curl --noproxy '*' -fsS --max-time 120 \
  -F "file=@$HOME/whisper.cpp/samples/jfk.wav" -F language=en -F model=whisper-1 \
  http://127.0.0.1:18765/v1/audio/transcriptions
```

| Step | Expected result |
|---|---|
| `whisperctl status` | `watchdog` and `healthy` both show `True` (`true` in `status --json`). |
| `whisperctl doctor` | Four `OK` checks: executable, full model digest, supervisor lock and `/health`. The command does not download or repair files. A failed check returns a nonzero exit code. |
| `GET /health` | `{"status":"ok"}`. If the watchdog is inactive, check which process owns the port. |
| `POST /v1/audio/transcriptions` | JSON `text` contains “country”. This uses the bundled WAV, without microphone access. |

If the HTTP check passes but transcription fails, check the WAV path, request format and model before configuring an app.

## Client and automatic start

For [Sasayaki RU](https://github.com/saksonovdev/sasayaki/tree/l10n/ru) on the same phone:

1. Add a provider at `http://127.0.0.1:18765` without a key. The app adds `/v1/audio/transcriptions`.
2. Enter `whisper-1` manually, even if `/v1/models` is unavailable. Choose the local speech provider and language in the active profile. Disable text cleanup for the first test: an external chat model can receive the transcript.
3. Dictate a short, non-sensitive phrase. If the app reports that it is offline after the WAV test passed, check Android connectivity. [Revision c9fbb7c](https://github.com/saksonovdev/sasayaki/blob/c9fbb7c7304b50e12004df47d4af617b2d35c70f/app/src/main/java/com/sasayaki/domain/transcription/TranscriptionManager.kt#L91) checks for a network before requesting local transcription. See the [offline test case](https://github.com/saksonovdev/sasayaki/issues/1). The home screen health indicator expects the default port `18765`.

Use `whisperctl model small` or download Turbo with `whisperctl download turbo` and select it with `whisperctl model turbo`. Other apps on the phone can access the unauthenticated loopback port. Do not expose it externally.

For automatic start install [Termux:Boot](https://github.com/termux/termux-boot/releases) with the same signing identity as Termux, open once, run `bash install.sh --boot` and `whisperctl enable`. Reboot, unlock, check status. A hook alone does not guarantee startup under Android battery limits. `disable` prevents auto start, `stop` pauses until `start` or `enable`.

## Recovery

- Package/linker errors: check connectivity, run `pkg update`, review `pkg upgrade` before accepting changes and retry. Do not reset app data.
- Wrong digest: preserve the suspect file separately, check the source, then retry `whisperctl download small`.
- Port occupied: inspect `whisperctl logs`; leave unrelated processes alone. Stop your service before editing `WHISPER_PORT` in `~/.config/whisperctl/whisper.conf`. Match the client and test URLs.
- Existing source checkout: use `--no-build` with `WHISPER_SERVER` set to the existing executable.
- For a repeat install of the same version use `bash install.sh` without `--start`. To change versions, see [migration and rollback](update.md). Run `bash uninstall.sh` from the matching checkout to stop and remove marked launchers and the boot hook. Config, models, logs and engine remain.

In an [issue](https://github.com/saksonovdev/whisperctl/issues/new/choose), include versions, the model, the first failed step and a redacted error. Omit audio, transcripts, local paths and provider settings.
