# 七工具协同工作流设计

- **目标**：把 rea / craft-anything / rust-anything / safe-anything / fast-anything / anything-analyzer / bla 的能力编排成一套可复用工作流
- **日期**：2026-11-29
- **前提**：本次仍是设计，未安装任何工具、未改动系统配置

---

## 0. 结论

**不要平铺串接 7 个工具。** 正确结构是：

> **一个编排层 + 一条证据总线 + 两条按对象分离的环路**

- **外环（自己的产品）**：接入 → 构建/迁移 → 等价门禁 → 加固审计 → 交付
- **内环（授权的外部目标）**：侦察 → 证据 → 复刻/理解，**只产出理解，不进入自己的发布链**
- **攻防对象硬性隔离**：`rea`/`analyzer` 分析外部，`bla`/`safe` 保护自己。对同一产物同时跑攻与防 = 自己打自己，必乱。

三个工具簇的职责：

| 簇 | 工具 | 在工作流中的角色 |
|---|---|---|
| 理解 | anything-analyzer、rea、craft-anything | 产证据、产复刻基线 |
| 转化 | rust-anything、fast-anything | 产等价实现、产性能收益 |
| 防御 | bla、safe-anything | 产加固产物、产合规报告 |

---

## 1. 为什么不能平铺：三组根本冲突

| 冲突 | 表现 | 解法 |
|---|---|---|
| **攻防对立** | rea 拆解，bla 阻止拆解；同一产物同时跑互相干扰 | 按对象分环，自己产品只走防御线 |
| **目标异构** | analyzer 吃流量，rea 吃二进制，rust/fast 吃源码，safe 吃代码文本 | 统一 **artifact 契约**，不统一工具接口 |
| **判定粒度不一** | gate / verify / check 各自判定「通过」 | 门禁收口到单一 03 阶段，任一失败即停 |

---

## 2. 流水线：六个主阶段 + 一个减枝闭环

| 阶段 | 工具 | 输入 | 输出 | 门禁 | 失败动作 |
|---|---|---|---|---|---|
| **00 接入** | 人工 + manifest + self-learning-loop + 案例库 | 目标路径、归属、授权范围、**完成定义 checklist** | `00-intake/manifest.json` + `checklist.md` | 授权明确 + checklist 已签字 | **停机，不进下一阶段** |
| **01 侦察** | analyzer（流量）+ rea（静态/动态）+ Understand-Anything（知识图谱）；旁路 bridge-anything / api-anything | 授权目标 | `01-recon/evidence/` + 知识图谱 + bridge 契约 | 证据覆盖目标面；每个映射有证据 | 补采集，最多 2 轮 |
| **02 构建** | craft（复刻）/ rust（整仓）/ fast（热点）+ CLI-Anything（把目标软件 Agent-Native 化） | 上一阶段证据或自有源码 | `02-build/` + 回放清单 | 编译通过、TASK/crate 生成 | 回退到上一阶段 |
| **03 等价门禁** | rust `gate` / fast `verify` / craft `check`；强化档 decomp.anything（字节级） | 回放清单 + 构建产物 | `03-gate/replay.json` | **全部录制用例匹配**（checklist 逐项） | 回 02，最多 3 轮 |
| **03.5 减枝** | shrink-anything | 已过门禁的产物 + 用户自己的测试 | `03.5-shrink/` + `undo` 记录 | 测试数不减、退出码为 0 | 坏刀二分定位并 `undo` |
| **04 加固审计** | bla `harden` → safe `scan` → unslop-anything（UI 质检） | 已通过门禁的产物 | `04-harden/mirror/` + `report.sarif` | 无 high/critical、无 AI 味规则命中 | 修复后重跑 04 |
| **05 交付** | harness-anything（PPT/文档/学术工件）+ 报告脚本 | 上述全部 | `05-deliver/report.md` + 工件 | 可逆路径已验证 | 停止发布 |

**关键分支**：若目标就是自己产品且已有源码，**从 02 或 04 直接切入**，不必跑 01 侦察。01 只用于有授权的外部目标。

### 2.5 生态补漏（2026-11-29 扫描结果）

前次只覆盖了逆向—迁移—性能—安全—流量—防御主干。GitHub 全量扫描后又补进 6 类缺失能力，完整清单与证据见 `analysis/anything-ecosystem-additions.md`：

| 缺口 | 补进的工具 | 插入位置 |
|---|---|---|
| 全局理解（代码知识图谱） | Understand-Anything | 01 后 |
| 软件 Agent-Native 化 | CLI-Anything | 02 前 |
| 外部数据接入 | api-anything、bridge-anything | 01 旁路 |
| 减枝与可逆回退 | shrink-anything | 新增 03.5 |
| 完成定义与自学习 | self-learning-loop | 00 + 03 |
| 设计质量与最终工件 | unslop-anything、harness-anything | 04 后 + 05 |

