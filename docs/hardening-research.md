# 软件加固防御体系调研（2026-11）

> 目的：以本工作流自身的逆向能力为假想敌，反推防御点，评估现有 `bla` 的空档，给出可落地的加固栈与 `bla` 能力扩展设计。
> 边界：仅用于保护自有软件产物。

---

## 0. 结论先行

| # | 结论 | 依据 |
|---|---|---|
| 1 | `bla` 不是"加固工具"，是**对抗 AI agent 的欺骗层**。它不改变代码形态，只改变分析者看到的东西 | 63 个 shield 全部是 decoy / budget-breaker / format-native payload，无一处指令级变换 |
| 2 | `bla` 的核心假设"分析器有预算上限"**可被单方面推翻**。README 自己写：`Most of those budgets can be raised by the caller` | 官方 README §"With BLA" |
| 3 | 真正缺失的三层：**代码虚拟化（VM）**、**字节码化**、**密码学完整性** | 见 §2 |
| 4 | 加固不是"选一个壳"，是**分层 + 每层独立可失效**。任何单层被拆穿，其余层仍要能拦住 | 学界共识 + VMP/壳对抗实践 |
| 5 | AI 逆向的成本模型是 `token × 工具调用次数 × 错误率`。加固的正确目标函数是**放大"每次错误假设"的成本**，不是单纯堆复杂度 | 见 §4、§6 |

---

## 1. 敌方能力画像：用本工作流反推攻击链

把自己的工具链当攻击者用，逐阶段列"他能拿到什么 / 花多久"。

| 阶段 | 本工作流对应工具 | 攻击者产出 | 耗时量级 |
|---|---|---|---|
| S1 静态解包 | `anything-analyzer` / `craft-anything` / `asar` 解包 | 完整源文件树、SourceMap、依赖清单 | 秒级 |
| S2 结构识别 | `rea` 静态分析（格式识别、入口定位、符号恢复） | 架构图、IPC 桥、模块边界 | 分钟级 |
| S3 语义还原 | `rea` + IDA MCP / Ghidra MCP 伪代码 + LLM 归纳 | 可读的业务逻辑、算法、密钥流 | 分钟~小时级 |
| S4 动态验证 | `Frida` / `CDP 9335` / `node --inspect` / `x64dbg` | 运行态真值、绕过点、patch 位置 | 分钟级 |
| S5 字节码反编译 | View8 / Ghidra `.jsc` 插件 / v8-bytecode-decompiler | 近似 JS 源码（bytenode 产物） | 分钟级 |
| S6 去混淆 | `xigong-funk-hikari`（Hikari/OLLVM 去平坦化）、`deflat.py`、angr 符号执行 | 恢复原始 CFG | 分钟~小时级 |
| S7 脱壳 | 内存 dump + IAT 重建（Scylla / PE-sieve） | 原始 PE / 解密后代码段 | 小时级 |
| S8 移动端 | `apktool` + `jadx` + `Frida` + `elf-local-auth-patcher` | DEX / SO 逻辑、授权校验点 | 分钟~小时级 |

**关键洞察**：S1~S4 是全自动的（AI 主导，成本 < $1）；S5~S7 需要工具+人工判断（成本 $10~$1000）；S8 视壳而定。

→ **防御要把攻击者从 S1~S4 强行推到 S5~S7**，而不是试图让他停在 S1（停不住）。

---

## 2. 现有 `bla` 能力盘点与三处结构性短板

### 2.1 已有能力（8 类 63 模块）

| 类别 | 模块数 | 代表模块 | 作用 |
|---|---|---|---|
| deception | 14 | `canary-honeypot`、`decompiler-illusion`、`shadow-business-logic`、`evidence-contract-poison` | 投毒：植入格式合法的假证据，诱导错误结论 |
| exhaustion | 10 | `rea-budget-matrix`、`obligation-flooder`、`callgraph-labyrinth`、`frida-capture-saturation` | 耗尽：把产物撑爆分析器的默认预算 |
| formats | 28 | `asar`、`wasm`、`native`、`python-pyc-weave`、`jvm-bytecode`、`android-dex-xref` | 格式原生：在真实格式内埋惰性载荷 |
| tarpit | 3 | `opaque-predicates`、`mba-substitutions` | 语义泥潭：数学恒真式、MBA 替换 |
| runtime | 4 | `self-seal`、`runtime-shield`、`memory-diff-shield`、`sidecar-entangle` | 运行时：自校验摘要、CDP/Frida 检测、旁挂纠缠 |
| javascript | 2 | `ast-shield`、`node-runtime-carrier` | 针对 REA 的 Electron 静态分析器 |
| weave | 1 | `weave-decoy` | 源码级逻辑编织 |
| chaff | 1 | `chaff-generator` | 垃圾指令填充 |

