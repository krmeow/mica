# 米卡多平台产物文件与规范对照

本仓库以 `skills/mica-gzh/` 为唯一真源（遵循 [agentskills.io](https://agentskills.io) 规范），按各平台插件/连接器/市场标准派生出 **9 种分发产物**。本文集中记录每种产物依赖的文件、清单差异、构建脚本、Workflow 与发版 tag，方便维护。

官网：[https://mica.krmeow.com](https://mica.krmeow.com) · 主体：**科秒智创（杭州）科技有限公司**（公司官网：[https://krmeow.com](https://krmeow.com)） · 远程 MCP 端点：`https://mica-api.krmeow.com/mcp`

---

## 总览矩阵

| 产物 | 目标平台 | 清单 / 入口文件 | MCP 配置文件 | 图标文件 | 构建脚本 | 输出产物 | Release Tag 前缀 | Workflow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 通用 Skill | Claude Code / Codex / Cursor 等（`npx skills add`） | `skills/mica-gzh/SKILL.md` | 无（用户自配） | 无 | 无需构建 | 仓库目录 `skills/mica-gzh/` | 无 | 无 |
| Claude Code 插件 | Claude Code / Desktop | `.claude-plugin/plugin.json` + `.claude-plugin/marketplace.json` | 根目录 `.mcp.json` | 无 | 无需构建 | 仓库根直装 | 无 | 无 |
| Codex 插件 | OpenAI Codex / ChatGPT Desktop | `.agents/plugins/marketplace.json` + `distributions/codex/mica/plugin.json`（同步至 `plugins/mica/.codex-plugin/plugin.json`） | `distributions/codex/mica/mcp.json`（包内 `.mcp.json`） | `distributions/codex/mica/icon.png`（包内 `assets/icon.png`） | `uv run distributions/codex/mica/build.py --sync-repo --check-repo` | `dist/mica-codex-plugin-v*.zip` + `plugins/mica/` | `codex-mica-v*` | `codex-mica.yml` |
| Antigravity 插件 | Google Antigravity | `distributions/antigravity/mica/plugin.json` | `distributions/antigravity/mica/mcp_config.json` | 复用 `distributions/workbuddy/mica/icon.svg`（包内 `assets/logo.svg`） | `uv run distributions/antigravity/mica/build.py` | `dist/mica-antigravity-plugin-v*.zip` | `antigravity-mica-v*` | `antigravity-mica.yml` |
| WorkBuddy 连接器 | WorkBuddy | `distributions/workbuddy/mica/connector-meta.json` | `distributions/workbuddy/mica/mcp.json` | `distributions/workbuddy/mica/icon.svg` | `bash distributions/workbuddy/mica/build.sh` | `dist/mica-workbuddy-connector-v*.zip` | `workbuddy-mica-v*` | `workbuddy-mica.yml` |
| WorkBuddy 独立 Skill | WorkBuddy 技能市场 | `distributions/workbuddy/mica-skill/market.yml` | 无（复用连接器） | 无 | `uv run distributions/workbuddy/mica-skill/build.py` | `dist/mica-wechat-publisher-workbuddy-skill-v*.zip` | `workbuddy-mica-skill-v*` | `workbuddy-mica-skill.yml` |
| WorkBuddy 专家 | WorkBuddy 专家市场 | `distributions/workbuddy/mica-expert/plugin.json` + `agents/mica-wechat-expert.md` | 无（声明 `dependencies.connectors: ["mica"]`） | `distributions/workbuddy/mica-expert/avatars/expert.png` | `uv run distributions/workbuddy/mica-expert/build.py` | `dist/mica-wechat-expert-v*.zip` | `workbuddy-mica-expert-v*` | `workbuddy-mica-expert.yml` |
| 千问办公连接器 | 千问办公 | `distributions/qwenwork/mica-connector/connector.json` | `distributions/qwenwork/mica-connector/.mcp.json` | 无 | `uv run distributions/qwenwork/mica-connector/build.py` | `dist/mica-qwenwork-connector-v*.zip` | `qwenwork-mica-v*` | `qwenwork-mica.yml` |
| 千问办公独立 Skill | 千问办公技能市场 | `distributions/qwenwork/mica-skill/market.yml` | 无（复用连接器） | 无 | `uv run distributions/qwenwork/mica-skill/build.py` | `dist/mica-wechat-publisher-qwenwork-skill-v*.zip` | `qwenwork-mica-v*` | `qwenwork-mica.yml` |

---

## 各产物必备文件与特殊差异

### 1. 通用 Skill（真源：`skills/mica-gzh/`）

- 必备：`SKILL.md`、`assets/{article-template,preferences-template}.md`、`references/{themes,tools,troubleshooting}.md`、`scripts/{check_draft,check_html,upload_image}.py`。
- **注意**：下面多个 `build.py` 会通过固定字符串锚点改写这几个文件，修改文案时务必保留这些锚点：
  - `SKILL.md`：`\n## 0.`、`\n## 偏好配置`
  - `references/tools.md`：`端点 \`https`、`所有工具的`
  - `references/troubleshooting.md`：`- **看不到工具**`、`- **还没有可用`、`MCP 没配好。核对地址`

### 2. Claude Code 插件（仓库根）

- 必备：`.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`、`.mcp.json`、`skills/mica-gzh/`。
- `marketplace.json` 中使用 `strict: true` 与 `source: "./"`，MCP 配置放在仓库根目录 `.mcp.json`。
- 升级版本时需同时修改 `.claude-plugin/plugin.json` 的 `version` 与 `.claude-plugin/marketplace.json` 的两处 `version`。

### 3. OpenAI Codex 插件（`distributions/codex/mica/`）

- 源目录：`plugin.json`、`mcp.json`、`onboarding.md`、`icon.png`、`README.md`、`build.py`。
- 包内结构（也是 `plugins/mica/` 的结构）：`.codex-plugin/plugin.json`、`.mcp.json`、`assets/icon.png`、`skills/mica-gzh/`、`LICENSE`。
- 仓库市场清单：`.agents/plugins/marketplace.json`（指向 `./plugins/mica`）。
- **必须同步**：每次改完 `skills/mica-gzh/` 或 `distributions/codex/mica/` 后执行：
  ```bash
  uv run distributions/codex/mica/build.py --sync-repo --check-repo
  ```
  否则 CI（`codex-mica.yml`）会因 `plugins/mica/` 不同步而失败。

### 4. Google Antigravity 插件（`distributions/antigravity/mica/`）

- 源目录：`plugin.json`、`mcp_config.json`、`onboarding.md`、`README.md`、`build.py`（图标直接复用 `distributions/workbuddy/mica/icon.svg`）。
- 包内结构（解压至 `~/.gemini/config/plugins/mica/`）：`plugin.json`、`mcp_config.json`、`assets/logo.svg`、`skills/mica-gzh/`、`README.md`、`LICENSE`。
- **平台硬约束**：
  - MCP 配置文件名必须是 **`mcp_config.json`**（不是 `.mcp.json`），远程地址字段用 **`url`**（只支持 Streamable HTTP）。
  - `plugin.json` 只能使用官方文档允许的顶层字段（`name`、`displayName`、`version`、`description`、`logo`、`suggestedPrompts`、`author`、`homepage`、`repository`、`disabled`）；未知字段会被加载器静默丢弃，`build.py` 会直接报错拦截。
  - `logo` 必须是相对路径（不能是 URL 或绝对路径）；`suggestedPrompts` 推荐 3 条（超过 3 条会被忽略）。

### 5. WorkBuddy 三种产物（`distributions/workbuddy/`）

- **`mica/`（连接器）**：`connector-meta.json`、`mcp.json`、`icon.svg`、`README.md`、`build.sh`。`connector-meta.json` 通过 `server_auth.auth_type = "mcp_oauth"` 声明 OAuth 端点和 `mcp` scope，打包时会完整拷贝 `skills/mica-gzh/`。
- **`mica-skill/`（独立 Skill）**：`market.yml`、`onboarding.md`、`README.md`、`build.py`。打包时把 `skills/mica-gzh/SKILL.md` 中的 `assets/` 引用改写为 `templates/`，并限制压缩包 < 3 MB。
- **`mica-expert/`（专家）**：`plugin.json`、`agents/mica-wechat-expert.md`、`avatars/expert.png`、`README.md`、`build.py`。依赖已上架的 `mica` 连接器（`dependencies.connectors: ["mica"]`），同时内嵌 `skills/mica-gzh/`。

### 6. 千问办公两种产物（`distributions/qwenwork/`）

- **`mica-connector/`（连接器）**：`connector.json`、`.mcp.json`、`README.md`、`build.py`。只打包连接器清单与 MCP 配置。
- **`mica-skill/`（独立 Skill）**：`market.yml`、`onboarding.md`、`README.md`、`build.py`。打包时替换 `## 0.` 引导为千问办公版，限制压缩包 < 50 MB。

> **注意**：`qwenwork-mica.yml` 会同时构建连接器与独立 Skill 两个 zip；但 `release` job 会按 tag `qwenwork-mica-v*` 上传匹配版本的 zip。

---

## 统一规则与发版检查清单

1. **官网与主体**：所有对外描述 / `description` / `README` 必须包含米卡官网 `https://mica.krmeow.com`，产品的 `homepage` / `websiteURL` 填入 `https://mica.krmeow.com`；主体统一写「科秒智创（杭州）科技有限公司」，对应的 `author.url` / `owner.url` 填入公司官网 `https://krmeow.com`；远程 MCP 地址统一为 `https://mica-api.krmeow.com/mcp`。
2. **改动 `skills/mica-gzh/` 后**：
   - 更新 `skills/mica-gzh/SKILL.md` 的 `metadata.version`；
   - 按需同步各产物清单版本号（`.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`、`distributions/codex/mica/plugin.json`、`distributions/antigravity/mica/plugin.json`、`distributions/workbuddy/mica-expert/plugin.json`；连接器元信息未变时可保持原版本）；
   - 本地跑一遍构建校验：
     ```bash
     uv run distributions/codex/mica/build.py --sync-repo --check-repo
     uv run distributions/antigravity/mica/build.py
     uv run distributions/qwenwork/mica-skill/build.py
     uv run distributions/workbuddy/mica-skill/build.py
     uv run distributions/workbuddy/mica-expert/build.py
     ```
   - **聚合发版（推荐）**：推送 `v<version>` tag（如 `v1.1.0`）触发 `release-all.yml`，自动构建全部 7 个 `.zip` 产物并挂载到同一个 GitHub Release（带平台对照表）。
   - **单端补发**：如需单独发布某个平台产物，仍可按分端 tag 触发对应 workflow：
     - `codex-mica-v<version>`
     - `antigravity-mica-v<version>`
     - `qwenwork-mica-v<version>`
     - `workbuddy-mica-skill-v<version>`
     - `workbuddy-mica-expert-v<version>`
     - `workbuddy-mica-v<version>`（仅连接器本身改动时）
