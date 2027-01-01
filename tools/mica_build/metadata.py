"""Release versions and public metadata shared by CI and local commands."""

import json
import re

import yaml

from .resources import COMPANY, DESC_EN, DESC_FULL, DESC_SHORT, DISPLAY_NAME, HOME, MCP_URL, PRODUCT_NAME, ROOT, SOURCE

SKILL = SOURCE / "SKILL.md"
CLAUDE = ROOT / ".claude-plugin/plugin.json"
CATALOG = ROOT / ".claude-plugin/marketplace.json"
DISTRIBUTIONS = ROOT / "distributions"
PLUGINS = {
    "codex/plugin": DISTRIBUTIONS / "codex/plugin/plugin.json",
    "antigravity/plugin": DISTRIBUTIONS / "antigravity/plugin/plugin.json",
    "workbuddy/expert": DISTRIBUTIONS / "workbuddy/expert/plugin.json",
}
CONNECTORS = {
    "workbuddy/connector": DISTRIBUTIONS / "workbuddy/connector/connector-meta.json",
    "qwenwork/connector": DISTRIBUTIONS / "qwenwork/connector/connector.json",
}
MANIFESTS = PLUGINS | CONNECTORS
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")


def frontmatter(path):
    return yaml.safe_load(path.read_text(encoding="utf-8").split("---\n", 2)[1])


def versions():
    core = frontmatter(SKILL)["metadata"]["version"]
    result = {name: json.loads(path.read_bytes())["version"] for name, path in MANIFESTS.items()}
    result.update({"workbuddy/skill": core, "qwenwork/skill": core})
    for name, version in result.items():
        if not VERSION.fullmatch(version):
            raise ValueError(f"{name}: invalid version {version}")
    return result


def validate_release(target, tag):
    current = versions()
    if target == "all":
        expected = {"v" + frontmatter(SKILL)["metadata"]["version"]}
    elif target == "qwenwork":
        # One release carries both independently versioned packages.
        expected = {"qwenwork-mica-v" + current["qwenwork/" + kind] for kind in ("skill", "connector")}
    else:
        platform, kind = target.split("/")
        suffix = f"-{kind}" if kind in {"expert", "skill"} else ""
        expected = {f"{platform}-mica{suffix}-v{current[target]}"}
    if tag not in expected:
        raise ValueError(f"Tag {tag} does not match {sorted(expected)}")


