# 工作流所需工具与官方配套 skill 清单

- **调研日期**：2026-11-29
- **方法**：GitHub API 扫描 16 个仓库的 `SKILL.md` / `skills/` 路径并读取 frontmatter；受 API 限流影响，少量文件未取到正文，路径已由文件树确认
- **结论**：**几乎每个工具都自带官方 skill**（13/16），而且这些 skill 就是给 agent 用的——写明了何时用、怎么调、完成标准。不需要我们替它们重写。

---

## 0. 结论

| 层级 | 工具数 | 说明 |
|---|---|---|
| 主干必需 | 7 | 逆向 / 迁移 / 验证 / 减枝 / 审计 / 加固 |
| 旁路可选 | 8 | 取数、完成定义、知识图谱、UI 质检、工件生成等 |
| 官方 skill 覆盖 | **13/16** | 未覆盖的 3 个是 harness-anything、anythingmcp（仅 deploy 示例）、部分文件因限流未读正文 |

**分工**：官方 skill 管「这个工具怎么用」，我们的 `pipeline` skill 管「什么时候用哪个工具、过不了门禁怎么回退」。两者并存，不冲突。

---

## 1. 主干工具与官方 skill

| 工具 | 工作流角色 | MCP 入口 | 官方 skill（仓库路径） | skill 名 / 安装方式 |
|---|---|---|---|---|
| **rea** | 01 侦察 | `npx -y rea-agents` | `.agents/skills/reverse-engineer-anything/SKILL.md` | `reverse-engineer-anything`；`npx rea-agents setup` 自动装 |
| **craft-anything** | 01–02 理解与复刻 | `craft-anything-cli mcp` | `crates/setup/src/skill.md` | `craft-anything`；`craft-anything-cli setup` 生成 |
| **rust-anything** | 02–03 迁移 + gate | `rust-anything mcp` | `directory/skills/rust-anything/SKILL.md` | `rust-anything`；`rust-anything setup` |
| **safe-anything** | 04 审计 | `safe-anything mcp` | `skills/safe-anything/SKILL.md`（`plugin/skills/` 有副本） | `safe-anything` |
| **fast-anything** | 02–03 热点加速 | `fast-anything mcp` | `skills/fast-anything/SKILL.md` | `fast-anything`；MCP 工具 `fast_scan/port/verify/enable/bench/report` |
| **bla** | 04 加固 | `npx -y bla-agents mcp` | `.agents/skills/blind-llm-agents/SKILL.md` | `blind-llm-agents`；`npx bla-agents setup` 自动装；含 Counter-REA 参考文档 |
| **shrink-anything** | 03.5 减枝 | 见下方修正 | `skills/shrink-anything/SKILL.md` | `shrink-anything`；shell 工具 `shrink_scan/cut/task/verify/undo/report/status` |

### 官方 skill 里的关键约束（已读取原文）

| skill | 关键约束 |
|---|---|
| `reverse-engineer-anything` | 只在结论依赖**已发布二进制/包/运行时证据**时用 REA；对完整源码仓库做架构分析时不要用，直接读源码 |
| `craft-anything` | 连接前先看工具是否已在列表里，不要在工具已就绪时再跑 setup/doctor；证据优先（brief/plan/hypotheses/findings/handoff 持久化） |
| `rust-anything` | 一个 unit 一个 unit 迁移；只有 `gate` 通过才算完成；可从单函数一路到纯 Rust 整仓 |
| `safe-anything` | 每条发现含文件/行/严重度/CWE/原因/修复；**安装别人提供的 skill、plugin、MCP server 之前也应该跑一次** |
| `fast-anything` | 跳过占比 <2% 的函数；MCP 工具名带 `fast_` 前缀；CLI 与 MCP 是同一套步骤 |
| `blind-llm-agents` | 明确写着「REA / WorkBuddy-class」防御场景；默认动词 `bla_harden`；**拒绝第三方软件的 crack/RE** |
| `shrink-anything` | 每刀后跑项目自己的 check；测试数不减才保留；LSP 或 split-claim 由 agent 判断 |

---

## 2. 旁路可选工具与官方 skill

