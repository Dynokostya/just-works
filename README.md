# just-works

I am tired of manually prompting Claude Code each time to include all tools, best practices, aggressive language — that's why I created this repo.

Drop-in instruction files, coding skills, and settings for **Claude Code** and **OpenAI Codex**.

Install it globally with one command and get the instructions, skills and guardrails in every project. To try the skills in one project only, copy `.claude/skills/` into it. The hook, the status line and the settings need the installer, because `settings.json` refers to files in `~/.claude/`.

For Codex in one project, copy `.claude/skills/` to `<project>/.agents/skills/`. Codex also loads a project's `.codex/config.toml` once you mark the project as trusted, except the model provider settings, so the Azure variant has to be installed globally.

## What's Inside

**Lean by default** — the `compressed` output style trims response tokens (filler, hedging, emojis); `minimal-coding` forces least-code solutions. Less context burned, lower cost.

**Full Claude Code fluency** — uses the whole toolset by default: `AskUserQuestion` for structured choices, rich markdown, and parallel tool calls — not plain-text walls.

**Main-session coding** — the main session writes code itself with the coding skill for the file type, so planning, edits and fixes share one context. Subagents take wide codebase exploration and large, self-contained pieces of work that can run in parallel. In Claude Code, the `skill-guard.sh` hook reminds Claude to load the coding skills: it refuses the first write to a Python, TypeScript, React, Swift or C# file once and names the coding skills for that file type and `minimal-coding`, and it sends the same reminder after a shell command has changed such a file. A plain retry passes, so the hook reminds and does not enforce.

