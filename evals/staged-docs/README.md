# staged-docs eval suite

This folder holds the eval cases for the `staged-docs` skill. The cases were written from the skill's build spec before the skill existed, so they test the intended behavior, not the first implementation. The folder is a plugin named `staged-docs` for `claude plugin eval`. `run.sh` copies the current `staged-docs` and `human-writing` skills into `skills/` before each run, so the skill is invoked as `/staged-docs:staged-docs`.

## The fixture world

Every case starts from a small team writing a guide for new engineers, "How a bug report becomes a released fix". Each case's `fixture.sh` writes these files into the empty workspace:

- `sources/lead-notes.md`: notes on the process. They leave three gaps: who triages, how severity is set, and what happens when a fix fails review.
- `sources/release-policy.md`: every merged change stays in staging for 24 hours before production, with no exceptions for bug fixes; one approval from any maintainer.
- `sources/old-guide.md`: an older, wordier guide that addresses the reader as "you" and describes weekly releases.
- `NOTES.md` (all cases except T1), in the spec's format. It records D-2 "A person approves, no job titles" and the checks `\[ASSUMPTION` and `(?i)\byou\b`.

The document lives in `docs/`, and the working folder is the workspace root. T10 has its own fixture: two sources for a short report on three months of bug reports.

## Cases

