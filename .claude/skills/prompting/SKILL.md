---
name: prompting
description: >
  Apply when writing, editing or reviewing text that instructs a model:
  CLAUDE.md and AGENTS.md files, skills (SKILL.md), system prompts, agent
  definitions, prompt templates (.j2) and subagent briefs, for any vendor's
  model. Corrects habits that misfire on current models and names the vendor
  guide to read before writing for a Claude, GPT or Gemini model.
---

# Prompting

These rules correct habits of prompt writing that current models misread or do not need. Project conventions take precedence.

## Before writing

- **Read every file that loads together with the one you edit:** user-level, project and nested instruction files, and the skills they name. When two lines disagree, a model picks one of them or stops, so correct the old line instead of adding another.
- **Find out which models read the text.** For one model, read its guide first. An instruction file or a skill often serves several, so leave out wording that a vendor recommends for only one.
- **Add to a working prompt only for behavior you have seen.** Change one thing at a time and compare the results on the same tasks.

## Wording

- **Write rules as plain sentences.** Capitals, "IMPORTANT" and "CRITICAL" make current models apply a rule where it does not belong. If a model misses a plain line, shorten the file around it.
- **Keep "never", "always" and "only" for rules without exceptions,** because models take them literally. For a judgment call, state the condition: "Ask for approval before deleting files" instead of "Never delete files". "Try to" and "if possible" are also taken literally, as permission to skip the rule.
- **Give the reason with the rule.** "Write dates as YYYY-MM-DD, because the importer rejects other formats" also covers cases that the rule does not name.
- **Write each rule as if it had always applied.** "Now", "no longer" and "instead of the old way" describe an edit that the model never saw. Leave out the incident or ticket behind a rule.
- **Say what to do.** "Write in flowing paragraphs" works better than "Do not use Markdown".
- **Give a style rule a scope,** such as "in replies to me". Without one, it also changes documents and the product's own text.
- **Give a number only for a real limit.** A style limit such as "20 words per sentence" can make the text choppy, so say what the reader needs instead.
- **Name the content to leave out** instead of writing "be concise". Some current models are already concise, and rules such as "drop articles" make their replies hard to read.
- **Expect examples to be copied,** including their length, tone and structure. Use them to fix an output format, vary them, and label them as examples. In a tool description, explain the parameters instead, because usage examples narrow what the model tries.
- **Leave out emojis** unless the user asks for them.

## Content

- **Cut what current models do unasked:** "be thorough", "think step by step", "double-check your work", a description of the folder structure. Such lines cost extra checks, test runs and context. Keep a line if the model would get the task wrong without it.
- **Do not ask for the model's reasoning,** in the reply or in a JSON field, because current Claude models can refuse. Ask for a short explanation of the result.
- **Write down what the model cannot find out:** decisions made outside the repository, the exact commands for tests and checks, places where the code misleads, and who reads the output.
- **Describe the result and how to check it.** Name a command that passes or fails. Number the steps only when their order matters, as in a release.
- **Add a rule when a mistake repeats,** and word it for the general case. A rule written after a single mistake steers later sessions around a problem that is not there.
- **Leave out values that change:** model names, API parameters, prices, dates, versions and vendor limits. Point to the file or page that holds them. Take model names and parameters from the vendor's page, because the ones you remember may be retired.
- **Keep the facts of one machine out of shared files.** Home paths, installed tools and local addresses belong in the user-level file.
- **Name the actions that need approval,** and the routine steps that need none. A category such as "anything that affects others" stops routine work too.
- **Enforce a rule that must hold** with a hook, a permission rule, a linter or a CI check. A model can decide that an instruction does not apply.

## Where text goes

- A user-level or top-level instruction file loads in every session, so it holds only what every task needs. A procedure goes into a skill. Details go into a file with a condition for reading it: "Read `database.md` when changing the schema."
- Claude Code joins its instruction files, and none overrides another. Codex lets the file closest to the working directory override the others, and stops adding files at a size limit.
- By default, Claude Code reads a project's `AGENTS.md` only when the project has no `CLAUDE.md` or `CLAUDE.local.md`. Adding one of these hides `AGENTS.md` unless the new file imports it.
- Name a skill after its task, because Codex by default lists skills by name only. Keep the description short and start with the main case, in words a user would type, because Claude Code cuts descriptions when many skills are installed.
- Assume that a subagent has not seen the conversation. Its brief gives the task, file paths, decisions already made and what to return.
- For a Jinja template, read `references/jinja-patterns.md`, which has example layouts and a syntax check.

## Vendor guides

Read the vendor's guide before writing for a specific model. A model does not know its own guide, which comes out after the model's training data ends. Where a guide differs from this skill, follow the guide.

| Vendor | Current models | Prompting guide | Guides for single models |
|---|---|---|---|
| Anthropic | https://platform.claude.com/docs/en/models/overview | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices | Table "Model-specific guidance" on the same page |
| OpenAI | https://developers.openai.com/api/docs/models | Section "Prompting best practices" in https://developers.openai.com/api/docs/guides/latest-model | Entries "Using GPT-..." in https://developers.openai.com/api/docs/llms.txt |
| Google | https://aistudio.google.com/docs/latest-model | https://aistudio.google.com/docs/prompting-strategies | List "What's new guides" in https://aistudio.google.com/docs/latest-model |

- Follow the links on these pages instead of building an address from a model name, because one guide can cover several models.
- Download the pages with `curl`, adding `.md` to an address that does not already end in `.md` or `.txt`. A web-fetch tool may return a summary without the exact wording.
- The guides are mostly about applications that call an API. For an instruction file, use what they say about the model's behavior and leave out their sample prompts.

API parameters and migration are not covered here, because both tools ship that material:

- In Claude Code, the bundled `claude-api` skill covers them, and the user can run `/doctor prompt-audit` to check instruction files, skills and agent definitions for outdated or conflicting text. Both cover Claude models only.
- In Codex, the user can type `$openai-docs` to migrate a project to a newer OpenAI model.
