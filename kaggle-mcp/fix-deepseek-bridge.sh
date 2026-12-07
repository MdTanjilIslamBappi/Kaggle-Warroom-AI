#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/kaggle-mcp"
JOB="$BASE/work/jobs/deepseek-codex"
SERVER="$BASE/server.py"
PYTHON="$BASE/.venv/bin/python"

echo "[1/6] Backing up current bridge..."

STAMP="$(date +%Y%m%d-%H%M%S)"
cp "$SERVER" "$SERVER.backup-$STAMP"

if [ -f "$JOB/inference.py" ]; then
    cp "$JOB/inference.py" "$JOB/inference.py.backup-$STAMP"
fi

mkdir -p "$JOB"
chmod 700 "$JOB"

echo "[2/6] Writing clean DeepSeek worker template..."

cat > "$JOB/inference.template.py" <<'PY'
import json
import os
import time
import traceback

RESULT = "/kaggle/working/result.json"

# This marker is replaced locally by the MCP server before submission.
REQUEST = __BURAQBEE_REQUEST__


def write_result(data):
    with open(RESULT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM

    candidates = []

    for root, dirs, files in os.walk("/kaggle/input"):
        if "config.json" in files:
            candidates.append(root)

    if not candidates:
        raise RuntimeError(
            "DeepSeek model was not found under /kaggle/input."
        )

    candidates.sort(
        key=lambda p: (
            "deepseek" not in p.lower(),
            "qwen" not in p.lower(),
            len(p),
        )
    )

    model_path = candidates[0]

    prompt = str(REQUEST["prompt"])

    max_tokens = int(REQUEST.get("max_tokens", 1024))
    max_tokens = max(32, min(max_tokens, 4096))

    temperature = float(REQUEST.get("temperature", 0.6))
    temperature = max(0.5, min(temperature, 0.7))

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

    device = next(model.parameters()).device
    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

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
        for index in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(index)

            gpus.append(
                {
                    "index": index,
                    "name": torch.cuda.get_device_name(index),
                    "memory_gib": round(
                        props.total_memory / (1024 ** 3),
                        2,
                    ),
                }
            )

    write_result(
        {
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
        }
    )

except Exception as exc:
    write_result(
        {
            "status": "error",
            "error_class": type(exc).__name__,
            "error": str(exc),
            "traceback": traceback.format_exc()[-8000:],
        }
    )
PY

echo "[3/6] Writing canonical Kaggle metadata..."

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

echo "[4/6] Writing consolidated MCP 2.x server..."

cat > "$SERVER" <<'PY'
import json
import re
import subprocess
from pathlib import Path

from mcp.server.mcpserver import MCPServer


BASE = Path("/home/buraqbee/kaggle-mcp").resolve()

KAGGLE_BIN = str(
    BASE / ".venv/bin/kaggle"
)

JOBS_ROOT = (
    BASE / "work/jobs"
).resolve()

OUTPUT_ROOT = (
    BASE / "work/output"
).resolve()

DEEPSEEK_JOB = (
    JOBS_ROOT / "deepseek-codex"
).resolve()

DEEPSEEK_KERNEL = (
    "tanjil360/deepseek-codex-mcp"
)

KERNEL_PATTERN = re.compile(
    r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
)

JOB_PATTERN = re.compile(
    r"[A-Za-z0-9_.-]+"
)

mcp = MCPServer("kaggle-bridge")


def valid_kernel(kernel: str) -> bool:
    return KERNEL_PATTERN.fullmatch(kernel) is not None


def resolve_job_directory(job: str):
    if JOB_PATTERN.fullmatch(job) is None:
        return None

    path = (JOBS_ROOT / job).resolve()

    if path.parent != JOBS_ROOT:
        return None

    if not path.is_dir():
        return None

    return path


def run_kaggle(args, timeout):
    return subprocess.run(
        [KAGGLE_BIN, *args],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


@mcp.tool()
def kaggle_job_status(kernel: str) -> str:
    """Return Kaggle kernel status."""

    if not valid_kernel(kernel):
        return "ERROR: Invalid kernel identifier."

    try:
        result = run_kaggle(
            [
                "kernels",
                "status",
                kernel,
            ],
            timeout=60,
        )
    except subprocess.TimeoutExpired:
        return "ERROR: Kaggle status request timed out."
    except OSError as exc:
        return f"ERROR: Unable to execute Kaggle CLI: {exc}"

    if result.returncode != 0:
        error = (
            result.stderr.strip()
            or result.stdout.strip()
        )
        return f"ERROR: {error}"

    return result.stdout.strip()


@mcp.tool()
def kaggle_submit_job(job: str) -> str:
    """Submit an existing controlled Kaggle job."""

    directory = resolve_job_directory(job)

    if directory is None:
        return "ERROR: Invalid or unknown job."

    metadata = directory / "kernel-metadata.json"

    if not metadata.is_file():
        return "ERROR: kernel-metadata.json is missing."

    try:
        result = run_kaggle(
            [
                "kernels",
                "push",
                "-p",
                str(directory),
            ],
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return "ERROR: Kaggle submission timed out."
    except OSError as exc:
        return f"ERROR: Unable to execute Kaggle CLI: {exc}"

    if result.returncode != 0:
        error = (
            result.stderr.strip()
            or result.stdout.strip()
        )
        return f"ERROR: {error}"

    return result.stdout.strip()


@mcp.tool()
def kaggle_get_output(kernel: str) -> str:
    """Retrieve result.json from a completed Kaggle kernel."""

    if not valid_kernel(kernel):
        return "ERROR: Invalid kernel identifier."

    slug = kernel.split("/", 1)[1]

    output_directory = (
        OUTPUT_ROOT / slug
    ).resolve()

    if output_directory.parent != OUTPUT_ROOT:
        return "ERROR: Invalid output path."

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_directory.chmod(0o700)

    result_file = (
        output_directory / "result.json"
    )

    if result_file.exists():
        result_file.unlink()

    try:
        result = run_kaggle(
            [
                "kernels",
                "output",
                kernel,
                "-o",
                str(output_directory),
            ],
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return "ERROR: Kaggle output retrieval timed out."
    except OSError as exc:
        return f"ERROR: Unable to execute Kaggle CLI: {exc}"

    if result.returncode != 0:
        error = (
            result.stderr.strip()
            or result.stdout.strip()
        )
        return f"ERROR: {error}"

    if not result_file.is_file():
        return "ERROR: result.json was not produced."

    if result_file.stat().st_size > 1024 * 1024:
        return "ERROR: result.json exceeds 1 MiB."

    return result_file.read_text(
        encoding="utf-8"
    )


@mcp.tool()
def kaggle_deepseek_submit(
    prompt: str,
    max_tokens: int = 1024,
    temperature: float = 0.6,
) -> str:
    """Submit a non-sensitive DeepSeek inference job."""

    prompt = prompt.strip()

    if not prompt:
        return "ERROR: Prompt is empty."

    if len(prompt) > 50_000:
        return (
            "ERROR: Prompt exceeds "
            "the 50,000 character limit."
        )

    max_tokens = max(
        32,
        min(int(max_tokens), 4096),
    )

    temperature = max(
        0.5,
        min(float(temperature), 0.7),
    )

    if (
        not DEEPSEEK_JOB.is_dir()
        or DEEPSEEK_JOB.parent != JOBS_ROOT
    ):
        return "ERROR: DeepSeek job directory is invalid."

    template_file = (
        DEEPSEEK_JOB / "inference.template.py"
    )

    worker_file = (
        DEEPSEEK_JOB / "inference.py"
    )

    metadata_file = (
        DEEPSEEK_JOB / "kernel-metadata.json"
    )

    if not template_file.is_file():
        return "ERROR: DeepSeek worker template is missing."

    if not metadata_file.is_file():
        return "ERROR: DeepSeek metadata is missing."

    request = {
        "prompt": prompt,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }

    try:
        template = template_file.read_text(
            encoding="utf-8"
        )

        marker = "__BURAQBEE_REQUEST__"

        if marker not in template:
            return (
                "ERROR: Request marker missing "
                "from worker template."
            )

        embedded_request = repr(request)

        worker = template.replace(
            marker,
            embedded_request,
            1,
        )

        worker_file.write_text(
            worker,
            encoding="utf-8",
        )

    except OSError as exc:
        return (
            "ERROR: Unable to build "
            f"DeepSeek worker: {exc}"
        )

    try:
        compile(
            worker,
            str(worker_file),
            "exec",
        )
    except SyntaxError as exc:
        return (
            "ERROR: Generated worker "
            f"failed syntax validation: {exc}"
        )

    try:
        result = run_kaggle(
            [
                "kernels",
                "push",
                "-p",
                str(DEEPSEEK_JOB),
            ],
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return "ERROR: DeepSeek Kaggle submission timed out."
    except OSError as exc:
        return f"ERROR: Unable to execute Kaggle CLI: {exc}"

    if result.returncode != 0:
        error = (
            result.stderr.strip()
            or result.stdout.strip()
        )

        return f"ERROR: {error}"

    return json.dumps(
        {
            "status": "submitted",
            "kernel": DEEPSEEK_KERNEL,
            "model": (
                "DeepSeek-R1-Distill-Qwen-7B"
            ),
            "max_tokens": max_tokens,
            "temperature": temperature,
            "message": result.stdout.strip(),
        },
        ensure_ascii=False,
    )


@mcp.tool()
def kaggle_deepseek_status() -> str:
    """Return status of the DeepSeek Kaggle job."""

    return kaggle_job_status(
        DEEPSEEK_KERNEL
    )


@mcp.tool()
def kaggle_deepseek_result() -> str:
    """Retrieve the DeepSeek inference result."""

    return kaggle_get_output(
        DEEPSEEK_KERNEL
    )


if __name__ == "__main__":
    mcp.run(
        transport="stdio"
    )
PY

echo "[5/6] Validating Python..."

"$PYTHON" -m py_compile "$SERVER"

# Generate a harmless worker locally only to validate the template.
"$PYTHON" - <<'PY'
from pathlib import Path

p = Path(
    "/home/buraqbee/kaggle-mcp/work/jobs/"
    "deepseek-codex/inference.template.py"
)

source = p.read_text(encoding="utf-8")

source = source.replace(
    "__BURAQBEE_REQUEST__",
    repr(
        {
            "prompt": "LOCAL-SYNTAX-TEST",
            "max_tokens": 64,
            "temperature": 0.6,
        }
    ),
    1,
)

compile(
    source,
    "inference.py",
    "exec",
)

print("Worker template syntax OK")
PY

echo "[6/6] Testing MCP tool discovery..."

"$PYTHON" "$BASE/test_client.py"

echo
echo "=============================================="
echo " DeepSeek Kaggle MCP repair complete"
echo "=============================================="
echo
echo "No Kaggle GPU job was submitted."
echo "Kernel: tanjil360/deepseek-codex-mcp"
echo "Model : DeepSeek-R1-Distill-Qwen-7B v2"
echo
