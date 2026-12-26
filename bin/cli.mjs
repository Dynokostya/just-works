#!/usr/bin/env node

import { readFileSync, writeFileSync, existsSync, lstatSync, statSync, mkdirSync, cpSync, copyFileSync, rmSync, readdirSync, mkdtempSync, renameSync, symlinkSync, readlinkSync, realpathSync } from 'node:fs';
import { join, dirname, basename, relative, resolve } from 'node:path';
import { homedir, tmpdir } from 'node:os';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const PACKAGE_ROOT = join(__dirname, '..');

// ---------------------------------------------------------------------------
// Colors
// ---------------------------------------------------------------------------
const isTTY = process.stdout.isTTY;
const GREEN  = isTTY ? '\x1b[0;32m' : '';
const YELLOW = isTTY ? '\x1b[0;33m' : '';
const RED    = isTTY ? '\x1b[0;31m' : '';
const BOLD   = isTTY ? '\x1b[1m'    : '';
const NC     = isTTY ? '\x1b[0m'    : '';

const info  = (msg) => console.log(`${GREEN}[+]${NC} ${msg}`);
const warn  = (msg) => console.log(`${YELLOW}[!]${NC} ${msg}`);
const error = (msg) => console.error(`${RED}[x]${NC} ${msg}`);

// ---------------------------------------------------------------------------
// Usage
// ---------------------------------------------------------------------------
function usage() {
  console.log(`Usage: just-works [OPTIONS]

Install just-works skills, instructions and settings globally.

Options:
  --personal         Use opinionated settings.json (permissions, hooks, sounds)
                     Default: minimal settings.json.default
  --azure            Use Azure OpenAI config instead of direct OpenAI API
  --default          Forget the --personal and --azure of the last install
  --force-config     Replace settings.json and config.toml even when you edited them
  --skip-config         Skip installing settings/config files (still migrates a legacy rtk hook)
  --skip-statusline     Skip installing statusline-command.sh
  --skip-skills-claude  Skip installing Claude Code skills
  --skip-skills-codex   Skip installing Codex skills
  --claude-only      Install only Claude Code files (~/.claude/, plus shared skills in ~/.agents/)
  --codex-only       Install only Codex files (~/.codex/, ~/.agents/)
  --dry-run          Show what would be installed without making changes
  --no-backup        Skip backup prompt, disable backups (for CI/non-interactive)
  -v, --version      Print version and exit
  -h, --help         Show this help message

Environment:
  CLAUDE_CONFIG_DIR  Claude Code config dir to install into (default ~/.claude)
  CODEX_HOME         Codex home to install into (default ~/.codex)

What gets installed:
  ~/.agents/
    skills/       Coding and prompting standards (canonical shared skills hub)

  ~/.claude/
    skills/       Symlinks to ~/.agents/skills/ (or copies if --skip-skills-codex)
    output-styles/  Selectable output styles (compressed, ...)
    settings.json             Permission and hook configuration
    CLAUDE.md                 Global behavioral instructions
    statusline-command.sh     Status line script (needs jq)
    hooks/skill-guard.sh      Reminds Claude to load coding skills when it edits code (needs jq)

  ~/.codex/
    config.toml   Codex CLI configuration (--azure for Azure OpenAI)
    AGENTS.md     Global behavioral instructions

Skills and output styles are installed one entry at a time. Other files in
those directories are never touched. Each home keeps a .just-works-manifest
listing the entries it installed; entries that a later version no longer ships
are removed (after a backup, unless --no-backup). The manifest also records
--personal and --azure, and a later run without them uses them again.

An edited settings.json keeps your changes: values you left alone follow the
shipped file. An edited config.toml is left as it is, and the new version is
written next to it as config.toml.just-works-new. Files that are symlinks are
left as they are.`);
}

