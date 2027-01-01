# 米卡Mica公众号AI助手

Mica is an AI assistant for WeChat Official Accounts: it writes articles, generates images, formats layout, and saves drafts to your Official Account. https://mica.krmeow.com

Official WeChat Official Account publishing skill and multi-platform distribution bundles for [米卡Mica公众号AI助手](https://mica.krmeow.com), maintained by **科秒智创（杭州）科技有限公司**.

**简体中文** 说明见 [README.zh-CN.md](README.zh-CN.md)。

## Install

### skills CLI (Claude Code, Codex, Cursor, etc.)

```bash
npx skills add krmeow/mica --skill mica-gzh
```

Add `-g` to install globally.

### Codex / ChatGPT Desktop Plugin Marketplace (1-click)

Add marketplace `krmeow/mica`, then install **米卡Mica公众号AI助手**:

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

Download `mica-antigravity-plugin-v*.zip` from Releases and extract the included `mica/` folder into `~/.gemini/config/plugins/` (see [distributions/antigravity/plugin](distributions/antigravity/plugin/README.md)).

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
├── assets/brand/                  # Shared icons
├── tools/                         # Build, version and validation commands
├── tests/                         # Installation and release regression tests
└── distributions/                 # Platform manifests and onboarding
    ├── antigravity/plugin/
    ├── codex/plugin/
    ├── qwenwork/{connector,skill}/
    └── workbuddy/{connector,expert,skill}/
```

## License

[MIT](LICENSE) © 2026 科秒智创（杭州）科技有限公司

[Privacy](https://mica.krmeow.com/privacy)
