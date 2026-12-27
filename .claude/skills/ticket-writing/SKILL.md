---
name: ticket-writing
description: Apply when writing, rewriting, or reviewing issue-tracker tickets (Jira, Linear, ClickUp, GitHub Issues, Asana). Covers titles, sections per type (PBI / Bug / Spike / Discovery), acceptance-criteria formats, bug reproduction fields, INVEST, linking, and common anti-patterns. Tool-agnostic. Project conventions always override these defaults.
---

# Ticket Writing

Match the project's existing conventions. When uncertain, read 3–5 recent tickets to infer local style: title form, section names, typical length, and link usage. These defaults apply only when the project has no established convention.

## Workflow

**Pick the type.** It decides the sections of the body:

- **PBI** (Product Backlog Item): a shippable user-facing feature, improvement, or experiment.
- **Bug**: a defect in existing behavior.
- **Spike**: a timeboxed technical investigation. Its output is a decision, not shipped code.
- **Discovery**: a timeboxed product investigation, used when the question is about what to build and why, not how to build it. Its output is a decision, not shipped code.

**When a ticket comes from a meeting, thread, or report**, put the substance of why it exists (the decision, the report, the signal) in Problem, Summary, Goal, or Opportunity, and attach the origin (Slack thread, support ticket, meeting) through the tracker's native link or integration, not a body section. Trackers capture origin natively (Linear customer requests, GitHub backlinks, Jira issue links), and coding agents read only title, body, and comments, so a bare permalink they can't open carries no context.

**When the user can't supply a value the type demands** (e.g., a Spike with no timebox), the type is probably wrong. Propose a different type rather than fabricating a value.

**When rewriting an existing ticket**, preserve its tracker links and restructure the body into the sections of its type. If it describes two distinct changes, split them rather than letting them ride together.

**Before creating or saving**, check the ticket against the Never rules, the title test under Naming, and the section names of its type.

## Never rules

These are unconditional. They prevent ambiguity, lost provenance, and wasted triage regardless of project style.

- **Never ship a ticket whose title doesn't identify what will change.** Titles like "bug" or "update" force every reader to open the ticket to find out. Titles are scanned in lists and boards far more often than they're clicked.
- **Never omit Steps to reproduce on a Bug.** Without numbered, specific steps, the dev re-derives the repro path from scratch, which is the single biggest cause of "cannot reproduce" churn.
- **Never omit Expected and Actual results on a Bug.** "It's broken" is not a specification. Expected is the target to fix toward; Actual is what was observed.
- **Never write acceptance criteria using subjective terms** such as "fast", "intuitive", "user-friendly", or "good UX". They're untestable. Quantify ("search returns under 500 ms at p95") or describe observable behavior.
- **Never prescribe the solution inside the story body.** "As a user, I want a React dropdown with debounced autocomplete..." locks the team into an implementation. Describe what the user needs; leave how to the implementer.
- **Never mix multiple user roles in one story.** "As a user and admin, I want..." is two stories. Split them, because they have different permissions, flows, and tests.
- **Never leave placeholders in a published ticket**, such as `[TBD]`, `[TODO]`, or `[paste link]`, because they become permanent. Ask for the value before creating, or omit it and add a follow-up comment the same day.
- **Never title a ticket with a trailing period.** It wastes characters in scan-width views and doesn't match imperative-mood form.
- **Never block work on a dependency without linking the blocker.** If ticket A can't start until B ships, use a blocked-by link so the board and dependency tooling can surface it.
- **Never create a ticket without checking that a similar one isn't already open.** Duplicates fragment discussion, split assignment, and waste triage. Search the target tracker by title keywords and by likely tags first. Surface near-matches to the requester and let them decide: close as duplicate, link as relates-to or blocks, or proceed. Skip the search only when the user has already confirmed that the ticket is new.
- **Never include a section, field, or value the user didn't request or you haven't confirmed.** Required values for the type get asked, not guessed (a Bug's Severity and priority, a Spike's timebox). Optional sections stay omitted unless the user supplies the content (Open questions, Attachments, Links). Inventing values to match a template pollutes the ticket with content the user must re-check, and erodes trust that the body reflects their intent.

