# Generated look

This reference is the checklist for a screen that looks generic, templated or AI-made, and for every screen the design skill builds. A tell is a pattern that makes a screen look generated or untrustworthy. Check them in the order below: a wrong number or a blank error costs the user more than a gradient does, so truth and states come before looks. Motion habits are in `references/motion.md`, and the phone-specific defects are in `references/mobile-feel.md`.

## Screens that state something untrue

- An empty state shown when the request failed. "No orders yet" means the request succeeded with no rows; a failed request shows an error.
- A total or count computed from the rows loaded so far, presented as the total.
- Numbers, customer counts, quotes, ratings, logos or claims such as "trusted by 10,000 teams" that nobody supplied. Ask the user whether each is real; remove the ones that are not and list them in the report.
- Placeholder content left in: Lorem ipsum, faces from a random-avatar service, sample names, round fake amounts. Placeholder data that stays in a build is labelled as placeholder, not polished to look real.
- "Live" or "recent" on data that is cached or stale.

## States beyond the success case

Every screen that loads data has four states besides the loaded one. Look for each in the code and on screen:

- **Loading.** A skeleton in the shape of the content when that shape is known; a spinner only when it is not.
- **Empty.** Says why nothing is there and what the user can do next.
- **Error.** Gives the cause in plain words and a next step, such as Retry. "Oops! Something went wrong" gives neither.
- **Offline.** Needed when the app syncs or works offline.

An error that needs the user to do something appears next to the field or in the page, not in a toast that vanishes. A form keeps what the user typed after an error.

## The generated look

Generated screens follow one of two defaults.

**The older default** is loud: gradients in violet, indigo or from blue into pink, on the hero, the buttons or the headline itself; glow shadows; blurred color blobs behind content; translucent glass on every surface; sparkle icons, or emoji standing in for icons; the icon set's stock icons at the default size for every feature; cards nested in cards; rounded badges on labels that hold no status.

**The newer default** looks calm and is just as generic:

- Every group boxed in a white card with a thin gray outline and a faint shadow, all with the same corner radius.
- One accent color that marks nothing in particular.
- Each row and menu item led by an icon on a pale colored tile.
- Small gray capitals with wide letter spacing over every section ("Overview", "Recent activity"), and a badge above the headline ("New: AI-powered").
- One word of the headline in the accent color.
- Meta text joined with middle dots and an arrow on every link ("Learn more →").
- A muted line under every title that says the title again in other words.
- Dashboards that open with a greeting and a row of three stat cards in place of the task the user came for.
- Inter or Geist as the only font, zinc or slate grays, and a badge on every row.
- The same spacing everywhere, so nothing reads as a group, and wide empty margins that leave the content less room than the chrome.

On landing pages the same defaults take a fixed shape: a centered hero with a badge above a gradient headline, a second line restating it, a pair of buttons and a blurred shape; three feature cards with icon tiles in every section; logo walls and testimonials nobody supplied; pricing plans with the same checklist on each card; every section fading in on scroll.

To test a screen, cover the logo and the product name. If the screen would fit a bank, a gym tracker or a note-taking app just as well, it has the default look, however clean it is.

A color, typeface or motif that is the product's real brand is not a tell. When it is unclear which is brand and which is default, ask.

## Interface copy

- Hype words such as "unlock", "seamless", "supercharge" and "all in one place". Say what the product does.
- A welcome greeting in the most valuable space on the screen.
- Buttons named for the form ("Submit", "OK") where the action has a name ("Save changes", "Send invoice").
- Exclamation marks used as personality.
- Sentences that explain the page or its data to the reader, such as "The bars run in real time." Remove them unless the screen is unclear without them.

## Fixing it

Decide how much to change before the first edit:

- **Tells everywhere: colors, fonts, icons, wording and layout.** Write a direction and wait for the user to agree before editing, because a change of direction later redoes the work. The direction has five lines: what the product does and for whom; where and how people use it, which sets density and target size; two or three concrete character words ("exact, calm, a little dry"), never "clean", "modern" or "minimal", which describe every template; the one place that gets color and emphasis, chosen from the content; and one detail that only this product has.
- **A mostly designed screen with a few tells.** Fix those findings and keep the palette, type and layout.
- **A healthy screen.** Say so and leave it. Offer small refinements only if the user wants them.

Then fix in this order: tokens, shared components (including the empty and error states), then screens. On a screen, complete one pass over all of it before starting the next: spacing, color, icons, copy, type, layout, states, motion. Settle the wording before the type, since a headline's length sets how large it can be.

- Remove before adding. Most generated screens get better when boxes, colors, captions and badges go. For each fix, stop at the first step that works: delete the code, switch to a built-in HTML element, use an existing project token, fix the wrong value, and add a token or wrapper only when none of those works.
- Keep every link, form field, event handler, route, test id and analytics call. List them for the screens in scope before the first edit and check the list after the last one.
- Ask before moving a frequently used control, changing the navigation structure or changing the brand.
- Check the result against the newer default above. A fix that swaps one template for another is not a fix.
- When you can start a subagent, show it just the new screenshots and one sentence about the product, and ask which parts could belong to some other product.

Report findings as "Reviewing a screen" in `references/foundations.md` describes. Untrue information on screen is Critical.

The checklist adapts ideas from [unslop-anything](https://github.com/erkamyaman/unslop-anything) (MIT license) in its own words.
