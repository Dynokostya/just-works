# NOTES.md

Read this when you create NOTES.md or need to check its layout. NOTES.md lives in the working folder. Its frontmatter is the state that a resumed session reads; its body holds the brief, the facts and their evidence, and everything that goes to the user rather than into the document.

## Template

```markdown
---
skill: business-documentation
topic: "<topic>"
stage: start
default_mode: step-by-step
current_section: 0
waiting_for: "<what the last stop asked the user, in one line>"
sections: []
---

# Working notes: <topic>

The document does not publish these notes.

## Brief

- Readers and what they do with the document:
- Screens and features covered:
- Example record:
- Customer data: <allowed, document marked Internal | hidden>
- Environment and login:
- App profile: <project>/docs/walkthroughs/profiles/<app>.cjs
- Output: <working folder>/out/

## Facts

| F | Fact | Evidence | Section |
|---|---|---|---|

## Unverified

## Decisions

## Questions

## Capture side effects

## Product issues seen

## Feedback rounds
```

Once the outline is approved, each section gets an entry under `sections`, in document order:

```yaml
sections:
  - n: 1
    title: "Where the data comes from"
    mode: auto
    status: todo
```

## Frontmatter fields

- `skill`: always `business-documentation`; a resumed session finds the file by it.
- `topic`: the topic as the user gave it.
- `stage`: `start`, `sections`, `finish` or `done`.
- `default_mode`: `auto`, `step-by-step` or `author-led`; the mode for sections added later and for "switch the rest".
- `current_section`: the number of the section in progress, or 0 when none is.
- `waiting_for`: one line saying what the last stop asked the user, or empty while you work without a stop.
- `sections`: for each section, its number `n`, `title`, `mode` and `status`. A section that continues the same screen on a second page is its own entry with its own number; `doc.json` gives both the same `id`.

Section status, in order: `todo` nothing yet; `discussed` the user approved the substance (author-led only); `drafted` the screenshots are captured and annotated and the section is in `doc.json`; `done` the user approved it. An auto section stays at `drafted` until the user approves the whole document at the finish.

## Body sections

- **Brief**: the answers to the start questions.
- **Facts**: `F-<n>` rows, one per fact the document will state, with its evidence (a file and line, a query and its result, a screenshot name, or "user, inputs/section-<n>.md") and the section that uses it.
- **Unverified**: claims you found no evidence for. They stay out of the document; the finish stage lists them for the user.
- **Decisions**: `- D-<n> (<date>): <decision>.` Settled points, such as an approved mode change or a user's choice between two figures. Later work respects them.
- **Questions**: `- Q-<n> (<section n, or the stage>): <question> → <answer, or "open">`.
- **Capture side effects**: anything opening a screen changed in the app's data, with the record it changed.
- **Product issues seen**: bugs or odd behaviour you noticed while capturing; they go to the user, not into the document.
- **Feedback rounds**: `- R-<n> (<date>): <n> changes proposed, <n> accepted.`