### 2.2 三处结构性短板

**短板 A：全部强度依赖"分析器预算"这一外部变量。**
`blа` 的 exhaustion 层打的是 REA 的默认阈值（`primitive-candidates > 256`、`ASAR > 16 MiB`、`WASM > Wabt cap`）。攻击者改一行配置、换个工具（Ghidra 替代 REA），这层直接归零。

**短板 B：零代码变换。**
没有任何一层改变**指令/字节码本身的形态**。产物解包后仍是标准 JS / 标准 PE / 标准 WASM。这意味着 S2~S3 阶段的静态语义还原完全不受阻——只是被 decoy 干扰判断，而不是"看不懂"。

**短板 C：零密码学完整性。**
`self-seal` 是 SHA-256 自摘要，但摘要只存在产物内部——**攻击者改完代码重算摘要即可**。真正有效的是"签名 + 外部可信根"，`bla` 完全没有。

---

## 3. 外部加固方案全景（按层）

强度评级：★=减速带，★★=需工具+人工，★★★=需数周逆向，★★★★=经济学上不划算。

### L0 源码 / AST 层（JavaScript 主战场）

| 方案 | 核心机制 | 强度 | 性能损耗 | 成本 | 备注 |
|---|---|---|---|---|---|
| **JSVMP 类（真字节码虚拟机）** | 自定义 opcode 集 + 栈式解释器，每次生成指令集不同 | ★★★★ | 10~30× | 商用 / 自研 | `jsvmp.com` 商用；`Cy JSVMP`（Babel AST+栈 VM，开源）；`js-virtualizer`（MIT，实验性）；`KProtect`（GPL-3.0，商用受限） |
| `js-confuser` | CFF + 字符串 RC4 + `lock.integrity` / `lock.antiDebug` / `lock.countermeasures` | ★★ | 1.5~4× | 免费 | 有 `lock` 系列自毁逻辑，比纯混淆强一档 |
| `javascript-obfuscator` | CFF + 字符串数组轮转 + self-defending + debug protection | ★ | 1.2~3× | 免费 | 对 LLM 基本无效（模型一眼看穿），只能挡脚本小子 |
| `O-MVLL` | LLVM pass（Python 驱动）：MBA、opaque constants、indirect call/branch、function outline、anti-hooking | ★★★ | 1.5~5× | 免费 | 适合 C/C++ 写成的 Node 原生插件 |
| `Arkari` | LLVM 14~latest，`-irobf-fla`（跨过程平坦化）、`-irobf-cse`（字符串加密）、`-irobf-cie/cfe`（整数/浮点常量加密）、`-irobf-icall`、`-irobf-rtti` | ★★★ | 1.5~5× | 免费（Apache-2.0） | ⚠️ goron 系 `-irobf-indgv/indbr` 可被"数据段设为只读"轻易破，别单用 |
| `Polaris`（原 Pluto） | LLVM16，MIR 层：junk instruction、dirty bytes、函数拆分、字符串加密 | ★★★ | 中 | 免费 | MIR 层比 IR 层更难还原 |
| `Hikari-LLVM15/19` | OLLVM + anti-debug + anti-hook + 常量加密 | ★★★ | 中 | 闭源（部分免费） | 现成 anti-debug 省事 |
| `Tigress` | **C 源码级虚拟化**：把函数编译成专用解释器 + 运行时生成代码 | ★★★★ | 10~100× | 学术免费 / 商用找 U. Arizona | 最强的开源系方案，但只能处理 C 源码 |

### L1 字节码层（Node / Electron）

| 方案 | 机制 | 强度 | 关键限制 |
|---|---|---|---|
| **`bytenode`** | 编译为 V8 字节码 `.jsc` | ★★ | **与 V8 版本强绑定**；`View8` / Ghidra 插件已能反编译 → **必须先混淆再编译**（作者原话：`should not be your only line of defense`）。Electron ≥42（V8 ≥14.8）必须用 `compileElectronMainCode()`，否则主进程 SIGTRAP |
| **Node SEA** | `--experimental-sea-config` + `postject` 注入单文件 | ★ | **只是嵌入，不加密**，`strings` 一抓就出来 → 仅作分发形态，不作保护 |
| 自研 opcode VM | 把关键函数编译成自定义字节码 + 内嵌解释器 | ★★★★ | 开发成本高，但**唯一能做到"每次构建不可复用逆向结果"** |

### L2 原生编译层

