# 七个「Anything 系」项目显著能力分析

- **分析对象**：morluto/rea、storytold/craft-anything、erkamyaman/rust-anything、erkamyaman/safe-anything、EL4CTEO/fast-anything、Mouseww/anything-analyzer、qybaihe/bla
- **数据来源**：GitHub REST API（仓库元数据 + 递归文件树 + 文件内容）与仓库内 README.md / 源码在线读取，采集日期 **2026-11-28**
- **边界声明**：**只分析，不安装**。未克隆仓库、未安装任何依赖、未执行任何项目代码。所有能力结论均附仓库内文件路径或 README 小节作为证据；README 中的性能数字为项目方自述，未独立复现。

---

## 0. 结论先行

| 项目 | 一句话定位 | 最突出的能力 | 成熟度信号 |
|---|---|---|---|
| **morluto/rea** | 面向 Agent 的通用逆向 MCP/CLI，从 App 行为一路挖到原生二进制 | 多平台逆向 provider 矩阵（Hopper/Ghidra/IDA/Kuna + JS/Electron/.NET/Android/固件），证据化结论；可构建 RL 环境 | 10,524 文件（含 3,433 测试），MIT，481.8k stars |
| **storytold/craft-anything** | 纯 Rust 的 clean-room「研究 → 复刻 → 对照验收」引擎 | 320 个工具同时是 CLI 与 MCP；Study→Build→Check→Ready 闭环 + 页面/游戏/App 的自动相似度检查 | 1,639 文件，Apache-2.0，README 自标 early alpha |
| **erkamyaman/rust-anything** | 把整个应用逐步移植为 Rust，逐步证明行为等价 | `analyze→bridge→record→port→build→diff→shadow→gate` 流水线；gate 是硬门槛（fmt/clippy/test/unsafe/stub/副本检测） | 4,004 文件，11 种源语言代码生成器，Apache-2.0 |
| **erkamyaman/safe-anything** | 100% Rust 的单命令漏洞/密钥/依赖/AI-Agent 配置扫描器 | 110 条规则 + OSV 依赖审计 + Agent 配置审计（MCP/hooks/skills/权限）；SARIF、baseline、CI 阈值 | 265 文件，MIT，README 称 1,195 文件 / 0.03s |
| **EL4CTEO/fast-anything** | 只把最慢的 5% 移植到 Rust，验证后可逆热切换 | 剖析排序 + 500 次真实调用重放 + 1/5 holdout 防作弊 + A/A 噪声基准 + `enable/disable` 回退 | 207 文件，11 种语言/运行时，MIT |
| **Mouseww/anything-analyzer** | 全场景抓包 + AI 自动协议逆向的 Electron 桌面应用 | CDP + MITM 双通道统一 Session；5 种 AI 分析模式、JS 加密 Hook、MCP 双向集成 | 346 文件，Electron 35 + React 19，Apache-2.0（README 标 MIT，存在不一致） |
| **qybaihe/bla** | 开源 Counter-REA 蓝队防御 MCP/CLI，保护自身发布产物 | 31 个防御 MCP 工具 + 26 类产物 shield；exhaustion/deception/格式原生三层；manifest 签名与 lint 护栏 | 633 文件，MIT，明确定位为防御自有资产 |

**一句话横向判断**：这七个项目构成一个完整的「攻—防—迁移—性能—安全—流量」工具链：`rea` / `craft-anything` 做理解与复刻，`bla` 反制 AI 逆向，`rust-anything` / `fast-anything` 做等价性驱动的 Rust 化，`safe-anything` 做静态防御审计，`anything-analyzer` 做流量层协议还原。它们共同押注同一范式：**MCP 优先 + CLI 双入口 + Agent skill + 可验证证据链 + 可逆/审批机制**。

---

## 1. morluto/rea — 通用逆向分析平台

**定位**（README.md「REA: Reverse Engineer Anything」）：一个 MCP 服务，让 Agent 在没有源码的情况下研究软件、给出证据，并据此复刻功能。

