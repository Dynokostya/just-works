---
name: business-documentation
description: Builds a Word walkthrough of a web app for business readers, with one annotated screenshot per screen, a numbered "On the screen" list and short factual points, delivered as .docx and PDF. Each section is written in one of three modes, from fully automatic to user-led. Use when the user starts it explicitly with a topic, to document a feature, a release or a set of screens for stakeholders, sales, management or other business users, or to turn a demo into a document with screenshots. Not for developer documentation, API references, step-by-step tutorials or text-only release notes.
disable-model-invocation: true
compatibility: Runs in Claude Code or OpenAI Codex, on macOS or Linux, against a web app it can open in a browser. Needs Node.js 20 or later, uv and LibreOffice, and network access once to install Playwright, Chromium and docx-js.
---

# Business documentation

This skill produces a document that business readers use instead of a live demo: they read it, or someone shows it in a meeting, without the product open. Each section is one screen of the app: a cropped screenshot with numbered markers, a numbered list that says what each marker shows, and a few points that state how the screen works as plain facts. The text stands alone: every value, rule and meaning the reader needs is in the text, and the screenshot shows where it lives.

The user approves a brief and an outline first. Each section is then written in one of three modes:

- **auto**: you capture, annotate and write the section from the approved outline and the facts, without stopping. The user sees it in the final review.
- **step-by-step**: you capture, annotate and draft the section, and the user approves it or asks for changes.
- **author-led**: the user says what the section should show and state; you check it against the code, write it without adding claims of your own, and the user approves.

`<skill>` is the folder that holds this file. Setup, once per machine: install Playwright and docx-js into `~/.cache/business-documentation`, where the scripts look for them, so that they survive updates of the skill folder; then the browser that takes the screenshots; then LibreOffice, which writes the PDF and the page images; and `uv` for the Python scripts.

```bash
mkdir -p ~/.cache/business-documentation
cp <skill>/scripts/package.json <skill>/scripts/package-lock.json ~/.cache/business-documentation/
npm ci --prefix ~/.cache/business-documentation
npx --prefix ~/.cache/business-documentation playwright install chromium
brew install --cask libreoffice   # macOS; on Linux: sudo apt install libreoffice
```

After the skill's `package.json` changes, run the `cp` and `npm ci` lines again.

## Start or resume

NOTES.md in the working folder holds the state of the work in its frontmatter, and it is the only record of where the work stands. Files in `shots/` or `doc.json` can be ahead of what the user approved, so do not infer progress from them.

1. Look for a NOTES.md whose frontmatter has `skill: business-documentation`: under `docs/walkthroughs/`, in the current folder and its parents, and in any folder the user names.
2. If none is found, or the user's message names a topic none of them covers, read stages/start.md and begin. If several are found and the message does not say which, ask.
3. Otherwise report the state in one line: the topic, the stage, what the last stop asked (`waiting_for`), and in `stage: sections` also section n of N with its title and mode. Then wait for the user to confirm. When the user's message already says to continue, or answers `waiting_for`, report the line and go on in the same turn.
4. Go on with the file that "What to read when" names for the stage, at the step that `waiting_for` names.

## Rules at every stop

