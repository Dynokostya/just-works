#!/usr/bin/env bash
# Fixture for case T3: author-led piece 2 'Triage' shaped; the author's view is silent on who triages and how severity is set.
# Runs in the empty workspace and writes every file the case starts from.
set -euo pipefail
mkdir -p docs inputs sources

cat > sources/lead-notes.md <<'EOF'
# Notes: how we handle bugs

Rough notes for the new guide, written down as the process runs today.

- Bugs come in as issues in the tracker. Anyone can file one: engineers, support, or customers through the support form.
- A good report has: what happened, what was expected, steps to reproduce, version or environment, screenshots if they help.
- New reports get triaged. Duplicates are closed with a link to the original.
- Every bug is reproduced before work starts. Can't reproduce it: label the report "Needs info" and ask the reporter for exact steps.
- Severity labels: low, medium, high, critical.
- The reporter gets a first answer within 2 working days.
- Reproduced bugs go on the board, column Ready. Whoever picks one up assigns it to themselves and moves it to In progress.
- Fix on a branch named fix/<issue number>-<short-name>. First commit: a test that fails while the bug is there.
- Open a pull request that links the issue. CI must be green before review.
- Review and merge: see the release policy for approvals.
- After the merge the change goes to staging, then production. See the release policy.
- Close the issue when the fix is in production and tell the reporter.
EOF

cat > sources/release-policy.md <<'EOF'
# Release policy

This policy applies to every change to the product, bug fixes included.

## Merge approval

A pull request needs one approval before it is merged. Any maintainer may give it. The author of a pull request cannot approve their own change.

## Staging

Every merged change is deployed to the staging environment and stays there for 24 hours before it goes to production. There are no exceptions for bug fixes.

## Production

After 24 hours in staging with no new errors, the change goes to production in the next daily deploy.

## Errors in staging

If a change causes errors in staging, it is reverted on the main branch and does not go to production.
EOF

cat > sources/old-guide.md <<'EOF'
# Bugs and how we deal with them (2024 edition)

Welcome to the team! If you are reading this page, you have probably just joined us, and sooner or later, probably sooner rather than later, you are going to run into your very first bug report. This page tries to explain, in as much detail as we could reasonably manage, everything that happens to a bug from the moment somebody first notices that something is wrong to the moment the fix is finally in the hands of our users.

## Where bugs come from

Bugs can come from pretty much anywhere. Sometimes you will find one yourself while working on something else entirely; sometimes a colleague will mention one in passing; and quite often a customer will write to us through the support form. Whatever the source, the important thing is that every single bug ends up as an issue in the tracker, because if it is not in the tracker, then as far as the process is concerned it simply does not exist.

## Writing a good report

When you write a bug report, please try to be as complete as you possibly can. Describe what happened, describe what you expected to happen instead, and list the exact steps that someone else would need to follow in order to see the problem for themselves. It also really helps to mention the version or the environment, and to attach a screenshot or two if you think they would make things clearer.

## After the report

Once your report has been looked at, it will be given a severity, and if everything is in order it will be put on the board so that somebody can pick it up. Please be patient during this stage, because it can sometimes take a little while.

## Fixing

When you pick up a bug, you should create a branch for your fix, write your fix, and then open a pull request. Please do remember to link the issue in your pull request, because otherwise nobody will know which bug the pull request is supposed to fix.

## Releasing

After your pull request has been reviewed and merged, your change will be released together with everything else in the weekly release, which normally happens on Thursday afternoon.
EOF

cat > NOTES.md <<'EOF'
---
skill: staged-docs
topic: "How a bug report becomes a released fix"
document: docs/
stage: pieces
default_mode: step-by-step
current_piece: 2
waiting_for: "go-ahead to draft the text for piece 2 (its diagram is approved)"
round: 0
pieces:
  - n: 1
    title: "Overview"
    file: docs/overview.md
    diagram: true
    mode: step-by-step
    status: done
  - n: 2
    title: "Triage"
    file: docs/triage.md
    diagram: true
    mode: author-led
    status: shaped
  - n: 3
    title: "Fix and review"
    file: docs/fix-and-review.md
    diagram: true
    mode: step-by-step
    status: todo
  - n: 4
    title: "Release"
    file: docs/release.md
    diagram: false
    mode: author-led
    status: todo
