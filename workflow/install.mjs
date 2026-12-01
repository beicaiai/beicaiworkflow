import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const KIT = path.dirname(fileURLToPath(import.meta.url));
const HOME = os.homedir();
const args = process.argv.slice(2);
const DRY = args.includes("--dry-run");
const CHECK = args.includes("--check");

const AGENTS = [
  { id: "codex", name: "Codex", config: path.join(HOME, ".codex", "config.toml"), format: "toml", skill: path.join(HOME, ".codex", "skills", "pipeline") },
  { id: "claude-code", name: "Claude Code", config: path.join(HOME, ".claude.json"), format: "json", key: "mcpServers", skill: path.join(HOME, ".claude", "skills", "pipeline") },
  { id: "cursor", name: "Cursor", config: path.join(HOME, ".cursor", "mcp.json"), format: "json", key: "mcpServers", skill: path.join(HOME, ".cursor", "skills", "pipeline") },
  { id: "gemini-cli", name: "Gemini CLI", config: path.join(HOME, ".gemini", "settings.json"), format: "json", key: "mcpServers", skill: path.join(HOME, ".gemini", "skills", "pipeline") },
  { id: "opencode", name: "OpenCode", config: path.join(HOME, ".config", "opencode", "opencode.json"), format: "json", key: "mcp", skill: path.join(HOME, ".config", "opencode", "skills", "pipeline") },
  { id: "claude-desktop", name: "Claude Desktop", config: process.platform === "win32" ? path.join(process.env.APPDATA || path.join(HOME, "AppData", "Roaming"), "Claude", "claude_desktop_config.json") : path.join(HOME, "Library", "Application Support", "Claude", "claude_desktop_config.json"), format: "json", key: "mcpServers", skill: path.join(HOME, ".claude", "skills", "pipeline") },
  { id: "windsurf", name: "Windsurf", config: path.join(HOME, ".codeium", "windsurf", "mcp_config.json"), format: "json", key: "mcpServers", skill: path.join(HOME, ".codeium", "windsurf", "skills", "pipeline") }
];

function argValue(flag) {
  const i = args.indexOf(flag);
  if (i < 0 || i + 1 >= args.length) return null;
  const v = args[i + 1];
  return v.startsWith("--") ? null : v;
}

function loadServers() {
  const file = path.join(KIT, "servers.json");
  const reg = JSON.parse(fs.readFileSync(file, "utf8"));
  return {
    mcp: reg.servers.filter(s => !s.gui && !s.cliOnly),
    cli: reg.servers.filter(s => s.cliOnly),
    gui: reg.servers.filter(s => s.gui)
  };
}

function backup(file) {
  if (!fs.existsSync(file)) return null;
  const d = new Date();
  const stamp = [d.getFullYear(), String(d.getMonth() + 1).padStart(2, "0"), String(d.getDate()).padStart(2, "0"), "-", String(d.getHours()).padStart(2, "0"), String(d.getMinutes()).padStart(2, "0"), String(d.getSeconds()).padStart(2, "0")].join("");
  const bak = `${file}.bak.${stamp}`;
  fs.copyFileSync(file, bak);
  return bak;
}

function mergeToml(file, servers) {
  let text = fs.existsSync(file) ? fs.readFileSync(file, "utf8") : "";
  const added = [];
  for (const s of servers) {
    const header = `[mcp_servers.${s.id}]`;
    if (text.includes(header)) continue;
    const quotedArgs = s.args.map(a => JSON.stringify(a)).join(", ");
    text += `\n${header}\ncommand = ${JSON.stringify(s.command)}\nargs = [${quotedArgs}]\n`;
    added.push(s.id);
  }
  return { text, added };
}

function mergeJson(file, key, servers) {
  let obj = {};
  if (fs.existsSync(file)) {
    try { obj = JSON.parse(fs.readFileSync(file, "utf8")); }
    catch (e) { return { error: `JSON 解析失败，已跳过以免破坏原文件：${e.message}` }; }
  }
  obj[key] = obj[key] || {};
  const added = [];
  for (const s of servers) {
    if (obj[key][s.id]) continue;
    obj[key][s.id] = { command: s.command, args: s.args };
    added.push(s.id);
  }
  return { text: JSON.stringify(obj, null, 2) + "\n", added };
}

function installSkill(dir) {
  const src = path.join(KIT, "skill", "SKILL.md");
  if (!fs.existsSync(src)) return "skill 源文件缺失";
  if (DRY) return `将写入 ${path.join(dir, "SKILL.md")}`;
  fs.mkdirSync(dir, { recursive: true });
  const dest = path.join(dir, "SKILL.md");
  if (fs.existsSync(dest)) backup(dest);
  fs.copyFileSync(src, dest);
  return `已写入 ${dest}`;
}

