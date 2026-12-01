---
name: pipeline
description: 通用 MCP 工作流编排。调用已注册的 rea / craft / rust-anything / safe-anything / fast-anything / bla MCP 工具，完成 00 接入 → 05 交付；每阶段写 artifact，门禁失败即停。适用于任何 MCP 客户端，不依赖 DSH 或桌面 App。
---

# Pipeline skill（agent 无关）

## 铁律

1. **不跳过阶段**。除 00 判定为代表自己且已有源码的产品（可从 02 或 04 切入）外，必须按序执行。
2. **00 没有签字的 checklist 就不开工**。checklist 每项必须是可测行为 + 输入 + 期望输出 + 检查命令 + tier（must / should / out-of-scope）。
3. **03 是唯一等价判定入口**。任何工具自称通过都不算，只看 `03-gate/replay.json`。
4. **04 只允许对自己的产物执行**。目标是第三方且无授权时立即停止。
5. **03.5 的每一刀必须被用户自己的测试验证**，测试数不减；失败就 undo，不许人工判断。
6. **每阶段只读写自己的 artifact 目录**，不修改其他阶段产物。
7. **用到工具时先加载对应 companion skill**。companion 与官方 skill 并存：官方 skill 管工具本身怎么调，companion 管路由、证据契约、坑和红线。不加载 companion 就调工具，视为准备不足。

## 阶段与 MCP 工具映射

| 阶段 | 调用 | 先加载的 companion | 产出 |
|---|---|---|---|
| **00 接入** | 人工输入 + 案例库检索 | — | `00-intake/manifest.json`、`00-intake/checklist.md` |
| **01 侦察** | `rea`（二进制/JS/.NET/Android/固件）、`craft` 的 study 工具集、`Understand-Anything`（知识图谱，可选） | `rea-companion`（有 REA 目标时必加载）、`craft-companion`（网站/应用研究时加载） | `01-recon/evidence/`、`01-recon/graph/` |
| **01 旁路** | `api-anything` / `bridge-anything`（无 API 的软件取数；需授权）；网络行为依赖型目标用 `anything-analyzer` | `analyzer-companion`（**仅**目标为网络行为依赖型且已授权时加载，见其门槛） | `01-recon/bridges/` 三份文档、`01-recon/evidence/capture/` |
| **02 构建** | `craft` 的 rebuild；或 `rust-anything` 的 analyze/go；或 `fast-anything` 的 scan/port | `craft-companion`（rebuild 时） | `02-build/`、`02-build/plan/` |
| **03 等价门禁** | `rust-anything` 的 gate；`fast-anything` 的 verify；`craft` 的 check；强化档用 `decomp.anything` | `craft-companion`（check 证据比对时） | `03-gate/replay.json` |
| **03.5 减枝** | shell 执行 `shrink-anything scan / cut -- <check> / verify / undo` | — | `03.5-shrink/` |
| **04 加固审计** | `bla` 的 harden/verify；`safe-anything` 的 scan；`unslop-anything`（UI） | —（红线见下方） | `04-harden/mirror/`、`04-harden/report.sarif` |
| **05 交付** | 汇总 + 验证可逆路径；可选 `harness-anything` 生成工件 | — | `05-deliver/report.md` |

## Companion skill 索引（用到即加载）

| companion | 何时加载 | 不加载的情况 |
|---|---|---|
| `rea-companion` | 01 逆向无源码的二进制 / JS / .NET / APK / 固件 / 抓包 / SQLite | 手头有完整源码仓库（直接读源码） |
| `craft-companion` | 01 研究网站 / 应用，02 复刻，03 相似度检查 | 从零设计新界面、或问题只涉及已有源码 |
| `analyzer-companion` | 01 目标为网络行为依赖型（API 协议 / 签名 / token / 服务端逻辑 / App 流量）且已授权 | 纯静态分析；无授权；04 加固阶段 |

三者都由 install.mjs 装到官方 skill 同级目录，用独立名字，不覆盖任何官方 skill。

## 加载顺序（同一阶段内）

1. 先读本 skill 的阶段表，确定要用哪个工具。
2. 读该工具的**官方 skill**（若 agent 环境已安装）——获取工具本身的调用契约。
3. 读对应 **companion**——获取路由表、证据契约、坑与红线。
4. 两者冲突时：**红线取更严格的一方**；命令 / 参数以官方 skill 为准。


## MCP server 标识

| server id | 用途 |
|---|---|
| `rea` | 逆向侦察，产出带证据的分析结果 |
| `craft` | 研究目标、重建项目、对照检查（320 工具；无需桌面 App） |
| `rust-anything` | 迁移规划、桥接、录制、gate |
| `safe-anything` | 漏洞 / 密钥 / 依赖 / Agent 配置扫描，输出 SARIF |
| `fast-anything` | 热点剖析、单函数移植、重放验证、bench |
| `bla` | 发布产物加固与验证（仅自有资产） |

`shrink-anything` 与 `anything-analyzer` 不是 MCP 入口：前者由本 skill 通过 shell 调用；后者是 Electron 桌面应用，需在其内部启用 MCP Server 后才能接入。

## 停机条件

出现任一情况立即停止并向用户报告，不得自行绕过：

- 00 的 `authorization` 为空或目标归属不明
- 03 连续 3 轮仍有用例不匹配
- 03.5 出现测试数下降且 undo 失败
- 04 出现 high / critical 且用户未确认豁免
- manifest 中的 `token_budget` 或 `max_rounds` 耗尽
- 任何需要绕过登录、DRM、反作弊或访问控制才能继续的步骤

## 完成判定

必须同时满足：

1. checklist 中所有 must-have 项在**连续两轮**审查中通过
2. `03-gate/replay.json` 中无失败用例
3. `04-harden/report.sarif` 无 high / critical
4. 可逆路径验证通过：`enable/disable`、`--restore`、配置备份三者可用
5. `05-deliver/report.md` 含每项结论对应的证据路径
