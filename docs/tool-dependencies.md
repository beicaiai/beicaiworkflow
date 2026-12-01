# 工作流工具外部依赖矩阵

- **调研日期**：2026-11-29
- **方法**：逐个读取各项目官方 README / SKILL.md 原文（rea-ghidra-setup、craft、rust、fast、shrink、bla、safe、analyzer），提取「前置要求 / doctor 检查项 / FAQ 明确声明」
- **核心结论**：**JADX / IDA / Ghidra 只在 REA 的特定深度场景才需要，且都可按需装**。craft 内置引擎不需要外部逆向工具；fast / rust / shrink / bla / safe 完全不碰逆向引擎，只需语言运行时和 Rust 工具链。

---

## 0. 一句话回答

| 你担心的问题 | 答案 |
|---|---|
| 会不会一上来就要装 JADX / IDA / Ghidra？ | **不会**。默认最小集就能跑：Node 24 + Rust 工具链 + 目标语言的运行时。 |
| 什么时候才需要 JADX？ | 只有 REA 分析 **Android APK** 的类/方法时。 |
| 什么时候才需要 IDA / Ghidra / Hopper？ | 只有 REA 深度分析**原生二进制**（exe/so/dll）时，三选一即可。 |
| craft-anything 需要这些吗？ | **不需要**。它自带反汇编器/反编译器，Ghidra 是可选增强。 |
| 哪几个工具完全零外部依赖？ | `bla`（19+ 格式全内置）、`shrink-anything`（18 语言解析器内置）。 |

---

## 1. 总览矩阵

图例：**必需** = 缺了跑不起来；**按需** = 特定能力才需要；**内置** = 不需要外部程序。

| 工具 | 逆向引擎（JADX/IDA/Ghidra） | 语言运行时 / 编译器 | 浏览器 | 其他 |
|---|---|---|---|---|
| **rea** | 按需：原生二进制需 Ghidra/Hopper/IDA 三选一；APK 需 JADX+JDK；WASM 需 WABT；固件需 Binwalk/Unblob；pcap 需 tshark | Node 22.x(≥22.23.4)/24.x(≥24.22.1)/≥26.12.1；JDK 21 | 网站需 Chrome + CDP 调试端口 | — |
| **craft-anything** | **内置**（自带解码器/反汇编器/反编译器）；Ghidra 可选增强 | 源码构建需 Rust 1.97+（用预编译包则不需要） | 网站研究需 Chromium（`engine:chromium`） | 可选 adb / JADX / Frida；重建需已登录的编码 Agent |
| **rust-anything** | 不需要 | 目标语言运行时（`doctor` 逐项检查）；Rust 工具链（编译移植 crate） | — | 沙箱录制：Linux bubblewrap / macOS sandbox-exec |
| **fast-anything** | 不需要 | scan 只需应用运行时；port 需 Rust（rustup）；各语言表见 §3 | — | Android 需 adb + simpleperf；Windows Intel oneAPI 需跑 setvars.bat |
| **shrink-anything** | 不需要 | 18 语言解析器内置；需用户自己的测试命令 | — | `--agent` 调 claude/codex 或任意读 stdin 的命令 |
| **bla** | **明确不需要**（官方 FAQ 原文：不需要 Hopper/Ghidra/IDA/WABT） | Node.js（npx） | — | 19+ 格式护盾全内置；离线运行 |
| **safe-anything** | 不需要 | Rust CLI 或 npx | — | 查 CVE 时联网 OSV.dev；可加 `--offline` 断开 |
| **anything-analyzer** | 不需要 | Node ≥18 + pnpm | 自带 Electron 浏览器 | Windows 需 VS Build Tools（better-sqlite3）；需用户配置 LLM API key |

---

## 2. 逐个工具的依赖原文要点

### 2.1 rea —— 唯一会按需调用 JADX / IDA 的工具

官方与 rea-ghidra-setup skill 的组合结论：

- **开箱即用**：静态 JavaScript / Electron、.NET 分析**无需任何反编译引擎**。
- **原生二进制深度分析**：需本机装 Hopper / Ghidra / IDA（**三选一**，不是全装）。
- **Android APK**：需无头 JADX + JDK；JDK 21 是 rea-ghidra-setup 脚本自动装的。
- **WASM** → WABT；**固件** → Binwalk / Unblob；**pcap** → tshark。
- **Node 版本门禁**：22.x(≥22.23.4)、24.x(≥24.22.1) 或 ≥26.12.1；不支持 23 / 25。
- **网站分析**：REA 的网页命令不直接吃 URL，需要一个**带调试端口的 Chrome**（CDP attach），不是普通无头请求。
- 只读自检：`npx -y rea-agents@latest doctor --json`。
- 缺某个引擎只影响对应能力，**不要为修一个问题装一堆无关软件**。

### 2.2 craft-anything —— 内置引擎，外部工具全是可选

官方 README 原文：

> A pure-Rust reverse-engineering engine with 320 tools ... Its own decoders, disassembler and decompiler work **without any outside program**; Deep mode uses them all, and **Ghidra when it's installed**.

- **净室模式（默认）**：只看得到的东西（截图、可见文本、量出的布局），连页面源码都不读——研究网站只需 **Chromium**，不需要逆向引擎。
- **深度模式**：用内置引擎读代码和文件；装了 Ghidra 会一并调用，但**不是必需**。
- `craft-anything-cli doctor` 检查：安装、编码 Agent、Chromium、可选引擎（Ghidra / adb / JADX / Frida）。
- 从源码构建需 **Rust 1.97+**；用发布包/预编译 CLI 则不需要。
- **重建（rebuild）**需要用户本机有一个已登录的编码 Agent（Claude Code 官方支持，Codex 等适配器存在但未充分验证）；这一步按用户用量计费。
- 图片 / 3D 资源生成需要 fal.ai key（可选，且需用户明确同意）。

