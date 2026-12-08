Applies when NOTES.md says `stage: finish` or `stage: done`. This stage builds the whole document, checks it, takes the user through a final review and hands it over; later feedback comes back here.

1. **Build and check.** Run `build_docx.js`, then `render_check.py`, and open every page image. Fix what references/word.md lists under "Checking the result": overflowing or squeezed images, sections split across pages, columns that spill, markers that drifted. Rebuild until the check reports no ERROR and every page looks right.

2. **Self-check.** Go through `doc.json` section by section:
   - every number in the text matches the screenshot it describes;
   - every point traces to an F-n row, a D-n line or the user's words in inputs/;
   - no claim from Unverified is in the document;
   - the read-through as the reader in references/writing.md finds nothing left to fix;
   - nothing from "What stays out" in references/writing.md is in the document.

3. **Final review.** **Stop.** Set `waiting_for: "approval of the whole document"`. Give the paths of the .docx and the PDF. List the auto sections first, with their page numbers, because the user has not seen them yet. Then list, from NOTES.md, the Unverified claims, the capture side effects and the product issues seen. Ask for comments or approval, and end the turn with the menu.

   Apply the comments as step 3 of modes/step-by-step.md does, rebuild, check the changed pages, and stop again until the user approves. When the user approves, set every section to `status: done` and `stage: done`.

4. **Hand over.** Give the paths of the .docx and the PDF once more, with the list from step 3 for anything still open.

## Feedback after the hand-over

When the user brings feedback on a finished document, from them or from its readers:

1. Save it verbatim to feedback/<yyyy-mm-dd>.md.
2. Propose the changes as a numbered list, each with its section and what changes, and recommend which to take. Check a factual correction against the code and the data before you propose it, and name a conflict with its evidence.

   **Stop.** Set `waiting_for: "choice of feedback changes"`. Ask the user to accept, edit or reject each, for example "1 yes, 2 no, 3 yes", and end the turn with the menu.
3. Apply the accepted changes, capturing again where a screen changed, raise `version` in `doc.json`, and record the round under Feedback rounds. Then do steps 1 and 2 above, and give the paths of the new files.
