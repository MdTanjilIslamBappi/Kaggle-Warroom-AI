#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/kaggle-mcp"
VENV="$BASE/.venv"
SERVER="$BASE/server.py"
WORK="$BASE/work"
JOBS="$WORK/jobs"
OUTPUT="$WORK/output"
TEMPLATE="$BASE/deepseek-job"

KAGGLE_USER="tanjil360"
KERNEL_SLUG="deepseek-codex"
KERNEL_REF="${KAGGLE_USER}/${KERNEL_SLUG}"

mkdir -p "$JOBS" "$OUTPUT" "$TEMPLATE"
chmod 700 "$WORK" "$JOBS" "$OUTPUT" "$TEMPLATE"

if [[ ! -x "$VENV/bin/python" ]]; then
    echo "ERROR: existing kaggle-mcp venv not found: $VENV"
    exit 1
fi

if [[ ! -x "$VENV/bin/kaggle" ]]; then
    echo "ERROR: Kaggle CLI not found in existing venv."
    exit 1
fi

echo "[1/5] Creating DeepSeek Kaggle inference worker..."

cat > "$TEMPLATE/inference.py" <<'PY'
import json
import os
import time
import traceback

RESULT = "/kaggle/working/result.json"
REQUEST = "/kaggle/working/request.json"

def write_result(data):
    with open(RESULT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM

    # Kaggle model attachment is discovered below.
    # Prefer attached Kaggle model directory over network downloads.
    candidates = []

    for root, dirs, files in os.walk("/kaggle/input"):
        if "config.json" in files:
            candidates.append(root)

    if not candidates:
        raise RuntimeError(
            "DeepSeek model was not found under /kaggle/input. "
            "Attach DeepSeek-R1-Distill-Qwen-7B to the kernel."
        )

    # Prefer DeepSeek/Qwen-looking path.
    candidates.sort(
        key=lambda p: (
            "deepseek" not in p.lower(),
            "qwen" not in p.lower(),
            len(p)
        )
    )
    model_path = candidates[0]

    request_path = os.path.join(os.path.dirname(__file__), "request.json")
    with open(request_path, "r", encoding="utf-8") as f:
        request = json.load(f)

    prompt = str(request["prompt"])
    max_tokens = int(request.get("max_tokens", 1024))
    max_tokens = max(32, min(max_tokens, 4096))

    temperature = float(request.get("temperature", 0.6))
    temperature = max(0.1, min(temperature, 1.5))

    started = time.time()

    tokenizer = AutoTokenizer.from_pretrained(
        model_path,
        trust_remote_code=True,
        local_files_only=True,
    )

    model = AutoModelForCausalLM.from_pretrained(
        model_path,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True,
        local_files_only=True,
        low_cpu_mem_usage=True,
    )

    messages = [{"role": "user", "content": prompt}]

    if hasattr(tokenizer, "apply_chat_template"):
        text = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
    else:
        text = prompt

    inputs = tokenizer(text, return_tensors="pt")

    device = next(model.parameters()).device
    inputs = {k: v.to(device) for k, v in inputs.items()}

    input_tokens = int(inputs["input_ids"].shape[-1])

    with torch.inference_mode():
        generated = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            do_sample=True,
            temperature=temperature,
            top_p=0.95,
            pad_token_id=tokenizer.eos_token_id,
        )

    new_tokens = generated[0][input_tokens:]

    answer = tokenizer.decode(
        new_tokens,
        skip_special_tokens=True,
    ).strip()

    elapsed = time.time() - started

    gpus = []
    if torch.cuda.is_available():
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            gpus.append({
                "index": i,
                "name": props.name,
                "memory_gib": round(
                    props.total_memory / 1024**3, 2
                ),
            })

    write_result({
        "status": "success",
        "backend": "kaggle",
        "model": "DeepSeek-R1-Distill-Qwen-7B",
        "model_path": model_path,
        "answer": answer,
        "input_tokens": input_tokens,
        "output_tokens": int(len(new_tokens)),
        "latency_seconds": round(elapsed, 3),
        "temperature": temperature,
        "gpu_count": len(gpus),
        "gpus": gpus,
    })

except torch.cuda.OutOfMemoryError as exc:
    write_result({
        "status": "error",
        "error_class": "out_of_memory",
        "error": str(exc),
    })

except Exception as exc:
    write_result({
        "status": "error",
        "error_class": "unknown",
        "error": str(exc),
        "traceback": traceback.format_exc()[-8000:],
    })
PY

echo "[2/5] Creating kernel metadata template..."

cat > "$TEMPLATE/kernel-metadata.json" <<EOF
{
  "id": "${KERNEL_REF}",
  "title": "DeepSeek Codex MCP",
  "code_file": "inference.py",
  "language": "python",
  "kernel_type": "script",
  "is_private": "true",
  "enable_gpu": "true",
  "enable_tpu": "false",
  "enable_internet": "false",
  "dataset_sources": [],
  "competition_sources": [],
  "kernel_sources": [],
  "model_sources": ["deepseek-ai/deepseek-r1/transformers/deepseek-r1-distill-qwen-7b"]
}
EOF

echo "[3/5] Creating MCP server..."

cp "$SERVER" "$SERVER.pre-deepseek" 2>/dev/null || true

cat > "$SERVER" <<'PY'
import json
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path

from mcp.server.fastmcp import FastMCP

