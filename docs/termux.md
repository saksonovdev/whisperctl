# whisperctl on a fresh Termux installation

Automatic model installation in Termux requires Android 11+ (API 30) or hard-link support. Existing models can still be verified without either.


Pre-release branch `feat/termux-bootstrap`. Open the [official Termux app](https://github.com/termux/termux-app/releases) once. Run inside private HOME, not shared Android storage. Packages, GitHub and Hugging Face need internet during setup. Inference is local; root, microphone access, an agent app, Node and pip packages are not required.

```sh
pkg update && pkg install git
mkdir -p ~/devel/projects/gh/saksonovdev
cd ~/devel/projects/gh/saksonovdev
git clone -b feat/termux-bootstrap https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh --start
whisperctl status
whisperctl doctor
curl --noproxy '*' -fsS --max-time 4 http://127.0.0.1:18765/health
curl --noproxy '*' -fsS --max-time 120 \
  -F "file=@$HOME/whisper.cpp/samples/jfk.wav" -F language=en -F model=whisper-1 \
  http://127.0.0.1:18765/v1/audio/transcriptions
```

Stop on errors. Review package prompts. Allow several GB for dependencies and compilation, not merely the 1 GiB build guard. `JOBS=2` limits compiler parallelism. Default Small is ~190 MB; add `--turbo` to install Turbo (~574 MB) instead. Omit `--start` on repeat installs. Expect `healthy=True`, four OK checks, JSON status `ok` and English text containing “country”. Doctor hashes the selected model, checks the executable, supervisor lock and local endpoint without downloading or repairing anything. It returns nonzero on failure. Boot support is optional.

For Sasayaki use `http://127.0.0.1:18765` without a key and enter `whisper-1` manually; `/v1/models` is not required. The server selects the actual model. Other apps can access the unauthenticated loopback port. Do not expose it externally.

For automatic start install [Termux:Boot](https://github.com/termux/termux-boot/releases) with the same signing identity as Termux, open once, run `bash install.sh --boot` and `whisperctl enable`. Reboot, unlock, check status. A hook alone does not guarantee startup under Android battery limits. `disable` prevents auto start, `stop` pauses until `start` or `enable`.

## Recovery

- Package/linker errors: check connectivity, run `pkg update`, review `pkg upgrade` before accepting changes and retry. Do not reset app data.
- Wrong digest: preserve the suspect file separately, check the source, then retry `whisperctl download small`.
- Port occupied: inspect `whisperctl logs`; leave unrelated processes alone. Stop your service before editing `WHISPER_PORT` in `~/.config/whisperctl/whisper.conf`. Match the client and test URLs.
- Existing source checkout: use `--no-build` with `WHISPER_SERVER` set to the existing executable.
- Run `bash uninstall.sh` from the checkout to stop and remove marked launchers and boot hook. Config, models, logs and engine remain. Reinstall from a known good release to roll back.
