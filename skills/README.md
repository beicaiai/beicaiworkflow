# 工作流统一 Skill 库

> 本目录是整套 8 工具工作流的共用 skill 库，取代旧的 `REA-skills`（REA 专用）。
> 所有 skill 都是标准 SKILL.md 格式，可被 Claude Code / Codex / Cursor / Gemini CLI / OpenCode / Windsurf 直接读取。

## 两类 skill

| 类型 | 谁提供 | 作用 |
|---|---|---|
| **官方 skill**（11 个） | 各工具官方仓库 | 工具本身怎么调、参数、完成标准 |
| **工作流 companion**（4 个） | 我们提炼 | 什么时候用、路由表、证据契约、坑与红线 |

## 官方 skill 清单（全部来自官方仓库，2026-11-29 拉取）

| skill | 工具 | 来源仓库 |
|---|---|---|
| `reverse-engineer-anything` | rea | morluto/rea（v42，与包内 rea 同源） |
| `rea-analysis-optimization` / `rea-changelog-update` / `rea-ci-tests-audit` / `rea-tool-design` | rea（扩展） | morluto/rea `.agents/skills/` |
| `craft-anything` | craft | storytold/craft-anything |
| `rust-anything` | rust-anything | erkamyaman/rust-anything |
| `safe-anything` | safe-anything | erkamyaman/safe-anything |
| `fast-anything` | fast-anything | EL4CTEO/fast-anything |
| `bla` | bla（blind-llm-agents） | qybaihe/bla |
| `shrink-anything` | shrink-anything | EL4CTEO/shrink-anything |

## Companion skill（工作流增强）

| skill | 何时加载 | 不加载的情况 |
|---|---|---|
| `pipeline` | 任何工作流任务的总入口 | — |
| `rea-companion` | 01 侦察，无源码二进制 / JS / APK / 固件 | 手头有完整源码 |
| `craft-companion` | 01 研究网站、02 复刻、03 相似度检查 | 从零设计 / 只涉及已有源码 |
| `analyzer-companion` | 01 目标为网络行为依赖型且有授权 | 纯静态分析 / 无授权 / 04 阶段 |

另：`anything-analyzer` 无官方 CLI skill（GUI 应用），其第三方 skill 精华已并入 `analyzer-companion`。

## 加载顺序（pipeline skill 铁律）

1. 读 `pipeline` → 确定阶段与工具
2. 读该工具的**官方 skill** → 命令契约
3. 读对应 **companion** → 路由 / 证据 / 坑 / 红线
4. 冲突时：红线取更严格方，命令参数以官方为准

## 来源与许可

所有官方 skill 来自各自 GitHub 仓库（多为 MIT），companion 为本项目融合第三方精华编写（详见 `docs/beicaiworkflow升级与两套skill对照分析.md`）。
