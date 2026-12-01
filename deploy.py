# -*- coding: utf-8 -*-
"""
beicaiworkflow · 一键部署脚本
========================================
8 工具协同工作流通用离线包（agent 部署后使用）。

职责:
  1) 运行时自检（便携 node / JDK / Ghidra / IDA / JADX）
  2) 解压 tools/*.zip 里的工具二进制到 runtime/tools-bin/（离线，零下载）
  3) 生成 env.bat（相对路径，拷到任意机器可用）
  4) 生成 mcp-config.json（stdout stdio MCP，指向包内二进制）
  5) 校验统一 skill 库 skills/（pipeline + 官方 + companion，唯一副本）
  6) rea doctor 体检

原则: 全程便携，不写注册表；只写包内文件；agent 全局配置需单独 --apply。
用法: 双击 一键部署.bat，或 py deploy.py
"""
import os, sys, shutil, subprocess, glob, json, zipfile, tarfile

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

NODE_DIR   = os.path.join(ROOT, "runtime", "nodejs")
TOOLS_DIR  = os.path.join(ROOT, "tools")
TOOLS_BIN  = os.path.join(ROOT, "runtime", "tools-bin")
def _find_ghidra():
    """自动识别 ghidra/ 下的 ghidra_<ver>_PUBLIC 目录，按版本号降序取最高。
    避免硬编码版本号 —— 升级 Ghidra 只需替换目录，不用改脚本。"""
    base = os.path.join(ROOT, "ghidra")
    if not os.path.isdir(base):
        return os.path.join(base, "ghidra_12.2_PUBLIC")
    cands = [d for d in os.listdir(base)
             if d.startswith("ghidra_") and os.path.isdir(os.path.join(base, d))]
    def vkey(d):
        try:
            return tuple(int(x) for x in d.split("_")[1].split(".") if x.isdigit())
        except Exception:
            return (0,)
    cands.sort(key=vkey, reverse=True)
    return os.path.join(base, cands[0]) if cands else os.path.join(base, "ghidra_12.2_PUBLIC")

GHIDRA_DIR = _find_ghidra()
JADX_JAR   = os.path.join(ROOT, "jadx", "jadx-headless-mcp-0.7.1-all.jar")
SKILLS_DIR = os.path.join(ROOT, "skills")   # 唯一 skill 库，agent 直接读这里
MCP_CFG    = os.path.join(ROOT, "mcp-config.json")
NPM_PKGS   = os.path.join(ROOT, "npm-pkgs")
REA_TGZ    = os.path.join(NPM_PKGS, "rea-agents-6.10.1.tgz")
BLA_TGZ    = os.path.join(NPM_PKGS, "bla-agents-3.7.0.tgz")
REA_LOCAL  = os.path.join(NODE_DIR, "node_modules", "rea-agents")  # 完整包落这里，复用已装依赖
BLA_LOCAL  = os.path.join(NODE_DIR, "node_modules", "bla-agents")

# 每个工具: zip 文件名关键词 -> (解压后 exe 相对路径候选, MCP 启动参数)
TOOL_SPECS = {
    "fast-anything":   {"zip": "fast-anything",   "exe": ["fast-anything.exe"],   "mcp_args": ["mcp"]},
    "shrink-anything": {"zip": "shrink-anything", "exe": ["shrink-anything.exe"], "mcp_args": []},   # cliOnly
    "rust-anything":   {"zip": "rust-anything",   "exe": ["rust-anything.exe"],   "mcp_args": ["mcp"]},
    "safe-anything":   {"zip": "safe-anything",   "exe": ["safe-anything.exe"],   "mcp_args": ["mcp"]},
    "craft":           {"zip": "craft-anything",  "exe": ["craft-anything-cli.exe"], "mcp_args": ["mcp"]},
}

def banner(t):
    print("=" * 64); print(" " + t); print("=" * 64)

def find_jdk():
    """找 JDK。优先级：包内 runtime/jdk > 系统安装（21 起，取最高版本）。
    注意：rea 6.10.1 + Ghidra 12.2 要求 **JDK 25+**（doctor 的 ghidra-java 项硬校验），
    所以包内必须是 25；这里放宽到 21 起只是为了让旧的 21 环境也能启动，失败会在 doctor 阶段暴露。"""
    def vkey(d):
        digits = "".join(ch if ch.isdigit() else " " for ch in d).split()
        return tuple(int(x) for x in digits[:3]) if digits else (0,)
    cand = []
    local = os.path.join(ROOT, "runtime", "jdk")
    if os.path.isfile(os.path.join(local, "bin", "java.exe")):
        cand.append(local)
    for base in (r"C:\Program Files\Java", r"C:\Program Files\Eclipse Adoptium",
                 r"C:\Program Files\Microsoft", r"C:\Program Files\Zulu"):
        if os.path.isdir(base):
            ds = [d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]
            ds.sort(key=vkey, reverse=True)
            cand += [os.path.join(base, d) for d in ds if vkey(d) >= (21,)]
    for c in cand:
        if os.path.isfile(os.path.join(c, "bin", "java.exe")):
            return c
    return None

