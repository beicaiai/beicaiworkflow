---
name: analyzer-companion
description: Anything Analyzer 抓包旁路增强。仅当 01 侦察阶段目标为「网络行为依赖型」（API 协议、签名流程、token 流转、服务端逻辑、App/小程序流量）且已有授权时使用。提供 CDP/MITM 双通道、Session 模型、AI 分析模式与排障。配合 workflow 使用；静态逆向不需要本 skill。
source: 本项目融合 github.com/reason-machines/trending-skills/anything-analyzer-cdp（工具上游 github.com/MouseWW/anything-analyzer）
---

# Anything Analyzer 抓包旁路增强（companion）

> 融合来源：`reason-machines/trending-skills/skills/anything-analyzer-cdp/SKILL.md`（ara.so）。本工具是 Electron GUI 应用，**不自动注册 MCP server**；是可选旁路，不是主干。官方仓库：`MouseWW/anything-analyzer`。

## 何时加载（严格门槛）

只有当目标符合以下**任一**条，才加载本 skill：

- 目标核心逻辑在服务端，客户端只是壳。
- 要还原签名流程、加密参数、token 流转、自定义协议、动态下发配置。
- 分析对象是手机 App / 小程序 / 桌面客户端的联网行为。
- 已有 HAR / pcap 但想让 AI 生成协议文档。

**以下情况不要加载**：静态二进制反编译、APK/JS bundle/.NET/WASM/固件/SQLite 的本地内容分析——这些由 `rea-companion` / `craft-companion` 覆盖。抓包只是动态观察的一种手段，不是逆向的前置条件。等价替代：Wireshark / mitmproxy / Charles。

## 前置：授权确认

抓包会解密 HTTPS 流量，涉及证书安装与系统代理。**开始前必须确认**：目标自有或有明确授权；不碰第三方未授权账号 / 服务器；不绕过登录、风控、DRM 或访问控制。

## 两种采集通道

| 通道 | 适用 | 做法 |
|---|---|---|
| CDP（内嵌浏览器） | 网页 API、OAuth 登录、前端加密 | 新建 Session 填目标 URL → Start Capture → 在浏览器里操作 → Stop → Analyze |
| MITM 代理（端口 8888） | 桌面 App、终端命令、脚本、手机 | Settings → MITM → 装 CA 证书 → 开代理 → 配代理指向 127.0.0.1:8888 |

```
curl -x http://127.0.0.1:8888 https://api.example.com/data
HTTP_PROXY=http://127.0.0.1:8888 HTTPS_PROXY=http://127.0.0.1:8888 node app.js
```

手机：Wi-Fi 手动代理填电脑 IP + 8888，再用手机浏览器访问代理地址装 CA。

## Session 模型

所有数据（请求、JS Hook 事件、存储快照）归属一个 Session。CDP 与代理两路流量汇入同一会话，AI 一并分析。

## AI 分析流水线

1. **场景检测**：规则分类（registration / oauth / api-auth / websocket / general）。
2. **数据组装**：筛选相关请求、去重、截断大 body。
3. **Prompt 构建**：带场景上下文的结构化提示。
4. **LLM 调用**：流式回传报告。

分析模式（两阶段）：Phase 1 智能过滤噪声 → Phase 2 深度分析。另有 API 逆向 / 安全审计 / 性能分析 / JS 加密逆向。

## 配置

Settings（左下齿轮）填 LLM：OpenAI / Anthropic / custom（OpenAI 兼容）。自定义示例：`https://api.deepseek.com/v1`。API Key 由用户提供，不要硬编码进仓库。

## 常用配方：注册 / OAuth 流程

1. 建 Session，填入口 URL。
2. Start Capture，走完整流程（含 OAuth 回调）。
3. Stop Capture → Analyze，自动识别场景并聚焦 token 交换。
4. 报告应含：字段与校验规则、密码策略、验证码机制、端点参数、token 格式与后续用法、可复现 curl。

## 高频排障

| 症状 | 处理 |
|---|---|
| Windows `better-sqlite3` 构建失败 | 装 VS Build Tools 2022 → `pnpm rebuild`；版本不符用 `npx @electron/rebuild -f -w better-sqlite3` |
| CDP 连不上 tab | 等 `WebContentsView` 加载完；URL 不是 `about:blank` 再开 Fetch；弹窗监听 `setWindowOpenHandler` |
| AI 报告被截断 | `max_tokens` 从 8192 提到 16384；`data-assembler.ts` 把大 body 截到 2000 字符 |
| 缺响应 body | `Fetch.getResponseBody` 要在 `Fetch.continueRequest` 前调；SSE 用 `Network.eventSourceMessageReceived` 收块 |
| HTTPS 拦截失败 | 站点做了证书锁定会拒绝拦截，查 `ERR_CERT_*` |

## 与 pipeline 的边界

- 01 侦察默认走静态分析；仅当 manifest 标记「网络行为依赖型」才启用本旁路。
- 抓包产物写入 `01-recon/evidence/capture/`，与 REA 证据并列，结论同样要标注证据来源（capture / hook / storage snapshot）。
- 04 加固阶段不得对第三方产物使用本工具。
