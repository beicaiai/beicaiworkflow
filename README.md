# beicaiworkflow

> **一个能拷走的逆向工程工作台。** 把 REA、Ghidra、IDA、JADX、Craft、Rust、Safe、Fast、Shrink 这九个工具，编成一条有门禁、有证据、可回滚的六阶段流水线——复制到任意 Windows x64 机器，双击一次部署脚本，全部就位。

[![Platform](https://img.shields.io/badge/platform-Windows%20x64-0078D4?logo=windows&logoColor=white)](#)
[![Portable](https://img.shields.io/badge/form-portable%20%2F%20offline-success)](#)
[![Pipeline](https://img.shields.io/badge/pipeline-6%20stages-orange)](#)
[![Tools](https://img.shields.io/badge/tools-9-9cf)](#)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

---

## 这是什么

`beicaiworkflow` 不是又一个工具集合，而是**一条流水线**。

散装逆向工具的常态是：拿到一个样本，人凭经验决定先用谁、再用谁，中间结论散落在各个终端窗口里，一旦某一步出错就得从头再来。`beicaiworkflow` 把这件事固定下来：

- **一个编排层**——`skills/pipeline/SKILL.md`，规定每一步做什么、做完交什么、什么条件下不许进下一步；
- **一条证据总线**——每一阶段只往 `pipeline/NN-*/` 写自己的产物，中途崩了可以从任意阶段恢复，不用重跑；
- **两条互不越界的分环**——外环处理自己的产品（构建 → 门禁 → 加固 → 交付），内环处理授权外部目标（侦察 → 理解）。两者对象硬隔离，防止把内环方法误用到外环产物上。

一句话：**把一个依赖个人经验的活，变成一条可复现、可审计、可交接的产线。**

---

## 为什么需要它

真实的逆向任务有三个反复出现的坑：

| 坑 | 后果 | beicaiworkflow 怎么解 |
|---|---|---|
| **工具之间没有契约** | 上一个工具的输出格式喂不进下一个，人肉搬运 | 每阶段固定产物路径 + 固定 schema，工具只认路径不认人 |
| **没有等价性验证** | 抄了一版逻辑，看着像，实际差一点，线上炸了 | 03 阶段设"等价门禁"：只采信本地 replay 结果，工具自称通过不算 |
| **改一处坏一片** | 优化完发现功能丢了，回溯无门 | 03.5 阶段每减一刀必须跑用户自己的测试，失败二分定位 + 逐字节 undo |

这三条对应工程上最贵的三个成本：**集成成本、验证成本、回归成本**。这套流水线的全部设计都围绕压低它们。

---

## 核心设计：六阶段流水线

```
00 接入  →  01 侦察  →  02 构建  →  03 等价门禁  →  03.5 减枝  →  04 加固审计  →  05 交付
```

| 阶段 | 产出 | 门禁条件（不满足不许进下一步） |
|---|---|---|
| **00 接入** | `pipeline/00-intake/{manifest.json, checklist.md}` | `authorization` 字段为空 → **立即停机** |
| **01 侦察** | `pipeline/01-recon/{evidence, graph, bridges}/` | 没有 evidence bundle 不许进 02；补采最多 2 轮 |
| **02 构建** | `pipeline/02-build/{crate, src, plan}/`、`TASK.md` | 编译通过 |
| **03 等价门禁** | `pipeline/03-gate/replay.json` | **唯一等价判定入口**；工具自称通过不算；失败回 02 最多 3 轮 |
| **03.5 减枝** | `pipeline/03.5-shrink/{cuts, undo}/` | 每刀必须跑用户自己的测试，测试数不得减少；失败则二分定位 + 逐字节 undo |
| **04 加固审计** | `pipeline/04-harden/{mirror, sarif}/` | `bla harden` → `safe scan`；出现 high/critical → **停止交付** |
| **05 交付** | `pipeline/05-deliver/report.md` | 三条退路（disable / restore / 备份）缺一不可 |

**关键分支**：目标是自己的产品、且已有源码时，可以从 **02** 或 **04** 直接切入，不必跑 01。二进制目标的标准路径是：

```
指纹识别 → 脱壳 → 反编译 → 结构还原 → 算法还原 → 等价门禁 → 减枝 → 加固交付
```

完整规则见 [`skills/pipeline/SKILL.md`](skills/pipeline/SKILL.md)，那是整条流水线的唯一权威。

---

## 工具矩阵

九个工具，按职责分成三簇：

### 理解簇 —— 把二进制读明白

| 工具 | 职责 | 形态 |
|---|---|---|
| **REA** | 逆向主引擎：反编译、xref、结构恢复、协议还原、补丁、证据链 | MCP + CLI |
| **Craft** | 代码/工程重建 | MCP + CLI |
| **Analyzer** | 应用级分析（GUI 可选旁路） | 可选，不注册 MCP |

### 转化簇 —— 把理解变成可跑的代码

| 工具 | 职责 | 形态 |
|---|---|---|
| **Rust-Anything** | Rust 实现与移植 | MCP + CLI |
| **Fast-Anything** | 高性能路径重写 | MCP + CLI |

### 防御簇 —— 确认交付物经得起检查

| 工具 | 职责 | 形态 |
|---|---|---|
| **BLA** | 二进制加固审计（`harden` → `scan`） | MCP |
| **Safe-Anything** | 安全扫描，产出 SARIF | MCP + CLI |
| **Shrink-Anything** | 减枝：删冗余同时证明功能未丢 | 仅 CLI |

另有 **IDA Pro**（13337/MCP）、**Ghidra 12.2**、**JADX**（headless MCP）作为底层分析引擎接入。

---

## 快速开始

### 1. 前置组件

仓库只包含**编排层、skill 库、部署脚本和文档**（约 320 KB）。组件体积大且属第三方发行版，分离在 Release 发布：

两种方式任选：

**A. 脚本自动拉取（推荐，agent 部署用这个）**

```powershell
.\fetch-components.ps1                 # 先试本仓库 Release，失败自动落回上游官方源
.\fetch-components.ps1 -Channel upstream   # 只走上游官方源
.\fetch-components.ps1 -Only runtime,ghidra # 只下指定组件
```

每个文件强制 SHA256 校验，不匹配立即删除。

**B. 手动下载** — 见 **[组件下载指南](docs/组件下载指南.md)**（含全部官方 URL + SHA256 + 目录形态）

也可直接下本仓库 Release 的 5 个预打包 zip + IDA 独立仓库：
**[⬇ 下载组件包 · Components](https://github.com/beicaiai/beicaiworkflow/releases/tag/components)** — 共 831 MB

| 文件 | 解压到 | 内容 | 来源 |
|---|---|---|---|
| `runtime.zip` | `runtime/` | 便携 Node.js 26.13.1 + JDK 25（Temurin）+ 5 个工具 exe | nodejs.org / Adoptium / 各工具官方 |
| `ghidra.zip` | `ghidra/` | Ghidra 12.2 PUBLIC | ghidra-sre.org |
| `jadx.zip` | `jadx/` | `jadx-headless-mcp-0.7.1-all.jar` | 上游 release |
| `npm-pkgs.zip` | `npm-pkgs/` | `rea-agents-6.10.1.tgz`、`bla-agents-3.7.0.tgz` | 上游 npm |
| `tools.zip` | `tools/` | 5 个工具的 Windows x64 官方 zip 原件 | 各工具官方 release |
| `IDA.zip` | `IDA/` | IDA Pro 9.4 便携版（[独立仓库](https://github.com/beicaiai/ida-workflow-engine)） | [ida-workflow-engine Release](https://github.com/beicaiai/ida-workflow-engine/releases/tag/v1.0) |

**IDA Pro 不在 components Release 里 —— 它有独立仓库与独立 Release**，见下节。

#### 关于 IDA Pro

IDA Pro 9.4 便携版已发布为独立项目 [beicaiai/ida-workflow-engine](https://github.com/beicaiai/ida-workflow-engine)。它是**可选**的，不是必需件。

**没有 IDA，这套工作流功能完整。** 具体影响只有一条：

| 受影响 | 不受影响 |
|---|---|
| `ida-pro-mcp`（13337 端口）不可用 | `rea` / `craft` / `bla` / `safe` / `fast` / `rust` / `shrink` 全部正常 |
| IDA 作为 native 反编译引擎不可选 | **Ghidra 12.2 承担全部 native 分析**，六阶段流水线照常跑完 |
| | JADX（安卓）、Node（JS/Electron）链路不受任何影响 |

原因是 `mcp-config.json` 的 6 个 server 里本来就没有 `ida` —— ida-pro-mcp 是用户在 IDA 里手动启动的可选外挂，不属于必需组件。`deploy.py` 检测不到 `IDA/IDA_Pro_9.4_CN/ida.exe` 时静默跳过，不告警、不中断。

##### 怎么拿到 IDA

**一键获取（推荐，给 agent 的标准做法）**：

```powershell
.\fetch-components.ps1 -Only ida
# 下载 IDA.zip (1,685.6 MB) -> SHA256 校验 -> 解压到 beicaiworkflow/IDA/
# SHA256: 21c6a5ff0483c6d0684eddfa2190fa1eb4892b7a5d338d352da9f25104b85a02
```

**手动下载**：

<https://github.com/beicaiai/ida-workflow-engine/releases/download/v1.0/IDA.zip>

解压到 beicaiworkflow 包根目录，得到 `IDA/IDA_Pro_9.4_CN/`（确保 `ida.exe` 就在这一层），重跑 `一键部署.bat` 即自动识别。

> **版本说明**：本项目在 IDA Pro 9.4 上验证。IDA Free / Home 的目录结构与插件 API 与 Pro 有差异，`ida-pro-mcp` 插件未必能直接加载 —— 若用免费版遇到 MCP 起不来，属预期行为，用 Ghidra 即可。

##### 用 IDA 时怎么接 MCP

IDA 的 MCP 不是由 `mcp-config.json` 自动配置的，需要在 IDA 里手动起服务：

1. IDA 内菜单 `Edit -> Plugins -> MCP` 启动服务
2. 服务地址固定 `http://127.0.0.1:13337/mcp`
3. 在 agent 客户端里手动添加：

```json
{"mcpServers":{"ida-pro-mcp":{"type":"http","url":"http://127.0.0.1:13337/mcp"}}}
```

4. 重启 agent，`ida-pro-mcp` 出现即接通

**这一步不影响其余 6 个 server** —— 它们由 `mcp-config.json` 全自动加载，与 IDA 无关。

> 版本要求是硬的，不是建议。REA 6.10.1 的 `GhidraReleasePolicy` 里硬编码
> `SUPPORTED_GHIDRA_VERSION = "12.2"`、`ADMITTED_GHIDRA_MINOR_FLOOR = 2`，
> 版本对不上直接拒绝启动。完整清单见 [`VERSIONS.md`](VERSIONS.md)。

### 2. 部署

```bat
双击 一键部署.bat
```

脚本会依次完成：校验运行时 → 解压工具 → 展开 REA 本体 → 生成 `env.bat` → 生成 `mcp-config.json` → 自检。

### 3. 接入你的 Agent

`mcp-config.json` 是标准 **`mcpServers`** 格式，整段并入即可：

| Agent | 配置位置 | 顶层字段 |
|---|---|---|
| Claude Desktop | `%APPDATA%\Claude\claude_desktop_config.json` | `mcpServers` |
| Claude Code / Cursor / Windsurf / Cherry Studio | 各自 settings JSON | `mcpServers` |
| Cline (VS Code 插件) | VS Code 设置 `cline.mcpServers` | `mcpServers` |
| Continue | `~/.continue/config.json` | `mcpServers` |
| Codex | `~/.codex/config.toml` | `[mcp_servers.<名>]` |

**包路径变了**（换机器、换目录）不必重跑部署——双击 `refresh-mcp-config.bat`，按当前路径重写配置，10 秒完成。

### 4. 挂 skill 目录

把 `skills/` 当 agent 的 skill 目录指向即可。**这是唯一副本，不要再复制第二份**——两份相同 skill 同时挂载会让 agent 重复加载、增加冲突。

---

## 目录结构

```
beicaiworkflow/
├── 一键部署.bat              # 部署入口
├── deploy.py                 # 部署主脚本
├── refresh-mcp-config.bat    # 路径变化后重写 MCP 配置
├── refresh-mcp-config.py
├── env.bat.sample            # 环境变量模板（部署时生成 env.bat）
├── mcp-config.example.json   # MCP 配置样例（部署时生成 mcp-config.json）
├── README.md
├── HOW-TO-CALL.md            # agent 接入速查卡
├── VERSIONS.md               # 版本锁与受控升级流程
├── skills/                   # 15 个 SKILL.md —— 流水线的执行契约
│   ├── pipeline/             # 编排层（本项目原创）
│   ├── reverse-engineer-anything/
│   ├── bla/  craft-anything/  rust-anything/
│   ├── safe-anything/  fast-anything/  shrink-anything/
│   └── rea-*/  *-companion/  # 上游官方 skill + 融合层
├── workflow/                 # MCP 通用接入 kit（备用通道）
└── docs/                     # 8 份设计文档
    ├── workflow-design.md            # 七工具协同设计
    ├── capabilities-comparison.md    # 能力矩阵
    ├── tool-dependencies.md          # 依赖与来源
    └── hardening-research.md         # 加固审计研究
```

---

## 三种用法

| 模式 | 适合 | 怎么用 |
|---|---|---|
| **全流程** | 一个完整目标，从接入做到交付 | 按 pipeline 00 → 05 顺序驱动 |
| **单点调用** | 只想用某个工具的能力 | 直接调对应 MCP tool 或 CLI，跳过编排 |
| **参考库** | 只想借 skill 里的命令契约和方法 | 读 `skills/*/SKILL.md`，取需要的那段 |

不是所有任务都需要跑满六阶段。短任务两段就够，长任务才切段。

---

## 版本锁

**本包锁定版本、部署不追最新。** 每个工具的版本、MCP 参数、skill 契约是配套验证过的。上游高频更新，直接拉最新会让参数漂移，导致流水线在 03 门禁处莫名失败。

需要升级时走 [`VERSIONS.md`](VERSIONS.md) 里的**受控升级流程**：先备份 → 单工具升级 → 同步 skill → 重跑部署 → 跑 02→03 最短闭环回归 → 通过才写进锁定表。失败就回滚。

> 宁可锁版本稳定跑，不要每次部署追最新把工作流跑崩。

---

## 常见问题

**Q：`rea doctor` 报 `healthy: false`？**
正常。doctor 是 audit-wide 检查，里面包含 macOS 的 Hopper，Windows 上没有必然报缺失。看具体项：`ghidra`、`ghidra-headless`、`node` 全 healthy 就没问题。

**Q：MCP 配置粘进去没反应，不报错也不生效？**
九成是顶层键写成了 `servers`。标准是 **`mcpServers`**，写错会被静默忽略。

**Q：REA 启动直接退出，没有任何报错？**
检查 Node 版本。REA ≥ 6.8.0 要求 `^22.23.4 || ^24.22.1 || >=26.12.1`，不满足会 `process.exit(1)`，不是警告。

**Q：Frida 相关命令报错？**
本仓库不含 Frida（它属于 REA 的 `optionalDependencies`，仅 `rea frida` 子命令需要）。需要时在 `runtime/nodejs/node_modules/rea-agents` 下 `npm i frida@17.23.2` 装一次。REA 其余全部功能不受影响。

---

## 作者

**贝才**

做这套东西的出发点很朴素：手上工具太多，每次开工前都要重新想一遍"这次该按什么顺序来"。想明白了，就把它写下来，写成一条能重复跑的线。写完之后发现——**能重复跑，比跑得快重要得多**。

如果你也在做逆向、做二进制分析、或者只是想让 agent 帮你把这堆工具串起来，这套东西可以直接拿去用，也可以拆开只取其中一段。

- 项目主页：`beicaiworkflow`
- 反馈：欢迎提 Issue，说清楚你卡在哪一步、报什么错

---

## 致谢

本项目的 skill 层站在这些上游项目的肩膀上：

| 上游 | 贡献 |
|---|---|
| [morluto/rea](https://github.com/morluto/rea) | REA 逆向引擎与官方 skill |
| [storytold/craft-anything](https://github.com/storytold/craft-anything) | Craft 代码重建 |
| [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) · [shrink-anything](https://github.com/EL4CTEO/shrink-anything) | 高性能重写与减枝 |
| [erkamyaman/rust-anything](https://github.com/erkamyaman/rust-anything) · [safe-anything](https://github.com/erkamyaman/safe-anything) | Rust 移植与安全扫描 |
| [qybaihe/bla](https://github.com/qybaihe/bla) | 二进制加固审计 |
| Ghidra / IDA / JADX | 底层分析引擎 |

各 skill 的 YAML frontmatter 中带 `source` 字段标明上游来源。`pipeline` 编排层与 `*-companion` 融合层为本项目原创。

---

## 许可

本项目原创部分（编排层、部署脚本、文档）采用 [MIT License](LICENSE)。

`skills/` 下各上游 skill 遵循其原仓库许可（多为 MIT），使用前请核对对应仓库。

**使用边界**：本工具链用于 **CTF 竞赛、自有资产、明确授权的安全测试、学习研究**。不用于未经授权的目标。

---

<div align="center">

**beicaiworkflow** · 把逆向这件手艺，做成一条能重复跑的线

</div>