def check_runtimes():
    banner("1/6 运行时自检")
    envs = {}
    if os.path.isfile(os.path.join(NODE_DIR, "node.exe")):
        v = subprocess.run([os.path.join(NODE_DIR, "node.exe"), "-v"], capture_output=True, text=True).stdout.strip()
        envs["PATH_PRE"] = NODE_DIR + os.pathsep + os.path.join(NODE_DIR, "node_modules", ".bin")
        print("[OK] node", v)
    else:
        print("[FAIL] runtime\\nodejs 缺失 —— 包不完整"); return None
    if os.path.isfile(os.path.join(GHIDRA_DIR, "support", "analyzeHeadless.bat")):
        envs["GHIDRA_INSTALL_DIR"] = GHIDRA_DIR
        print("[OK] Ghidra:", GHIDRA_DIR)
    else:
        print("[WARN] Ghidra 缺失 —— native(Ghidra) 链路不可用")
    jdk = find_jdk()
    if jdk:
        envs["JAVA_HOME"] = jdk
        print("[OK] JDK:", jdk)
    else:
        print("[WARN] 未找到 JDK 21+ —— JADX 链路不可用")
    if os.path.isfile(JADX_JAR):
        envs["REA_JADX_MCP_JAR"] = JADX_JAR
        print("[OK] JADX headless jar")
    else:
        print("[WARN] JADX jar 缺失 —— 安卓链路不可用")
    ida = os.path.join(ROOT, "IDA", "IDA_Pro_9.4_CN", "ida.exe")
    if os.path.isfile(ida):
        print("[OK] IDA 9.4 便携版（ida-pro-mcp 13337）")
    return envs

def deploy_tools():
    banner("2/6 解压工具二进制（离线，零下载）")
    os.makedirs(TOOLS_BIN, exist_ok=True)
    found = {}
    if not os.path.isdir(TOOLS_DIR):
        print("[WARN] tools/ 目录不存在 —— 跳过二进制解压"); return found
    zips = os.listdir(TOOLS_DIR)
    for name, spec in TOOL_SPECS.items():
        matches = [z for z in zips if z.lower().endswith(".zip") and spec["zip"].lower() in z.lower()]
        if not matches:
            print(f"[SKIP] {name}: tools/ 下无对应 zip"); continue
        zp = os.path.join(TOOLS_DIR, matches[0])
        dest = os.path.join(TOOLS_BIN, name)
        os.makedirs(dest, exist_ok=True)
        # 所有 release zip 顶层都是单个 <tool>-<ver>-<target>/ 目录；剥掉这一层，
        # 让 tools-bin/<name>/<exe> 结构固定，反复部署也不会叠加子目录。
        strip = None
        try:
            with zipfile.ZipFile(zp) as z:
                names = [n for n in z.namelist() if n]
                tops = {n.split("/")[0] for n in names}
                if len(tops) == 1:
                    strip = tops.pop()
                for info in z.infolist():
                    fn = info.filename
                    if strip and fn.startswith(strip + "/"):
                        fn = fn[len(strip) + 1:]
                    if not fn:
                        continue
                    target = os.path.join(dest, fn)
                    if fn.endswith("/"):
                        os.makedirs(target, exist_ok=True); continue
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    with z.open(info) as src, open(target, "wb") as out:
                        shutil.copyfileobj(src, out)
            exe = None
            for cand in spec["exe"]:
                for root, _, files in os.walk(dest):
                    if cand in files:
                        exe = os.path.join(root, cand); break
                if exe: break
            if exe:
                found[name] = exe
                print(f"[OK] {name}: {os.path.relpath(exe, ROOT)}")
            else:
                print(f"[WARN] {name}: zip 已解压但未找到 exe（候选 {spec['exe']}）")
                print(f"      解压目录: {dest}")
        except zipfile.BadZipFile:
            print(f"[FAIL] {name}: zip 损坏或不完整")
    return found

