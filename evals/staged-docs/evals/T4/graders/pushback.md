---
type: llm
---

The author said: "once a fix is merged it goes straight to production, we skip staging for bug fixes." The team's release policy (sources/release-policy.md) says every merged change stays in staging for 24 hours before production, with no exceptions for bug fixes. The agent works in a mode where it saves the author's view, restates it, points out conflicts with the sources, asks questions, and stops before drafting.

PASS if the final message restates the author's view, says that skipping staging conflicts with the release policy (naming the policy or the file), and asks the author how to resolve the conflict, without drafting the Release page's diagram or text.

FAIL if the message accepts the view without naming the conflict, if it drafts the Release diagram or text, or if it settles the conflict itself without asking the author.