| 显著能力 | 证据 |
|---|---|
| **跨目标逆向**：原生二进制、JavaScript/Electron、.NET 程序集、网站、Android App、固件、录制后的运行时与网络活动 | README.md §*What you can analyze*；`src/` 下存在 `adb/`、`android/`、`apkSignature/`、`apktool/`、`dotnet/`、`electron/`、`firmware/`、`java/`、`javascript/`、`il2cpp/`、`wasm/`、`pcap/`、`sqlite/`、`uefi/`、`python/`、`go/`、`rust/`、`erlang/`、`evm/`、`gpu/`、`yara/` 等 provider 目录 |
| **多反编译引擎编排**：Hopper、Ghidra、IDA、Kuna，按目标格式与宿主 OS 选择；setup 可在批准后安装 Hopper | README.md §*FAQ*；`src/hopper/`、`src/ghidra/`、`src/ida/`、`src/kuna/`、`src/cutter/`、`src/rizin/`、`src/jeb/`、`src/objdump/`、`src/frida/`、`src/gdb/` |
| **MCP + CLI 双通路**：stdio 与 streamable HTTP 两种传输；工具目录在构建期录制并带 SHA-256 身份校验 | `src/main.ts`（`serveStdio`、`parseMcpHttpEndpoint`）；`src/recordedMcpCatalog.ts`（`RECORDED_MCP_CATALOG_SHA256`、`tools`、`prompts`、`compactOutputSchemas`） |
| **证据化结论**：本地分析、返回伪代码/汇编与模块关系，附带证据与局限性；支持快照、导入导出与错误契约 | README.md §*How REA works* / §*FAQ*；`docs/error-contract.schema.json`、`docs/cli-and-evidence` 相关文档、`src/artifacts/`、`src/contracts/` |
| **RL 环境构建**：从录制的 Web 会话或 Linux 桌面 App 构建本地环境，让 Agent 练习任务并检查结果 | README.md §*Build RL environments*；`docs/agent-environments.md`、`docs/agent-environments-quickstart.md` |
| **深度案例验证**：DX-Ball 从 x86 恢复声像计算并用 3,205 个原始 x86 用例 + 63 个编译函数字节校验；Notion Electron 剪贴板 IPC 桥；TH04 PC-98 弹幕环 | README.md §*Showcases* |
| **规模与活跃度**：10,524 文件（tests 3,433 / scripts 997 / docs 232），2026-11-28 仍有推送 | GitHub API 文件树 + 元数据 |

---

## 2. storytold/craft-anything — 研究并复刻任意软件

**定位**（README.md）：指向一个网站/App/游戏，先用真实检查工具研究它，再让编码 Agent 按指定技术栈造出新项目并反复对照，直到接近原作。

| 显著能力 | 证据 |
|---|---|
| **四步闭环**：Study（多宽度页面/代码/文件/运行）→ Build（Agent 按指定语言/框架/引擎生成项目）→ Check（列出不匹配项）→ Ready（预览/游玩/继续 refinement） | README.md §*How it works* |
| **320 个工具，CLI 与 MCP 同源**：每个工具既是 CLI 命令又是 MCP 工具；检查本身不需要 AI | README.md 能力卡片「🤖 Agent-ready」；`crates/mcp/src/lib.rs` |
| **MCP 协议细节完整**：JSON-RPC 2.0 over stdio、`tools/list` 动态 toolset（`enable_toolset` + `notifications/tools/list_changed`）、进度通知与取消、`evidence://<id>` 与 `investigation://` 资源、六个引导 prompt | `crates/mcp/src/lib.rs` 文件头注释与实现 |
| **审批与配额护栏**：会运行代码或改设备的工具返回 `consent_required`，由客户端审批；超预算响应转为 `over_limit` 并指向留存证据；默认 8 MiB 响应预算 | `crates/mcp/src/lib.rs`（`DEFAULT_MAX_RESPONSE_BYTES`、`consent_required`、`over_limit`） |
| **鲁棒性编码约束**：`#![deny(clippy::unwrap_used, expect_used, panic, unimplemented, todo, unreachable)]` | `crates/mcp/src/lib.rs` 顶部 |
| **纯 Rust 全栈与跨平台**：macOS/Windows/Linux/FreeBSD/Web-native；13 个 crate（ai、analysis、disasm、engine、engines、evidence、formats、js、mcp、platform、setup、testkit、ui-egui） | README.md badge；GitHub API 文件树 `crates/` |
| **Clean room / Deep 两种研究模式** + 12 种语言文档 | README.md §*Two ways to use it* 与顶部语言链接 |

---

