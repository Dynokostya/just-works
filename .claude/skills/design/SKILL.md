---
name: design
description: >
  Use when asked to design, redesign, restyle, polish or review the look of a
  web page, screen or component: layout, spacing, type size, colors, where a
  control sits and what stands out. Also to add, change or review an animation,
  transition, hover effect or drag, swipe or sheet gesture, or to find what such
  an effect is called; to prototype a UI piece or compare options; when a UI looks
  generic, vibe-coded or AI-made ("unslop"), shows made-up numbers or lacks
  loading, empty or error states; when a web app feels wrong on a phone; to
  check keyboard, focus, URL and form basics; to choose a UI library; and to
  predict by inspection where a first-time user gets stuck, how long a task or
  choice takes, which targets are hard to hit and what people see first
  (cognitive walkthrough, KLM, Fitts, Hick), or to verify an earlier
  evaluation report. Does not predict conversion, preference or emotion.
---

# Design

Design work on a web interface comes in six jobs. The request decides which one runs. Load the reference for that job.

| Job | Use it to | Reference |
|---|---|---|
| Look and layout | Design, restyle or review a page, screen or component: layout, spacing, typography, color, hierarchy, materials and clarity | `references/foundations.md` |
| Prototype | Build several different versions of one UI piece behind a picker, then promote the one the user chooses | `references/prototype.md` |
| Evaluate | Predict by inspection where a first-time user fails, how long a practiced user or a choice takes, which targets are hard to hit and what the eye reaches first, or verify an earlier report | `references/evaluate.md` |
| Motion | Build or change an animation, transition or hover effect, review existing motion, or find where motion is missing | `references/motion.md` |
| Generated look | Find and fix what makes a screen look generic or AI-made, untrue information on screen, and missing loading, empty and error states | `references/generated-look.md` |
| Mobile feel | Fix what makes a web app feel like a website on a phone | `references/mobile-feel.md` |

Load these as well when the job reaches them:

| Need | Reference |
|---|---|
| Ready-to-build animation code for common components | `references/motion-recipes.md` |
| Drag, swipe, sheets, springs and momentum | `references/gestures.md` |
| A prioritized motion audit of a whole app, with plans other agents can execute | `references/motion-audit.md` |
| The name of a motion effect from a loose description | `references/motion-vocabulary.md` |
| A library for a UI task when the project has not chosen one | `references/libraries.md` |
| A review of a page, or the check before handing a built page back: web rules, release blockers and the page check | `references/web-basics.md` |

Rules for every job:

- Use the project's own tokens: colors, radii, spacing, fonts, and easing and duration variables. Extend them. A parallel set is a defect.
- Whatever a job builds also meets `references/motion.md`, `references/foundations.md`, `references/generated-look.md` and `references/web-basics.md`. Load all four when the job writes interface code.
- When a result depends on something code cannot settle, such as how an animation feels or how a page behaves on a real phone, say so and name the check.
