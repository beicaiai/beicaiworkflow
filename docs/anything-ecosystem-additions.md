# Anything 生态补充能力清单（前次分析遗漏项）

- **调研日期**：2026-11-29
- **方法**：GitHub Search API 三轮扫描（`anything in:name stars:>50` 取前 100；`created:>2026-09-01` 取 40；README 在线读取）
- **结论**：前次 7 项目覆盖的是「逆向—迁移—性能—安全—流量—防御」主干，**遗漏了 6 类能力**：知识结构化、软件 Agent-Native 化、外部数据接入、减枝、完成定义/自学习、产出物生成。另有企业网关与案例验证两个支撑层。

---

## 0. 必补六类（直接改变工作流形态）

| # | 遗漏能力 | 项目 / star | README 证据要点 | 补到工作流的哪里 |
|---|---|---|---|---|
| 1 | **代码知识图谱 + 多 agent 分析 + 交互 dashboard** | `Egonex-AI/Understand-Anything` / 94.9k | "Turn any codebase, knowledge base, or docs into an interactive knowledge graph you can explore, search, and ask questions about"；对每个文件/函数/类/依赖建图；支持 Codex、Claude Code、Cursor、Copilot 等 | **01 侦察之后新增「理解层」**：agent 动代码前先看全局依赖图，避免盲改 |
| 2 | **任意软件 Agent-Native 化 + CLI Hub + 轨迹回放** | `HKUDS/CLI-Anything` / 67.8k | "Making ALL Software Agent-Native"；`cli-hub install <name>`；18 个 demo 应用、2,461 个通过的测试；preview / live preview / trajectory loops 产出 CAD、3D、图表、字幕等真实工件 | **00/01**：把没有 CLI 的目标软件先变成可调用工具；trajectory loops 可直接作为 03 门禁的回放源 |
| 3 | **网站 → API + 自愈 + 共享目录** | `goodnight000/api-anything` / 4.0k | "114 sites and 323 read operations"；优先纯 HTTP（`tier:1`），失败回退浏览器；站点变更可 repair；共享 catalog + `--local-only`；MCP/CLI/代码三入口 | **旁路 01**：替代「analyzer 抓包 → 手工写复现代码」这一段，直接产出可调用 API |
| 4 | **无 API 遗留软件 → REST/MCP/CLI 桥** | `Artesiana/bridge-anything` / 61 | 用 REA 找到数据在库和读写路径，再建薄桥；**7 步每步有检查**；产出 `BRIDGE.md`（映射+证据）、`UNKNOWNS.md`、`DATA-PROTECTION.md`；写入路径必须先观察软件自己怎么写 | **旁路 01**：授权遗留系统（ERP/医疗/税务软件）的数据接入，补上工作流完全没有的「取数」环节 |
| 5 | **减枝：删死代码/依赖/资源，每刀验测试，坏刀回退** | `EL4CTEO/shrink-anything` / 431 | "Less code. Same tests passing."；`scan/cut/task/weigh/verify/undo/report`；每批 cut 失败会二分定位并回退；测试文件永不改；`undo` 逐字节恢复；18 语言；demo 应用 token 减少 46% | **新增 03.5 减枝阶段**：03 门禁通过后做精简，再回 03 复验；`undo` 保证可逆 |
| 6 | **完成定义 checklist + 双轮审查 + 自学习** | `Speedrunlab/reverse-engineer-anything-self-learning-loop` / 154 | 构建前把清单写成「一条可测行为 + 输入 + 期望 + 检查方式 + 层级（must/should/out of scope）」，操作者签字；连续两轮审查通过才算完成；停滞两轮/预算耗尽即停；把 checklist 模式与修复配方沉淀回 skill | **00 接入**：先定义 100%，再开工；**03 门禁**用同一 checklist 判定，避免"看起来像" |

---

## 1. 支撑层补充

