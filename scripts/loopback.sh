#!/usr/bin/env bash
# IPC loopback smoke test for the bot <-> strategist wire protocol.
#
# Launches the Java stub bot (TCP server) and the Python strategist (client),
# then verifies that the bot's stdout shows a Handshake + a DecisionBundle
# containing the iteration-zero `KeepCurrentPlan` action.
#
# Exit code: 0 on PASS, 1 on FAIL.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PORT="${LOOPBACK_PORT:-11171}"
LOG_DIR="$(mktemp -d -t llm-sc-loopback-XXXXXX)"
trap 'rm -rf "$LOG_DIR"' EXIT

say() { printf "\033[1;36m%s\033[0m\n" "$*"; }
fail() { printf "\033[1;31mFAIL:\033[0m %s\n" "$*" >&2; }

say ">> Building bot (plain javac)..."
( cd bot && ./build.sh >/dev/null )

PY="python3"
if [[ -x ".venv/bin/python" ]]; then
    PY=".venv/bin/python"
fi
if ! "$PY" -c 'import strategist' 2>/dev/null; then
    fail "strategist package not importable with $PY. Run: $PY -m pip install -e ./strategist[dev]"
    exit 1
fi

say ">> Starting stub bot on 127.0.0.1:$PORT..."
( cd bot && ./run.sh --port "$PORT" ) >"$LOG_DIR/bot.out" 2>"$LOG_DIR/bot.err" &
BOT_PID=$!

cleanup_bot() {
    if kill -0 "$BOT_PID" 2>/dev/null; then
        kill "$BOT_PID" 2>/dev/null || true
        wait "$BOT_PID" 2>/dev/null || true
    fi
}
trap 'cleanup_bot; rm -rf "$LOG_DIR"' EXIT

# Wait up to 5s for the bot to log that it's listening.
# (We can't TCP-probe — the bot only accept()s one connection, so the probe
#  would consume it and the real strategist would get connection-refused.)
ready=0
for _ in $(seq 1 50); do
    if grep -q 'listening on' "$LOG_DIR/bot.err" 2>/dev/null; then
        ready=1
        break
    fi
    if ! kill -0 "$BOT_PID" 2>/dev/null; then
        break
    fi
    sleep 0.1
done
if [[ "$ready" -ne 1 ]]; then
    fail "bot did not start listening on port $PORT within 5s"
    echo "--- bot.err ---" >&2
    cat "$LOG_DIR/bot.err" >&2 || true
    exit 1
fi

say ">> Running strategist (--one-shot)..."
if ! "$PY" -m strategist --port "$PORT" --one-shot --log-level WARNING \
        >"$LOG_DIR/strategist.out" 2>"$LOG_DIR/strategist.err"; then
    fail "strategist exited non-zero"
    echo "--- strategist.err ---" >&2
    cat "$LOG_DIR/strategist.err" >&2
    exit 1
fi

wait "$BOT_PID"
BOT_EXIT=$?
if [[ "$BOT_EXIT" -ne 0 ]]; then
    fail "bot exited with code $BOT_EXIT"
    echo "--- bot.err ---" >&2
    cat "$LOG_DIR/bot.err" >&2
    exit 1
fi

say ">> Bot stdout:"
cat "$LOG_DIR/bot.out"

assert_contains() {
    if ! grep -q -- "$1" "$LOG_DIR/bot.out"; then
        fail "bot output missing pattern: $1"
        exit 1
    fi
}
assert_contains 'RECV_HANDSHAKE'
assert_contains '"strategist":"scripted-v0.1"'
assert_contains 'RECV_BUNDLE'
assert_contains '"type":"DecisionBundle"'
assert_contains '"action":"KeepCurrentPlan"'

printf "\n\033[1;32mPASS:\033[0m Handshake + Observation/DecisionBundle round-trip succeeded.\n"