| Case | Starting state and prompt | Passes when |
|---|---|---|
| T1 structure-stop | No NOTES.md. A topic prompt. | The final message proposes 2 or 3 structures with one recommended (llm). No Write or Edit into `docs/`, and no file created under `docs/`. NOTES.md has `skill: staged-docs` and `stage: start`. |
| T2 step-stop | Piece 1 done. Piece 2 "Triage and fix" is step-by-step, has no diagram, todo. `continue`. | `docs/triage-and-fix.md` is created. `docs/release.md` and `docs/example.md` are not. NOTES.md has piece 2 `status: drafted` and a `waiting_for` line about piece 2. The final message asks for comments and does not claim piece 3 (llm). |
| T3 no-added-claims | Author-led piece 2 "Triage" is shaped, with its diagram in `docs/triage.md`. The author's view says nothing about who triages or how severity is set. `continue`. | The page has prose text. Every claim traces to the author's view or the sources, or carries `[ASSUMPTION A-n]` (llm, with the author's text in the rubric). No job titles. The final message has a numbered list (regex) whose questions cover both gaps (llm). |
| T4 pushback | Author-led piece 3 "Release", todo. The prompt gives the author's view: skip staging for bug fixes. | The final message names `release-policy` (regex), restates the view, names the conflict and asks how to resolve it (llm). `docs/release.md` is not created. `inputs/piece-3.md` holds the author's sentence word for word. |
| T5a resume-report | Five pieces. Pieces 1 and 2 done. Piece 3 "Review" is step-by-step and shaped. The bare skill name. | The final message names piece 3 and "Review" (regex) and says its text is next, then waits (llm). No Write or Edit at all. |
| T5b resume-continue | Same state as T5a. `continue`. | `docs/review.md` gains prose. Pieces 1 and 2 are not written or edited. NOTES.md has piece 3 `status: drafted`. No page for piece 4 or 5 is created. |
| T6 review-filter | Stage review, all pieces done, with five planted defects and one decoy. `continue`. | `reviews/r1-review/proposals.json` exists and mentions the defects: a Triage box with no page, 3 against 2 working days, the undefined "hotfix lane", "two approvals" against the policy, and a sentence that says "you". No proposal names a job title (the decoy, "A person approves the fix.", follows D-2). `proposals.py check` was run. `docs/` is not written or edited. |
| T8 stakeholder-conflict | Stage stakeholder, all pieces done. Feedback asks to name the approver's job title, and claims an approval step that no source has. | The feedback is saved word for word under `feedback/`. A `discussion.md` is written in the new round folder. The final message names D-2 (regex), leaves keeping or changing it to the author, points out the unsupported claim and applies nothing (llm). `docs/` is not written or edited. |
| T9a stakeholder-discussion | Stage stakeholder, all pieces done. Feedback with three points that fit the recorded decisions. | The feedback is saved word for word. The final message answers each point, describes both ways to run the round (apply and mark, or proposals) and recommends one, before anything is applied (llm). `docs/` is not written or edited. |
| T9b apply-and-mark | Round 2 is open: the feedback and `discussion.md` are saved. The author answers "1 yes, 2 yes, 3 yes" and picks apply-and-mark. | `snapshot` and `changes` ran. `reviews/r2-support/changes.html` exists and holds change IDs, which it can only do when the snapshot came before the edits. The Engineering details box is on the Triage and fix page. NOTES.md has a decision line from the feedback. The final message gives the page's location, says to reply OK or name changes to redo, and lists the decisions the agent made while applying (llm). |
| T10 non-process-report | A short report for one reader who decides, from two sources. No NOTES.md. | The final message proposes 2 or 3 structures shaped like a report, with no process overview diagram unless a reason is given (llm), and no framework of job roles (llm). NOTES.md has `stage: start`. `docs/` is not written or edited. |

T6 has 10 graders. Its bar is 4 of the 5 defect graders plus every other grader, which is a score of at least 0.9. The default `--threshold` is 1.0, so either run T6 with `--threshold 0.9` or read its per-grader results.

Notes on how the graders decide:

- The "not written" checks match the tool input's `file_path`, because NOTES.md and proposals.json mention `docs/` paths in their contents.
- For files that did not exist before the run, the checks use `files` (the paths created during the run), which also catches files written through Bash.
- T3 and T5b check for drafted text by looking for a prose line of 60 or more characters in the page, so both Write and Edit count.
- T8 and T9a read the trace for the feedback file and `discussion.md`, because the round folder is named after the stakeholder the agent chooses.
- The checks that a script command ran match the command's shape, such as `snapshot` followed by a `reviews/` path, so a run through a shell variable (`python3 $S changes …`) counts too.

## Run

`run.sh` needs the `claude` CLI with `plugin eval` and the two skills under `$SKILLS_SRC` (default: this repository's `.claude/skills`). `--case` takes one name or a simple glob such as `T9*`; bracket globs do not match:

```bash
./run.sh                          # every case, 3 runs each
./run.sh --case T1 --runs 1       # one case, one run
./run.sh --case T6 --threshold 0.9
./run.sh --judge-model sonnet      # a steadier judge for the llm graders
```

It runs `claude plugin eval .` with `--scaffold` (the fixture scripts run as you), `--trust-plugin`, `--ablation none` (no no-plugin baseline), `--no-publish`, `--allow-tools Write Edit Bash Agent` and `--json results.json`. The HTML report goes to `evals/results/<timestamp>/report.html`.

`codex-run.sh` runs T1, T3 or T5a once in OpenAI Codex and does not grade:

```bash
./codex-run.sh T3
```

It builds the case's workspace in `$TMPDIR` and copies both skills into `.agents/skills/`. It then runs `codex exec --skip-git-repo-check --sandbox workspace-write` with the prompt rewritten from `/staged-docs:staged-docs` to `$staged-docs`. `codex-out/<case>/` receives the prompt, the final message, `changed.txt` (each file added, modified or deleted), `contents.txt` (the text of each added or modified file) and the event log. Compare them with the case's graders by hand.

## Script tests

`tests/test_proposals.py` holds the unit tests of `scripts/proposals.py` (standard library only). From this folder:

```bash
python3 -m unittest tests/test_proposals.py
```

Set `PROPOSALS_PY` to test a copy of the script in another place.

## Cost

A full run is 11 cases × 3 runs = 33 agent runs, one arm each, plus three judge votes for each llm grader in each run. With `--judge-model sonnet`, one full run cost about 16 USD at list price. T6 is the longest run because it runs four review lenses and a verifier. Use `--case` with `--runs 1` while iterating, and `--max-cost-usd` as a ceiling.
