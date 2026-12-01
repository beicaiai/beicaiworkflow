# 版本锁与更新策略

> **结论：本包锁定版本、部署不追最新。** 每个工具的版本、MCP 参数、skill 契约是配套验证过的；
> GitHub 上游高频更新，直接拉最新会让参数/skill 契约漂移，导致工作流失败。
> 需要升级时走「受控升级流程」（文末），不要改 `mcp-config.json` 的 command/args 去追新。

## 锁定版本（已验证可跑）

| 组件 | 锁定版本 | 来源 | 本体位置 | 离线 |
|---|---|---|---|---|
| rea | 6.10.1 | `morluto/rea` npm 包 | `npm-pkgs/rea-agents-6.10.1.tgz` → 部署合并进 `node_modules/rea-agents`（**自带 bundled 依赖**） | ✅ |
| bla | 3.7.0 | `qybaihe/bla` npm 包 | `npm-pkgs/bla-agents-3.7.0.tgz` + 依赖已装进 `node_modules` | ✅ |
| craft-anything | 0.6.1 | `storytold/craft-anything` release | `tools/craft-anything-portable.zip` | ✅ |
| rust-anything | 5.0.2 | `erkamyaman/rust-anything` release | `tools/rust-anything.zip` | ✅ |
| safe-anything | 1.1.0 | `erkamyaman/safe-anything` release | `tools/safe-anything.zip` | ✅ |
| fast-anything | 锁定于 zip（见文件名） | `EL4CTEO/fast-anything` release | `tools/fast-anything.zip` | ✅ |
| shrink-anything | 锁定于 zip（见文件名） | `EL4CTEO/shrink-anything` release | `tools/shrink-anything.zip` | ✅ CLI |
| Node.js | **v26.13.1** (Lithium LTS) | 便携版（win-x64） | `runtime/nodejs/` | ✅ |
| JDK | **25.0.5.1+2** (Temurin) | Adoptium 便携版 | `runtime/jdk/` | ✅ |
| Ghidra | **12.2 PUBLIC** | 官方 release | `ghidra/ghidra_12.2_PUBLIC/` | ✅ |
| IDA | 9.4（验证版本） | 商业软件，自行获取 | `IDA/` | ⚪ 可选 |
| jadx-headless-mcp | 0.7.1 | 官方 release | `jadx/` | ✅ |

> **rea 版本说明（2026-11-29 升级到 6.10.1）**
>
> **引擎硬门槛**：rea **6.8.0 起**要求 `node ^22.23.4 || ^24.22.1 || >=26.12.1`，
> 且 `scripts/rea.mjs` 在启动最前面做运行时准入检查，不满足直接 `process.exit(1)`（不是警告）。
> 因此升级 rea ≥6.8 **必须同步升级包内 Node.js**。本次已把 `runtime/nodejs` 从 v26.4.0 升到 **v26.13.1**。
> 旧 node 本体备份在 `runtime/nodejs_old_26.4.0/`（仅 exe + npm/npx 脚本，可回滚）。
>
> **包形态变化**：rea 6.7.0 不带依赖（27MB / 1775 文件，靠包内 `node_modules` 复用）；
> rea 6.8.0 起改为 **bundled**（自带 `node_modules`，6.10.1 为 178MB / 10490 文件）。
> `deploy.py` 的 `deploy_rea()` 已相应改为解出**全部** `package/` 成员，
> 并加了版本比对：目录内版本与 tgz 不符时自动重新解包。
>
> **升级验证（已通过）**：`rea --version` → 6.10.1；`deploy.py` 六阶段全 `[OK]`；
> `rea doctor` 的 ghidra/jadx/node/registration 项全通过；15 个 skill 格式异常 0。
> `rea doctor` 报 `healthy: False` 是因 audit-wide 含未安装的 hopper，属正常。

