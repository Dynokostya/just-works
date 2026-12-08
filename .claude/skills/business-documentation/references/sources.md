# Sources

The rules in this skill come from public style guides, accessibility standards and usability research, collected in October 2026. Each line names the rule it supports.

## Document type and structure
- Walkthrough for stakeholders = Diátaxis "explanation": read away from the product. https://diataxis.fr/compass/ https://diataxis.fr/explanation/
- Main point first in document, section, paragraph (79% of users scan; inverted pyramid). https://www.nngroup.com/articles/how-users-read-on-the-web/ https://www.nngroup.com/articles/inverted-pyramid/ https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-structure/
- Same anatomy in every section. https://learn.microsoft.com/en-us/style-guide/scannable-content/ https://www.atlassian.com/blog/2015/10/how-to-document-releases-and-share-release-notes
- Descriptive, front-loaded headings; no generic or question headings. https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/
- Say where each figure comes from and when (source, period) in body text. https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/
- Numbers in context; digits. https://analysisfunction.civilservice.gov.uk/policy-store/writing-about-data https://www.nngroup.com/articles/web-writing-show-numbers-as-numerals/
- Plain language for experts too. https://www.nngroup.com/articles/plain-language-experts/
- Define terms/acronyms at first use; internal names differ from reader's. https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-language/ https://learn.microsoft.com/en-us/style-guide/acronyms
- Active voice. https://digital.gov/guides/plain-language/writing
- Shipped facts apart from plans; date time-stamped content. https://developers.google.com/style/timeless-documentation https://developers.google.com/style/future
- What's-new variant: summary blurb; new / enhanced / fixed; say exactly what changed. https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/change-notes/
- Readability formulas unreliable; test with readers. https://centerforplainlanguage.org/most-readability-formulas-outdated/ https://digital.gov/guides/plain-language/test
- ISO 24495-1 principles: relevant, findable, understandable, usable. https://www.iplfederation.org/iso-standard/
- Minimalism (Carroll): anchor in task domain; support reading to locate. https://everypageispageone.com/2013/07/02/what-is-minimalism
- Length guidance conflicts: sentences 15-20 words (NN/g) vs split >25 (GOV.UK); paragraphs ≤5 sentences (GOV.UK). ~50-150 words per section (inference).
- Section template (sources + inference): outcome heading; one-sentence point; lead-in; cropped screenshot with 3-5 numbered callouts; matching numbered list; worked example where a number appears; source and as-of date; "not yet available" kept apart.
- Front matter: title in reader's words; date and product version; audience/purpose; outcomes; contents; about the screenshots (data source, as-of, anonymised or not); glossary of used terms; confidentiality per org policy.
- Leave out of presented copy: presenter notes, known bugs, ticket codes, backend detail (judgement + GOV.UK jargon advice).

## Screenshots and annotations
- Text must stand alone; no value only in the image. https://learn.microsoft.com/en-us/style-guide/accessibility/graphics-design-media https://www.mongodb.com/docs/meta/style-guide/screenshots/screenshot-guidelines/ https://www.nngroup.com/articles/help-and-documentation/
- Screenshot only when the screen is the point (feature, results, complex screen). https://experienceleague.adobe.com/en/docs/authoring-guide/using/style-guide/screenshots
- Crop to relevant region with enough context to locate it. https://developers.google.com/style/images https://docs.gitlab.com/development/documentation/styleguide/
- Orientation shot then crops; breadcrumb for standalone shots (Adobe).
- Simplified UI (grey out irrelevant parts) — TechSmith, vendor source. https://assets.techsmith.com/Docs/TechSmith-Ultimate-Guide-to-Simplifed-User-Interface-Graphics.pdf
- Red Hat: avoid screenshots (accessibility, localization). https://redhat-documentation.github.io/supplementary-style-guide/ — justified here because the screenshot stands in for the product.
- Annotate minimally; numbered markers + numbered list in text (Google); shape varies by source (GitLab arrows, Adobe rounded boxes, Apple text labels with lines). One fixed style.
- Marks ≥3:1 contrast against adjacent colours. https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- Never "the red box"/"on the right" alone; name the UI label. https://www.w3.org/WAI/WCAG22/Understanding/sensory-characteristics.html
- Colour plus number plus legend satisfies WCAG 1.4.1. https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html
- One capture setup (OS, browser, theme, window, zoom); light theme. Google, GitLab, Adobe, https://docs.digitalocean.com/style/pdocs/screenshots/
- Content area only: no browser chrome, cursor, tooltips, toasts, hover states (DigitalOcean; Adobe uses cursor as pointer).
- Capture at 2x, place at 1x width; never upscale. Google.
- Realistic fake data; "do not show customer data" (Adobe); check tab titles/breadcrumbs too. Redact with solid fill, flatten; blur reversible (Google; GitLab allows blur as last resort). Playwright `mask`. https://playwright.dev/docs/api/class-page#page-screenshot
- Lead-in sentence before image; explain numbered items after; no "image above". Caption style: Google "Figure N. Sentence." vs Apple title-style — pick one.
- Alt text: purpose not pixels, ≤150 chars; caption and alt text must not repeat. https://learn.microsoft.com/en-us/style-guide/accessibility/alternative-text ; complex screens: short alt + long description in text https://www.w3.org/WAI/tutorials/images/complex/
- No images of text for tables/values. https://www.w3.org/WAI/WCAG22/Understanding/images-of-text.html
- Keep current: scripted capture (animations disabled, caret hidden, mask, style), descriptive file names with version (GitLab), recapture when labels/menus/layout change (DigitalOcean).
- TechSmith Value of Visuals (vendor): 67% performed better with annotated screenshots. https://assets.techsmith.com/resources/Value-of-Visuals.pdf

## Word / .docx
- Built-in Title/Heading styles, no skipped levels (navigation pane, TOC). https://support.microsoft.com/topic/9c57ee44-bb48-40e3-aad4-7647fc1dba51 https://support.microsoft.com/en-us/office/rules-for-the-accessibility-checker-651e08f2-0fc3-4e10-aaca-74b4a67101c1
- Alt text on every image; tables with header rows, no merged cells; title/version/date also in body (headers skipped by screen readers); Title document property; inline images.
- Inline PNG; ~1400-1600 px wide for 6.5 in text width (~220-250 ppi, inference); Word default 220 ppi; High fidelity avoids recompression. https://support.microsoft.com/en-US/Office/graphics-visuals/change-the-default-resolution-for-inserting-pictures-in-office
- Landscape section for wide screenshots. Captions via SEQ Figure; keep-with-next on image paragraph. https://support.microsoft.com/en-us/word/add-format-or-delete-captions-in-word
- Styles not direct formatting; template header/footer (title, version, date, PAGE, confidentiality). Purview sensitivity labels write their own marking — don't duplicate.
- Generator: docx-js 9.11.0 recommended (altText + decorative, SequentialIdentifier captions, TableOfContents with cachedEntries, tableHeader, keepNext, landscape per section, PageNumber, title). python-docx lacks alt text/fields without raw XML. pandoc needs Lua filter for landscape; not installed.
- TOC: use pre-filled/cached entries; updateFields:true triggers a confusing prompt in Word.
- PDF: LibreOffice `soffice --headless --convert-to pdf` (doesn't refresh TOC; font substitution; fails if another instance runs). docx2pdf needs Word.
- Arial safest font for Word + LibreOffice.
- Annotated screenshots: Playwright bounding boxes → Pillow (ImageDraw.circle ≥10.4, rounded_rectangle, text anchor "mm" with TTF), keep clean originals for re-annotation. No mature library.
