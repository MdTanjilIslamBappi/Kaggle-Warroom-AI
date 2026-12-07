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
            timeout=600,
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
                "--path",
                str(output_directory),
            ],
            timeout=600,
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
            timeout=600,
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
