#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
base=$(mktemp -d "${TMPDIR:-/tmp}/whisperctl-integration.XXXXXXXX")
export HOME=$base/home PREFIX=$base/prefix
mkdir -p "$HOME"
unset WHISPER_CONFIG WHISPER_STATE WHISPER_PORT WHISPER_SERVER WHISPER_MODELS WHISPER_THREADS WHISPER_LANG
export PATH="$PREFIX/bin:$PATH"
mkdir -p "$HOME/.cache/whisper-models" "$HOME/whisper.cpp/build/bin"
if [[ ${1:-} == --real ]]; then
 ln -s "$2/whisper.cpp/build/bin/whisper-server" "$HOME/whisper.cpp/build/bin/whisper-server"
 for m in small-q5_1 large-v3-turbo-q5_0; do ln -s "$2/.cache/whisper-models/ggml-$m.bin" "$HOME/.cache/whisper-models/"; done
else
 mock="$HOME/whisper.cpp/build/bin/whisper-server"
 printf '#!%s\n' "$(command -v python3)" > "$mock"
 cat >> "$mock" <<'PY'
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
assert Path(sys.argv[sys.argv.index('-m') + 1]).is_file()
class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"status":"ok"}')
HTTPServer(('127.0.0.1', int(sys.argv[sys.argv.index('--port')+1])), Health).serve_forever()
PY
 chmod +x "$mock"
 touch "$HOME/.cache/whisper-models/ggml-"{small-q5_1,large-v3-turbo-q5_0}.bin
fi
bash install.sh --no-packages --no-build --no-download --boot
trap 'bash uninstall.sh && rm -rf -- "$base"' EXIT
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])')
sed -i "s/18765/$port/" "$HOME/.config/whisperctl/whisper.conf"
ln -s "$(command -v sh)" "$PREFIX/bin/sh"
widget=$HOME/.shortcuts/whisperctl
python3 scripts/widget.py install
test ! -e "$HOME/.whisper-watchdog"
if [[ ${1:-} == --real ]]; then
 whisperctl model --download small; whisperctl model --download turbo
else
 if whisperctl model --download small || whisperctl start || "$widget/start" </dev/null || whisperctl doctor; then exit 1; fi
 if whisperctl doctor turbo || bash install.sh --no-download --small --no-packages --no-build; then exit 1; fi
 # Only the disposable installed test copy trusts synthetic fixture bytes.
 python3 - "$PREFIX/bin/whisper-download" <<'PYFIX'
import hashlib,re,sys
from pathlib import Path
p=Path(sys.argv[1]); data=p.read_text()
for model in Path.home().glob('.cache/whisper-models/*.bin'):
    model.write_bytes(model.name.encode())
    data=re.sub(re.escape(model.name)+"', '[a-f0-9]{64}", model.name+"', '"+hashlib.sha256(model.read_bytes()).hexdigest(),data)
p.write_text(data)
PYFIX
fi
# Exercise expansion by the manager itself.
# shellcheck disable=SC2088
export WHISPER_MODELS='~/.cache/whisper-models'
"$widget/start" </dev/null
events=$(whisperctl logs)
"$widget/start" </dev/null
test "$events" = "$(whisperctl logs)"
"$widget/status" </dev/null | grep -E '^healthy +True$' >/dev/null
if bash install.sh --no-packages --no-build --start; then exit 1; fi
whisperctl status --check
whisperctl enable
whisperctl doctor
whisperctl status --check
whisperctl model turbo
whisperctl status --check
whisperctl model small
events=$(whisperctl logs)
"$widget/restart" </dev/null
test "$events" != "$(whisperctl logs)"
whisperctl status --check
python3 scripts/widget.py remove
whisperctl status --check
python3 scripts/widget.py install
"$widget/stop" </dev/null
"$widget/status" </dev/null | grep -E '^paused +True$' >/dev/null
bash "$HOME/.termux/boot/90-whisperctl"
if whisperctl status --check; then exit 1; fi
whisperctl logs
whisperctl model | grep '^small ' >/dev/null
bash uninstall.sh
trap - EXIT
test ! -e "$PREFIX/bin/whisperctl"
test ! -e "$HOME/.termux/boot/90-whisperctl"
for action in start stop restart status; do test ! -e "$widget/$action"; done
test -f "$HOME/.config/whisperctl/whisper.conf"
rm -rf -- "$base"
echo PASS