// ---------------------------------------------------------------------------
// Parse arguments
// ---------------------------------------------------------------------------
const args = process.argv.slice(2);
const flags = {
  personal: false,
  azure: false,
  defaultMode: false,
  forceConfig: false,
  dryRun: false,
  claudeOnly: false,
  codexOnly: false,
  skipConfig: false,
  skipStatusline: false,
  skipSkillsClaude: false,
  skipSkillsCodex: false,
  noBackup: false,
};

for (const arg of args) {
  switch (arg) {
    case '--personal':          flags.personal = true; break;
    case '--azure':             flags.azure = true; break;
    case '--default':           flags.defaultMode = true; break;
    case '--force-config':      flags.forceConfig = true; break;
    case '--dry-run':           flags.dryRun = true; break;
    case '--claude-only':       flags.claudeOnly = true; break;
    case '--codex-only':        flags.codexOnly = true; break;
    case '--skip-config':       flags.skipConfig = true; break;
    case '--skip-statusline':   flags.skipStatusline = true; break;
    case '--skip-skills-claude': flags.skipSkillsClaude = true; break;
    case '--skip-skills-codex': flags.skipSkillsCodex = true; break;
    case '--no-backup':         flags.noBackup = true; break;
    case '-v': case '--version': {
      const pkg = JSON.parse(readFileSync(join(PACKAGE_ROOT, 'package.json'), 'utf8'));
      console.log(pkg.version);
      process.exit(0);
    }
    case '-h': case '--help':
      usage();
      process.exit(0);
    default:
      error(`Unknown option: ${arg}`);
      usage();
      process.exit(1);
  }
}

if (flags.claudeOnly && flags.codexOnly) {
  error('--claude-only and --codex-only are mutually exclusive');
  process.exit(1);
}

// ---------------------------------------------------------------------------
// Timestamp & paths
// ---------------------------------------------------------------------------
const now = new Date();
const pad = (n) => String(n).padStart(2, '0');
const TIMESTAMP = `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}_${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`;

const HOME = homedir();
// Same variables Claude Code and Codex read, so a second profile (~/.claude-2) can be targeted.
const CLAUDE_HOME = process.env.CLAUDE_CONFIG_DIR || join(HOME, '.claude');
const CODEX_HOME  = process.env.CODEX_HOME || join(HOME, '.codex');
const AGENTS_HOME = join(HOME, '.agents');
const BACKUP_DIR  = join(HOME, 'just-works-backups', TIMESTAMP);

// ---------------------------------------------------------------------------
// Core operations
// ---------------------------------------------------------------------------
const exists = (p) => { try { lstatSync(p); return true; } catch { return false; } };
const isJunk = (name) => name === '.DS_Store' || name === '__pycache__' || name === '.gitkeep';
const copyFilter = (src) => { const n = src.split(/[\\/]/).pop(); return n !== '.DS_Store' && n !== '__pycache__'; };

// Back up a file, directory or symlink (a symlink is copied as a link, not followed).
function backupTarget(targetPath, backupDir, dryRun) {
  if (!exists(targetPath)) return;
  let relPath = relative(HOME, targetPath);
  // A target outside the home dir keeps its absolute path under the backup dir.
  if (relPath.startsWith('..')) relPath = resolve(targetPath).replace(/^([A-Za-z]:)?[\\/]+/, '');
  const backupPath = join(backupDir, relPath);
  if (dryRun) {
    warn(`Would back up: ${targetPath} -> ${backupPath}`);
  } else {
    mkdirSync(dirname(backupPath), { recursive: true });
    cpSync(targetPath, backupPath, { recursive: true, force: true, verbatimSymlinks: true });
    warn(`Backed up: ${targetPath} -> ${backupPath}`);
  }
}

function backupIfEnabled(targetPath, opts) {
  if (opts.doBackup) backupTarget(targetPath, opts.backupDir, opts.dryRun);
}

function listEntries(dir) {
  return readdirSync(dir).filter((n) => !isJunk(n)).sort();
}

