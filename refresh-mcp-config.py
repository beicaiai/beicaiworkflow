# -*- coding: utf-8 -*-
"""
beicaiworkflow · MCP 配置重写器
========================================
用途：包被拷贝/移动到新路径、或换机器之后，双击 refresh-mcp-config.bat
      按【当前所在目录】重写 mcp-config.json，无需重跑完整部署。

设计原则
  · 只读文件系统探测，不联网、不下载、不写注册表
  · 输出标准 MCP 格式（顶层键 mcpServers），Claude Desktop / Cline /
    Cursor / Continue / Windsurf / Cherry Studio 通用
  · 绝对路径写入（MCP 客户端要求可执行文件路径可解析）；
    路径随脚本位置自动变化，所以「搬到哪就重写一次」即可自愈
  · 输出 UTF-8 无 BOM、LF 换行，中文不转义
"""
import os
import sys
import json

# 控制台强制 UTF-8，避免中文在 GBK 终端显示成乱码（不影响文件内容）
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))

NODE_DIR    = os.path.join(ROOT, "runtime", "nodejs")
NODE_EXE    = os.path.join(NODE_DIR, "node.exe")
REA_ENTRY   = os.path.join(NODE_DIR, "node_modules", "rea-agents", "scripts", "rea.mjs")
BLA_ENTRY   = os.path.join(NODE_DIR, "node_modules", "bla-agents", "dist", "cli.js")
TOOLS_BIN   = os.path.join(ROOT, "runtime", "tools-bin")
MCP_CFG     = os.path.join(ROOT, "mcp-config.json")
MCP_LEGACY  = os.path.join(ROOT, "mcp-config.legacy.json")

# exe 文件名 -> (子目录, 展示名, MCP 参数, 来源说明)
EXE_TOOLS = {
    "fast-anything":   ("fast-anything",   "fast-anything.exe",   ["mcp"], "github.com/EL4CTEO/fast-anything"),
    "rust-anything":   ("rust-anything",   "rust-anything.exe",   ["mcp"], "github.com/erkamyaman/rust-anything"),
    "safe-anything":   ("safe-anything",   "safe-anything.exe",   ["mcp"], "github.com/erkamyaman/safe-anything"),
    "craft":           ("craft",           "craft-anything-cli.exe", ["mcp"], "github.com/storytold/craft-anything"),
}


def build_servers():
    servers = {}

    # rea：本地离线入口优先，缺失才退回 npx
    if os.path.isfile(REA_ENTRY) and os.path.isfile(NODE_EXE):
        servers["rea"] = {
            "command": NODE_EXE,
            "args": [REA_ENTRY, "mcp"],
            "_source": "本地 tgz（离线）· github.com/morluto/rea",
        }
    else:
        servers["rea"] = {
            "command": "npx",
            "args": ["-y", "rea-agents", "mcp"],
            "_source": "npx 联网（本地 rea 缺失）",
        }

    # bla：同上
    if os.path.isfile(BLA_ENTRY) and os.path.isfile(NODE_EXE):
        servers["bla"] = {
            "command": NODE_EXE,
            "args": [BLA_ENTRY, "mcp"],
            "_source": "本地 tgz（离线）· github.com/qybaihe/bla",
        }
    else:
        servers["bla"] = {
            "command": "npx",
            "args": ["-y", "bla-agents", "mcp"],
            "_source": "npx 联网（本地 bla 缺失）",
        }

    # 4 个 exe 工具：写绝对路径，避免依赖 PATH / 工作目录
    for name, (sub, exe, mcp_args, src_note) in EXE_TOOLS.items():
        full = os.path.join(TOOLS_BIN, sub, exe)
        if os.path.isfile(full):
            servers[name] = {
                "command": full,
                "args": list(mcp_args),
                "_source": "本地 zip（离线）· " + src_note,
            }
        else:
            # 缺失就跳过，不写一条永远起不来的死配置
            print("[WARN] %-14s 未找到: %s（已跳过，不写入配置）" % (name, full))

    return servers


def dump(path, payload):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    print("=" * 56)
    print(" beicaiworkflow · MCP 配置重写")
    print("=" * 56)
    print("包根: %s" % ROOT)
    print("")

    servers = build_servers()

    dump(MCP_CFG, {"mcpServers": servers})
    dump(MCP_LEGACY, {"servers": servers})

    print("[OK] 已写入 %s（标准 mcpServers 格式）" % os.path.basename(MCP_CFG))
    print("[OK] 已写入 %s（旧格式兼容副本）" % os.path.basename(MCP_LEGACY))
    print("")
    print("已注册 %d 个 MCP server:" % len(servers))
    for k in servers:
        print("   - %-14s %s" % (k, servers[k]["_source"]))
    print("")
    print("接入方式（任选其一）:")
    print("  Claude Desktop : 合并进 %%APPDATA%%\\Claude\\claude_desktop_config.json 的 mcpServers")
    print("  Cline (VSCode) : 设置 -> Cline -> MCP Servers -> 粘贴本文件内容")
    print("  Cursor         : 项目下 .cursor\\mcp.json，或全局 ~/.cursor/mcp.json")
    print("  Continue       : ~/.continue/config.json 的 mcpServers 段")
    print("  其他通用客户端 : 直接指向本文件 mcp-config.json")
    print("")
    return 0


if __name__ == "__main__":
    sys.exit(main())
