#!/usr/bin/env bash
set -eu
exec python3 -B "$(dirname "$0")/scripts/scan-release.py" "$@"
