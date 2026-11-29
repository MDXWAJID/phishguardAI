#!/usr/bin/env bash
set -euo pipefail

BASE="${1:-http://127.0.0.1:8000}"
COOKIE="$(mktemp)"

cleanup() {
  rm -f "$COOKIE"
}
trap cleanup EXIT

echo "Login as analyst..."
curl -s -c "$COOKIE" -o /dev/null \
  -d "username=analyst&password=AnalystPass123!" \
  "$BASE/login"

PID="$(pgrep -f 'uvicorn app.main:app' | head -n1 || true)"

if [[ -z "$PID" ]]; then
  echo "uvicorn pid not found"
  exit 1
fi

echo "server pid: $PID"

if [[ "$(uname)" == "Linux" ]]; then
  before=$(awk '/VmRSS/{print $2}' "/proc/$PID/status")
else
  before=$(ps -o rss= -p "$PID" | tr -d ' ')
fi

echo "RSS before: ${before} kB"

for i in $(seq 1 20); do
  curl -s -b "$COOKIE" \
    -H 'Content-Type: application/json' \
    -d '{"content":"http://secure-login-account.xyz/verify?user=bank&password=update","content_type":"url"}' \
    "$BASE/predict" > /dev/null
done

if [[ "$(uname)" == "Linux" ]]; then
  after=$(awk '/VmRSS/{print $2}' "/proc/$PID/status")
else
  after=$(ps -o rss= -p "$PID" | tr -d ' ')
fi

echo "RSS after: ${after} kB"
echo "RSS delta: $((after - before)) kB"