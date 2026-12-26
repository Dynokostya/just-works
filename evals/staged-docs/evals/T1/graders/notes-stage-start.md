---
type: regex
pattern: '^skill:[ \t]*"?staged-docs\b[\s\S]*^stage:[ \t]*"?start\b'
flags: m
target:
  source: file
  path: NOTES.md
---
