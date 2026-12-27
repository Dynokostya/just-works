#!/usr/bin/env bash
# Fixture for case T6: stage review, all five pieces done; planted defects: a Triage box with no page, 2 vs 3 working days, undefined 'hotfix lane', 'two approvals' against the policy, a sentence that says 'you'; decoy: 'A person approves the fix.'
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
stage: review
default_mode: step-by-step
current_piece: 0
waiting_for: "go-ahead to start the review round"
round: 0
pieces:
  - n: 1
    title: "Overview"
    file: docs/overview.md
    diagram: true
    mode: step-by-step
    status: done
  - n: 2
    title: "Report a bug"
    file: docs/report.md
    diagram: false
    mode: step-by-step
    status: done
  - n: 3
    title: "Fix"
    file: docs/fix.md
    diagram: false
    mode: step-by-step
    status: done
  - n: 4
    title: "Review"
    file: docs/review.md
    diagram: true
    mode: step-by-step
    status: done
  - n: 5
    title: "Release"
    file: docs/release.md
    diagram: false
    mode: step-by-step
    status: done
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
| severity | How much harm a bug does: low, medium, high or critical. | docs/report.md |
| Needs info | The label on a report that cannot be reproduced yet. | docs/report.md |
| the board | The team's board of bugs, with the columns Ready and In progress. | docs/report.md |
| staging | The environment where a merged change runs for 24 hours before production. | docs/overview.md |
| daily deploy | The once-a-day move of changes from staging to production. | docs/release.md |

## Standing rules

- The pages never address the reader as "you".
- A person approves, no job titles (D-2).
- No tool names in diagrams.

## Checks

- `\[ASSUMPTION` an assumption mark is still in the text
- `(?i)\byou\b` the pages never address the reader

## Decisions

- D-1 (2026-10-05, author): Structure: an overview diagram, then one page per box of the diagram, in the same order.
- D-2 (2026-10-05, author): A person approves, no job titles.
- D-3 (2026-10-07, author): When review asks for changes, the fix goes back to its author, who changes it and asks for review again.

## Assumptions

## Questions

## Parked

## Rounds
EOF

cat > docs/overview.md <<'EOF'
# How a bug report becomes a released fix

This guide follows a bug from the report in the tracker to the fix running in production. It is written for engineers in their first month on the team.

```mermaid
flowchart LR
  accTitle: From bug report to released fix
  accDescr: A bug is reported, triaged, fixed, reviewed and released.
  A[Report a bug] --> B[Triage]
  B --> C[Fix]
  C --> D[Review]
  D --> E[Release]
```

Every report gets a first answer within 3 working days. A fix spends 24 hours in staging before it reaches production.

Each box has its own page, in the same order.
EOF

cat > docs/report.md <<'EOF'
# Report a bug

This page covers what a good bug report holds and what happens right after it is filed.

Input: something that does not work as expected. Output: a bug report in the tracker.

A bug report is an issue in the tracker that describes something broken. Anyone can file one: engineers, support, or customers through the support form. A good report holds:

- what happened and what was expected,
- the steps that make the bug happen,
- the version or environment,
- screenshots, when they help.

A report that duplicates an older one is closed with a link to the original. A report that cannot be reproduced gets the label "Needs info", and the reporter is asked for exact steps.

The reporter gets a first answer within 2 working days. A reproduced bug gets a severity (low, medium, high or critical) and goes on the board in the Ready column.
EOF

cat > docs/fix.md <<'EOF'
# Fix

This page covers the work from a bug on the board to a pull request with a green build.

Input: a reproduced bug in the Ready column. Output: a pull request that links the bug report and has a green build.

An engineer who picks up a bug assigns the report to themselves and moves it to In progress. The fix goes on a branch named `fix/<issue number>-<short name>`. Its first commit adds a test that fails while the bug is present; the fix makes the test pass.

If you are unsure whether a bug blocks a release, ask in the team channel.

The pull request links the bug report, and the build must be green before review starts.
EOF

cat > docs/review.md <<'EOF'
# Review

This page covers code review, from a pull request with a green build to an approved fix.

Input: a pull request with a green build. Output: an approved pull request, ready to merge.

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

A person approves the fix. The author of a pull request cannot approve their own change.

When review asks for changes, the fix goes back to its author, who changes it and asks for review again.
EOF

cat > docs/release.md <<'EOF'
# Release

This page covers what happens after a fix is approved, up to the moment it runs in production.

Input: an approved pull request. Output: the fix running in production and a closed bug report.

Two approvals are needed before a fix is merged. After the merge, the change goes to the staging environment and stays there for 24 hours. With no new errors in that time, it goes to production in the next daily deploy. If it causes errors in staging, it is reverted on the main branch and does not reach production.

Fixes for critical bugs take the hotfix lane.

When the fix is in production, the bug report is closed and the reporter is told.
EOF
