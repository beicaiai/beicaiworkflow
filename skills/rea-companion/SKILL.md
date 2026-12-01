---
name: rea-companion
description: REA 实战增强。当 01 侦察阶段用 rea MCP 工具逆向二进制 / JS / Electron / .NET / APK / 固件 / 抓包 / SQLite 时使用。提供目标路由表、观察-推断-未知证据契约、红线与能力边界。配合官方 reverse-engineer-anything skill 使用，不替代它。
source: 本项目融合 github.com/yyds8170-ctrl/rea-ghidra-setup + github.com/smartworldarafath/REA_Skill
---

# REA 实战增强（companion）

> 融合来源：`yyds8170-ctrl/rea-ghidra-setup`（目标路由表 / 证据契约 / 红线）与 `smartworldarafath/REA_Skill`（REA 核心方法论）。官方用法仍以 `reverse-engineer-anything` skill 为准；本文件只补「怎么选命令、怎么判断结论可信、哪里不能碰」。

## 何时加载

01 侦察阶段，目标**没有源码**，且要回答「这个功能怎么实现的 / 拆开看看 / 对比两个版本」时。有完整源码仓库时**不要加载**，直接读源码。

## 第一步：就绪检查（只读）

```bash
npx -y rea-agents@latest doctor --json
```

- 静态 JS / Electron / .NET 开箱即用，不需要反编译引擎。
- 原生二进制深度分析需 Ghidra / Hopper / IDA 三选一；APK 需 JADX + JDK；WASM 需 WABT；固件需 Binwalk / Unblob；pcap 需 tshark。
- 缺哪个引擎只影响对应能力，**不要为修一个问题装一堆无关软件**。
- Node 需 22.x(≥22.23.4) / 24.x(≥24.22.1) / ≥26.12.1；不支持 23 / 25。
- **Windows 雷点（本机实测）**：`JAVA_HOME` 路径若含多余空格或尾随引号，REA 的 Java provider 会直接拒启且报错含糊。本包由 `deploy.py` 生成 `env.bat` 时用 `find_jdk()` 规范化路径规避；手动另配环境时务必 `set "JAVA_HOME=X:\path\jdk"`（值内无多余空格/引号），改完跑 `doctor --json` 确认 `ghidra-java` / `jadx` 通过。
- **APK 雷点**：`rea analyze <apk>` 不吃 APK；必须走 `inspect-android-package`，类/方法再接 `inspect-android-class` / `inspect-android-method`。

## 目标路由表（目标类型 → 首个命令）

| 目标 | 命令 |
|---|---|
| 任意程序，先看整体 | `npx -y rea-agents@latest analyze <路径> --json` |
| 带证据的概览 | `inspect <路径> --json` |
| 反编译某函数 | `decompile <路径> [地址或函数名] --json` |
| Electron / JS 目录或 ASAR | `analyze-javascript-application <路径> --json` |
| Android APK | `inspect-android-package <路径> --json` |
| APK 中某类 / 某方法 | `inspect-android-class` / `inspect-android-method <路径> --json` |
| .NET 程序集 | `inspect-managed-artifact <路径> --json` |
| 网站页面（结构/脚本） | 先用调试端口起 Chrome 打开目标页，再走 CDP 流程（见下） |
| 网站实测（点击/输入） | `capture-browser-scenario ... --json` |
| HAR / SAZ 抓包 | `inspect-web-network-capture <路径> --json` |
| 固件镜像 | `inspect-firmware-regions <路径> --json` |
| WASM | `inspect-wasm-artifact <路径> --json` |
| EVM 字节码 | `inspect-evm-interface <路径> --json` |
| Go / Rust 二进制元信息 | `inspect-go-binary` / `inspect-rust-binary <路径>` |
| SQLite | `inspect-sqlite-database <路径> --json` |
| pcap | `inspect-pcap-capture <路径> --json` |
| ZIP / APK / IPA / MSIX / DMG 清单 | `inspect-artifact <路径> --json` |
| 两版本差异 | `compare-application-versions` / `compare-artifacts` |

