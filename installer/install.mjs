#!/usr/bin/env node
// Install, update, hot-link or remove the medical-record skill.
// No dependencies; needs Node.js 18 or later.
//
//   npx -y github:<owner>/<repo>               install or update (copy) for Claude Code (~/.claude/skills)
//   ... --agent <name>[,<name>...]             install for other AI assistants instead: codex, gemini, cursor,
//                                              copilot, opencode, windsurf, qwen, trae, kimi, agents (the shared
//                                              ~/.agents/skills folder), claude; "detected" = every one found here
//   ... --link <dir>                           hot deploy: link the skill folder to a local working copy,
//                                              so every edit there is live at once (no reinstall)
//   ... --project                              use the current folder (e.g. ./.claude/skills) instead of your home
//   ... --dir <skills folder>                  use another skills folder
//   ... --status                               show what is installed
//   ... --uninstall                            remove it (only what this installer put there)
//   ... --force                                replace a folder this installer did not create
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const NAME = "medical-record";
const MARKER = ".skill-install.json";
// Only the skill folder is installed; the repository root (README, docs, installer) stays on GitHub.
const SKIP = new Set(["node_modules", ".git", "__pycache__", MARKER]);
const pkgRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const skillRoot = path.join(pkgRoot, "skills", "medical-record");
const HELP_LINES = 15;

const home = os.homedir();
const configHome = process.env.XDG_CONFIG_HOME || path.join(home, ".config");
const claudeHome = process.env.CLAUDE_CONFIG_DIR?.trim() || path.join(home, ".claude");
// Where each assistant reads skills: [label, folder in a project, folder in your home, folder whose presence means it is installed].
const AGENTS = {
  claude: ["Claude Code", ".claude/skills", path.join(claudeHome, "skills"), claudeHome],
  codex: ["Codex", ".agents/skills", path.join(home, ".agents", "skills"), process.env.CODEX_HOME?.trim() || path.join(home, ".codex")],
  gemini: ["Gemini CLI", ".agents/skills", path.join(home, ".gemini", "skills"), path.join(home, ".gemini")],
  cursor: ["Cursor", ".agents/skills", path.join(home, ".cursor", "skills"), path.join(home, ".cursor")],
  copilot: ["GitHub Copilot", ".agents/skills", path.join(home, ".copilot", "skills"), path.join(home, ".copilot")],
  opencode: ["OpenCode", ".agents/skills", path.join(configHome, "opencode", "skills"), path.join(configHome, "opencode")],
  windsurf: ["Windsurf", ".windsurf/skills", path.join(home, ".codeium", "windsurf", "skills"), path.join(home, ".codeium", "windsurf")],
  qwen: ["Qwen Code", ".qwen/skills", path.join(home, ".qwen", "skills"), path.join(home, ".qwen")],
  trae: ["Trae", ".trae/skills", path.join(home, ".trae", "skills"), path.join(home, ".trae")],
  kimi: ["Kimi Code CLI", ".agents/skills", path.join(home, ".agents", "skills"), path.join(home, ".kimi")],
  agents: ["shared .agents folder", ".agents/skills", path.join(home, ".agents", "skills"), path.join(home, ".agents")],
};
const ALIASES = { "claude-code": "claude", "gemini-cli": "gemini", "github-copilot": "copilot", universal: "agents" };

function arg(name) {
  const i = process.argv.indexOf(name);
  if (i < 0) return undefined;
  const v = process.argv[i + 1];
  if (!v || v.startsWith("--")) fail(`${name} needs a value`);
  return v;
}
const has = (name) => process.argv.includes(name);
function fail(msg) { console.error(`medical-record: ${msg}`); process.exit(1); }

const known = ["--agent", "--link", "--dir", "--project", "--status", "--uninstall", "--force", "--help", "-h"];
for (const a of process.argv.slice(2)) {
  if (a.startsWith("-") && !known.includes(a)) fail(`unknown option ${a} (see --help)`);
}
if (has("--help") || has("-h")) {
  console.log(fs.readFileSync(fileURLToPath(import.meta.url), "utf8").split("\n").slice(1, HELP_LINES).map((l) => l.replace(/^\/\/ ?/, "")).join("\n"));
  process.exit(0);
}

const detected = () => Object.keys(AGENTS).filter((k) => k !== "agents" && fs.existsSync(AGENTS[k][3]));

function agentNames() {
  const raw = arg("--agent");
  if (!raw) return ["claude"];
  const names = [];
  for (let n of raw.toLowerCase().split(",").map((x) => x.trim()).filter(Boolean)) {
    n = ALIASES[n] || n;
    if (n === "detected" || n === "all") {
      const found = detected();
      if (!found.length) fail(`no known AI assistant found on this computer; name one with --agent (${Object.keys(AGENTS).join(", ")})`);
      names.push(...found);
    } else if (AGENTS[n]) names.push(n);
    else fail(`unknown assistant "${n}" for --agent; choose from ${Object.keys(AGENTS).join(", ")}, detected`);
  }
  return names;
}

