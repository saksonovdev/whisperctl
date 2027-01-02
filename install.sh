#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PREFIX:?Set PREFIX to the Termux prefix}"
if [[ $# == 1 && $1 == --upgrade ]]; then exec python3 bin/whisperctl migrate; fi
model=small; boot=no; build=yes; packages=yes; start=no; selection=0
for opt in "$@"; do
 case $opt in
  --help|-h) echo 'bash install.sh --upgrade OR bash install.sh [--start] [--boot] [--small|--turbo] [--no-packages] [--no-download] [--no-build]'; exit 0;;
  --start) start=yes;; --small) model=small; selection=$((selection+1));;
  --boot) boot=yes;; --no-build) build=no;; --no-packages) packages=no;;
  --no-download) model=; selection=$((selection+1));; --turbo) model=turbo; selection=$((selection+1));;
  *) echo "Unknown option: $opt" >&2; exit 2;;
 esac
done
if ((selection > 1)) || [[ $start = yes && -z $model ]]; then
 echo 'Incompatible model options. Choose one; --start requires verified weights.' >&2; exit 2
fi
if [[ $start = yes && ( -e ${WHISPER_CONFIG:-$HOME/.config/whisperctl/whisper.conf} || -e ${WHISPER_STATE:-$HOME/.whisper-watchdog} ) ]]; then
 echo 'Existing configuration: omit --start; use whisperctl start explicitly.' >&2; exit 1
fi
if [[ $packages = yes ]]; then
 command -v pkg >/dev/null || { echo 'Termux pkg not found.' >&2; exit 1; }
 pkg install git cmake clang make python curl || { echo 'Check network and run pkg update, then retry.' >&2; exit 1; }
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else "Python 3.10+ required")'
if [[ $build = yes && ! -x ${WHISPER_SERVER:-$HOME/whisper.cpp/build/bin/whisper-server} ]]; then
 free=$(python3 -c 'import shutil,os; print(shutil.disk_usage(os.environ["HOME"]).free//1048576)')
 echo "Build: $(uname -m), $free MiB free in HOME"
 ((free >= 1024)) || { echo 'Need at least 1 GiB free before compiling (packages and models may require more).' >&2; exit 1; }
fi
py=$(command -v python3); shell=$(command -v sh)
if [[ $build = yes && ! -x ${WHISPER_SERVER:-$HOME/whisper.cpp/build/bin/whisper-server} ]]; then
 src=$HOME/whisper.cpp
 rev=c331e9ca30b539cb5104150cabd654b6d6cd011c
 if [[ ! -e $src ]]; then
  git init -q "$src"
  git -C "$src" remote add origin https://github.com/ggml-org/whisper.cpp.git
  git -C "$src" fetch --depth=1 origin "$rev"
  git -C "$src" checkout --detach "$rev"
 elif [[ $(git -C "$src" rev-parse HEAD) != "$rev" ]]; then
  echo 'Existing source differs; build it manually and use --no-build.' >&2; exit 1
 fi
 cmake -S "$src" -B "$src/build" -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_SERVER=ON -DWHISPER_BUILD_TESTS=OFF -DGGML_OPENMP=OFF -DBUILD_SHARED_LIBS=OFF
 cmake --build "$src/build" --target whisper-server -j "${JOBS:-4}"
fi
bin=$PREFIX/bin; cfg=$HOME/.config/whisperctl; hook=$HOME/.termux/boot/90-whisperctl
mkdir -p "$bin" "$cfg"
owned(){
 [[ -f $1 && ! -L $1 ]] || return 1
 python3 -I -c 'import sys
with open(sys.argv[1], "rb") as f:
    first = f.readline(4096)
    sys.exit(not (first.startswith(b"#!") and first.endswith(b"\n") and
                  f.readline(4096) == b"# installed by whisperctl\n"))' "$1"
}
check(){
 if [[ -e $1 || -L $1 ]]; then
  owned "$1" || { echo "Refusing to overwrite $1" >&2; exit 1; }
 fi
}
for f in bin/whisper{ctl,-watchdog,-download,-update}; do check "$PREFIX/$f"; done
if [[ $boot = yes ]]; then check "$hook"; fi
if [[ ! -e $cfg/whisper.conf ]]; then cp whisper.conf.example "$cfg/whisper.conf"; fi
for f in bin/whisper{ctl,-watchdog,-download,-update}; do
 interp=$py; if [[ $f = bin/whisper-watchdog ]]; then interp=$shell; fi
 tmp=$(mktemp "$bin/.whisper.XXXXXX")
 { printf '#!%s\n# installed by whisperctl\n' "$interp"; if [[ $f = bin/whisper-update ]]; then tail -n +3 "$f"; else tail -n +2 "$f"; fi; } > "$tmp"
 chmod 755 "$tmp"; mv "$tmp" "$PREFIX/$f"
done
if [[ -n $model ]]; then "$bin/whisperctl" model --download "$model"; fi
if [[ $boot = yes ]]; then
 mkdir -p "$(dirname "$hook")"
 printf '#!%s\n# installed by whisperctl\nexec "%s/whisperctl" boot\n' "$shell" "$bin" > "$hook"
 chmod 700 "$hook"
fi
if [[ $start = yes ]]; then
 "$bin/whisperctl" model "$model"
 if [[ $boot = yes ]]; then "$bin/whisperctl" enable; else "$bin/whisperctl" start; fi
 "$bin/whisperctl" doctor
 exit 0
fi
echo 'Installed. Select a model with whisperctl model small|turbo, then run whisperctl enable.'
