#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/kaggle-mcp"
JOB="$BASE/work/jobs/deepseek-codex"
SERVER="$BASE/server.py"
PYTHON="$BASE/.venv/bin/python"
STAMP="$(date +%Y%m%d-%H%M%S)"

echo "=============================================="
echo " BuraqBee DeepSeek/Kaggle MCP Repair"
echo "=============================================="

echo "[1/7] Creating backups..."

cp "$SERVER" "$SERVER.backup-$STAMP"

[ -f "$JOB/inference.py" ] && \
    cp "$JOB/inference.py" "$JOB/inference.py.backup-$STAMP"

[ -f "$JOB/inference.template.py" ] && \
    cp "$JOB/inference.template.py" \
       "$JOB/inference.template.py.backup-$STAMP"

mkdir -p "$JOB"
chmod 700 "$JOB"


echo "[2/7] Repairing metadata..."

cat > "$JOB/kernel-metadata.json" <<'JSON'
{
  "id": "tanjil360/deepseek-codex-mcp",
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
  "model_sources": [
    "deepseek-ai/deepseek-r1/transformers/deepseek-r1-distill-qwen-7b/2"
  ]
}
JSON


echo "[3/7] Creating clean worker template..."

cat > "$JOB/inference.template.py" <<'PY'
import json
import os
import time
import traceback

RESULT = "/kaggle/working/result.json"

# Replaced locally by the MCP server before submission.
REQUEST = __BURAQBEE_REQUEST__


def write_result(data):
    with open(RESULT, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2,
        )


try:
    import torch
    from transformers import (
        AutoTokenizer,
        AutoModelForCausalLM,
    )

    candidates = []

    for root, dirs, files in os.walk("/kaggle/input"):
        if "config.json" in files:
            candidates.append(root)

    if not candidates:
        raise RuntimeError(
            "No attached Transformers model "
            "was found under /kaggle/input."
        )

    candidates.sort(
        key=lambda path: (
            "deepseek" not in path.lower(),
            "qwen" not in path.lower(),
            len(path),
        )
    )

    model_path = candidates[0]

    prompt = str(REQUEST["prompt"])

    max_tokens = int(
        REQUEST.get("max_tokens", 1024)
    )
    max_tokens = max(
        32,
        min(max_tokens, 4096),
    )

    temperature = float(
        REQUEST.get("temperature", 0.6)
    )
    temperature = max(
        0.5,
        min(temperature, 0.7),
    )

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

    messages = [
        {
            "role": "user",
            "content": prompt,
        }
    ]

    if hasattr(tokenizer, "apply_chat_template"):
        text = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
    else:
        text = prompt

    inputs = tokenizer(
        text,
        return_tensors="pt",
    )

    # Accelerate/device_map hooks handle model dispatch.
    # Input goes to the device of the first model parameter.
    input_device = next(
        model.parameters()
    ).device

    inputs = {
        key: value.to(input_device)
        for key, value in inputs.items()
    }

    input_tokens = int(
        inputs["input_ids"].shape[-1]
    )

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
        for index in range(
            torch.cuda.device_count()
        ):
            props = (
                torch.cuda.get_device_properties(
                    index
                )
            )

            gpus.append(
                {
                    "index": index,
                    "name": (
                        torch.cuda.get_device_name(
                            index
                        )
                    ),
                    "memory_gib": round(
                        props.total_memory
                        / (1024 ** 3),
                        2,
                    ),
                }
            )

    write_result(
        {
            "status": "success",
            "backend": "kaggle",
            "model": (
                "DeepSeek-R1-Distill-Qwen-7B"
            ),
            "model_path": model_path,
            "answer": answer,
            "input_tokens": input_tokens,
            "output_tokens": int(
                len(new_tokens)
            ),
            "latency_seconds": round(
                elapsed,
                3,
            ),
            "temperature": temperature,
            "gpu_count": len(gpus),
            "gpus": gpus,
        }
    )

