#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
WHISPER_STATE=$(mktemp -d)
export WHISPER_STATE
export WHISPER_PORT=${TEST_PORT:-28765}
ctl(){ python3 bin/whisperctl "$@"; }
trap 'ctl stop' EXIT
ctl start
ctl status --check
ctl restart
ctl status --check
ctl disable
ctl stop
ctl boot
if ctl status --check; then exit 1; fi
ctl logs
