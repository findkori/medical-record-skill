#!/usr/bin/env node
// Install, update, hot-link or remove the medical-record skill.
// No dependencies; needs Node.js 18 or later.
//
//   npx -y github:<owner>/<repo>               install or update (copy) into ~/.claude/skills/medical-record
//   npx -y github:<owner>/<repo> --link <dir>  hot deploy: link the skill folder to a local working copy,
//                                              so every edit there is live at once (no reinstall)
//   ... --project                              use ./.claude/skills of the current folder instead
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

function arg(name) {
  const i = process.argv.indexOf(name);
  if (i < 0) return undefined;
  const v = process.argv[i + 1];
  if (!v || v.startsWith("--")) fail(`${name} needs a value`);
  return v;
}
const has = (name) => process.argv.includes(name);
function fail(msg) { console.error(`medical-record: ${msg}`); process.exit(1); }

const known = ["--link", "--dir", "--project", "--status", "--uninstall", "--force", "--help", "-h"];
for (const a of process.argv.slice(2)) {
  if (a.startsWith("-") && !known.includes(a)) fail(`unknown option ${a} (see --help)`);
}
if (has("--help") || has("-h")) {
  console.log(fs.readFileSync(fileURLToPath(import.meta.url), "utf8").split("\n").slice(1, 13).map((l) => l.replace(/^\/\/ ?/, "")).join("\n"));
  process.exit(0);
}

const skillsDir = arg("--dir") ? path.resolve(arg("--dir"))
  : has("--project") ? path.resolve(".claude", "skills")
  : path.join(os.homedir(), ".claude", "skills");
const target = path.join(skillsDir, NAME);

function state() {
  let st;
  try { st = fs.lstatSync(target); } catch { return { kind: "none" }; }
  if (st.isSymbolicLink()) return { kind: "link", to: fs.readlinkSync(target) };
  if (st.isDirectory()) {
    try { return { kind: "copy", info: JSON.parse(fs.readFileSync(path.join(target, MARKER), "utf8")) }; }
    catch { return { kind: "foreign" }; }
  }
  return { kind: "foreign" };
}

function removeExisting(s) {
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

const s = state();

if (has("--status")) {
  const msg = { none: "not installed", link: `hot-linked to ${s.to}`, copy: `installed copy ${s.info?.version} (${s.info?.installed})`, foreign: "a folder not created by this installer" }[s.kind];
  console.log(`${target}: ${msg}`);
  process.exit(0);
}

if (has("--uninstall")) {
  if (s.kind === "none") { console.log(`nothing to remove at ${target}`); process.exit(0); }
  removeExisting(s);
  console.log(`removed ${target}`);
  process.exit(0);
}

fs.mkdirSync(skillsDir, { recursive: true });
const linkSrc = arg("--link");

if (linkSrc) {
  let src = path.resolve(linkSrc);
  // Accept either the skill folder itself or a copy of the whole repository.
  if (!fs.existsSync(path.join(src, "SKILL.md")) && fs.existsSync(path.join(src, "skills", "medical-record", "SKILL.md"))) src = path.join(src, "skills", "medical-record");
  if (!fs.existsSync(path.join(src, "SKILL.md"))) fail(`${src} has no SKILL.md; point --link at the skill folder (skills/medical-record) or the repository`);
  removeExisting(s);
  // A directory junction on Windows needs no administrator rights; elsewhere a normal symlink.
  fs.symlinkSync(src, target, process.platform === "win32" ? "junction" : "dir");
  console.log(`hot-linked ${target} -> ${src}\nEdits in ${src} are live at once; start a new session to load a changed SKILL.md description.`);
  process.exit(0);
}

if (!fs.existsSync(path.join(skillRoot, "SKILL.md"))) fail(`no SKILL.md in ${skillRoot}`);
// Copy into a temporary folder first, then swap, so a failed copy never leaves a half-installed skill.
const tmp = `${target}.tmp-${process.pid}`;
fs.rmSync(tmp, { recursive: true, force: true });
fs.cpSync(skillRoot, tmp, { recursive: true, filter: (p) => !SKIP.has(path.relative(skillRoot, p).split(path.sep)[0]) });
fs.writeFileSync(path.join(tmp, MARKER), JSON.stringify({ name: NAME, version: version(), installed: new Date().toISOString() }, null, 1) + "\n");
removeExisting(s);
fs.renameSync(tmp, target);
console.log(`${s.kind === "copy" ? "updated" : "installed"} ${NAME} ${version()} in ${target}\nStart a new session to load it. Rerun the same command to update.`);
