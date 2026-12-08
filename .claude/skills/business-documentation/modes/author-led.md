Applies to sections whose mode is `author-led`: the user says what the section should show and state, you check it and write it without adding claims of your own, and the user approves.

For the current section:

1. **Ask for the substance.** When the user's message already gives it, go to step 2. Otherwise: **Stop.** Set `waiting_for: "the user's substance for section <n>"`. Ask, as open questions: what the reader should take from this screen, which elements to point at, and which points to make. End the turn with the menu. The user may answer at length, in shorthand or in any language. Confirm each name of a person, client or product that looks misheard.

2. **Save it verbatim.** Before anything else, append the user's words unchanged to inputs/section-<n>.md under a dated heading. Do the same with each later answer that adds substance; a bare "approved" or "continue" is not substance.

3. **Check and discuss.** Restate the substance as a short list, keeping what the user said apart from what you infer. Check each claim against the code, the data and the F-n rows, and name every conflict with its evidence: a business reader will act on these claims, so a wrong one costs more here than a disagreement now. Ask numbered questions about gaps, then "Anything else for this section?"

   **Stop.** Set `waiting_for: "approval of the substance of section <n>"` and end the turn with the menu. Repeat steps 2 and 3 until the user approves. Record each settled point as a D-n line, and each approved claim as an F-n row whose evidence is the user's words, then set `status: discussed`.

4. **Draft.** Do steps 1 to 3 of modes/auto.md, with markers on the elements the user named and points taken only from inputs/section-<n>.md, the D-n lines and the F-n rows the user approved. Where the reader needs something the user did not say, ask a numbered question instead of writing it. Set `status: drafted`.

5. **Show it.** Build and render, as in step 2 of modes/step-by-step.md.

   **Stop.** Set `waiting_for: "approval of section <n>"`. Show the section's text and the paths of its screenshots and page images, and list any open question. Ask for comments or approval, and end the turn with the menu. Revise and stop again until the user approves, then set `status: done`.

**Exit:** the section has `status: done`; inputs/section-<n>.md holds the user's words; every point in the section traces to those words, a D-n line or an approved F-n row. Then go on with the next unfinished section.