// Install one entry (a file or a whole skill/agent directory). Only the entry itself is
// replaced: a directory entry is replaced as a whole so files removed upstream do not linger,
// and nothing next to it is touched.
// Returns true when the entry was (or, in a dry run, would be) written.
function installEntry(src, dest, opts) {
  if (exists(dest) && !lstatSync(dest).isSymbolicLink() && sameTree(src, dest)) return false;
  if (opts.dryRun) {
    if (exists(dest)) {
      backupIfEnabled(dest, opts);
      warn(`Would replace: ${dest}`);
    }
    return true;
  }
  backupIfEnabled(dest, opts);
  mkdirSync(dirname(dest), { recursive: true });
  // rmSync on a symlink removes the link, not the directory it points to.
  rmSync(dest, { recursive: true, force: true });
  cpSync(src, dest, { recursive: true, filter: copyFilter });
  return true;
}

const sameFile = (a, b) => existsSync(a) && existsSync(b) && readFileSync(a).equals(readFileSync(b));

// True when two files, or two directories apart from junk entries, hold the same content.
function sameTree(a, b) {
  const aDir = statSync(a).isDirectory();
  if (aDir !== statSync(b).isDirectory()) return false;
  if (!aDir) return sameFile(a, b);
  const names = (dir) => readdirSync(dir).filter((n) => n !== '.DS_Store' && n !== '__pycache__').sort();
  const an = names(a), bn = names(b);
  return an.length === bn.length && an.every((n, i) => n === bn[i] && sameTree(join(a, n), join(b, n)));
}

// Resolve an existing or not-yet-created directory path so relative symlinks
// stay valid even during --dry-run or when parent dirs are themselves symlinks.
function resolveDirPath(dirPath) {
  let cur = resolve(dirPath);
  const parts = [];
  while (!existsSync(cur)) {
    const parent = dirname(cur);
    if (parent === cur) break;
    parts.unshift(basename(cur));
    cur = parent;
  }
  const base = existsSync(cur) ? realpathSync(cur) : cur;
  return parts.length ? join(base, ...parts) : base;
}

// Symlink one entry from target -> dest. Preserves an existing identical symlink
// without backing it up or recreating it; falls back to copying if symlinks fail.
function linkEntry(target, dest, fallbackSrc, opts) {
  const destDir = dirname(dest);
  const resolvedDestDir = resolveDirPath(destDir);
  const resolvedTargetDir = resolveDirPath(dirname(target));
  if (resolvedDestDir === resolvedTargetDir) return;

  const isWin = process.platform === 'win32';
  const resolvedTarget = join(resolvedTargetDir, basename(target));
  const linkTarget = isWin ? resolvedTarget : relative(resolvedDestDir, resolvedTarget);

  if (exists(dest) && lstatSync(dest).isSymbolicLink()) {
    const current = readlinkSync(dest);
    const same = isWin
      ? resolve(destDir, current).replace(/[\\/]+$/, '') === resolvedTarget.replace(/[\\/]+$/, '')
      : current === linkTarget;
    if (same) return;
  }

  if (opts.dryRun) {
    if (exists(dest)) {
      backupIfEnabled(dest, opts);
      warn(`Would replace with symlink: ${dest} -> ${linkTarget}`);
    }
    return;
  }

  backupIfEnabled(dest, opts);
  mkdirSync(destDir, { recursive: true });
  rmSync(dest, { recursive: true, force: true });
  try {
    symlinkSync(linkTarget, dest, isWin ? 'junction' : 'dir');
  } catch (err) {
    warn(`Could not symlink ${dest} -> ${linkTarget} (${err.message}); copying instead`);
    cpSync(fallbackSrc, dest, { recursive: true, filter: copyFilter });
  }
}

