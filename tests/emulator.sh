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
# Keep the release defaults unchanged outside this disposable guest.
export WHISPER_THREADS=2
base=http://127.0.0.1:18765
finish() {
 local rc=$?
 trap - EXIT
 set +e
 if ((rc != 0)); then
  echo "Android bootstrap failed (exit $rc); diagnostics before cleanup" >&2
  whisperctl status
  whisperctl logs
  curl --noproxy '*' -sS --max-time 4 "$base/health"
  echo
  cat /proc/loadavg
  grep -E 'MemAvailable|MemTotal' /proc/meminfo
  ps -A -o pid,etime,pcpu,rss,comm | grep -E 'whisper|python'
 fi
 if [[ -x $PREFIX/bin/whisperctl ]]; then
  if bash uninstall.sh </dev/null && [[ ! -e $PREFIX/bin/whisperctl && ! -e $PREFIX/bin/whisper-download && ! -e $PREFIX/bin/whisper-watchdog ]] && ! curl --noproxy '*' -s --max-time 4 -o /dev/null "$base/health"; then
   echo 'PASS: uninstall'
  else
   echo 'FAIL: uninstall' >&2
   if ((rc == 0)); then rc=1; fi
  fi
 elif ((rc == 0)); then
  rc=1
 fi
 exit "$rc"
}
trap finish EXIT
bash install.sh --start </dev/null
whisperctl doctor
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
print('PASS: fresh x86_64 Termux install, model and WAV inference')
PYTEST
whisperctl health
GUEST
