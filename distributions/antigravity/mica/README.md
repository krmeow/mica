# 米卡 Mica · Google Antigravity 插件

Google Antigravity 原生插件包，将远程 MCP 服务（`https://mica-api.krmeow.com/mcp`，Streamable HTTP）与 `mica-gzh` 微信公众号发布技能打包为统一单元。

官网与绑定指南：[https://mica.krmeow.com](https://mica.krmeow.com)（由 **科秒智创（杭州）科技有限公司** 维护）。

## 安装方式

### 本地安装（解压 Release 包）

将构建产物 `mica-antigravity-plugin-v<version>.zip` 解压到 Antigravity 插件目录：

- macOS / Linux：`~/.gemini/config/plugins/mica/`
- Windows：`%USERPROFILE%\.gemini\config\plugins\mica\`

确保目录内直接包含 `plugin.json`、`mcp_config.json`、`assets/logo.svg` 与 `skills/mica-gzh/SKILL.md`。如 UI 未立即刷新列表，重启 Antigravity 即可在 **Customizations / Plugins** 中看到并管理「米卡 Mica」。

### 使用前准备

1. 前往 [https://mica.krmeow.com](https://mica.krmeow.com) 注册并登录控制台。
2. 在「公众号管理」点击 **扫码绑定公众号**，用公众号管理员微信扫码并授予 **素材管理** 权限（需通过接口发布时同时勾选 **群发与通知**）。
3. 启用本插件后，在 Antigravity 中完成 `mica` MCP 连接授权（若走 OAuth，请确认回调地址已加入米卡后台 OAuth 白名单）。

## 本地构建与校验

```bash
uv run distributions/antigravity/mica/build.py
```

输出产物：`dist/mica-antigravity-plugin-v<version>.zip`。
