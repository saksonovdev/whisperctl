#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${PREFIX:?Set PREFIX to the Termux prefix}"
model=small; boot=no; build=yes; packages=yes
for opt in "$@"; do
 case $opt in
  --boot) boot=yes;; --no-build) build=no;; --no-packages) packages=no;;
  --no-download) model=;; --turbo) model=turbo;;
  *) echo "Unknown option: $opt" >&2; exit 2;;
 esac
done
if [[ $packages = yes ]]; then pkg install git cmake clang make python curl; fi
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
check(){ if [[ -e $1 || -L $1 ]]; then grep -qxF '# installed by whisperctl' "$1" || { echo "Refusing to overwrite $1" >&2; exit 1; }; fi; }
for f in bin/whisper{ctl,-watchdog,-download}; do check "$PREFIX/$f"; done
if [[ $boot = yes ]]; then check "$hook"; fi
if [[ ! -e $cfg/whisper.conf ]]; then cp whisper.conf.example "$cfg/whisper.conf"; fi
for f in bin/whisper{ctl,-watchdog,-download}; do
 interp=$py; if [[ $f = bin/whisper-watchdog ]]; then interp=$shell; fi
 tmp=$(mktemp "$bin/.whisper.XXXXXX")
 { printf '#!%s\n# installed by whisperctl\n' "$interp"; tail -n +2 "$f"; } > "$tmp"
 chmod 755 "$tmp"; mv "$tmp" "$PREFIX/$f"
done
if [[ -n $model ]]; then "$bin/whisperctl" download "$model"; fi
if [[ $boot = yes ]]; then
 mkdir -p "$(dirname "$hook")"
 printf '#!%s\n# installed by whisperctl\nexec "%s/whisperctl" auto\n' "$shell" "$bin" > "$hook"
 chmod 700 "$hook"
fi
echo 'Installed. Select a model with whisperctl model small|turbo, then run whisperctl enable.'
