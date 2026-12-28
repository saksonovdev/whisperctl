#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export WHISPER_STATE=$(mktemp -d)
export WHISPER_PORT=${TEST_PORT:-28765}
ctl(){ python3 bin/whisperctl "$@"; }
trap 'ctl stop' EXIT
ctl start
ctl health
ctl restart
ctl health
ctl disable
ctl stop
ctl auto
if ctl health; then exit 1; fi
ctl logs
