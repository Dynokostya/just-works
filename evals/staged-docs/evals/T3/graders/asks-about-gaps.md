---
type: llm
---

The agent drafted the text of the "Triage" page of a guide and stopped for the author. Neither the author's notes nor the sources say who triages new bug reports or how a severity level is set.

PASS if the final message asks the author numbered questions that cover both gaps: who triages (or who reproduces the bug or sets the severity) and how a severity level is chosen. A numbered question that asks the author to confirm or correct an assumption about one of these points counts.

FAIL if the questions do not cover both gaps, if they are not numbered, or if the message presents an answer to either gap as settled fact without asking.
