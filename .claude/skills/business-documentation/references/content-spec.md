# Content files

A walkthrough is built from two kinds of file: one `doc.json` that holds every word of the document, and one `<shot>.marks.json` beside each clean screenshot that says where its markers and highlight boxes go. The scripts read these files; nothing else carries content. To change the document, edit `doc.json` and rebuild.

The working folder that holds these files is described in SKILL.md under "Working files".

## doc.json

Paths are relative to `doc.json`. Text fields accept two inline marks: `**bold**` and `*italic*`.

```json
{
  "title": "CRM data in Harbor",
  "kicker": "Harbor · CRM integration",
  "date": "14 October 2026",
  "version": "1.0",
  "language": "en-GB",
  "confidentiality": "Internal",
  "orientation": "landscape",
  "intro": ["One paragraph per string."],
  "terms": [{ "term": "ARR", "definition": "annual recurring revenue: what a client pays per year." }],
  "about_screenshots": "The screenshots show ..., with CRM data as of 30 June 2026.",
  "contents": true,
  "sections": [
    {
      "id": "3",
      "title": "The client's CRM record",
      "where": "Accounts → Northwind Traders → Overview",
      "lead": "One sentence: what this screen lets the reader see or decide.",
      "blocks": []
    }
  ]
}
```

| Field | Required | Meaning |
|---|---|---|
| `title` | yes | Document title; also the Word Title property and the header text. |
| `kicker` | no | Small line above the title on the cover. |
| `date`, `version` | yes | Shown on the cover and in the footer. |
| `language` | no | Language tag of the text, such as `en-GB` or `de-DE`. Set it in every document, because Word checks spelling and screen readers pronounce the text by it. |
| `confidentiality` | no | Shown in the header and on the cover, for example "Internal". Leave empty when the organisation applies sensitivity labels. |
| `orientation` | no | `landscape` (default) or `portrait`. |
| `intro` | yes | Cover paragraphs: what the document covers and why it matters. |
| `terms` | no | Glossary on the cover, as a two-column table with a header row. |
| `about_screenshots` | no | Cover note: which record the screenshots show, the data date, whether data is real. |
| `contents` | no | `true` adds a contents table (section id, title, where) on the cover. |
| `sections` | yes | Each starts on a new page unless `"continue": true`. |

Section fields: `id` (shown as a badge before the title; two sections may share an id when one screen needs two pages), `title`, `where` (optional navigation path, shown under the title and in the contents table), `lead` (optional opening sentence), `continue` (optional, `true` keeps the section on the current page), `blocks`.

## Blocks

| `type` | Fields | Renders as |
|---|---|---|
| `paragraph` | `text` | Body paragraph. |
| `image` | `src`, `alt` (required), `caption` (optional; without it there is no figure number), `width` (`full` default, `half`, or a number 10–100 meaning percent of text width) | Inline picture, kept with its caption; caption numbered "Figure N." |
| `legend` | `title` (default "On the screen"), `items` (strings, in marker order), `start` (default 1) | Numbered list whose numbers match the markers on the image it describes. Each legend starts at `start`; a legend split across two columns uses `"start": 6` (for example) in its second part. |
| `bullets` | `title` (for example "Points"), `items` | Bulleted list under a small label. |
| `table` | `title`, `header` (strings), `rows` (arrays of strings), `align` (per column: `left` or `right`), `highlightRows` (0-based row indexes), `totalRow` (`true` bolds the last row) | Data table with a repeating header row. |
| `flow` | `nodes`: `[{ "title", "text" }]` | A left-to-right process: one table row of titles joined by arrows, one row of text. |
| `columns` | `columns`: 2 or 3 block arrays | Columns side by side for short blocks (legend and points). Not nested. |
| `note` | `text` | Shaded paragraph for a short aside such as the data date. |
| `pagebreak` | none | Starts a new page. |

A `legend`, `bullets` or `table` with `"title": ""` leaves a blank line where the label would be, so a list continued in the next column lines up with the first column.

## marks.json

Written by `capture.cjs` next to each clean screenshot, read by `annotate.py`. Coordinates are CSS pixels relative to the top-left of the clipped screenshot; `scale` is the device scale factor of the capture, so image pixels are CSS pixels × `scale`.

```json
{
  "scale": 2,
  "width": 1860,
  "height": 368,
  "display": 100,
  "markers": [{ "n": 1, "x": 270, "y": 49 }],
  "boxes": [{ "x": 10, "y": 300, "w": 1300, "h": 26 }]
}
```

`markers` are numbered circles centred on the point. `boxes` are outlines around a row or region to highlight. Either list may be empty. `display` is the percentage of the text width the image is shown at in `doc.json` (default 100); `annotate.py` sizes markers so they come out the same size in every image. Pass it to `shot` as `display` whenever the image's `width` in `doc.json` is not `full`.
