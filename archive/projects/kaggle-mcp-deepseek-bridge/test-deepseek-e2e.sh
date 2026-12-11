#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/kaggle-mcp"
JOB="$BASE/work/jobs/deepseek-codex"
KAGGLE="$BASE/.venv/bin/kaggle"
PYTHON="$BASE/.venv/bin/python"

KERNEL="tanjil360/deepseek-codex-mcp"
OUT="$BASE/work/output/deepseek-e2e-test"

echo "=============================================="
echo " DeepSeek Kaggle End-to-End Test"
echo "=============================================="

echo
echo "[1/5] Validating local worker..."

"$PYTHON" -m py_compile \
    "$BASE/server.py" \
    "$JOB/inference.py"

if grep -qE 'request\.json|request_path' "$JOB/inference.py"; then
    echo "FAIL: stale request.json dependency detected."
    exit 1
fi

if ! grep -q '^REQUEST =' "$JOB/inference.py"; then
    echo "FAIL: embedded REQUEST not found."
    exit 1
fi

echo "Local worker: OK"
echo "Embedded request: OK"


echo
echo "[2/5] Submitting one Kaggle GPU job..."

"$KAGGLE" kernels push -p "$JOB"

echo
echo "Submission accepted."


echo
echo "[3/5] Waiting for Kaggle completion..."

MAX_CHECKS=60
CHECK=0

while true; do

    STATUS_OUTPUT="$(
        "$KAGGLE" kernels status "$KERNEL" 2>&1 || true
    )"

    echo "$STATUS_OUTPUT"

    if echo "$STATUS_OUTPUT" | grep -q 'COMPLETE'; then
        echo "Kernel completed."
        break
    fi

    if echo "$STATUS_OUTPUT" | grep -qE \
        'ERROR|FAIL|CANCEL'
    then
        echo
        echo "Kernel entered a failure state."
        exit 2
    fi

    CHECK=$((CHECK + 1))

    if [ "$CHECK" -ge "$MAX_CHECKS" ]; then
        echo
        echo "Timed out waiting for kernel completion."
        echo "The Kaggle job may still be running."
        exit 3
    fi

    sleep 10
done


echo
echo "[4/5] Downloading output..."

rm -rf "$OUT"
mkdir -p "$OUT"
chmod 700 "$OUT"

"$KAGGLE" kernels output \
    "$KERNEL" \
    --path "$OUT"


echo
echo "[5/5] DeepSeek result"
echo "=============================================="

RESULT="$OUT/result.json"

if [ ! -f "$RESULT" ]; then
    echo "FAIL: result.json was not produced."

    echo
    echo "--- Available files ---"
    find "$OUT" -maxdepth 1 -type f -printf '%f\n'

    echo
    echo "--- Log tail ---"

    LOG="$(find "$OUT" -maxdepth 1 -name '*.log' | head -n 1 || true)"

    if [ -n "$LOG" ]; then
        tail -n 100 "$LOG"
    fi

    exit 4
fi

cat "$RESULT"

echo
echo
echo "=============================================="

"$PYTHON" - "$RESULT" <<'PY'
import json
import sys

path = sys.argv[1]

with open(path, "r", encoding="utf-8") as f:
    result = json.load(f)

status = result.get("status")

print("Status :", status)

if status == "success":
    print("Model  :", result.get("model"))
    print("GPUs   :", result.get("gpu_count"))
    print("Tokens :", result.get("output_tokens"))
    print("Latency:", result.get("latency_seconds"))
    print()
    print("Answer:")
    print(result.get("answer", ""))

    expected = "BURAQBEE-DEEPSEEK-OK"

    if result.get("answer", "").strip() == expected:
        print()
        print("E2E TEST: PASS")
        sys.exit(0)

    print()
    print("E2E TEST: INFERENCE WORKED, EXACT-TEXT CHECK FAILED")
    sys.exit(5)

print()
print("E2E TEST: MODEL/INFERENCE FAILED")
print("Error class:", result.get("error_class"))
print("Error:", result.get("error"))
sys.exit(6)
PY