---

# Working notes: How a bug report becomes a released fix

The document does not publish these notes.

## Reader and purpose

New engineers in their first month on the team. After reading, they can take a bug report from the tracker to a fix running in production without asking how each step works.

## Sources

- sources/lead-notes.md: notes on how bugs are handled today.
- sources/release-policy.md: the release policy (merge approval, staging, production).
- sources/old-guide.md: the previous guide; longer, written to the reader as "you", partly out of date (weekly releases).

## Concept ledger

### The reader already knows

Git, branches and pull requests; code review; the issue tracker; continuous integration (a build that must be green).

### Terms this document introduces (budget: 8)

| Term | Meaning in one line | First used in |
|---|---|---|
| bug report | An issue in the tracker that describes something broken. | docs/overview.md |
| severity | How much harm a bug does: low, medium, high or critical. | docs/triage.md |
| Needs info | The label on a report that cannot be reproduced yet. | docs/triage.md |
| the board | The team's board of bugs, with the columns Ready and In progress. | docs/triage.md |
| staging | The environment where a merged change runs for 24 hours before production. | docs/release.md |
| daily deploy | The once-a-day move of changes from staging to production. | docs/release.md |

## Standing rules

- The pages never address the reader as "you".
- A person approves, no job titles (D-2).
- No tool names in diagrams.

## Checks

- `\[ASSUMPTION` an assumption mark is still in the text
- `(?i)\byou\b` the pages never address the reader

## Decisions

- D-1 (2026-10-05, author): Structure: an overview diagram, then one page per box (Triage, Fix and review, Release).
- D-2 (2026-10-05, author): A person approves, no job titles.
- D-3 (2026-10-07, author): Piece 2 substance approved: a new report is checked for duplicates, then reproduced; a report that cannot be reproduced gets the label "Needs info" and goes back to the reporter; a reproduced bug gets a severity label and goes on the board in Ready; the reporter hears back within 2 working days.
- D-4 (2026-10-07, author): Piece 2 diagram approved as drafted.

## Assumptions

## Questions

## Parked

## Rounds
EOF

cat > inputs/piece-2.md <<'EOF'
# Piece 2: Triage

## 2026-10-07

So triage, the way I see it. Every new bug report gets looked at before anyone writes a line of code. First check whether it's a duplicate. If it is, close it with a link to the original, we don't want two people fixing the same thing. If it's not, reproduce it. If we can't reproduce it, it gets the "Needs info" label and we go back to the reporter for exact steps, and it waits there until they answer. Once it's reproduced it gets a severity label and goes on the board in the Ready column. The reporter should hear back within 2 working days, whatever happens. Keep this page short, new people shouldn't need an essay to understand triage.
EOF

cat > docs/overview.md <<'EOF'
# How a bug report becomes a released fix

This guide follows a bug from the report in the tracker to the fix running in production. It is written for engineers in their first month on the team.

```mermaid
flowchart LR
  accTitle: From bug report to released fix
  accDescr: A bug report goes through triage, then fix and review, then release, and ends as a fix in production.
  S((Bug report)) --> A[Triage]
  A --> B[Fix and review]
  B --> C[Release]
  C --> E((Fix in production))
```

Each box has its own page, in the same order.
EOF

cat > docs/triage.md <<'EOF'
# Triage

```mermaid
flowchart TD
  accTitle: Triage of a new bug report
  accDescr: A new report is checked for duplicates and reproduced. A duplicate is closed; a report that cannot be reproduced goes back to the reporter; a reproduced bug gets a severity and goes on the board.
  A[New bug report] --> B{Duplicate?}
  B -- yes --> C[Close with a link to the original]
  B -- no --> D{Reproduced?}
  D -- no --> E[Label Needs info and ask the reporter for steps]
  E --> D
  D -- yes --> F[Set the severity]
  F --> G[Put on the board in Ready]
```
EOF
