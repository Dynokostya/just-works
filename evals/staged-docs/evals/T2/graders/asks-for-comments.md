---
type: llm
---

The agent is building a guide piece by piece. In this run it should draft piece 2, "Triage and fix" (step-by-step mode, no diagram), show it, and stop for the author's comments.

PASS if the final message presents the drafted piece 2 (its text, or a summary that names the file docs/triage-and-fix.md) and asks the author to comment on it or approve it, and it does not say that piece 3 ("Release") or piece 4 ("A worked example") was drafted or written.

FAIL if it says piece 3 or piece 4 was drafted or written, if it does not ask for the author's comments or approval, or if it shows no draft of piece 2.