| 能力 | 项目 / star | 要点 | 插入位置 |
|---|---|---|---|
| **字节级匹配反编译** | `giveen/decomp.anything` / 109 | decomp.wtf 活跃 fork；写 C/C++ 用原编译器编译后**逐字节比对**；MIPS/PPC/ARM/x86/x86-64 matcher；RE console 是 REA 工具目录的 GUI；本地优先、无上传 | **03 强化档**：行为等价之上加字节等价，用于确实需要二进制级复刻的场景 |
| **自动生成生产级 Skill** | `AgentSkillOS/SkillAnything` / 485 | "A Skill that generates Skills"；7 阶段 `Analyze→Design→Implement→Test→Benchmark→Optimize→Package`；一次输出 claude-code / openclaw / codex / generic 四套 | **编排层自举**：新增工具时不再手写 SKILL.md |
| **企业 MCP 网关 + 角色权限** | `HelpCode-ai/anythingmcp` / 850 | 自托管网关；960 connectors / 12,000+ tools（SAP、Odoo、weclapp、Amazon Seller）；52 个无需 API key；公司知识图谱 + memory + skills，按角色限权；AGPL-3.0 | **编排层**：企业系统连接与权限治理（注意 AGPL 传染性） |
| **本地知识底座 / 多模态 RAG** | `HKUDS/RAG-Anything` / 24.9k；`Mintplex-Labs/anything-llm` / 68.7k | 全模态 RAG；AnythingLLM 本地优先、多用户、向量库、文档流水线 | **证据总线后端**：把 evidence bundle 入库供 agent 检索，而不是每次重新读文件 |
| **UI/UX 质量体检** | `erkamyaman/unslop-anything` / 519 | 5,008,684 条应用评论研究；33 条检测规则；零依赖；6 个 agent 可用；web 与移动端不同反射 | **04 之后新增 UI 质检**：补上工作流完全没有的"设计质量"维度 |
| **产出物生成（办公/设计/学术）** | `yb2460/harness-anything` / 3.3k | WPS/Office COM 47 命令；Zotero 27 个学术 skill；Illustrator COM；PPT 引擎含逐页渲染目检与文本溢出检查 | **05 交付**：把报告变成 PPT/论文/海报等最终工件 |
| **案例库与事实核查** | `AIshihzong/awesome-reverse-engineer-anything` / 984；`maluramichael/...` / 467 | 用 `REA`/`AI-RE`/`Rebuild`/`Claim?` 标签区分"真用了 REA"还是自称；六个最热案例中只有一个在仓库里明确写了用 REA；每周 digest | **01 之前**：先查有没有同类案例可复用；**03 参考**：对照他人验收方式 |
| **DSH 接入层（老板环境专用）** | `Fanqi89/dsh-craft-anything` / 476 | `mcp__craft__*` 桥接本地 CLI；净室/深度模式**桥内热切换、DSH 不重连、在途调用不失败**；解压前校验 SHA256；下载测速选镜像 | **编排层适配**：如果主力换到 DSH，直接用这个而不是自己写桥 |

---

## 2. 明确不纳入的（避免误判）

| 类别 | 例子 | 原因 |
|---|---|---|
| CV 基础模型 | Segment-Anything、Depth-Anything、Grounding-DINO、Inpaint-Anything、MeshAnything、Track-Anything | 名字撞 "anything"，但与软件工程工作流无关 |
| 同名仿冒/教学仓库 | `NabilRFG12/Reverse-Engineer-anything`、`valorisa/Reverse-Engineer-Anything` | REA README 明确警告相似仓库名不代表官方；只做文档或翻译，无独立能力 |
| 娱乐/垂直工具 | `cranebeaker/coop-anything`（单机游戏改联机）、`paveldevyatov/refund-anything-ai-prompt`（退款话术） | 与工具链目标无关 |
| 内容生成 | `Vincentwei1021/anything2explainer`、`QuZhan51496/paper2anything` | 通用内容生产，不属于逆向/迁移/防御闭环（若做论文交付可按需引入） |

---

## 3. 对工作流设计的具体改动

已在 `analysis/workflow-design.md` 中同步：