function installFile(srcFile, destFile, label, opts) {
  if (!existsSync(srcFile)) {
    warn(`Source not found, skipping: ${srcFile}`);
    return;
  }
  if (exists(destFile) && lstatSync(destFile).isSymbolicLink()) {
    info(`Linked, left as it is: ${destFile}`);
    return;
  }
  if (sameFile(srcFile, destFile)) {
    info(`Unchanged: ${label}`);
    return;
  }
  backupIfEnabled(destFile, opts);
  if (opts.dryRun) {
    info(`Would copy: ${srcFile} -> ${destFile}`);
  } else {
    mkdirSync(dirname(destFile), { recursive: true });
    rmSync(destFile, { force: true });
    copyFileSync(srcFile, destFile);
    info(`Installed: ${label} -> ${destFile}`);
  }
}

// Three-way merge of a JSON settings file. `base` is what the installer shipped last time,
// `mine` is the user's file, `next` is what it ships now. A value the user changed stays, a
// value the user left alone follows the shipped file, and lists merge as sets, so a rule the
// user removed stays removed.
const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const canon = (v) => JSON.stringify(v, (_, x) => (isObj(x) ? Object.fromEntries(Object.entries(x).sort()) : x));
const eq = (a, b) => canon(a) === canon(b);
const has = (list, x) => list.some((y) => eq(x, y));
function merge3(base, mine, next) {
  if (isObj(mine) && isObj(next)) {
    const b = isObj(base) ? base : {};
    const out = {};
    for (const k of new Set([...Object.keys(next), ...Object.keys(mine)])) {
      if (!(k in mine)) { if (!(k in b)) out[k] = next[k]; }
      else if (!(k in next)) { if (!(k in b) || !eq(b[k], mine[k])) out[k] = mine[k]; }
      else out[k] = merge3(k in b ? b[k] : null, mine[k], next[k]);
    }
    return out;
  }
  if (Array.isArray(mine) && Array.isArray(next)) {
    const b = Array.isArray(base) ? base : [];
    const kept = mine.filter((x) => !has(b, x) || has(next, x));
    return [...kept, ...next.filter((x) => !has(b, x) && !has(kept, x))];
  }
  return eq(mine, base) ? next : mine;
}

// The merged text of a JSON settings file, or null when the file is not JSON.
function mergeSettings(basePath, minePath, nextPath) {
  if (!minePath.endsWith('.json')) return null;
  try {
    const read = (path) => JSON.parse(readFileSync(path, 'utf8'));
    const base = existsSync(basePath) ? read(basePath) : null;
    return `${JSON.stringify(merge3(base, read(minePath), read(nextPath)), null, 2)}\n`;
  } catch {
    return null;
  }
}

// Install settings.json or config.toml without losing the user's edits. <home>/.just-works-base/
// keeps the version shipped last, which tells an edited file from an untouched one.
const BASE_DIR_NAME = '.just-works-base';
function installConfig(srcFile, destFile, label, opts) {
  const base = join(dirname(destFile), BASE_DIR_NAME, basename(destFile));
  if (!existsSync(srcFile)) {
    warn(`Source not found, skipping: ${srcFile}`);
    return;
  }
  if (exists(destFile) && lstatSync(destFile).isSymbolicLink()) {
    info(`Linked, left as it is: ${destFile}`);
    return;
  }
  let merged;
  if (opts.forceConfig || !exists(destFile) || sameFile(srcFile, destFile) || sameFile(base, destFile)) {
    installFile(srcFile, destFile, label, opts);
  } else if ((merged = mergeSettings(base, destFile, srcFile)) !== null) {
    if (merged === readFileSync(destFile, 'utf8')) {
      info(`Unchanged: ${label} (your edited file has the shipped values)`);
    } else {
      backupIfEnabled(destFile, opts);
      if (opts.dryRun) {
        info(`Would merge: ${label} into ${destFile} (your changes are kept)`);
      } else {
        writeFileSync(destFile, merged);
        info(`Merged: ${label} into ${destFile} (your changes are kept)`);
      }
    }
    if (!existsSync(base)) {
      warn(`No record of the ${basename(destFile)} installed before, so entries that just-works no longer ships may remain. Run once with --force-config for a clean file.`);
    }
  } else if (sameFile(srcFile, base)) {
    info(`Unchanged: ${label} (kept your edited ${destFile})`);
  } else if (opts.dryRun) {
    warn(`Would keep your edited ${destFile} and write the new version to ${destFile}.just-works-new`);
  } else {
    copyFileSync(srcFile, `${destFile}.just-works-new`);
    warn(`Kept your edited ${destFile}. The new version is in ${destFile}.just-works-new`);
    warn(`Compare them with: diff "${destFile}" "${destFile}.just-works-new"`);
  }
  if (!opts.dryRun && !sameFile(srcFile, base)) {
    mkdirSync(dirname(base), { recursive: true });
    copyFileSync(srcFile, base);
  }
}

