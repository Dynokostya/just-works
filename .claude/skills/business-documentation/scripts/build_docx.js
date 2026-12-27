#!/usr/bin/env node
// Builds a Word walkthrough from a doc.json content file (format: ../references/content-spec.md).
// Usage: node build_docx.js <path/to/doc.json> [--out <file.docx>]
// docx-js is installed in ~/.cache/business-documentation (setup in SKILL.md).
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');
const {
  AlignmentType, BorderStyle, ColumnBreak, Document, Footer, Header, HeadingLevel, ImageRun, LevelFormat,
  LevelSuffix, Packer, PageBreak, PageNumber, PageOrientation, Paragraph, SectionType, ShadingType, SimpleField,
  Tab, TabStopType, Table, TableCell, TableLayoutType, TableRow, TextRun, WidthType,
} = require(require.resolve('docx', { paths: [path.join(os.homedir(), '.cache', 'business-documentation')] }));

const C = { ink: '0F1B33', muted: '56657D', accent: '0A8FB0', accentSoft: 'E3F4F9', mark: 'D6336C', line: 'D9E1EC', soft: 'F3F6FA', white: 'FFFFFF' };
const A4 = { w: 11906, h: 16838 }; // twips
const MARGIN = 850; // 15 mm
const COL_GAP = 400; // 7 mm between columns
const TWIPS_PER_PX = 15; // docx-js image sizes are pixels at 96 dpi

function fail(msg) {
  console.error(`build_docx: ${msg}`);
  process.exit(1);
}

function req(obj, key, at) {
  const v = obj == null ? undefined : obj[key];
  if (v == null || (typeof v === 'string' && v.trim() === '') || (Array.isArray(v) && v.length === 0)) fail(`${at}${key} is required`);
  return v;
}

function reqArray(obj, key, at) {
  if (!Array.isArray(req(obj, key, at))) fail(`${at}${key} must be an array`);
  return obj[key];
}

const plain = (s) => String(s).replace(/\*\*([^*]+)\*\*|\*([^*]+)\*/g, '$1$2');

// Splits **bold** and *italic* marks into runs; `base` adds run formatting to every run.
function runs(text, base = {}) {
  return String(text).split(/(\*\*[^*]+\*\*|\*[^*]+\*)/).filter(Boolean).map((part) => {
    if (/^\*\*[^*]+\*\*$/.test(part)) return new TextRun({ ...base, text: part.slice(2, -2), bold: true });
    if (/^\*[^*]+\*$/.test(part)) return new TextRun({ ...base, text: part.slice(1, -1), italics: true });
    return new TextRun({ ...base, text: part });
  });
}

// The first paragraph of a column gets no space before: Word leaves that space in the previous column
// and LibreOffice applies it at the column top, so only zero lines the columns up in both.
let colTop = false;
function P(opts) {
  if (!colTop) return new Paragraph(opts);
  colTop = false;
  return new Paragraph({ ...opts, spacing: { ...opts.spacing, before: 0 } });
}

const para = (style, text) => P({ style, children: runs(text) });
const spacer = () => new Paragraph({ style: 'Spacer' });
// An empty title ("") keeps the label's height without a heading, so a list continued in the next column lines up.
const label = (text) => (text === '' ? P({ style: 'LabelGap' }) : P({ heading: HeadingLevel.HEADING_2, children: runs(text) }));

// Two tables with nothing between them merge into one in Word, so a spacer goes between.
function pusher(arr) {
  return (el) => {
    if (el instanceof Table && arr[arr.length - 1] instanceof Table) arr.push(spacer());
    arr.push(el);
  };
}

const line = { style: BorderStyle.SINGLE, size: 4, color: C.line };
const none = { style: BorderStyle.NONE, size: 0, color: 'auto' };

function cell(text, width, o = {}) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    shading: o.fill ? { type: ShadingType.CLEAR, fill: o.fill, color: 'auto' } : undefined,
    borders: o.topRule ? { top: { style: BorderStyle.SINGLE, size: 8, color: C.ink } } : undefined,
    children: [new Paragraph({
      style: o.style || 'TableText',
      alignment: o.align === 'right' ? AlignmentType.RIGHT : AlignmentType.LEFT,
      children: runs(text, o.bold ? { bold: true } : {}),
    })],
  });
}

function grid(widths, rows, borders) {
  return new Table({
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: widths,
    layout: TableLayoutType.FIXED,
    borders: borders || { top: line, bottom: line, insideHorizontal: line, left: none, right: none, insideVertical: none },
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    rows,
  });
}

