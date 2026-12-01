# beicaiworkflow 便携包升级与两套 skill 对照分析

- **日期**：2026-11-29
- **对象**：`<WORKFLOW_ROOT>`（REA 逆向懒人包）+ workspace 的 `mcp-pipeline-kit`（8 工具协同工作流）
- **结论先行**：beicaiworkflow 是**单工具（REA）深度部署**，工作流是**8 工具协同编排**。两者不是替代关系——beicaiworkflow 提供的正是工作流 01 侦察阶段最缺的「离线逆向引擎底座」。本次升级把工作流 kit + 文档放进 beicaiworkflow，并复用 beicaiworkflow 的一键部署方式，让这套包从「只会 REA」升级为「REA 满血 + 工作流可接入」。

---

## 0. 这次往 beicaiworkflow 里放了什么

| 新增路径 | 内容 | 作用 |
|---|---|---|
| `workflow/` | `mcp-pipeline-kit` 全量（servers.json、install.mjs、skill/、companions/、manifest 模板、README） | 8 工具协同的编排层 + MCP 接入脚本 |
| `workflow/companions/` | `rea-companion`、`craft-companion`、`analyzer-companion` 三个增强 skill | 用到工具时自动加载，补路由表 / 证据契约 / 红线 |
| `docs/` | 6 份分析文档（能力对比 md+html、工作流设计、生态补漏、工具与 skill 清单、外部依赖矩阵） | 设计依据与查阅资料 |

原有文件（rea / jadx / ghidra / IDA / runtime / REA-skills / deploy.py / env.bat / 一键部署.bat / README.md）**一律未改动**。

---

## 1. beicaiworkflow 里每个文件/目录的作用

| 路径 | 是什么 | 在工作流里的位置 |
|---|---|---|
| `npm-pkgs/rea-agents-6.10.1.tgz` | REA 离线 npm 包（40MB，自带依赖），部署时 `npm i -g` | 01 侦察主力；对应 MCP server id `rea` |
| `ghidra/ghidra_12.0.2_PUBLIC` | Ghidra（实测报告 12.1.4）+ native decompiler + GhidraMCP 桥 | REA 的 native provider（L2 档）；也可独立 MCP |
| `ghidra/.../GhidraMCP-bridge/` | Python 桥 + 启动 bat（.venv 已带） | 让 Ghidra 直接暴露 MCP，给不用 REA 的场景 |
| `IDA/IDA_Pro_9.4_CN` | IDA Pro 9.4 便携版，内置 ida-pro-mcp（启动即 13337/mcp） | REA 的另一 native provider（ida），或独立 MCP |
| `jadx/jadx-headless-mcp-0.7.1-all.jar` | JADX headless MCP（42MB） | REA 的 Android provider（L1 档） |
| `runtime/nodejs`（node v26.13.1） | 便携 Node；rea doctor 实测判 healthy（以 doctor 结果为准） | 所有 npm 工具的运行时；`call env.bat` 后进 PATH |
| `runtime/jdk`（Oracle JDK 21.0.5） | Ghidra / JADX 运行时 | REA 的 Java 前置 |
| `REA-skills/rea` | **morluto/rea 官方仓库完整克隆**（含 .git、src、docs、bridge、tests、5 个官方 skill） | REA 本体源码 + 权威 skill + 40+ 领域文档 |
| `REA-skills/REA统一入口.md` | 箱内 2026-10-10 实测卡（工具映射 + 雷点 + 定式） | 比官方 skill 更贴近「这台机器怎么跑」 |
| `deploy.py` | 部署主脚本：组件检查 → 装 rea → 生成 env.bat → 跑 doctor | 一键部署的核心逻辑 |
| `env.bat` | `call` 一次即注入 PATH / GHIDRA_INSTALL_DIR / JAVA_HOME / REA_JADX_MCP_JAR | 每次使用前必 call |
| `一键部署.bat` | 入口：有 python 走 deploy.py，没有走纯 bat 兜底 | 用户唯一需要双击的文件 |
| `README.md` | 懒人包说明 + 5 段逆向提示词 | 使用说明 |

---

## 2. beicaiworkflow 与完整工作流的区别

| 维度 | beicaiworkflow 便携包 | 完整工作流（mcp-pipeline-kit） |
|---|---|---|
| **覆盖范围** | 只做 01 侦察里的「逆向分析」 | 00 接入 → 05 交付全 6 阶段 |
| **工具数** | 1 个工具（REA）+ 3 个引擎 | 8 个工具（rea/craft/rust/safe/fast/bla/shrink + analyzer 旁路） |
| **能力侧重** | 深度逆向：native / APK / JS / 固件 / 协议 | 逆向 + 复刻 + 迁移 + 性能 + 减枝 + 加固 + 审计 + 交付 |
| **部署形态** | 便携离线包，双击 bat，零下载 | MCP 注册脚本，需工具本体已装 |
| **证据** | REA 自带 Evidence 链 | 统一 artifact 目录 + `03-gate/replay.json` 硬门禁 |
| **攻防** | 只有「攻」（拆解分析） | 攻防分环：rea 分析外部，bla/safe 加固自己 |
| **可逆性** | 无（分析不改目标） | 每步可回退（disable/--restore/undo） |
| **关系** | 提供**最强的 01 侦察底座** | 提供**把侦察结果走完的编排** |

**一句话**：beicaiworkflow 把工作流最难 offline 化的一环（Ghidra/IDA/JADX 逆向引擎）做成了免配置便携包；工作流把 beicaiworkflow 产出的证据接进后续构建/门禁/加固/交付。**升级方向 = 让 beicaiworkflow 的一键部署同时把 workflow 的 MCP 与 skill 注册好。**

---

## 3. 两套 skill 对照（重点）