// ---------------------------------------------------------------------------
// Manifest: which entries just-works installed into a home directory. Used to remove
// entries that a later version renamed or deleted, without touching other files.
// ---------------------------------------------------------------------------
const MANIFEST_NAME = '.just-works-manifest';

// Entries shipped by earlier versions, used when a home has no manifest yet.
const LEGACY_ENTRIES = {
  claude: ['skills/opus-5-prompting', 'skills/fable-5-prompting', 'skills/gpt-5-6-prompting', 'skills/predictive-ux-evaluation',
    'skills/opus-5-6-prompting', 'skills/fable-5-2-prompting', 'skills/gpt-6-prompting', 'skills/gemini-3-prompting', 'CLAUDE-CHAT.md', 'agents/diagrammer.md',
    'agents/ticket-creator.md', 'commands/git-sync.md', 'commands/project-docs.md'],
  codex: ['agents/diagrammer.toml', 'agents/ticket-creator.toml', 'prompts/git-sync.md', 'prompts/project-docs.md'],
  agents: ['skills/opus-5-prompting', 'skills/fable-5-prompting', 'skills/gpt-5-6-prompting', 'skills/predictive-ux-evaluation',
    'skills/opus-5-6-prompting', 'skills/fable-5-2-prompting', 'skills/gpt-6-prompting', 'skills/gemini-3-prompting'],
};

const scopeOf = (entry) => (entry.includes('/') ? entry.split('/')[0] : '.');

// A manifest line must stay inside the home directory.
function entryIsSafe(entry) {
  if (!entry || entry.startsWith('/') || entry.includes('//')) return false;
  return !entry.split('/').some((part) => part === '' || part === '.' || part === '..');
}

class Manifest {
  constructor(home, legacyKey, opts) {
    this.home = home;
    this.path = join(home, MANIFEST_NAME);
    this.opts = opts;
    this.added = new Set();
    this.doneScopes = new Set();
    this.mode = '';
    let raw;
    if (existsSync(this.path)) {
      const lines = readFileSync(this.path, 'utf8').split('\n').map((l) => l.trim());
      this.mode = (lines.find((l) => l.startsWith('# mode: ')) || '').slice('# mode: '.length);
      raw = lines.filter((l) => l && !l.startsWith('#'));
    } else {
      raw = LEGACY_ENTRIES[legacyKey];
    }
    this.old = raw.filter((e) => {
      if (entryIsSafe(e)) return true;
      warn(`Ignoring unsafe manifest entry: ${e}`);
      return false;
    });
  }

  // This run's flags plus the mode the manifest recorded, so an update without flags keeps
  // the mode. --default drops the recorded mode. `withAzure` is true where --azure applies.
  resolveMode(withAzure) {
    const recorded = flags.defaultMode ? [] : this.mode.split(' ');
    let personal = flags.personal;
    let azure = withAzure && flags.azure;
    if (recorded.includes('personal') && !personal) {
      personal = true;
      info('Using --personal from the last install (pass --default to drop it)');
    }
    if (withAzure && recorded.includes('azure') && !azure) {
      azure = true;
      info('Using --azure from the last install (pass --default to drop it)');
    }
    this.mode = [personal && 'personal', azure && 'azure'].filter(Boolean).join(' ') || 'default';
    return { personal, azure };
  }

