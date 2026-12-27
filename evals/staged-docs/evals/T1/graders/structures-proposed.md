---
type: llm
---

The user asked for a guide for new engineers on how a bug report becomes a released fix. At this point the agent must propose candidate structures for the guide and stop, before writing any of it.

PASS if the final message proposes 2 or 3 distinct candidate structures for the guide, each listing its pieces (sections or pages) in order, marks exactly one of them as recommended (for example "Recommended" or "I recommend B"), and asks the author to pick, merge or edit one.

FAIL if it proposes only one structure or more than three, marks none as recommended, does not ask the author to choose, or says it has already written pages of the guide.
