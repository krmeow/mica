# 米卡 · WorkBuddy 专家包（Mica WeChat Expert）

官网与配置教程：[https://mica.krmeow.com](https://mica.krmeow.com)

基于仓库共享技能 [`skills/mica-gzh`](../../../skills/mica-gzh/) 和已上架的 WorkBuddy 官方连接器 `mica`（`dependencies.connectors: ["mica"]`）打包的 WorkBuddy 专家。

用户在专家市场点击「召唤专家」后，WorkBuddy 会自动引导用户连接已上架的 **米卡** 连接器（OAuth 2.1 动态注册），连接完成即可直接进行选题、撰稿、多主题排版、传图/AI 生图、草稿管理与确认后发布。

## 构建

```bash
uv run tools/build.py workbuddy/expert
```

输出产物：`dist/mica-wechat-expert-v<version>.zip`。

## 发版

推送 `workbuddy-mica-expert-v<version>` tag 会由 GitHub Actions 自动校验、打包并发布 GitHub Release。
