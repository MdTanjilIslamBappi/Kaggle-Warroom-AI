#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/kaggle-mcp"
KAGGLE="$BASE/.venv/bin/kaggle"
KERNEL="tanjil360/deepseek-codex-mcp"
OUT="$BASE/work/output/deepseek-health"

echo "=============================================="
echo " DeepSeek Bridge Health"
echo "=============================================="

echo
echo "[Kaggle authentication]"
if "$KAGGLE" kernels list --mine >/dev/null 2>&1; then
    echo "PASS"
else
    echo "FAIL"
    exit 1
fi

echo
echo "[Kernel]"
echo "$KERNEL"

echo
echo "[Current status]"
"$KAGGLE" kernels status "$KERNEL"

echo
echo "[Latest result]"

rm -rf "$OUT"
mkdir -p "$OUT"
chmod 700 "$OUT"

"$KAGGLE" kernels output \
    "$KERNEL" \
    --path "$OUT" >/dev/null

python3 - "$OUT/result.json" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    r = json.load(f)

print("status :", r.get("status"))
print("backend:", r.get("backend"))
print("model  :", r.get("model"))
print("GPUs   :", r.get("gpu_count"))
print("latency:", r.get("latency_seconds"))

if r.get("status") == "success":
    print()
    print("Latest answer:")
    print(r.get("answer", ""))
else:
    print()
    print("ERROR:", r.get("error"))
    sys.exit(2)
PY