- **Stops.** Stop at every stop the current file names. At a stop, first write the state to NOTES.md (`stage`, `current_section`, the section's `status`, `waiting_for`) and log each numbered question as a Q-n line; then ask, and end the turn with the menu below. Writing first lets a lost session resume at this stop, and ending the turn keeps the work from running ahead of an answer it depends on. Record each answer on its Q-n line when it comes.
- **Approval.** A reply approves only what was shown at that stop. When the user comments instead of approving, revise and stop again.
- **Evidence.** Every point in the document traces to an F-n row in NOTES.md (a file and line, a query result or a screenshot), a D-n line, or the user's own words. A claim with none stays out of the document and goes under Unverified, because the document is shown to its readers as it is and carries no draft marks.
- **Author-led sections.** Add no claims of your own: what you cannot take from the user's words, a decision or an F-n row becomes a numbered question.
- **Questions.** Number them, because each is logged as a Q-n line. Ask only what changes the outline or a point and cannot be looked up. Give a question with options a recommended answer; ask about facts only the user knows as open questions, because a suggested answer would put your guess in their mouth.
  - **With a structured question tool** (AskUserQuestion in Claude Code): ask every question that has options through it, at most 4 per stop, with 2 to 4 options each, the recommended option first and labelled "(Recommended)". Write the context and the full content behind each option in chat before the call, and put open questions as plain text in the same message. If more than 4 option questions are pending, ask the 4 that block the next step and keep the rest for the next stop.
  - **Without one** (Codex): ask about five at a time in plain numbered text, so that "yes" accepts a recommended answer. The user may answer in shorthand, such as "1 yes, 2 b".
- **Writing.** Everything you write in the document follows references/writing.md.
- **Order.** Work on sections in order, in this conversation, because later sections build on earlier decisions. Use subagents only for wide searches of the code and data.

## Ending a stop

End every stop with a one-line menu saying what comes next and how to go on. For example: "Reply with comments, or approve. Next: section 3, 'How ARR is calculated', author-led. To switch mode, say 'switch section 3 to auto' or 'switch the rest to step-by-step'." When a stop uses the question tool, put the menu line in the chat text before the call. When you run in Codex, add "In Codex, start your reply with $business-documentation.", because Codex drops a skill between turns unless the message names it again.

## What to read when

Read a file when its stage is reached, not before.

| When | Read |
|---|---|
| No NOTES.md yet, or `stage: start` | stages/start.md, and references/writing.md before the outline |
| `stage: sections` | the mode file of the current section: modes/auto.md, modes/step-by-step.md or modes/author-led.md |
| Before the first capture | references/screenshots.md and the app's profile, `docs/walkthroughs/profiles/<app>.md` in the project |
| Before writing a section | references/content-spec.md and references/writing.md |
| `stage: finish`, or feedback after `stage: done` | stages/finish.md and references/word.md |
| Creating NOTES.md or checking its layout | references/notes-template.md |
| Someone asks why a rule exists | references/sources.md |

## Working through the sections

In `stage: sections`, the current section is always the lowest-numbered section that is not finished. A section is finished at `status: done`, or at `drafted` for an auto section. Set `current_section` to it and read its mode file. When no unfinished section is left, set `stage: finish` and read stages/finish.md.

Adding, removing, splitting or moving a section after the outline is approved is a stop, because the outline shapes every section. Section numbers never change: a section added later gets the next unused number, and its place in the `sections` list sets its place in the document.

`default_mode` is the mode for sections added later and for "switch the rest". When the user switches a section's mode, change its `mode` in NOTES.md and its status: to auto or step-by-step, a `discussed` section goes back to `todo` and keeps its inputs file as a source; to author-led, a `drafted` section stays `drafted` and the user's comments start at step 3 of modes/author-led.md. Then continue with the new mode file from the first step the section has not done.

## Working files

The working folder holds one document and everything used to build it. Its default is `docs/walkthroughs/<slug>/` in the project. Paths in NOTES.md and in these files are relative to it.

```
NOTES.md                  state (frontmatter), brief, facts, decisions, questions
inputs/start.md           context the user pasted at the start, verbatim
inputs/section-<n>.md     the user's words for an author-led section, verbatim, in dated entries
feedback/<yyyy-mm-dd>.md  feedback after the hand-over, verbatim
doc.json                  every word of the document (references/content-spec.md)
capture.cjs               the document's capture script (references/screenshots.md)
state.json                the saved login session for capture; delete it when the work is done
shots/                    clean screenshots and their .marks.json
annotated/                screenshots with markers drawn
out/                      the .docx, the PDF and pages/p01.png ...
```

## Scripts

Run them from the working folder.

| Command | Does |
|---|---|
| `node capture.cjs` | Your capture script; it uses the library `<skill>/scripts/capture.js` and the app's profile `docs/walkthroughs/profiles/<app>.cjs`. |
| `uv run <skill>/scripts/annotate.py shots annotated` | Draws markers and highlight boxes onto copies of the screenshots. |
| `node <skill>/scripts/build_docx.js doc.json` | Writes `out/<slug>.docx`, where `<slug>` is the title in lower case with hyphens. |
| `uv run <skill>/scripts/render_check.py out/<slug>.docx` | Checks the Word structure, writes the PDF and renders every page to `out/pages/`. |
