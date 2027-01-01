# Mica Skill Repository Rules

- **官网地址必带**：所有面向用户的米卡（Mica）Skill、连接器、插件、专家与市场描述（含 `skills/mica-gzh/SKILL.md`、`distributions/{codex,workbuddy,qwenwork}/`、`.claude-plugin/marketplace.json` 及各开放平台表单）都应在简介/描述中明确带上官网地址 `https://mica.krmeow.com`（例如 `使用前请前往米卡官网绑定公众号：https://mica.krmeow.com` 或 `官网与配置教程：https://mica.krmeow.com`），并在有 `homepage` / `websiteURL` 等独立字段时一并填写。
- **展示名与标准首句**：插件、连接器、专家、技能及插件市场的中文展示名称统一为 `米卡`；中文描述第一句统一使用标准版（`米卡Mica微信公众号AI助手是面向创作者与团队的微信公众号 AI 助手：让 AI 写文章、自动生成配图并排版，一键存进公众号草稿箱，发布由你确认。官网：https://mica.krmeow.com`）或短版（`米卡Mica微信公众号AI助手：让 AI 写微信公众号文章，自动配图排版，一键存进草稿箱。官网 https://mica.krmeow.com`）；英文描述统一以 `Mica is an AI assistant for WeChat Official Accounts: it writes articles, generates images, formats layout, and saves drafts to your Official Account. https://mica.krmeow.com` 开头。
- **对外主体与端点**：对外展示与开源仓库统一使用「科秒智创（杭州）科技有限公司」；远程 MCP 端点为 `https://mica-api.krmeow.com/mcp`。
- **Codex 仓库同步**：修改 `skills/mica-gzh/`、`distributions/codex/plugin/`、`distributions/codex/mica/`、`assets/brand/icon.png` 或影响 Codex 产物的构建逻辑后，执行 `uv run distributions/codex/mica/build.py --sync-repo --check-repo` 保持 `plugins/mica/` 与构建产物一致。