// One entry per skills folder; several assistants can share a folder (e.g. Codex and the shared .agents folder).
function targets() {
  if (arg("--dir")) return [{ labels: ["--dir"], skillsDir: path.resolve(arg("--dir")) }];
  const byDir = new Map();
  for (const n of agentNames()) {
    const [label, projectDir, homeDir] = AGENTS[n];
    const dir = has("--project") ? path.resolve(projectDir) : homeDir;
    const key = path.resolve(dir).toLowerCase();
    if (!byDir.has(key)) byDir.set(key, { labels: [], skillsDir: path.resolve(dir) });
    if (!byDir.get(key).labels.includes(label)) byDir.get(key).labels.push(label);
  }
  return [...byDir.values()];
}

function state(target) {
  let st;
  try { st = fs.lstatSync(target); } catch { return { kind: "none" }; }
  if (st.isSymbolicLink()) return { kind: "link", to: fs.readlinkSync(target) };
  if (st.isDirectory()) {
    try { return { kind: "copy", info: JSON.parse(fs.readFileSync(path.join(target, MARKER), "utf8")) }; }
    catch { return { kind: "foreign" }; }
  }
  return { kind: "foreign" };
}

function removeExisting(target, s) {
  if (s.kind === "none") return;
  if (s.kind === "foreign" && !has("--force")) {
    fail(`${target} exists and was not installed by this tool. Move it away, or rerun with --force to replace it.`);
  }
  if (s.kind === "link") {
    // Remove the link only, never what it points to. A Windows junction is removed with rmdir.
    try { fs.unlinkSync(target); } catch { fs.rmdirSync(target); }
  }
  else fs.rmSync(target, { recursive: true, force: true });
}

function version() {
  try { return JSON.parse(fs.readFileSync(path.join(pkgRoot, "package.json"), "utf8")).version; } catch { return "unknown"; }
}

const list = targets();
const forWhom = (t) => (t.labels[0] === "--dir" ? "" : ` (for ${t.labels.join(", ")})`);

if (has("--status")) {
  for (const t of list) {
    const target = path.join(t.skillsDir, NAME);
    const s = state(target);
    const msg = { none: "not installed", link: `hot-linked to ${s.to}`, copy: `installed copy ${s.info?.version} (${s.info?.installed})`, foreign: "a folder not created by this installer" }[s.kind];
    console.log(`${target}${forWhom(t)}: ${msg}`);
  }
  process.exit(0);
}

if (has("--uninstall")) {
  for (const t of list) {
    const target = path.join(t.skillsDir, NAME);
    const s = state(target);
    if (s.kind === "none") { console.log(`nothing to remove at ${target}`); continue; }
    removeExisting(target, s);
    console.log(`removed ${target}`);
  }
  process.exit(0);
}

const linkSrc = arg("--link");
let src = null;
if (linkSrc) {
  src = path.resolve(linkSrc);
  // Accept either the skill folder itself or a copy of the whole repository.
  if (!fs.existsSync(path.join(src, "SKILL.md")) && fs.existsSync(path.join(src, "skills", "medical-record", "SKILL.md"))) src = path.join(src, "skills", "medical-record");
  if (!fs.existsSync(path.join(src, "SKILL.md"))) fail(`${src} has no SKILL.md; point --link at the skill folder (skills/medical-record) or the repository`);
} else if (!fs.existsSync(path.join(skillRoot, "SKILL.md"))) fail(`no SKILL.md in ${skillRoot}`);

for (const t of list) {
  const target = path.join(t.skillsDir, NAME);
  const s = state(target);
  if (s.kind === "foreign" && !has("--force")) removeExisting(target, s); // stops with the explanation
  fs.mkdirSync(t.skillsDir, { recursive: true });
  if (src) {
    removeExisting(target, s);
    // A directory junction on Windows needs no administrator rights; elsewhere a normal symlink.
    fs.symlinkSync(src, target, process.platform === "win32" ? "junction" : "dir");
    console.log(`hot-linked ${target}${forWhom(t)} -> ${src}`);
    continue;
  }
  // Copy into a temporary folder first, then swap, so a failed copy never leaves a half-installed skill.
  const tmp = `${target}.tmp-${process.pid}`;
  fs.rmSync(tmp, { recursive: true, force: true });
  fs.cpSync(skillRoot, tmp, { recursive: true, filter: (p) => !SKIP.has(path.relative(skillRoot, p).split(path.sep)[0]) });
  fs.writeFileSync(path.join(tmp, MARKER), JSON.stringify({ name: NAME, version: version(), installed: new Date().toISOString() }, null, 1) + "\n");
  removeExisting(target, s);
  fs.renameSync(tmp, target);
  console.log(`${s.kind === "copy" ? "updated" : "installed"} ${NAME} ${version()} in ${target}${forWhom(t)}`);
}

console.log(src
  ? "Edits there are live at once; start a new session to load a changed SKILL.md description."
  : "Start a NEW session (chat) in your AI assistant to load it. Rerun the same command to update.");

if (!arg("--agent") && !arg("--dir")) {
  const others = detected().filter((k) => k !== "claude").map((k) => AGENTS[k][0]);
  if (others.length) console.log(`Also found ${others.join(", ")} on this computer. To install for them too, rerun with --agent detected`);
}
