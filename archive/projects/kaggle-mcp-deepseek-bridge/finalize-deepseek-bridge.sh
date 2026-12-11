#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/kaggle-mcp"
SERVER="$BASE/server.py"
JOB="$BASE/work/jobs/deepseek-codex"
PYTHON="$BASE/.venv/bin/python"
STAMP="$(date +%Y%m%d-%H%M%S)"

echo "=============================================="
echo " Finalizing DeepSeek Kaggle MCP Bridge"
echo "=============================================="

echo "[1/5] Backing up..."
cp "$SERVER" "$SERVER.finalize-backup-$STAMP"

echo "[2/5] Verifying known-good worker..."
"$PYTHON" -m py_compile \
    "$SERVER" \
    "$JOB/inference.py"

grep -q '^REQUEST =' "$JOB/inference.py" || {
    echo "ERROR: embedded REQUEST missing"
    exit 1
}

if grep -qE 'request\.json|request_path' "$JOB/inference.py"; then
    echo "ERROR: obsolete request.json dependency detected"
    exit 1
fi

echo "[3/5] Verifying MCP fixes..."

# Correct kernel slug must exist.
grep -q 'tanjil360/deepseek-codex-mcp' "$SERVER" || {
    echo "ERROR: correct DeepSeek kernel slug missing"
    exit 1
}

# Modern Kaggle CLI output option must exist.
grep -q -- '"--path"' "$SERVER" || {
    echo "ERROR: Kaggle --path output fix missing"
    exit 1
}

echo "[4/5] Creating operational test tool..."

cat > "$BASE/deepseek-bridge-test.sh" <<'TEST'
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
TEST

chmod 700 "$BASE/deepseek-bridge-test.sh"

echo "[5/5] Final MCP validation..."

"$PYTHON" -m py_compile "$SERVER"
"$PYTHON" "$BASE/test_client.py"

echo
echo "=============================================="
echo " BRIDGE READY"
echo "=============================================="
echo
echo "Architecture:"
echo " Codex"
echo "   -> MCP 2.x"
echo "   -> Kaggle CLI/OAuth"
echo "   -> private Kaggle kernel"
echo "   -> DeepSeek-R1-Distill-Qwen-7B"
echo "   -> 2 x Tesla T4"
echo "   -> result.json"
echo "   -> MCP"
echo "   -> Codex"
echo
echo "Health check:"
echo " ~/kaggle-mcp/deepseek-bridge-test.sh"
echo
echo "No Kaggle GPU job was submitted."
