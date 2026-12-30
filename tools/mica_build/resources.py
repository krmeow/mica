"""Only reviewed, tracked Skill files are eligible for distribution."""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "skills/mica-gzh"
DIST = ROOT / "dist"
MCP_URL = "https://mica-api.krmeow.com/mcp"
HOME = "https://mica.krmeow.com"
COMPANY = "科秒智创（杭州）科技有限公司"


def collect(source=SOURCE):
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=source)
    files = {}
    for path in filter(None, tracked.decode().split("\0")):
        src = source / path
        if (
            src.is_symlink()
            or src.parent.is_symlink()
            or source.is_symlink()
            or not re.fullmatch(r"SKILL\.md|(?:references|assets)/[\w-]+\.md|scripts/[\w-]+\.py", path)
        ):
            raise ValueError(f"Review new skill resource before packaging: {path}")
        files[path] = src.read_text(encoding="utf-8")
    if "SKILL.md" not in files:
        raise ValueError("Missing tracked SKILL.md")
    return files


def check_files(files):
    for path, data in files.items():
        if path.endswith(".py"):
            compile(data, path, "exec")
        if re.search(
            rb"Bearer [\w.-]{12,}|-----BEGIN .*PRIVATE KEY|gh[pous]_[\w]{16,}|wxgk_[\w-]{12,}", data
        ):
            raise ValueError(f"Possible credential in {path}")
