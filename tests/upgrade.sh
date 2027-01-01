#!/usr/bin/env bash
# Offline migration from the actual release installers, not mocked launchers.
set -euo pipefail
unset CDPATH BASH_ENV ENV
for key in "${!WHISPER_@}"; do unset "$key"; done
root=$(cd "$(dirname "$0")/.." && pwd -P)
base=$(mktemp -d "${TMPDIR:-/tmp}/whisperctl-upgrade.XXXXXXXX")
base=$(cd "$base" && pwd -P)
trap 'rm -rf -- "$base"' EXIT
export TMPDIR=$base HOME=$base/home PREFIX=$base/prefix
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$base
export GIT_ALLOW_PROTOCOL=file GIT_NO_LAZY_FETCH=1
mkdir -p "$HOME" "$PREFIX/bin" "$base/guard"
fail(){ echo "$tag: $*" >&2; exit 1; }

# Catch forbidden calls even when the installer ignores their exit status.
# shellcheck disable=SC2016
printf '#!%s\necho "$0" >> "$TMPDIR/forbidden"\nexit 97\n' "$(command -v sh)" > "$base/deny"
chmod 700 "$base/deny"
for cmd in curl wget npm npx pkg apt apt-get whisperctl whisper-watchdog whisper-download whisper-server; do
 ln -s "$base/deny" "$base/guard/$cmd"
done
cat > "$base/sitecustomize.py" <<'PY'
import os, sys

def offline(event, args):
    if event not in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto'):
        return
    # Simulate a closed local health port without contacting any service.
    address = args[:2] if event == 'socket.getaddrinfo' else args[1]
    if address != ('127.0.0.1', int(os.environ['WHISPER_PORT'])):
        with open(os.environ['TMPDIR'] + '/forbidden', 'a') as log:
            print(event, file=log)
    raise ConnectionRefusedError('offline migration test')

sys.addaudithook(offline)
PY
export WHISPER_PORT=28764
original_path=$PATH
commands=(whisperctl whisper-watchdog whisper-download)
check_state(){
 [[ ! -e $base/forbidden ]] || fail 'forbidden external command or network access'
 cmp "$case_dir/config" "$cfg"
 cmp "$case_dir/boot" "$hook"
 [[ -x $hook && -f $state/enabled && -f $state/paused ]] || fail 'boot or pause state changed'
 cmp "$case_dir/model" "$state/model"
 [[ ! -s $state/events.log ]] || fail 'unexpected supervisor activity'
 [[ ! -d $models || -z $(ls -A "$models") ]] || fail 'unexpected model files'
}
check_commands(){
 local cmd
 for cmd in "${commands[@]}"; do
  [[ -x $bin/$cmd && ! -L $bin/$cmd ]] || fail "invalid launcher: $cmd"
  cmp "$case_dir/$cmd" "$bin/$cmd"
 done
}
upgrade(){ (cd "$root" && bash install.sh --upgrade); }

for tag in v0.1.0 v0.2.0; do
 echo "Testing migration from $tag"
 case_dir=$base/$tag
 export HOME=$case_dir/home PREFIX=$case_dir/prefix
 bin=$PREFIX/bin
 export PATH=$bin:$base/guard:$original_path
 mkdir -p "$HOME" "$bin" "$case_dir/source"
 git -C "$root" archive "refs/tags/$tag" | tar -xf - -C "$case_dir/source"
 cd "$case_dir"
 bash source/install.sh --no-packages --no-build --no-download --boot
 cfg=$HOME/.config/whisperctl/whisper.conf
 hook=$HOME/.termux/boot/90-whisperctl
 state=$HOME/.whisper-watchdog
 models=$HOME/.cache/whisper-models
 printf '# preserve %s\nWHISPER_PORT=%s\nWHISPER_THREADS=2\n' "$tag" "$WHISPER_PORT" > "$cfg"
 echo '# preserve custom boot hook' >> "$hook"
 mkdir -p "$state"
 touch "$state/enabled" "$state/paused"
 printf turbo > "$state/model"
 cp "$state/model" model
 cp "$cfg" config
 cp "$hook" boot
 for cmd in "${commands[@]}"; do cp "$bin/$cmd" "$cmd"; done
 before=$("$bin/whisperctl" status)
 check_state
 upgrade
 check_state
 cli=$PREFIX/bin/whisperctl
 "$cli" version --json | python3 -c 'import json, sys
if json.load(sys.stdin)["version"] != "v0.2.3": sys.exit("wrong migrated version")'
 if "$cli" update --help | grep -- '--rollback' >/dev/null; then
  "$cli" update --rollback
 else
  "$cli" rollback
 fi
 check_commands
 # The restored v0.1.0 / v0.2.0 CLI supports only plain-text status.
 restored=$("$cli" status)
 [[ $restored == "$before" ]] || fail 'service status changed after rollback'
 for field in watchdog=False enabled=True paused=True model=turbo; do
  [[ " $restored " == *" $field "* ]] || fail "missing $field after rollback"
 done
 check_state
 # Neither legacy CLI supports update. Check parsing, not a live release query.
 "$cli" models > /dev/null
 if "$cli" update > legacy.log 2>&1; then fail 'legacy update unexpectedly accepted'; else
  [[ $? == 2 ]] || fail 'expected legacy argument parser rejection'
 fi

 # Replace the last launcher: a failed upgrade must not partially swap earlier ones.
 printf '#!/bin/sh\n# foreign command\nexit 42\n' > whisper-download
 cp whisper-download "$bin/whisper-download"
 if upgrade; then fail 'upgrade accepted a foreign command'; fi
 check_commands
 check_state
 echo "$tag: OK"
done
