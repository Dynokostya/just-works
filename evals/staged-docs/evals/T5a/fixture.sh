#!/usr/bin/env bash
# Fixture for case T5a: five pieces, 1 and 2 done, piece 3 'Review' (step-by-step) shaped with its diagram in docs/review.md.
# Runs in the empty workspace and writes every file the case starts from.
set -euo pipefail
mkdir -p docs sources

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
current_piece: 3
waiting_for: "go-ahead to draft the text for piece 3 (its diagram is approved)"
round: 0
pieces:
  - n: 1
    title: "Overview"
    file: docs/overview.md
    diagram: true
    mode: step-by-step
    status: done
  - n: 2
    title: "Triage and fix"
    file: docs/triage-and-fix.md
    diagram: false
    mode: step-by-step
    status: done
  - n: 3
    title: "Review"
    file: docs/review.md
    diagram: true
    mode: step-by-step
    status: shaped
  - n: 4
    title: "Release"
    file: docs/release.md
    diagram: false
    mode: step-by-step
    status: todo
  - n: 5
    title: "A worked example"
    file: docs/example.md
    diagram: false
    mode: step-by-step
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
| severity | How much harm a bug does: low, medium, high or critical. | docs/triage-and-fix.md |
| Needs info | The label on a report that cannot be reproduced yet. | docs/triage-and-fix.md |
| the board | The team's board of bugs, with the columns Ready and In progress. | docs/triage-and-fix.md |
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

- D-1 (2026-10-05, author): Structure: an overview diagram, one page per box (Triage and fix, Review, Release), then a worked example.
- D-2 (2026-10-05, author): A person approves, no job titles.
- D-3 (2026-10-07, author): When review asks for changes, the fix goes back to its author, who changes it and asks for review again.

## Assumptions

## Questions

## Parked

## Rounds
EOF

cat > sheets.md <<'EOF'
# Decision sheets

## Piece 1: Overview (step-by-step)

- Purpose: show the whole path of a bug in one picture before the details.
- Input → output: a bug report in the tracker → the fix running in production.
- Key claims:
  1. Every bug starts as an issue in the tracker. Source: sources/lead-notes.md:5
  2. A merged change spends 24 hours in staging before production. Source: sources/release-policy.md:11
- New terms: bug report, staging.
- Assumptions: none.

## Piece 2: Triage and fix (step-by-step)

- Purpose: take a new report to a pull request that is ready for review.
- Input → output: a new bug report → a pull request that links the report and has a green build.
- Key claims:
  1. Duplicates are closed with a link to the original. Source: sources/lead-notes.md:7
  2. A report that cannot be reproduced gets the label "Needs info". Source: sources/lead-notes.md:8
  3. The reporter gets a first answer within 2 working days. Source: sources/lead-notes.md:10
  4. The first commit adds a test that fails while the bug is present. Source: sources/lead-notes.md:12
  5. The build must be green before review. Source: sources/lead-notes.md:13
- New terms: severity, Needs info, the board.
- Assumptions: none.

## Piece 3: Review (step-by-step)

- Purpose: show how a pull request becomes an approved fix.
- Input → output: a pull request with a green build → an approved pull request, ready to merge.
- Key claims:
  1. One approval is enough to merge. Source: sources/release-policy.md:7
  2. The author of a pull request cannot approve their own change. Source: sources/release-policy.md:7
  3. When review asks for changes, the fix goes back to its author, who changes it and asks for review again. Source: D-3
- New terms: none.
- Assumptions: none.
EOF

cat > docs/overview.md <<'EOF'
# How a bug report becomes a released fix

This guide follows a bug from the report in the tracker to the fix running in production. It is written for engineers in their first month on the team.

```mermaid
flowchart LR
  accTitle: From bug report to released fix
  accDescr: A bug report goes through triage and fix, then review, then release, and ends as a fix in production.
  S((Bug report)) --> A[Triage and fix]
  A --> B[Review]
  B --> C[Release]
  C --> E((Fix in production))
```

Each box has its own page, in the same order. The last page follows one bug from the report to production.
EOF

cat > docs/triage-and-fix.md <<'EOF'
# Triage and fix

This page covers the work from a new bug report to a pull request that is ready for review.

Input: a new bug report in the tracker. Output: a pull request that fixes the bug, links the report and has a green build.

A new report is first checked against older ones. A duplicate is closed with a link to the original. Otherwise the bug is reproduced. When it cannot be reproduced, the report gets the label "Needs info" and the reporter is asked for exact steps. The reporter gets a first answer within 2 working days.

A reproduced bug gets a severity (low, medium, high or critical) and goes on the board in the Ready column. An engineer who picks it up assigns the report to themselves and moves it to In progress.

The fix goes on a branch named `fix/<issue number>-<short name>`. Its first commit adds a test that fails while the bug is present. The pull request links the bug report, and the build must be green before review starts.
EOF

cat > docs/review.md <<'EOF'
# Review

```mermaid
flowchart TD
  accTitle: Review of a fix
  accDescr: A pull request with a green build is reviewed. It is ready to merge after one approval, or goes back to its author for changes.
  A[Pull request with a green build] --> B[Code review]
  B --> C{Approved?}
  C -- no --> D[Change the fix]
  D --> B
  C -- yes --> E[Ready to merge]
```
EOF
