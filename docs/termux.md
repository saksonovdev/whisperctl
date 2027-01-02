# whisperctl on a fresh Termux installation

[Русский](termux.ru.md) · [Commands](../README.md#setup) · [Upgrade an existing installation](update.md)

Automatic model installation in Termux requires Android 11+ (API 30) or hard-link support. Existing models can still be verified without either.

Release `v0.3.0`. Open the [official Termux app](https://github.com/termux/termux-app/releases) once. Run inside private HOME, not shared Android storage. Packages, GitHub and Hugging Face need internet during setup. Inference is local; root, microphone access, an agent app, Node and pip packages are not required.

## First start

Stop on errors and review package prompts. Allow several GB for dependencies and compilation. The installer checks for at least 1 GiB before compiling. `JOBS=2 bash install.sh --start` limits compiler parallelism. Default Small is ~190 MB; add `--turbo` to install Turbo (~574 MB) instead. Omit `--start` on repeat installs.

```sh
pkg update && pkg install git
mkdir -p ~/devel/projects/gh/saksonovdev
cd ~/devel/projects/gh/saksonovdev
git clone --branch v0.3.0 --depth 1 https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh --start
```

## Verify the server

```sh
whisperctl status
whisperctl doctor
whisperctl run
```

| Step | Expected result |
|---|---|
| `whisperctl status` | `watchdog` and `healthy` both show `True` (`true` in `status --json`). |
| `whisperctl doctor` | Four `OK` checks: executable, full model digest, supervisor lock and `/health`. The command does not download or repair files. A failed check returns a nonzero exit code. |
| `whisperctl run` | A line of English text, usually including “country”, from `~/whisper.cpp/samples/jfk.wav`. |

`run` posts the file to `http://127.0.0.1:<WHISPER_PORT>/v1/audio/transcriptions`. It takes the port from configuration (default `18765`) with the environment taking precedence. It uses no microphone, proxy or redirects. It does not start the service, download files or log the transcript. Only HTTP 200 with a nonblank JSON `text` string counts as success. Errors go to stderr with a nonzero exit code. `--timeout` belongs to `run`; for a slow device use `whisperctl run --timeout 300` (default 120 seconds, range 1–600).

If you used `--no-build`, set a custom `WHISPER_SERVER` or removed the engine checkout, supply a short, non-sensitive file: `whisperctl run "$HOME/sample.wav"`. Use a regular file, no symlink, up to 8 MiB, mono 16-bit PCM at 16 kHz. An explicit path enables automatic language detection for that request. The default sample uses English. Both leave `WHISPER_LANG` unchanged. The update package contains scripts only.

## Models

`whisperctl model` lists all official whisper.cpp model files, their sizes and whether they are downloaded, selected or English-only. The default `small` preset is `ggml-small-q5_1.bin` (~190 MiB); `turbo` is `ggml-large-v3-turbo-q5_0.bin` (~574 MiB). All official variants from `tiny` through `large-v3` and `large-v3-turbo` are available, including full-precision models, quantizations and `.en` models; the full `ggml-small.bin` file uses the name `small-f16`.

```sh
whisperctl model --download tiny-q5_1
whisperctl model tiny-q5_1
```

`model --download NAME` only downloads and verifies SHA-256 without changing the selected model. `model NAME` selects an already verified model and restarts a running service. English-only `.en` models always run with language `en`. Large models need from 1.5 to 3 GiB of disk space and considerably more RAM; the download command checks free space first. Custom weights with other digests are not supported.

### HTTP checks for older versions

Before v0.2.3, use the following requests. Substitute the configured port and actual sample path if needed:

```sh
curl --noproxy '*' -fsS --max-time 4 http://127.0.0.1:18765/health
curl --noproxy '*' -fsS --max-time 120 \
  -F "file=@$HOME/whisper.cpp/samples/jfk.wav" -F language=en -F model=whisper-1 \
  http://127.0.0.1:18765/v1/audio/transcriptions
```

Expect `{"status":"ok"}` and JSON `text` containing “country”. If `/health` passes but transcription fails, check the WAV path, format and model before configuring an app.

## Client and automatic start

For [SasayakiRU](https://github.com/saksonovdev/sasayaki-ru) (default branch [`l10n/ru`](https://github.com/saksonovdev/sasayaki-ru/tree/l10n/ru)) on the same phone:

1. Add a provider at `http://127.0.0.1:18765` without a key. The app adds `/v1/audio/transcriptions`.
2. Enter `whisper-1` manually, even if `/v1/models` is unavailable. Choose the local speech provider and language in the active profile. Disable text cleanup for the first test: an external chat model can receive the transcript.
3. Dictate a short, non-sensitive phrase. If `whisperctl run` works but the app reports that it is offline, check Android connectivity. Older builds can require an active network before sending even a local request. See [SasayakiRU issue #1](https://github.com/saksonovdev/sasayaki-ru/issues/1). The home screen health indicator in older builds expects the default port `18765`.

Use `whisperctl model small` or download Turbo with `whisperctl model --download turbo` and select it with `whisperctl model turbo`. Other apps on the phone can access the unauthenticated loopback port. Do not expose it externally.

For automatic start install [Termux:Boot](https://github.com/termux/termux-boot/releases) with the same signing identity as Termux, open once, run `bash install.sh --boot` and `whisperctl enable`. The hook runs `whisperctl boot`. Reboot, unlock, check status with `whisperctl status --check` or `whisperctl doctor`. A hook alone does not guarantee startup under Android battery limits. `disable` prevents auto start, `stop` pauses until `start` or `enable`.

**Upgrading from v0.2.3:** the old hook calls `whisperctl auto`, which was renamed to `boot`. After updating to v0.3.0, run `bash install.sh --boot` once from the v0.3.0 checkout. Verify that `~/.termux/boot/90-whisperctl` calls `whisperctl boot`, then run `whisperctl doctor` and check after a reboot. Migrations via `bash install.sh --upgrade` from v0.1.0 or v0.2.0 update the owned hook automatically.

## Termux:Widget

Control an existing `whisperctl` installation from the Android home screen. No rebuild, Termux:API or microphone access is needed.

1. Install [Termux:Widget](https://github.com/termux/termux-widget#installation) from the same source as Termux: [GitHub](https://github.com/termux/termux-widget/releases) or [F-Droid](https://f-droid.org/packages/com.termux.widget/). The signing keys must match.
2. From the v0.3.0 checkout run `python3 scripts/widget.py install`. If you already downloaded the v0.2.3 helper as `~/widget.py`, its shortcuts remain compatible; `whisperctl uninstall --purge` removes a marked `~/widget.py`. Shortcuts from v0.2.3 continue to call the unchanged `start`, `status`, `restart` and `stop` commands.

3. Long-press an empty space on the Android home screen and choose **Widgets**. Under **Termux:Widget**, add **Termux widget** with the list of commands. Tap **↻** if it is already there. Try `whisperctl/status` first.

Each tap opens a separate Termux session. If Android keeps the home screen visible, open the Termux app or tap its notification. On Android 10 and newer, allow **Display over other apps** for Termux if you want the session to open without tapping its notification. Read the result and press **Enter** to close the session.

| Shortcut | Result |
|---|---|
| `whisperctl/status` | Shows a snapshot. Both `watchdog` and `healthy` should be `True` when ready. |
| `whisperctl/start` | Starts the selected model or keeps the existing service running. |
| `whisperctl/restart` | Restarts the service. This can interrupt dictation. |
| `whisperctl/stop` | Stops the service and pauses automatic starts. Tap `whisperctl/start` to resume dictation. |

If you use a custom port or state directory, set it in `~/.config/whisperctl/whisper.conf`. Shortcuts do not read `.zshrc`.

To remove the controls, run `python3 scripts/widget.py remove` (or `python3 -I ~/widget.py remove`) and tap **↻**. This leaves the service running and deletes only unchanged shortcuts in `~/.shortcuts/whisperctl/`. On a naming conflict, inspect the reported file or link before retrying setup. `whisperctl uninstall` also removes unchanged shortcuts together with the service commands; `whisperctl uninstall --purge` cleans the marked `~/widget.py` as well. `bash uninstall.sh` remains the legacy path for older installations.

## Recovery

- Package/linker errors: check connectivity, run `pkg update`, review `pkg upgrade` before accepting changes and retry. Do not reset app data.
- Wrong digest: preserve the suspect file separately, check the source, then retry `whisperctl model --download small`.
- Port occupied: inspect `whisperctl logs`; leave unrelated processes alone. Stop your service before editing `WHISPER_PORT` in `~/.config/whisperctl/whisper.conf`. Update the client and any manual URLs. `whisperctl run` reads the configured port.
- Existing source checkout: use `--no-build` with `WHISPER_SERVER` set to the existing executable.
- For a repeat install of the same version use `bash install.sh` without `--start`. To change versions, `whisperctl uninstall --purge --yes` prepares a clean environment, then install the desired tag with `git clone --branch vX.Y.Z` and `bash install.sh --start`. `whisperctl uninstall` without `--purge` keeps configuration, models, logs and `~/whisper.cpp`. The legacy `uninstall.sh` removes marked launchers and the boot hook and keeps user data.

In an [issue](https://github.com/saksonovdev/whisperctl/issues/new/choose), include versions, the model, the first failed step and a redacted error. Omit audio, transcripts, local paths and provider settings.