// 每个 companion 是独立 skill（rea-companion / craft-companion / analyzer-companion），
// 用独立名字避免与官方 skill 同名冲突。装在 pipeline skill 的同级目录。
function companionIds() {
  const dir = path.join(KIT, "companions");
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true })
    .filter(d => d.isDirectory() && fs.existsSync(path.join(dir, d.name, "SKILL.md")))
    .map(d => d.name);
}

function installCompanions(skillDir) {
  const base = path.dirname(skillDir);
  const lines = [];
  for (const id of companionIds()) {
    const src = path.join(KIT, "companions", id, "SKILL.md");
    const dest = path.join(base, id, "SKILL.md");
    if (DRY) { lines.push(`将写入 ${dest}`); continue; }
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    if (fs.existsSync(dest)) backup(dest);
    fs.copyFileSync(src, dest);
    lines.push(`已写入 ${dest}`);
  }
  return lines;
}

function runCheck(reg) {
  const all = [...reg.mcp, ...reg.cli];
  const finder = process.platform === "win32" ? "where" : "which";
  console.log("工具可用性检查（只读，不改动任何文件）\n");
  for (const s of all) {
    if (!s.command) { console.log(`[GUI ] ${s.id.padEnd(20)} 需桌面应用：${s.install}`); continue; }
    const r = spawnSync(finder, [s.command], { encoding: "utf8", shell: process.platform === "win32" });
    const ok = r.status === 0;
    console.log(`[${ok ? "OK  " : "MISS"}] ${s.id.padEnd(20)} ${s.command}  ${ok ? "" : s.install}`);
  }
  console.log("\nMISS 的项：先安装工具，再运行本脚本写入 MCP 配置。脚本不会替你安装。");
}

function main() {
  const reg = loadServers();
  if (CHECK) { runCheck(reg); return; }

  const customConfig = argValue("--config");
  let targets = AGENTS;
  if (customConfig) {
    const fmt = argValue("--format") || (customConfig.endsWith(".toml") ? "toml" : "json");
    targets = [{
      id: "custom",
      name: "自定义 agent",
      config: path.resolve(customConfig),
      format: fmt,
      key: argValue("--key") || "mcpServers",
      skill: path.resolve(argValue("--skill-dir") || path.join(HOME, ".agents", "skills", "pipeline"))
    }];
  }

  console.log(DRY ? "=== DRY RUN：只预览，不写任何文件 ===\n" : "=== 接入 MCP 与 pipeline skill ===\n");
  const summary = [];

  for (const agent of targets) {
    const exists = fs.existsSync(agent.config);
    const result = agent.format === "toml"
      ? mergeToml(agent.config, reg.mcp)
      : mergeJson(agent.config, agent.key, reg.mcp);

    console.log(`[${agent.name}] ${agent.config}${exists ? "" : " (新建)"}`);
    if (result.error) { console.log(`  ! ${result.error}\n`); continue; }
    if (!result.added.length) { console.log("  已存在全部 server，跳过\n"); }
    else {
      console.log(`  将加入: ${result.added.join(", ")}`);
      if (!DRY) {
        const bak = backup(agent.config);
        fs.mkdirSync(path.dirname(agent.config), { recursive: true });
        fs.writeFileSync(agent.config, result.text, "utf8");
        console.log(`  已写入；备份: ${bak || "无原文件"}`);
      }
      console.log("");
    }
    console.log(`  skill: ${installSkill(agent.skill)}`);
    for (const line of installCompanions(agent.skill)) console.log(`  companion: ${line}`);
    summary.push(agent.name);
  }

  console.log("\n=== 通过 shell 调用（非 MCP） ===");
  for (const s of reg.cli) console.log(`  ${s.id}: ${s.role}`);

  if (args.includes("--vscode-template")) {
    const dir = argValue("--vscode-template") || ".";
    const out = path.join(path.resolve(dir), ".vscode", "mcp.json");
    const servers = {};
    for (const s of reg.mcp) servers[s.id] = { command: s.command, args: s.args };
    if (!DRY && !fs.existsSync(out)) {
      fs.mkdirSync(path.dirname(out), { recursive: true });
      fs.writeFileSync(out, JSON.stringify({ servers }, null, 2) + "\n", "utf8");
    }
    console.log(`\nVS Code 项目模板: ${out}${DRY ? " (dry)" : fs.existsSync(out) ? " (已存在，未覆盖)" : " (已写入)"}`);
  }

  console.log("\n=== 下一步 ===");
  console.log("1. 复制 manifest.template.json 到项目根，填 authorization / scope / budget");
  console.log("2. 让 agent 读取 pipeline skill，按 00 → 05 阶段执行");
  console.log("3. `--check` 可随时检查哪些工具还没装；`--dry-run` 可预览配置改动");
  console.log("\n受影响 agent: " + summary.join(" / "));
}

main();
