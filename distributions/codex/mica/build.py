# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml==6.0.5"]
# ///
"""Build a standalone Codex plugin ZIP and the matching local marketplace."""

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SKILL = ROOT / "skills/mica-gzh"
DIST = ROOT / "dist"
MARKET = DIST / "codex"


def skill_files():
    # Keep only tracked resources. Never package local keys, caches or drafts.
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=SKILL).decode().split("\0")
    files = {}
    for path in filter(None, paths):
        src = SKILL / path
        if src.is_symlink() or not re.fullmatch(
            r"SKILL\.md|(?:references|assets)/[\w-]+\.md|scripts/[\w-]+\.py", path
        ):
            raise ValueError(f"Review new skill resource before packaging: {path}")
        files[path] = src.read_text(encoding="utf-8")

    _, header, body = files["SKILL.md"].split("---\n", 2)
    meta = yaml.safe_load(header)
    if meta["name"] != SKILL.name or not meta["description"].strip():
        raise ValueError("Invalid skill metadata")
    start = body.index("\n## 0.")
    end = body.index("\n## 偏好配置", start)
    intro = (HERE / "onboarding.md").read_text(encoding="utf-8").rstrip()
    files["SKILL.md"] = f"---\n{header}---\n{body[:start]}\n{intro}\n{body[end:]}"

    # Preserve generic API-key instructions only in the shared skill.
    for path, start_marker, end_marker, text in [
        ("references/tools.md", "端点 `https", "所有工具的", "使用本插件已授权的米卡 MCP 连接。"),
        (
            "references/troubleshooting.md",
            "- **看不到工具**",
            "- **还没有可用",
            "- 若工具不可见或提示未授权，请检查米卡插件是否启用，重新连接并完成 OAuth 授权，再用 `list_themes` 验证。\n",
        ),
    ]:
        doc = files[path]
        start = doc.index(start_marker)
        files[path] = doc[:start] + text + doc[doc.index(end_marker, start) :]

    for ref in re.findall(r"(?:assets|scripts|references)/[\w.-]+\.(?:md|py)", files["SKILL.md"]):
        if ref not in files:
            raise ValueError(f"Missing resource: {ref}")
    return {f"skills/{SKILL.name}/{path}": data.encode() for path, data in files.items()}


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
    origin = "https://mica-api.krmeow.com"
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

    for path, data in files.items():
        if path.endswith(".py"):
            compile(data, path, "exec")
        if re.search(rb"Bearer [\w.-]{12,}|-----BEGIN .*PRIVATE KEY|gh[pous]_[\w]{16,}", data):
            raise ValueError(f"Possible credential in {path}")


def sync_tree(src, dst):
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst)


def check_repo_sync(expected_files):
    repo_plugin = ROOT / "plugins/mica"
    repo_catalog = ROOT / ".agents/plugins/marketplace.json"
    expected_catalog = (HERE / "marketplace.json").read_bytes()
    if not repo_catalog.is_file() or repo_catalog.read_bytes() != expected_catalog:
        raise ValueError(".agents/plugins/marketplace.json is out of sync; run with --sync-repo")
    if not repo_plugin.is_dir():
        raise ValueError("plugins/mica is missing; run with --sync-repo")
    actual = {
        p.relative_to(repo_plugin).as_posix(): p.read_bytes()
        for p in repo_plugin.rglob("*")
        if p.is_file()
    }
    if actual != expected_files:
        raise ValueError("plugins/mica is out of sync with build output; run with --sync-repo")


def build(sync_repo=False, verify_repo=False):
    manifest = json.loads((HERE / "plugin.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Expected plugin version X.Y.Z")
    files = {
        ".codex-plugin/plugin.json": (HERE / "plugin.json").read_bytes(),
        ".mcp.json": (HERE / "mcp.json").read_bytes(),
        "assets/icon.png": (HERE / "icon.png").read_bytes(),
        "LICENSE": (ROOT / "LICENSE").read_bytes(),
        **skill_files(),
    }
    validate(files, manifest)
    DIST.mkdir(exist_ok=True)
    output = DIST / f"mica-codex-plugin-v{version}.zip"
    with TemporaryDirectory(dir=DIST) as tmp:
        archive = Path(tmp) / output.name
        with ZipFile(archive, "w") as package:
            for path, data in sorted(files.items()):
                entry = ZipInfo(path)
                entry.external_attr = 0o100644 << 16
                package.writestr(entry, data, compress_type=ZIP_DEFLATED)
        with ZipFile(archive) as package:
            plugin = MARKET / "plugins/mica"
            if plugin.exists():
                plugin.rename(Path(tmp) / "old-plugin")
            package.extractall(plugin)
        catalog = MARKET / ".agents/plugins/marketplace.json"
        catalog.parent.mkdir(parents=True, exist_ok=True)
        catalog.write_bytes((HERE / "marketplace.json").read_bytes())
        archive.replace(output)
    if sync_repo:
        sync_tree(MARKET / "plugins/mica", ROOT / "plugins/mica")
        repo_catalog = ROOT / ".agents/plugins/marketplace.json"
        repo_catalog.parent.mkdir(parents=True, exist_ok=True)
        repo_catalog.write_bytes((HERE / "marketplace.json").read_bytes())
        print(f"Synced repo marketplace at {ROOT / '.agents/plugins/marketplace.json'} and {ROOT / 'plugins/mica'}")
    if verify_repo:
        check_repo_sync(files)
        print("Verified repo marketplace is in sync")
    for old in DIST.glob("mica-codex-plugin-v*.zip"):
        if old != output:
            old.unlink()
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync-repo", action="store_true", help="Sync root .agents/plugins/marketplace.json and plugins/mica/")
    parser.add_argument("--check-repo", action="store_true", help="Fail if root repo marketplace is out of sync")
    args = parser.parse_args()
    build(sync_repo=args.sync_repo, verify_repo=args.check_repo)
