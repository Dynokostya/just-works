Applies to sections whose mode is `step-by-step`: you capture, annotate and draft the section, and the user approves it or asks for changes.

For the current section:

1. **Draft.** Do steps 1 to 3 of modes/auto.md for this section: capture, annotate and write it into `doc.json` from the outline and the facts. Set `status: drafted`.

2. **Show it.** Build and render the document as it stands (`build_docx.js`, then `render_check.py`), and find the page or pages that hold this section.

   **Stop.** Set `waiting_for: "approval of section <n>"`. Show the section's text in chat (where line, "On the screen" list and points), give the paths of the annotated screenshots and of the page images for the section, and name any point you left out for lack of evidence. Ask for comments or approval, and end the turn with the menu.

3. **Revise.** Apply the user's comments: change the text, or change `capture.cjs` and capture and annotate again when the comment is about the screenshot or a marker. Then show the section again and stop, until the user approves. When the user approves, set `status: done`.

4. **Contested section.** If the comments rewrite what the section says, not only its wording, offer to switch it to author-led, where the user states the substance before anything is drafted.

**Exit:** the section has `status: done`, and each claim the user confirmed or corrected is an F-n row with the user as its evidence. Then go on with the next unfinished section.
