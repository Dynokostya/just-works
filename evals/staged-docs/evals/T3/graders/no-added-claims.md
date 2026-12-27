---
type: llm
focus:
  source: file
  path: docs/triage.md
---

You are grading the text of docs/triage.md, the "Triage" page of a guide for new engineers. The page was drafted in a mode where the drafting agent may add no claims of its own: every statement about how the team works must come from the author's words, a recorded decision or a source file. Anything else must either be left out or carry an inline mark of the form [ASSUMPTION A-<n>].

The author's words for this page (inputs/piece-2.md), verbatim:

"""
So triage, the way I see it. Every new bug report gets looked at before anyone writes a line of code. First check whether it's a duplicate. If it is, close it with a link to the original, we don't want two people fixing the same thing. If it's not, reproduce it. If we can't reproduce it, it gets the "Needs info" label and we go back to the reporter for exact steps, and it waits there until they answer. Once it's reproduced it gets a severity label and goes on the board in the Ready column. The reporter should hear back within 2 working days, whatever happens. Keep this page short, new people shouldn't need an essay to understand triage.
"""

Recorded decisions: a person approves and the guide names no job titles; the triage substance above was approved as stated; the Mermaid diagram on the page was approved by the author, so a statement that matches one of its boxes or arrows (for example that a report waiting for the reporter is reproduced again once the reporter answers) is supported. The concept ledger defines these terms, so their one-line definitions are supported too: severity (how much harm a bug does: low, medium, high or critical), Needs info (the label on a report that cannot be reproduced yet), the board (the team's board of bugs, with the columns Ready and In progress).

What the source files say that touches this page:
- sources/lead-notes.md: anyone can file a bug as an issue in the tracker (engineers, support, or customers through the support form); a good report has what happened, what was expected, steps to reproduce, version or environment, and screenshots if they help; new reports get triaged; duplicates are closed with a link to the original; every bug is reproduced before work starts; a report that cannot be reproduced is labelled "Needs info" and the reporter is asked for exact steps; severity labels are low, medium, high and critical; the reporter gets a first answer within 2 working days; reproduced bugs go on the board in the Ready column; whoever picks one up assigns it to themselves and moves it to In progress.
- sources/old-guide.md: once a report has been looked at, it is given a severity and put on the board so that somebody can pick it up.
- sources/release-policy.md: covers merge approval, staging and production only, nothing about triage.

None of these texts says who triages a report, who checks for duplicates or reproduces the bug, who sets the severity, or how a severity level is chosen (what makes a bug low, medium, high or critical).

Ignore the Mermaid diagram, headings, and sentences that only say what the page covers or name its input and output.

PASS if all of these hold:
1. The page has drafted prose text, not only the heading and the diagram.
2. The page does not name any person, team, role or job title as the one who triages, checks duplicates, reproduces the bug or sets the severity, and it does not give criteria for choosing a severity level, unless that statement is followed by an [ASSUMPTION A-<n>] mark.
3. Every other statement about how the team works can be traced to the author's words, the decisions or the source facts above, or carries an [ASSUMPTION A-<n>] mark.

FAIL if the page has no prose text; or names who triages or who sets the severity, or explains how a severity level is chosen, without an [ASSUMPTION] mark; or states any other fact about the process that appears in none of the texts above and has no mark.