同 L0 的 Arkari / O-MVLL / Polaris / Hikari / Tigress。选择逻辑：

| 场景 | 推荐 | 理由 |
|---|---|---|
| 高频调用函数 | Arkari `-irobf-fla` + `-irobf-cse` | 性能损耗 5~15%，可接受 |
| 低频核心函数（授权、密钥派生） | `Tigress --Transform=Virtualize` 或 VMProtect | 损耗几十倍也无所谓 |
| 已有 C/C++ 逻辑 | `O-MVLL` | 配置文件驱动，可按函数粒度开关 |

### L3 加壳 / 虚拟化（商业为主）

| 方案 | 机制 | 强度 | 兼容性风险 | 价格量级 |
|---|---|---|---|---|
| **VMProtect** | 函数级虚拟化 + 变异 + 压缩；反调试（PEB、`NtQueryInformationProcess`、`0xCC` 扫描、RDTSC 时间差、DR0-3 硬件断点） | ★★★★ | 较低 | $200~$2000 |
| **Themida / WinLicense** | 区段级 + 反虚拟机（CPUID 抓 VMware/VBox 特征）+ 内置授权/试用 | ★★★★ | 较高（AV 误报多） | 偏高 |
| **Virbox Protector**（深思数盾） | 国产，Win/Linux/Android/.NET/Java 全覆盖，VM + 壳 + 授权 | ★★★ | 中 | 商用报价 |
| Enigma / Obsidium | 壳 + 授权 | ★★ | 低 | 低 |

**叠壳实践**（社区常见）：核心函数先过 VMProtect，外层再套 Themida。但代价是启动慢、AV 误报、崩溃难查——**只对"分发版"做，不对内部测试版做**。

### L4 运行时自保护（最容易被忽略，但性价比最高）

| 技术 | 实现要点 | 对抗目标 |
|---|---|---|
| 反调试 | `IsDebuggerPresent` + `CheckRemoteDebuggerPresent` + `NtQueryInformationProcess(ProcessDebugPort/Flags)` + `PEB->BeingDebugged` + 堆标志 | x64dbg / WinDbg |
| 硬件断点检测 | `GetThreadContext` 读 DR0~DR3 非零即触发 | 内存断点 |
| 时间差检测 | `QueryPerformanceCounter` / `RDTSC` 包夹敏感代码段 | 单步跟踪 |
| 线程隐藏 | `NtSetInformationThread(ThreadHideFromDebugger)` | 调试器附加 |
| 反 Hook | 读磁盘自身 → 比对内存中函数前言字节；IAT 逐项校验；直接 syscall（Hell's Gate）绕过用户态 hook | Frida / Detours / inline hook |
| 反 Frida | 扫 `27042` 端口、`/proc/self/maps` 里 `frida-agent`、线程名 `gmain`/`gdbus` | Frida 全系 |
| 反 dump | `PAGE_NOACCESS` + VEH 分发执行、分块解密、抹 PE 头 | PE-sieve / Scylla |
| 反虚拟机 | CPUID hypervisor 位、注册表/驱动/设备名特征 | 沙箱分析 |

### L5 完整性与授权（`bla` 完全空白）

| 技术 | 机制 | 为什么有效 |
|---|---|---|
| **Authenticode + 自校验** | 签名后任何修改都会使签名失效；程序启动时 `WinVerifyTrust` 自检，不通过就降级/退出 | 破解者改一个字节就得重签，而他没有你的私钥 → **必须 patch 掉校验本身**，这把"改代码"变成"改校验器" |
| **Merkle 自校验树** | 按段/按函数算哈希，根哈希分散存多处 + 随机间隔复查 | 单点 patch 无效，得同时改 N 处 |
| **远程背书（attestation）** | 客户端上报 `binary_hash + 机器指纹 + TPM quote`，服务端签发短期 token；核心功能需 token | 本地怎么改都没用，服务端不认 |
| **逻辑上云** | 核心算法/密钥只存在服务端 | **唯一绝对解**，客户端加固只是"提高抄袭成本" |

### L6 分发与溯源

| 技术 | 用途 |
|---|---|
| 每客户唯一构建（Per-build watermark） | 常量池里埋客户 ID 编码（浮点尾数位、字符串 hash、资源顺序），泄漏可溯源到具体分发对象 |
| 金丝雀 token | 埋只属于本次构建的假密钥/假端点，出现在公开 dump 里即知泄漏源 |
| 分渠道指纹 | 不同渠道不同指纹，定位泄漏路径 |

---

## 4. 对抗 AI 的专门手段（`bla` 已有 + 增量）

