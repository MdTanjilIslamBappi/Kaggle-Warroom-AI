import subprocess
import sys

print("Installing gptqmodel...", flush=True)

subprocess.run(
    [sys.executable, "-m", "pip", "install", "-q", "gptqmodel"],
    check=True,
)

import gptqmodel

print("GPTQMODEL INSTALL: SUCCESS", flush=True)
print(f"gptqmodel version: {getattr(gptqmodel, '__version__', 'unknown')}", flush=True)
