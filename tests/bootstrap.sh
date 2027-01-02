#!/usr/bin/env bash
# Opt-in network test: no host package installation, isolated engine and weights.
set -euo pipefail
cd "$(dirname "$0")/.."
base=$(mktemp -d "${TMPDIR:-/tmp}/whisperctl-bootstrap.XXXXXXXX")
toolchain_prefix=${PREFIX:-/usr}
export HOME="$base/home" PREFIX="$base/prefix"
unset WHISPER_CONFIG WHISPER_STATE WHISPER_SERVER WHISPER_MODELS WHISPER_LANG WHISPER_THREADS
mkdir -p "$HOME" "$PREFIX/bin"
if [[ -f $toolchain_prefix/include/android/api-level.h ]]; then
 mkdir -p "$PREFIX/include/android"
 cp "$toolchain_prefix/include/android/api-level.h" "$PREFIX/include/android/"
fi
export PATH="$PREFIX/bin:$PATH"
WHISPER_PORT=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])')
export WHISPER_PORT
[[ $WHISPER_PORT =~ ^[0-9]+$ && $WHISPER_PORT != 18765 ]] || exit 1
cleanup(){
 if [[ -x $PREFIX/bin/whisperctl ]]; then "$PREFIX/bin/whisperctl" stop || return 1; fi
 rm -rf -- "$base"
}
trap cleanup EXIT
bash install.sh --no-packages --start
cfg=$HOME/.config/whisperctl/whisper.conf
echo '# test marker' >> "$cfg"
bash install.sh --no-packages
grep -qx '# test marker' "$cfg"
whisperctl test | grep -iw country >/dev/null
ln -s "$(command -v sh)" "$PREFIX/bin/sh"
python3 scripts/widget.py install
widget=$HOME/.shortcuts/whisperctl
"$widget/status" </dev/null | grep -E '^healthy +True$' >/dev/null
"$widget/restart" </dev/null
whisperctl test "$HOME/whisper.cpp/samples/jfk.wav" | grep -iw country >/dev/null
"$widget/stop" </dev/null
if whisperctl doctor; then exit 1; fi
if whisperctl test; then exit 1; fi
"$widget/start" </dev/null
whisperctl doctor
bash uninstall.sh
test -s "$cfg"
echo 'PASS: real engine, verified model, transcription, repeat install, widget scripts, offline diagnostics, uninstall'