HOME = Path.home()
BASE = HOME / "kaggle-mcp"
KAGGLE = BASE / ".venv/bin/kaggle"
WORK = BASE / "work"
JOBS = WORK / "jobs"
OUTPUT = WORK / "output"
TEMPLATE = BASE / "deepseek-job"

OWNER = "tanjil360"
KERNEL = f"{OWNER}/deepseek-codex"

mcp = FastMCP("kaggle-deepseek")

SAFE_ID = re.compile(r"^[a-zA-Z0-9_-]{1,80}$")


def run(args, timeout=120):
    p = subprocess.run(
        [str(x) for x in args],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    return {
        "returncode": p.returncode,
        "stdout": p.stdout[-12000:],
        "stderr": p.stderr[-12000:],
    }


@mcp.tool()
def kaggle_deepseek_submit(
    prompt: str,
    max_tokens: int = 1024,
    temperature: float = 0.6,
) -> str:
    """
    Submit a prompt to DeepSeek-R1-Distill-Qwen-7B on Kaggle GPU.

    Use only for non-sensitive/public/synthetic work.
    Do not send credentials, live private findings, tokens, secrets,
    or confidential target data.
    """

    if not prompt or not prompt.strip():
        return json.dumps({"status": "error", "error": "empty prompt"})

    if len(prompt) > 50000:
        return json.dumps({
            "status": "error",
            "error": "prompt exceeds 50,000 character safety limit",
        })

    max_tokens = max(32, min(int(max_tokens), 4096))
    temperature = max(0.1, min(float(temperature), 1.5))

    job_id = uuid.uuid4().hex[:12]
    job = JOBS / f"deepseek-{job_id}"

    job.mkdir(parents=True, mode=0o700)

    shutil.copy2(TEMPLATE / "inference.py", job / "inference.py")

    request_dir = job / "request"
    request_dir.mkdir(mode=0o700)

    with open(request_dir / "request.json", "w", encoding="utf-8") as f:
        json.dump({
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }, f, ensure_ascii=False)

    metadata = {
        "id": KERNEL,
        "title": "DeepSeek Codex MCP",
        "code_file": "inference.py",
        "language": "python",
        "kernel_type": "script",
        "is_private": "true",
        "enable_gpu": "true",
        "enable_tpu": "false",
        "enable_internet": "false",
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": ["deepseek-ai/deepseek-r1/transformers/deepseek-r1-distill-qwen-7b"]
    }

    with open(job / "kernel-metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    # Kaggle kernels cannot directly attach arbitrary local files as /kaggle/input.
    # Place request beside worker as fallback.
    shutil.copy2(
        request_dir / "request.json",
        job / "request.json",
    )

    result = run(
        [KAGGLE, "kernels", "push", "-p", job],
        timeout=120,
    )

    return json.dumps({
        "status": "submitted" if result["returncode"] == 0 else "error",
        "job_id": job_id,
        "kernel": KERNEL,
        "kaggle": result,
    })


@mcp.tool()
def kaggle_deepseek_status() -> str:
    """Return current DeepSeek Kaggle kernel status."""

    result = run(
        [KAGGLE, "kernels", "status", KERNEL],
        timeout=60,
    )

    return json.dumps({
        "kernel": KERNEL,
        "kaggle": result,
    })


@mcp.tool()
def kaggle_deepseek_result() -> str:
    """Download and return the latest DeepSeek Kaggle result."""

    target = OUTPUT / "deepseek-codex"

    if target.exists():
        shutil.rmtree(target)

    target.mkdir(parents=True, mode=0o700)

    result = run(
        [
            KAGGLE,
            "kernels",
            "output",
            KERNEL,
            "-p",
            target,
            "-o",
        ],
        timeout=120,
    )

    result_file = target / "result.json"

    if not result_file.exists():
        return json.dumps({
            "status": "not_ready",
            "kaggle": result,
        })

    if result_file.is_symlink():
        return json.dumps({
            "status": "error",
            "error": "refusing symlink result",
        })

    if result_file.stat().st_size > 2 * 1024 * 1024:
        return json.dumps({
            "status": "error",
            "error": "result exceeds 2 MiB",
        })

    return result_file.read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run(transport="stdio")
PY

echo "[4/5] Checking Python syntax..."

"$VENV/bin/python" -m py_compile "$SERVER"
"$VENV/bin/python" -m py_compile "$TEMPLATE/inference.py"

echo "[5/5] Registering MCP with Codex..."

if command -v codex >/dev/null 2>&1; then
    codex mcp remove kaggle-bridge >/dev/null 2>&1 || true
    codex mcp remove kaggle-deepseek >/dev/null 2>&1 || true

    codex mcp add kaggle-deepseek -- \
        "$VENV/bin/python" \
        "$SERVER"
else
    "$HOME/.local/bin/codex" mcp remove kaggle-bridge >/dev/null 2>&1 || true
    "$HOME/.local/bin/codex" mcp remove kaggle-deepseek >/dev/null 2>&1 || true

    "$HOME/.local/bin/codex" mcp add kaggle-deepseek -- \
        "$VENV/bin/python" \
        "$SERVER"
fi

echo
echo "===================================================="
echo " DeepSeek Kaggle MCP bridge installed"
echo "===================================================="
echo
echo "MCP server : $SERVER"
echo "Kernel     : $KERNEL"
echo "Template   : $TEMPLATE"
echo
echo "IMPORTANT:"
echo "The DeepSeek Kaggle model must still be attached to"
echo "the kernel metadata before the first inference."
echo
echo "Existing server backup:"
echo "$SERVER.pre-deepseek"
echo