**三条新增硬规则**：

1. **先定义 100%**：00 阶段必须产出逐项可测的 checklist（行为 + 输入 + 期望 + 检查方式 + must/should/out-of-scope），操作者签字；03 用同一 checklist 判定，连续两轮全过才算完成。停滞两轮或预算耗尽即停。
2. **减枝必须复验**：03.5 的每一刀都要跑用户自己的测试且测试数不减；失败批次二分定位并逐字节 `undo`，不许人工判断"应该没问题"。
3. **写入路径必须被观察过**：bridge-anything 式的数据接入，只走软件自己用过的写路径；每个表/列/写入点都要有 REA 证据，不许 agent 凭表名推断。

---

## 3. 证据总线（artifact 契约）

```text
pipeline/
  00-intake/{manifest.json,checklist.md}  # 目标/归属/授权/预算 + 逐项可测的完成定义
  01-recon/{evidence,graph,bridges}/      # rea 快照 + analyzer 会话 + 知识图谱 + BRIDGE/UNKNOWNS/DATA-PROTECTION
  02-build/{crate,src,plan}/              # 生成物 + TASK.md + 回放输入集
  03-gate/replay.json                     # gate / verify / check 的结构化结果
  03.5-shrink/{cuts,undo}/                # 每刀记录 + 逐字节回退点
  04-harden/{mirror,sarif,ui}/            # bla 镜像 + safe SARIF + UI 质检
  05-deliver/report.md                    # 汇总 + 回退指令 + 门禁记录
```

三条硬规则：

1. **每阶段只读上一步产物，只写自己目录**——agent 崩了能从任意阶段恢复，不需要重跑全流程。
2. **manifest 是授权凭证**，`authorization` 字段为空或第三方未授权时，编排层直接拒绝执行 01。
3. **门禁结果写 JSON，不写人类可读日志**——让编排层能机械判定，而非让 agent 自己"看图说话"。

---

## 4. 编排层实现（Codex 宿主）

老板主力是 Codex，建议用 **Codex + 一个 pipeline skill** 当编排层。7 个工具都是 MCP/CLI，编排的本质就是「agent + MCP 注册 + artifact 目录」。

### 4.1 MCP 注册模板

按各项目 README 调整参数，统一注册到 `~/.codex/config.toml`：

```toml
[mcp_servers.rea]
command = "npx"
args = ["-y", "rea-agents"]

[mcp_servers.fast-anything]
command = "fast-anything"
args = ["mcp"]

[mcp_servers.safe-anything]
command = "safe-anything"
args = ["mcp"]

[mcp_servers.bla]
command = "npx"
args = ["-y", "bla-agents", "mcp"]
```

`rust-anything` / `craft-anything` 按各自 README 的 server 启动方式补上。**注册后必须先跑 `safe-anything .` 自检 agent 配置**——它专门查 MCP 权限、`bypassPermissions`、未 pin server 这类问题，正好用于自己的编排层。

### 4.2 pipeline skill 骨架

放在 Codex 的 skills 目录（或项目 `.codex/skills/pipeline/SKILL.md`）：

```markdown
---
name: pipeline
description: 编排七工具完成 00 接入 → 05 交付；每阶段写 artifact，门禁失败即停
---

阶段流转：00 → 01 → 02 → 03 → 04 → 05
产物根目录：pipeline/

硬门禁：
- 00 authorization 为空 → 立即停止
- 03 任一用例不匹配 → 回 02，最多 3 轮；超限停机报告
- 04 出现 high/critical → 停止交付
- 05 必须验证 disable / restore 路径可用

每阶段结束写 pipeline/NN-*/ 产物，并打印下一步命令。
禁止跳过阶段；禁止在 03 未通过时执行 04。
```

### 4.3 宿主选择

| 宿主 | 适合场景 | 说明 |
|---|---|---|
| **Codex** | 老板主力环境 | 已有 MCP 配置与 skill 机制，改动最小 |
| Claude Code | 需要 320 工具全量 MCP 时 | craft-anything 的 toolset 动态启用体验更完整 |
| 纯 shell 脚本 | CI 里只跑 03/04 | 慢速 GUI 阶段不适合 CI |
| DSH（如主力切换） | 用 `Fanqi89/dsh-craft-anything` 桥 | `mcp__craft__*` 接入本地 CLI，净室/深度模式桥内热切换、不重连 |

### 4.4 三个支撑件

