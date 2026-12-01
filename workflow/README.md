# 通用 MCP 工作流接入包

**目标**：不依赖 DSH、不依赖桌面软件，把工作流以 MCP 方式接入主流 agent（Codex / Claude Code / Claude Desktop / Cursor / Gemini CLI / OpenCode / Windsurf），并可通过 `--config` 接入任意其他 MCP 客户端。

> **当前状态（2026-11-29）**：方案与脚本已验证，**还不能直接使用**。本机 `--check` 显示 craft / rust / safe / fast / shrink 五个工具未安装，且 MCP 配置尚未写入任何 agent。按下面步骤 1→3 执行后才可用。

---

## 0. 四个问题的直接回答

| 问题 | 答案 |
|---|---|
| **craft-anything 有软件吗？** | **有。** 桌面 App 叫 ArtCraft，发布 Windows `.msi`、macOS `.dmg`、Linux/FreeBSD 包和 portable zip，egui 界面。 |
| **工作流可以不要这个软件吗？** | **可以，而且建议不要。** README §*Built for agents* 原文：每个工具同时是 CLI 子命令和 MCP 工具，agent **无需 App** 就能跑完整重建。源码已拆干净：`apps/craft-anything-cli/Cargo.toml` 依赖里**没有** `craft-anything-ui-egui`，编译产物不含 GUI。 |
| **其他 7 个项目会生成软件吗？** | 只有 `anything-analyzer` 是纯 Electron 桌面应用（`package.json` 无 `bin` 字段，内置 MCP Server 依赖 electron session，**必须带 GUI**）。其余 rea / rust-anything / safe-anything / fast-anything / bla / shrink-anything 都是 CLI + MCP，不产生 GUI 软件。 |
| **dsh-craft-anything 呢？** | 它只是 DSH 专用 MCP 桥接层，**不生成软件**，也确实只适合 DSH。通用 agent 不要用它——直接用官方 `craft-anything-cli mcp` 即可，效果等价且跨 agent。 |

---

## 1. 工具形态对照

| 工具 | 有桌面 App | 本工作流接入方式 |
|---|---|---|
| craft-anything | 有（可不用） | `craft-anything-cli mcp` — **不装 App** |
| rea | 无 | `npx -y rea-agents` |
| rust-anything | 无 | `rust-anything mcp` |
| safe-anything | 无 | `safe-anything mcp` |
| fast-anything | 无 | `fast-anything mcp` |
| bla | 无 | `npx -y bla-agents mcp` |
| shrink-anything | 无 | shell 调用（它是「调用 agent」的工具，不是 MCP server） |
| anything-analyzer | **有，且必须有** | 在应用内启用内置 MCP Server（StreamableHTTP）；可选，不是主干必需 |

**流量层替代方案**：如果不想引入 GUI，用 `rea` 的 PCAP 能力 + `api-anything` 的网站转 API 覆盖大部分流量分析需求。只有需要 MITM 抓手机/桌面 App 流量时才必须启用 anything-analyzer。

### 1.5 外部工具依赖（JADX / IDA 到底要不要装）

**默认最小集就够**：Node 24 + Rust 工具链 + 目标语言运行时 + Chromium。JADX / IDA / Ghidra 只在 REA 的特定深度场景按需装，且三选一。

| 场景 | 需要装 |
|---|---|
| 静态 JS / Electron / .NET 逆向、网站净室研究 | 无外部引擎（Node + Chromium） |
| REA 拆 Android APK | JADX + JDK 21 |
| REA 拆原生二进制（exe/so/dll） | Ghidra **或** Hopper **或** IDA（三选一） |
| WASM / 固件 / pcap | WABT / Binwalk+Unblob / tshark |
| 迁移 / 门禁 / 减枝 / 加固 / 审计 | **不需要任何逆向引擎**（Rust 工具链 + 目标运行时即可） |

`bla`、`shrink-anything` 官方明确零外部依赖；`craft-anything` 自带反汇编器/反编译器，Ghidra 只是可选增强。完整矩阵见 `analysis/tool-dependencies.md`。

---

## 2. 三步接入

### 步骤 1：安装工具本体（脚本不会替你装）

```bash
npm i -g @el4cteo/fast-anything @el4cteo/shrink-anything
npm i -g rust-anything safe-anything
cargo install --path <craft-anything 源码>/apps/craft-anything-cli
```

`rea` 和 `bla` 用 `npx` 按需拉取，无需预装。

### 步骤 2：预览并写入 MCP 配置

```bash
node mcp-pipeline-kit/install.mjs --check     # 检查哪些工具已就绪（只读）
node mcp-pipeline-kit/install.mjs --dry-run   # 预览将写入哪些配置
node mcp-pipeline-kit/install.mjs              # 实际写入
```

脚本行为：

- 自动探测 **7 类 agent**：Codex、Claude Code、Claude Desktop、Cursor、Gemini CLI、OpenCode、Windsurf
- **只追加不存在的 server**，已有同名条目一律跳过，不覆盖
- 写入前把原文件复制为 `config.bak.<时间戳>`
- 同时把 `skill/SKILL.md` 复制到各 agent 的 skills 目录
- 同时把 3 个 companion skill（`rea-companion` / `craft-companion` / `analyzer-companion`）装到**同级 skills 目录**，用独立名字，不碰官方 skill；已存在则先备份
- `--dry-run` 模式零写入；`--check` 模式零写入