### 2.3 rust-anything —— 只要目标语言运行时 + Rust

- `rust-anything doctor` **逐项检查原程序需要的运行时**，并给出每项的修复方法。
- `gate` 通过才算完成：每条录制用例匹配 + fmt + clippy + `cargo test` + unsafe 检查 + stub 检查 → 需要 **Rust 工具链**。
- `record` 会真实运行原程序：建议在副本上做，指向测试数据库。
- 沙箱录制 `record --sandbox`：Linux 用 bubblewrap，macOS 用 sandbox-exec（`doctor` 检查）。
- **不调用任何逆向引擎**——它管的是迁移与等价证明，不是拆解。

### 2.4 fast-anything —— 运行时 + Rust，Android 另说

官方原文：

> Scanning needs only your app's runtime; porting needs **Rust (rustup)**. `fast-anything doctor` checks both.

支持语言与运行方式（§ Languages）：Python 3.10+（PyO3）、JS/TS（node 22+/bun/deno，napi-rs）、Ruby 3.3+、Java 22+（Maven/Gradle）、Kotlin/JVM（JDK 22+）、Go 1.22+、PHP 8.1+（FFI）、C/C++（gcc/clang/icx）、C# .NET 8+、R 4.0+。

- Python / JS 用原生绑定，其余通过单一 C 入口调用，**不需要头文件或其他工具**。
- **Android**：`fast-anything scan --android com.example.app` 通过 adb + simpleperf 在设备上剖析（需 debuggable / profileable 构建）；只是排名，**不移植 Android 代码**。
- Windows 上用 Intel oneAPI 时需在跑过 `setvars.bat` 的 shell 里执行。

### 2.5 shrink-anything —— 零逆向依赖，靠你自己的测试

- `npm i -g @el4cteo/shrink-anything` 或 `cargo install shrink-anything`。
- **18 语言解析器内置**；`doctor` 显示已装的解析器、包管理器、agent。
- 核心安全机制是**跑用户自己的测试**（`npm test` / `pytest` / `cargo test` / `go test ./...`），测试数不减才保留这一刀。
- `--agent` 接受 claude / codex / 任意读 stdin 的命令；不给则手工处理 `.shrink/TASK.md`。
- **不碰 JADX / IDA / 编译器**。

### 2.6 bla —— 官方明确「零外部依赖」

FAQ 原文：

> **保护文件时需要安装 Hopper、Ghidra、IDA 或 WABT 吗？** 不需要。BLA 的全部 19+ 种格式处理模块均内置在 `bla-agents` 中，无外部工具依赖。

- 19+ 格式：JS/TS、Electron `.asar`、Fuses、WASM、SQLite、 GGUF/Safetensors 模型、原生二进制、Android DEX 等。
- 全程本地离线，不上传源码或二进制；`.blarc` 生成独立随机种子。

### 2.7 safe-anything —— 扫描器自身无需外部工具

- CLI 或 MCP：`cargo install safe-anything` 或 `npx safe-anything`。
- 依赖 CVE 检查默认会把包名送到 OSV.dev；不想外发就加 `--offline`。
- 输出 SARIF；每条发现含文件/行/严重度/CWE/修复建议。

### 2.8 anything-analyzer —— GUI + LLM key

- Electron 应用，Node ≥18 + pnpm；Windows 需 Visual Studio Build Tools 编译 `better-sqlite3`（失败时 `pnpm rebuild`）。
- 内置 MITM 代理（端口 8888）与 CA 证书管理；CA 只在受控设备安装，用完吊销。
- AI 分析需用户自己配置 LLM provider 与 API key（OpenAI / Anthropic / 兼容端点）。
- **不调用 JADX / IDA**。

---

## 3. 最小可行环境（按需求分档）

| 档位 | 装什么 | 能覆盖什么 |
|---|---|---|
| **L0 最小集** | Node 24（rea/bla 走 npx）+ Rust 工具链（rustup）+ 目标语言运行时 + Chromium | 静态 JS/Electron/.NET 逆向、网站净室研究、迁移与门禁、热点加速、减枝、加固审计 |
| **L1 加 APK** | + JADX + JDK 21 | REA 分析 Android APK 的类 / 方法 / 清单 |
| **L2 加原生二进制** | + Ghidra **或** Hopper **或** IDA（三选一） | REA 深度反编译 exe / so / dll |
| **L3 加专项** | 按目标加 WABT / Binwalk+Unblob / tshark | WASM / 固件 / pcap 分析 |
| **L4 网络行为** | + anything-analyzer（GUI）+ LLM key | 需要 MITM 看协议/签名/token 时（可替代：Wireshark / mitmproxy） |

**注意**：L1–L3 只在**你确实要逆向对应类型目标**时才装。工作流主干（构建 / 门禁 / 减枝 / 加固 / 审计）自始至终不需要这些引擎。

---

## 4. 与 install.mjs 的关系

`node mcp-pipeline-kit/install.mjs --check` 目前只检查**工具本体命令**是否存在（rea / craft / rust / safe / fast / bla / shrink），**不检查上表的外部引擎**。准备环境时按本矩阵逐档核对；`rea doctor` / `craft-anything-cli doctor` / `rust-anything doctor` / `fast-anything doctor` 是对应引擎的权威自检入口。
