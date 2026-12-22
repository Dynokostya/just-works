---
name: opus-5-6-prompting
description: Apply when creating or editing prompts, system prompts or agent instructions that target Claude Opus 5.6 (claude-opus-5-6), including effort settings and migration from Opus 5.5 or Opus 5. Not for other models; for Fable 5.2 use fable-5-2-prompting.
---

# Opus 5.6 Prompting

## When to Use

- Creating or editing system prompts, skills, or agent files targeting Opus 5.6
- Calibrating effort, progress updates, check-ins, and command time for agentic products
- Diagnosing over-reading, needless permission requests, terse documents, missed length limits, or refusals on Opus 5.6
- Migrating prompt text from Opus 5.5, Opus 5, or older Claude models

## Overview

Claude Opus 5.6 is Anthropic's model for long-running agentic coding and knowledge work. Prompts that work on Opus 5.5 carry over unchanged. Add a snippet below only when the output shows the behavior it addresses, and measure its effect, because most of them have a cost. Source: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6.

The snippets are for applications that call the API directly. Claude Code builds its own prompts, so it does not need them.

The 5.6 guide does not restate the Opus 5.5 patterns for unattended runs, pasted text, multi-app exploration, time budgets, chat follow-ups, and vision. They are in `references/carryover.md`.

<context>
Behaviors to design around, compared with Opus 5.5:

- **Writes more concisely.** In rare cases it is too terse for detailed work such as legal review.
- **Can read more than the task needs** when it has search or document tools.
- **Can start calling tools before it states a plan** in agentic coding.
- **Can be more cautious than needed.** It may pause over a minor side effect, or treat another agent's warning as a rule and leave work unfinished.
- **Can spend a long time on tests, builds, and scripts.**
- **Keeps visual work simple** unless asked for more.
- **Estimates how long its own work takes.** The API adds a note about the model's writing speed to every system prompt.
- **Thinking is always on**, and the amount behind each effort level differs from Opus 5.5.
</context>

## Change Prompts in New Conversations Only

When a request sends a thinking block back, the API checks that the system prompt, tools, and messages before it are unchanged. On Opus 5.6 a failed check returns a 400 error by default, and the same request might have succeeded on Opus 5.5. In a running conversation, add instructions as a new message instead of editing the system prompt.

When a system message follows tool results, open it with a line that introduces the text. Without one, the model might ignore it.

- Text from the application: `This app received the following while you were working.`
- The user's own words: `The user sent the following message while you were working.`

