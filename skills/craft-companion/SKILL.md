---
name: craft-companion
description: Craft Anything 实战增强。当 01 侦察或 02 构建阶段用 craft MCP 工具研究网站 / 应用 / 游戏并复刻，或 03 检查相似度时使用。提供 MCP 优先约定、server flags、净室/深度模式、证据契约与已验证配方。配合官方 craft-anything skill 使用，不替代它。
source: 本项目融合 github.com/hermes-pro/storytold-skills/craft-anything
---

# Craft Anything 实战增强（companion）

> 融合来源：`hermes-pro/storytold-skills/craft-anything/SKILL.md`（43★/MIT，完整第三方重写）。官方用法仍以 `craft-anything` skill 为准；本文件补「启动参数怎么选、哪些工具要审批、证据怎么落盘、哪些能力要花钱」。基于 Craft Anything 0.3.0。

## 何时加载

- 01 侦察：研究一个网站 / 桌面应用 / 游戏如何运作，带证据回答。
- 02 构建：照着原品做**自己的原创版本**（同结构、同行为，用自己的文案 / 名字 / 图片 / 代码）。
- 03 门禁：按宽度比对相似度，找出差异。

## 三条硬约定

1. **MCP 优先**：优先用 `craft` MCP server 的工具，CLI 只作兜底。连上后不要重复跑 setup / doctor。
2. **命名冲突**：不要执行官方的 `craft-anything-cli setup --client <你的agent>` 默认安装——它会往 skills 目录再装一个同名 `craft-anything` skill，与官方 skill 打架。需要时加 `--no-skill`，先 `--dry-run`。
3. **净室默认**：净室只读「访客能看到的东西」（截图、可见文本、测出的布局、展开的菜单）；`core_target_open`、页面 HTML/CSS/JS、反编译器一律被拒。深度模式需用户明确同意，用于自有软件。两种模式的结论必须标明来源模式。

## 启动参数（`craft-anything-cli mcp [flags]`）

| Flag | 作用 |
|---|---|
| 无 | 净室 + Essentials 工具（29 个），其余用 `list_toolsets` / `enable_toolset` 开 |
| `--allow-run` | 把会执行代码 / 改设备的工具视为已批准。**不加则 `web_site_open`、`web_page_states_capture` 报 `consent_required`**（加载网站会跑脚本）。重启前先问用户 |
| `--project DIR.cany` | 把证据、调查记忆、journal 落盘，重启后不丢；不加只活在会话里 |
| `--deep` / `--clean-room` | 覆盖 Settings 里的模式 |
| `--all-tools` | 列出全部工具（净室 102 / 深度 315），默认只列 Essentials |
| `--inbox DIR` | `core_person_ask` / 审批在此目录投递给桌面 App |

Settings 用 `settings_show` / `settings_set {key,value}`：`deep_mode`、`ask_before_running`、`build.good_enough`(90)、`build.web_widths`([1440,768,390])、`projects_dir`、`assets.budget_usd`。

## 证据契约

每次分析返回记录含 `id`(`ev_`)、`confidence`(`observed`/`derived`/`inferred`)、`coverage`、`limitations`。大结果先返回摘要，再用分页：

```
core_evidence_browse {source:{kind:"saved", evidence_id}, show:{kind:"part"|"rows"|...}}
```

**引用 id；没有 id 的说法是假设。**

## 调查记忆流程

一个 `--project` 一份：brief → plan → hypotheses → findings（每条要真实证据 id）→ handoff → report。

1. `core_investigation_show` — 有 handoff 就从断点续。
2. `core_brief_write` — 写目的（学习 / 做自己的版本）与约束（净室、不抄文案 logo 图片），再 `core_plan_update`。
3. 分批研究，每批后更新 plan；看不到的记成 unknown。
4. 自己构建，或交给重建 Agent；按宽度比对，先修最大差异。
5. `core_finding_record` + `core_handoff_write` + `core_report_write`，说明差异及原因。

## 已验证配方：净室研究网站

Server：`craft-anything-cli mcp --allow-run --project /abs/work/site.cany`

```
web_site_open {url:"http://127.0.0.1:8761/", width:1440, settle_ms:500}
web_site_capture {output_directory:"/abs/work/cap-orig", widths:[1440,390]}
web_page_states_capture {output_directory:"/abs/work/states-orig", width:390}
web_site_close
```

- `web_site_capture` 产出截图 + `capture.json` + `README.md`，含字体、字号、文字色、背景、圆角、间距、列宽、阴影。
- 用图片工具逐张看 PNG；输出目录**必须尚不存在**。
- 净室不留 HTML / CSS 断点；多抓一个 768 px 宽度来定位布局切换点。
- `web_pixels_compare {before, after}` 返回 `layout_similarity` / `perceptual_similarity` 与差异框。

## 会花 AI / key / 钱的能力

以下**未经用户明确同意不得调用**：

- `rebuild` / `rebuild_start`：编码 Agent 写码，Claude Code 是官方支持，其他多为未验证；按用户用量计费。
- `chat`(CLI) / `ai test`：需要 AI 后端。
- `assets_image_generate` / `assets_model_generate`：需 fal.ai key，按张 / 按模型在 `assets.budget_usd` 内计费。
- `ai extractor`：需 API 后端抽取深度模式游戏文件。

Study、证据工具、调查记忆、报告、比对**都不需要** AI 或 key。

## 和其他工具的分工

| 场景 | 用谁 |
|---|---|
| 从零设计新界面 / 设计系统（无原品） | 设计类 skill，不用 craft |
| 已有源码仓库的架构问题 | 直接读源码 |
| 原生二进制 / APK / 固件深度拆解 | `rea-companion` |
| 网站 / 应用的行为复刻与相似度检查 | 本 skill |