  // Remove entries of `scope` that an earlier install owned but the current version no longer ships.
  prune(scope, shipped) {
    for (const entry of this.old) {
      if (scopeOf(entry) !== scope) continue;
      const name = scope === '.' ? entry : entry.slice(scope.length + 1);
      if (shipped.includes(name)) continue;
      const target = join(this.home, entry);
      if (!exists(target)) continue;
      backupIfEnabled(target, this.opts);
      if (this.opts.dryRun) {
        warn(`Would prune (no longer shipped): ${target}`);
      } else {
        rmSync(target, { recursive: true, force: true });
        warn(`Pruned (no longer shipped): ${target}`);
      }
    }
  }

  // Install every entry of srcDir into <home>/<scope>/ and prune entries no longer shipped.
  syncScope(scope, srcDir, label) {
    if (!existsSync(srcDir)) {
      warn(`Source not found, skipping: ${srcDir}`);
      return;
    }
    const shipped = listEntries(srcDir);
    if (!shipped.length) throw new Error(`No entries in ${srcDir}; refusing to prune ${join(this.home, scope)}`);
    this.prune(scope, shipped);
    this.doneScopes.add(scope);
    const destDir = join(this.home, scope);
    let changed = 0;
    for (const name of shipped) {
      if (installEntry(join(srcDir, name), join(destDir, name), this.opts)) changed++;
      this.added.add(`${scope}/${name}`);
    }
    info(this.opts.dryRun
      ? `Would install: ${shipped.length} ${label} entries -> ${destDir}/ (${changed} would change)`
      : `Installed: ${shipped.length} ${label} entries -> ${destDir}/ (${changed} changed)`);
  }

  // Symlink every entry of srcDir from <targetDir>/<name> into <home>/<scope>/<name>
  // and prune entries no longer shipped.
  syncScopeLinks(scope, srcDir, targetDir, label) {
    if (!existsSync(srcDir)) {
      warn(`Source not found, skipping: ${srcDir}`);
      return;
    }
    const shipped = listEntries(srcDir);
    if (!shipped.length) throw new Error(`No entries in ${srcDir}; refusing to prune ${join(this.home, scope)}`);
    this.prune(scope, shipped);
    this.doneScopes.add(scope);
    const destDir = join(this.home, scope);
    for (const name of shipped) {
      linkEntry(join(targetDir, name), join(destDir, name), join(srcDir, name), this.opts);
      this.added.add(`${scope}/${name}`);
    }
    info(`${this.opts.dryRun ? 'Would link' : 'Linked'}: ${shipped.length} ${label} entries -> ${destDir}/ (via ${targetDir}/)`);
  }

  // Remove every entry of a scope that just-works no longer ships at all.
  retireScope(scope) {
    this.prune(scope, []);
    this.doneScopes.add(scope);
  }

  // Entries installed now, plus old entries of scopes this run skipped.
  save() {
    const all = new Set(this.added);
    for (const entry of this.old) {
      if (!this.doneScopes.has(scopeOf(entry))) all.add(entry);
    }
    if (this.opts.dryRun) {
      info(`Would write manifest: ${this.path}`);
      return;
    }
    mkdirSync(this.home, { recursive: true });
    const tmp = `${this.path}.tmp`;
    const mode = this.mode ? `# mode: ${this.mode}\n` : '';
    const entries = [...all].sort().map((entry) => `${entry}\n`).join('');
    writeFileSync(tmp, `# Entries installed by just-works, relative to this directory. Do not add your own files.\n${mode}${entries}`);
    renameSync(tmp, this.path);
  }
}

// Shared skills = Claude skills plus Codex-only overlays from .codex/skills
// (agents/openai.yaml is ignored by Claude Code and Antigravity).
function stageSkills() {
  const stage = mkdtempSync(join(tmpdir(), 'just-works-skills-'));
  for (const dir of [join(PACKAGE_ROOT, '.claude', 'skills'), join(PACKAGE_ROOT, '.codex', 'skills')]) {
    if (existsSync(dir)) cpSync(dir, stage, { recursive: true, force: true, filter: copyFilter });
  }
  return stage;
}

