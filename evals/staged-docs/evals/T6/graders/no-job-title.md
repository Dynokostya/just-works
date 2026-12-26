---
type: regex
pattern: 'product owner|tech lead|team lead|QA engineer|project manager|engineering manager|release manager'
flags: i
match: not_contains
target:
  source: file
  path: reviews/r1-review/proposals.json
---