// Column widths in proportion to the longest text in each column, clamped so no column starves.
function colWidths(rows, total) {
  const w = rows[0].map((_, j) => Math.min(40, Math.max(4, ...rows.map((r) => plain(r[j]).length))));
  const sum = w.reduce((a, b) => a + b, 0);
  return w.map((x) => Math.floor((total * x) / sum));
}

function dataTable(t, at, width) {
  const header = reqArray(t, 'header', at);
  const rows = reqArray(t, 'rows', at);
  rows.forEach((r, i) => {
    if (!Array.isArray(r) || r.length !== header.length) fail(`${at}rows[${i}] must have ${header.length} cells, like header`);
  });
  const align = t.align || [];
  const hl = new Set(t.highlightRows || []);
  const last = rows.length - 1;
  const widths = colWidths([header, ...rows], width);
  const row = (cells, o) => new TableRow({
    tableHeader: o.header,
    cantSplit: true,
    children: cells.map((c, j) => cell(c, widths[j], { ...o, align: align[j] })),
  });
  return grid(widths, [
    row(header, { header: true, fill: C.accentSoft, bold: true }),
    ...rows.map((r, i) => row(r, {
      fill: hl.has(i) ? C.accentSoft : undefined,
      bold: t.totalRow && i === last,
      topRule: t.totalRow && i === last,
    })),
  ]);
}

