# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml==6.0.5"]
# ///
"""Build the WorkBuddy Expert package for Mica from the shared mica-gzh skill."""

import json
import re
import shutil
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "skills/mica-gzh"
DIST = ROOT / "dist"


def png_dimensions(data: bytes) -> tuple[int, int]:
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("avatars/expert.png is not a valid PNG file")
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def validate_plugin(meta: dict, agent_md: str, avatar_bytes: bytes) -> tuple[str, str]:
    name = meta["name"]
    version = meta["version"]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        raise ValueError(f"Invalid expert name: {name}")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError(f"Invalid expert version: {version}")
    if meta.get("expertType") != "agent":
        raise ValueError("expertType must be 'agent'")
    if meta.get("agentName") != name:
        raise ValueError("agentName must match expert name / agent markdown filename")

    zh_desc = meta["displayDescription"]["zh"]
    if not (40 <= len(zh_desc) <= 50):
        raise ValueError(f"displayDescription.zh length must be 40-50 chars, got {len(zh_desc)}: {zh_desc}")

    if meta["defaultInitPrompt"] != meta["quickPrompts"][0]:
        raise ValueError("defaultInitPrompt must match quickPrompts[0] verbatim")

    w, h = png_dimensions(avatar_bytes)
    if (w, h) != (512, 512):
        raise ValueError(f"avatars/expert.png must be 512x512, got {w}x{h}")
    if len(avatar_bytes) > 500_000:
        raise ValueError(f"avatars/expert.png exceeds 500KB ({len(avatar_bytes)} bytes)")

    _, fm, _ = agent_md.split("---\n", 2)
    agent_meta = yaml.safe_load(fm)
    if agent_meta.get("name") != meta["agentName"]:
        raise ValueError("Agent markdown frontmatter name must match plugin.json agentName")
    if "tools" in agent_meta:
        raise ValueError("Agent markdown must not declare custom tools field")
    return name, version


def main() -> None:
    meta = json.loads((HERE / "plugin.json").read_text(encoding="utf-8"))
    mcp_cfg = json.loads((HERE / "mcp.json").read_text(encoding="utf-8"))
    agent_path = HERE / "agents" / f"{meta['agentName']}.md"
    agent_md = agent_path.read_text(encoding="utf-8")
    avatar_bytes = (HERE / "avatars/expert.png").read_bytes()
    mcp_icon = (HERE / "avatars/mcp-icon.svg").read_bytes()
    readme = (HERE / "README.md").read_text(encoding="utf-8")

    name, version = validate_plugin(meta, agent_md, avatar_bytes)
    if "mica" not in mcp_cfg.get("mcpServers", {}):
        raise ValueError("mcp.json must declare mcpServers.mica")
    if mcp_cfg["mcpServers"]["mica"]["x-workbuddy"]["auth"]["type"] != "oauth":
        raise ValueError("mcp.json must use OAuth auth")

    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=SOURCE).decode().split("\0")
    skill_files: dict[str, bytes] = {}
    for rel in filter(None, paths):
        src = SOURCE / rel
        if src.is_symlink():
            raise ValueError(f"Unexpected symlink: {rel}")
        data = src.read_bytes()
        text = data.decode("utf-8", "ignore")
        if re.search(
            r"Bearer [\w.-]{12,}|-----BEGIN .*PRIVATE KEY|gh[pous]_[a-zA-Z0-9]{16,}", text
        ):
            raise ValueError(f"Possible credential in {rel}")
        skill_files[rel] = data

    DIST.mkdir(exist_ok=True)
    prefix = f"{name}-v"
    output = DIST / f"{prefix}{version}.zip"
    with TemporaryDirectory(dir=DIST) as tmp:
        stage = Path(tmp) / name
        (stage / ".codebuddy-plugin").mkdir(parents=True)
        (stage / "avatars").mkdir()
        (stage / "agents").mkdir()

        shutil.copyfile(HERE / "plugin.json", stage / ".codebuddy-plugin/plugin.json")
        shutil.copyfile(HERE / "mcp.json", stage / ".mcp.json")
        (stage / "avatars/expert.png").write_bytes(avatar_bytes)
        (stage / "avatars/mcp-icon.svg").write_bytes(mcp_icon)
        (stage / "agents" / f"{meta['agentName']}.md").write_text(agent_md, encoding="utf-8")
        (stage / "README.md").write_text(readme, encoding="utf-8")

        for rel, data in skill_files.items():
            dest = stage / "skills/mica-gzh" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)

        archive = Path(tmp) / output.name
        with ZipFile(archive, "w", ZIP_DEFLATED) as zf:
            for p in sorted(stage.rglob("*")):
                if p.is_file():
                    zf.write(p, f"{name}/{p.relative_to(stage)}")
        archive.replace(output)

    for stale in DIST.glob(f"{prefix}*.zip"):
        if stale != output:
            stale.unlink()
    print(f"Built and validated {output} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