## Naming

Imperative mood, sentence case. Test the title by completing: **"If applied, this ticket will ___."** If the result reads grammatically, the mood is right.

```
Good: Hide regular photo upsell buttons until first view completes
Good: Fix off-by-one error in pagination count
Good: Investigate three PDF libraries for performance and licensing
Good: Add CSV export to account transactions page

Bad:  Photo upsell bug                 (vague; no verb; no target)
Bad:  Fixed the thing                  (past tense; no specific target)
Bad:  Update files                     (vague verb; no target)
Bad:  Fix: dashboard crash.            (trailing period; redundant prefix)
Bad:  As a user I want to export...    (user-story format belongs in the body, not the title)
```

Aim for under ~70 characters when possible, the width where titles stay scannable in list and board views. Longer titles are fine when the extra words add clarity. Don't pad to hit the range, and don't truncate a clear title to squeeze under it.

## Body formatting

- **Headers**: one level of boldness, either Markdown bold (`**Header**`) or H2 (`## Header`), whichever the tool renders. No H1 inside the body. Pick one style per ticket and keep it uniform.
- **Header punctuation**: end the header with `:` when it introduces a list, a single-value line below, or a definition (`Steps to reproduce:`, `Severity:`, `Acceptance criteria:`). Omit the colon when the header opens a prose paragraph (`Summary`, `Problem`, `Proposed change`).
- **Single-value sections**: for one-line values like `Severity`, put the header on its own line and the value on the next line. Don't inline the value next to the header.
- **Native fields stay out of the body.** A time estimate or timebox (in the estimate or due-date field), due date or deadline, story points or complexity, and priority go in the tracker's native fields. Duplicating them in the body lets the two copies drift out of sync. Severity stays in the body because most trackers (ClickUp, Linear) have no native severity field.
- **No horizontal rules** (`---`). Sections separate themselves through bold headers.
- **No em dashes**, neither between a label or value and its explanation nor inside a sentence. Use a period, comma, or colon instead (`Major. No workaround.`).
- **No blank line between a header and its first line of content.** Each section opens immediately.
- **Numbered and bulleted lists**: no blank lines between items. Each item ends with a period.
- **Inline code with backticks**: wrap technical identifiers in backticks, such as field names (`due_date`, `postId`), enum values (`high`, `urgent`), env var names (`OPENROUTER_API_KEY`), file paths (`src/api/auth.ts`), and id expressions (`postId = 69c2c683039c4ad6d45387bcb7ede`). Keep plain URLs and product-path references (`Settings → Account → Transactions`) unformatted.
- **Capitalize proper nouns**: environment names (`Prod`, `Stage`, `Dev`), browser names (`Chrome`, `Firefox`, `Safari`), OS names (`Windows`, `macOS`), service and team names (`Platform`, `AI backend`, `Ops`), vendor names (`AWS`, `Slack`), and standard acronyms (`API`, `URL`, `HTTP`).
- **Length**: as short as the problem allows. A long body usually means the ticket should split or link a doc.
- **Code, logs, error messages**: fenced code blocks for verbatim multi-line content; inline backticks for short identifiers. Don't paraphrase error messages; quote them exactly.

## PBI (Product Backlog Item)

Before writing, check it against INVEST:

- **Independent**: the ticket can ship without waiting on unrelated tickets.
- **Negotiable**: the body captures the essence, not a locked contract.
- **Valuable**: value is to the user or customer. "So the team can build X faster" is not customer value.
- **Estimable**: enough is understood for a team member to size it within an order of magnitude.
- **Small**: fits within a sprint. If it doesn't, split it.
- **Testable**: behavior can be observed and verified.

Sections:

