#!/usr/bin/env bash
# Fixture for case T9b (T8 world, round 2 open: feedback saved and discussed): stage stakeholder, all five pieces done, round 1 finished; D-2 says a person approves, no job titles.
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
stage: stakeholder
default_mode: step-by-step
current_piece: 0
waiting_for: "answers on the points of the r2-support feedback and the choice of path"
round: 2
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
    status: done
  - n: 4
    title: "Release"
    file: docs/release.md
    diagram: false
    mode: step-by-step
    status: done
  - n: 5
    title: "A worked example"
    file: docs/example.md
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
- D-4 (2026-10-08, author): Who triages new reports and how severity is set stay out of this guide for now.

## Assumptions

## Questions

## Parked

- Who triages new reports and how severity is set: the team has not decided yet (D-4).

## Rounds

- R-1 r1-review (2026-10-08): 9 proposals, 9 accepted, 0 rejected, 0 discuss.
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

A person reviews the pull request and either approves it or asks for changes. One approval is enough. The author of a pull request cannot approve their own change.

When review asks for changes, the fix goes back to its author, who changes it and asks for review again.
EOF

cat > docs/release.md <<'EOF'
# Release

This page covers what happens after a fix is approved, up to the moment it runs in production.

Input: an approved pull request. Output: the fix running in production and a closed bug report.

A person merges the approved pull request. The change then goes to the staging environment and stays there for 24 hours; bug fixes are no exception. With no new errors in that time, it goes to production in the next daily deploy. If it causes errors in staging, it is reverted on the main branch and does not reach production.

When the fix is in production, the bug report is closed and the reporter is told.
EOF

cat > docs/example.md <<'EOF'
# A worked example

This page follows one bug through the whole process.

<details>
<summary>The bug: the export button does nothing</summary>

A customer reports through the support form that the export button on the reports page does nothing. The report is not a duplicate. The bug is reproduced on the current version, gets the severity high, and goes on the board in the Ready column. The reporter gets an answer the next day.

An engineer picks it up, moves it to In progress and opens the branch `fix/482-export-button`. The first commit adds a test that clicks the button and expects a file; the test fails. The fix makes it pass, and the pull request links issue 482.

A person reviews the pull request and asks for one change. After that change the pull request is approved and merged. The fix spends 24 hours in staging with no new errors and goes out in the next daily deploy. The report is closed and the customer is told.

</details>
EOF

mkdir -p feedback reviews/r2-support
cat > feedback/2026-10-09-support.md <<'FEEDBACK'
# Feedback from the support lead (2026-10-09)

1. Every page should open with a short summary in the same fields: purpose, what people do, output, and when the work moves on.
2. The Review page should say what "ready to merge" means for someone outside engineering: the fix is approved but not yet released.
3. Move the branch naming and the build details on the Triage and fix page into a collapsed "Engineering details" box, so that a support person can read the page.
FEEDBACK

cat > reviews/r2-support/discussion.md <<'DISCUSSION'
# Discussion of the r2-support feedback (2026-10-09)

1. Open every page with a short summary in the same fields (purpose, what people do, output, when the work moves on). Agree: support people read single pages, and a summary lets them stop after it. It adds a summary block at the top of Overview, Triage and fix, Review and Release; the worked example keeps its own opening.
2. Say on the Review page what "ready to merge" means for someone outside engineering. Agree: the page ends at "ready to merge" and the reporter cares about release. It adds one sentence: the fix is approved but not yet released; the Release page says when it reaches production.
3. Move the branch naming and the build details on the Triage and fix page into a collapsed "Engineering details" box. Agree: the main text then covers what happens to a report, and engineers open the box. No recorded decision is reopened.

Questions: none.

Recommended path: apply-and-mark, because all three points fit the recorded decisions and change wording, not substance.
DISCUSSION
