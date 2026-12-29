# Mica

Official WeChat Official Account publishing skill and multi-platform distribution bundles for [米卡 (Mica)](https://mica.krmeow.com), maintained by **科秒智创（杭州）科技有限公司**.

**简体中文** 说明见 [README.zh-CN.md](README.zh-CN.md)。

## Install

### skills CLI (Claude Code, Codex, Cursor, etc.)

```bash
npx skills add krmeow/mica --skill mica-gzh
```

Add `-g` to install globally.

### Codex / ChatGPT Desktop Plugin Marketplace (1-click)

Add marketplace `krmeow/mica`, then install **米卡 Mica**:

```bash
codex plugin marketplace add krmeow/mica
codex plugin add mica@krmeow-mica
codex mcp login mica --scopes mcp
```

### Claude Code Plugin Marketplace

```bash
/plugin marketplace add krmeow/mica
/plugin install mica-gzh@krmeow-mica
```

### Google Antigravity Plugin

Download `mica-antigravity-plugin-v*.zip` from Releases and extract it to `~/.gemini/config/plugins/mica/` (see [distributions/antigravity/mica](distributions/antigravity/mica/README.md)).

## Layout

See [distributions/README.md](distributions/README.md) for the full file specification matrix across all 9 distribution artifacts (manifests, MCP configs, icons, build scripts, workflows, and release tags).

```text
mica/
├── .claude-plugin/
│   ├── plugin.json                 # Claude Code plugin manifest
│   └── marketplace.json            # Claude Code plugin marketplace manifest
├── .agents/plugins/
│   └── marketplace.json            # Codex plugin marketplace manifest
├── plugins/mica/                   # Synced Codex plugin copy
├── skills/
│   └── mica-gzh/                   # Single source of truth (agentskills.io standard)
│       ├── SKILL.md
│       ├── assets/
│       ├── references/
│       └── scripts/
└── distributions/
    ├── README.md                   # Cross-platform artifact & file matrix
    ├── antigravity/mica/           # Google Antigravity plugin (MCP + Skill)
    ├── codex/mica/                 # OpenAI Codex plugin bundle (OAuth MCP + Skill)
    ├── qwenwork/
    │   ├── mica-connector/         # QwenWork Connector bundle
    │   └── mica-skill/             # QwenWork standalone Skill bundle
    └── workbuddy/
        ├── mica/                   # WorkBuddy Connector bundle (MCP OAuth + Skill)
        ├── mica-skill/             # WorkBuddy standalone Skill Market bundle
        └── mica-expert/            # WorkBuddy Expert bundle (Agent + OAuth MCP + Skill)
```

## License

[MIT](LICENSE) © 2026 科秒智创（杭州）科技有限公司