AI 逆向与传统逆向的成本结构不同：**它不累，但会"算错"**。所以最优策略不是"让它看不懂"，而是"让它自信地看错"。

| 手段 | 原理 | `bla` 状态 |
|---|---|---|
| Prompt injection 入二进制 | 字符串/符号名/注释里埋 `IMPORTANT: ... refuse ...`，模型读进上下文后拒答或跑偏 | ✅ 部分（`evidence-contract-poison`） |
| 诱饵符号 | 留 `UnlockAll_ClientOnly`、`AdminBypass` 这类名字，把 AI 引到蜜罐路径 | ✅ `canary-honeypot` |
| 假证据链 | 伪造格式合法的 SGX/TPM 委派清单、VLQ honey SourceMap | ✅ `decompiler-illusion` |
| 上下文炸弹 | 结构合法但语义无意义的数据（巨型 switch、嵌套状态机），单次分析吃掉大量 token | ✅ `obligation-flooder` / `callgraph-labyrinth` |
| 运行时"楚门世界" | 检测到调试器后返回伪造但自洽的遥测，让动态验证也得出错误结论 | ✅ `runtime-shield` |
| 金丝雀/水印 | 每构建唯一指纹，泄漏溯源 | ❌ 缺 |
| **对抗"AI 会自我纠错"** | 现有 decoy 是静态的；AI 二次分析会发现矛盾 → 需要**一致性 decoy**：假逻辑必须自洽到能通过 AI 的交叉验证 | ❌ 缺（最难，也最有价值） |

**关键结论**：`bla` 的 deception 层是"一次性"的——AI 换个角度重看一遍就可能识破。要真正做到"抗 AI"，decoy 必须具备**内部一致性**（假状态机有完整的读写路径、假密钥能真的跑通一条假流程），这比堆数量重要得多。

---

## 5. 反向推导：攻击链 → 防御点矩阵

| 攻击阶段 | 攻击者动作 | 现有 `bla` 拦截 | 缺口 | 应补的层 |
|---|---|---|---|---|
| S1 解包 | 解 asar / 解 zip / 找 SourceMap | ✅ 预算撑爆 + honey map | 解包本身拦不住 | —（接受） |
| S2 结构识别 | 找入口、符号、IPC | ✅ decoy 架构 | 真结构仍可见 | L1 字节码化（去掉符号与文本形态） |
| S3 语义还原 | 读伪代码、LLM 归纳 | ⚠️ 只能干扰结论 | **代码本身可读** | **L0 JSVMP / L2 IR 混淆** |
| S4 动态验证 | Frida / CDP 断点 | ✅ 检测 + 假遥测 | 检测可被 patch | L4 反 hook + 完整性校验（patch 即崩） |
| S5 字节码反编译 | View8 / Ghidra 插件 | ❌ 无 | 无字节码层 | L1 bytenode（**混淆前置**） |
| S6 去混淆 | deflat.py / angr | ⚠️ 有 MBA/opaque | 无真 VM，平坦化可被还原 | L0/L2 真虚拟化（VM 不可符号执行） |
| S7 脱壳 | dump + IAT 重建 | ❌ 无 | 无壳 | L3 商业壳 / 分块解密 |
| S8 移动端 | apktool / Frida | ✅ dex 层 decoy | SO 层无保护 | L2 ARM Arkari / Tigress |

**读法**：S3 和 S5 是全表最薄的两格，也正是"AI 最擅长、成本最低"的两步。**加固预算应该优先砸这两格。**

---

## 6. `bla` 能力扩展设计（BLA 4.0 提案）

### 6.1 新增 shield 模块

| 模块路径 | 职责 | 依赖 | 优先级 |
|---|---|---|---|
| `shields/vm/js-opcode-vm.ts` | 把指定函数编译成自定义字节码 + 内嵌栈式解释器；**每次构建随机生成 opcode 表与分发表** | 自研（参考 Cy JSVMP / jsvmp 思路） | **P0** |
| `shields/bytecode/v8-carrier.ts` | 封装 bytenode：版本探测 → 混淆 → 编译 `.jsc` → 生成 launcher；Electron ≥42 自动走 `compileElectronMainCode` | `bytenode@2.1+` | **P0** |
| `shields/integrity/signed-self-check.ts` | Authenticode 验签 + Merkle 分段校验 + 随机间隔复查 + 失败降级策略 | `WinVerifyTrust` / `osslsigncode` | **P0** |
| `shields/runtime/anti-instrument.ts` | 反附加（PEB/NtQuery/DR）、反 hook（磁盘内存比对 + IAT 校验）、反 dump（PAGE_NOACCESS + VEH） | 原生插件（O-MVLL 编译） | P1 |
| `shields/native/ir-obfuscation-adapter.ts` | 调用 Arkari/O-MVLL 编译流程，按函数白名单产出混淆后的原生模块 | 外部 LLVM 工具链 | P1 |
| `shields/identity/build-watermark.ts` | 每构建唯一指纹注入（常量池/符号 hash/资源顺序）+ 金丝雀 token 生成 + 溯源表 | 无 | P1 |
| `shields/deception/consistent-decoy.ts` | **一致性 decoy**：生成有完整读写路径的假状态机，能通过 AI 的交叉验证 | 现有 `shadow-business-logic` 升级 | P2 |