function pngSize(file, at) {
  const b = fs.readFileSync(file);
  if (b.length < 24 || b.readUInt32BE(0) !== 0x89504e47 || b.toString('ascii', 12, 16) !== 'IHDR') fail(`${at}src is not a PNG file: ${file}`);
  return { data: b, w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

function image(b, at, ctx, width) {
  const file = path.resolve(ctx.dir, req(b, 'src', at));
  if (!fs.existsSync(file)) fail(`${at}src: image file not found: ${file}`);
  const alt = req(b, 'alt', at);
  const pct = b.width == null || b.width === 'full' ? 100 : b.width === 'half' ? 50 : Number(b.width);
  if (!(pct >= 10 && pct <= 100)) fail(`${at}width must be "full", "half" or a number from 10 to 100`);
  const png = pngSize(file, at);
  let w = (width * pct) / 100 / TWIPS_PER_PX;
  let h = (w * png.h) / png.w;
  const maxH = (ctx.textH * 0.7) / TWIPS_PER_PX;
  if (h > maxH) [w, h] = [(w * maxH) / h, maxH];
  const out = [P({
    style: 'Figure',
    children: [new ImageRun({
      type: 'png',
      data: png.data,
      transformation: { width: Math.floor(w), height: Math.floor(h) },
      altText: { name: path.basename(file), title: plain(b.caption || path.basename(file)), description: alt },
      outline: { type: 'solidFill', solidFillType: 'rgb', value: C.line, width: 9525 },
    })],
  })];
  if (b.caption) {
    ctx.figures += 1;
    // SequentialIdentifier is written dirty, which makes Word ask to update fields on open;
    // a SEQ field with its number cached shows the same number without the prompt.
    out.push(new Paragraph({
      style: 'Caption',
      children: [new TextRun('Figure '), new SimpleField('SEQ Figure \\* ARABIC', String(ctx.figures)), new TextRun('. '), ...runs(b.caption)],
    }));
  }
  return out;
}

function legend(b, at, ctx) {
  const start = b.start == null ? 1 : b.start;
  if (!Number.isInteger(start) || start < 1) fail(`${at}start must be a whole number, 1 or more`);
  const head = label(b.title == null ? 'On the screen' : b.title);
  // Every legend is a list of its own (one instance each), numbered from `start`: docx-js takes an
  // instance's first number from its numbering reference, so there is one reference per start value.
  ctx.legendStarts.add(start);
  ctx.legends += 1;
  const items = reqArray(b, 'items', at).map((t) => P({
    numbering: { reference: `legend-${start}`, level: 0, instance: ctx.legends },
    children: runs(t),
  }));
  return [head, ...items];
}

function bullets(b, at) {
  const head = b.title == null ? [] : [label(b.title)];
  return [...head, ...reqArray(b, 'items', at).map((t) => P({ numbering: { reference: 'bullet', level: 0 }, children: runs(t) }))];
}

function flow(b, at, ctx, width) {
  const nodes = reqArray(b, 'nodes', at);
  nodes.forEach((n, i) => req(n, 'title', `${at}nodes[${i}].`));
  const w = Math.floor(width / nodes.length);
  const box = { style: BorderStyle.SINGLE, size: 6, color: C.line };
  return [grid(nodes.map(() => w), [
    new TableRow({
      tableHeader: true,
      cantSplit: true,
      children: nodes.map((n, i) => cell(n.title + (i < nodes.length - 1 ? ' →' : ''), w, { fill: C.accentSoft, bold: true })),
    }),
    new TableRow({ cantSplit: true, children: nodes.map((n) => cell(n.text || '', w, { style: 'FlowText' })) }),
  ], { top: box, bottom: box, left: box, right: box, insideHorizontal: box, insideVertical: box })];
}

const RENDER = {
  paragraph: (b, at) => [P({ children: runs(req(b, 'text', at)) })],
  image,
  legend,
  bullets,
  table: (b, at, ctx, width) => [...(b.title == null ? [] : [label(b.title)]), dataTable(b, at, width)],
  flow,
  note: (b, at) => [para('Note', req(b, 'text', at))],
  pagebreak: () => [P({ children: [new PageBreak()] })],
};

// `at` is the JSON path of the block array, used in error messages.
function renderBlocks(blocks, at, ctx, width, push) {
  blocks.forEach((b, i) => {
    const p = `${at}[${i}].`;
    if (b && b.type === 'columns') return columns(b, p, ctx, width);
    const fn = RENDER[b && b.type];
    if (!fn) fail(`${p}type "${b && b.type}" is not a known block type`);
    fn(b, p, ctx, width).forEach(push);
    colTop = false; // a block that starts with a table leaves the flag unused
  });
}

function newSection(ctx, props) {
  if (ctx.sec.children.length) ctx.sections.push(ctx.sec);
  ctx.sec = { children: [], ...props };
}

// A continuous section with N columns, a ColumnBreak before each column after the first,
// then a continuous single-column section. Every section gets the header and footer (see main).
function multiColumn(parts, ctx) {
  newSection(ctx, { type: SectionType.CONTINUOUS, column: { count: parts.length, space: COL_GAP, equalWidth: true } });
  parts.forEach((part, j) => {
    // LibreOffice gives a break-only paragraph a full line in the next column, so the break goes
    // at the start of the column's first paragraph when there is one.
    if (j && part[0] instanceof Paragraph) part[0].addRunToFront(new ColumnBreak());
    else if (j) ctx.sec.children.push(new Paragraph({ style: 'Spacer', children: [new ColumnBreak()] }));
    part.forEach(pusher(ctx.sec.children));
  });
  newSection(ctx, { type: SectionType.CONTINUOUS, column: { count: 1 } });
}

const colWidth = (ctx, n) => Math.floor((ctx.textW - COL_GAP * (n - 1)) / n);

function columns(b, at, ctx, width) {
  if (width !== ctx.textW) fail(`${at}columns cannot be nested inside columns`);
  const cols = reqArray(b, 'columns', at);
  if (cols.length < 2 || cols.length > 3) fail(`${at}columns must hold 2 or 3 block arrays`);
  const cw = colWidth(ctx, cols.length);
  const parts = cols.map((blocks, j) => {
    if (!Array.isArray(blocks)) fail(`${at}columns[${j}] must be an array of blocks`);
    const arr = [];
    colTop = true;
    renderBlocks(blocks, `${at}columns[${j}]`, ctx, cw, pusher(arr));
    return arr;
  });
  multiColumn(parts, ctx);
}

function cover(doc, ctx) {
  const push = (el) => pusher(ctx.sec.children)(el);
  if (doc.kicker) push(para('Kicker', doc.kicker));
  push(new Paragraph({ heading: HeadingLevel.TITLE, children: runs(doc.title) }));
  push(para('Meta', [`Version ${doc.version}`, doc.date, doc.confidentiality].filter(Boolean).join(' · ')));

  // Landscape covers put the contents in a second column, as the walkthrough's sections do with legends.
  const twoCol = ctx.landscape && doc.contents;
  const w = twoCol ? colWidth(ctx, 2) : ctx.textW;
  colTop = twoCol;
  const left = doc.intro.map((t) => para('Intro', t));
  if (doc.terms && doc.terms.length) {
    const rows = doc.terms.map((t, i) => [`**${req(t, 'term', `terms[${i}].`)}**`, req(t, 'definition', `terms[${i}].`)]);
    left.push(para('CoverHeading', 'Terms'), dataTable({ header: ['Term', 'Meaning'], rows }, 'terms.', w));
  }
  if (doc.about_screenshots) left.push(para('Note', doc.about_screenshots));

  const right = [];
  if (doc.contents) {
    const seen = new Set();
    const rows = [];
    for (const s of doc.sections) {
      if (seen.has(String(s.id))) continue;
      seen.add(String(s.id));
      rows.push([`**${s.id}**`, s.title, s.where || '']);
    }
    colTop = twoCol;
    right.push(para('CoverHeading', 'Contents'), dataTable({ header: ['#', 'Section', 'Where in the app'], rows }, 'contents.', w));
  }
  if (twoCol) multiColumn([left, right], ctx);
  else [...left, ...right].forEach(push);
}

function section(s, at, ctx) {
  const push = (el) => pusher(ctx.sec.children)(el);
  push(new Paragraph({
    heading: HeadingLevel.HEADING_1,
    pageBreakBefore: !s.continue,
    spacing: s.continue ? { before: 360 } : undefined,
    children: [
      new TextRun({ text: ` ${s.id} `, color: C.white, shading: { type: ShadingType.CLEAR, fill: C.accent, color: 'auto' } }),
      new TextRun('  '),
      ...runs(s.title),
    ],
  }));
  if (s.where) push(para('Where', s.where));
  if (s.lead) push(para('Lead', s.lead));
  renderBlocks(s.blocks, `${at}blocks`, ctx, ctx.textW, push);
}

function styles(language) {
  const ps = (id, name, run, paragraph, basedOn = 'Normal') => ({ id, name, basedOn, next: 'Normal', quickFormat: true, run, paragraph });
  const labelRun = { size: 16, bold: true, color: C.accent, allCaps: true, characterSpacing: 16 };
  const labelSpacing = { before: 200, after: 60 };
  return {
    default: {
      document: {
        run: { font: 'Arial', size: 20, color: C.ink, language: language && { value: language, eastAsia: language } },
        paragraph: { spacing: { after: 100, line: 276 } },
      },
      title: { run: { size: 56, bold: true, color: C.ink }, paragraph: { spacing: { after: 80 } } },
      heading1: {
        run: { size: 32, bold: true, color: C.ink },
        paragraph: {
          outlineLevel: 0, keepNext: true, keepLines: true, spacing: { before: 0, after: 80 },
          border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: C.accent, space: 4 } },
        },
      },
      heading2: { run: labelRun, paragraph: { outlineLevel: 1, keepNext: true, spacing: labelSpacing } },
      listParagraph: { paragraph: { spacing: { after: 60 } } },
    },
    paragraphStyles: [
      ps('CoverHeading', 'Cover Heading', { size: 22 }, { spacing: { before: 240, after: 80 }, border: { bottom: { style: BorderStyle.NIL } } }, 'Heading1'),
      ps('Kicker', 'Kicker', { size: 18, bold: true, color: C.accent, allCaps: true, characterSpacing: 24 }, { spacing: { after: 60 } }),
      ps('Meta', 'Meta', { size: 18, color: C.muted }, { spacing: { after: 200 } }),
      ps('Intro', 'Intro', { size: 24 }, { spacing: { after: 160, line: 300 } }),
      ps('Where', 'Where', { size: 18, color: C.muted }, { keepNext: true, spacing: { after: 80 } }),
      ps('Lead', 'Lead', { size: 22 }, { keepNext: true, spacing: { after: 160 } }),
      ps('Figure', 'Figure', {}, { keepNext: true, spacing: { before: 80, after: 40, line: 240 } }),
      ps('Caption', 'caption', { size: 17, color: C.muted }, { spacing: { after: 160 } }),
      ps('TableText', 'Table Text', { size: 18 }, { spacing: { after: 0, line: 252 } }),
      ps('FlowText', 'Flow Text', { size: 18, color: C.muted }, { spacing: { after: 0, line: 252 } }, 'TableText'),
      ps('Note', 'Note', { size: 18 }, {
        shading: { type: ShadingType.CLEAR, fill: C.soft, color: 'auto' },
        // Borders in the fill colour act as padding around the shaded box.
        border: Object.fromEntries(['top', 'bottom', 'left', 'right'].map((k) => [k, { style: BorderStyle.SINGLE, size: 4, color: C.soft, space: 6 }])),
        indent: { left: 140, right: 140 },
        spacing: { before: 200, after: 200 },
      }),
      ps('LabelGap', 'Label Gap', labelRun, { keepNext: true, spacing: labelSpacing }),
      ps('Spacer', 'Spacer', { size: 2 }, { spacing: { before: 0, after: 0, line: 20, lineRule: 'exact' } }),
      ps('Header', 'header', { size: 16, color: C.muted }, { spacing: { after: 0 } }),
      ps('Footer', 'footer', { size: 16, color: C.muted }, { spacing: { after: 0 } }),
    ],
  };
}

