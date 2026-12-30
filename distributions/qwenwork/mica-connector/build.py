"""Compatibility entry point. See uv run tools/build.py qwenwork/connector."""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    raise SystemExit(
        subprocess.call(
            ["uv", "run", "--locked", "tools/build.py", "qwenwork/connector", *sys.argv[1:]], cwd=root
        )
    )