except Exception as exc:
    write_result(
        {
            "status": "error",
            "error_class": (
                type(exc).__name__
            ),
            "error": str(exc),
            "traceback": (
                traceback.format_exc()[-8000:]
            ),
        }
    )
PY


echo "[4/7] Repairing MCP server..."

"$PYTHON" - <<'PY'
from pathlib import Path

server = Path(
    "/home/buraqbee/kaggle-mcp/server.py"
)

text = server.read_text(encoding="utf-8")

# Correct canonical kernel slug.
text = text.replace(
    'DEEPSEEK_KERNEL = "tanjil360/deepseek-codex"',
    'DEEPSEEK_KERNEL = "tanjil360/deepseek-codex-mcp"',
)

# Repair old Kaggle CLI output option.
text = text.replace(
    '"-o",\n                str(output_directory),',
    '"--path",\n                str(output_directory),',
)

# Also catch differently indented/compact form.
text = text.replace(
    '"-o", str(output_directory)',
    '"--path", str(output_directory)',
)

# Give Kaggle enough time to process a push.
text = text.replace(
    'timeout=120,\n        )',
    'timeout=600,\n        )',
)

server.write_text(
    text,
    encoding="utf-8",
)

print("MCP server patched")
PY


echo "[5/7] Validating MCP server..."

"$PYTHON" -m py_compile "$SERVER"


echo "[6/7] Generating deterministic local test worker..."

"$PYTHON" - <<'PY'
from pathlib import Path

job = Path(
    "/home/buraqbee/kaggle-mcp/"
    "work/jobs/deepseek-codex"
)

template_file = (
    job / "inference.template.py"
)

worker_file = (
    job / "inference.py"
)

template = template_file.read_text(
    encoding="utf-8"
)

marker = "__BURAQBEE_REQUEST__"

if marker not in template:
    raise SystemExit(
        "ERROR: request marker missing"
    )

request = {
    "prompt": (
        "Return exactly this text and nothing else: "
        "BURAQBEE-DEEPSEEK-OK"
    ),
    "max_tokens": 64,
    "temperature": 0.6,
}

worker = template.replace(
    marker,
    repr(request),
    1,
)

# Critical safety check: the old design must be gone.
if "request.json" in worker:
    raise SystemExit(
        "ERROR: stale request.json dependency remains"
    )

compile(
    worker,
    str(worker_file),
    "exec",
)

worker_file.write_text(
    worker,
    encoding="utf-8",
)

print("Generated worker syntax OK")
print("request.json dependency: NONE")
PY


echo "[7/7] Final validation..."

echo
echo "--- Embedded request ---"
grep -n '^REQUEST =' "$JOB/inference.py"

echo
echo "--- Stale request.json references ---"

if grep -n \
    'request\.json\|request_path' \
    "$JOB/inference.py"
then
    echo
    echo "ERROR: stale request handling detected."
    exit 1
else
    echo "NONE"
fi

echo
echo "--- Metadata ---"
grep -E \
    '"id"|"is_private"|"enable_gpu"|"enable_internet"|"model_sources"' \
    "$JOB/kernel-metadata.json"

echo
echo "--- Python compilation ---"

"$PYTHON" -m py_compile \
    "$SERVER" \
    "$JOB/inference.py"

echo "OK"

echo
echo "--- MCP discovery ---"
"$PYTHON" "$BASE/test_client.py"

echo
echo "=============================================="
echo " REPAIR COMPLETE"
echo "=============================================="
echo
echo "Kernel : tanjil360/deepseek-codex-mcp"
echo "Model  : DeepSeek-R1-Distill-Qwen-7B v2"
echo "GPU    : enabled"
echo "Private: yes"
echo "Internet: disabled"
echo
echo "Embedded request transport: READY"
echo "Kaggle output --path fix:   APPLIED"
echo "Submission timeout:         600 seconds"
echo
echo "NO GPU JOB WAS SUBMITTED BY THIS SCRIPT."
echo
