---
type: regex
pattern: '-[ \t]*n:[ \t]*2[ \t]*\r?\n(?:(?![ \t]*-[ \t])[^\n]*\n){0,12}?[ \t]*status:[ \t]*"?drafted\b'
target:
  source: file
  path: NOTES.md
---
