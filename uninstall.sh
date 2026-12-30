#!/usr/bin/env bash
set -eu
: "${PREFIX:?Set PREFIX}"
owned(){
 [[ -f $1 && ! -L $1 ]] || return 1
 python3 -I -c 'import sys
with open(sys.argv[1], "rb") as f:
    first = f.readline(4096)
    sys.exit(not (first.startswith(b"#!") and first.endswith(b"\n") and
                  f.readline(4096) == b"# installed by whisperctl\n"))' "$1"
}
ctl=$PREFIX/bin/whisperctl
if owned "$ctl"; then "$ctl" disable; "$ctl" stop; fi
for file in "$PREFIX"/bin/whisper{ctl,-watchdog,-download,-update} "$HOME/.termux/boot/90-whisperctl"; do
 if owned "$file"; then rm -- "$file"; fi
done
echo 'Kept models, configuration, state and whisper.cpp.'