## 3. erkamyaman/rust-anything — 行为等价驱动的整仓 Rust 化

**定位**（README.md）：把应用迁移到 Rust，并证明迁移后行为不变；`analyze`/`profile` 只出报告，`go` 才真正移植。

| 显著能力 | 证据 |
|---|---|
| **完整移植流水线**：`analyze → bridge → record → port src/port.rs → build → diff → shadow → gate`；`go --agent claude -- <慢命令>` 一步跑通，`enable/disable` 切换调用方 | `src/main.rs` 的 `after_help`、`Cmd` 枚举；README.md §*How it works* |
| **「行为即完成」的硬门槛**：record 保存真实调用的返回、异常与输出；gate 要求 fmt、clippy（警告即错误）、cargo test、无未解释 `unsafe`、无 stub、无「照抄录制答案」，且回放全部匹配 | `src/gate.rs` 文件头注释与 `Check` 结构；README.md §*How it works* |
| **11 种源语言的生成/桥接/测试脚手架**：TS/JS、Python、Go、Ruby、Java、C、PHP、C#、Kotlin、PowerShell 各有 `codegen_*.rs` 与 `harness_*.rs` | GitHub 文件树 `src/codegen_*.rs`、`src/harness_*.rs` |
| **桥接形态可选**：`KindArg::{Napi, Wasm}`；`Profile::{Host, Android}`，Android 侧通过 JNI 库与设备回放 | `src/main.rs` 枚举；`src/android.rs`、`src/android_device.rs`、`src/bridge.rs` |
| **Agent 与编辑器生态**：setup 接入 Claude Code、Codex、Cursor、Gemini CLI、OpenCode；内置 MCP（`src/mcp.rs`、`src/mcp_prompts.rs`）与 skill | README.md §*Quick start*；`skills/rust-anything/SKILL.md` |
| **风险与漂移护栏**：`app_shadow.rs`、`drift.rs`、`risks.rs`、`rules.rs`、`pin.rs`、`fuzz.rs`、`from_tests.rs`、`tolerance.rs` | GitHub 文件树 `src/` |

---

## 4. erkamyaman/safe-anything — 单命令全栈安全扫描

**定位**（README.md）：一条命令找出代码漏洞、泄露密钥、风险配置、易受攻击依赖，以及写代码的 AI Agent 自身配置问题。

| 显著能力 | 证据 |
|---|---|
| **110 条规则、9 种语言 + SQL**：SQL/命令注入、XSS、`eval`、SSRF、路径穿越、不安全反序列化、弱加密 | README.md 能力表与「All 110 rules」链接（docs/rules.md） |
| **密钥泄露检测**：云与 AI key、token、私钥、口令、`.env` 错误（提交 env、example 里写真值、`NEXT_PUBLIC_`/`VITE_` 前缀）；输出始终脱敏 | README.md 能力表；`src/rules/secrets.rs` |
| **依赖 CVE**：读取锁文件（最高 64 MB）并对 OSV.dev 查询；`--offline` 可跳过网络 | `src/deps.rs`（`Package`、`Advisory`、`Advisories::lookup`）；README.md |
| **基础设施扫描**：Android/iOS 设置、Docker、GitHub Actions、Kubernetes、Terraform、nginx | README.md 能力表；`src/rules/{config,mobile}.rs` |
| **AI Agent 配置审计**：MCP server、Claude Code/Codex/Cursor/Gemini/OpenCode 的 hooks、skills、权限（如 `bypassPermissions`、预批准 Bash、`curl | sh`、不可见 Unicode、未 pin MCP） | README.md 终端示例；`src/rules/agent.rs` |
| **CI 友好输出**：JSON、SARIF 2.1.0、`--sarif-file`、baseline（规则+路径+行 SHA-256，可提交）、`--fail-on` 阈值（默认 high 退出 1）、`--severity`、`--include-tests`、MCP `scan`/`list_rules` | `src/main.rs`（CLI 定义与 AFTER_HELP）、`src/sarif.rs`、`src/mcp.rs` |
| **性能与隐私自述**：OWASP Juice Shop 1,195 文件 / 0.03 秒 / 67 条发现；无配置、无账号、无上传 | README.md |

---

## 5. EL4CTEO/fast-anything — 只加速最慢的 5%