> **Ghidra / JDK 说明（2026-11-29 升级 Ghidra 12.2 + JDK 25）**
>
> rea 6.10.1 的 `GhidraReleasePolicy` 里写死 `SUPPORTED_GHIDRA_VERSION = "12.2"`、
> `ADMITTED_GHIDRA_MINOR_FLOOR = 2`，即 **必须是 12.x 且 minor ≥ 2**。
> 旧包里的 Ghidra 目录名是 `ghidra_12.0.2_PUBLIC`，但内部 `application.version` 实为 **12.1.4**，
> 被 `doctor` 的 `ghidra-version` 项判为 unsupported。已换成真正的 **12.2**。
>
> 同时 `ghidra-java` 项要求 **64-bit full JDK 25 或更高**（`SUPPORTED_GHIDRA_JAVA_MAJOR = 25`），
> 包内原 JDK 21.0.5 不满足，已升级到 Temurin **25.0.5.1+2**。
>
> **目录命名规范化**：新版目录统一为 `ghidra/ghidra_12.2_PUBLIC/`（名实相符）。
> `deploy.py` 的 `GHIDRA_DIR` 改为 `_find_ghidra()` 自动扫描 `ghidra/ghidra_*_PUBLIC`
> 并按版本号取最高 —— **以后换 Ghidra 版本只需替换目录，不用改脚本**。

Skill 版本：15 个 skill 的 frontmatter 带 `source` 字段；`reverse-engineer-anything` 等官方 skill 的
`metadata.version` 已锁定，与上述工具版本配套。

## 为什么部署不追最新（三条硬理由）

1. **MCP 参数漂移**：`rea`/`craft`/`rust` 的 MCP 子命令参数（`mcp` flag）历史上变过；
   追最新可能让 `mcp-config.json` 的 `args` 失效，agent 连不上工具。
2. **skill 契约漂移**：官方 skill 描述的参数与工具版本绑定；工具升级后 skill 若没同步，
   agent 会按旧参数调用 → 报错或静默错误结果。
3. **证据链漂移**：`replay.json` / Evidence 格式随版本变；升级后旧证据可能无法复现，
   03 等价门禁失效。

## 受控升级流程（要升级时按这个走）

1. **先备份**：整包复制到新目录，不在原包上直接升。
2. **下载新版本**到 `tools/`（exe 工具）或 `npm-pkgs/`（rea/bla tgz），保留旧文件，
   改 `deploy.py` 的 `TOOL_SPECS` / `REA_TGZ` / `BLA_TGZ` 指向新文件。
3. **同步 skill**：从新仓库拉官方 skill，更新 `skills/` 对应目录的 `SKILL.md`
   （参数描述必须与新工具一致）；companion 的路由表同步核对。
4. **重跑 `一键部署.bat`**：确认 6/6 全过、`rea doctor` 关键项通过。
5. **回归验证**：跑一次 02→03 最短闭环（一个函数 `gate pass`），
   确认 MCP 能连、skill 能加载、证据格式没变。
6. **通过后**才把新版本写进本文件的「锁定版本」表；失败则回滚到备份。

> 一句话：**宁可锁版本稳定跑，不要每次部署追最新把工作流跑崩。** 升级是人工受控动作，不是部署默认行为。

---

---

## 仓库说明

本仓库（GitHub 发布版）只包含 **编排层 + skill 库 + 部署脚本 + 文档**，约 320 KB。

`runtime/`、`ghidra/`、`jadx/`、`npm-pkgs/`、`tools/` 五个可再分发组件，从
[Releases · Components](https://github.com/beicaiai/beicaiworkflow/releases/tag/components)
下载 zip 解压到包根目录即可（共 831 MB）。

`IDA/` **不在仓库、也不在 Release** —— 它是 Hex-Rays 商业软件，需自行获取
（IDA Free / Home / Pro 三档，见 `README.md`「关于 IDA Pro」）。缺 IDA 不影响其余全部功能，
native 分析由 Ghidra 12.2 承担。

版本锁表约束的是这些第三方组件的版本。改版本前请走上面的受控升级流程。