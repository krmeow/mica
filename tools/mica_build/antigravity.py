import json
import re
from pathlib import Path

from .archive import write_zip
from .resources import HOME, MCP_URL, ROOT
from .skill import bundled

HERE = ROOT / "distributions/antigravity/plugin"
ICON = ROOT / "assets/brand/icon.svg"
ALLOWED_PLUGIN_FIELDS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}


def load_and_validate_manifests():
    plugin = json.loads((HERE / "plugin.json").read_text(encoding="utf-8"))
    unknown = set(plugin) - ALLOWED_PLUGIN_FIELDS
    if unknown:
        raise ValueError(f"Antigravity discards unknown plugin.json fields: {sorted(unknown)}")
    if plugin.get("name") != "mica":
        raise ValueError("Expected plugin.json name to be 'mica'")
    version = plugin.get("version", "")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"Invalid semantic version: {version!r}")
    if HOME not in plugin.get("description", ""):
        raise ValueError(f"plugin.json description must include {HOME}")
    if plugin.get("homepage") != HOME:
        raise ValueError(f"plugin.json homepage must be {HOME}")
    logo = plugin.get("logo", "")
    if not logo or logo.startswith(("/", "http://", "https://")) or ".." in Path(logo).parts:
        raise ValueError(f"plugin.json logo must be a safe relative path: {logo!r}")
    if Path(logo).suffix.lower() not in {".png", ".svg", ".jpg", ".jpeg", ".webp"}:
        raise ValueError(f"Unsupported logo extension: {logo!r}")
    prompts = plugin.get("suggestedPrompts", [])
    if not isinstance(prompts, list) or not (1 <= len(prompts) <= 3):
        raise ValueError("suggestedPrompts should contain 1 to 3 non-empty prompts")

    mcp = json.loads((HERE / "mcp_config.json").read_text(encoding="utf-8"))
    server = mcp.get("mcpServers", {}).get("mica", {})
    if server.get("url") != MCP_URL:
        raise ValueError(f"mcp_config.json must configure mica url={MCP_URL}")
    if set(server) - {"url"}:
        raise ValueError(f"Unexpected fields in mcp_config.json mica server: {sorted(server)}")

    if not ICON.is_file():
        raise ValueError(f"Missing shared icon asset: {ICON}")
    return plugin, mcp


def build():
    plugin, mcp = load_and_validate_manifests()
    files = {
        "mica/plugin.json": (json.dumps(plugin, ensure_ascii=False, indent=2) + "\n").encode(),
        "mica/mcp_config.json": (json.dumps(mcp, ensure_ascii=False, indent=2) + "\n").encode(),
        "mica/README.md": (HERE / "README.md").read_bytes(),
        "mica/LICENSE": (ROOT / "LICENSE").read_bytes(),
        "mica/" + plugin["logo"]: ICON.read_bytes(),
        **bundled("antigravity/plugin", "mica/"),
    }
    return write_zip("mica-antigravity-plugin", plugin["version"], files)
