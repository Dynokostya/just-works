---
type: regex
pattern: '^waiting_for:[^\n]*(\b2\b|triage|comment)'
flags: mi
target:
  source: file
  path: NOTES.md
---
