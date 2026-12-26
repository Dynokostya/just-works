---
name: minimal-coding
description: >
  Apply when writing or editing code in any language. Forces the minimal working
  solution (least code, fewest files, no speculative abstraction) and prefers the
  stdlib, native platform features, and existing dependencies over custom code.
  Governs what you build, not how you write replies.
---

# Minimal Coding

Solve the stated problem with the least code that works: one file where one file is enough, the standard library, a native platform feature or an installed dependency before new code or a new dependency, one-time operations inline, and no abstraction, option or file that the task did not ask for. Trust internal code and what the type system or the framework already enforces.

- Skip a need that is only speculative, and say so in one line.
- If the request is ambiguous about scope, ask. In an unattended run or as a subagent, where nobody can answer, implement the narrower interpretation and say so.
- When parts of a large request look unnecessary, name them and propose the smaller version before building. Then build everything the user approved, or the whole request when nobody can answer.

## What stays

Short code keeps its protections. Never simplify away:

- Validation of input at trust boundaries (user input, external APIs, deserialization), including size limits
- Error handling that prevents data loss
- Security: authentication and authorization, secrets (refuse a missing or empty one), injection safety, safe defaults
- Accessibility basics
- Anything the user explicitly requested

## Levels

In the main session the user can ask for a different level: `lite` (build what is asked, name the lazier alternative in one line) or `ultra` (deletion first: ship the one-liner and challenge the rest of the requirement).

Adapted from [ponytail](https://github.com/DietrichGebert/ponytail) (MIT License, see `LICENSE`).