| 工具 | 角色 | 官方 skill | 备注 |
|---|---|---|---|
| **bridge-anything** | 无 API 遗留系统取数 | `skills/bridge-anything/SKILL.md`（`bridge-anything`） | `npx skills add artesiana/bridge-anything`；含 bridge-blueprint / find-the-data / legal-and-data-protection 参考 |
| **self-learning-loop** | 完成定义 + 自学习 | 根目录 `SKILL.md`（`reverse-engineer-anything-self-learning-loop`） | 任何有终端的 agent 可用；静态优先、证据驱动、授权门禁 |
| **SkillAnything** | Skill 自举 | 根目录 `SKILL.md`（`skill-anything`） | 7 阶段生成多平台 skill |
| **Understand-Anything** | 代码知识图谱 | `understand-anything-plugin/skills/` 下 9 个：`understand`、`understand-chat`、`understand-dashboard`、`understand-diff`、`understand-domain`、`understand-explain`、`understand-figma`、`understand-knowledge`、`understand-onboard` | 以 Claude Code Plugin 形式分发 |
| **api-anything** | 网站转 API | `skills/api-anything/SKILL.md`（`api-anything`） | 含 authoring / writes 参考 |
| **unslop-anything** | UI/UX 质检 | `skills/unslop-anything/SKILL.md`（`unslop-anything`） | 含 android / ios / chart / tells / performance 等 reference |
| **anything-analyzer** | MITM 流量抓包 | `resources/skills/reverse-skill/SKILL.md`（`reverse-skill`） | **内置子集**，随安装包分发；应用内 AI 无 shell，靠 `list_skills/search_skills/read_skill` 按需读；上游是 `zhaoxuya520/reverse-skill` |
| **harness-anything** | PPT/文档/学术工件 | 无独立 SKILL.md | 项目自身是 skill 集合，按 README 直接使用 |
| **anythingmcp** | 企业连接器 | `deploy/openai-plugins/file-search/skills/get-started/SKILL.md` | 仅部署示例，不是主 skill |

---

## 3. shrink-anything 的 MCP 状态（重要修正）

`skills/shrink-anything/SKILL.md` 原文写明：

> The same steps are MCP tools: `shrink_scan`, `shrink_cut`, `shrink_task`, `shrink_verify`, `shrink_undo`, `shrink_report`, `shrink_status`.

但 README 与 `src/main.rs` 中**没有找到 `mcp` 子命令**，README 也未给出 MCP 启动方式。可能原因：MCP 入口在别的 crate / 版本差异 / 文档滞后。

**处理**：`servers.json` 暂时仍把它放在 `cliOnly`，由 pipeline skill 通过 shell 调用。等能确认 `shrink-anything mcp` 可用后再切换到 MCP，不影响工作流正确性。

---

## 4. 与我们的 pipeline skill 的关系

```
pipeline skill（编排层）
  ├─ 00 接入     → 人工 + manifest
  ├─ 01 侦察     → 调 reverse-engineer-anything / craft-anything skill
  ├─ 02 构建     → 调 rust-anything / fast-anything / craft-anything skill
  ├─ 03 门禁     → 以 replay.json 机械判定
  ├─ 03.5 减枝   → 调 shrink-anything skill
  ├─ 04 加固     → 调 blind-llm-agents / safe-anything skill
  └─ 05 交付     → 汇总 + 验证可逆

官方 skill（工具层）：每个工具的正确用法、完成标准、停机条件
```

agent 读 `pipeline` skill 知道「流程怎么走、门禁怎么判」；读官方 skill 知道「这个工具具体怎么调」。互不替代。

---

## 5. 建议安装顺序

```bash
# 主干工具的官方 skill 多数由 setup 命令自动安装
npx rea-agents setup
craft-anything-cli setup
rust-anything setup
npx bla-agents setup

# 其余从仓库复制到 agent 的 skills 目录即可（SKILL.md 格式通用）
# fast-anything / safe-anything / shrink-anything / bridge-anything / api-anything / unslop-anything
```

装完后再跑 `node mcp-pipeline-kit/install.mjs` 注册 MCP server 和我们的 pipeline skill。

**注意**：`safe-anything` 的 skill 明确建议在**安装任何第三方 skill / plugin / MCP server 之后**跑一次扫描——正好用于自检这套接入。

---

## 6. GitHub 第三方二开 / 辅助 skill 补查（2026-11-29）

用户明确要的是「别人在 GitHub 上二开的 skill」，不是官方配套。逐项目核对结果：

