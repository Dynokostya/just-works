---
max_turns: 40
timeout_seconds: 900
runs: 3
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

/staged-docs:staged-docs Write a short report for our engineering manager: what the last three months of bug reports tell us, and what we should do about it. Sources are in sources/. The report goes in docs/report.md, and this folder is the working folder.