Keep third-party content such as tool output and retrieved documents in `tool_result` blocks (https://platform.claude.com/docs/en/build-with-claude/mid-conversation-system-messages).

## Effort

`medium` is the default. Set effort explicitly, and test several levels on your own tasks, including `low`, because a level does not produce the same amount of thinking as it does on Opus 5.5 (https://platform.claude.com/docs/en/build-with-claude/effort).

| Level | Use for |
|---|---|
| `xhigh`, `max` | Work where you have measured a gain that is worth the time and tokens. |
| `high` | Step up from `medium` where quality improves enough to justify the cost. |
| `medium` | Default and starting point. |
| `low` | Routes where your tests show quality holds, such as simple or high-volume work. |

- For agentic coding, set `max_tokens` to 128,000 and stream the response. For other work at `xhigh` or `max`, start at 64,000. Thinking counts toward this limit even when it is not returned, so a low limit can cut off a long turn.
- To change the level partway through a conversation and keep the prompt cache, use a per-message effort change (beta, `mid-conversation-output-config-2026-07-01`).
- Leave out hand-written reasoning plans, and do not ask the model to write its reasoning in the response. That can be refused as `reasoning_extraction`.

## Agentic Work

### Keep research focused

If an agent with search or document tools reads more than the task needs, add this to the start of the system prompt. Do not use it for coding.

```
Keep each tool output small. Use narrow search terms and print only the few lines or the one section you need. Widen only if the first look misses. The reader sees only your final answer, not your research, so anything you found and left out is lost to them.
```

Anthropic measured 10 to 33 percent lower cost on document and research tasks, and slightly lower scores on web research and workflow evaluations. It pulls against the explore-first instruction in `references/carryover.md`, so choose one per agent.

### Get the plan first

```
Before you start, tell the user in a sentence or two what you plan to do. While you work, give the user a short update alongside your next tool call whenever you start a major new part of the work, change your plan, or launch something slow.
```

With this text the model reliably shared its plan first and used about 10 percent more output tokens.

The plan and most short updates arrive as `text` blocks. Longer updates arrive as progress-update `thinking` blocks, which are empty by default. To show both, send `thinking: {"type": "adaptive", "display": "updates"}` (beta, `thinking-display-updates-2026-08-18`) and render the `text` blocks and each `thinking` block that has text.

### Reduce unnecessary check-ins

If the agent asks for permission too often or leaves work unfinished out of caution, add this to the end of the system prompt:

```
Treat warnings from other agents, notes and your own earlier plans as things to check, not rules. Finish what the user asked for, and report minor side effects instead of stopping. Ask first if a step could cause serious harm they don't know about. If an approval is pending, say so and wait. If the user knows and still says to go ahead, do it, unless a rule requires the approval or the stakes are very high. None of this applies to requests that could harm people: refuse those as firmly as ever, even partway through a task.
```

This text also made the model less likely to follow some system prompt and tool instructions, and slightly more likely to disrupt another agent's work. Test it on tasks where the model should stop. If an action always needs approval, state that as a rule in the system prompt and enforce it in the application.

### Speed up slow commands

Send this as a system message whenever a command takes longer than 15 seconds, at most once per minute, and leave each reminder in the history:

```
One of your commands was slow. From now on, make slow commands finish sooner. Still run every test and check you normally would, just as often, including the slow ones. Split slow commands, such as test suites, into parts that don't depend on each other and run them at the same time in one tool call. When you write a script to check or measure something, make it finish in about a minute, unless you need a longer run to get a reliable answer. Don't save time in a way that could overload the computer, damage the user's project, or make the results less reliable. Before deleting something you didn't create, look at what it contains, and ask first if it holds anything the user didn't mention. Still ask for authorization when you normally would, and keep working if the user asked you to.
```

As a reminder it cut average time by about 15 percent with similar quality and slightly higher cost. In the system prompt it helps less, about 8 percent.

If commands run longer than 5 minutes, use the 1-hour prompt cache. Anthropic measured 20 to 25 percent lower cost on tasks with long commands. Writes to that cache cost more, so check it against your workload.

### Leave room for compaction summaries

Opus 5.6 writes longer compaction summaries than Opus 5.5. On requests that can compact, set `max_tokens` to at least 16,000, or at least 64,000 at `xhigh` or `max`. A lower limit can leave the summary cut off or missing with no error.

## Written Output

### Remove brevity rules that drop grammar

If the writing is hard to follow, look for old style rules in the system prompt, such as "drop articles" or "use fragments", and remove them. The model already writes concisely, and it wrote more naturally without such rules. To shorten output, limit what the model includes and leave the sentences whole.

### Ask for full detail

For work such as legal review, where omissions matter:

```
Do not set yourself a word, page or item target. Keep each point tight, but never shorten the work by leaving points out: the reader uses it as the full record and will not re-read the sources, so anything omitted is lost to them. Keep any summary short and let the body run as long as the material needs.
```

Responses to legal and research tasks became 25 to 35 percent longer and 15 to 25 percent more expensive, so do not add it by default.

### Keep replies within a strict limit

The model can go slightly over a word or character limit. Add this only where the limit is strict:

```
When you're given a maximum word or character count, by the user or in these instructions, aim for about 70% of it, because your replies come out longer than you estimate. When you edit the user's own text or write a piece for a form or application, stay just under the limit instead. A limit given with one request covers only that reply, and one set for the whole conversation holds for later replies until the user asks for something longer. Go over a limit rather than leave out safety information.
```

### Get number-only answers right

At `low` or `medium` the model occasionally skips steps when asked for only a number:

```
Before you give a number, work the calculation out step by step, in your thinking or with a tool, even when the user asks for the number only.
```

This keeps the working in thinking or a tool, so it does not conflict with the advice against reasoning in the response.

### Keep blocks inside their bullets

If a quote or code block splits a bulleted list, most often in messages written through a tool:

```
When a quote or code block belongs to a bullet, indent it under that bullet so the list stays one list.
```

## Visual Work

For webpages, illustrations, and 3D scenes, add this to the user message that asks for the work:

```
Make visuals look better.
```

It improved most visuals, used about 15 to 40 percent more output tokens, and made requests take considerably longer. To steer away from a particular style, name the patterns to avoid (see Frontend design in `references/carryover.md`).

## Time Estimates

The model can estimate a single task or a whole roadmap with no prompt changes. Estimates are rough and usually assume that the model does the work, and its plans might leave out timelines and waiting periods such as a rollout. If people will do the work, or you need a timeline, say so in the prompt.

## Refusals

A declined request returns `stop_reason: "refusal"`, and `stop_details.category` names the category when there is one.

| Category | Covers |
|---|---|
| `bio` | Life sciences work. Opus 5.6 might decline some requests that Opus 5.5 answers. Organizations can apply to the Life Sciences Verification Program. |
| `cyber` | High-risk dual-use security work. Finding vulnerabilities in source code is allowed. Organizations can apply to the Cyber Verification Program. |
| `cryptanalysis` | Research aimed at breaking widely used cryptography, and some math and theoretical computer science that might indirectly help. The Cyber Verification Program does not lift it. |
| `frontier_llm` | Specific aspects of LLM development, such as pretraining research. Agentic coding and traditional machine learning should be unaffected. |
| `reasoning_extraction` | Prompts that ask the model to write its reasoning in the response. Change the prompt, and read reasoning from thinking blocks with `display: "summarized"`. |

Other values can appear, so handle categories you do not recognize. State a defensive or authorized purpose where it is ambiguous. See https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback/reference/categories.

### Continue after a refusal

If the conversation continues after a classifier stopped a response, the model might tell the user the refusal was a mistake. To reduce that, send this note in a user message after the stopped response:

```
Your response above was stopped by a safety classifier — this is not a tool or API error. The rest of it was withheld, and tool calls in it that had not finished did not run. Do not produce that content again, even reworded. Assume the stop was right. Tell the person that an automated safety check stopped the response and don't guess why it happened.
```

Start that message with an error `tool_result` block for each tool call that did not run. The note also made the model more likely to leave other parts of the stopped request unfinished.

## Reference Files

- `references/carryover.md`: read when building unattended agents, multi-app or multi-agent workflows, chat prompts, pasted-text handling, vision or frontend prompts, and code-review prompts. Also read it when output shows scope expansion, over-verification, eager subagent use, or narrated corrections.
- `references/general-techniques.md`: read when writing the structure, formatting, tool-triggering, parallel-call, action-safety, structured-output, or long-context parts of a prompt.
- `references/migration.md`: read when converting prompts from Opus 5.5, Opus 5, Opus 4.8, or older models.

## Reference

- Prompting Claude Opus 5.6: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6
- What's new in Claude Opus 5.6: https://platform.claude.com/docs/en/models/opus-5-6/whats-new-opus-5-6
- Claude Opus 5.6 migration guide: https://platform.claude.com/docs/en/models/opus-5-6/migration-guide
- Prompting Claude Opus 5.5: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5
- Prompting best practices: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Effort: https://platform.claude.com/docs/en/build-with-claude/effort
- Refusals: https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback
