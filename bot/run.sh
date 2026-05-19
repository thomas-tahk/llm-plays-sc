#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -d build/classes ]]; then
    ./build.sh >&2
fi
exec java -cp build/classes sc.StubBot "$@"
