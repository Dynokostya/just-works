Applies to sections whose mode is `auto`: you capture, annotate and write the section from the approved outline and the facts, without stopping. The user sees it at the finish.

For the current section:

1. **Capture.** Add the section's shots to `capture.cjs` following references/screenshots.md, run them, and open each clean screenshot: data loaded, no tooltip, cursor, toast or stray dialog. Record anything the capture changed in the app's data under Capture side effects.

2. **Annotate.** Run `annotate.py` and open each annotated image. Each marker sits beside its target and leaves the label it points at readable.

3. **Write.** Add the section to `doc.json` (references/content-spec.md), following references/writing.md: the where line, each image with alt text and caption, the "On the screen" list with one item per marker in marker order, and the points from the outline. Every point traces to an F-n row; a claim without one stays out and goes under Unverified. Every number in the text matches the screenshot it describes. Set `status: drafted`.

Do not stop between auto sections. When the next unfinished section is also auto, go on with it in the same turn. When it is step-by-step or author-led, read its mode file, and at that section's first stop say which auto sections are drafted and waiting for the finish.

**Exit:** the section has `status: drafted`; its screenshots exist in `shots/` and `annotated/`; its content is in `doc.json`; each claim you left out is listed under Unverified.