def validate_metadata():
    current = versions()
    skill = frontmatter(SKILL)
    claude = json.loads(CLAUDE.read_bytes())
    catalog = json.loads(CATALOG.read_bytes())
    (entry,) = catalog["plugins"]
    if (
        catalog["name"] != "krmeow-mica"
        or entry["name"] != claude["name"]
        or claude["name"] != skill["name"]
        or entry["source"] != "./"
        or entry["strict"] is not True
    ):
        raise ValueError("Claude marketplace entry does not match the root plugin")
    claude_versions = {claude["version"], entry["version"], catalog["metadata"]["version"]}
    if claude_versions != {skill["metadata"]["version"]}:
        raise ValueError("Claude and shared Skill versions differ")

    manifests = {key: json.loads(path.read_bytes()) for key, path in MANIFESTS.items()}
    codex = manifests["codex/plugin"]["interface"]
    expert = manifests["workbuddy/expert"]
    qwen = manifests["qwenwork/connector"]
    wb = manifests["workbuddy/connector"]
    wb_market = yaml.safe_load((DISTRIBUTIONS / "workbuddy/skill/market.yml").read_bytes())
    qwen_market = yaml.safe_load((DISTRIBUTIONS / "qwenwork/skill/market.yml").read_bytes())
    agent = frontmatter(DISTRIBUTIONS / "workbuddy/expert/agents/mica-wechat-expert.md")
    for meta in [skill, claude, catalog["metadata"], entry, agent, *manifests.values(), qwen_market]:
        if HOME not in meta.get("description", ""):
            raise ValueError(f"Missing {HOME} in {meta.get('name', 'marketplace')} description")
    descriptions = [
        codex["shortDescription"],
        codex["longDescription"],
        expert["displayDescription"]["zh"],
        expert["displayDescription"]["en"],
        wb["description_zh"],
        wb["description_en"],
        wb_market["description_zh"],
        wb_market["description_en"],
    ]
    if any(HOME not in text for text in descriptions):
        raise ValueError(f"Missing {HOME} in public description")
    zh_descriptions = [
        skill["description"],
        claude["description"],
        catalog["metadata"]["description"],
        entry["description"],
        manifests["codex/plugin"]["description"],
        codex["shortDescription"],
        codex["longDescription"],
        manifests["antigravity/plugin"]["description"],
        wb["description"],
        wb["description_zh"],
        wb_market["description_zh"],
        qwen["description"],
        qwen_market["description"],
    ]
    if any(not text.startswith((DESC_FULL, DESC_SHORT)) for text in zh_descriptions):
        raise ValueError(f"Chinese description must start with canonical copy for {PRODUCT_NAME}")
    # WorkBuddy expert card description is capped at 40-50 chars.
    if not expert["displayDescription"]["zh"].startswith(f"{PRODUCT_NAME}："):
        raise ValueError(f"WorkBuddy expert displayDescription.zh must start with {PRODUCT_NAME}：")
    en_descriptions = [
        wb["description_en"],
        expert["description"],
        expert["displayDescription"]["en"],
        agent["description"],
        wb_market["description_en"],
    ]
    if any(not text.startswith(DESC_EN) for text in en_descriptions):
        raise ValueError("English description must start with canonical copy")
    display_names = [
        codex["displayName"],
        manifests["antigravity/plugin"]["displayName"],
        wb["name"],
        wb["name_zh"],
        expert["displayName"]["zh"],
        agent["displayName"]["zh"],
        wb_market["display_name"],
        qwen["display_name_cn"],
        qwen_market["display_name"],
    ]
    if any(name != DISPLAY_NAME for name in display_names):
        raise ValueError(f"Display name must be {DISPLAY_NAME}")
    for path in DISTRIBUTIONS.glob("*/*/README.md"):
        if HOME not in path.read_text(encoding="utf-8"):
            raise ValueError(f"Missing {HOME} in {path}")
    for meta in [skill["metadata"], claude, entry, *(manifests[k] for k in PLUGINS)]:
        if meta["homepage"] != HOME:
            raise ValueError(f"Unexpected homepage for {meta.get('name', 'Skill')}")
    if codex["websiteURL"] != HOME:
        raise ValueError("Unexpected Codex websiteURL")
    authors = [claude["author"], catalog["owner"], *(manifests[k]["author"] for k in PLUGINS)]
    names = {a["name"] for a in authors} | {
        codex["developerName"],
        qwen["provider_name"],
        wb_market["author"],
        qwen_market["author"],
    }
    if names != {COMPANY} or any(a.get("url", "https://krmeow.com") != "https://krmeow.com" for a in authors):
        raise ValueError("Inconsistent publisher")
    for path in [
        ROOT / ".mcp.json",
        DISTRIBUTIONS / "codex/plugin/mcp.json",
        DISTRIBUTIONS / "antigravity/plugin/mcp_config.json",
        DISTRIBUTIONS / "workbuddy/connector/mcp.json",
        DISTRIBUTIONS / "qwenwork/connector/.mcp.json",
    ]:
        servers = json.loads(path.read_bytes())["mcpServers"]
        if set(servers) != {"mica"} or servers["mica"]["url"] != MCP_URL:
            raise ValueError(f"Unexpected MCP endpoint in {path}")
    if wb["server_auth"]["data"]["mcp_oauth"]["server_url"] != MCP_URL:
        raise ValueError("Unexpected WorkBuddy OAuth endpoint")
    return current
