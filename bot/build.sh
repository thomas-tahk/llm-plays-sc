#!/usr/bin/env bash
# Iteration-zero build: plain javac, no Gradle/Maven yet.
# Gradle + JBWAPI are introduced in the Phase 0 spike.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build/classes
find src/main/java -name '*.java' -print0 | xargs -0 javac -d build/classes
