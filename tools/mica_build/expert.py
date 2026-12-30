import json
import re
import struct

import yaml

from .archive import write_zip
from .resources import ROOT
from .skill import bundled

HERE = ROOT / "distributions/workbuddy/expert"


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

    deps = meta.get("dependencies", {})
    if deps.get("connectors") != ["mica"] or "mcpServers" in deps:
        raise ValueError("dependencies must reference the published 'mica' connector only")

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


def build():
    meta = json.loads((HERE / "plugin.json").read_text(encoding="utf-8"))
    agent_path = HERE / "agents" / f"{meta['agentName']}.md"
    agent_md = agent_path.read_text(encoding="utf-8")
    avatar_bytes = (HERE / "avatars/expert.png").read_bytes()
    readme = (HERE / "README.md").read_text(encoding="utf-8")

    name, version = validate_plugin(meta, agent_md, avatar_bytes)

    files = {
        f"{name}/.codebuddy-plugin/plugin.json": (HERE / "plugin.json").read_bytes(),
        f"{name}/avatars/expert.png": avatar_bytes,
        f"{name}/agents/{agent_path.name}": agent_md.encode(),
        f"{name}/README.md": readme.encode(),
        **bundled("workbuddy/expert", f"{name}/"),
    }
    return write_zip(name, version, files)
