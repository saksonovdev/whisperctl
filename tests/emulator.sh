#!/usr/bin/env bash
# Disposable GitHub-hosted AVD only. Never install on a developer's phone.
# Expand $HOME inside Termux, not on the host.
# shellcheck disable=SC2016
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted && $(adb shell getprop ro.kernel.qemu | tr -d '\r') == 1 ]]
if [[ ${VERIFY_RELEASE:-false} == true ]]; then
 [[ $GITHUB_EVENT_NAME == workflow_dispatch && $GITHUB_REF_TYPE == tag && $GITHUB_REF_NAME =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]
fi
ANDROID_SERIAL=$(adb get-serialno)
export ANDROID_SERIAL
[[ $ANDROID_SERIAL =~ ^emulator-[0-9]+$ ]]
adb install "$RUNNER_TEMP/termux.apk"
adb install "$RUNNER_TEMP/boot.apk"
adb shell am start -W -n com.termux.boot/.BootActivity
adb shell am start -W -n com.termux/.app.TermuxActivity
prefix=/data/data/com.termux/files/usr
home=/data/data/com.termux/files/home
for _ in {1..60}; do
 if adb shell run-as com.termux test -x "$prefix/bin/bash"; then break; fi
 sleep 2
done
adb shell run-as com.termux test -x "$prefix/bin/bash"
# Run commands as the debug app's uid, not as root. No GitHub token enters the guest.
termux() {
 adb shell -T "run-as com.termux /system/bin/env HOME=$home PREFIX=$prefix TMPDIR=$prefix/tmp LANG=C.UTF-8 PATH=$prefix/bin:/system/bin LD_PRELOAD=$prefix/lib/libtermux-exec.so $prefix/bin/bash -c '$1'"
}
# Include both helpers so uninstall.sh can recognize the source checkout.
git archive HEAD tests/port_closed.py scripts/package.py scripts/widget.py bin install.sh uninstall.sh whisper.conf.example | termux 'cd "$HOME" && mkdir project && cd project && tar xf -'
git archive v0.1.0 bin install.sh whisper.conf.example | termux 'cd "$HOME" && mkdir legacy && cd legacy && tar xf -'
git archive v0.2.0 bin install.sh whisper.conf.example | termux 'cd "$HOME" && mkdir legacy2 && cd legacy2 && tar xf -'
finish() {
 local rc=$?
 trap - EXIT
 set +e
 if ((rc != 0)); then
  echo "Android bootstrap failed (exit $rc); diagnostics before cleanup" >&2
  termux 'if command -v whisperctl >/dev/null; then whisperctl status; whisperctl logs; fi; grep MemAvailable /proc/meminfo; ps -A -o pid,etime,pcpu,rss,comm | grep -E "whisper|python"'
 fi
 if termux 'cd "$HOME/project" && bash -s' <<'CLEAN'
set -eu
test -x "$PREFIX/bin/whisperctl"
bash uninstall.sh </dev/null
for f in "$PREFIX"/bin/whisper{ctl,-download,-watchdog,-update} "$HOME/.termux/boot/90-whisperctl"; do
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
# Virtual AMD CPUs can make clang infer a 32-bit athlon-xp from -march=native.
# Limit the workaround to this guest, enabling only advertised x86 extensions.
export CMAKE_TOOLCHAIN_FILE="$HOME/avd-cpu.cmake"
echo 'set(GGML_NATIVE OFF CACHE BOOL "AVD CPU")' > "$CMAKE_TOOLCHAIN_FILE"
for ext in SSE42 AVX AVX2 BMI2 FMA F16C; do
 flag=${ext,,}; if [[ $flag == sse42 ]]; then flag=sse4_2; fi
 value=OFF
 if grep -qw "$flag" /proc/cpuinfo; then value=ON; fi
 echo "set(GGML_$ext $value CACHE BOOL \"AVD CPU\")" >> "$CMAKE_TOOLCHAIN_FILE"
done
bash install.sh --start --boot </dev/null
whisperctl test | grep -iw country >/dev/null
echo 'Verified: fresh x86_64 Termux install, model and whisperctl test (bundled WAV)'
widget=$HOME/.shortcuts/whisperctl
test ! -e "$widget"
python3 scripts/widget.py install
"$widget/status" </dev/null | grep -E '^healthy +True$' >/dev/null
"$widget/stop" </dev/null
if whisperctl health; then exit 1; fi
"$widget/start" </dev/null
"$widget/restart" </dev/null
whisperctl doctor
bash uninstall.sh
for action in start stop restart status; do test ! -e "$widget/$action"; done
echo 'Verified: Termux:Widget scripts against the managed server, including removal'
# Use the freshly compiled engine and verified weights, never an old network installer.
bash "$HOME/legacy/install.sh" --no-build --no-download --no-packages --boot
whisperctl enable
whisperctl health
cp "$HOME/.config/whisperctl/whisper.conf" "$HOME/config.before"
bash install.sh --upgrade
whisperctl doctor
whisperctl rollback
whisperctl health
test ! -e "$PREFIX/bin/whisper-update"
bash install.sh --upgrade
cmp "$HOME/config.before" "$HOME/.config/whisperctl/whisper.conf"
whisperctl version --json
whisperctl status --json | python3 -c 'import json,sys; s=json.load(sys.stdin); sys.exit(not (s["enabled"] and s["healthy"] and s["watchdog"]))'
echo 'Verified: running v0.1.0 migration and rollback'
bash uninstall.sh
bash "$HOME/legacy2/install.sh" --no-build --no-download --no-packages --boot
whisperctl enable
whisperctl health
bash install.sh --upgrade
whisperctl doctor
whisperctl rollback
whisperctl health
test ! -e "$PREFIX/bin/whisper-update"
bash install.sh --upgrade
cmp "$HOME/config.before" "$HOME/.config/whisperctl/whisper.conf"
echo 'Verified: running v0.2.0 migration and rollback'
whisperctl doctor
sed -i 's/^WHISPER_THREADS=.*/WHISPER_THREADS=2/' "$HOME/.config/whisperctl/whisper.conf"
test -x "$HOME/.termux/boot/90-whisperctl"
printf 'Guest CPUs: '; nproc
whisperctl test "$HOME/whisper.cpp/samples/jfk.wav" --timeout 600 | grep -iw country >/dev/null
echo 'Verified: explicit WAV path after migration'
whisperctl health
GUEST

# Only a disposable, explicitly selected GitHub AVD may cross this boundary.
[[ $GITHUB_ACTIONS == true && ${RUNNER_ENVIRONMENT:-} == github-hosted && $ANDROID_SERIAL =~ ^emulator-[0-9]+$ && $(adb shell getprop ro.kernel.qemu | tr -d '\r') == 1 ]]
boot_count() { adb shell settings get global boot_count | tr -d '\r'; }
before=$(boot_count)
[[ $before =~ ^[0-9]+$ ]]
adb -s "$ANDROID_SERIAL" reboot
timeout 180 adb wait-for-device
for _ in {1..100}; do
 if [[ $(adb shell getprop sys.boot_completed | tr -d '\r') == 1 ]]; then
  after=$(boot_count)
  if [[ $after =~ ^[0-9]+$ ]] && ((after > before)); then break; fi
 fi
 sleep 2
done
[[ ${after:-} =~ ^[0-9]+$ ]] && ((after > before)) || exit 1
adb shell wm dismiss-keyguard
# No manual start, no synthetic broadcast and no manual hook invocation.
for _ in {1..60}; do
 if termux 'whisperctl health'; then break; fi
 sleep 3
done
termux 'whisperctl doctor && whisperctl health'
echo "Verified: Termux:Boot restored managed service ($before -> $after)"

# Opt-in only: normal PR and push checks must work before the tag exists.
if [[ ${VERIFY_RELEASE:-false} == true ]]; then
 version=$(termux 'whisperctl version --json' | python3 -c 'import json,sys; print(json.load(sys.stdin)["version"])')
 [[ $version == "$GITHUB_REF_NAME" ]]
 git archive v0.2.2 bin install.sh whisper.conf.example | termux 'cd "$HOME" && mkdir previous && cd previous && tar xf -'
 termux 'cd "$HOME/project" && bash -s' <<'RELEASE'
set -euo pipefail
version() { whisperctl version --json | python3 -c 'import json,sys; print(json.load(sys.stdin)["version"])'; }
target=$(version)
bash uninstall.sh </dev/null
bash "$HOME/previous/install.sh" --no-packages --no-build --no-download --boot </dev/null
whisperctl enable
[[ $(version) == v0.2.2 ]]
before=$(whisperctl status --json)
cp "$PREFIX/bin/whisperctl" "$HOME/previous-cli"
cp "$HOME/.config/whisperctl/whisper.conf" "$HOME/previous-config"
cp "$HOME/.termux/boot/90-whisperctl" "$HOME/previous-hook"
whisperctl update --check --version "$target" --json
whisperctl update --dry-run --version "$target"
[[ $(whisperctl status --json) == "$before" ]]
whisperctl update --version "$target"
[[ $(version) == "$target" ]]
whisperctl doctor
whisperctl test | grep -iw country >/dev/null
whisperctl rollback
[[ $(whisperctl status --json) == "$before" ]]
cmp "$HOME/previous-cli" "$PREFIX/bin/whisperctl"
cmp "$HOME/previous-config" "$HOME/.config/whisperctl/whisper.conf"
cmp "$HOME/previous-hook" "$HOME/.termux/boot/90-whisperctl"
whisperctl doctor
echo "Verified: published v0.2.2 -> $target, bundled WAV and rollback to v0.2.2"
RELEASE
fi
