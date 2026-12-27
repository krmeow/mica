# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml==6.0.5"]
# ///
"""Build the standalone QwenWork Skill package from the shared Mica skill."""

import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "skills/mica-gzh"
DIST = ROOT / "dist"


def adapt(files):
    _, header, body = files["SKILL.md"].split("---\n", 2)
    source = yaml.safe_load(header)
    market = yaml.safe_load((HERE / "market.yml").read_text(encoding="utf-8"))
    version = source["metadata"]["version"]
    name = market["name"]
    if source["name"] != SOURCE.name or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        raise ValueError("Invalid source or QwenWork skill name")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError(f"Invalid skill version: {version}")

    meta = {
        "name": name,
        "display_name": market["display_name"],
        "description": market.get("description") or source["description"],
        "author": market["author"],
        "version": version,
        "initial_prompt": market["initial_prompt"],
    }
    for key, value in meta.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid field: {key}")

    start = body.index("\n## 0.")
    end = body.index("\n## 偏好配置", start)
    intro = (HERE / "onboarding.md").read_text(encoding="utf-8")
    body = body[:start] + "\n" + intro + body[end:]
    header = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=500)
    files["SKILL.md"] = f"---\n{header}---\n{body}"

    replacements = [
        ("references/tools.md", "端点 `https", "优先使用已授权的米卡连接器（Server Key: mica）。仅手动配置时使用端点 `https"),
        ("references/troubleshooting.md", "MCP 没配好。核对地址", "先检查米卡连接器（Server Key: mica）是否已启用并授权。手动配置 MCP 时核对地址"),
        ("references/troubleshooting.md", "API key 不对或已被吊销。", "使用连接器时请重新授权。仅在手动配置时检查 API key。"),
    ]
    for path, old, new in replacements:
        if files[path].count(old) != 1:
            raise ValueError(f"Review QwenWork adaptation in {path}: {old}")
        files[path] = files[path].replace(old, new)
    return name, version


def check_package(archive, name):
    if archive.stat().st_size >= 50_000_000:
        raise ValueError("Package exceeds QwenWork's 50 MB limit")
    with TemporaryDirectory() as tmp, ZipFile(archive) as package:
        package.extractall(tmp)
        skill = Path(tmp) / name
        for script in (skill / "scripts").glob("*.py"):
            compile(script.read_bytes(), str(script), "exec")
        sample = Path(tmp) / "sample.md"
        sample.write_text("---\ntitle: 测试稿\ndigest: 测试摘要\ncover: 封面\n---\n正文", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, skill / "scripts/check_draft.py", sample],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode != 0 or result.stderr:
            raise RuntimeError(f"check_draft failed: {result.stdout}{result.stderr}")


def main():
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=SOURCE).decode().split("\0")
    files = {}
    for path in filter(None, paths):
        src = SOURCE / path
        if src.is_symlink():
            raise ValueError(f"Unexpected symlink: {path}")
        files[path] = src.read_text(encoding="utf-8")

    name, version = adapt(files)
    for path in re.findall(r"(?:references|scripts|assets)/[\w./-]+\.(?:md|py)", files["SKILL.md"]):
        if path not in files:
            raise ValueError(f"Missing skill resource: {path}")
    for path, content in files.items():
        if re.search(r"Bearer [\w.-]{12,}|-----BEGIN .*PRIVATE KEY|gh[pous]_[a-zA-Z0-9]{16,}", content):
            raise ValueError(f"Possible credential in {path}")

    DIST.mkdir(exist_ok=True)
    prefix = f"{name}-qwenwork-skill-v"
    output = DIST / f"{prefix}{version}.zip"
    with TemporaryDirectory(dir=DIST) as tmp:
        archive = Path(tmp) / output.name
        with ZipFile(archive, "w", ZIP_DEFLATED) as package:
            for path, content in files.items():
                package.writestr(f"{name}/{path}", content)
        check_package(archive, name)
        archive.replace(output)
    for stale in DIST.glob(f"{prefix}*.zip"):
        if stale != output:
            stale.unlink()
    print(f"Built and checked {output}")


if __name__ == "__main__":
    main()
