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
# Resolve the checkout, not a directory containing a link to this uninstaller.
if [[ ! -L $HOME/.shortcuts && ! -L $HOME/.shortcuts/whisperctl && -d $HOME/.shortcuts/whisperctl &&
      -n ${BASH_SOURCE[0]:-} ]] && self=$(realpath -- "${BASH_SOURCE[0]}"); then
 root=${self%/*}
 widget=$root/scripts/widget.py
 if [[ ! -L $root/scripts && ! -L $root/scripts/package.py && ! -L $root/install.sh &&
       -f $root/install.sh && -f $root/scripts/package.py &&
       ! -L $widget && -f $widget ]] &&
    IFS= read -r -n 128 marker < "$widget" && [[ $marker == '# whisperctl: Termux:Widget helper' ]]; then
  python3 -I "$widget" remove || echo 'Check remaining Termux:Widget shortcuts in ~/.shortcuts/whisperctl.' >&2
 fi
fi
for file in "$PREFIX"/bin/whisper{ctl,-watchdog,-download,-update} "$HOME/.termux/boot/90-whisperctl"; do
 if owned "$file"; then rm -- "$file"; fi
done
echo 'Kept models, configuration, state and whisper.cpp.'
