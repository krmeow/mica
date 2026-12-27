# Mica Skill

Official WeChat Official Account publishing skill and multi-platform distribution bundles for [米卡 (Mica)](https://mica.krmeow.com), maintained by **科秒智创（杭州）科技有限公司**.

**简体中文** 说明见 [README.zh-CN.md](README.zh-CN.md)。

## Install

### skills CLI (Claude Code, Codex, Cursor, etc.)

```bash
npx skills add krmeow/mica-skill --skill mica-gzh
```

Add `-g` to install globally.

### Codex / ChatGPT Desktop Plugin Marketplace (1-click)

Add marketplace `krmeow/mica-skill`, then install **米卡 Mica**:

```bash
codex plugin marketplace add krmeow/mica-skill
codex plugin add mica@krmeow-mica-skill
codex mcp login mica --scopes mcp
```

### Claude Code Plugin Marketplace

```bash
/plugin marketplace add krmeow/mica-skill
/plugin install mica-gzh@krmeow-mica-skill
```

## Layout

```text
mica-skill/
├── .claude-plugin/
│   └── marketplace.json            # Claude Code plugin marketplace manifest
├── skills/
│   └── mica-gzh/                   # Single source of truth (agentskills.io standard)
│       ├── SKILL.md
│       ├── assets/
│       ├── references/
│       └── scripts/
└── distributions/
    ├── workbuddy/
    │   ├── mica/                   # WorkBuddy Connector bundle (MCP OAuth + Skill)
    │   ├── mica-skill/             # WorkBuddy standalone Skill Market bundle
    │   └── mica-expert/            # WorkBuddy Expert bundle (Agent + OAuth MCP + Skill)
    └── codex/
        └── mica/                   # OpenAI Codex plugin bundle (OAuth MCP + Skill)
```

## License

[MIT](LICENSE) © 2026 科秒智创（杭州）科技有限公司