完整命令：`rea --help`；单命令参数：`rea <命令> --help`，机器可读契约 `rea <命令> --schema`。

### 拿到一个网址怎么分析

REA 网页命令**不直接吃 URL**，而是 attach 一个已打开目标页的 Chrome（CDP）。标准流程：

1. `google-chrome --remote-debugging-port=9222 --user-data-dir=<专用profile> "https://目标"`
2. CDP 脚本：`list-targets → inspect → bundle → 截图`，产物落盘
3. 已有 HAR 就直接 `inspect-web-network-capture <文件>.har`

## 标准工作流（务必遵守）

1. **先路由，再取证**：用户没给目标名 / 路径时先问清楚，绝不替他选示例目标。
2. **Summary-first**：体积未知的目标先拿 JSON 概览，再按需收敛输出，不要一上来请求完整结果。
3. **聚焦追问**：只有返回结果留下具体疑问时才做后续调用；输入没变、阻塞没解除，不重复同一分析。
4. **引用证据**：每条结论标 `evidence_id`。
5. **静态 vs 运行时分开表述**：静态分析没运行程序，不能声称「观察到执行」。
6. **收尾**：原生分析会话结束后关闭会话。

## 证据契约：观察 / 推断 / 未知

- **观察**：工具直接读到的事实（伪代码、汇编、字符串、清单、请求记录）。
- **推断**：基于观察推出的候选结论（函数签名、selector、参数），必须标注为推断。
- **未知**：拿不到 / 被截断 / 未覆盖的部分，明确列出，不猜。
- 反编译产物不是原始源码；覆盖不全不代表接口完整。
- 安全线索只能说「可疑点」，不能保证「可利用」；验证漏洞必须在授权范围内。

## 红线（遇到即停）

- 有完整源码仓库 → 不用 REA。
- 绕过 DRM / 授权校验 / 反作弊 / 技术保护措施 → 拒绝。
- 绕过未授权系统的认证、风控、访问控制 → 拒绝。
- 直接复制、改名、发布他人受版权保护的代码与素材 → 拒绝。
- 规避 AI 厂商策略、转卖共享账号 / API → 拒绝。
- 授权范围拿不准 → 先向用户说明法律边界再决定。

## 能力边界（管理预期）

- **服务端逻辑拿不到**：SaaS 的风控、计价、推荐、校验在机房，逆向只能看到客户端与服务器的请求 / 响应。
- 加固 / 混淆 / 加壳 / 反调试会大幅提高成本；VMP 等强虚拟化目前啃不动。
- 网络效应、牌照、商户网络、内容生态、数据品牌，不是反编译能得到的。

## 重建 / 复刻的合规流程

版权保护表达，不保护功能、思想、处理过程。但**怎么得到新代码**决定法律风险：

- **净室隔离**：一组人只做逆向、产出功能说明书（不含对方代码）；另一组从未看过对方代码的人照说明书独立实现。
- REA 让「读反编译」和「写新代码」由同一 Agent 完成，等于拆了这道墙——避免让同一 Agent 边看反编译边生成可商用代码。
- 合规做法：REA 只产出**功能级规格文档**；实现另起会话 / 由未接触反编译结果的一方完成，保留净室记录。
- 中国大陆口径（理解用，以律师意见为准）：《著作权法》第五十条允许为软件反向工程研究避开技术措施，但不得向他人提供该技术手段；《计算机软件保护条例》第十七条允许为学习研究内含设计思想原理而使用，第六条保护不延及思想 / 处理过程 / 操作方法。多数商业软件用户协议禁止反编译，「研究 / 分析」通常有豁免，「重建 / 复刻」无明确豁免。

## 交付要求

每条结论附 `evidence_id` + 证据类型（观察 / 推断），列出未知与局限；说明验证方式、覆盖范围、环境与缺口。涉及重建时只提供功能规格并提示净室与法律边界。
