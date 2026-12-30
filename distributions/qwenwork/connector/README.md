# 千问办公连接器包（米卡 / Mica）

官网与配置教程：[https://mica.krmeow.com](https://mica.krmeow.com)

本目录生成可直接导入千问办公开放平台（`https://open.qwenwork.cn/publish?type=connector`）的连接器配置包。

## 打包命令

```bash
uv run tools/build.py qwenwork/connector
```

产物输出至 `dist/mica-qwenwork-connector-v<version>.zip`（含 `connector.json`、`.mcp.json`、`assets/icon.png`）。

## 接入前置条件

- 米卡后台 `/console/admin/oauth-hosts` 已启用 `*.qwenwork.cn`（Web 回调 `https://nango.qwenwork.cn/oauth/callback`）。
- 米卡后端已精确放行桌面端回调 `qwenwork-cn://mcp-oauth`。
- 提审时需额外准备功能截图、含授权流程的操作录屏及对应会话 ID。
