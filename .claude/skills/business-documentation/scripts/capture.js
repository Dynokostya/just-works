// Shared capture library for business-documentation screenshots.
// A per-document capture script requires this file by absolute path, drives the app,
// and calls shot() to write a clean PNG plus a <name>.marks.json (see references/content-spec.md).
// All boxes are { x, y, w, h } and all points { x, y }, in viewport CSS px.
// Playwright is installed in ~/.cache/business-documentation (setup in SKILL.md).
const fs = require('fs');
const os = require('os');
const path = require('path');
const { chromium } = require(require.resolve('playwright', { paths: [path.join(os.homedir(), '.cache', 'business-documentation')] }));

/** Launch Chromium with a tall viewport at the given device scale; reuses storageState when the file exists. */
async function launch({ width = 1920, height = 2400, scale = 2, colorScheme = 'light', storageState } = {}) {
  const browser = await chromium.launch();
  const opts = { viewport: { width, height }, deviceScaleFactor: scale, colorScheme };
  if (storageState && fs.existsSync(storageState)) opts.storageState = storageState;
  const context = await browser.newContext(opts);
  const page = await context.newPage();
  return { browser, context, page };
}

/** Save cookies and localStorage to a file so the next launch skips login. */
async function saveState(context, file) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  await context.storageState({ path: file });
}

/**
 * Wait up to 10 s for network idle, then a fixed delay for client-side rendering.
 * An app that uses long polling never goes idle, so running out of time only logs a warning.
 */
async function settle(page, ms = 3000) {
  await page.waitForLoadState('networkidle', { timeout: 10000 })
    .catch(() => console.log('  WARN settle: the network was not idle within 10 s; check that the shot shows loaded data'));
  await page.waitForTimeout(ms);
}

/** Move the mouse to the bottom-right corner of the viewport so no hover state or tooltip shows. */
async function park(page) {
  const { width, height } = page.viewportSize();
  await page.mouse.move(width - 5, height - 5);
}