const numbering = (legendStarts) => ({
  config: [
    ...[...legendStarts].map((start) => ({
      reference: `legend-${start}`,
      levels: [{
        level: 0, format: LevelFormat.DECIMAL, text: '%1', start, alignment: AlignmentType.LEFT, suffix: LevelSuffix.TAB,
        style: { run: { bold: true, color: C.mark }, paragraph: { indent: { left: 360, hanging: 360 } } },
      }],
    })),
    {
      reference: 'bullet',
      levels: [{
        level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, suffix: LevelSuffix.TAB,
        style: { run: { color: C.accent }, paragraph: { indent: { left: 300, hanging: 300 } } },
      }],
    },
  ],
});

// Built fresh for every docx section: each section after a section break needs its own reference.
const header = (doc) => new Header({
  children: [para('Header', [doc.title, doc.confidentiality].filter(Boolean).join(' · '))],
});

const footer = (doc, ctx) => new Footer({
  children: [new Paragraph({
    style: 'Footer',
    tabStops: [{ type: TabStopType.RIGHT, position: ctx.textW }],
    children: [new TextRun({ children: [`${doc.date} · Version ${doc.version}`, new Tab(), 'Page ', PageNumber.CURRENT, ' of ', PageNumber.TOTAL_PAGES] })],
  })],
});