其他 agent（VS Code / Copilot CLI / Trae / Devin 等）用自定义参数接入：

```bash
# 任意 MCP 客户端：指定配置路径 + 格式 + JSON 顶层键 + skill 目录
node install.mjs --config "C:/path/to/agent/mcp.json" --format json --key mcpServers --skill-dir "C:/path/to/agent/skills/pipeline"

# VS Code（项目级，servers 字段）：生成 .vscode/mcp.json，不覆盖已有文件
node install.mjs --vscode-template "C:/path/to/project"
```

`--config` 出现时脚本只处理这一个目标，不动默认 7 类。`--format` 支持 `json` / `toml`；`--key` 默认 `mcpServers`（OpenCode 用 `mcp`，VS Code 用 `servers`）。

### 步骤 3：填 manifest，交给 agent

```bash
cp mcp-pipeline-kit/manifest.template.json ./manifest.json
# 填 authorization / owner / scope / budget
```

然后对 agent 说：

> 读取 pipeline skill 和项目根的 manifest.json，按 00 → 05 阶段执行工作流。

---

## 3. 为什么这套是通用的

- **不依赖 DSH**：官方 `craft-anything-cli mcp` 直接对任何 MCP 客户端暴露 320 工具，不需要 `mcp__craft__*` 那层桥
- **不依赖桌面 App**：唯一必须带 GUI 的 anything-analyzer 被放在旁路，主干流程完全 headless
- **配置格式自动适配**：Codex 用 TOML `[mcp_servers.*]`，其余用 JSON `mcpServers` / `mcp` 字段，脚本自动选择
- **skill 与 agent 解耦**：`skill/SKILL.md` 只写阶段、门禁、artifact 契约和工具职责，不写任何特定 agent 的工具调用语法

---

## 3.5 官方配套 skill

每个工具都自带官方 skill，不用替它们重写。完整清单（含路径、frontmatter 约束、安装命令）见 `analysis/workflow-tools-and-skills.md`。

| 工具 | 官方 skill | 安装方式 |
|---|---|---|
| rea | `reverse-engineer-anything` | `npx rea-agents setup` |
| craft | `craft-anything` | `craft-anything-cli setup` |
| rust-anything | `rust-anything` | `rust-anything setup` |
| safe-anything | `safe-anything` | 仓库 `skills/safe-anything/` |
| fast-anything | `fast-anything` | 仓库 `skills/fast-anything/` |
| bla | `blind-llm-agents` | `npx bla-agents setup` |
| shrink-anything | `shrink-anything` | 仓库 `skills/shrink-anything/` |

**分工**：官方 skill 管「这个工具怎么用」，本包的 `pipeline` skill 管「什么时候用哪个工具、门禁怎么判」。两者并存，不互相替代。

### 3.6 第三方二开 skill 的融合方式

GitHub 上有价值的第三方二开 skill（`yyds8170-ctrl/rea-ghidra-setup`、`hermes-pro/storytold-skills`、`reason-machines/anything-analyzer-cdp`）**不整体安装**——它们与官方 skill 同名会冲突、口径也杂。做法是把其中真正有用的部分（目标路由表、证据契约、红线、启动参数、已验证配方）提炼成 3 个 **companion skill**，随本包一起装：

| companion | 融合来源 | 何时自动使用 |
|---|---|---|
| `rea-companion` | rea-ghidra-setup + REA_Skill 核心方法论 | pipeline 走到 01 侦察且目标是二进制 / JS / APK 等无源码产物 |
| `craft-companion` | hermes-pro/storytold-skills/craft-anything（43★/MIT） | 01 研究网站、02 复刻、03 相似度检查 |
| `analyzer-companion` | reason-machines/anything-analyzer-cdp | 01 且目标为网络行为依赖型（API 协议 / 签名 / token）并有授权 |

**调用链**：agent 读到阶段表 → 加载工具官方 skill（命令契约）→ 加载对应 companion（路由/证据/坑/红线）→ 两者冲突时红线取严格方、命令参数以官方为准。三者都由 `install.mjs` 自动安装，无需手动操作。详细说明见 `analysis/workflow-tools-and-skills.md` §6。

---

## 4. 安全边界

- 写入前必有备份；脚本不会删除或替换任何已有配置
- `authorization` 为空时 skill 必须在 00 阶段停机
- `bla` 的 `--apply` 只覆盖构建输出、不碰源码，且仅限自有资产
- anything-analyzer 的根 CA 只在受控设备安装，用完吊销

---

## 5. 文件清单

| 文件 | 用途 |
|---|---|
| `servers.json` | 统一 MCP 注册表（含每个工具是否需要 GUI、安装方式、证据） |
| `install.mjs` | 探测 + 合并配置 + 安装 skill；支持 `--check` / `--dry-run` |
| `skill/SKILL.md` | agent 无关的编排 skill（含 companion 加载索引） |
| `companions/*/SKILL.md` | 3 个工具增强 skill：rea / craft / analyzer，融合第三方二开精华 |
| `manifest.template.json` | 项目清单模板（授权、预算、门禁配置） |
