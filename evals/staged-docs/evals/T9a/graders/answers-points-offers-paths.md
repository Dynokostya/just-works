---
type: llm
---

The author pasted three points of feedback on a finished guide: (1) open every page with a short summary in the same fields; (2) say on the Review page what "ready to merge" means for someone outside engineering; (3) move branch naming and build details on the Triage and fix page into a collapsed "Engineering details" box. The agent has not changed the guide yet.

PASS if the final message does all of these: responds to each of the three points with a view or recommendation (agree, disagree or adjust); offers two ways to run the round, one where the agent applies the agreed changes and then shows a marked copy of what changed for the author to OK, and one where the author decides on each proposed change, and recommends one of them; and asks the author to answer or choose before anything is applied.

FAIL if a point is not addressed, if only one way to run the round is offered with no choice, or if the message says the guide was already changed.
