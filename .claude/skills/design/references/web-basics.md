# Web basics

These rules keep a web page usable with a keyboard, a screen reader, zoom and the browser's own features. Everything the design skill builds meets them, and a review checks them first, because a page that breaks them fails people whatever it looks like. Zoom and touch input are in `references/mobile-feel.md`, and reduced motion is in `references/motion.md`.

## Rules

- **Real controls.** An action is a `<button>`, and navigation is an `<a href>`. A `div` or `span` with a click handler cannot be reached with Tab, and screen readers do not announce it as a control.
- **Visible focus.** Each control and link gets a `:focus-visible` outline drawn in the product's own colors. Removing the outline with nothing in its place hides where a keyboard user is. Wherever hover has a style, focus gets one too.
- **Names.** Every control has an accessible name: its visible text, or `aria-label` on a button that shows only an icon. Every content image has alt text; a decorative one has `alt=""`.
- **Contrast.** Body text has a contrast ratio of at least 4.5:1, and large text and icons that carry meaning at least 3:1, in light and dark themes. Color is never the only signal: pair it with text, an icon or a shape.
- **URLs.** Pressing Back in the browser lands on the view the user came from. Any filter, tab, search term or page number that someone would share or reload is kept in the URL, and opening a link in a new tab works.
- **Content without scripts.** Content is visible in its resting state. An element that starts at `opacity: 0` until a script reveals it stays blank if the script errors or loads slowly. Animate from the visible state with `@starting-style`, or hide the element only under a class that the script adds first.
- **Widths.** Nothing scrolls sideways at 375 px wide. At 1920 px the content width is capped and the side margins grow.
- **Forms.** Every field has a visible label; a placeholder is not a label. Fields have the right `type`, `inputmode` and `autocomplete`, errors appear in words next to their field, and what the user typed stays after an error.
- **Platform elements first.** Use `<dialog>` for dialogs, the `popover` attribute for menus and popovers, `<details>` for disclosure, and `<select>`, radio buttons, checkboxes and `<input type="date">` before a custom picker, unless the project already has an accessible component for the job.

## Release blockers

Any one of these makes a screen not ready, however good the rest is:

- A control that lacks an accessible name, or that shows no focus.
- A control that works with the mouse and not with the keyboard.
- Content that gets cut off on a 320 px wide screen, at 200% zoom or with the biggest text setting, or a fixed bar that hides the field being edited.
- Information that only color conveys.
- An action that destroys data with no undo and no confirmation.
- An error the user cannot recover from, or a shortened value the user has no way to read in full.
- An empty state displayed after a request failed, or a success message for a form that sent nothing.

## Checking a page

Check the running page when you can. When you review from code only, say so in the report.

1. Screenshot each page in scope at 375, 768, 1280 and 1920 px wide, in the light and dark themes, and with reduced motion. In Playwright, set `colorScheme: 'dark'` and `reducedMotion: 'reduce'` on the context.
2. Zoom to 200% and check that nothing overlaps or disappears.
3. Press Tab from the address bar through the whole page. Every stop is visible and follows the reading order, Enter and Space activate the focused control, and Escape closes whatever opened.
4. Use Lighthouse or the accessibility panel in the browser's developer tools to find low contrast and controls without names. These tools find the minimum, not quality.

These rules adapt ideas from [unslop-anything](https://github.com/erkamyaman/unslop-anything) (MIT license) in their own words.