### 3.1 它们根本不是同一类东西

| 对比项 | `beicaiworkflow/REA-skills/rea`（本地） | `smartworldarafath/REA_Skill`（GitHub 第三方） |
|---|---|---|
| **来源** | `morluto/rea` 官方仓库完整 git 克隆（remote 已核实） | 第三方个人/团队二开的 skill 合集 |
| **本质** | REA **工具本体** + 5 个官方 skill + 40+ 领域文档 + bridge 适配器 + 源码/测试 | 纯 **skill 方法论合集**（不含 REA 工具） |
| **规模** | 1 个工具，5 个官方 skill（reverse-engineer-anything / rea-analysis-optimization / rea-changelog-update / rea-ci-tests-audit / rea-tool-design） | README 自称 243 skills / 41 类（数字口径多次变动：169/34、542/42 都出现过） |
| **内容** | 只讲 REA 怎么用；深度绑定 `rea` 命令与 Evidence 契约 | REA + 安全审计 + PayloadsAllTheThings + Understand-Anything + anti-slop + claude-mem 等全家桶 |
| **版本一致性** | 与 tgz 里的 rea 6.10.1 同源，命令/参数对得上 | 跨多项目整合，口径杂，可能与本机 rea 版本不匹配 |
| **权威性** | 官方，随版本更新 | 社区整理，质量参差 |

### 3.2 哪个更好？

**不是二选一，但分工明确**：

- **REA 调用本身 → 本地官方仓库更好**。它与你包里的 rea 6.10.1 同源，`docs/` 里的参数、MCP 契约、provider 前置条件都对得上；第三方 skill 里的命令可能来自不同版本，容易踩坑。
- **方法论广度 → 第三方更全**。安全审计 23 类、PayloadsAllTheThings 63 条、知识图谱、反 AI slop 等是官方没有的，适合当「灵感库」。
- **`REA统一入口.md` 是本地最优**。它是别人在你这台机器上实测过的卡（连 `JAVA_HOME` 有多余空格导致 REA 拒启这种雷都记了），比任何通用 skill 都贴合本机。

### 3.3 相互借鉴 / 我们已经怎么做了

三者的精华已融进 `workflow/companions/rea-companion/SKILL.md`：

| 借鉴来源 | 吸收了什么 |
|---|---|
| 官方 `reverse-engineer-anything`（本地） | connect-only-when-needed、summary-first、观察/推断/未知三分、能力边界 |
| `REA统一入口.md`（本地实测卡） | Windows 雷点、`rea analyze` 不吃 APK、provider 前置 |
| `yyds8170-ctrl/rea-ghidra-setup`（第三方 CLI 适配） | **17 行目标→命令路由表**、红线、净室合规 |
| `smartworldarafath/REA_Skill`（第三方全家桶） | REA 核心方法论 + 只取精华、不装全家桶 |

**调用机制**：pipeline skill 走到 01 侦察 → 先读官方 skill（命令契约）→ 再读 `rea-companion`（路由/证据/坑/红线）→ 冲突时红线取严格方、命令参数以官方为准。

---

## 4. 工具缺口与补齐方案

对照 `docs/tool-dependencies.md` 的最小集（L0–L4）：

| 档位 | 工具 | beicaiworkflow 现状 | 结论 |
|---|---|---|---|
| L0 运行时 | Node 26.13.1 | ✅ 自带 | rea doctor 判 healthy |
| L0 运行时 | JDK 21.0.5 | ✅ 自带 | Ghidra/JADX 可用 |
| L1 APK | JADX 0.7.1 headless | ✅ 自带 | 已实测通过 |
| L2 原生 | Ghidra 12.1.4 + native decompiler | ✅ 自带 | 已实测通过 |
| L2 原生 | IDA 9.4 + ida-pro-mcp | ✅ 自带 | 启动即 13337 |
| L3 专项 | WABT / Binwalk / tshark | ❌ 缺 | 按需装，不影响主干 |
| L4 网络 | anything-analyzer（GUI） | ❌ 缺 | 可替代：Wireshark/mitmproxy |

**工作流 8 工具在 beicaiworkflow 的落地状态**：

| 工具 | beicaiworkflow 是否自带 | 处理方式 |
|---|---|---|
| `rea` | ✅ 离线 tgz + 官方仓库 | 已可一键部署 |
| `craft` / `rust-anything` / `safe-anything` / `fast-anything` / `bla` / `shrink-anything` | ❌ 均缺 | 需联网 `npm i -g`；升级脚本已提供补装引导，装不装由你决定 |
| `anything-analyzer` | ❌ 缺（GUI 旁路） | 非必需，按需 |

**关键提醒**：beicaiworkflow 的「零下载」只覆盖 REA 链路。工作流的另 6 个工具是 npm 包，离线包里没有，需要网络安装；这是硬约束，不是脚本能凭空解决的。升级脚本会先检测、再给出确切安装命令，装完即可注册进 MCP。

---

## 5. 一键部署方式（我们要复用的）

beicaiworkflow 原部署链：

```
双击 一键部署.bat
  ├─ 有 py/python → py deploy.py
  │    ├─ 检查 node/ghidra/jdk/jadx/ida/pwntools
  │    ├─ 本地 tgz 解出 rea 本体（离线）
  │    ├─ 生成 env.bat（注入 PATH + 4 个环境变量）
  │    └─ rea doctor --json 体检
  └─ 无 python → 纯 bat 兜底装 rea
```

使用姿势：`cd beicaiworkflow → call env.bat → rea --help`。

这个「**便携运行时 + 环境变量注入 + 离线包安装 + 自检**」的模式就是我们要扩展的——升级版 `deploy.py` 会追加工作流部署（注册 MCP server + 装 skill/companion），仍然双击同一个 bat 完成。
