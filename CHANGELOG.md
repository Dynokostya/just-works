# Changelog

## 1.2.0 (not released yet)

### Changed

- **Subagents.** With the `--personal` settings, subagents run on Opus at `xhigh` effort unless you ask for another model or effort, and they cannot start their own subagents. Workflows aim for fewer than 50 agents instead of Claude Code's default of fewer than 10, or fewer than 5 on a Pro plan.
- **Deny rules.** Both settings files now deny access to `.env` files, private keys, credential files, the SSH and GPG folders, and Terraform variables and state, anywhere on the file system. `.env.example`, `.env.sample` and `.env.template` stay readable. The rules that blocked `node_modules`, `build`, `dist`, `target` and `coverage` are gone, because they also blocked source folders with those names.
- **Skill guard.** The hook asks each agent once per skill and again after a context compaction, recognizes skills that a subagent preloads, and also reminds Claude after a shell command changed a code file. For `.tsx` files it asks for the TypeScript skill as well as the React skill.
- **Instruction files.** The files installed as `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` now live in `instructions/`. Claude proposes first only for new dependencies, deletes, history rewrites, migrations, anything visible to others, new architecture, and changes with more than one reasonable design. A described problem is answered with a finding and a proposal, and an unattended run or a subagent treats its brief as the approval. The Codex file names the tools of current Codex versions. Both files tell the agent to check review findings before acting on them, to stop a review loop after three rounds, and to check that older work is still needed before resuming it.
- **Installers.** An update keeps your edits to `settings.json` and leaves an edited `config.toml` in place, with the new version beside it as `config.toml.just-works-new`. The installers remember `--personal` and `--azure`, skip files that did not change, leave symlinked files alone, refuse to prune when the source folder is empty, and stop on an unknown option. `--default` and `--force-config` are new.
- **Prompting skill.** One `prompting` skill replaces `opus-5-6-prompting`, `fable-5-2-prompting`, `gpt-6-prompting` and `gemini-3-prompting`. It holds the rules for instruction files and points to each vendor's current guide.
- **Coding skills.** Statements that current versions made wrong are corrected: TypeScript 6 and 7 defaults and import extensions, `use()` and `useEffectEvent` in React, Tailwind v4 theming and merging, TanStack Table 9 and Base UI in shadcn/ui, the pytest-asyncio option and `httpx2` in Python, Swift 6.2 concurrency, blocking calls in ASP.NET Core, and PlantUML styling examples that did not render as described.
- **`minimal-coding` and `python-coding`.** Both are shorter. Comparisons in `evals/` showed which of their rules still change what Opus 5.6 writes. `minimal-coding` is one paragraph plus the list of protections to keep. `python-coding` keeps its security rules, the rules that changed the output, and facts about Python 3.14 and 3.15, `httpx2` and pytest-asyncio. It now asks for a traceback only when a failure is unexpected.
- **`human-writing`.** In a document that reports changes, a change that forces some readers to act stays in. The status rule distinguishes a check that is running from one that did not run.
- **`staged-docs`.** The review page loads current versions of its libraries, because the old diagram library could run a script hidden in a diagram. `serve --host` now answers on the given address, and `--allow-host` adds further names.
- **`business-documentation`.** `scripts/check_setup.js` names missing tools and prints the commands that install them. The Word file can declare its language, and screen capture no longer fails on an app that keeps a request open. Run the setup check after updating, because the pinned packages changed.
- **Other skills.** `design` has corrected motion, drawer and reveal recipes and a shorter description. `ticket-writing` states each rule once and puts its workflow first. `synthetic-user-research` runs only when you start it.

### Removed

- **Writer agents.** The six agents per tool (`python-code-writer` and the others) are no longer shipped, and an update removes the installed copies. The main session writes code with the coding skills.
- **rtk hook.** The `--personal` settings no longer rewrite Bash commands through `rtk`, because rewritten commands bypassed the deny rules. See the README for how to keep using rtk.
- **Long timeouts.** The `--personal` settings no longer set `CLAUDE_STREAM_IDLE_TIMEOUT_MS` and `API_TIMEOUT_MS` to 30 minutes, so Claude Code uses its shorter defaults and retries a dead connection sooner.
- **Codex hook file.** `.codex/hooks.json` and the `max_depth` and `hooks` settings are gone from the Codex configs.

### Added

- `tests/`: checks for the skill guard, both installers and the settings files, and a CI workflow that runs them.
- `evals/`: comparisons that show what an instruction file or a skill changes in a model's output.
- `AGENTS.md` at the repository root now describes this repository for agents that work on it.

### Fixed

- The version pin in the README set `JUST_WORKS_REF` for `curl` instead of `bash`, so it installed `main`.
- The hook and status line commands follow `CLAUDE_CONFIG_DIR`.
- The Azure configs keep `AZURE_OPENAI_API_KEY` out of the environment of commands that Codex runs.