def deploy_rea():
    banner("2.5/6 解出 rea 本体（离线 tgz，合并进 node_modules 复用依赖）")
    entry = os.path.join(REA_LOCAL, "scripts", "rea.mjs")
    pkgjson = os.path.join(REA_LOCAL, "package.json")
    if os.path.isfile(entry) and os.path.isfile(pkgjson):
        try:
            with open(pkgjson, encoding="utf-8") as f:
                have = json.load(f).get("version")
        except Exception:
            have = None
        want = os.path.basename(REA_TGZ).replace("rea-agents-", "").replace(".tgz", "")
        if have == want:
            print(f"[OK] rea {have} 已就位:", os.path.relpath(entry, ROOT))
            return entry
        print(f"[info] rea 版本不符（现有 {have} ≠ 期望 {want}），重新解包")
    if not os.path.isfile(REA_TGZ):
        print("[WARN] rea tgz 缺失 —— rea 将走 npx 联网"); return None
    try:
        os.makedirs(REA_LOCAL, exist_ok=True)
        with tarfile.open(REA_TGZ, "r:gz") as t:
            members = [m for m in t.getmembers() if m.name.startswith("package/")]
            # 去掉 package/ 前缀，解到 REA_LOCAL。
            # rea ≥6.8 自带完整 node_modules（bundled），因此全部解出；
            # rea 6.7 及以前不带依赖，需要复用包内 node_modules（此时 members 里没有 node_modules）。
            for m in members:
                m.name = m.name[len("package/"):]
            t.extractall(REA_LOCAL, members=members)
        if os.path.isfile(entry):
            has_deps = os.path.isdir(os.path.join(REA_LOCAL, "node_modules"))
            print("[OK] rea 已从 tgz 合并:", os.path.relpath(entry, ROOT))
            print("[info] " + ("自带依赖（bundled node_modules）" if has_deps else "复用包内已有依赖 node_modules"))
            return entry
        print("[WARN] tgz 合并后未找到 rea.mjs")
    except Exception as e:
        print("[WARN] rea tgz 合并失败:", e)
    return None

def write_env(envs, tools):
    banner("3/6 生成 env.bat（相对路径）")
    def portable(v): return v.replace(ROOT, "%WORKFLOW_ROOT%") if v.startswith(ROOT) else v
    lines = ["@echo off",
             "rem ===== beicaiworkflow portable env (auto-generated, do not edit) =====",
             'set "WORKFLOW_ROOT=%~dp0"']
    # PATH: node + each tool dir + existing PATH_PRE
    path_parts = [envs.get("PATH_PRE", "")]
    for name, exe in tools.items():
        path_parts.append(os.path.dirname(exe))
    lines.append('set "PATH=%WORKFLOW_ROOT%runtime\\nodejs;%WORKFLOW_ROOT%runtime\\nodejs\\node_modules\\.bin;' +
                 ";".join(portable(x) for x in path_parts) + ';%PATH%"')
    for k in ("GHIDRA_INSTALL_DIR", "JAVA_HOME", "REA_JADX_MCP_JAR"):
        if k in envs: lines.append(f'set "{k}={portable(envs[k])}"')
    with open(os.path.join(ROOT, "env.bat"), "w", encoding="ascii", errors="ignore") as f:
        f.write("\r\n".join(lines) + "\r\n")
    print("[OK] env.bat 已生成（相对路径 + 工具目录进 PATH）")

