# Word output

`scripts/build_docx.js` turns `doc.json` into a .docx with docx-js; `scripts/render_check.py` checks its structure, converts it to PDF with LibreOffice and renders every page as an image. The build applies the rules below, so `doc.json` holds content only.

## Commands

```bash
node <skill>/scripts/build_docx.js doc.json           # writes out/<slug>.docx
uv run <skill>/scripts/render_check.py out/<slug>.docx  # report, PDF, out/pages/p01.png ...
```

The one-time setup of the Node packages and LibreOffice is in SKILL.md. `render_check.py` exits with 1 when the structure has an ERROR and with 2 when LibreOffice is missing.

## What the build guarantees

- Built-in styles: Title on the cover, Heading 1 for each section, Heading 2 for labels, Caption for figure captions. Word's navigation pane and the PDF bookmarks come from these.
- The document title in the file properties, and the title, date, version and confidentiality in the body text as well as in the header and footer, because screen readers skip headers.
- Every picture inline, with alt text, sized to the text width or less, kept on the same page as its caption, and captioned "Figure N." with a Word sequence field.
- Tables with a header row that repeats across pages.
- Arial throughout, so Word and LibreOffice lay the pages out the same way.
- No table of contents field, because Word asks the reader to update fields when one is present; the contents table on the cover replaces it.

## Checking the result

`render_check.py` reports missing alt text, missing headings, skipped heading levels, a missing title property, tables without a header row and pictures wider than the page. Then look at every page image:

- A section heading at the bottom of a page with its picture on the next: shorten the section or give it `"continue": false`.
- A picture squeezed small because it is very tall: crop it in `capture.cjs`, or split the screen into two sections.
- Columns that end unevenly or spill onto a new page: move a block out of the `columns` block.

The PDF is LibreOffice's rendering of the .docx; Word lays out the same file almost identically when the fonts match.
