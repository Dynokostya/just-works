# Evals

The scripts in this folder measure what an instruction file or a skill changes in what a model writes. Every run is a real model call through the `claude` or `codex` command with your own login, so a full comparison uses plan quota or money. The checks in `tests/` need no model and are the ones to run after an ordinary change.

| Folder | What it compares | How one run works |
|---|---|---|
| `instructions/` | two versions of an instruction file, on ten scripted requests | `claude -p` in a throwaway project, with the file tools and no shell |
| `skills/` | a skill against no skill and against a one-line instruction | `claude -p` in safe mode with no tools |
| `staged-docs/` | the `staged-docs` skill against the behavior its cases describe | `claude plugin eval`; see `staged-docs/README.md` |

Finished runs are cached in `out/`, which git ignores, so repeating a command only runs what is missing and retries what failed. The cache key includes the instruction file or the prompt, so an edited file, skill or task gets new runs. Each runner writes its table to a `results/` folder that is kept in git, so the next run shows what changed.

## Instruction files

`instructions/run.py` creates a small project for each case in `instructions/cases.py`, copies the file under test into it as `CLAUDE.md`, sends one request, and then checks which files Claude changed and what it replied. The run loads no user settings, hooks, skills or user-level `CLAUDE.md`, and each case tells Claude whether the session is interactive or unattended.

```bash
git show v1.1.4:CLAUDE.md > /tmp/old.md
python3 evals/instructions/run.py old=/tmp/old.md new=instructions/claude-global.md
```

The cases state what `instructions/claude-global.md` asks for: for example, that a requested bug fix is made without a proposal, that a change with several reasonable designs is proposed first, and that a check that could not run is reported as not run. When you change a rule on purpose, change its case in the same commit.

Codex has no option that loads another file in place of `~/.codex/AGENTS.md`, so `--tool codex` tests the file that is installed. To compare two versions, run it before and after an install:

```bash
python3 evals/instructions/run.py --tool codex installed
```

Codex runs with the model of its own configuration and writes inside its workspace sandbox. On Linux that sandbox needs bubblewrap. Without it, `--codex-sandbox danger-full-access` lets the run write, with no limit on where. The case about a check that cannot run is skipped for Codex, because Codex has a shell.

## Skills

`skills/run.py` takes a suite from `skills/suites/`. A suite names a skill, a one-line instruction, a list of tasks, and checks that read the reply. Each task runs in three arms:

- `base`: the task alone.
- `line`: the one-line instruction before the task.
- `skill`: the body of the skill's `SKILL.md` before the task. Reference files of the skill are not included.

```bash
python3 evals/skills/run.py python_coding
python3 evals/skills/run.py python_coding --arms base,skill,before=/tmp/skills-before
```

The second form adds an arm that reads the skill from another folder, which compares two versions of a skill. To get the skills of an earlier commit into a folder, run `git archive <commit> .claude/skills | tar -x -C /tmp/skills-before --strip-components=2` after creating the folder. A check returns passed, failed, or not exercised when the reply never reached the rule. Read a table like this:

- A rule that `base` follows in every run needs no skill for this model. It is a candidate to cut.
- A rule that `skill` follows and `base` breaks is what the skill is for.
- Where `line` matches `skill`, one sentence in the instruction file can replace that part of the skill.

The checks are patterns in the reply, so they see whether a rule was followed and not whether the result is good. Read a sample of the replies in `out/` before you act on a table, and treat a difference of one run in a cell as noise.

## After a model release

A new model may follow unasked what an older model had to be told, and may read an old rule more literally than intended. To find such rules:

1. In Claude Code, run `/doctor prompt-audit`. It lists lines in the instruction files and skills that are dated for the current model or contradict each other.
2. Run `/skill-doctor`. It shows what each skill costs in context and how often it was used.
3. Run the instruction cases against the installed file and the skill suites, and compare the tables with the ones in git.
4. Cut or reword what the tables and the audit agree on, then run the affected suite again with the old version as an extra arm.

The default model and effort of both runners are `opus` and `xhigh`, the same as the shipped `--personal` settings. Pass `--model` and `--effort` to test another model.