// Runs in the page. Finds the element whose normalized innerText matches `text`, then either
// returns its box (op 'box', climbing to an ancestor of at least minH x minW when minH is set)
// or scrolls it into view and nudges its scroll container by `offset` (op 'scroll').
function pageFind({ text, scope, mode, pick, minH, minW, op, block, offset }) {
  const norm = s => (s || '').replace(/\s+/g, ' ').trim().toLowerCase();
  const root = scope ? document.querySelector(scope) : document;
  if (!root) return null;
  const q = norm(text);
  const box = el => { const r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; };
  let best = null, bestEl = null;
  for (const el of root.querySelectorAll('*')) {
    const c = box(el);
    if (!c.w || !c.h) continue;
    const t = norm(el.innerText);
    if (!t) continue;
    const ok = mode === 'starts' ? t.startsWith(q) : mode === 'has' ? t.includes(q) : t === q;
    if (!ok) continue;
    const area = c.w * c.h, bestArea = best ? best.w * best.h : Infinity;
    const better = pick === 'top'
      ? !best || c.y < best.y - 2 || (Math.abs(c.y - best.y) <= 2 && area < bestArea)
      : area < bestArea;
    if (better) { best = c; bestEl = el; }
  }
  if (!bestEl) return null;
  if (op === 'scroll') {
    bestEl.scrollIntoView({ block, behavior: 'instant' });
    let sc = bestEl.parentElement;
    while (sc && !(sc.scrollHeight > sc.clientHeight + 10 && /(auto|scroll)/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
    if (offset) (sc || document.scrollingElement).scrollBy({ top: offset, behavior: 'instant' });
    return true;
  }
  if (minH) {
    for (let el = bestEl; el && el !== document.documentElement; el = el.parentElement) {
      const r = box(el);
      if (r.h >= minH && r.w >= minW) return r;
    }
  }
  return best;
}

/**
 * Find an element by visible text (case-insensitive, whitespace collapsed) and return its box or null.
 * mode: 'eq' exact | 'starts' prefix | 'has' substring. pick: 'small' smallest area | 'top' topmost, ties by area.
 * scope: CSS selector to search within. minH/minW: climb to the nearest ancestor at least that size (a card).
 */
function find(page, text, { scope = null, mode = 'eq', pick = 'small', minH = 0, minW = 0 } = {}) {
  return page.evaluate(pageFind, { text, scope, mode, pick, minH, minW, op: 'box' });
}

/** Box of the first element matching a CSS selector, or null. */
function rect(page, selector) {
  return page.evaluate(s => {
    const e = document.querySelector(s);
    if (!e) return null;
    const r = e.getBoundingClientRect();
    return { x: r.left, y: r.top, w: r.width, h: r.height };
  }, selector);
}

/**
 * Header boxes of the first visible table whose header row contains tableHint, keyed by
 * header text lower-cased with whitespace collapsed. Covers every th in the thead (or that row).
 * Returns {} and logs a warning when no table matches, so lookups yield undefined markers.
 */
async function headers(page, tableHint) {
  const map = await page.evaluate(hint => {
    const norm = s => (s || '').replace(/\s+/g, ' ').trim().toLowerCase();
    const q = norm(hint);
    for (const tr of document.querySelectorAll('tr')) {
      if (!tr.querySelector('th') || !tr.getBoundingClientRect().width || !norm(tr.innerText).includes(q)) continue;
      const table = tr.closest('table');
      const cells = (table && table.tHead) ? table.tHead.querySelectorAll('th') : tr.querySelectorAll('th');
      const out = {};
      for (const th of cells) {
        const r = th.getBoundingClientRect(), k = norm(th.innerText);
        if (r.width && k && !(k in out)) out[k] = { x: r.left, y: r.top, w: r.width, h: r.height };
      }
      return out;
    }
    return null;
  }, tableHint);
  if (!map) console.log(`  WARN headers: no table header row contains "${tableHint}"`);
  return map || {};
}

/** Top-left corner of a box, plus an offset. */
const corner = (r, dx = 0, dy = 0) => (r ? { x: r.x + dx, y: r.y + dy } : null);
/** Top-right corner of a box, plus an offset; for cards whose label starts at the top-left. */
const topRight = (r, dx = 0, dy = 0) => (r ? { x: r.x + r.w + dx, y: r.y + dy } : null);
/** Horizontal centre, `gap` px above the box. */
const above = (r, gap = 14) => (r ? { x: r.x + r.w / 2, y: r.y - gap } : null);
/** `gap` px right of the box, vertically centred. */
const rightOf = (r, gap = 16) => (r ? { x: r.x + r.w + gap, y: r.y + r.h / 2 } : null);
/** `gap` px left of the box, vertically centred. */
const leftOf = (r, gap = 16) => (r ? { x: r.x - gap, y: r.y + r.h / 2 } : null);
/** Centre of the box. */
const center = r => (r ? { x: r.x + r.w / 2, y: r.y + r.h / 2 } : null);

/**
 * Scroll the element found by text into view, then scroll its nearest scrollable ancestor
 * (or the document) by `offset` px; negative leaves room above. Returns false when not found.
 */
async function scrollTo(page, text, { block = 'start', offset = 0, scope = null, mode = 'eq' } = {}) {
  const ok = await page.evaluate(pageFind, { text, scope, mode, pick: 'small', minH: 0, minW: 0, op: 'scroll', block, offset });
  if (!ok) console.log(`  WARN scrollTo: "${text}" not found`);
  await page.waitForTimeout(500);
  return !!ok;
}

/**
 * Save <dir>/<name>.png (the clip, in viewport CSS px) and <dir>/<name>.marks.json.
 * markers: [[n, point]]; a null point is skipped with a warning. boxes: viewport boxes to outline.
 * mask: Playwright locators painted over (for example personal data).
 * display: percent of the document's text width the image is shown at, so annotate.py sizes markers for it.
 */
async function shot(page, { dir, name, clip, markers = [], boxes = [], mask = [], display = 100 }) {
  const vp = page.viewportSize();
  const x = Math.max(0, Math.round(clip.x)), y = Math.max(0, Math.round(clip.y));
  const c = {
    x, y,
    width: Math.min(Math.round(clip.width), vp.width - x),
    height: Math.min(Math.round(clip.height), vp.height - y),
  };
  if (c.width <= 0 || c.height <= 0) throw new Error(`shot ${name}: empty clip ${JSON.stringify(clip)}`);
  const rel = (v, o) => Math.round(v - o);
  const ms = [];
  for (const [n, pt] of markers) {
    if (!pt) { console.log(`  WARN ${name}: marker ${n} has no point, skipped`); continue; }
    ms.push({ n, x: rel(pt.x, c.x), y: rel(pt.y, c.y) });
  }
  const bs = [];
  boxes.forEach((b, i) => {
    if (!b) { console.log(`  WARN ${name}: box ${i} is missing, skipped`); return; }
    // Cut the box to the clip, so a row that runs past the crop is outlined only where it shows.
    const x0 = Math.max(b.x, c.x + 2), y0 = Math.max(b.y, c.y + 2);
    const x1 = Math.min(b.x + b.w, c.x + c.width - 2), y1 = Math.min(b.y + b.h, c.y + c.height - 2);
    if (x1 <= x0 || y1 <= y0) { console.log(`  WARN ${name}: box ${i} is outside the clip, skipped`); return; }
    bs.push({ x: rel(x0, c.x), y: rel(y0, c.y), w: Math.round(x1 - x0), h: Math.round(y1 - y0) });
  });
  fs.mkdirSync(dir, { recursive: true });
  await page.screenshot({
    path: path.join(dir, `${name}.png`), clip: c,
    animations: 'disabled', caret: 'hide', mask, maskColor: '#1f2937',
  });
  const scale = await page.evaluate(() => window.devicePixelRatio);
  const marks = { scale, width: c.width, height: c.height, display, markers: ms, boxes: bs };
  fs.writeFileSync(path.join(dir, `${name}.marks.json`), JSON.stringify(marks, null, 2) + '\n');
  console.log(`shot ${name} ${JSON.stringify(c)} markers: ${ms.map(m => `${m.n}@${m.x},${m.y}`).join(' ') || 'none'}`);
}

/** Box of the first visible table row whose text starts with rowText, for a highlight box; null if none. */
function outlineRow(page, rowText) {
  return page.evaluate(t => {
    const norm = s => (s || '').replace(/\s+/g, ' ').trim().toLowerCase();
    const q = norm(t);
    for (const tr of document.querySelectorAll('tr')) {
      const r = tr.getBoundingClientRect();
      if (r.width && r.height && norm(tr.innerText).startsWith(q)) return { x: r.left, y: r.top, w: r.width, h: r.height };
    }
    return null;
  }, rowText);
}

module.exports = {
  launch, saveState, settle, park, find, rect, headers,
  corner, topRight, above, rightOf, leftOf, center, scrollTo, shot, outlineRow,
};