**定位**（README.md）：不重写整个应用；剖析找出热点函数，交给 Agent 移植为 Rust，证明行为一致后逐个切换。

| 显著能力 | 证据 |
|---|---|
| **剖析与可移植性排序**：`scan -- <cmd>` 按耗时和可移植性排名；`--duration`（服务/GUI）、`--calibrate`（测 profiler 开销）、`--explain`（不运行只检查配置） | README.md §*Use*；`src/hotspot.rs`、`src/backend.rs` |
| **可逆的单函数移植**：`port [id]` 生成一个 Rust crate + `TASK.md`；`enable/disable` 开关；`FAST_ANYTHING_DISABLE=1` 随时回退 | README.md；`src/main.rs`（`Cmd::Go`、`Cmd::Port`）、`src/pipeline.rs` |
| **强验证防作弊**：最多 500 次真实调用重放 + 边界值（NaN、±∞、-0.0、空、非 ASCII、更大输入）由原实现回答；每第 5 次调用对 Agent 隐藏，防止特化；全部匹配才启用，单次更慢则保持关闭 | README.md §*Proof, not vibes* |
| **基准与 PR 报告**：`bench` 做原版 vs Rust 整机计时并带 A/A 噪声对照；`report` 输出 Markdown + SVG 卡片 | README.md 命令表；`src/bench.rs`、`src/report.rs` |
| **11 种语言/运行时**：Python(PyO3)、JS/TS(napi-rs)、Ruby、Java、Kotlin、Go、PHP(FFI)、C/C++、C#、R；非 Python/JS 走单一 C 入口 | README.md §*Languages*；`src/{python,node,ruby,java,kotlin,golang,php,cfamily,csharp,r}.rs` |
| **Android 剖析**：`scan --android <pkg>` 通过 adb 用 simpleperf 排 App 自身方法；只排名不移植，ART 时间不与主机比较 | README.md §*Android*；`src/android.rs`、`src/device.rs` |
| **实测加速自述**：Python 116×、PHP 55×、Go 21×、TS 20×、Ruby 14×、C# 13×、C 3.4× 等 | README.md §*Results*（i5-10500 / Windows 11） |

---

## 6. Mouseww/anything-analyzer — 全场景抓包 + AI 协议逆向

**定位**（README.md）：网页、桌面应用、终端命令、Python 脚本、手机 App——流量从哪来都能抓，并由 AI 自动逆向分析。

| 显著能力 | 证据 |
|---|---|
| **双通道统一会话**：内嵌浏览器 CDP Fetch 拦截 + 内置 MITM HTTPS 代理（端口 8888，自动签 TLS 证书、域名 LRU 缓存）；所有来源汇入同一 Session | README.md §*三大核心能力*；`src/main/capture/capture-engine.ts`、`src/main/cdp/cdp-manager.ts`、`src/main/proxy/` |
| **全来源覆盖**：网页、桌面应用/Electron、curl/wget/httpie、Python requests/Node fetch/Go http、手机 Wi-Fi 代理、IoT 网关；SSE/WebSocket 识别；Cookie/localStorage/sessionStorage 快照；来源标记与域名过滤 | README.md 抓包对象表与「全部功能」；`src/main/capture/{storage-collector,js-injector,replay-engine}.ts` |
| **AI 分析流水线**：两阶段（噪声过滤 → 深度分析）、5 种模式（自动/API 逆向/安全审计/性能/JS 加密逆向）、JS Hook 拦截 fetch/XHR/crypto.subtle/CryptoJS/SM2/3/4、加密代码提取、流式输出 + 多轮追问、自定义 prompt | README.md §*AI 智能分析*；`src/main/ai/{ai-analyzer,subagent-analyzer,scene-detector,crypto-script-extractor,prompt-builder,llm-router}.ts` |
| **MCP 双向集成**：既是 MCP Client（stdio + StreamableHTTP 接外部 Server），又内置 MCP Server 暴露抓包/分析工具供 Claude Desktop、Cursor 调用 | README.md §*MCP 生态集成*；`src/main/mcp/{mcp-server,mcp-manager,mcp-config}.ts`，服务端用 `McpServer` + `StreamableHTTPServerTransport` + zod schema |
| **桌面应用体验**：多标签、OAuth 弹窗自动捕获、防 `window.close()`、一键清环境、系统代理一键设置（Windows 注册表/macOS networksetup/Linux gsettings）、CA 安装/导出、暗色主题、自动更新 | README.md「全部功能」 |
| **只读与隐私约束**：MITM 只读捕获不修改请求/响应；WebSocket 隧道转发不解密；单 body 上限 1 MB，二进制跳过；数据存本地 SQLite | README.md CA 证书说明与技术栈表；`src/main/db/database.ts` |
| **技术栈**：Electron 35 + React 19 + TypeScript 5 + Ant Design 5 + better-sqlite3 + node-forge | README.md §*Tech Stack* |

