# Migrating Prompts to Opus 5.6

Sources: the Opus 5.6 guide (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6), its migration guide (https://platform.claude.com/docs/en/models/opus-5-6/migration-guide), the Opus 5.5 and Opus 5 guides, and the shared best-practices guide. The steps for Opus 4.8 and older come from the shared guide and the context-engineering post (https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models).

## Contents

- From Opus 5.5
- From Opus 5
- From Opus 4.8
- From Opus 4.7 or older

## From Opus 5.5

Prompt text:

- [ ] Run existing prompts unchanged first; edit only for behavior you observe.
- [ ] Retest effort from `medium`. The level names match, but the amount of thinking behind each differs.
- [ ] Remove style rules that drop grammar for brevity, and brevity instructions written for Opus 5. Opus 5.6 is already more concise.
- [ ] For detailed documents such as legal reviews, check for missing points. Add the full-detail text where they appear.
- [ ] For research and document agents, check whether the model reads more than it needs. Add the focused-research text, or remove an explore-first instruction.
- [ ] If users need a plan before the first tool call, add the plan-first text.
- [ ] If the agent stops over minor side effects or other agents' warnings, add the check-in text and test tasks where it should stop.
- [ ] If a plan or estimate is for people, say who does the work and ask for a timeline.

Harness text and limits:

- [ ] Stop editing the system prompt, tools, or earlier messages in a running conversation. The request can return a 400 error. Append a message instead.
- [ ] Open each system message that follows tool results with a line that introduces the text.
- [ ] Raise `max_tokens` on requests that can compact to at least 16,000, or 64,000 at `xhigh` or `max`.
- [ ] If the harness clears old tool results, have the agent save what it needs earlier. Opus 5.6 gets no warning before they are cleared.
- [ ] Allow `null` or optional fields where source text may lack a value, and handle `schema_enforcement_failed`.
- [ ] Handle `frontier_llm` refusals, and expect more `bio` and `cryptanalysis` refusals.

For the remaining API changes, follow the migration guide.

## From Opus 5

Apply these, then the Opus 5.5 steps above:

- [ ] Set effort explicitly. The default drops from `high` to `medium`. Try `low` for subagents and latency-sensitive routes, and keep `xhigh` and `max` only where measured. To reduce thinking, lower effort rather than adding instructions.
- [ ] Remove show-your-reasoning instructions (`reasoning_extraction`), and rework prompts written for thinking disabled.
- [ ] Remove "think carefully before answering" lines from chat prompts; add the answer-finality snippet if re-examination is a problem.
- [ ] Render progress updates (`display: "updates"`), because longer ones arrive as thinking blocks. Replace instructions that tone narration down with the plan-first text, and add the silent-stretch reminder if long turns go quiet.
- [ ] For unattended agents: add the continuation harness and the standing turn-ending instruction; treat text-only turn ends as reports. Add time signals to multi-agent harnesses.
- [ ] In multi-app workflows, add the explore-first instruction only if the model misses information; keep untrusted content out of searched sources.
- [ ] Wrap pasted content in id-tagged `<pasted_content>` blocks and add the system-prompt note.
- [ ] Replace general "avoid a generic AI look" frontend instructions with specific named patterns.
- [ ] Retest vision scaffolding; add crop tools or higher-resolution inputs for the densest images.
- [ ] Retest the Opus 5 mitigations in `carryover.md` (long responses, over-verification, scope, correction narration, subagent spawning) and keep each only where the behavior still shows.
- [ ] Frame legitimate security and biology work explicitly. Opus 5.6 has more refusal categories than Opus 5.

## From Opus 4.8

Apply these, then the Opus 5 and Opus 5.5 steps above:

- [ ] Remove verification and self-check instructions ("include a final verification step", "use a subagent to verify").
- [ ] Replace subagent encouragement with explicit delegation criteria where spawning runs high.
- [ ] Remove "think step by step" and hand-written reasoning plans.
- [ ] Revalidate vision and frontend counter-prompting tuned for 4.8's house style.
- [ ] Rightsize context: convert worst-case guardrails to principles, state each instruction once across system prompt, tool descriptions, and CLAUDE.md, and move detail into selectively loaded skills.

## From Opus 4.7 or older

- [ ] Replace CRITICAL, MUST, ALWAYS, NEVER, REQUIRED, and MANDATORY with calm, direct wording.
- [ ] Remove anti-laziness prompts ("be thorough", "think carefully", "do not be lazy") and think-tool instructions.
- [ ] Replace prefill-based shape enforcement with structured outputs or "respond with JSON only".
- [ ] Remove "summarize every N tool calls" scaffolding.
- [ ] Add action-safety guardrails, a LaTeX opt-out if needed, and defensive-purpose framing for security prompts.
