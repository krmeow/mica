# /// script
# requires-python = ">=3.10"
# ///
"""Build the QwenWork MCP Connector config package for Mica."""

import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIST = ROOT / "dist"
ICON_SRC = ROOT / "distributions/codex/mica/icon.png"


def main():
    meta = json.loads((HERE / "connector.json").read_text(encoding="utf-8"))
    mcp = json.loads((HERE / ".mcp.json").read_text(encoding="utf-8"))

    key = meta["server_key"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{1,127}", key):
        raise ValueError(f"Invalid server_key: {key}")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", meta["version"]):
        raise ValueError(f"Invalid version: {meta['version']}")
    if len(meta["description"]) > 4000:
        raise ValueError("description exceeds 4000 chars")

    servers = mcp.get("mcpServers", {})
    if list(servers.keys()) != [key]:
        raise ValueError(f".mcp.json server key must match connector.json server_key ({key})")
    srv = servers[key]
    if srv.get("type") != "http" or srv.get("auth_type") != "oauth":
        raise ValueError("QwenWork Mica connector must use type=http and auth_type=oauth")
    if srv.get("headers"):
        raise ValueError("Static headers are not allowed in QwenWork .mcp.json")
    if not ICON_SRC.is_file():
        raise ValueError(f"Missing icon: {ICON_SRC}")

    DIST.mkdir(exist_ok=True)
    prefix = f"{key}-qwenwork-connector-v"
    output = DIST / f"{prefix}{meta['version']}.zip"
    with TemporaryDirectory(dir=DIST) as tmp:
        archive = Path(tmp) / output.name
        with ZipFile(archive, "w", ZIP_DEFLATED) as zf:
            zf.write(HERE / "connector.json", "connector.json")
            zf.write(HERE / ".mcp.json", ".mcp.json")
            zf.write(ICON_SRC, "assets/icon.png")
        if archive.stat().st_size >= 50_000_000:
            raise ValueError("Package exceeds QwenWork's 50 MB limit")
        archive.replace(output)
    for stale in DIST.glob(f"{prefix}*.zip"):
        if stale != output:
            stale.unlink()
    print(f"Built and checked {output}")


if __name__ == "__main__":
    main()