**Skills** — coding standards (Python, TypeScript, React, Tailwind, shadcn/ui, Swift, C#, REST APIs), `minimal-coding` for least-code solutions, `prompting` for text that instructs a model (instruction files, skills, system prompts and agent briefs, with a table that leads to each vendor's current guide), `plantuml-diagramming` for diagrams, `human-writing` for documents that people outside the project can follow, `ticket-writing` for issue-tracker tickets, `design` for work on a web interface (several versions of a UI piece behind a picker, model-based usability checks such as a cognitive walkthrough, motion, typography and hierarchy, what makes a screen look AI-generated, keyboard, focus and form basics, and how the app feels on a phone). Applied automatically based on the file type you're editing or the task at hand. The exceptions are three skills that run only when you start them with a topic (`/<skill> <topic>`, or `$<skill>` in Codex). `staged-docs` builds a document with you piece by piece, in a mode you choose per piece (agent-drafted, step by step, or author-led), with review rounds you decide on a local page. `business-documentation` builds a Word and PDF walkthrough of a web app for business readers, one annotated screenshot per screen, with the same three modes per section; it needs Node.js 22 or later, uv and LibreOffice, and `scripts/check_setup.js` in the skill folder names what is missing and prints the commands that install it. `synthetic-user-research` uses AI personas for an early research signal within a narrow scope.

**Security** — both `settings.json` variants deny Claude Code access to `.env` files, private keys, the credential files of cloud and developer tools, the SSH and GPG folders, and Terraform variables and state. The rules cover Claude Code's file tools and the shell commands it recognizes as file reads, such as `cat` and `head`. A script that Claude runs can still read those files, so the rules lower the chance of a leak and do not replace a sandbox. The `--personal` variant also keeps lockfiles, databases, minified files and source maps out of reads to save context. Codex has no deny-list of this kind.

**BMad workflows** — [bmad-workflows.md](bmad-workflows.md) explains which BMad Method skills to run for a piece of work. Those skills come from a separate fork, and this repo's installers do not install them.

## Installation

Installs the instruction files, settings and skills globally to `~/.claude/` and `~/.codex/`. Skills install once to `~/.agents/skills/` and symlink into `~/.claude/skills/` (unless `--skip-skills-codex` is passed, which installs copies directly into `~/.claude/skills/`). The status line script (`statusline-command.sh`) and the skill-guard hook (`hooks/skill-guard.sh`) need [`jq`](https://jqlang.org/); without it, the hook lets every write through.

The installer only touches what this repo ships. It replaces each skill and output style one by one, so other skills already in those folders stay as they are, and so do your own agents. Before it replaces or removes anything it backs it up to `~/just-works-backups/<timestamp>/`, unless you answer `n` at the prompt or pass `--no-backup`. Each install writes a `.just-works-manifest` file in `~/.claude/`, `~/.codex/` and `~/.agents/` listing what it installed. On the next run, entries that a newer version no longer ships (renamed or deleted skills, for example) are removed from that list. Your own files are never in it. The manifest also records `--personal` and `--azure`, so a later run without flags installs the same variant; pass `--default` to go back to the minimal settings.

Your edits to `settings.json` survive an update: the installer keeps every value you changed, and the values you left alone follow the new version. An edited `config.toml` stays as it is, and the new version is written next to it as `config.toml.just-works-new`. Pass `--force-config` to replace both with the shipped files. `CLAUDE.md` and `AGENTS.md` are replaced on every install (after the backup), so keep your own rules in a project's instruction file. A file that is a symlink is left as it is.

To install into another Claude Code profile or Codex home, set the variable that tool already reads, for example `CLAUDE_CONFIG_DIR=~/.claude-2 ./install.sh --claude-only --skip-config` or `CODEX_HOME=~/.codex-work ./install.sh --codex-only`. Files in that profile that are symlinks, for example into `~/.claude/`, are left as they are.

> **For the best experience, add `--personal`** — installs my full opinionated config instead of the minimal defaults:
>
> ```bash
> curl -fsSL https://raw.githubusercontent.com/dynokostya/just-works/main/bootstrap.sh | bash -s -- --personal
> ```

### My `--personal` config vs default

`--personal` swaps the minimal `*.default` files for my opinionated config:

| | Default | `--personal` (my config) |
|---|---|---|
| Permissions | Claude Code's default mode | `bypassPermissions` + safe read-only allow-list |
| Deny rules | secret files | secret files, plus lockfiles, databases, minified files and source maps |
| Model / effort | Claude Code defaults | `opus` (Opus 5.6) main model at `xhigh` effort, subagents on `opus` (Opus 5.6) at `xhigh` effort unless you ask for another model or effort; subagents cannot start their own subagents (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` is `1`); workflows aim for fewer than 50 agents (`workflowSizeGuideline` is `large`) |
| Output style | `default` | `Compressed` (fewer tokens) |
| Codex | `gpt-6.3-astra` at `xhigh` effort + basic status line | `gpt-6.3-astra` at `xhigh` effort, `danger-full-access`, no approval prompts, up to 6 concurrent agent threads, MCP server (Playwright) |
| Hooks (Claude) | skill guard | skill guard + completion sound |

**The completion sound is macOS-only.** The `--personal` notification hook runs `afplay` with `/System/Library/Sounds/Glass.aiff`. On Linux and Windows it fails silently: swap `afplay` for your player (`paplay` or `aplay` on Linux), or remove the hook.

**`rtk` is no longer installed.** Earlier versions shipped a hook that let [`rtk`](https://github.com/rtk-ai/rtk) rewrite Bash commands to save tokens. The hook was removed for two reasons. Claude Code does not recognize a rewritten command as a file read, so the deny rules and the `permissions.ask` rules stop applying to it: with the hook, `cat .env` prints the file. rtk can also empty a shell variable whose value contains the word `just`, which aims the command at the wrong folder. To use rtk anyway, add its hook with `rtk init -g` and list the file-reading commands under `exclude_commands` in rtk's config. On the first update from a version before 1.2.0 the installer has no record of the settings it installed earlier, so an old rtk hook entry stays in `settings.json`: remove it by hand, or run once with `--force-config`.

### Quick install (recommended)

One-liner, no Node.js required. Needs `curl` and `tar` (preinstalled on macOS/Linux).

```bash
curl -fsSL https://raw.githubusercontent.com/dynokostya/just-works/main/bootstrap.sh | bash
```

With flags:

```bash
curl -fsSL https://raw.githubusercontent.com/dynokostya/just-works/main/bootstrap.sh | bash -s -- --personal
curl -fsSL https://raw.githubusercontent.com/dynokostya/just-works/main/bootstrap.sh | bash -s -- --dry-run
```

Pin to a specific version:

```bash
curl -fsSL https://raw.githubusercontent.com/dynokostya/just-works/main/bootstrap.sh | JUST_WORKS_REF=v1.1.4 bash
```

To update: re-run the command. The flags of the last install are remembered.

### Via npm

Requires [Node.js](https://nodejs.org/) 18+.

```bash
npx @dynokostya/just-works              # default settings
npx @dynokostya/just-works --personal   # opinionated settings (permissions, hooks, sounds)
npx @dynokostya/just-works@latest       # update
```

### From source

```bash
git clone https://github.com/dynokostya/just-works.git
cd just-works
./install.sh
```

`install.sh` runs on macOS and Linux. On Windows, install via npm.

To update: `git pull && ./install.sh`

### Options

```bash
--personal              # opinionated settings (pre-approved commands, hooks, sounds)
--azure                 # Codex config for Azure OpenAI instead of the OpenAI API
--default               # forget the --personal and --azure of the last install
--force-config          # replace settings.json and config.toml even when you edited them
--dry-run               # preview without changes
--skip-config           # skip settings.json (still migrates a legacy rtk hook entry)
--skip-statusline       # skip statusline-command.sh
--skip-skills-claude    # skip Claude Code skills
--skip-skills-codex     # skip Codex skills
--claude-only           # skip Codex
--codex-only            # skip Claude
--no-backup             # skip backup prompt (for CI/scripts)
```

### Codex config

Default install copies `config.toml.default` → `~/.codex/config.toml` (minimal model config).
Personal (my) install copies `config.toml` → `~/.codex/config.toml` (includes MCP servers).

For Azure OpenAI, add `--azure`. The installer then copies the matching file from `.codex/config/azure/`. After the install, edit `~/.codex/config.toml`: replace `<your-resource-name>` with your Azure OpenAI resource, and set the API key:

```bash
export AZURE_OPENAI_API_KEY="your-key-here"
```

The Azure variants keep this key out of the environment of the commands that Codex runs. Because you have edited the file, a later install leaves it alone and writes the new version to `~/.codex/config.toml.just-works-new` for you to compare.

### MCP for Claude Code

MCP servers are configured per project, not globally, and the installers do not copy an MCP file. To use the Playwright server in a project, download this repo's `.mcp.json` into it:

```bash
curl -fsSL https://raw.githubusercontent.com/dynokostya/just-works/main/.mcp.json -o /path/to/your/project/.mcp.json
```

Requires `npx` (Node.js) in your PATH.

## Troubleshooting

### `PreToolUse:Bash hook error` … `rtk-rewrite.sh: No such file or directory`

This applies if you still use the `rtk` hook of an earlier version. `settings.json` still points at the pre-0.37 rtk hook script, which rtk ≥ 0.37 deletes when it migrates — usually after restoring or copying an older `settings.json`. Every Bash call shows the error and runs without rtk.

`rtk init -g` doesn't repair this: it counts the stale entry as an installed hook and writes nothing ([rtk-ai/rtk#3693](https://github.com/rtk-ai/rtk/issues/3693)). Re-run the installer (add `--skip-config` to keep your settings), or patch the file directly — swap the path for other config dirs such as `~/.claude-2`:

```bash
perl -pi -e 's/("command"\s*:\s*)"(?:[^"\\]|\\.)*rtk-rewrite\.sh(?:[^"\\]|\\.)*"/$1"rtk hook claude"/g' ~/.claude/settings.json
```

Confirm with `rtk verify` (prefix `CLAUDE_CONFIG_DIR=<dir>` for other config dirs): it should report `native binary hook registered in settings.json` as `PASS`. Don't rely on `rtk init --show` here — it reports the stale entry as configured.

## Project Structure

```
.claude/
  skills/                 # Coding, writing and design skills (the single copy, also installed for Codex)
  output-styles/          # Selectable output styles (compressed)
  settings.json           # Personal permissions, hooks, env (--personal)
  settings.json.default   # Minimal settings
  statusline-command.sh   # Status line (needs jq)
  hooks/skill-guard.sh    # Reminds Claude to load the coding skills when it edits code (needs jq)
.codex/
  skills/                 # Codex-only extras laid over .claude/skills (<skill>/agents/openai.yaml)
  config.toml             # Personal config (--personal)
  config.toml.default     # Minimal config
  config/azure/           # Azure OpenAI variants of both
instructions/
  claude-global.md        # Installed as ~/.claude/CLAUDE.md
  codex-global.md         # Installed as ~/.codex/AGENTS.md
  chat-assistants.md      # The same rules for the custom instructions of a chat app; paste it by hand
bin/cli.mjs               # npx installer (macOS, Linux, Windows)
install.sh                # Installer for macOS and Linux
bootstrap.sh              # curl | bash wrapper around install.sh
tests/                    # Checks for the hook, the installers and the settings
evals/                    # Comparisons that show what an instruction file or a skill changes
.mcp.json                 # Playwright MCP server declaration to copy into a project
AGENTS.md                 # Notes for agents that work on this repository
bmad-workflows.md         # Guide to the BMad Method skills, which install separately
```

`.claude/` and `.codex/` are parallel and independent — use one or both.

## Customization

Put project rules in the project's own `CLAUDE.md` or `AGENTS.md`. They apply together with the global file, and a project convention replaces a skill default where the two differ. Your own agents in `~/.claude/agents/` or a project's `.claude/agents/` are not touched by the installer. Extend the deny-list in `~/.claude/settings.json`; an update keeps your additions.

If you fork this: write each skill once in `.claude/skills/`. The installers stage that folder with any files from `.codex/skills/` on top into `~/.agents/skills/` and symlink each skill into `~/.claude/skills/`, so put Codex-only files there under the same skill name. Codex doesn't support `@file` references, so keep each skill self-contained. Keep instructions model-agnostic.

## Tests and evals

`tests/` holds checks that need no model call: the skill guard hook, both installers and the settings files. `evals/` compares what a model writes with and without an instruction file or a skill. Those runs call a model, and [evals/README.md](evals/README.md) explains them. The current result tables are in `evals/instructions/results/` and `evals/skills/results/`.

## License

Apache 2.0. The `minimal-coding` skill contains text adapted from [ponytail](https://github.com/DietrichGebert/ponytail) under the MIT License; the license text is in `.claude/skills/minimal-coding/LICENSE`.
