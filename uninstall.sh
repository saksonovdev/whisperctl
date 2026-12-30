#!/usr/bin/env bash
set -eu
: "${PREFIX:?Set PREFIX}"
owned(){ [[ -f $1 && ! -L $1 ]] && grep -qxF '# installed by whisperctl' "$1"; }
ctl=$PREFIX/bin/whisperctl
if owned "$ctl"; then "$ctl" disable; "$ctl" stop; fi
for file in "$PREFIX"/bin/whisper{ctl,-watchdog,-download,-update} "$HOME/.termux/boot/90-whisperctl"; do
 if owned "$file"; then rm -- "$file"; fi
done
echo 'Kept models, configuration, state and whisper.cpp.'
