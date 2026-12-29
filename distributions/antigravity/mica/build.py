# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml==6.0.5"]
# ///
"""Build and validate the native Google Antigravity plugin ZIP for Mica."""

import json
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SKILL = ROOT / "skills/mica-gzh"
ICON = ROOT / "distributions/workbuddy/mica/icon.svg"
DIST = ROOT / "dist"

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
EXPECTED_MCP_URL = "https://mica-api.krmeow.com/mcp"
EXPECTED_HOMEPAGE = "https://mica.krmeow.com"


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

    # Replace generic standalone API-key onboarding text for the bundled plugin.
    for path, start_marker, end_marker, text in [
        ("references/tools.md", "端点 `https", "所有工具的", "使用本插件已授权的米卡 MCP 连接（`https://mica-api.krmeow.com/mcp`）。"),
        (
            "references/troubleshooting.md",
            "- **看不到工具**",
            "- **还没有可用",
            "- 若工具不可见或提示未授权，请检查 Antigravity 中 `mica` 插件是否已启用、MCP 服务是否正常连接，再用 `list_accounts` 或 `list_themes` 验证。\n",
        ),
    ]:
        doc = files[path]
        start = doc.index(start_marker)
        files[path] = doc[:start] + text + doc[doc.index(end_marker, start) :]

    for ref in re.findall(r"(?:assets|scripts|references)/[\w.-]+\.(?:md|py)", files["SKILL.md"]):
        if ref not in files:
            raise ValueError(f"Missing skill resource referenced by SKILL.md: {ref}")
    return files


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
    if EXPECTED_HOMEPAGE not in plugin.get("description", ""):
        raise ValueError(f"plugin.json description must include {EXPECTED_HOMEPAGE}")
    if plugin.get("homepage") != EXPECTED_HOMEPAGE:
        raise ValueError(f"plugin.json homepage must be {EXPECTED_HOMEPAGE}")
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
    if server.get("url") != EXPECTED_MCP_URL:
        raise ValueError(f"mcp_config.json must configure mica url={EXPECTED_MCP_URL}")
    if set(server) - {"url"}:
        raise ValueError(f"Unexpected fields in mcp_config.json mica server: {sorted(server)}")

    if not ICON.is_file():
        raise ValueError(f"Missing shared icon asset: {ICON}")
    return plugin, mcp


def write_zip(output: Path, plugin_bytes: dict[str, bytes], logo_rel: str):
    if logo_rel not in plugin_bytes:
        raise ValueError(f"Logo file missing from archive: {logo_rel}")
    with TemporaryDirectory() as tmp:
        archive = Path(tmp) / output.name
        with ZipFile(archive, "w", ZIP_DEFLATED) as zf:
            for rel, data in sorted(plugin_bytes.items()):
                info = ZipInfo(f"mica/{rel}", (2026, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, data)
        # Verify archive integrity and required Antigravity files.
        with ZipFile(archive) as zf:
            names = set(zf.namelist())
            for required in (
                "mica/plugin.json",
                "mica/mcp_config.json",
                "mica/README.md",
                "mica/LICENSE",
                f"mica/{logo_rel}",
                "mica/skills/mica-gzh/SKILL.md",
            ):
                if required not in names:
                    raise ValueError(f"Archive missing required file: {required}")
            if zf.testzip() is not None:
                raise ValueError("Archive CRC check failed")
        archive.replace(output)


def main():
    plugin, mcp = load_and_validate_manifests()
    version = plugin["version"]
    skills = skill_files()

    entries = {
        "plugin.json": (json.dumps(plugin, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        "mcp_config.json": (json.dumps(mcp, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        "README.md": (HERE / "README.md").read_bytes(),
        "LICENSE": (ROOT / "LICENSE").read_bytes(),
        plugin["logo"]: ICON.read_bytes(),
    }
    for rel, content in skills.items():
        entries[f"skills/mica-gzh/{rel}"] = content.encode("utf-8")

    DIST.mkdir(parents=True, exist_ok=True)
    for stale in DIST.glob("mica-antigravity-plugin-v*.zip"):
        stale.unlink()
    output = DIST / f"mica-antigravity-plugin-v{version}.zip"
    write_zip(output, entries, plugin["logo"])
    print(f"Built and validated {output} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