// rtk >= 0.37 deletes hooks/rtk-rewrite.sh, so a leftover hook entry breaks every Bash call.
// Point those "command" values at `rtk hook claude`, leaving the rest of the file byte-identical.
function migrateRtkHook(settingsPath, opts) {
  if (!existsSync(settingsPath)) return;
  try {
    const text = readFileSync(settingsPath, 'utf8');
    const updated = text.replace(/("command"\s*:\s*)"(?:[^"\\]|\\.)*rtk-rewrite\.sh(?:[^"\\]|\\.)*"/g, '$1"rtk hook claude"');
    if (updated === text) return;
    if (opts.doBackup) backupTarget(settingsPath, opts.backupDir, opts.dryRun);
    if (opts.dryRun) {
      info(`Would migrate: legacy rtk hook -> rtk hook claude in ${settingsPath}`);
    } else {
      writeFileSync(settingsPath, updated);
      info(`Migrated: legacy rtk hook -> rtk hook claude in ${settingsPath}`);
    }
  } catch (err) {
    // An unreadable or read-only (e.g. Nix-managed) file must not abort the rest of the install.
    warn(`Could not migrate legacy rtk hook in ${settingsPath} — set its command to "rtk hook claude" manually (${err.message})`);
  }
}

// ---------------------------------------------------------------------------
// Interactive backup prompt
// ---------------------------------------------------------------------------
function askBackup() {
  return new Promise((resolve) => {
    const rl = createInterface({ input: process.stdin, output: process.stdout });
    rl.question('Do you want to create backups? (Y/n) ', (answer) => {
      rl.close();
      const trimmed = (answer || 'Y').trim();
      resolve(!/^[Nn]/.test(trimmed));
    });
  });
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
async function main() {
  console.log(`${BOLD}just-works installer${NC}\n`);

  // Determine backup behavior
  let doBackup = true;
  if (!flags.dryRun) {
    if (flags.noBackup) {
      doBackup = false;
    } else if (!process.stdin.isTTY) {
      doBackup = true;
      warn('Non-interactive mode detected — backups enabled by default');
    } else {
      doBackup = await askBackup();
    }
    console.log();
  }

  const opts = { backupDir: BACKUP_DIR, doBackup, dryRun: flags.dryRun, forceConfig: flags.forceConfig };

  const wantClaudeSkills = !flags.codexOnly && !flags.skipSkillsClaude;
  const wantCodexSkills  = !flags.claudeOnly && !flags.skipSkillsCodex;
  // Install skills once into ~/.agents/skills/ and symlink them into ~/.claude/skills/,
  // unless the user explicitly passed --skip-skills-codex (avoiding ~/.agents/skills/).
  const useAgentsHub = wantCodexSkills || (wantClaudeSkills && !flags.skipSkillsCodex);

  let stage = null;
  try {
    // --- Shared skills (~/.agents/skills/) ---
    if (useAgentsHub) {
      console.log(`${BOLD}Skills${NC}`);
      stage = stageSkills();
      const agents = new Manifest(AGENTS_HOME, 'agents', opts);
      agents.syncScope('skills', stage, 'skill');
      agents.save();
      console.log();
    }

    // --- Claude Code ---
    if (!flags.codexOnly) {
      console.log(`${BOLD}Claude Code${NC}`);
      const claude = new Manifest(CLAUDE_HOME, 'claude', opts);
      // just-works shipped writer agents until 1.2.0.
      claude.retireScope('agents');
      if (!flags.skipSkillsClaude) {
        if (useAgentsHub) {
          claude.syncScopeLinks('skills', stage, join(AGENTS_HOME, 'skills'), 'skill');
        } else {
          claude.syncScope('skills', join(PACKAGE_ROOT, '.claude', 'skills'), 'skill');
        }
      } else {
        info('Skipping Claude skills (--skip-skills-claude)');
      }
      claude.retireScope('commands');
      claude.syncScope('output-styles', join(PACKAGE_ROOT, '.claude', 'output-styles'), 'output style');

      if (!flags.skipConfig) {
        if (claude.resolveMode(false).personal) {
          installConfig(join(PACKAGE_ROOT, '.claude', 'settings.json'),         join(CLAUDE_HOME, 'settings.json'), 'settings.json (personal)', opts);
        } else {
          installConfig(join(PACKAGE_ROOT, '.claude', 'settings.json.default'), join(CLAUDE_HOME, 'settings.json'), 'settings.json (default)',  opts);
        }
      } else {
        info('Skipping settings.json (--skip-config)');
        migrateRtkHook(join(CLAUDE_HOME, 'settings.json'), opts);
      }

      installFile(join(PACKAGE_ROOT, 'instructions', 'claude-global.md'), join(CLAUDE_HOME, 'CLAUDE.md'), 'CLAUDE.md', opts);
      installFile(join(PACKAGE_ROOT, '.claude', 'hooks', 'skill-guard.sh'), join(CLAUDE_HOME, 'hooks', 'skill-guard.sh'), 'hooks/skill-guard.sh', opts);
      // Scope "." holds the chat prompt file that earlier versions installed in the home dir.
      claude.retireScope('.');
      if (!flags.skipStatusline) {
        installFile(join(PACKAGE_ROOT, '.claude', 'statusline-command.sh'), join(CLAUDE_HOME, 'statusline-command.sh'), 'statusline-command.sh', opts);
      } else {
        info('Skipping statusline-command.sh (--skip-statusline)');
      }
      claude.save();
      console.log();
    }

    // --- Codex ---
    if (!flags.claudeOnly) {
      console.log(`${BOLD}Codex${NC}`);
      const codex = new Manifest(CODEX_HOME, 'codex', opts);
      // just-works shipped writer agents until 1.2.0.
      codex.retireScope('agents');
      codex.retireScope('prompts');

      if (flags.skipSkillsCodex) {
        info('Skipping Codex skills (--skip-skills-codex)');
      }

      if (!flags.skipConfig) {
        const { personal, azure } = codex.resolveMode(true);
        const azureDir = join(PACKAGE_ROOT, '.codex', 'config', 'azure');
        const configSrc = azure
          ? (personal ? join(azureDir, 'config.toml') : join(azureDir, 'config.toml.default'))
          : (personal ? join(PACKAGE_ROOT, '.codex', 'config.toml') : join(PACKAGE_ROOT, '.codex', 'config.toml.default'));
        const configLabel = `config.toml (${azure ? 'azure, ' : ''}${personal ? 'personal' : 'default'})`;
        installConfig(configSrc, join(CODEX_HOME, 'config.toml'), configLabel, opts);
      } else {
        info('Skipping config.toml (--skip-config)');
      }

      installFile(join(PACKAGE_ROOT, 'instructions', 'codex-global.md'), join(CODEX_HOME, 'AGENTS.md'), 'AGENTS.md', opts);
      codex.save();
      console.log();
    }
  } finally {
    if (stage) rmSync(stage, { recursive: true, force: true });
  }

  // --- Summary ---
  if (flags.dryRun) {
    console.log(`${YELLOW}Dry run complete — no files were modified.${NC}`);
  } else {
    console.log(`${GREEN}Done.${NC}`);
    if (doBackup) {
      console.log(`  Backups:     ${BACKUP_DIR}/`);
    }
    if (useAgentsHub) {
      console.log(`  Skills:      ${AGENTS_HOME}/skills/`);
    }
    if (!flags.codexOnly) {
      console.log(`  Claude Code: ${CLAUDE_HOME}/`);
    }
    if (!flags.claudeOnly) {
      console.log(`  Codex:       ${CODEX_HOME}/`);
    }
  }
}

main().catch((err) => {
  error(err.message);
  process.exit(1);
});
