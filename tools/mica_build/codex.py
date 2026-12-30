import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .archive import write_zip
from .resources import DIST, MCP_URL, ROOT
from .skill import bundled

HERE = ROOT / "distributions/codex/plugin"
MARKET = DIST / "codex"
CATALOG = ".agents/plugins/marketplace.json"
PLUGIN = "plugins/mica"


def validate(files, manifest):
    if (
        manifest["name"] != "mica"
        or manifest["skills"] != "./skills/"
        or manifest["mcpServers"] != "./.mcp.json"
    ):
        raise ValueError("Codex manifest must reference the bundled Mica skill and MCP config")
    for field in ("composerIcon", "logo"):
        if manifest["interface"][field].removeprefix("./") not in files:
            raise ValueError(f"Missing {field} asset")

    servers = json.loads(files[".mcp.json"])["mcpServers"]
    server = servers["mica"]
    origin = MCP_URL.removesuffix("/mcp")
    if set(servers) != {"mica"} or set(server) != {"type", "url", "extensions"}:
        raise ValueError("Expected one remote MCP server without local commands or headers")
    auth = server["extensions"]["com.openai"]["auth"]
    if (
        server["type"] != "http"
        or server["url"] != origin + "/mcp"
        or auth["type"] != "oauth"
        or auth["client"] != {"mode": "dcr"}
        or auth["baseScopes"] != ["mcp"]
        or auth["authorizationUrl"] != origin + "/oauth/authorize"
        or auth["tokenUrl"] != origin + "/oauth/token"
        or auth["registrationUrl"] != origin + "/oauth/register"
    ):
        raise ValueError("Unexpected Mica OAuth configuration")


def entries():
    manifest = json.loads((HERE / "plugin.json").read_bytes())
    files = {
        ".codex-plugin/plugin.json": (HERE / "plugin.json").read_bytes(),
        ".mcp.json": (HERE / "mcp.json").read_bytes(),
        "assets/icon.png": (ROOT / "assets/brand/icon.png").read_bytes(),
        "LICENSE": (ROOT / "LICENSE").read_bytes(),
        **bundled("codex/plugin"),
    }
    validate(files, manifest)
    catalog = json.loads((ROOT / CATALOG).read_bytes())
    if catalog["name"] != "krmeow-mica" or not any(
        p["name"] == "mica" and p["source"] == {"source": "local", "path": "./plugins/mica"}
        for p in catalog["plugins"]
    ):
        raise ValueError("Invalid Codex marketplace entry")
    return manifest["version"], files


def check_repo_sync(expected):
    plugin = ROOT / PLUGIN
    actual = {p.relative_to(plugin).as_posix(): p.read_bytes() for p in plugin.rglob("*") if p.is_file()}
    if actual != expected:
        raise ValueError("plugins/mica is out of sync, run with --sync-repo")


def build(sync_repo=False, check_repo=False):
    version, files = entries()
    if check_repo and not sync_repo:
        check_repo_sync(files)
    output = write_zip("mica-codex-plugin", version, files)
    plugin = MARKET / PLUGIN
    if plugin.exists():
        shutil.rmtree(plugin)
    with ZipFile(output) as archive:
        archive.extractall(plugin)
    (MARKET / CATALOG).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / CATALOG, MARKET / CATALOG)
    if sync_repo:
        repo = ROOT / PLUGIN
        repo.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=repo.parent) as tmp:
            backup = Path(tmp) / "previous"
            staged = Path(tmp) / "staged"
            shutil.copytree(plugin, staged)
            if repo.exists():
                repo.rename(backup)
            try:
                staged.rename(repo)
                if check_repo:
                    check_repo_sync(files)
            except Exception:
                if repo.exists():
                    repo.rename(staged)
                if backup.exists():
                    backup.rename(repo)
                raise
    return output
