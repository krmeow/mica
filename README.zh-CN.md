# Mica Skill（米卡官方公众号技能）

[米卡（Mica）](https://mica.krmeow.com) 官方微信公众号写作、排版、传图、AI 生图、草稿与发布 Skill 及多平台分发仓库，由 **科秒智创（杭州）科技有限公司** 维护。

## 安装

### 通用 CLI（Claude Code、Codex、Cursor 等）

```bash
npx skills add krmeow/mica-skill --skill mica-gzh
```

加 `-g` 可全局安装。

### Codex / ChatGPT 桌面端插件市场（推荐，一键安装）

在「插件 → 添加 → 添加插件市场」里直接填 `krmeow/mica-skill`，添加后一键安装 **米卡 Mica**；或用 CLI：

```bash
codex plugin marketplace add krmeow/mica-skill
codex plugin add mica@krmeow-mica-skill
codex mcp login mica --scopes mcp
```

### Claude Code 插件市场

```bash
/plugin marketplace add krmeow/mica-skill
/plugin install mica-gzh@krmeow-mica-skill
```

### 各平台分发包

- **WorkBuddy 专家（人设 + 内置 OAuth MCP + Skill）**：见 [distributions/workbuddy/mica-expert](distributions/workbuddy/mica-expert/README.md)
- **WorkBuddy 连接器（MCP OAuth + Skill）**：见 [distributions/workbuddy/mica](distributions/workbuddy/mica/README.md)
- **WorkBuddy 独立技能包**：见 [distributions/workbuddy/mica-skill](distributions/workbuddy/mica-skill/README.md)
- **OpenAI Codex 插件（OAuth MCP + Skill）**：见 [distributions/codex/mica](distributions/codex/mica/README.md)

## 目录结构

```text
mica-skill/
├── .claude-plugin/
│   └── marketplace.json            # Claude Code 插件市场清单
├── skills/
│   └── mica-gzh/                   # 唯一真源（遵循 agentskills.io 开放标准）
│       ├── SKILL.md
│       ├── assets/
│       ├── references/
│       └── scripts/
└── distributions/
    ├── workbuddy/
    │   ├── mica/                   # WorkBuddy 连接器薄壳与打包脚本
    │   ├── mica-skill/             # WorkBuddy 技能市场薄壳与打包脚本
    │   └── mica-expert/            # WorkBuddy 专家薄壳与打包脚本
    └── codex/
        └── mica/                   # Codex 插件薄壳与打包脚本
```

## 开源许可

[MIT](LICENSE) © 2026 科秒智创（杭州）科技有限公司
