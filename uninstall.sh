#!/usr/bin/env bash
set -eu
: "${PREFIX:?Set PREFIX}"
owned(){
 local first second
 [[ -f $1 && ! -L $1 ]] || return 1
 { IFS= read -r first && IFS= read -r second; } < "$1" || return 1
 [[ $first == '#!'* && $second == '# installed by whisperctl' ]]
}
ctl=$PREFIX/bin/whisperctl
if owned "$ctl"; then "$ctl" disable; "$ctl" stop; fi
for file in "$PREFIX"/bin/whisper{ctl,-watchdog,-download,-update} "$HOME/.termux/boot/90-whisperctl"; do
 if owned "$file"; then rm -- "$file"; fi
done
echo 'Kept models, configuration, state and whisper.cpp.'
