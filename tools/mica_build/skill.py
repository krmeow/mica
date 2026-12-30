"""Render the same reviewed resources for all six packages embedding a Skill."""

import re

import yaml

from .resources import ROOT, SOURCE, collect

TOOLS = "references/tools.md"
HELP = "references/troubleshooting.md"
BLOCKS = {
    "onboarding": "SKILL.md",
    "transport": TOOLS,
    "manual": HELP,
    "auth": HELP,
}
PLUGIN_TEXT = {
    "codex": (
        "使用本插件已授权的米卡 MCP 连接。",
        "- 若工具不可见或提示未授权，请检查米卡插件是否启用，重新连接并完成 OAuth 授权，再用 `list_themes` 验证。\n",
    ),
    "antigravity": (
        "使用本插件已授权的米卡 MCP 连接（`https://mica-api.krmeow.com/mcp`）。",
        "- 若工具不可见或提示未授权，请检查 Antigravity 中 `mica` 插件是否已启用、MCP 服务是否正常连接，再用 `list_accounts` 或 `list_themes` 验证。\n",
    ),
}


def block(text, key, replacement=None, prefix=""):
    # Standalone markers consume their own newline. Inline markers have none.
    start = f"<!-- mica:{key}:start -->"
    end = f"<!-- mica:{key}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(end) < text.index(start):
        raise ValueError(f"Expected one ordered marker pair for {key}")
    before, rest = text.split(start)
    default, after = rest.split(end)
    content = default.removeprefix("\n") if replacement is None else replacement
    return before + prefix + content + after.removeprefix("\n")


def render(target):
    platform, kind = target.split("/")
    files = collect()
    replacements = {}
    prefix = ""
    if kind in ("plugin", "skill"):
        intro = (ROOT / "distributions" / target / "onboarding.md").read_text(encoding="utf-8")
        replacements["onboarding"] = intro.rstrip() + "\n" if kind == "plugin" else intro
    if kind == "plugin":
        replacements["transport"], replacements["auth"] = PLUGIN_TEXT[platform]
    elif kind == "skill":
        label = "米卡连接器" + ("（Server Key: mica）" if platform == "qwenwork" else "")
        prefix = f"优先使用已授权的{label}。仅手动配置时使用"
        replacements["manual"] = f"先检查{label}是否已启用并授权。手动配置 MCP 时核对地址"

    for key, path in BLOCKS.items():
        files[path] = block(files[path], key, replacements.get(key), prefix if key == "transport" else "")
    if any("<!-- mica:" in text for text in files.values()):
        raise ValueError("Unresolved Skill adaptation marker")
    _, header, body = files["SKILL.md"].split("---\n", 2)
    meta = yaml.safe_load(header)
    if meta["name"] != SOURCE.name or not meta["description"].strip():
        raise ValueError("Invalid Skill metadata")
    if kind == "skill":
        meta = market_metadata(platform, meta)
        header = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False, width=500)
        if platform == "workbuddy":
            files = {p.replace("assets/", "templates/"): v for p, v in files.items()}
            body = body.replace("assets/", "templates/")
        files["SKILL.md"] = f"---\n{header}---\n{body}"
    for ref in re.findall(r"(?:assets|templates|scripts|references)/[\w./-]+\.(?:md|py)", files["SKILL.md"]):
        if ref not in files:
            raise ValueError(f"Missing Skill resource: {ref}")
    return meta, {p: text.encode() for p, text in files.items()}


def bundled(target, root=""):
    _, files = render(target)
    return {f"{root}skills/mica-gzh/{p}": data for p, data in files.items()}


def market_metadata(platform, source):
    market = yaml.safe_load((ROOT / "distributions" / platform / "skill/market.yml").read_bytes())
    version = source["metadata"]["version"]
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", market["name"]):
        raise ValueError("Invalid market Skill name")
    if platform == "workbuddy":
        fields = (
            "name",
            "display_name",
            "display_name_en",
            "description",
            "description_zh",
            "description_en",
            "examples_zh",
            "examples_en",
            "version",
            "author",
        )
        market["description"] = source["description"]
    else:
        fields = ("name", "display_name", "description", "author", "version", "initial_prompt")
        market["description"] = market.get("description") or source["description"]
    market["version"] = version
    for field in fields:
        value = market[field]
        items = value if field.startswith("examples_") else [value]
        if (
            not isinstance(items, list)
            or not items
            or not all(isinstance(x, str) and x.strip() for x in items)
        ):
            raise ValueError(f"Invalid market field: {field}")
    return {key: market[key] for key in fields}