1. **00 接入**：增加「完成定义 checklist」与「案例库预检」
2. **01 侦察**：增加 Understand-Anything 理解层、bridge-anything / api-anything 数据接入旁路
3. **02 构建**：增加 CLI-Anything 把目标软件 Agent-Native 化
4. **03 等价门禁**：增加 decomp.anything 字节级强化档
5. **新增 03.5 减枝**：shrink-anything，`cut → 回 03 复验 → undo`
6. **04 加固审计**：增加 unslop-anything UI 质检
7. **05 交付**：增加 harness-anything 产出办公/学术工件
8. **编排层**：增加 SkillAnything 自举、anythingmcp 企业连接、知识底座
9. **落地顺序**：新增 P6（知识/企业层），并说明哪些是「必补」哪些是「按需」

---

## 4. 取舍判断：哪些真有用

| 级别 | 项目 | 判断依据 |
|---|---|---|
| **A 直接进主干** | `shrink-anything` | 补上工作流完全没有的「减枝 + 可逆回退」，且验证逻辑（测试数不减、坏刀 undo）可直接当门禁用 |
| | `self-learning-loop` | 解决「什么叫 100%」这个前置问题；checklist 签字 + 连续两轮通过是可机械判定的 |
| | `decomp.anything` | 字节级匹配比行为等价更硬，作为 03 强化档，不需要时可关 |
| | `bridge-anything` | 唯一能处理「无 API 遗留系统取数」的能力，且每步有证据、写入路径受控 |
| | `SkillAnything` | 编排层自举，新增工具时省掉手写 SKILL.md |
| **B 按需引入** | `Understand-Anything` | 大代码库（>20 万行）才值；小项目用 rea 的工具级证据就够了 |
| | `api-anything` | 只在需要稳定外部网站数据时代替手工复现；已自带 114 站点 |
| | `unslop-anything` | 产物是面向用户的 UI 时才有意义；库/CLI 项目跳过 |
| | `harness-anything` | 只有需要 PPT / 论文 / 海报等最终工件时才装 |
| | `CLI-Anything` | 目标软件没有 CLI 且需要 agent 驱动时才用 |
| **C 暂缓** | `anythingmcp` | 960 连接器很强，但 AGPL-3.0 + 企业场景，个人项目引入成本大于收益 |
| | `RAG-Anything` / `anything-llm` | evidence 量大到文件检索吃不消时再上，否则多一层维护 |
| **D 不进** | `dsh-craft-anything` | 官方 `craft-anything-cli mcp` 已被通用 agent 直接支持，这层桥只服务于 DSH |
| | `anything-analyzer` | 主干不需要；只有必须 MITM 抓手机/桌面 App 流量时才启用 |
| | CV 类 / 同名仿冒仓库 | 与软件工程工作流无关，或是文档翻译，无独立能力 |

---

## 5. craft-anything 是否需要「自定义拆解」

**不需要。** 源码层面已经拆好了：

- `apps/` 下三个独立 app：`craft-anything`（egui GUI）、`craft-anything-cli`（CLI + MCP）、`craft-anything-web`（WASM）
- `apps/craft-anything-cli/Cargo.toml` 的依赖为 `engine / engines / evidence / platform / mcp / ai / setup + clap + ctrlc`，**没有 `craft-anything-ui-egui`**
- 因此 `cargo install --path apps/craft-anything-cli` 编译出的二进制完全不含 GUI，也不含 egui/winit/GTK 依赖

`dsh-craft-anything` 并不是「拆解方法」，它只是把官方 CLI 的 MCP 通过 DSH 自带的 `@deepseek-ai/dsh-mcp-client` 接进 DSH 的适配层。通用 agent 直接用 `craft-anything-cli mcp` 即可，无需复刻这层桥。

若确实要进一步裁剪（例如去掉 AI 层只留研究工具、去掉 Ghidra 依赖），许可证 MIT OR Apache-2.0 允许改；但官方 CLI 已是最小可用集，改动收益低、维护成本高。
