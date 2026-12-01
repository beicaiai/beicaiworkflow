# agent 调用速查卡

> 部署 `beicaiworkflow` 后，agent 只需三件事：**注册 MCP → 指向 skill 目录 → 按 pipeline 驱动**。

---

## 1. 注册 MCP（一次性）

把 `mcp-config.json` 的 **`mcpServers`** 整段合并进 agent 配置（顶层键必须是 `mcpServers`，写成 `servers` 会被静默忽略）：

| agent | 配置位置 | 顶层字段 |
|---|---|---|
| Claude Desktop | `%APPDATA%\Claude\claude_desktop_config.json` | `mcpServers` |
| Claude Code / Cursor / Windsurf / Cherry Studio | 各自 settings JSON | `mcpServers` |
| Cline (VS Code 插件) | VS Code 设置 `cline.mcpServers` | `mcpServers` |
| Continue | `~/.continue/config.json` | `mcpServers` |
| Codex | `~/.codex/config.toml` | `[mcp_servers.<名>]` |
| VS Code 原生 MCP | `.vscode/mcp.json` | `servers` |

包被搬到新路径、或换机器后：**双击 `refresh-mcp-config.bat`**（或 `python refresh-mcp-config.py`），
按当前目录重写配置，不用重跑完整部署。

自动合并：

```bat
call env.bat
node workflow\install.mjs --config <agent配置路径> --format toml
```

`shrink-anything` 无 MCP，走 CLI；`rea`/`bla` 已内置本地 npm 包（`npm-pkgs/*.tgz`），完全离线，无需 npx 联网。
`frida@17.23.2` 已内置（含 Windows x64 `frida_binding.node`），`rea frida` 子命令开箱即用，无需联网或手动安装。

---

## 2. 指向 skill 目录（一次性）

让 agent 把 `skills/` 作为 skill 目录（**唯一副本**，不要复制成第二份）。读到的是标准 SKILL.md，无需转换。

**加载顺序（pipeline 铁律）**：

```
pipeline  →  工具官方 skill  →  对应 companion
```

- 官方 skill 管"命令怎么调"
- companion 管"何时用 / 证据契约 / 坑 / 红线"
- 冲突时：红线取更严格方，命令参数以官方为准
- 用到工具不加载 companion = 准备不足，不允许进阶段

---

## 3. 每次使用先加载环境

```bat
cd /d <包目录>
call env.bat
```

---

## 4. 常用命令

```bat
rea analyze <exe> --provider ghidra --json
rea decompile <exe> 0x1000 --provider ghidra --json
rea analyze-javascript-application <目录或.asar> --json
rea inspect-android-package <apk> --json
rea doctor --json
shrink-anything scan <dir>
```

---

## 5. 一条提示词跑完整流程

> 读 `skills/pipeline/SKILL.md`，按 00→05 阶段处理【目标路径】：先确认授权并写 `manifest.json` 和 checklist，再 01 侦察产证据、02 还原/构建、03 用 replay 对拍门禁、03.5 减枝、04 加固审计、05 出报告。每阶段写 `pipeline/NN-*/` 产物，任一门禁失败就停下报告，不要跳过阶段。用到工具时先加载对应 companion skill。

---

## 6. 文件落点约定

```
pipeline/
  00-intake/{manifest.json,checklist.md}
  01-recon/{evidence,graph,bridges}/
  02-build/{crate,src,plan}/
  03-gate/replay.json
  03.5-shrink/{cuts,undo}/
  04-harden/{mirror,sarif,ui}/
  05-deliver/report.md
```

每阶段只读上一步产物、只写自己目录——崩了能从任意阶段恢复。

---

## 7. 红线

- 无授权目标：00 阶段直接停机
- 03 门禁不过：回 02，最多 3 轮
- 04 出现 high/critical：停止交付
- 05 三条退路（disable / restore / 备份）缺一不可
- 仅用于 CTF / 自有资产 / 明确授权测试 / 学习研究
