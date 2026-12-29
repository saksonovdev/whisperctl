#!/usr/bin/env bash
# Disposable GitHub-hosted AVD only. Never install on a developer's phone.
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true && $(adb shell getprop ro.kernel.qemu | tr -d '\r') == 1 ]]
adb install "$RUNNER_TEMP/termux.apk"
adb shell am start -W -n com.termux/.app.TermuxActivity
prefix=/data/data/com.termux/files/usr
home=/data/data/com.termux/files/home
for n in {1..60}; do
 if adb shell run-as com.termux test -x "$prefix/bin/bash"; then break; fi
 sleep 2
done
adb shell run-as com.termux test -x "$prefix/bin/bash"
# Run commands as the debug app's uid, not as root. No GitHub token enters the guest.
termux() {
 adb shell -T "run-as com.termux /system/bin/env HOME=$home PREFIX=$prefix TMPDIR=$prefix/tmp LANG=C.UTF-8 PATH=$prefix/bin:/system/bin LD_PRELOAD=$prefix/lib/libtermux-exec.so $prefix/bin/bash -c '$1'"
}
git archive HEAD bin install.sh uninstall.sh whisper.conf.example | termux 'cd "$HOME" && mkdir project && cd project && tar xf -'
termux 'cd "$HOME/project" && bash -s' <<'GUEST'
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive JOBS=2
apt-get update </dev/null
apt-get -o Dpkg::Options::=--force-confold -y upgrade </dev/null
# APT policy is limited to this disposable emulator. Exercise real pkg install.
cat > "$PREFIX/etc/apt/apt.conf.d/99-test-yes" <<'APT'
APT::Get::Assume-Yes "true";
Dpkg::Options { "--force-confdef"; "--force-confold"; };
APT
bash install.sh --start </dev/null
trap 'whisperctl stop' EXIT
whisperctl doctor
curl --noproxy '*' -fsS --max-time 150 -F "file=@$HOME/whisper.cpp/samples/jfk.wav" -F language=en -F model=whisper-1 http://127.0.0.1:18765/v1/audio/transcriptions | python3 -c 'import json,sys; assert "country" in json.load(sys.stdin)["text"].lower()'
bash uninstall.sh
trap - EXIT
test ! -e "$PREFIX/bin/whisperctl"
echo 'PASS: fresh x86_64 Termux install, model, inference, uninstall'
GUEST