---

## 7. qybaihe/bla — 反制 AI 逆向代理的蓝队防御

**定位**（README.md）：面向软件作者和安全团队，保护**自有**发布产物免遭 REA 等 AI 逆向 Agent 克隆；明确「Defensive Use Only」。

| 显著能力 | 证据 |
|---|---|
| **一键加固闭环**：`harden .` 自动发现构建产物（dist/build/.asar/.wasm/.sqlite/.safetensors/原生二进制/Python/C/Rust/Go），执行 audit → protect → verify；输出 `.bla-hardened/`，`--apply` 才替换构建产物（不碰源码），`--restore` 回滚 | README.md §*30-Second Quick Start*；`src/engine/{harden,harden-apply,auditor,protector,verifier,defender}.ts` |
| **Agent 驱动闭环**：`setup` 注册到 Claude Code、Cursor、Codex、Windsurf、Gemini CLI、Copilot CLI、VS Code、OpenCode、Antigravity；`bla_weave_plan → bla_verify_weave → bla_harden → bla_verify`，结果带 `nextSteps` | README.md §*Agent-Driven Closed-Loop Defense*；`src/mcp/server.ts`、`src/setup/` |
| **31 个防御 MCP 工具 + 26 类产物覆盖**（README badge）；覆盖 DEX、GGUF/Safetensors、ASAR、WASM、SQLite、PTX、JVM、EVM、Erlang BEAM、固件 UF2 等 | README.md badge 与 §*Format Coverage*；`src/shields/formats/`（71 个 shield 文件） |
| **三层防御机制**：exhaustion（token/预算放大、调用图迷宫、WASM 接口耗尽，`rea-budget-matrix`）、deception（shadow-business-logic、semantic-honeypot、decompiler-illusion、prompt-completion-poison、evidence-contract-poison）、格式原生 shield | `src/shields/{exhaustion,deception,formats,chaff,javascript}/`；README.md |
| **不靠变量重命名**：用 O(1) 数论 opaque predicate（`7x²−1 ≠ y² mod 7`）与 inert format sections 承载耗尽图/诱饵；16/16 基准目标通过 I/O 等价测试 | README.md 对比卡片与 §*How BLA Works* |
| **攻击者成本建模**：`token-estimator.ts` 内置 Claude Opus/Sonnet、o3 等定价、上下文窗口、MCP 往返秒数，估算 token 放大倍数与成本 | `src/core/token-estimator.ts` |
| **工程护栏**：manifest 签名与验证、发布暴露检查、lane-independence / seal-commitment / wasm-param-carrier / js-aes-unwrap 等 lint、SARIF 输出 | `src/core/{manifest-signing,manifest-verify,release-exposure,sarif}.ts`；`src/mcp/server.ts` |
| **构建期插件**：Vite/Rollup/Webpack/esbuild 插件，自动保护 JS chunk、把 SourceMap 换成 VLQ v3 honey map、shield `.wasm` | README.md §*Build Bundler Plugin*；`src/bundler/` |

---

## 8. 横向能力矩阵