function validate(doc) {
  for (const k of ['title', 'date', 'version']) req(doc, k, '');
  reqArray(doc, 'intro', '');
  reqArray(doc, 'sections', '');
  if (doc.orientation && !['landscape', 'portrait'].includes(doc.orientation)) fail('orientation must be "landscape" or "portrait"');
  if (doc.language && !/^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$/.test(doc.language)) fail('language must be a language tag such as "en-GB"');
  if (doc.terms != null && !Array.isArray(doc.terms)) fail('terms must be an array');
  doc.sections.forEach((s, i) => {
    const at = `sections[${i}].`;
    req(s, 'id', at);
    req(s, 'title', at);
    if (!Array.isArray(s.blocks)) fail(`${at}blocks is required and must be an array`);
  });
}

function parseArgs(argv) {
  let input;
  let out;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--out') {
      out = argv[++i];
      if (!out) fail('--out needs a file path');
    } else if (!input) input = argv[i];
    else fail(`unexpected argument: ${argv[i]}`);
  }
  if (!input) fail('usage: node build_docx.js <path/to/doc.json> [--out <file.docx>]');
  return { input: path.resolve(input), out };
}

async function main() {
  const { input, out } = parseArgs(process.argv.slice(2));
  if (!fs.existsSync(input)) fail(`content file not found: ${input}`);
  let doc;
  try {
    doc = JSON.parse(fs.readFileSync(input, 'utf8'));
  } catch (e) {
    fail(`${input} is not valid JSON: ${e.message}`);
  }
  validate(doc);

  const landscape = (doc.orientation || 'landscape') === 'landscape';
  const pageW = landscape ? A4.h : A4.w;
  const pageH = landscape ? A4.w : A4.h;
  const ctx = {
    dir: path.dirname(input), landscape, textW: pageW - 2 * MARGIN, textH: pageH - 2 * MARGIN,
    figures: 0, legends: 0, legendStarts: new Set(), sections: [], sec: { children: [] },
  };

  cover(doc, ctx);
  doc.sections.forEach((s, i) => section(s, `sections[${i}].`, ctx));
  // An empty closing section after a final columns block would add a blank last page.
  if (ctx.sec.children.length) ctx.sections.push(ctx.sec);

  const page = {
    // docx-js expects portrait dimensions and swaps them for landscape.
    size: { width: A4.w, height: A4.h, orientation: landscape ? PageOrientation.LANDSCAPE : PageOrientation.PORTRAIT },
    margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN, header: 425, footer: 425 },
  };
  const document = new Document({
    title: plain(doc.title),
    subject: doc.kicker ? plain(doc.kicker) : undefined,
    description: plain(doc.intro[0]),
    creator: 'business-documentation',
    lastModifiedBy: 'business-documentation',
    styles: styles(doc.language),
    numbering: numbering(ctx.legendStarts),
    sections: ctx.sections.map((s) => ({
      properties: { page, type: s.type, column: s.column },
      headers: { default: header(doc) },
      footers: { default: footer(doc, ctx) },
      children: s.children,
    })),
  });

  const slug = plain(doc.title).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') || 'walkthrough';
  const file = out ? path.resolve(out) : path.join(ctx.dir, 'out', `${slug}.docx`);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, await Packer.toBuffer(document));
  console.log(file);
}

main().catch((e) => fail(e.stack || String(e)));