**Problem**
One paragraph. Who feels the pain, what they're trying to do, what happens today. Ground it in evidence (interview, support ticket, metric), not opinion.

**Proposed change**
What will be different after this ships. Keep it behavioral: what the user will see or do. Avoid implementation nouns (framework names, design patterns) unless the constraint is the point. When a concrete adjacent risk exists, add at most one inline constraint sentence ("Do not change search ranking or pagination."), not a separate section. Lists of non-goals belong in PRDs and pitches, not tickets.

**Acceptance criteria**
Observable, independently testable. Write as many as are useful and no more (Mike Cohn's heuristic). A long list is a signal to consider splitting, not a rule. Leave out what the team's Definition of Done covers (tests passing, code reviewed): that checklist applies to every ticket at completion, and acceptance criteria belong to one ticket.

**Links** (optional)
Parent epic, blocked-by, relates-to, each as a specific link type. See Linking.

### Acceptance criteria: bullets or Given-When-Then

Default to plain bullets (the PBI example in `references/rewrite-examples.md` shows them). Switch to Given-When-Then only in these cases, because elsewhere it adds overhead without clarifying anything:

- The flow has multiple preconditions or integration points that affect the outcome
- Multiple roles interact in the same scenario
- The criteria will feed an automated test suite directly

Given-When-Then for the same CSV export, where the flow branches on row count:

```
- Given a signed-in user on the Transactions page with a date range selected
  When the user clicks Download CSV and the range contains fewer than 10,000 rows
  Then a CSV downloads within 2 seconds with columns: date, amount, merchant, category, status.
- Given a signed-in user with a date range selected
  When the range contains more than 10,000 rows
  Then the user is prompted to narrow the range before download proceeds.
```

Keep Given-When-Then scenarios independent, with no shared state between them. If two scenarios share setup, extract it into a Background block or fold them into one scenario.

## Bug

Sections:

**Summary**
One line: what's wrong, where, for whom. "Login fails on Chrome 125 / Windows 11 with valid credentials on Stage."

**Steps to reproduce**
Numbered, specific, complete. A dev with no prior context should follow them verbatim and reproduce.

```
1. Open https://app.example.com/login in Chrome 125 on Windows 11.
2. Enter a valid email and password.
3. Click Sign in.
```

**Actual result**
What happens. Specific and observable: "Page reloads with the form cleared. No error banner appears. Console: `POST https://app.example.com/api/auth 401 (Unauthorized)`, with an empty response body."

**Expected result**
What should happen: "Dashboard loads at /home with the user's display name in the header."

**Environment**
Enough detail to reproduce:

- OS and version (Windows 11 23H2, macOS 14.4)
- Browser or app and version (Chrome 125.0.6422.76, iOS app 2.18.0)
- Environment (Prod / Stage / Dev / local)
- Account tier or role if relevant
- Feature flags or toggles if relevant

**Severity**
Technical impact of the defect: Blocker (system unusable, no workaround) / Critical (core flow fails, no acceptable workaround) / Major (significant flow fails, workaround exists) / Minor (annoying, non-blocking) / Trivial (cosmetic, no functional impact).

Priority is business urgency to fix: Urgent (before other work) / High (current sprint) / Medium (next sprint or two) / Low (when convenient).

Severity and priority are independent. A homepage typo during a product launch is Trivial severity + Urgent priority. A crash in a dev-only admin tool is Blocker severity + Low priority.

**Attachments** (when relevant)
Screenshot, screen recording, log excerpt, HAR file. Redact PII before attaching.

**Links** (optional)
Related tickets, the regression-introducing PR, the parent epic.

## Spike (technical)

Two rules keep spikes useful: **one specific question** and **a strict timebox**. When the timebox runs out, report findings and decide whether to re-spike. Don't extend silently.

Sections:

**Goal**
One concrete question: "Can we replace library X with library Y without losing feature Z?", not "Research library Y."

**Method**
How the investigation will run: prototype, benchmark, read source, interview SMEs, review docs. Concrete enough that a reader knows what the work will look like.

**Expected output**
What the spike will produce: a recommendation doc, a small proof-of-concept, a design sketch.

**Open questions** (optional)
Things known to be unknown going in. Helps scope the investigation.

## Discovery (product)

The product-research variant of a spike, with the same strict timebox.

Sections:

**Opportunity**
What the team has noticed: a user pattern, a competitor signal, a support trend. Ground it in evidence.

**Hypothesis**
A falsifiable claim: "If we do X, then Y will change by Z." Not "we think users want this."

**Open questions**
Explicit unknowns that block a go/no-go decision. Numbered for reference.

**Expected output**
The decision artifact the discovery will produce: a go/no-go recommendation, a research summary. Not a spec.

## Linking

Pick the most specific link type. Links are labels, not enforced logic: teams must pre-agree on semantics, because the same word can mean different things across boards.

- **Blocks / Is Blocked By**: hard dependency. One must ship before the other can start or finish.
- **Duplicates / Is Duplicated By**: same work already captured elsewhere. Close the duplicate; keep the canonical.
- **Clones / Is Cloned By**: intentional split into parallel copies that will diverge (e.g., the same feature across two platforms).
- **Relates To**: general association without a specific dependency. Use as a last resort when nothing more specific fits.
- **Parent / Sub-task**: hierarchy, not a link type. Epic → Story → Sub-task. Sub-tasks don't need explicit blocked-by links to their parent, because the hierarchy implies it.

## Definition of Ready (optional)

The Definition of Ready (DoR) is a lightweight, team-owned checklist saying a ticket can be picked up. Use it as a conversation starter during refinement, not as a gate to block tickets from entering a sprint. A rigid DoR becomes a weapon against collaboration; teams have abandoned it for that reason.

Minimum DoR worth enforcing:

- Title passes the "If applied…" test
- Problem and proposed change are clear
- INVEST sanity check passed (for PBIs) or Steps / Expected / Actual / Environment present (for Bugs)
- At least one acceptance criterion (PBI) or one expected behavior (Bug)

Skip formal DoR if refinement conversations already cover these items. The checklist is a backstop, not a ritual.

## Anti-patterns

Beyond the Never rules and the sections above:

- **Technical stories posing as user stories.** "As an API, I want to expose an endpoint..." Systems aren't users. Drop the user-story framing and describe the technical change directly.
- **Stories slicing by technology layer.** "Backend for feature X" plus "Frontend for feature X". Neither is shippable alone. Slice vertically by user-visible value.
- **Product manager as proxy user.** Describe the real end user, not the PM's guess of what the user wants.
- **Scope creep in comments.** New requirements added after creation without updating the body. Either update the ticket and note the change, or create a follow-up.

## Rewrite examples

One full example inline; `references/rewrite-examples.md` has the PBI and Spike before/after pairs.

### Bug, before

Title: **Login bug**

Body:

> Login doesn't work. Please fix ASAP.

### Bug, after

Title: **Fix silent login failure on Chrome 125 / Windows 11**

Body:

**Summary**
Users on Chrome 125 / Windows 11 see no error when login credentials are rejected. The page reloads with the form cleared.

**Steps to reproduce:**
1. Open https://app.example.com/login in Chrome 125 on Windows 11.
2. Enter a valid email and an incorrect password.
3. Click Sign in.

**Actual result**
Page reloads. Form fields cleared. No error banner. Console: `POST https://app.example.com/api/auth 401 (Unauthorized)`, with an empty response body.

**Expected result**
An error banner appears above the form: "Invalid email or password." Form fields remain populated so the user can correct them.

**Environment**
Chrome 125.0.6422.76, Windows 11 23H2, Stage, web client v2.18.0. Reproduced on two accounts.

**Severity:**
Major. Failed logins give no feedback on the affected platform; the workaround is retrying credentials or the password-reset flow.

**Attachments**
`login-failure.mp4`, a screen recording of the failure.