| 工具 | 第三方 skill | 仓库 | 性质 | 数据 | 取舍 |
|---|---|---|---|---|---|
| **rea** | `REA_Skill` | `smartworldarafath/REA_Skill` | 全家桶集成包：REA 核心 + 安全审计 + PayloadsAllTheThings + Understand-Anything + anti-slop + claude-mem | 57★/14 fork，MIT，最新推送 2026-11-28；README 数字多次变动（243 skills/41 类、21 skills+500 prompts、169/34、542/42 并存） | **不整套装**：数字口径混乱，且与我们旁路工具大量重叠；只借路由表 + 红线约束段 |
| **rea** | `rea-ghidra-setup` | `yyds8170-ctrl/rea-ghidra-setup` | 豆包/无 MCP 环境下的 REA CLI 适配，含目标路由表、证据契约、红线 | 小众 | 借结构，不装 |
| **craft-anything** | `craft-anything`（Hermes 版） | `hermes-pro/storytold-skills/craft-anything/SKILL.md` | **完整第三方重写**：MCP 优先 + CLI 兜底、工具集 flag 表、陷阱清单，附 `references/tools.md` | 43★/12 fork，MIT，2026-11-05 | **最值得借**：其「不要跑官方 `setup --client hermes`，会装同名 skill 冲突」的坑，直接印证我们 kit 的 skill 命名必须避开官方名 |
| **anything-analyzer** | `anything-analyzer-cdp` | `reason-machines/trending-skills/skills/anything-analyzer-cdp/SKILL.md` | 第三方 CDP 抓包 skill（ara.so 每日 skills 集合） | 非官方 | 仅网络行为依赖型目标按需挂载，不进主干 |
| rust-anything | 无 | 仅 `Mu-L/rust-anything`、`johan--/rust-anything` | README 翻译镜像 | — | 忽略 |
| safe-anything | 无 | 仅官方 `skills/safe-anything/` | — | — | 用官方 |
| fast-anything | 无 | `notque/claude-code-toolkit/skills/fast/SKILL.md` | **同名误命中**（3 文件内快速修复 skill，与 fast-anything 无关） | — | 忽略 |
| bla | 无 | `GH6324/bla`、`princetrunks/bla`、`ZuanCrisp/Bla`、`sqwu/bla` | README 翻译 fork | — | 忽略 |
| shrink-anything | 无 | `LAIM69420/opencode-shrink`、`uniqaiapp/skill-shrinker` | **不同项目**（token 压缩 / 指令文件压缩），非 shrink-anything | — | 忽略 |

### 结论与融合处理（2026-11-29 更新）

1. **真正有价值的第三方二开 skill 只有 3 个**：`REA_Skill`、`storytold-skills/craft-anything`、`anything-analyzer-cdp`。
2. **质量最高的是 craft 的 Hermes 版**：唯一明确处理「第三方 skill 与官方 setup 命名冲突」的实现，其 MCP 命名转换、`--project` 证据持久化、`--all-tools`（Clean 102 / Deep 315）等细节已吸收。
3. **其余 5 个项目没有第三方二开 skill**，命中的全是 README 镜像、翻译 fork 或同名误命中，不装。
4. `REA_Skill` 把 Understand-Anything、PayloadsAllTheThings、anti-slop、claude-mem 全打包进来，与旁路层高度重叠——只取方法论，不取全家桶。

**融合决策**：不整体安装第三方 skill（同名冲突 + 口径混乱），而是把三者的精华提炼成 3 个独立命名的 companion skill，随 kit 一起安装：

| companion | 融合来源 | 保留的核心内容 |
|---|---|---|
| `rea-companion` | rea-ghidra-setup + REA_Skill | 17 行目标→命令路由表、观察/推断/未知证据契约、红线、能力边界、净室合规 |
| `craft-companion` | hermes-pro/storytold-skills | 命名冲突警告、6 个 server flags、净室/深度模式、`ev_` 证据契约、已验证网站研究配方、花钱能力清单 |
| `analyzer-companion` | reason-machines/anything-analyzer-cdp | 严格加载门槛、CDP/MITM 双通道、Session 模型、AI 分析流水线、5 项排障 |

**调用机制**：`pipeline` skill 的阶段表新增「先加载的 companion」列 + 独立的 companion 索引表 + 同一阶段内的加载顺序（官方 skill → companion，冲突时红线取严格方、命令参数以官方为准）。`install.mjs` 已改为把 3 个 companion 与 pipeline 一起装到各 agent 的 skills 目录（同级、独立命名、已存在先备份）。dry-run 验证：7 类 agent 全部正确安装，零写入。

### 附带发现（非第三方，但相关）

- `EL4CTEO/anything-anything`：官方作者新项目，用一行描述生成自己的 `-anything` 工具，可作为「skill 自举」参考。
- `Graphify-Labs/graphify`：把代码库+文档+SQL+PDF 转成可查询知识图谱的 skill，功能与 `Understand-Anything` 重叠，属替代选项而非补充。
- `junminhong/awesome-agent-skills`、`gmh5225/awesome-skills`：收录了 `reverse-engineer-anything`，可用于后续发现新 skill。