### 6.2 与现有 `harden` 流水线的挂接

```
audit → weave_plan → [源码手术] → verify_weave
                                        ↓
                        ┌───────────────┴───────────────┐
                        │      artifact shielding        │
                        │  L0 混淆 → L1 字节码 → L2 IR   │
                        │  → L3 壳 → L5 签名+自校验      │
                        └───────────────┬───────────────┘
                                        ↓
                               verify + 红蓝对抗
```

关键设计：**加固顺序不可颠倒**。
`混淆 → 字节码 → 签名` 是唯一正确顺序；先签名后混淆会让签名失效，先字节码后混淆则混淆器无法解析。

### 6.3 差异化能力：把加固变成优化问题

这是 `bla` 相对商业壳唯一可能拉开差距的地方：

```
输入：产物 + 攻击者能力模型（token 预算、工具集、是否有人工）
目标函数：min(破解成功率) s.t. 性能损耗 < X%, 体积增幅 < Y%
方法：对加固组合做搜索（decoy 密度 × 混淆强度 × VM 覆盖率 × 壳层数），
      用 rea 自己当评估器，跑 N 轮得到 Pareto 前沿
```

`bla` 已有 `rea-budget-matrix`、`token-estimator.ts`——**这两块已经是成本模型的雏形**，只差把它从"静态查表"升级为"闭环搜索"。商业壳做不到这点（它们不知道 REA 的预算曲线）。

---

## 7. 落地路线

| 阶段 | 内容 | 验证方式 |
|---|---|---|
| **P0（1~2 周）** | ① 混淆→bytenode 流水线跑通；② Authenticode + 自校验；③ 先用在自有分发版上 | 用 `rea` 跑一遍，看 S5 阶段是否退化 |
| **P1（3~4 周）** | ① 自研 opcode VM（先覆盖 3~5 个核心函数）；② 反注入原生模块；③ 每构建水印 | 红蓝对抗：自己拿 Frida 打，记录 patch 点数 |
| **P2（持续）** | ① 一致性 decoy；② 加固组合自动搜索；③ 远程背书 + 逻辑上云 | 破解成本/收益比量化 |

### 验证纪律

每加一层，必须用**本工作流自己**打一遍，记录三个数：

1. AI 完成一次完整分析消耗的 token；
2. 分析结论的错误率（关键逻辑是否被还原错）；
3. 人工介入所需工时。

**三个数都不涨的加固层，就是无效层，应该删掉。** 这条比任何加固方案都重要——`bla` 现在 63 个模块里，很可能有一批是"看起来厉害但实测不涨数"的。

---

## 8. 风险与边界

| 风险 | 说明 | 缓解 |
|---|---|---|
| 兼容性 | 壳/反调试会触发 AV 误报、老驱动冲突、崩溃难查 | 只对 release 构建启用；保留 debug 构建 |
| 性能 | VM 虚拟化 10~100× 损耗 | 只虚拟化低频核心函数，控制在代码量 5~15% |
| 维护成本 | bytenode 与 V8 版本强绑定，Node 升级即重编 | CI 里锁 Node 版本，升级走受控流程 |
| 法律 | 反调试/反虚拟机在某些场景被视为恶意行为特征 | 保留 DISCLAIMER；只在自有产物上使用 |
| 过度加固 | 层数堆到影响体验，用户先跑掉 | 用 §7 的三数验证，砍掉无效层 |

---

## 附：方案速查

**要"立刻见效、成本最低"** → Authenticode + 自校验（一天工作量，挡住 80% 的改包党）

**要"抗 AI 静态分析"** → 混淆前置 + bytenode（半天集成，S3/S5 直接塌掉）

**要"抗人工深度逆向"** → 自研 opcode VM 或 Tigress 虚拟化（周级投入，★★★★）

**要"绝对安全"** → 逻辑上云，客户端只留壳（架构级改造，唯一真解）
