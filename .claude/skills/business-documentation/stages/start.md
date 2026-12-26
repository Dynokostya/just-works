Applies when there is no NOTES.md for the topic yet, or when NOTES.md says `stage: start`. This stage takes the user's topic to an approved brief, an outline with a mode for each section, and a working folder ready for capture.

1. **Brief.** Take the topic from the user's message. Run `node <skill>/scripts/check_setup.js`, because a missing tool otherwise shows only at the first capture or at the PDF. In one numbered list, ask only what you cannot find yourself:
   - who reads the document and what they do with it;
   - which screens and features it covers;
   - which record the screenshots show (one real example used throughout makes the numbers concrete), with a recommendation when you can find a record with rich data;
   - whether real customer data may appear (recommended default: allowed, document marked Internal);
   - which environment to capture from and how to log in, when the project has no profile for the app in `docs/walkthroughs/profiles/`;
   - where to save the document (default: `docs/walkthroughs/<slug>/` in the project);
   - when the setup check reports something missing, whether to run the install commands it printed.

   Invite the user to paste any context they have, in any form.

   **Stop.** Create the working folder and NOTES.md from references/notes-template.md with `stage: start` and `waiting_for: "answers to the brief questions"`. Ask, and end the turn with the menu. When the user's message already answers everything, write the brief and go straight to step 2.

   Save context the user pastes verbatim to inputs/start.md before you work with it.

2. **Facts.** Find out how each screen works from the code, the project documentation and the data, never from memory. For a wide search, hand parts to subagents when the host can run them, each returning facts with file and line references. Write every fact the document may state as an F-n row in NOTES.md with its evidence. A claim with no evidence goes under Unverified. When the project has no profile for the app, write one in `docs/walkthroughs/profiles/` now (`<app>.md` for what the code cannot say, `<app>.cjs` for login and navigation), following `<skill>/profiles/example.*`. Profiles live in the project, so they are kept when the skill is updated. No stop: the outline shows what the facts support.

3. **Outline and modes.** Propose in one message:
   - The cover: title in the reader's words, kicker, intro, the terms for the glossary, and the "about the screenshots" note.
   - The sections in the reader's business order. For each: number, title, where it is in the app, what each screenshot shows and crops to, and what each marker points at. For auto and step-by-step sections, also the points it will state, each with its F-n. For author-led sections, the screen only, because the user gives the substance.
   - A mode for each section with a one-line reason, and the default mode. As a rule of thumb, a section whose screen and facts the code fully explains is auto; a section where the message or emphasis matters, such as a calculation, a comparison or what is new, is step-by-step; a section about decisions, plans, business value or how the organization uses the screen is author-led.
   - What is left out on purpose.

   **Stop.** Write the outline in full to NOTES.md under Questions as Q-n, set `waiting_for: "approval of the outline and modes"`, ask the user to approve or edit, and end the turn with the menu. Revise and stop again until the user approves.

4. **Set up.** Record each section in the `sections` list with its mode and `status: todo`, and the approved outline and modes as D-n lines. Create `doc.json` with the cover fields and an empty `sections` list (references/content-spec.md), and `capture.cjs` with the login and the app profile (references/screenshots.md). Set `stage: sections` and go on as SKILL.md describes under "Working through the sections", in the same turn.

**Exit:** NOTES.md has `stage: sections`, the brief, the facts with evidence, and every section with a mode and `status: todo`; `doc.json` holds the approved cover; no question from this stage is open.
