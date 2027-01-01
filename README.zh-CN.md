# 米卡Mica公众号AI助手

米卡Mica公众号AI助手是面向创作者与团队的微信公众号 AI 助手：让 AI 写文章、自动生成配图并排版，一键存进公众号草稿箱，发布由你确认。官网：https://mica.krmeow.com

官方微信公众号写作、排版、传图、AI 生图、草稿与发布 Skill 及多平台分发仓库，由 **科秒智创（杭州）科技有限公司** 维护。

## 安装

### 通用 CLI（Claude Code、Codex、Cursor 等）

```bash
npx skills add krmeow/mica --skill mica-gzh
```

加 `-g` 可全局安装。

### Codex / ChatGPT 桌面端插件市场（推荐，一键安装）

在「插件 → 添加 → 添加插件市场」里直接填 `krmeow/mica`，添加后一键安装 **米卡Mica公众号AI助手**；或用 CLI：

```bash
codex plugin marketplace add krmeow/mica
codex plugin add mica@krmeow-mica
codex mcp login mica --scopes mcp
```

### Claude Code 插件市场

```bash
/plugin marketplace add krmeow/mica
/plugin install mica-gzh@krmeow-mica
```

### 各平台分发包

- **WorkBuddy 专家（人设 + 依赖已上架的米卡连接器 + Skill）**：见 [distributions/workbuddy/expert](distributions/workbuddy/expert/README.md)
- **WorkBuddy 连接器（MCP OAuth + Skill）**：见 [distributions/workbuddy/connector](distributions/workbuddy/connector/README.md)
- **WorkBuddy 独立技能包**：见 [distributions/workbuddy/skill](distributions/workbuddy/skill/README.md)
- **Google Antigravity 插件（Streamable HTTP MCP + Skill）**：见 [distributions/antigravity/plugin](distributions/antigravity/plugin/README.md)
- **OpenAI Codex 插件（OAuth MCP + Skill）**：见 [distributions/codex/plugin](distributions/codex/plugin/README.md)
- **千问办公**：[连接器](distributions/qwenwork/connector/README.md) 和 [独立技能](distributions/qwenwork/skill/README.md)
- **各产物需要用到哪些文件？** 见完整对照文档：[distributions/README.md](distributions/README.md)（涵盖清单差异、MCP 文件名、图标、构建脚本与发版 tag）。

## 目录结构

```text
mica/
├── .claude-plugin/
│   ├── plugin.json                 # Claude Code 插件清单
│   └── marketplace.json            # Claude Code 插件市场清单
├── .agents/plugins/
│   └── marketplace.json            # Codex 插件市场清单
├── plugins/mica/                   # Codex 插件同步副本
├── skills/
│   └── mica-gzh/                   # 唯一真源（遵循 agentskills.io 开放标准）
│       ├── SKILL.md
│       ├── assets/
│       ├── references/
│       └── scripts/
├── assets/brand/                  # 公共图标
├── tools/                         # 构建、版本管理与校验
├── tests/                         # 安装结构与发布回归测试
└── distributions/                 # 平台配置与接入说明
    ├── antigravity/plugin/
    ├── codex/plugin/
    ├── qwenwork/{connector,skill}/
    └── workbuddy/{connector,expert,skill}/
```

## 开源许可

[MIT](LICENSE) © 2026 科秒智创（杭州）科技有限公司

[隐私政策](https://mica.krmeow.com/privacy)