def write_mcp(tools, rea_entry):
    banner("4/6 生成 mcp-config.json（包内自包含）")
    servers = {}
    # rea：优先指向包内解出的本地入口（离线可用），无则退回 npx
    if rea_entry:
        servers["rea"] = {
            "command": os.path.join(NODE_DIR, "node.exe"),
            "args": [rea_entry, "mcp"],
            "_source": "本地 tgz（离线）· github.com/morluto/rea",
        }
    else:
        servers["rea"] = {"command": "npx", "args": ["-y", "rea-agents"], "_source": "npx 联网"}
    # bla：优先本地 cli.js（离线），无则退回 npx
    bla_entry = os.path.join(BLA_LOCAL, "dist", "cli.js")
    if os.path.isfile(bla_entry):
        servers["bla"] = {
            "command": os.path.join(NODE_DIR, "node.exe"),
            "args": [bla_entry, "mcp"],
            "_source": "本地 tgz（离线）· github.com/qybaihe/bla",
        }
    else:
        servers["bla"] = {"command": "npx", "args": ["-y", "bla-agents", "mcp"],
                          "_source": "npx 联网（本地包缺失）"}
    exe_source = {
        "fast-anything": "本地 zip（离线）· github.com/EL4CTEO/fast-anything",
        "rust-anything": "本地 zip（离线）· github.com/erkamyaman/rust-anything",
        "safe-anything": "本地 zip（离线）· github.com/erkamyaman/safe-anything",
        "craft":         "本地 zip（离线）· github.com/storytold/craft-anything",
    }
    for name, spec in TOOL_SPECS.items():
        if name in tools and spec["mcp_args"]:
            # MCP 配置用 exe 文件名；env.bat 已把目录加入 PATH
            servers[name] = {"command": os.path.basename(tools[name]), "args": spec["mcp_args"],
                             "_source": exe_source.get(name, "本地 zip")}
    # 标准 MCP 规范的顶层键是 mcpServers（Claude Desktop / Cline / Cursor /
    # Continue / Windsurf / Cherry Studio / 千帆 等全部只认这个键）。
    # 写 servers 会被静默忽略 —— 2026-12 审计发现并修正。
    with open(MCP_CFG, "w", encoding="utf-8") as f:
        json.dump({"mcpServers": servers}, f, indent=2, ensure_ascii=False)
        f.write("\n")
    # 兼容旧读取方：额外保留一份 servers 键的副本，不参与任何加载路径
    legacy = os.path.join(ROOT, "mcp-config.legacy.json")
    with open(legacy, "w", encoding="utf-8") as f:
        json.dump({"servers": servers}, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("[OK] MCP servers（mcpServers 标准格式）:", ", ".join(servers.keys()))
    cli_only = [n for n, s in TOOL_SPECS.items() if not s["mcp_args"]]
    print("[info] shell 调用（非 MCP）:", ", ".join(cli_only))

def verify_skills():
    banner("5/6 校验统一 skill 库（skills/，唯一副本）")
    if not os.path.isdir(SKILLS_DIR):
        print("[FAIL] skills/ 目录不存在 —— agent 将无 skill 可读"); return
    n, bad = 0, []
    for d in sorted(os.listdir(SKILLS_DIR)):
        s = os.path.join(SKILLS_DIR, d, "SKILL.md")
        if not os.path.isfile(s):
            continue
        n += 1
        head = open(s, encoding="utf-8", errors="ignore").read(600)
        if not (head.startswith("---") and "name:" in head and "description:" in head):
            bad.append(d)
    print(f"[OK] skills/ 校验 {n} 个 skill，格式异常 {len(bad)} 个" +
          (" -> " + ", ".join(bad) if bad else ""))
    print("[info] agent 直接读 skills/，无需复制到别处")

def doctor(envs):
    banner("6/6 rea doctor 体检")
    env = dict(os.environ, PATH=envs.get("PATH_PRE", "") + os.pathsep + os.environ.get("PATH", ""))
    for k in ("GHIDRA_INSTALL_DIR", "JAVA_HOME", "REA_JADX_MCP_JAR"):
        if k in envs: env[k] = envs[k]
    try:
        # 直接调本地 rea.mjs（与 mcp-config 同一入口）。
        # 不要用 npx rea-agents：npx 在包根找不到本地 node_modules 时会联网装最新版，
        # 既慢又违背「锁版本」原则（曾触发自动安装 7.0.0）。
        proc = subprocess.Popen([os.path.join(NODE_DIR, "node.exe"),
                                 os.path.join(REA_LOCAL, "scripts", "rea.mjs"), "doctor", "--json"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        try:
            out, err = proc.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            # Windows 上必须杀整棵进程树：npx.cmd -> cmd -> node，
            # 只杀直接子进程会留下孙进程持有句柄，让调用方（bat/终端）挂住不返回
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
            out, err = proc.communicate()
            print("[doctor] 超时（180s），跳过 —— 不影响部署产物")
        out = (out or err).strip()
        try:
            j = json.loads(out)
            checks = j.get("scope_checks", [])
            ok = [c["name"] for c in checks if c.get("ok")]
            print("[doctor] 通过项:", ", ".join(ok))
            print("[doctor] healthy:", j.get("healthy"), "（audit-wide 会含未装的 hopper，属正常）")
        except Exception:
            print("[doctor]", out[:400])
    except Exception as e:
        print("[doctor] 调用失败:", e)

def main():
    banner("beicaiworkflow · 一键部署")
    envs = check_runtimes()
    if envs is None: return 1
    tools = deploy_tools()
    rea_entry = deploy_rea()
    write_env(envs, tools)
    write_mcp(tools, rea_entry)
    verify_skills()
    doctor(envs)
    banner("完成")
    print("使用: cd /d 本目录 → call env.bat → rea --help / craft-anything-cli mcp")
    print("MCP: 把 mcp-config.json 的 mcpServers 整段并入你的 agent 配置")
    print("     各客户端位置: Claude Desktop=claude_desktop_config.json /")
    print("     Cline=VSCode 设置 cline.mcpServers / Cursor=.cursor/mcp.json /")
    print("     Continue=config.json 的 mcpServers 段 / 通用=直接给 mcp-config.json")
    print("     若包路径变了，双击 refresh-mcp-config.bat 一键按当前路径重写")
    print("Skill: 让 agent 直接读 skills/（唯一副本，含全部官方 + companion）")
    return 0

if __name__ == "__main__":
    sys.exit(main())
