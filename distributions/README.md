# 米卡多平台产物文件与规范对照

本仓库以 `skills/mica-gzh/` 为唯一真源（遵循 [agentskills.io](https://agentskills.io) 规范），按各平台插件/连接器/市场标准派生出 **9 种分发产物**。本文集中记录每种产物依赖的文件、清单差异、构建脚本、Workflow 与发版 tag，方便维护。

官网：[https://mica.krmeow.com](https://mica.krmeow.com) · 主体：**科秒智创（杭州）科技有限公司**（公司官网：[https://krmeow.com](https://krmeow.com)） · 远程 MCP 端点：`https://mica-api.krmeow.com/mcp`

---

## 总览矩阵

| 产物 | 目标平台 | 清单 / 入口文件 | MCP 配置文件 | 图标文件 | 构建脚本 | 输出产物 | Release Tag 前缀 | Workflow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 通用 Skill | Claude Code / Codex / Cursor 等（`npx skills add`） | `skills/mica-gzh/SKILL.md` | 无（用户自配） | 无 | 无需构建 | 仓库目录 `skills/mica-gzh/` | 无 | 无 |
| Claude Code 插件 | Claude Code / Desktop | `.claude-plugin/plugin.json` + `.claude-plugin/marketplace.json` | 根目录 `.mcp.json` | `.claude-plugin/icon.png` | 无需构建 | 仓库根直装 | 无 | 无 |
| Codex 插件 | OpenAI Codex / ChatGPT Desktop | `.agents/plugins/marketplace.json` + `distributions/codex/plugin/plugin.json`（同步至 `plugins/mica/.codex-plugin/plugin.json`） | `distributions/codex/plugin/mcp.json`（包内 `.mcp.json`） | `assets/brand/icon.png`（包内 `assets/icon.png`） | `uv run tools/build.py codex/plugin --sync-repo --check-repo` | `dist/mica-codex-plugin-v*.zip` + `plugins/mica/` | `codex-mica-v*` | `codex-mica.yml` |
| Antigravity 插件 | Google Antigravity | `distributions/antigravity/plugin/plugin.json` | `distributions/antigravity/plugin/mcp_config.json` | 复用 `assets/brand/icon.svg`（包内 `assets/logo.svg`） | `uv run tools/build.py antigravity/plugin` | `dist/mica-antigravity-plugin-v*.zip` | `antigravity-mica-v*` | `antigravity-mica.yml` |
| WorkBuddy 连接器 | WorkBuddy | `distributions/workbuddy/connector/connector-meta.json` | `distributions/workbuddy/connector/mcp.json` | `assets/brand/icon.svg` | `uv run tools/build.py workbuddy/connector` | `dist/mica-workbuddy-connector-v*.zip` | `workbuddy-mica-v*` | `workbuddy-mica.yml` |
| WorkBuddy 独立 Skill | WorkBuddy 技能市场 | `distributions/workbuddy/skill/market.yml` | 无（复用连接器） | 无 | `uv run tools/build.py workbuddy/skill` | `dist/mica-wechat-publisher-workbuddy-skill-v*.zip` | `workbuddy-mica-skill-v*` | `workbuddy-mica-skill.yml` |
| WorkBuddy 专家 | WorkBuddy 专家市场 | `distributions/workbuddy/expert/plugin.json` + `agents/mica-wechat-expert.md` | 无（声明 `dependencies.connectors: ["mica"]`） | `distributions/workbuddy/expert/avatars/expert.png` | `uv run tools/build.py workbuddy/expert` | `dist/mica-wechat-expert-v*.zip` | `workbuddy-mica-expert-v*` | `workbuddy-mica-expert.yml` |
| 千问办公连接器 | 千问办公 | `distributions/qwenwork/connector/connector.json` | `distributions/qwenwork/connector/.mcp.json` | `assets/brand/icon.png`（包内 `assets/icon.png`） | `uv run tools/build.py qwenwork/connector` | `dist/mica-qwenwork-connector-v*.zip` | `qwenwork-mica-v*` | `qwenwork-mica.yml` |
| 千问办公独立 Skill | 千问办公技能市场 | `distributions/qwenwork/skill/market.yml` | 无（复用连接器） | 无 | `uv run tools/build.py qwenwork/skill` | `dist/mica-wechat-publisher-qwenwork-skill-v*.zip` | `qwenwork-mica-v*` | `qwenwork-mica.yml` |

---

## 各产物必备文件与特殊差异

### 1. 通用 Skill（真源：`skills/mica-gzh/`）

- 必备：`SKILL.md`、`assets/{article-template,preferences-template}.md`、`references/{themes,tools,troubleshooting}.md`、`scripts/{check_draft,check_html,upload_image}.py`。
- 在 `SKILL.md`、`references/tools.md` 与 `references/troubleshooting.md` 中保留成对的 `<!-- mica:区块名:start -->` 和 `<!-- mica:区块名:end -->`。构建时会替换接入文案并移除标记。标题与普通文案可自由编辑。
- 新资源需先纳入 Git 跟踪，再核对 `tools/mica_build/resources.py` 的允许列表与 `tests/test_packages.py` 中的文件清单。

### 2. Claude Code 插件（仓库根）

- 必备：`.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json`、`.mcp.json`、`skills/mica-gzh/`。
- `marketplace.json` 中使用 `strict: true` 与 `source: "./"`，MCP 配置放在仓库根目录 `.mcp.json`。
- 升级版本时需同时修改 `.claude-plugin/plugin.json` 的 `version` 与 `.claude-plugin/marketplace.json` 的两处 `version`。

### 3. OpenAI Codex 插件（`distributions/codex/plugin/`）

- 源目录：`plugin.json`、`mcp.json`、`onboarding.md`、`README.md`。
- 包内结构（也是 `plugins/mica/` 的结构）：`.codex-plugin/plugin.json`、`.mcp.json`、`assets/icon.png`、`skills/mica-gzh/`、`LICENSE`。
- 仓库市场清单：`.agents/plugins/marketplace.json`（指向 `./plugins/mica`）。
- **必须同步**：每次改完 `skills/mica-gzh/` 或 `distributions/codex/plugin/` 后执行：
  ```bash
  uv run tools/build.py codex/plugin --sync-repo --check-repo
  ```
  否则 CI（`codex-mica.yml`）会因 `plugins/mica/` 不同步而失败。

### 4. Google Antigravity 插件（`distributions/antigravity/plugin/`）

- 源目录：`plugin.json`、`mcp_config.json`、`onboarding.md`、`README.md`（图标直接复用 `assets/brand/icon.svg`）。
- 包内结构（解压至 `~/.gemini/config/plugins/mica/`）：`plugin.json`、`mcp_config.json`、`assets/logo.svg`、`skills/mica-gzh/`、`README.md`、`LICENSE`。
- **平台硬约束**：
  - MCP 配置文件名必须是 **`mcp_config.json`**（不是 `.mcp.json`），远程地址字段用 **`url`**（只支持 Streamable HTTP）。
  - `plugin.json` 只能使用官方文档允许的顶层字段（`name`、`displayName`、`version`、`description`、`logo`、`suggestedPrompts`、`author`、`homepage`、`repository`、`disabled`）；未知字段会被加载器静默丢弃，`build.py` 会直接报错拦截。
  - `logo` 必须是相对路径（不能是 URL 或绝对路径）；`suggestedPrompts` 推荐 3 条（超过 3 条会被忽略）。

### 5. WorkBuddy 三种产物（`distributions/workbuddy/`）

- **`connector/`（连接器）**：`connector-meta.json`、`mcp.json`、`README.md`。`connector-meta.json` 通过 `server_auth.auth_type = "mcp_oauth"` 声明 OAuth 端点和 `mcp` scope，打包时会嵌入经过校验的 `skills/mica-gzh/`。
- **`skill/`（独立 Skill）**：`market.yml`、`onboarding.md`、`README.md`。打包时把 `skills/mica-gzh/SKILL.md` 中的 `assets/` 引用改写为 `templates/`，并限制压缩包 < 3 MB。
- **`expert/`（专家）**：`plugin.json`、`agents/mica-wechat-expert.md`、`avatars/expert.png`、`README.md`。依赖已上架的 `mica` 连接器（`dependencies.connectors: ["mica"]`），同时内嵌 `skills/mica-gzh/`。

### 6. 千问办公两种产物（`distributions/qwenwork/`）

- **`connector/`（连接器）**：`connector.json`、`.mcp.json`、`README.md`。打包连接器清单、MCP 配置与 `assets/icon.png`。
- **`skill/`（独立 Skill）**：`market.yml`、`onboarding.md`、`README.md`。打包时替换接入说明为千问办公版，限制压缩包 < 50 MB。

> **注意**：`qwenwork-mica.yml` 会同时构建连接器与独立 Skill 两个 zip；发布任务会按 tag `qwenwork-mica-v*` 同时上传两个独立版本的 zip。

---

## 日常维护与发版

在仓库根目录用 Git 和 uv 运行以下命令。Python 依赖锁定在 `uv.lock`。构建脚本只从 Git 跟踪的 Skill 文件中读取资源，并使用当前工作区的内容。

```bash
uv run tools/build.py all --check-repo
uv run tools/build.py workbuddy
uv run tools/build.py qwenwork/connector
uv run tools/validate.py
uv run pytest -q
```

- `tools/build.py` 支持 `all`、平台名及矩阵中的 `平台/类型`。每次只替换所选产物的 ZIP。原有 `distributions/*/mica*/build.py` 和 WorkBuddy 的 `build.sh` 继续可用，均通过 uv 调用统一入口。
- `plugins/mica/` 是提交到 Git 的 Codex 安装副本。修改共享 Skill、Codex 配置、图标、许可证或打包逻辑后，执行 `uv run distributions/codex/mica/build.py --sync-repo --check-repo` 并审查副本差异。CI 只校验，发现不同步时失败。
- `tools/validate.py` 检查市场入口、版本、官网、主体、标准名称与首句、MCP 端点和 Codex 副本。所有对外简介和分发说明都应包含 https://mica.krmeow.com ，主体为科秒智创（杭州）科技有限公司，远程 MCP 端点为 `https://mica-api.krmeow.com/mcp`。
- `tests/` 在临时仓库中运行全部旧命令和新命令，核对各平台包结构，并测试版本更新与 Tag 校验。

### 版本管理

以下命令仅修改本地文件，不创建 Git 标签。版本号使用 `X.Y.Z`。

```bash
# 更新主版本、Claude 两份清单、Codex、Antigravity 和 WorkBuddy 专家
uv run tools/version.py 1.2.0

# 单独更新连接器
uv run tools/version.py 1.0.4 --target workbuddy/connector
uv run tools/version.py 1.0.2 --target qwenwork/connector
```

两种独立 Skill 自动继承 `skills/mica-gzh/SKILL.md` 中的主版本。连接器独立维护。单端补发也可用 `--target codex/plugin`、`--target antigravity/plugin` 或 `--target workbuddy/expert` 更新对应清单。涉及共享 Skill 或 Codex 清单的版本更新会自动同步 Codex 安装副本。

### 发布

- 聚合发布仍使用 `v<主版本>`，将 7 个 ZIP 放在同一个 GitHub Release 中。手动运行 `release-all.yml` 时留空 Tag 仅构建，填写已有 Tag 会检出该 Tag 的源码并补发。历史版本沿用该版本的构建脚本。
- 单平台 Tag、工作流入口与产物名称见上表。六个入口复用 `package.yml`。千问 Tag 可匹配连接器或技能版本，两个包一起上传。其他平台的 Tag 须匹配对应产物版本。手动运行单平台工作流仅生成构建产物。
- 提交前可用 `uv run tools/validate.py --tag v1.2.0` 或 `uv run tools/validate.py --target workbuddy/connector --tag workbuddy-mica-v1.0.4` 核对计划发布的版本。
