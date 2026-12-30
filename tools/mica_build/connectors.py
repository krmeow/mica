import json
import re

from .archive import write_zip
from .resources import MCP_URL, ROOT
from .skill import bundled


def workbuddy():
    here = ROOT / "distributions/workbuddy/connector"
    meta = json.loads((here / "connector-meta.json").read_bytes())
    server = json.loads((here / "mcp.json").read_bytes())["mcpServers"]
    for key in ("name", "name_en", "description", "description_zh", "description_en", "source", "version"):
        if not meta.get(key):
            raise ValueError(f"Missing connector-meta.json field: {key}")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", meta["version"]):
        raise ValueError("Invalid WorkBuddy connector version")
    auth = meta["server_auth"]
    if (
        set(server) != {"mica"}
        or server["mica"]["url"] != MCP_URL
        or server["mica"]["type"] != "streamableHttp"
        or auth["auth_type"] != "mcp_oauth"
        or auth["data"]["mcp_oauth"]["server_url"] != MCP_URL
    ):
        raise ValueError("Invalid WorkBuddy MCP connection")
    files = {f"mica/{name}": (here / name).read_bytes() for name in ("connector-meta.json", "mcp.json")}
    files["mica/icon.svg"] = (ROOT / "assets/brand/icon.svg").read_bytes()
    files.update(bundled("workbuddy/connector", "mica/"))
    return write_zip(
        "mica-workbuddy-connector", meta["version"], files, include_dirs=True, executable_scripts=True
    )


def qwenwork():
    here = ROOT / "distributions/qwenwork/connector"
    meta = json.loads((here / "connector.json").read_text(encoding="utf-8"))
    mcp = json.loads((here / ".mcp.json").read_text(encoding="utf-8"))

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
    if key != "mica" or srv["url"] != MCP_URL:
        raise ValueError("Invalid QwenWork server")
    files = {
        "connector.json": (here / "connector.json").read_bytes(),
        ".mcp.json": (here / ".mcp.json").read_bytes(),
        "assets/icon.png": (ROOT / "assets/brand/icon.png").read_bytes(),
    }
    return write_zip("mica-qwenwork-connector", meta["version"], files, limit=50_000_000)
