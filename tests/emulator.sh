#!/usr/bin/env bash
# Disposable GitHub-hosted AVD only. Never install on a developer's phone.
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true && $(adb shell getprop ro.kernel.qemu | tr -d '\r') == 1 ]]
export ANDROID_SERIAL=$(adb get-serialno)
[[ $ANDROID_SERIAL =~ ^emulator-[0-9]+$ ]]
adb install "$RUNNER_TEMP/termux.apk"
adb install "$RUNNER_TEMP/boot.apk"
adb shell am start -W -n com.termux.boot/.BootActivity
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
git archive HEAD tests/port_closed.py bin install.sh uninstall.sh whisper.conf.example | termux 'cd "$HOME" && mkdir project && cd project && tar xf -'
finish() {
 local rc=$?
 trap - EXIT
 set +e
 if ((rc != 0)); then
  echo "Android bootstrap failed (exit $rc); diagnostics before cleanup" >&2
  termux 'whisperctl status; whisperctl logs; cat /proc/loadavg; grep MemAvailable /proc/meminfo; ps -A -o pid,etime,pcpu,rss,comm | grep -E "whisper|python"'
 fi
 if termux 'cd "$HOME/project" && bash -s' <<'CLEAN'
set -eu
if [[ -x $PREFIX/bin/whisperctl ]]; then bash uninstall.sh </dev/null; fi
for f in "$PREFIX"/bin/whisper{ctl,-download,-watchdog} "$HOME/.termux/boot/90-whisperctl"; do
 test ! -e "$f"
done
python3 tests/port_closed.py
CLEAN
 then echo 'Cleanup confirmed: uninstall; TCP connection refused'
 else echo 'FAIL: cleanup not confirmed' >&2; if ((rc==0)); then rc=1; fi; fi
 if ((rc==0)); then echo "PASS: install, transcription, reboot, autostart, uninstall"; fi
 exit "$rc"
}
trap finish EXIT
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
# Keep the release defaults unchanged outside this disposable guest.
export WHISPER_THREADS=2
base=http://127.0.0.1:18765
bash install.sh --start --boot </dev/null
whisperctl doctor
sed -i 's/^WHISPER_THREADS=.*/WHISPER_THREADS=2/' "$HOME/.config/whisperctl/whisper.conf"
test -x "$HOME/.termux/boot/90-whisperctl"
printf 'Guest CPUs: '; nproc
response=$(mktemp)
code=$(curl --noproxy '*' -sS --connect-timeout 5 --max-time 600 -o "$response" -w '%{http_code}' \
 -F "file=@$HOME/whisper.cpp/samples/jfk.wav" -F language=en -F model=whisper-1 \
 "$base/v1/audio/transcriptions") || { rc=$?; echo "Transcription transport failed: curl $rc" >&2; exit "$rc"; }
[[ $code == 200 ]] || { echo "Transcription HTTP $code" >&2; exit 1; }
python3 - "$response" <<'PYTEST'
import json, sys
from pathlib import Path
body = Path(sys.argv[1]).read_bytes()
if not body.strip():
    sys.exit('Empty transcription response')
try:
    data = json.loads(body)
except (ValueError, UnicodeError):
    sys.exit('Invalid transcription JSON')
text = data.get('text') if isinstance(data, dict) else None
if not isinstance(text, str) or 'country' not in text.lower():
    sys.exit('Test recording was not recognized')
print('Verified: fresh x86_64 Termux install, model and WAV inference')
PYTEST
whisperctl health
GUEST

# Only a disposable, explicitly selected GitHub AVD may cross this boundary.
[[ $GITHUB_ACTIONS == true && $ANDROID_SERIAL =~ ^emulator-[0-9]+$ && $(adb shell getprop ro.kernel.qemu | tr -d '\r') == 1 ]]
boot_count() { adb shell settings get global boot_count | tr -d '\r'; }
before=$(boot_count)
[[ $before =~ ^[0-9]+$ ]]
adb -s "$ANDROID_SERIAL" reboot
timeout 180 adb wait-for-device
for n in {1..100}; do
 if [[ $(adb shell getprop sys.boot_completed | tr -d '\r') == 1 ]]; then
  after=$(boot_count)
  if [[ $after =~ ^[0-9]+$ ]] && ((after > before)); then break; fi
 fi
 sleep 2
done
[[ ${after:-} =~ ^[0-9]+$ ]] && ((after > before)) || exit 1
adb shell wm dismiss-keyguard
# No manual start, no synthetic broadcast and no manual hook invocation.
for n in {1..60}; do
 if termux 'whisperctl health'; then break; fi
 sleep 3
done
termux 'whisperctl doctor && whisperctl health'
echo "Verified: Termux:Boot restored managed service ($before -> $after)"