| 能力维度 | rea | craft-anything | rust-anything | safe-anything | fast-anything | anything-analyzer | bla |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| MCP Server | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| CLI 独立可用 | ✅ | ✅ | ✅ | ✅ | ✅ | ➖（桌面 GUI） | ✅ |
| Agent Skill / Plugin | ✅ | ✅ | ✅ | ✅ | ✅ | ➖ | ✅ |
| 本地分析（不上传） | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 证据链 / 可解释输出 | ✅ | ✅ | ✅ | ✅ | ➖ | ✅ | ✅ |
| 行为等价验证 | 部分（案例级） | ✅（对照检查） | ✅（gate） | ➖ | ✅（重放+holdout） | ➖ | ✅（I/O 等价） |
| 可逆 / 回滚 | 配置备份 | 审批门 | enable/disable | baseline | enable/disable | ➖ | --restore |
| 静态代码分析 | ✅ | ✅ | ✅ | ✅ | ✅ | 部分 | ✅ |
| 流量/协议层 | ✅（PCAP） | ✅（网站） | ✅（HTTP） | ➖ | ➖ | ✅（核心） | ✅（CDP/Frida 防护） |
| 性能剖析 | ➖ | ➖ | ✅ | ➖ | ✅（核心） | ✅（分析模式） | ➖ |
| 安全防御 | ➖ | ➖ | ➖ | ✅（核心） | ➖ | ✅（审计模式） | ✅（核心） |

---

## 9. 共同工程范式（跨项目抽象）

1. **MCP 优先，CLI 兜底**：七个项目全部提供 MCP Server；六个同时提供独立 CLI/引擎入口。Agent 与人类走同一套发动机，避免能力分叉。
2. **证据不可省**：`rea` 的 `evidence://`，`craft-anything` 的留存证据引用，`rust-anything` 的录制回放，`fast-anything` 的 holdout 调用，`bla` 的 verify/lint——「给结论必须给依据」是这些项目的共同硬约束。
3. **可逆性设计**：备份配置、`consent_required`、`enable/disable`、`--restore`、baseline——凡改变用户系统/代码的操作都留退路。
4. **一对一映射的语言矩阵**：`rust-anything` 与 `fast-anything` 都为每种源语言配 `codegen_*` + `harness_*` / 后端模块，用显式枚举替代隐式兼容。
5. **攻防对偶**：`rea` 与 `bla` 相互把对方写进 README；`bla` 的 exhaustion 模块直接建模 REA 的资源预算与 token 放大，形成可度量的对抗闭环。

---

## 10. 风险与边界（选型前必读）

| 事项 | 说明 |
|---|---|
| **许可证不一致** | `anything-analyzer` README badge 标 MIT，GitHub API `license.spdx_id` 为 Apache-2.0；`craft-anything` / `rust-anything` README 写「MIT OR Apache-2.0」，API 归一为 Apache-2.0。以仓库 LICENSE 文件为准。 |
| **成熟度差异** | `craft-anything` README 明确 early alpha；`rea` / `bla` / `rust-anything` 推送活跃（2026-11-28），`anything-analyzer` 最近推送 2026-11-16。 |
| **性能数字未经复现** | `fast-anything` 的 116×、`safe-anything` 的 0.03s、`bla` 的 300×–2,800× token 放大均为项目方自述/建模结果，本报告未执行任何基准。 |
| **BLA 使用边界** | 项目自身声明仅用于保护自有知识产权与发布产物；`--apply` 会替换构建输出（不碰源码），上线前必须跑自己的测试。 |
| **MITM 证书安全** | `anything-analyzer` 需要安装根 CA（有效期 10 年）到系统/手机信任链，仅应在受控设备与授权目标上使用。 |
| **分析深度** | 本次为「显著能力」快速总览：逐项目证据取自 README、文件树与关键源码片段；未做完整六角度（架构/演化/第一性原理/代码质量/技术栈）深挖。 |

---

## 11. 全景思维导图

```mermaid
mindmap
  root((七项目能力全景))
    理解与复刻
      REA通用逆向
      CraftAnything复刻闭环
      AnythingAnalyzer流量分析
    Rust化与性能
      RustAnything整仓迁移
      FastAnything热点加速
    防御与审计
      SafeAnything漏洞扫描
      BLA反逆向加固
    共同范式
      MCP优先
      证据可验证
      操作可逆
      AgentSkill集成
```

纯文本缩进版：

```text
七项目能力全景
├─ 理解与复刻
│  ├─ REA 通用逆向
│  ├─ CraftAnything 复刻闭环
│  └─ AnythingAnalyzer 流量分析
├─ Rust化与性能
│  ├─ RustAnything 整仓迁移
│  └─ FastAnything 热点加速
├─ 防御与审计
│  ├─ SafeAnything 漏洞扫描
│  └─ BLA 反逆向加固
└─ 共同范式
   ├─ MCP 优先
   ├─ 证据可验证
   ├─ 操作可逆
   └─ Agent Skill 集成
```
