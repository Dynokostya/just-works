# just-works

This repository ships a configuration for Claude Code and OpenAI Codex: instruction files, skills, an output style, a hook and settings. Two installers copy it into a user's home folder. Nothing here is an application.

## Layout

- `instructions/claude-global.md` and `instructions/codex-global.md` are the instruction files that the installers copy to `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`. They are shipped content, not rules for work in this repository, so edit them as documents. `instructions/chat-assistants.md` is text to paste into the custom instructions of a chat app; no tool reads it.
- `.claude/skills/` holds the only copy of each skill. Files under `.codex/skills/<skill>/` are laid over it for Codex.
- `.claude/settings.json` and `.codex/config.toml` are the `--personal` variants. The `*.default` files are what a plain install gets.
- `install.sh` (macOS, Linux) and `bin/cli.mjs` (npm, also Windows) must behave the same. A change to one needs the same change in the other.
- `tests/` holds the checks that need no model. `evals/` holds comparisons that call a model and cost plan usage: what an instruction file or a skill changes in the output. Run those only when the owner asks; `evals/README.md` explains them.
- `src/` and `.claude/plans/*.md` are ignored by git.

## Checks

Run the checks that cover what changed:

```bash
bash tests/skill-guard.sh                 # the skill guard hook, with sample hook input
bash tests/installers.sh                  # both installers in throwaway home folders
python3 tests/settings_check.py personal  # settings against the installed Claude Code; also: default
claude plugin validate .claude/skills     # skill frontmatter
python3 -m unittest evals/staged-docs/tests/test_proposals.py   # the staged-docs skill's script
bash -n install.sh bootstrap.sh && node --check bin/cli.mjs
```

`tests/settings_check.py` starts `claude -p` against a local stand-in for the API, so it needs Claude Code installed and sends nothing over the network.

## Conventions

- A skill is written for both tools: keep it self-contained, with no `@file` references and no tool names that only one of them has.
- The README describes what an install does. When a settings file, a flag or the list of installed files changes, update the README in the same change.
- The installers only remove what an earlier install recorded in `.just-works-manifest`. When a shipped file or folder is renamed or dropped, add a retire step to both installers.
- Do not publish to npm or push a tag unless the owner asks for a release.
