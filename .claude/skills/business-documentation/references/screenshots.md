# Screenshots

Screenshots are captured by a script, never by hand, so the whole set can be captured again when the app changes. Each document has its own `capture.cjs` in its working folder; it uses the library `scripts/capture.js` and the app's profile in the project's `docs/walkthroughs/profiles/`.

## Capture setup

Use one setup for every screenshot in a document:

- Light theme, a 1920 px wide viewport, device scale factor 2. Make the viewport tall (2400 px) so long screens fit without scrolling; the clip decides what appears.
- Log in once and reuse the saved session (`saveState`, `storageState`).
- Wait for the data, not a fixed time: `page.waitForSelector` on an element that appears only after loading, then `settle`.
- Park the mouse (`park`) before each shot, so no tooltip or hover state shows. Close dialogs and toasts the shot does not need.
- Screenshots skip animations and the text caret; `shot` sets this.

## What to capture

- Capture a screen only when the screen itself is the point: a feature, its data or its results. Navigation alone is a "where" line in the text.
- Crop to the region the section talks about, keeping enough around it (a heading, the tab bar, the column headers) for the reader to recognise where it is.
- Keep 30 to 40 px of space above a table or a row of chips when markers go above them.
- Highlight a row or region the text refers to with a box (`outlineRow`, or a `boxes` entry), for example the example client's row in a portfolio table.
- Use the same example record in every section, so its numbers can be followed from screen to screen.
- An app that writes data when a screen opens (for example, applying synced values) changes the environment you capture from. Record it under Capture side effects in NOTES.md; the finish stage reports it to the user.

## Markers

Markers are numbered pink circles drawn by `annotate.py` from the points `capture.cjs` records. They point at elements; they never cover the label of the element they point at.

| Target | Place the marker | Library call |
|---|---|---|
| A card or tile with space around it | On its top-left corner | `corner(await find(page, label, { minH: 60, minW: 150 }))` |
| Cards that touch each other | Just inside the top-right corner, so the marker clearly belongs to one card | `topRight(cardBox, -20, 18)` |
| A field box with a label at its top-left | Above its top-left corner | `corner(fieldBox, -4, -10)` |
| A table column | Above the header cell, centred | `above(headerBox, 20)` |
| A button, chip or line of text | To its right, after the text and any badge beside it | `rightOf(box, 16)`, with a larger gap to clear a badge |

Rules:

- Up to about six markers per image; more means the section covers too much.
- Number markers in reading order: left to right, then top to bottom.
- `find` matches visible text. When a label appears twice (a page title and a card title), use `pick: 'top'` or a `scope` selector.
- After annotating, open each image and check every marker against this table.

## Customer data

Real customer data is allowed when the brief says so and the document is marked internal. Otherwise hide it at capture time with the `mask` option of `shot` (a solid fill; never blur, because blurs can be reversed), or capture a demo record. Check page titles, breadcrumbs and drop-downs too, not only the table cells.

## Alt text and captions

- Alt text says what the screenshot is for, in one sentence under 150 characters: "Overview tiles for Northwind Traders: total ARR, contracts, next renewal and open pipeline."
- The caption adds what the alt text and the list do not: which record is shown, what is outlined. The two never repeat each other.
- Everything the reader needs from the image is also in the text: the "On the screen" list names each marked element, and the points carry the values.

## Capture script pattern

```js
const lib = require('<skill>/scripts/capture.js');
const app = require('../profiles/harbor.cjs')(lib);

(async () => {
  const { browser, page } = await app.open({ statePath: __dirname + '/state.json' });
  const dir = __dirname + '/shots';

  await app.openAccountTab(page, 131, 'overview');
  await lib.park(page);
  const top = await lib.find(page, 'ACCOUNT DETAILS', { scope: '#account-overview' });
  await lib.shot(page, {
    dir, name: 'overview-top',
    clip: { x: 0, y: 100, width: 1920, height: top.y - 100 + 300 },
    markers: [
      [1, lib.corner(await lib.find(page, 'TOTAL ARR', { minH: 60, minW: 150 }))],
      [2, lib.corner(await lib.find(page, 'OPEN PIPELINE', { minH: 60, minW: 150 }))],
    ],
  });
  await browser.close();
})();
```

`<skill>` is the absolute path of the skill folder, and `../profiles/harbor.cjs` assumes the working folder sits in `docs/walkthroughs/`. The capture script and the profiles end in `.cjs` so that Node loads them as CommonJS even in a project whose package.json sets `"type": "module"`. Run it with `node capture.cjs` from the working folder, then `uv run <skill>/scripts/annotate.py shots annotated`.
