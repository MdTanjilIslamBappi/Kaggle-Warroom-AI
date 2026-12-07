"""
Runtime secret scanning - backs the API-key isolation policy (AGENTS.md
Section 10) with enforcement rather than procedural discipline alone.

Scans files for credential-shaped content and dangerous filenames. Used by:
- CompetitionValidator.run_full_audit (pre-submission gate)
- developers/agents before committing (CLI: python -m warroom.secrets_scan)
"""
import re
from dataclasses import dataclass, field
from pathlib import Path

# Credential-shaped value patterns (real keys, not placeholders)
VALUE_PATTERNS = {
    "nvidia_api_key": re.compile(r"nvapi-[A-Za-z0-9_\-]{20,}"),
    "openai_style": re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
    "google_api_key": re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),
    "github_token": re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    "slack_token": re.compile(r"xox[baprs]-[A-Za-z0-9\-]{15,}"),
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "private_key_block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}

# Filenames that should never be committed
SECRET_FILENAMES = {
    ".env", "credentials.json", "kaggle.json", "token.json",
    "service-account.json", "secrets.yaml", "secrets.yml",
}
SECRET_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".pem")
SECRET_PREFIXES = ("id_rsa", "id_ed25519", "id_ecdsa")

MAX_SCAN_BYTES = 2 * 1024 * 1024  # skip files > 2MB


@dataclass
class SecretHit:
    path: str
    kind: str
    line_no: int
    preview: str  # redacted


@dataclass
class ScanResult:
    hits: list = field(default_factory=list)
    scanned_files: int = 0

    @property
    def clean(self) -> bool:
        return not self.hits

    def summary(self) -> str:
        if self.clean:
            return f"CLEAN - {self.scanned_files} files scanned, no secrets found."
        lines = [f"{h.kind}: {h.path}:{h.line_no}" for h in self.hits]
        return "SECRETS FOUND:\n" + "\n".join(lines)


def _redact(line: str) -> str:
    """Keep enough context to locate, never enough to leak."""
    return re.sub(r"[A-Za-z0-9_\-]{12,}", "<REDACTED>", line.strip())[:120]


def scan_file(path: Path) -> list:
    hits = []
    name = path.name.lower()
    is_secret_name = (
        name in SECRET_FILENAMES
        or name.endswith(SECRET_SUFFIXES)
        or name.startswith(SECRET_PREFIXES)
    )
    if is_secret_name and not name.endswith(".example"):
        hits.append(SecretHit(str(path), "secret_filename", 0, name))
        return hits  # filename alone is disqualifying

    try:
        if path.stat().st_size > MAX_SCAN_BYTES:
            return hits
        text = path.read_text(encoding="utf-8", errors="replace")
    except (OSError, PermissionError):
        return hits

    for line_no, line in enumerate(text.splitlines(), 1):
        # Note: we do NOT skip lines that merely mention "example" - a real
        # key pasted next to the word "example" must still be caught.
        # Placeholder strings ("your_nvidia_api_key_here") do not match the
        # credential-shaped value patterns, so they pass naturally.
        for kind, pattern in VALUE_PATTERNS.items():
            if pattern.search(line):
                hits.append(SecretHit(str(path), kind, line_no, _redact(line)))
    return hits


def scan_directory(root, include_hidden: bool = True) -> ScanResult:
    """Scan a directory tree for secrets. Skips git internals, caches and
    vendor directories."""
    root = Path(root)
    skip_dirs = {"node_modules", "__pycache__", ".venv", "venv", ".git"}
    result = ScanResult()
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        parts = path.relative_to(root).parts
        if any(part in skip_dirs for part in parts[:-1]):
            continue
        if path.name == ".git":
            continue
        if not include_hidden and any(part.startswith(".") for part in parts):
            continue
        result.scanned_files += 1
        result.hits.extend(scan_file(path))
    return result


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="Scan a directory for committed secrets")
    parser.add_argument("root", nargs="?", default=".", help="directory to scan")
    args = parser.parse_args(argv)
    result = scan_directory(args.root)
    print(result.summary())
    return 0 if result.clean else 1


if __name__ == "__main__":
    raise SystemExit(main())