| 支撑件 | 工具 | 用途与注意 |
|---|---|---|
| **Skill 自举** | SkillAnything | 7 阶段 `Analyze→Design→Implement→Test→Benchmark→Optimize→Package`，一次产出 claude-code / openclaw / codex / generic 四套 SKILL.md。新增工具时不用手写编排逻辑。 |
| **企业连接与权限** | anythingmcp | 960 connectors / 12,000+ tools，按角色限权；**AGPL-3.0**，自托管对外提供服务前先确认合规，别直接编译进闭源产品。 |
| **知识底座** | RAG-Anything / AnythingLLM | 把 `01-recon/evidence/` 入库供 agent 检索，避免每次重新读全量文件；AnythingLLM 本地优先、多用户，符合"不上传"约束。 |

---

## 5. 五个关键设计决策

1. **证据优先于结论**：01 阶段没有 evidence bundle 就不许进 02；避免 agent 凭"看起来像"直接开写。
2. **门禁收口**：03 是唯一等价判定入口，融合 `gate` / `verify` / `check` 三种结果。任何工具自称通过都不算，以 `replay.json` 为准。
3. **攻防对象隔离**：manifest 里 `owner=self` 才允许进 04；`owner=third_party` 且无授权直接拒绝。
4. **可逆性强制**：05 必须验证 `enable/disable`、`--restore`、配置备份三条退路，缺一条不允许发布。
5. **成本上限**：manifest 写 `max_rounds` 和 `token_budget`。agent 循环（尤其 fast 的 `go --agent`、bla 的 weave 闭环）烧 token 很凶，不设上限会失控。

---

## 6. 落地顺序（最小闭环优先）

| 阶段 | 做什么 | 验证标准 |
|---|---|---|
| **P1** | 接 `rust-anything` / `fast-anything` + `shrink-anything`，跑通 02 → 03 → 03.5 → 03 | 一个真实函数迁移后 `gate pass`，且减枝后测试数不减 |
| **P2** | 接 `rea` + `anything-analyzer` + `Understand-Anything`，补 01 与完成定义 checklist | 对一个授权目标产出 evidence bundle + 知识图谱 + 签字 checklist |
| **P3** | 接 `safe-anything` + `bla` + `unslop-anything`，补 04 | SARIF 报告 + `harden --restore` 回滚成功 + UI 体检通过 |
| **P4** | 接 `craft-anything`（仅复刻场景需要）+ SkillAnything 生成 pipeline skill | 一条命令跑完 00 → 05 |
| **P5** | CI 集成 | 每次提交跑 safe + 03；发布前跑 shrink verify + bla verify |
| **P6（按需）** | 接 `api-anything` / `bridge-anything`（取数）、`anythingmcp`（企业连接）、`RAG-Anything` / `AnythingLLM`（知识底座）、`harness-anything`（工件生成） | 有真实遗留系统或企业系统接入需求时再做，不要提前引入 |

**不要从 P4 开始。** 先让 02→03 这个最短闭环跑通，再往外扩；否则编排层写了半天，底下没有一个工具真正验证过。

---

## 7. 风险清单

| 风险 | 缓解 |
|---|---|
| 第三方目标未授权 | 00 阶段硬门禁，`authorization` 字段强制人工填写 |
| analyzer 装根 CA（10 年有效期） | 只在受控设备/虚拟机装，用完吊销；不进主力机信任链 |
| LLM key / MCP 权限过宽 | 用 safe-anything 自检 agent 配置；MCP server 全部 pin 版本 |
| agent 循环烧 token | manifest 设 `max_rounds` / `token_budget`，超限停机 |
| 性能数字未复现 | 03 门禁只认本地 replay，不采信 README 里的 116× / 0.03s |
| bla 攻防伦理边界 | 只对自己拥有知识产权的产物执行 `--apply` |
| 工具版本漂移 | 工具均高频更新；锁版本并在 manifest 记录 commit/tag |
| 完成定义没写清 | 00 必须由操作者签字 checklist；无 checklist 不许开工，否则最后 20% 永远做不完 |
| AGPL 传染 | anythingmcp 是 AGPL-3.0，自托管对外提供服务或嵌入闭源产品前先做合规评估 |
| 减枝误删 | 03.5 只认用户自己的测试 + 测试数不减；无测试的项目只允许 `scan`，不许 `cut` |

---

## 8. 一句话给执行者

**先做 P1：拿一个自己项目的慢函数，用 fast-anything 跑 `scan → port → verify → enable`，再用 shrink-anything 跑 `scan → cut → verify → undo`，把结果写进 `pipeline/03-gate/replay.json`。这条跑通了，剩下的编排才有意义。**
