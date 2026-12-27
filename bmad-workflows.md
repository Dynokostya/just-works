# BMAD Workflows

This guide shows which BMad Method skills to run for a piece of work, from a change that fits one session to a product with several epics. It ends with a one-line [reference](#skill-reference) for every skill in this fork. The fork, Dynokostya/BMAD-METHOD, follows upstream release v7.3.0 and adds a few changes of its own, described under [Fork changes](#fork-changes).

## Install and set up

You need Claude Code and [uv](https://docs.astral.sh/uv/), which runs the Python scripts the skills call.

1. Install every skill of the fork for Claude Code, for all your projects:

   ```sh
   npx skills add "https://github.com/Dynokostya/BMAD-METHOD#feature/claude-code-specific-bmad" -g --agent claude-code --skill '*' -y --copy
   ```

   `-g` installs for your user instead of one project, and `--copy` copies the skill files instead of linking them. The install includes `bmad` and the three module records, `bmod-method`, `bmod-core-tools` and `bmod-toolsmith`. A module record is a metadata skill that setup reads; you never invoke it.
2. In each project, ask the `bmad` skill to run `bmad setup`. It creates the project's `_bmad/` folder and asks the configuration questions.

Later, ask for `bmad status` to check versions without changing anything. To update, run `npx skills update -g -y`, then ask for `bmad setup` in each project. Run the first command even when `bmad status` reports no newer version, because it compares version numbers with upstream and misses changes made only in the fork. `bmad setup` refreshes `_bmad/`, offers to delete renamed and removed skills, and ends by offering any migration that applies.

## Where the work is kept

Skills write their documents under the output folder, which is `_bmad-output/` unless `core.output_folder` is changed in `_bmad/custom/config.toml`. Each document is a folder named `<type>-<slug>/` that holds `<type>-<slug>.md`, for example `prd-checkout/prd-checkout.md`.

An initiative is one body of work, such as a product or a large feature, kept in its own folder `initiative-<slug>/` under the output folder. Skills write into the active initiative, which is recorded as `active_initiative` under `[core]` in `_bmad/custom/config.user.toml`. Ask `bmad` to show, switch, create or clear it. Work that spans several initiatives can sit under an optional `program-<slug>/` folder, and a single epic can stand alone as `epic-<slug>/`.

The ticket tree is how Sofia, the Product Owner (`bmad-agent-po`), plans and tracks the work. Each ticket is the spec at its level: the initiative file `initiative-<slug>.md` holds the requirements, each with a stable id such as `CAP-1` or `REQ-01`, and lists in its frontmatter the sources they come from and the companion files, such as `DESIGN.md` or the architecture document, that builds read beside it. Each initiative or epic keeps a `tickets/` folder with a `tickets.toml`, called its breakdown, that lists its children in build order, and each epic has its own `epic-<slug>/` folder there. An epic's stories are entries in its breakdown, each with an `id`: `1.2` names entry 2 of epic 1. Epics start thin; right before an epic is built, Sofia refines it and writes its stories as `story-<slug>.md` files, a step called epic inception. Bugs and stories with no epic go in `backlog/` under the output folder. A ticket's status lives in the build's result file beside it, `story-<slug>-result.md`, or in a `*-plan.md` for older builds: a build moves it as far as `built`, and only you or an orchestrator mark it `done`. The ticket script is installed at `_bmad/method/scripts/tickets.py`.

A v6 project still has its files in the old planning and implementation folders, often with `epics.md` and `sprint-status.yaml`. Run `bmad migrate method` to move it onto this layout. `bmad` shows the plan and asks before changing anything.

---

## Fast: one build session

For a change that one session can understand, build, review and finish, such as a feature, a story or a bug fix. A typo or a formatting edit needs no skill.

| Step     | Command           | Description                                                                              |
| -------- | ----------------- | ---------------------------------------------------------------------------------------- |
| 1. Build | `/bmad-agent-dev` | Amelia settles the intent, implements, verifies, reviews, and commits locally. Never pushes. |

Amelia (`bmad-agent-dev`) takes free text, a ticket from the tree (`1.2`, its file or its title), a spec, a result file to resume, or review feedback to address. For new work with no ticket or spec she first drafts a short `spec-<slug>.md` with you. She runs the full relevant test suite, checks user-visible behavior in the running app where it runs locally, and records the evidence for each requirement in `<slug>-result.md`. Checks she could not run are marked `NOT VERIFIED`; in this fork, `bmad-real-test` then runs the integration, end-to-end, API and contract suites among them that can run locally.

Her built-in review runs at `medium` by default. Say `low` or `high` in the request to change the depth, or `none` to skip the review and keep the repository checks. She asks before working on `main` or `master`.

The same agent also handles narrower jobs: `DEBUG` for an unexplained bug, `REFACTOR`, `SIMPLIFY` to clean up a recent diff, and `TEST` to write end-to-end, API or browser tests.

**Unattended variant:** `/bmad-agent-dev auto <ticket>` builds with nobody present. It never asks a question; anything unclear stops it as `blocked`, with the reason written into the result file. It refuses to start on `main` or `master`, or when uncommitted changes touch the files it needs. Build interactively for risky or foundational tickets, or whenever a person should approve the spec.

## Medium: research, then build

For a feature that needs investigation but no planning documents.

| Step           | Required | Command             | Description                                                                                                     |
| -------------- | -------- | ------------------- | --------------------------------------------------------------------------------------------------------------- |
| 1. Research    | optional | `/bmad-deep-recon`  | Research for a decision: market, domain, technical, competitive, user-voice, academic, or this repository and its git history. |
| 2. Build       | yes      | `/bmad-agent-dev`   | Builds the change in one session.                                                                               |
| 3. Code review | optional | `/bmad-code-review` | Independent reviewers over the diff, with verified findings. Optional, because the build already reviews its own change. |

## Product Owner route: requirements and stories from Sofia, a build per story

For an app or feature with several connected stories that you can already explain, or have notes, a transcript or a brief for, and that needs no PRD, UX specification or shared architecture. Sofia writes the initiative's requirements from your input, plans the stories, and each story is built in its own session.

| Step                 | Required | Command                                                     | Description                                                                                       |
| -------------------- | -------- | ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| 1. Initiative        | yes      | `/bmad` ("create an initiative called <name>")              | Creates the initiative folder and makes it active.                                                |
| 2. Ground the idea   | optional | `/bmad-deep-recon`, `/bmad-agent-analyst` ("write a brief") | Ground a thin idea first; Sofia writes requirements from input and does not coach.                |
| 3. **Requirements**  | yes      | `/bmad-agent-po` ("write the initiative from these notes")  | Writes `initiative-<slug>.md`: requirements with stable ids, constraints, done-when checks and boundaries. Open points become `Open question:` lines. |
| 4. **Stories**       | yes      | `/bmad-agent-po` ("break this into stories")                | Plans the stories with you as entries in the breakdown, in build order.                           |
| 5. **Build** (each)  | yes      | `/bmad-agent-dev` or `/bmad-agent-dev auto`                 | "build story 1.2", or "auto 1.2" for an unattended run. One run per ticket.                       |
| 6. Mark done         | yes      | `/bmad-agent-po` ("mark story 1.2 done")                    | After you have looked at the work.                                                                |
| 7. Retrospective     | optional | `/bmad-retrospective` ("retro the <epic> epic")             | After the epic's last ticket.                                                                     |

**Cycle:** ask Sofia "what's ready?". She reports what is ready to refine, ready to start, in progress and blocked. When unsure what comes next, ask `/bmad What's next?`; it reads the files in the repository and recommends the next skill.

**Unattended runs:** `/bmad-agent-dev auto` builds only the ticket it is given. To build a whole epic, say `/bmad-agent-dev orchestrate <epic>`, with `auto` to run it unattended: Amelia hands each ready ticket to a fresh worker, reviews the combined result, and records progress in the epic's result file so an interrupted run can resume. You can also run your own loop, with a script or an AI coding session that starts one worker per ticket. After each run, read `status` in the result file or `tickets.py status`, not the chat output. Fix the cause of a blocked ticket, then set the status to resume from with `tickets.py mark <ref> <status>`.

## Full route: complete planning

For major features, new services and work with several epics, team handoffs, approvals, compliance or integrations. The specialist agents Mary, John, Sally and Winston write their documents through `bmad-facilitate`, which works through a document template with you section by section (`step-by-step` or `freeform`) or drafts it for you to correct (`fast`).

| Phase | Step                | Required  | Command                                                  | Description                                                                                  |
| ----- | ------------------- | --------- | -------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| plan  | Brainstorm          | optional  | `/bmad-brainstorming`                                    | Facilitated ideation with varied techniques.                                                 |
| plan  | Research            | optional  | `/bmad-deep-recon`                                       | Market, domain, technical or competitive research.                                           |
| plan  | Brief or PRFAQ      | optional  | `/bmad-agent-analyst` ("write a brief" or "a PRFAQ")     | Mary: a 1-2 page brief of a product you believe in, or a Working Backwards test of whether it holds up. |
| plan  | **PRD**             | yes       | `/bmad-agent-pm` ("write the PRD")                       | John: problem, non-goals, measurable goals with tiered targets, pass/fail invariants, and the list of epics. |
| plan  | UX                  | optional  | `/bmad-agent-ux-designer` ("design the UX system")       | Sally: `DESIGN.md` (how it looks) and `EXPERIENCE.md` (how it behaves). May come first.      |
| plan  | **Initiative and epics** | yes  | `/bmad-agent-po` ("write the initiative from the PRD and split it into epics") | Sofia lifts the PRD's requirements into the initiative file, adopts the UX files as companions, and writes thin epics in build order. |
| plan  | **Architecture**    | yes       | `/bmad-agent-architect` ("write the shared architecture") | Winston settles the contracts and formats more than one epic must follow. Sofia adopts it as a companion. |
| plan  | **Epic inception**  | yes       | `/bmad-agent-po` ("run epic inception on the first epic") | Sofia refines one epic just before it is built and writes its stories. She may send you to John, Sally or Winston for an epic-level PRD, UX or architecture when the stakes call for it. |
| ship  | **Build** (each)    | yes       | `/bmad-agent-dev`                                        | "build story 1.2": implement, verify, review, commit.                                        |
| ship  | QA tests            | optional  | `/bmad-agent-dev` ("write end-to-end tests for <feature>") | API, browser and end-to-end tests for what was built.                                        |
| ship  | Code review         | optional  | `/bmad-code-review`                                      | Independent reviewers over a diff, PR, branch or ticket.                                     |
| ship  | **Mark done**       | yes       | `/bmad-agent-po` ("mark story 1.2 done")                 | Only you or an orchestrator mark a ticket done.                                              |
| ship  | Retrospective       | optional  | `/bmad-retrospective` ("retro the <epic> epic")          | Proposes better checks and agent guidance from the work, and judges the finished epic against its done-when checks; writes `epic-<slug>-retrospective.md`. |
| ship  | Close the epic      | yes       | `/bmad-agent-po` ("validate and close the epic")         | Sofia checks the epic against its requirements before closing it.                            |
| ship  | Replan              | as needed | `/bmad-agent-po` ("this changed, what now")              | A significant change mid-flight: Sofia assesses the impact, updates, re-slices or drops tickets, and records the decision. |

**Story cycle:** "what's ready?" → build → (QA) → (code review) → mark done → next story. After an epic's last ticket, run the retrospective, close the epic, then run epic inception on the next one.

**Trackers:** by default the ticket files in the repository are the store. To use GitHub Issues, Jira, Linear, Notion, Trello or Shortcut instead, tell Sofia "set up the ticket store"; the choice goes in `_bmad/custom/ticketing-store-config.toml`. The markdown files stay the working copy, nothing syncs on its own, and "publish the tickets" sends them. On a tracker store `tickets.py next` and `mark` refuse, so move tickets through Sofia.

## Choosing between the Product Owner route and the full route

|                      | Product Owner route                              | Full route                                                         |
| -------------------- | ------------------------------------------------ | ------------------------------------------------------------------ |
| Team                 | One or two people                                | Several roles, handoffs, approvals                                 |
| Planning documents   | The initiative file, optionally a brief          | Brief or PRFAQ, PRD, UX, the initiative file, shared architecture  |
| Epics                | Usually one, planned from the initiative         | An initiative split into several thin epics, each refined just in time |
| Builds               | `bmad-agent-dev`, interactive or `auto`, per ticket | `bmad-agent-dev` per story                                      |
| First time with BMad | Start here                                       | Move here when the work needs it                                   |

Both routes end in the same ticket tree, so you can move between them. To add a PRD, UX or architecture later, give it to Sofia: it becomes a source or companion of the initiative, and she puts each disagreement with the requirements to you to fix or ignore.

---

## Fork changes

- **`bmad-real-test` (new skill).** After a change, it runs the project's test suites past unit tests: the integration, end-to-end, API and contract tiers that can run locally. When the change touches an HTTP API and the project has no API tests that can run, it starts the server locally and calls the changed endpoints as a smoke check. It stays on this machine and reports a tier that needs a remote environment or real credentials as blocked. It fixes failures the change caused, reports failures that already existed, writes the results under `## Real Test Result` in the build's result or plan file, and commits its fixes locally when the working tree was clean at the start. It never pushes. `bmad-agent-dev` calls it through its `on_complete` hook, only when her own verification left such a suite `NOT VERIFIED`. The deprecated `bmad-build` and `bmad-build-auto` call it after every completed build. If the skill is not installed, the builds skip it. You can also run it directly: "run real tests".
- **Platform overrides.** One file, `skills/core-tools/bmad/scripts/platform-overrides.md`, adapts the skills to the tools of Claude Code, Codex CLI, GitHub Copilot in VS Code and Copilot CLI. `bmad setup` installs it at `_bmad/scripts/platform-overrides.md`, and the skills read it when they start: through `activation_steps_prepend` in their `customize.toml` (`on_activation` for `bmad-walkthrough`), or one line in `SKILL.md` for `bmad`, `bmad-customize`, `bmad-shard-pro` and `bmad-real-test`. `bmad-eval` does not load it. Each section applies only when its tools exist: structured questions (`AskUserQuestion`, `request_user_input`, `askQuestions`, `ask_user`), plan tracking (`update_plan`, `todos`, `manage_todo_list`), and subagent delegation (`Agent`, `spawn_agent`, `runSubagent`, `task`). Where a workflow's own text forbids something, the workflow wins. Codex accepts `request_user_input` only in Plan mode, so in Default mode the skills ask in plain text.
- **Module records hidden from the model.** `bmod-core-tools`, `bmod-method` and `bmod-toolsmith` set `disable-model-invocation: true`. Claude Code then leaves their descriptions out of the skill list the model chooses from, so they do not compete with the skills it should pick.
- **Capabilities with a title in pre-release specs.** `bmad migrate method` folds a spec whose capability lines carry a title inside the bold span, such as `- **CAP-1 — Ball arc**`. Upstream refuses to fold such a spec.

---

## Skill reference

Every skill in this fork with a one-line description, grouped by module.

### Method: building and validating

| Command                       | Description                                                                                               |
| ----------------------------- | --------------------------------------------------------------------------------------------------------- |
| `/bmad-agent-dev`             | Amelia: builds, debugs, refactors, simplifies and tests, interactively or with `auto`; orchestrates whole epics. |
| `/bmad-real-test`             | Fork only. Runs the real test tiers against a change, fixes what the change broke, and reports what ran.  |
| `/bmad-code-review`           | Reviews a diff, PR, branch or ticket, or audits existing code, at `low`, `medium` or `high` depth.        |
| `/bmad-walkthrough`           | Guides a human review of a commit, PR, file or directory, one block at a time.                            |
| `/bmad-retrospective`         | Turns a finished session, story, branch, epic or project into better checks and agent guidance; gives an epic a verdict. |
| `/bmad-project-context`       | Sets up, adopts, refreshes or audits the agent-instructions block in `AGENTS.md`; records agent mistakes as pitfalls. |
| `/bmad-build`                 | Deprecated; use `/bmad-agent-dev`. Runs the older plan-based build when called by name.                   |
| `/bmad-build-auto`            | Deprecated; use `/bmad-agent-dev auto`. Runs the older unattended build when called by name.              |

### Method: agents

Each agent is a persona you talk to across turns. Mary, John, Sally and Winston write their documents through `bmad-facilitate`; ask an agent what it can write to see its full list.

| Command                   | Persona                                                                                                    |
| ------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `/bmad-agent-analyst`     | Mary, business analyst: research, brainstorming, brief, PRFAQ, opportunity, business case, BRD, narrative  |
| `/bmad-agent-pm`          | John, product manager: PRDs at program, initiative and epic level, SRS, launch, pitch, prototype plan      |
| `/bmad-agent-ux-designer` | Sally, UX designer: UX system, epic UX, quick UX, UX audit, brand identity, design direction, website design |
| `/bmad-agent-architect`   | Winston, system architect: shared and epic architecture, solution design, API design, migration plan, tech evaluation, security and production-readiness reviews, decision records |
| `/bmad-agent-po`          | Sofia, product owner: initiative requirements, epics and stories, epic inception, the board, replanning, the ticket store |
| `/bmad-agent-dev`         | Amelia, developer: builds, debugging, refactoring, tests; hands off code review, walkthroughs and retrospectives |

### Core tools

| Command                      | Description                                                                                                   |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `/bmad`                      | Answers BMad questions and recommends the next skill; runs setup, status, update and migrate; shows or changes the active initiative. |
| `/bmad-customize`            | Writes override files under `_bmad/custom/`: per-skill overrides, cross-skill rules, settings and document templates. |
| `/bmad-facilitate`           | The engine the specialist agents use to create, update or validate a document from a template. Invoked by name. |
| `/bmad-brainstorming`        | Facilitates a brainstorming session with varied creative techniques.                                          |
| `/bmad-party-mode`           | Runs a group discussion between installed agents or custom personas; helps author custom parties.            |
| `/bmad-advanced-elicitation` | Two personas challenge an answer or draft and offer a revision. Type `AE` after an answer to start it.        |
| `/bmad-review`               | Runs review lenses (adversarial, edge cases, verification gaps, structure, prose) over code or documents, when you ask for a review. |
| `/bmad-forge-idea`           | Tests a half-formed idea in a questioning conversation with personas; can write a short brief.                |
| `/bmad-deep-recon`           | Answers factual questions with cited evidence from the web, documents, data, this repository and its git history; can draft a research prompt for another tool. |
| `/bmad-distill`              | Condenses transcripts, threads, reports or a set of documents into cited notes, conclusions first.            |
| `/bmad-shard-pro`            | Makes a long document easy for agents to navigate: a contents list, or a split into verified shards.          |

### Toolsmith

| Command           | Description                                                                                                              |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `/bmad-toolsmith` | Smithy the Toolsmith builds, converts, reviews, packages, validates and migrates skills, agents and modules.              |
| `/bmad-eval`      | Runs a skill's evals: against the bare model, against another version, against a rubric, and for trigger accuracy.       |

### Founder and Creative

| Command                         | Description                                                                                                  |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `/bmad-founder-agent-advisor`   | Nadia, founder advisor: runway, pricing, unit economics, cap tables, pitch decks, investor updates and other business documents. |
| `/bmad-creative-agent-director` | Clio, creative director: talks, essays, scripts, stories, characters and worlds in your own voice.           |

Sofia replaces `bmad-spec`, `bmad-ticket`, `bmad-correct-course` and the v6 epics-and-stories and sprint-planning skills. Amelia's `TEST` action replaces `bmad-qa-generate-e2e-tests`, and `bmad-distill` replaces `bmad-ingest`. The specialist agents replace the standalone `bmad-prd`, `bmad-product-brief`, `bmad-prfaq`, `bmad-ux` and `bmad-architecture` skills. `bmad setup` offers to delete retired skills that are still installed.
