'use strict';
// Build presentation/How_Bond_ETF_Discounts_Close.pptx for the NU Disrupt talk.
//
// Inputs (all inside presentation/):
//   build/numbers.json   every number on the slides, read from the repo at the final-results tag
//                        (python3 presentation/build/collect_numbers.py)
//   figures/*.png        charts, drawn at slide size (python3 presentation/figures/make_figures.py)
//   assets/neudisrupt_logo.jpeg
// Outputs (all inside presentation/):
//   How_Bond_ETF_Discounts_Close.pptx, speaker_notes.md, build/slide_keys.json
//
// Run:  NODE_PATH=<folder with pptxgenjs@3.12.0> PPTX_SKILL_DIR=<pptx skill folder> \
//       node presentation/build/build_deck.js
// PPTX_SKILL_DIR is optional: with it, the deck's theme colors are written by the skill's apply_theme.js.
//
// Slide order lives in one place (MAIN_IDS and GROUPS below). Every "slide N" reference in the slides
// and notes is computed from it with REF(id), so reordering slides never leaves a stale number.

const fs = require('fs');
const path = require('path');
const pptxgen = require('pptxgenjs');
const JSZip = require(require.resolve('jszip', { paths: [require.resolve('pptxgenjs')] }));

const BUILD = __dirname;
const PRES = path.dirname(BUILD);
const FIG = path.join(PRES, 'figures');
const OUT = path.join(PRES, 'How_Bond_ETF_Discounts_Close.pptx');
const NUM = JSON.parse(fs.readFileSync(path.join(BUILD, 'numbers.json'), 'utf8'));
const V = NUM.values;
const T = NUM.tables;

// ---------------------------------------------------------------- style
const FONT = 'Arial';
const C = {
  ink: '191919', ink2: '666666', white: 'FFFFFF', black: '000000', dark: '2B2B2B', light: 'F2F2F2',
  rule: 'D9D9D9', price: '257DE0', nav: 'F47230', lime: 'BAFF2A', muted: 'BDBDBD', mutedDark: 'D9D9D9',
};
const SZ = { title: 44, body: 28, sub: 24, small: 20 };
const L = 0.7;          // left margin
const W = 11.933;       // content width (13.333 - 2 x 0.7)
const R = L + W;        // right edge of the content area
const TOP_MAIN = 0.78;  // title top on main slides (below the section tracker)
const TOP_BK = 0.5;     // title top on backup slides (no tracker)
const FOOT_Y = 6.82;    // footer and slide number row
const FIG_DPI = 220;    // make_figures.py draws every chart at slide size, 220 pixels per inch
const THEME = {
  name: 'NU Disrupt Bond ETF',
  colors: { dk1: C.ink, lt1: C.white, dk2: C.black, lt2: C.light, accent1: C.price, accent2: C.nav,
            accent3: C.lime, accent4: '009AFE', accent5: C.ink2, accent6: C.muted, hlink: C.price, folHlink: C.ink2 },
};

// ---------------------------------------------------------------- slide order
const MAIN_IDS = ['title', 'question', 'data', 'quality', 'methods', 'results', 'summaries', 'conclusion', 'questions'];
const GROUPS = [
  { section: 'Backup: question and hypotheses', label: 'question and hypotheses',
    ids: ['bk_hypotheses', 'bk_prior'] },
  { section: 'Backup: data and data quality', label: 'data, data quality and the Treasury evidence',
    ids: ['bk_funds', 'bk_checks', 'bk_sd', 'bk_catchup', 'bk_docs', 'bk_tsy_split', 'bk_before_after'] },
  { section: 'Backup: methods and definitions', label: 'methods and definitions',
    ids: ['bk_definitions', 'bk_event_counts', 'bk_mean_median', 'bk_validation'] },
  { section: 'Backup: results and robustness', label: 'results and robustness',
    ids: ['bk_summary_cat', 'bk_summary_form', 'bk_robustness', 'bk_paths', 'bk_alldays', 'bk_muni', 'bk_dollar'] },
  { section: 'Backup: change log, reproducibility, limitations', label: 'change log, reproducibility and limitations',
    ids: ['bk_changelog', 'bk_repro', 'bk_limits'] },
];
const ORDER = [...MAIN_IDS, 'nav', ...GROUPS.flatMap((g) => g.ids)];
function REF(id) {
  const i = ORDER.indexOf(id);
  if (i < 0) throw new Error(`unknown slide id ${id}`);
  return i + 1;
}
const RANGE = (a, b) => (REF(a) === REF(b) ? `slide ${REF(a)}` : `slides ${REF(a)} to ${REF(b)}`);

// ---------------------------------------------------------------- bookkeeping
const SLIDES = [];
const ALT = {};          // table objectName -> alt text
let CUR = null;
function N(k) {
  if (!(k in V)) throw new Error(`missing value ${k}`);
  CUR.keys.add(k);
  return V[k].display;
}
function TB(k) {
  if (!(k in T)) throw new Error(`missing table ${k}`);
  CUR.tables.add(k);
  return T[k];
}

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.author = 'Om Patel and Maanya Jagannathan';
pres.company = 'NU Disrupt Research';
pres.title = 'Price Recovery or NAV Adjustment? How Bond ETF Discounts Close';
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };

function titlePh(h, color, y) {
  return { placeholder: { options: { name: 'title', type: 'title', x: L, y, w: W, h, fontFace: FONT,
    fontSize: SZ.title, bold: true, color, align: 'left', valign: 'top', margin: 0, lineSpacingMultiple: 0.9 }, text: '' } };
}
const slideNum = (color) => ({ x: 12.03, y: FOOT_Y, w: 0.6, h: 0.32, fontFace: FONT, fontSize: SZ.small, color, align: 'right' });

pres.defineSlideMaster({ title: 'TITLE_BLACK', background: { color: C.black } });
pres.defineSlideMaster({ title: 'CONTENT', background: { color: C.white }, objects: [titlePh(1.4, C.ink, TOP_MAIN)], slideNumber: slideNum(C.ink2) });
pres.defineSlideMaster({ title: 'CONTENT_GRAY', background: { color: C.light }, objects: [titlePh(1.4, C.ink, TOP_MAIN)], slideNumber: slideNum(C.ink2) });
pres.defineSlideMaster({ title: 'CONTENT_TALL', background: { color: C.white }, objects: [titlePh(2.05, C.ink, TOP_MAIN)], slideNumber: slideNum(C.ink2) });
pres.defineSlideMaster({ title: 'DARK_TALL', background: { color: C.dark }, objects: [titlePh(2.05, C.white, TOP_MAIN)], slideNumber: slideNum(C.muted) });
pres.defineSlideMaster({ title: 'SECTION_BLACK', background: { color: C.black }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: L, y: 1.0, w: W, h: 0.9, fontFace: FONT, fontSize: SZ.title,
    bold: true, color: C.white, align: 'left', valign: 'top', margin: 0 }, text: '' } }], slideNumber: slideNum(C.muted) });
for (const who of ['Maanya', 'Om']) {
  pres.defineSlideMaster({ title: `BACKUP_${who.toUpperCase()}`, background: { color: C.white }, objects: [
    titlePh(1.45, C.ink, TOP_BK),
    { text: { text: `Backup slide. Questions on this slide: ${who}`, options: { x: L, y: FOOT_Y, w: 9, h: 0.32,
      fontFace: FONT, fontSize: SZ.small, color: C.ink2, margin: 0, valign: 'middle' } } }],
  slideNumber: slideNum(C.ink2) });
}

function newSlide(id, master, section, meta) {
  const no = SLIDES.length + 1;
  if (ORDER[no - 1] !== id) throw new Error(`slide ${no} is ${id}, but ORDER expects ${ORDER[no - 1]}`);
  const s = pres.addSlide({ masterName: master, sectionTitle: section });
  CUR = { no, id, master, section, keys: new Set(), tables: new Set(), images: [], ...meta };
  SLIDES.push(CUR);
  return s;
}
const curly = (t) => t.replace(/'/g, '’');
function title(s, text) {
  text = curly(text);
  CUR.title = text;
  s.addText(text, { placeholder: 'title' });
}
function text(s, content, opts) {
  const c = typeof content === 'string' ? curly(content) : content.map((r) => ({ ...r, text: curly(r.text) }));
  s.addText(c, { isTextBox: true, fontFace: FONT, margin: 0, valign: 'top', color: C.ink, ...opts });
}
function pngSize(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32BE(0) !== 0x89504e47) throw new Error(`${file} is not a PNG`);
  return { w: b.readUInt32BE(16) / FIG_DPI, h: b.readUInt32BE(20) / FIG_DPI };
}
// Charts are placed at their native size, so the 24pt text drawn in make_figures.py stays 24pt.
function image(s, file, { x, y }, alt) {
  const { w, h } = pngSize(path.join(FIG, file));
  if (x + w > 13.333 + 1e-6 || y + h > 7.5 + 1e-6) throw new Error(`${file} runs off the slide`);
  CUR.images.push({ file, alt, x, y, w, h });
  s.addImage({ path: path.join(FIG, file), x, y, w, h, altText: alt });
  return { x, y, w, h };
}
// paragraphs: [{ lead, body, code, level, size, color, leadColor }]
function paras(items, { code = null, size = null, color = C.ink, leadColor = null, indent = 32 } = {}) {
  const out = [];
  items.forEach((it, i) => {
    const last = i === items.length - 1;
    const c = it.code === undefined ? code : it.code;
    const level = it.level || 0;
    const pOpts = {};
    if (c === 'number') pOpts.bullet = { type: 'number', indent };
    else if (c) pOpts.bullet = { code: c, indent };
    if (level) pOpts.indentLevel = level;
    const fs_ = it.size || size;
    const sz = fs_ ? { fontSize: fs_ } : {};
    const runs = [];
    if (it.lead) runs.push({ text: it.lead, options: { bold: true, color: it.leadColor || leadColor || it.color || color, ...sz } });
    if (it.body) runs.push({ text: it.body, options: { color: it.color || color, ...sz } });
    Object.assign(runs[0].options, pOpts);
    if (!last) runs[runs.length - 1].options.breakLine = true;
    out.push(...runs);
  });
  return out;
}
function table(s, name, head, rows, opts, alt) {
  const { x = L, y, w = W, colW, align = [], fontSize = SZ.small, rowH, bold = [], headFill = C.light, cellFill = null } = opts;
  const line = { type: 'solid', pt: 0.75, color: C.rule };
  const none = { type: 'none' };
  const cell = (t, i, o = {}) => ({ text: String(t), options: { align: align[i] || 'left', border: [none, none, line, none], ...o } });
  const hdr = head.map((h, i) => cell(h, i, { bold: true, fill: { color: headFill }, border: [line, none, line, none] }));
  const body = rows.map((r, ri) => r.map((c, i) => cell(c, i, { bold: bold.includes(ri), ...(cellFill ? { fill: { color: cellFill } } : {}) })));
  s.addTable([hdr, ...body], { x, y, w, colW, fontFace: FONT, fontSize, color: C.ink, valign: 'middle',
    margin: [0.03, 0.06, 0.03, 0.06], rowH: rowH || 0.37, objectName: name, autoPage: false });
  ALT[name] = alt;
}
function notes(s, n) {
  CUR.notes = n;
  const head = n.seconds ? `${n.presenter.toUpperCase()} (about ${n.seconds} seconds)` : `${n.presenter.toUpperCase()} answers questions on this slide`;
  const parts = [head, '', n.script.trim()];
  if (n.example) parts.push('', `Second example, if useful: ${n.example.trim()}`);
  if (n.extra) parts.push('', n.extra.trim());
  if (n.question) parts.push('', `Likely question: ${n.question.q.trim()}`, `Answer: ${n.question.a.trim()}`);
  parts.push('', `Sources: ${n.sources.join('; ')}. Every number is mapped in presentation/sources.md.`);
  s.addNotes(parts.join('\n'));
}
const words = (t) => t.trim().split(/\s+/).filter(Boolean).length;

// Section tracker on main slides 2 to 8: five labels, the current one bold on an accent-colored pill.
// Widths are the bold 20pt Arial text widths (measured with the font's own metrics) plus padding, so
// every label keeps the same position on every slide.
const TRACK = [['Question', 1.202], ['Data', 0.601], ['Methods', 1.14], ['Results', 1.002], ['Conclusion', 1.51]];
const TRACK_Y = 0.26;
const TRACK_H = 0.4;
function tracker(s, current, dark = false) {
  if (!TRACK.some(([n]) => n === current)) throw new Error(`unknown section ${current}`);
  CUR.tracker = current;
  let x = L - 0.16;
  for (const [name, tw] of TRACK) {
    const w = tw + 0.32;
    const on = name === current;
    if (on) {
      s.addShape('roundRect', { x, y: TRACK_Y, w, h: TRACK_H, rectRadius: TRACK_H / 2, fill: { color: C.lime },
        line: { color: C.lime }, objectName: `Section tracker highlight (${name})` });
    }
    text(s, name, { x, y: TRACK_Y, w, h: TRACK_H, fontSize: SZ.small, bold: on, align: 'center', valign: 'middle',
      color: on ? C.ink : (dark ? C.muted : C.ink2), objectName: `Section tracker: ${name}${on ? ' (current section)' : ''}` });
    x += w + 0.1;
  }
}

// =========================================================================================
// MAIN DECK
// =========================================================================================
const MAIN = 'Main talk';
pres.addSection({ title: MAIN });

// 1. Title -------------------------------------------------------------------------------
{
  const s = newSlide('title', 'TITLE_BLACK', MAIN, { kind: 'main' });
  CUR.title = 'Price Recovery or NAV Adjustment? How Bond ETF Discounts Close';
  s.addImage({ path: path.join(PRES, 'assets', 'neudisrupt_logo.jpeg'), x: L, y: 0.6, w: 1.8, h: 1.8,
    altText: 'NU Disrupt logo: a blue letter D with a lime green dot' });
  CUR.images.push({ file: 'assets/neudisrupt_logo.jpeg', alt: 'NU Disrupt logo' });
  text(s, [{ text: 'Price Recovery or NAV Adjustment?', options: { breakLine: true } }, { text: 'How Bond ETF Discounts Close' }],
    { x: L, y: 2.85, w: W, h: 1.5, fontSize: SZ.title, bold: true, color: C.white, lineSpacingMultiple: 0.95 });
  text(s, `Evidence from iShares Bond ETFs, ${N('sample')}`, { x: L, y: 4.45, w: W, h: 0.55, fontSize: SZ.body, color: C.muted });
  text(s, [{ text: 'Om Patel & Maanya Jagannathan', options: { breakLine: true, color: C.white } },
           { text: 'NU Disrupt Research', options: { color: C.lime, bold: true } }],
    { x: L, y: 5.5, w: W, h: 1.0, fontSize: SZ.sub, paraSpaceAfter: 4 });
  notes(s, {
    presenter: 'Om', seconds: 15,
    script: `Hi everyone, I'm Om, and this is Maanya. When a bond ETF trades below the value of the bonds it holds, does that gap close because the ETF's price recovers, or because the reported value falls? That's what we set out to answer.`,
    sources: ['spec.md section 5 (sample 2015-01-02 to 2026-11-18)'],
  });
}

// 2. Question and hypotheses -----------------------------------------------------------------
{
  const s = newSlide('question', 'CONTENT', MAIN, { kind: 'main' });
  tracker(s, 'Question');
  title(s, 'A bond ETF discount can signal a bargain, or a stale price tag');
  // example panel, left
  const PX = L, PW = 5.6, IN = PX + 0.3, IR = PX + PW - 0.3;
  s.addShape('rect', { x: PX, y: 2.2, w: PW, h: 4.55, fill: { color: C.light }, line: { color: C.light }, objectName: 'Example panel' });
  s.addShape('ellipse', { x: IN, y: 2.445, w: 0.3, h: 0.3, fill: { color: C.price }, line: { color: C.price } });
  text(s, 'ETF price', { x: IN + 0.45, y: 2.32, w: 2.6, h: 0.55, fontSize: SZ.body, valign: 'middle' });
  text(s, N('ex_price'), { x: IR - 1.5, y: 2.32, w: 1.5, h: 0.55, fontSize: SZ.body, bold: true, align: 'right', valign: 'middle' });
  s.addShape('ellipse', { x: IN, y: 2.985, w: 0.3, h: 0.3, fill: { color: C.nav }, line: { color: C.nav } });
  text(s, 'NAV', { x: IN + 0.45, y: 2.86, w: 2.6, h: 0.55, fontSize: SZ.body, valign: 'middle' });
  text(s, N('ex_nav'), { x: IR - 1.5, y: 2.86, w: 1.5, h: 0.55, fontSize: SZ.body, bold: true, align: 'right', valign: 'middle' });
  text(s, "net asset value: the reported value of the fund's bonds, per share", { x: IN + 0.45, y: 3.4, w: IR - IN - 0.45, h: 0.66, fontSize: SZ.small, color: C.ink2 });
  text(s, `Gap: ${N('ex_gap')}, a ${N('ex_gap_pct')} discount`, { x: IN, y: 4.1, w: IR - IN, h: 0.42, fontSize: SZ.sub, color: C.ink2 });
  text(s, paras([
    { lead: 'Bargain: ', body: `the price rises to ${N('ex_nav')}` },
    { lead: 'Stale price tag: ', body: `NAV falls to ${N('ex_price')}` },
  ], { code: '2192' }), { x: IN, y: 4.6, w: IR - IN, h: 2.0, fontSize: SZ.body, paraSpaceAfter: 9 });
  // the question and the four features, right
  const QX = PX + PW + 0.4;
  text(s, paras([{ lead: `Which of these ${N('predictors')} features predict which one?` }]), { x: QX, y: 2.25, w: R - QX, h: 1.0, fontSize: SZ.body });
  text(s, paras([
    { body: 'Sudden vs slow formation' },
    { body: 'Discount size' },
    { body: 'Fund type' },
    { body: 'Market conditions: calm, 2020 credit stress, 2022 rate shock' },
  ], { code: 'number', indent: 36 }), { x: QX, y: 3.38, w: R - QX, h: 3.3, fontSize: SZ.body, paraSpaceAfter: 12 });
  N('bis_wp');
  notes(s, {
    presenter: 'Om', seconds: 45,
    script: `A bond ETF holds bonds but trades on an exchange like a stock. Its NAV, or net asset value, is the reported value of those bonds, per share. When the ETF's price is below its NAV, that's a discount. Say a fund trades at $99 while its NAV says $100. Is that a bargain, so the price should rise to $100? Or is $100 a stale price tag, so NAV should fall to $99? NAVs go stale because many bonds don't trade every day. So we asked which features of a discount predict which one happens, and tested four: how it formed, its size, the fund type, and market conditions.`,
    extra: `Market conditions: calm markets, the 2020 credit stress (March and April 2020) and the 2022 rate shock (all of 2022). We build on Shim and Todorov's 2021 BIS Working Paper ${V.bis_wp.display} (backup slide ${REF('bk_prior')}). The full hypotheses and their verdicts are on backup slide ${REF('bk_hypotheses')}.`,
    question: { q: "Isn't NAV the true value?", a: "Not for bonds that rarely trade: NAV is built from estimated prices, so it can lag the ETF's price." },
    sources: ['the $99 / $100 example: presentation/assets/How Bond ETF Discounts Narrow (Maanya deck), slide 2', 'spec.md sections 1, 2, 3 and 10'],
  });
}

// 3. Data -----------------------------------------------------------------------------------
{
  const s = newSlide('data', 'CONTENT_GRAY', MAIN, { kind: 'main' });
  tracker(s, 'Data');
  title(s, `We used free public data on ${N('funds')} iShares bond ETFs, ${N('sample_span')}`);
  const t = TB('universe');
  table(s, 'tbl_main_funds', t.head, t.rows, { x: L, y: 2.3, w: 5.6, colW: [2.95, 2.65], fontSize: SZ.sub, rowH: 0.56,
    headFill: C.white, cellFill: C.white },
    `Table of the ${V.funds.display} funds in ${V.n_categories.display} categories: ` + t.rows.map((r) => `${r[0]}, ${r[1]}`).join('; ') + '.');
  text(s, paras([
    { lead: 'NAV: ', body: "from iShares' own fund pages" },
    { lead: 'Raw closing prices and distributions: ', body: 'from Yahoo Finance' },
    { lead: 'Frozen snapshot: ', body: `${N('fund_days')} fund-days that anyone can rerun` },
  ], { code: '2713', indent: 36 }), { x: 6.75, y: 2.3, w: R - 6.75, h: 4.4, fontSize: SZ.body, paraSpaceAfter: 14 });
  N('n_categories'); N('div_supp_sub'); N('div_supp_shyg');
  notes(s, {
    presenter: 'Om', seconds: 30,
    script: `Here's what we collected: ${V.funds.display} iShares bond ETFs in ${V.n_categories.display} categories, from Treasuries and corporate bonds to munis and emerging markets. NAVs come straight from iShares' own fund pages. Raw closing prices and distributions come from Yahoo Finance, never adjusted prices. That's ${V.fund_days.display} fund-days, from January 2015 to November 2026, all free and public. And the data is frozen: raw files are never edited, every NAV download is kept with a checksum, and anyone can rerun our whole pipeline from them.`,
    extra: `Distributions missing from Yahoo (${V.div_supp_sub.display} each for SUB and SHYG, March and April 2016) were added from iShares' records. Bond-market holidays (Columbus Day, Veterans Day) are dropped, as SIFMA lists them. Sources and retrieval dates: backup slide ${REF('bk_funds')}.`,
    question: { q: 'Why only iShares?', a: `Every iShares NAV file has the same format, which made a free, reproducible pipeline possible; one issuer is a listed limitation (backup slide ${REF('bk_limits')}).` },
    sources: ['spec.md sections 4 and 5', 'data/raw/nav/SOURCES.md', 'README.md (Data)', 'data/clean/validation_report.txt (fund-days, supplements)'],
  });
}

// 4. Data quality ------------------------------------------------------------------------------
{
  const s = newSlide('quality', 'CONTENT_TALL', MAIN, { kind: 'main' });
  tracker(s, 'Data');
  title(s, `${N('n_checks')} checks found no data errors; one found fake Treasury discounts, which we removed`);
  const img = image(s, 'fig_tlt_lqd_volatility.png', { x: R - 7.4, y: 2.92 },
    `Line chart of the weekly 10-day standard deviation of the daily gap, in percent, for TLT (Treasury) and LQD (corporate), November 2020 to March 2021, with a dashed line at 11 January 2021. TLT falls from about 0.1 to 0.3 before the line to about 0.02 to 0.05 after it and stays low; LQD shows no lasting drop.`);
  N('tlt_drop_pct'); N('tlt_sd_before'); N('tlt_sd_after');
  text(s, `TLT's swings fell about ${V.tlt_drop_pct.display}; LQD's did not`, { x: img.x, y: img.y + img.h + 0.04, w: img.w, h: 0.33, fontSize: SZ.small, color: C.ink2 });
  text(s, paras([
    { lead: 'Likely cause: ', body: "until early 2021, the Treasury funds' benchmark priced bonds at 3pm, an hour before the 4pm close, and the NAVs behaved the same way." },
    { lead: 'Fix: ', body: `we removed the ${N('flagged_events')} timing-affected Treasury events` },
  ]), { x: L, y: 2.95, w: img.x - L - 0.3, h: 3.8, fontSize: SZ.sub, paraSpaceAfter: 16 });
  N('flagged_tlt'); N('flagged_ief'); N('treasury_kept_credit');
  notes(s, {
    presenter: 'Om', seconds: 50,
    script: `Before trusting any result, we ran seven checks on the data. None found a data error, but one found fake Treasury discounts. The black line shows how much TLT's gap swung from day to day. Around 11 January 2021, those swings fell about 80% and stayed low, while LQD, a corporate bond fund, showed no lasting drop. The likely cause: until early 2021, the Treasury funds' benchmark priced bonds at 3pm, an hour before the ETF's 4pm close, and the NAVs behaved the same way. So any move in that last hour looked like a gap. We removed the 44 Treasury events this affected. Maanya, so how do we measure how a gap closes?`,
    extra: `The ${V.flagged_events.display} timing-affected events are TLT ${V.flagged_tlt.display} and IEF ${V.flagged_ief.display}, all before the break; the ${V.treasury_kept_credit.display} Treasury events inside the March-to-April 2020 credit-stress window were kept. Many, not necessarily all, of the ${V.flagged_events.display} were timing artifacts. TLT's swing SD was ${V.tlt_sd_before.display} before and ${V.tlt_sd_after.display} after (data_checks.md section 1). The benchmark moved to 4pm on 1 March 2021; the funds' own switch date is undocumented. The other six checks: backup slide ${REF('bk_checks')}.`,
    question: { q: 'How do you know it is timing, not markets?', a: `It hits only Treasuries and scales with duration; next-day NAV caught up the whole gap before the break and not after; and there is no second break when the index moved to 4pm in December 2023 (backup ${RANGE('bk_sd', 'bk_docs')}).` },
    sources: ['data/clean/panel.csv (discount column) for the chart, cross-checked against docs/data_checks.md section 1, Evidence 2', 'docs/data_checks.md Summary and section 1 (SD table, about 80%)', 'treasury_flagged_summary.csv'],
  });
}

// 5. Methods ---------------------------------------------------------------------------------
{
  const s = newSlide('methods', 'CONTENT', MAIN, { kind: 'main' });
  tracker(s, 'Methods');
  title(s, 'A discount closes when the price rises, NAV falls, or both');
  N('ex_price'); N('ex_nav'); N('ex_both'); N('ex_gap');
  const img = image(s, 'fig_two_paths.png', { x: L, y: 2.18 },
    'Diagram of three ways a $1 gap closes over 5 days, starting from an ETF price of $99 and a NAV of $100. Price rises to $100 with NAV unchanged: price share 1. NAV falls to $99 with the price unchanged: price share 0. Both move to $99.50: price share 0.5.');
  text(s, paras([
    { lead: 'Price share: ', body: `price rise ÷ gap closed over the next ${N('horizon')} trading days` },
    { lead: 'Event: ', body: `any day an ETF closes at least ${N('threshold')} below its NAV` },
    { lead: `${N('n_summaries')} summaries: `, body: 'median and aggregate primary, mean secondary' },
  ]), { x: L, y: img.y + img.h + 0.14, w: W, h: 1.45, fontSize: SZ.body, paraSpaceAfter: 4 });
  N('hyg_discount_pct'); N('hyg_price_pct'); N('hyg_nav_pct'); N('hyg_dg_pct'); N('hyg_share'); N('val_tsy'); N('val_tsy_st');
  notes(s, {
    presenter: 'Maanya', seconds: 50,
    script: `Thanks, Om. Take that $1 gap. It can close three ways. On the left, the price rises to $100 and NAV stays put: a price share of 1. In the middle, NAV falls to $99 and the price doesn't move: a price share of 0. On the right, both move fifty cents: one half. That price share is our outcome. An event is any day an ETF closes at least 0.25% below its NAV, and we follow the next five trading days. We summarize events three ways: the median, or typical event; the aggregate, all price moves divided by all gap closing; and the mean, now secondary because a few extreme events swing it.`,
    example: `HYG on ${N('hyg_date')} closed at a ${V.hyg_discount_pct.display} discount. Over the next five trading days its price rose ${V.hyg_price_pct.display} and its NAV fell ${V.hyg_nav_pct.display}, so the gap closed ${V.hyg_dg_pct.display}, a price share of ${V.hyg_share.display} (event_outcomes.csv).`,
    extra: `Validation, one line: our same-day NAV-on-price slope for Treasuries is ${V.val_tsy.display}, against Shim and Todorov's ${V.val_tsy_st.display} (backup slide ${REF('bk_validation')}). Definitions: backup slide ${REF('bk_definitions')}.`,
    question: { q: 'Why 0.25% and five days?', a: `Both were fixed in the spec before results (sections 8 and 9). A bottom-5% threshold and a 3-day horizon are robustness checks (backup slide ${REF('bk_robustness')}). Why the median and aggregate lead: backup slide ${REF('bk_mean_median')}.` },
    sources: ['Maanya deck slide 2 ($99, $100, $99.50)', 'spec.md sections 8 and 9', 'docs/results.md section 2 (three summaries)', 'event_outcomes.csv (HYG 2016-11-10)', 'validation_regressions.csv'],
  });
}

// 6. Results: contributions --------------------------------------------------------------------
{
  const s = newSlide('results', 'CONTENT', MAIN, { kind: 'main' });
  tracker(s, 'Results');
  title(s, 'In calm markets the price rose; in the 2022 rate shock, NAV fell');
  for (const k of ['calm_n', 'calm_weeks', 'rate_n', 'rate_weeks', 'calm_price_bp', 'calm_nav_bp', 'rate_price_bp', 'rate_nav_bp',
    'calm_price_ci', 'calm_nav_ci', 'rate_price_ci', 'rate_nav_ci', 'rate_price_bp_abs']) N(k);
  const img = image(s, 'fig_calm_vs_rate_contributions.png', { x: L, y: 2.15 },
    `Bar chart of price and NAV contributions to closing the gap over 5 trading days, in basis points, with 95% intervals. Calm markets (${V.calm_n.display} events): price ${V.calm_price_bp.display}, interval excludes zero; NAV ${V.calm_nav_bp.display}, interval includes zero. 2022 rate shock (${V.rate_n.display} events): price ${V.rate_price_bp.display}, interval includes zero; NAV ${V.rate_nav_bp.display}, interval excludes zero.`);
  text(s, paras([
    { body: 'Price contribution: how much the price rose. NAV contribution: how much NAV fell.' },
    { body: `${N('kept_events')} events, after removing ${N('flagged_events')} timing-affected Treasury events (slide ${REF('quality')}).` },
  ]), { x: L, y: img.y + img.h + 0.04, w: 11.2, h: 0.66, fontSize: SZ.small, color: C.ink2, paraSpaceAfter: 0 });
  notes(s, {
    presenter: 'Maanya', seconds: 55,
    script: `Here's our main result. Each bar shows how much the price or NAV contributed to closing the gap over five trading days, in basis points; one basis point is a hundredth of a percent. In calm markets, across 128 events, the price rose 49.0 basis points, and its interval stays above zero. NAV barely moved, 11.5, and that interval includes zero. So calm-market discounts behaved like bargains. In the 2022 rate shock, 48 events in 28 weeks, NAV fell 95.0 basis points, with an interval well above zero, while the price also fell 32.1, which isn't significant. Those gaps closed because NAV fell further than the price.`,
    extra: `Intervals (bp): calm price ${V.calm_price_ci.display}, calm NAV ${V.calm_nav_ci.display}, 2022 price ${V.rate_price_ci.display}, 2022 NAV ${V.rate_nav_ci.display}. Do not say the 2022 price share is significantly negative: its median and aggregate intervals include zero (slide ${REF('summaries')}). The claim rests on the contributions. The ${V.kept_events.display} events are those left after removing the ${V.flagged_events.display} timing-affected Treasury events (slide ${REF('quality')}).`,
    question: { q: 'Is the 2022 result just that bond prices fell?', a: `Partly: price and NAV both fell. What matters is that NAV fell further, so the gap closed through NAV. The exploratory dollar view (backup slide ${REF('bk_dollar')}) shows the discount shrank by about the same amount in every condition.` },
    sources: ['price_share_robust.csv, rows conditions = calm and rate stress (mean_RP_bp, mean_negRN_bp and their bootstrap intervals, n_events, n_weeks)', 'populations.csv (212 events)', 'treasury_flagged_summary.csv (44)'],
  });
}

// 7. Results: three summaries and the Treasury before/after ----------------------------------------
{
  const s = newSlide('summaries', 'CONTENT', MAIN, { kind: 'main' });
  tracker(s, 'Results');
  title(s, 'The calm vs rate-stress difference holds however we average it');
  for (const k of ['calm_median', 'calm_agg', 'calm_mean', 'rate_median', 'rate_agg', 'rate_mean',
    'calm_median_ci', 'calm_agg_ci', 'calm_mean_ci', 'rate_median_ci', 'rate_agg_ci', 'rate_mean_ci']) N(k);
  const img = image(s, 'fig_three_summaries.png', { x: L, y: 2.27 },
    `Dot plot of the price share for calm markets and the 2022 rate shock under three summaries, with 95% intervals. Median: calm ${V.calm_median.display}, 2022 ${V.rate_median.display}. Aggregate: calm ${V.calm_agg.display}, 2022 ${V.rate_agg.display}. Mean (secondary): calm ${V.calm_mean.display}, 2022 ${V.rate_mean.display}. Calm is higher on all three; the 2022 median and aggregate intervals include zero.`);
  const RX = img.x + img.w + 0.3;
  text(s, [
    { text: `Removing the ${N('flagged_events')} Treasury events didn't change the calm result:`, options: { breakLine: true } },
    { text: `median ${N('b_calm_median')} → ${N('calm_median')}, aggregate ${N('b_calm_agg')} → ${N('calm_agg')}`, options: { bold: true } },
  ], { x: RX, y: 2.45, w: R - RX, h: 3.2, fontSize: SZ.body, paraSpaceAfter: 10 });
  const BY = img.y + img.h + 0.1;
  text(s, paras([{ lead: 'Sudden vs slow buildup: ', body: 'inconclusive' }], { code: '25CF', indent: 28 }),
    { x: L, y: BY, w: 5.75, h: 0.92, fontSize: SZ.body });
  text(s, paras([{ lead: '2020 credit stress: ', body: `too few to test, ${N('credit_n')} events in ${N('credit_weeks')} weeks` }], { code: '25CF', indent: 28 }),
    { x: 6.75, y: BY, w: R - 6.75, h: 0.92, fontSize: SZ.body });
  N('r3_sudden'); N('r3_sudden_p'); N('sudden_median'); N('slow_median'); N('lqd_ex_share'); N('sudden_sig_checks'); N('checks_total');
  notes(s, {
    presenter: 'Maanya', seconds: 45,
    script: `Does that hold however we average? Yes. Calm markets sit above the 2022 rate shock under all three summaries: 0.99 against minus 0.67 for the median, 0.81 against minus 0.51 for the aggregate, and 0.34 against minus 1.70 for the secondary mean. Removing the 44 Treasury events didn't change the calm result either: the median stayed 0.99 and the aggregate 0.81. The other features didn't separate the groups. Sudden versus slow discounts point the way we expected, but that's inconclusive, and credit stress has only 16 events in 7 weeks, too few to test. Om, what does it all add up to?`,
    extra: `The 2022 median interval is ${V.rate_median_ci.display} and the aggregate ${V.rate_agg_ci.display}; both include zero, so the claim is the ordering, not a significantly negative share. Formation: medians ${V.sudden_median.display} sudden vs ${V.slow_median.display} slow; ${V.sudden_sig_checks.display} of ${V.checks_total.display} regression checks is significant, R3 (drop March-April 2020): ${V.r3_sudden.display}, p = ${V.r3_sudden_p.display}, on the secondary mean measure. Before vs after the Treasury fix: baseline-pre-rerun vs final-results tags (backup slide ${REF('bk_before_after')}).`,
    question: { q: "Why isn't the mean the headline?", a: `Price share is a ratio: when price and NAV both move a lot and the gap barely changes, one event can score -31.8 (LQD, 6 March 2020). The median and aggregate are not driven by such events (backup slide ${REF('bk_mean_median')}).` },
    sources: ['price_share_robust.csv (median_share, agg_share, mean_share and bootstrap intervals; rows calm, rate stress, sudden, slow buildup, credit stress)', 'price_share_robust.csv at baseline-pre-rerun and final-results (calm median and aggregate)', 'robustness_regressions.csv (formation[sudden] p_value in the five checks)'],
  });
}

// 8. Conclusion and limitations --------------------------------------------------------------------
{
  const s = newSlide('conclusion', 'DARK_TALL', MAIN, { kind: 'main' });
  tracker(s, 'Conclusion', true);
  title(s, `Of ${N('predictors')} features we tested, only market conditions lined up with how discounts closed`);
  const HY = 2.8, LY = 3.32, RX8 = 6.0, RW8 = 6.0;  // right list ends at x = 12.0, clear of the slide number
  text(s, 'What we found', { x: L, y: HY, w: 4.95, h: 0.5, fontSize: SZ.body, bold: true, color: C.lime });
  text(s, paras([
    { body: 'The calm vs 2022 difference held under every summary' },
    { body: 'Many pre-2021 Treasury discounts were a timing artifact, not real discounts' },
  ], { code: '2713', color: C.white }), { x: L, y: LY, w: 4.95, h: 3.4, fontSize: SZ.body, paraSpaceAfter: 9 });
  text(s, "What we can't claim", { x: RX8, y: HY, w: RW8, h: 0.5, fontSize: SZ.body, bold: true, color: C.mutedDark });
  text(s, paras([
    { body: 'Associations in past data, not a tested forecast' },
    { body: 'The rate-shock result rests on one episode (2022)' },
    { body: 'Credit stress is too thin to test' },
    { body: 'The exact date of the Treasury NAV change is undocumented' },
  ], { code: '2717', color: C.white }), { x: RX8, y: LY, w: RW8, h: 3.4, fontSize: SZ.body, paraSpaceAfter: 9 });
  notes(s, {
    presenter: 'Om', seconds: 45,
    script: `Thanks, Maanya. So, bargain or stale price tag? It depends on the market. Of the four features we tested, only market conditions lined up with how discounts closed. In calm markets the price recovered, like a bargain. In the 2022 rate shock NAV fell, like a stale price tag catching up, and that held however we averaged it. And many pre-2021 Treasury discounts were a timing artifact, not real discounts. Four limits: these are associations in past data, not a tested forecast. The rate-shock result rests on one episode. Credit stress is too thin to test. And the exact date of the Treasury NAV change is undocumented.`,
    extra: `All limitations: backup slide ${REF('bk_limits')}. The change log, including the changes made after results were seen: backup slide ${REF('bk_changelog')}.`,
    question: { q: 'Can I trade on this?', a: 'No. These are associations in past data with no out-of-sample test and no trading costs; results.md says we have not demonstrated reliable prediction.' },
    sources: ['docs/results.md (headline, section 6 hypotheses, section 9 limitations)', 'docs/data_checks.md section 1 and Limitations', 'spec.md section 10 (four predictors)'],
  });
}

// 9. Questions ------------------------------------------------------------------------------
{
  const s = newSlide('questions', 'TITLE_BLACK', MAIN, { kind: 'main' });
  CUR.title = 'Questions?';
  s.addImage({ path: path.join(PRES, 'assets', 'neudisrupt_logo.jpeg'), x: L, y: 0.6, w: 1.8, h: 1.8,
    altText: 'NU Disrupt logo: a blue letter D with a lime green dot' });
  CUR.images.push({ file: 'assets/neudisrupt_logo.jpeg', alt: 'NU Disrupt logo' });
  text(s, 'Questions?', { x: L, y: 2.85, w: W, h: 1.1, fontSize: 60, bold: true, color: C.white });
  text(s, paras([
    { lead: 'Om: ', body: 'data, the Treasury timing fix, change log and sources', leadColor: C.lime },
    { lead: 'Maanya: ', body: 'method, results and robustness', leadColor: C.lime },
  ], { color: C.white }), { x: L, y: 4.2, w: W, h: 1.2, fontSize: SZ.body, paraSpaceAfter: 8 });
  text(s, 'Backup slides follow, one per likely question.', { x: L, y: 5.65, w: W, h: 0.45, fontSize: SZ.sub, color: C.muted });
  notes(s, {
    presenter: 'Maanya (both on stage)', seconds: 10,
    script: `Thanks for listening. We're happy to take questions: Om will take the data and the Treasury fix, and I'll take the method and results.`,
    sources: ['no numbers on this slide'],
  });
}

// =========================================================================================
// BACKUP SLIDES: defined here, created below in GROUPS order
// =========================================================================================
const BK = {};
function def(id, who, ttl, build, noteText, sources) {
  if (BK[id]) throw new Error(`duplicate backup ${id}`);
  BK[id] = { who, ttl, build, noteText, sources };
}

// ---- question and hypotheses ------------------------------------------------------------
def('bk_hypotheses', 'Maanya', 'Of our five hypotheses, only the replication check is fully supported', (s) => {
  text(s, paras([{ lead: 'Question: ', body: N('research_question') }]), { x: L, y: 1.95, w: W, h: 0.7, fontSize: SZ.small, color: C.ink2 });
  const rows = [
    ['H1. NAV tracks price closely for Treasuries, less for HY, muni, EM', 'Supported',
      `Slope ${N('val_tsy')} Treasury vs ${N('val_hy')} HY, ${N('val_muni')} muni, ${N('val_em')} EM`],
    ['H2. Sudden discounts close more through price', 'Inconclusive',
      `Right direction on all three summaries; ${N('sudden_sig_checks')} of ${N('checks_total')} checks significant`],
    ['H3. Credit stress: more of the gap closes through NAV', 'Not supported; underpowered',
      `${N('credit_n')} events in ${N('credit_weeks')} weeks; median interval ${N('credit_median_ci')}`],
    ['H4. Credit (2020) and rate (2022) stress differ', 'Supported for munis only',
      `Muni difference ${N('muni_cr_diff')}, p ${N('muni_cr_p_dk')} (DK and NW${N('muni_cr_p_nw') === V.muni_cr_p_dk.display ? '' : ' ' + N('muni_cr_p_nw')})`],
    ['H5. Treasuries rarely hit the threshold and close fast', 'Partly supported',
      `All ${N('treasury_events')} before 2021-01-11; ${N('flagged_events')} flagged; ${N('tsy_after_zero')} after`],
  ];
  table(s, 'tbl_hypotheses', ['Hypothesis (spec.md section 3)', 'Verdict', 'Evidence'], rows,
    { y: 2.72, colW: [4.55, 2.75, 4.633] },
    'Table of the five hypotheses with verdicts: H1 supported, H2 inconclusive, H3 not supported and underpowered, H4 supported for munis only, H5 partly supported, with the key evidence for each.');
}, () => `Grades are copied from docs/results.md section 6. H1 is the Shim and Todorov replication (backup slide ${REF('bk_validation')}). H4 is muni-only and comes from the all-days regressions (backup slide ${REF('bk_muni')}).`,
['spec.md sections 1 and 3', 'docs/results.md section 6', 'validation_regressions.csv', 'robustness_regressions.csv', 'price_share_robust.csv', 'alldays_interactions.csv', 'event_counts.csv']);

def('bk_prior', 'Om', 'We extend Shim & Todorov to munis, the 2022 rate shock and free data', (s) => {
  text(s, 'Prior work', { x: L, y: 2.0, w: 5.6, h: 0.45, fontSize: SZ.sub, bold: true });
  text(s, paras([
    { lead: `Shim & Todorov (2021), BIS WP ${N('bis_wp')}: `, body: `premiums close through NAV catching up; discounts through slow NAV moves plus a price overreaction that reverses. Sample ${N('st_sample')}, paid data, no munis.` },
    { lead: 'Engle & Sarkar (NYU Stern): ', body: 'price and NAV move as a cointegrated pair; the premium is the error-correction term.' },
  ], { code: '25CF' }), { x: L, y: 2.5, w: 5.6, h: 4.2, fontSize: SZ.small, paraSpaceAfter: 10 });
  text(s, 'What we add (spec.md section 2)', { x: 6.75, y: 2.0, w: 5.88, h: 0.45, fontSize: SZ.sub, bold: true });
  text(s, paras([
    { body: 'Which discounts close through price and which through NAV' },
    { body: `A sample through ${N('sample_end_month')}, covering the 2022 rate shock` },
    { body: 'Credit stress (2020) compared with rate stress (2022)' },
    { body: 'Municipal bond ETFs' },
    { body: 'Only free, public data and a reproducible pipeline' },
  ], { code: 'number' }), { x: 6.75, y: 2.5, w: 5.88, h: 4.2, fontSize: SZ.sub, paraSpaceAfter: 8 });
}, 'Summarized from spec.md section 2.', ['spec.md section 2']);

// ---- data and data quality ---------------------------------------------------------------
def('bk_funds', 'Om', () => `Ten iShares bond ETFs, ${N('fund_days')} daily observations, all free data`, (s) => {
  N('funds');
  const t = TB('universe');
  table(s, 'tbl_funds', t.head, t.rows, { x: L, y: 2.0, w: 5.0, colW: [2.6, 2.4], rowH: 0.45 },
    'Table of the ten funds by category: ' + t.rows.map((r) => `${r[0]} ${r[1]}`).join('; ') + '.');
  text(s, paras([
    { lead: 'NAV: ', body: `iShares fund-page downloads, retrieved ${N('nav_retrieved')} (SUB committed ${N('sub_committed')}), byte-for-byte with SHA-256 in SOURCES.md` },
    { lead: 'Prices: ', body: `Yahoo Finance raw closing prices (never adjusted), pulled ${N('prices_pulled')} (SUB ${N('sub_prices_pulled')})` },
    { lead: 'Distributions: ', body: `Yahoo, plus verified supplements (SHYG ${N('div_supp_shyg')}, SUB ${N('div_supp_sub')})` },
    { lead: 'Holidays: ', body: 'SIFMA bond-market closures (Columbus Day, Veterans Day) dropped' },
    { lead: 'Sample: ', body: `${N('sample_full')}, frozen` },
  ], { code: '25CF' }), { x: 6.0, y: 2.0, w: 6.633, h: 4.7, fontSize: SZ.small, paraSpaceAfter: 8 });
}, 'Provenance is in data/raw/nav/SOURCES.md; corrections live in data/corrections/ with a reason per row; nothing in data/raw/ is edited.',
['spec.md sections 4 and 5', 'data/raw/nav/SOURCES.md', 'README.md (Data)', 'data/clean/validation_report.txt']);

def('bk_checks', 'Om', 'Seven data checks found no errors; only one changed the analysis', (s) => {
  N('holidays_range'); N('n_checks');
  TB('data_checks');  // the rows below abbreviate this table's Check, Result and Action columns
  const rows = [
    ['1', 'Treasury break, 2021-01-11', '3pm-to-4pm pricing change', 'Treasury treatment'],
    ['2', 'SUB snapshot', 'Capped at the same end date', 'None needed'],
    ['3', 'SUB dividends', '2 missing; confirmed and added', 'None needed'],
    ['4', 'EMB extra dividend', 'Real third Dec 2024 payment', 'None needed'],
    ['5', 'Price spikes', 'All three are real closes (WSJ)', 'None; kept'],
    ['6', 'Bond-market holidays', `${V.holidays_range.display} closures match SIFMA`, 'None needed'],
    ['7', 'Reproducibility', 'Merge reproduces the outputs', 'None needed'],
  ];
  table(s, 'tbl_data_checks', ['#', 'Check', 'Result', 'Action'], rows, { y: 2.0, colW: [0.5, 3.75, 4.85, 2.833], align: ['left', 'left', 'left', 'left'], rowH: 0.42, bold: [0] },
    'Table of the seven data checks. Only the Treasury premium break changed the analysis; SUB snapshot, SUB dividends, EMB extra dividend, price spikes, bond-market holidays and reproducibility needed no action.');
}, () => `Abbreviated from the summary table in docs/data_checks.md; details in its sections 1 to 7. The Treasury evidence follows on backup ${RANGE('bk_sd', 'bk_before_after')}.`, ['docs/data_checks.md Summary table']);

def('bk_sd', 'Om', 'On 2021-01-11, only the longer Treasury funds’ gap swings collapsed', (s) => {
  const t = TB('sd_break');
  table(s, 'tbl_sd_break', t.head, t.rows, { y: 2.0, colW: [1.5, 3.8, 2.2, 2.2, 2.233], align: ['left', 'left', 'right', 'right', 'right'], rowH: 0.36, bold: [1, 2] },
    'Table of the standard deviation of the daily premium before and after 11 January 2021 for all ten funds. TLT falls to 0.21 of its earlier level and IEF to 0.31; SHY 0.85; the credit, muni and EM funds 0.50 to 1.12.');
  text(s, 'Daily premium SD, 2020-07-01 to 2021-01-08 vs 2021-01-11 to 2021-06-30', { x: L, y: 6.4, w: W, h: 0.32, fontSize: SZ.small, color: C.ink2 });
}, 'Credit and muni averages fell too, but that fits the fading of the 2020 post-backstop premiums, not a measurement change. EMB’s spread rose, which argues against a firm-wide change.',
['docs/data_checks.md section 1, Evidence 1']);

def('bk_catchup', 'Om', 'Before 2021, next-day NAV closed the whole Treasury gap; after, none of TLT’s', (s) => {
  const t = TB('nav_catchup');
  table(s, 'tbl_nav_catchup', t.head, t.rows, { y: 2.0, colW: [1.6, 2.6, 2.6, 2.55, 2.583], align: ['left', 'right', 'right', 'right', 'right'], bold: [0, 1] },
    'Table of next-day NAV return regressed on today’s gap before and after the break. TLT slope 0.95 before and -0.32 after; IEF 1.07 before, unstable after; credit and muni funds keep catching up about half the gap in both periods.');
  text(s, `Next-day NAV return on today’s gap, 2018–2019 vs 2021-02 to 2023, all days. IEF’s after-break slopes are unstable because its gaps are tiny (SD ${N('ief_sd_after')}).`,
    { x: L, y: 5.4, w: W, h: 0.75, fontSize: SZ.small, color: C.ink2 });
}, 'Treasuries are the most liquid bonds in the world, so a full one-day NAV lag can only mean NAV was priced before the close. For LQD and HYG the catch-up of about half persists in both periods: their staleness is genuine.',
['docs/data_checks.md section 1, Evidence 3']);

def('bk_docs', 'Om', 'iShares documents and a 2023 check both back the timing story', (s) => {
  text(s, paras([
    { body: `TLT and IEF annual reports (${N('ishares_report_date')}): index data before ${N('doc_3pm_end')} used the index’s “standard pricing time of 3pm”, then a custom 4pm variant until ${N('doc_4pm_custom_end')}` },
    { body: `From ${N('doc_4pm_standard')} the index’s standard time is 4pm, so a second break would appear then if the funds still used 3pm. None does.` },
    { body: `Ruled out: listing moves (TLT ${N('tlt_listing')}; IEF and SHY around ${N('ief_listing')})` },
    { body: 'Open: the funds’ own switch date is undocumented (break 2021-01-11; benchmark March 2021)' },
  ], { code: '25CF' }), { x: L, y: 2.0, w: 6.6, h: 4.75, fontSize: SZ.small, paraSpaceAfter: 8 });
  const t = TB('falsification');
  table(s, 'tbl_falsification', t.head, t.rows, { x: 7.5, y: 2.05, w: 5.133, colW: [1.1, 2.0, 2.033], align: ['left', 'right', 'right'], rowH: 0.42 },
    'Table of premium standard deviations around 1 December 2023: SHY 0.017% then 0.021%, IEF 0.019% then 0.022%, TLT 0.038% then 0.039%. Flat, so no second break.');
  text(s, 'Premium SD, six months either side of 2023-12-01', { x: 7.5, y: 4.55, w: 5.133, h: 0.7, fontSize: SZ.small, color: C.ink2 });
}, 'The SEC EDGAR full-text search found no prospectus supplement announcing a NAV-timing change (data_checks.md section 1, Documentation). URLs for both annual reports are in data_checks.md.',
['docs/data_checks.md section 1 (Documentation, Falsification check, Ruled out)']);

def('bk_tsy_split', 'Om', 'Split at 2021-01-11, Treasury gaps switch from NAV catch-up to price moves', (s) => {
  const t = TB('treasury_split');
  table(s, 'tbl_treasury_split', t.head, t.rows, { y: 2.0, colW: [2.7, 1.5, 2.6, 2.6, 2.533], align: ['left', 'right', 'right', 'right', 'right'] },
    'Table of Treasury all-days regressions before and from 11 January 2021 at 1 and 5 days, with Driscoll-Kraay and Newey-West standard errors. Before: NAV slope 0.64 at 1 day, price slope about zero. After: price slope -0.93 at 1 day.');
  text(s, paras([
    { body: `Before: next-day NAV did the closing (NAV slope ${N('tsy_before_bN_h1')}); the price slope was about zero (${N('tsy_before_bP_h1')})` },
    { body: `After: the price moves to close gaps (slope ${N('tsy_after_bP_h1')} at 1 day); gaps are tiny and shares imprecise` },
  ], { code: '25CF' }), { x: L, y: 4.85, w: W, h: 1.7, fontSize: SZ.small, paraSpaceAfter: 6 });
}, 'This is the second part of the Treasury treatment in the change log: the Treasury all-days regressions are split at 2021-01-11. Each period has only one stress condition, so the other is not identified.',
['alldays_regressions.csv (category = Treasury, both periods)', 'docs/results.md section 5']);

def('bk_before_after', 'Om', () => `Removing ${N('flagged_events')} timing-affected Treasury events left the calm result unchanged`, (s) => {
  const rows = [
    ['Primary events in price-share summaries', N('b_events'), N('kept_events')],
    ['Narrowed events', N('b_narrowed'), N('kept_narrowed')],
    ['Calm narrowed events', N('b_calm_n'), N('calm_n')],
    ['Calm median share', N('b_calm_median'), N('calm_median')],
    ['Calm aggregate share', N('b_calm_agg'), N('calm_agg')],
    ['Calm mean share (secondary)', N('b_calm_mean'), N('calm_mean')],
    ['Calm price contribution, bp', N('b_calm_price_bp'), N('calm_price_bp')],
    ['Calm NAV contribution, bp', N('b_calm_nav_bp'), N('calm_nav_bp')],
    [`2022 rate stress (${N('rate_n')} events): median / aggregate`, `${N('b_rate_median')} / ${N('b_rate_agg')}`, `${N('rate_median')} / ${N('rate_agg')}`],
    ['All narrowed: median / aggregate', `${N('b_all_median')} / ${N('b_all_agg')}`, `${N('all_median')} / ${N('all_agg')}`],
  ];
  N('b_rate_n');
  table(s, 'tbl_before_after', ['Measure', 'Before (baseline)', 'After (final)'], rows,
    { y: 2.0, colW: [6.533, 2.7, 2.7], align: ['left', 'right', 'right'], rowH: 0.36, bold: [3, 4] },
    'Table comparing results before and after the Treasury treatment. Events used fall from 256 to 212 and calm narrowed events from 170 to 128, but the calm median share stays 0.99 and the calm aggregate share stays 0.81; 2022 rate-stress results are identical.');
  text(s, `Before: baseline-pre-rerun tag (${NUM.tags['baseline-pre-rerun']}). After: final-results tag (${NUM.tags['final-results']}).`, { x: L, y: 6.4, w: W, h: 0.32, fontSize: SZ.small, color: C.ink2 });
}, 'Rate stress contains no Treasury events, so the treatment cannot change it. The calm mean moves (0.52 to 0.34), one more sign that the mean is fragile.',
['price_share_robust.csv at baseline-pre-rerun and final-results', 'populations.csv at both tags']);

// ---- methods and definitions ---------------------------------------------------------------
def('bk_definitions', 'Maanya', 'Price share is the price’s part of how much the gap closed in 5 days', (s) => {
  N('threshold'); N('horizon');
  const rows = [
    ['Discount', 'd = close ÷ NAV − 1 (negative means a discount)'],
    ['Gap', 'g = ln(close ÷ NAV)'],
    ['Gap change', 'Δg over 5 sessions ≈ price return − NAV return (distributions in both)'],
    ['Price share', 'Price return ÷ Δg; median, and aggregate = sum of price returns ÷ sum of Δg'],
    ['Narrowed', 'Δg at least a quarter of the starting gap; others did not close'],
    ['Size', 'Discount of 25–50 bp, 50–100 bp, or over 100 bp'],
    ['Formation', 'Sudden if at least half of the 5-day widening came on the event day'],
    ['Conditions', 'Credit stress 2020-03-01 to 2020-04-30; rate stress 2022; else calm'],
  ];
  table(s, 'tbl_definitions', ['Term', 'Definition (spec.md sections 7 to 10)'], rows,
    { y: 2.0, colW: [2.1, 9.833] },
    'Table of definitions: discount, gap, returns, gap change, price share, narrowed, size buckets, formation and market conditions, as in spec.md sections 7 to 10.');
}, 'Every definition is from spec.md sections 7 to 10, unchanged by the rerun; only the summary measures changed (change log, 2026-11-30). Event: discount of at least 0.25%, first session of an episode, previous event at t-6 or earlier, 5 sessions on each side.',
['spec.md sections 7, 8, 9, 10 and the change log']);

def('bk_event_counts', 'Maanya', () => `${N('events_all')} events in ${N('events_all_weeks')} weeks; ${N('kept_events')} remain after the Treasury fix`, (s) => {
  const t = TB('event_counts');
  table(s, 'tbl_event_counts', t.head, t.rows, { y: 2.0, colW: [1.3, 3.0, 1.4, 3.2, 1.5, 1.533], align: ['left', 'left', 'right', 'right', 'right', 'right'], rowH: 0.36, bold: [10] },
    'Table of primary events by fund: SHY 0, IEF 4, TLT 46, IGSB 5, LQD 26, SHYG 35, HYG 58, SUB 6, MUB 18, EMB 58; all 256 split 178 calm, 22 credit stress and 56 rate stress; 44 flagged Treasury events; 212 kept.');
}, () => `Each fund has at most one event per calendar week. Credit stress has ${N('ec_credit_events')} events in ${N('ec_credit_weeks')} weeks; rate stress ${N('ec_rate_events')} events in ${N('ec_rate_weeks')} weeks. SHY never reached the threshold, so event_counts.csv omits it; its zero comes from validation_report.txt.`,
['event_counts.csv (primary, by ticker)', 'data/clean/validation_report.txt (SHY: 0 events)', 'populations.csv']);

def('bk_mean_median', 'Maanya', 'We made the median primary because a few extreme events swing the mean', (s) => {
  text(s, paras([
    { body: `LQD, 6 March 2020: price ${N('lqd_ex_price')} bp, NAV ${N('lqd_ex_nav')} bp, gap ${N('lqd_ex_gap')} bp, so its price share is ${N('lqd_ex_share')}` },
    { body: `Final results: mean ${N('all_mean')} vs median ${N('all_median')} (${N('all_n')} events). Across checks the median stays ${N('median_range')}; the mean ranges ${N('mean_range')}` },
  ], { code: '25CF' }), { x: L, y: 2.0, w: W, h: 1.75, fontSize: SZ.sub, paraSpaceAfter: 8 });
  s.addShape('rect', { x: L, y: 3.9, w: W, h: 2.8, fill: { color: C.light }, line: { color: C.light } });
  text(s, 'Disclosure, quoted from docs/price_share_robustness.md', { x: L + 0.25, y: 4.02, w: W - 0.5, h: 0.35, fontSize: SZ.small, bold: true, color: C.ink2 });
  text(s, `“${N('disclosure_text')}”`, { x: L + 0.25, y: 4.42, w: W - 0.5, h: 2.2, fontSize: SZ.small });
  N('orig_mean'); N('orig_median'); N('calm_mean'); N('rate_mean');
}, 'The switch happened after the original mean results were seen, and the quote says so. Both the mean and the price_share regression are still reported as secondary, and the calm vs 2022 ordering holds under the mean too (0.34 vs -1.70).',
['docs/results.md section 3 (LQD example) and section 7 (ranges)', 'price_share_robust.csv (all narrowed events)', 'docs/price_share_robustness.md first paragraph (verbatim)']);

def('bk_validation', 'Maanya', 'Our same-day NAV slopes replicate Shim & Todorov for Treasuries', (s) => {
  const t = TB('validation');
  table(s, 'tbl_validation', t.head, t.rows, { y: 2.0, colW: [2.6, 2.1, 1.6, 1.2, 2.4, 2.033], align: ['left', 'left', 'right', 'right', 'right', 'right'] },
    'Table comparing our same-day regression of NAV return on price return with Shim and Todorov, September 2017 to February 2020: Treasury 0.951 against their 0.941; high yield 0.459 against their 0.545; investment grade 0.887, muni 0.485 and emerging markets 0.606, which they do not report.');
  N('val_hy'); N('val_hy_st'); N('val_hy_ci'); N('st_sample');
  text(s, paras([
    { body: `High yield is lower than theirs: ${V.val_hy.display} vs ${V.val_hy_st.display}, and our interval ${V.val_hy_ci.display} just excludes their value.` },
    { body: `In the same window, discounts closed mainly through price: high yield price ${N('ves_hy_disc_price')} bp vs NAV ${N('ves_hy_disc_nav')} bp after 5 days.` },
  ], { code: '25CF' }), { x: L, y: 5.0, w: W, h: 1.5, fontSize: SZ.small, paraSpaceAfter: 6 });
}, 'Same window as Shim and Todorov’s main sample (Sep 2017 to Feb 2020). Treasury replicates closely; high yield is in the neighborhood but lower, plausibly from different funds and data vendors. Premiums, by contrast, closed mainly through NAV catching up.',
['validation_regressions.csv (level = category)', 'validation_event_study.csv (High yield, k = 5)', 'docs/status_2026-11-30.md item 7 (interval just excludes 0.545)']);

// ---- results and robustness ----------------------------------------------------------------
def('bk_summary_cat', 'Maanya', 'No fund type or discount size reliably changes how the gap closes', (s) => {
  const t = TB('summary_cat_size');
  table(s, 'tbl_summary_cat_size', t.head, t.rows, { y: 2.0, colW: [2.7, 1.38, 2.55, 2.55, 0.9, 1.0, 0.853], align: ['left', 'right', 'right', 'right', 'right', 'right', 'right'], fontSize: SZ.small, bold: [0] },
    'Table of median, aggregate and mean price shares with 95% intervals, and price and NAV contributions in basis points, for all 192 narrowed events and by fund category and discount size. Intervals overlap widely across categories and sizes.');
  text(s, '* Fewer than 10 weeks. Treasury: credit-stress events only. NAV, bp: positive means NAV fell.', { x: L, y: 6.3, w: W, h: 0.32, fontSize: SZ.small, color: C.ink2 });
}, 'Primary summaries are the median, the aggregate share and the bp contributions; the mean is secondary. Orderings change between summaries for category and size, and most intervals overlap, so none of these is an established difference.',
['price_share_robust.csv (predictor = all, category, size)']);

def('bk_summary_form', 'Maanya', 'By formation and conditions, only calm vs 2022 stands out', (s) => {
  const t = TB('summary_form_cond');
  table(s, 'tbl_summary_form_cond', t.head, t.rows, { y: 2.0, colW: [2.7, 1.38, 2.55, 2.55, 0.9, 1.0, 0.853], align: ['left', 'right', 'right', 'right', 'right', 'right', 'right'], fontSize: SZ.small, bold: [2, 4] },
    'Table of median, aggregate and mean price shares with 95% intervals, and price and NAV contributions, by formation and market condition, plus the 42 flagged Treasury events reported separately. Calm median 0.99 and aggregate 0.81; 2022 rate stress median -0.67 and aggregate -0.51.');
  text(s, '* Fewer than 10 weeks: limited information. The flagged Treasury row is reported separately and excluded everywhere else. Mean: secondary summary.', { x: L, y: 5.3, w: W, h: 0.7, fontSize: SZ.small, color: C.ink2 });
}, 'Sudden ranks above slow under all three summaries, but the intervals overlap widely (H2 inconclusive). Credit stress rests on 7 weeks. The 2022 median and aggregate intervals include zero.',
['price_share_robust.csv (predictor = formation, conditions, treasury_timing_affected)']);

def('bk_robustness', 'Maanya', 'Rate stress is negative in all five checks; formation and credit stress flip', (s) => {
  const t = TB('robustness');
  table(s, 'tbl_robustness', t.head, t.rows, { y: 2.0, colW: [2.9, 1.95, 3.25, 1.95, 1.883], align: ['left', 'right', 'right', 'right', 'right'] },
    'Table of the event regression and four robustness checks. Rate stress coefficient: -1.93 (p 0.013), -2.00 (0.063), -0.60 (0.129), -1.81 (0.016), -1.83 (0.017). Sudden formation is significant only in R3 (+1.50, p 0.030). Credit stress is unstable.');
  N('rate_neg_checks'); N('rate_sig_checks'); N('reg_n'); N('reg_clusters');
  text(s, `Secondary mean regression, standard errors clustered by week (${V.reg_n.display} events, ${V.reg_clusters.display} weeks at baseline). Reference: investment grade, 25–50 bp, slow buildup, calm. Coefficient (p).`,
    { x: L, y: 5.55, w: W, h: 0.9, fontSize: SZ.small, color: C.ink2 });
}, () => `Rate stress is negative in all five checks and significant at 5% in three. The R4 before-3/23 credit estimate rests on ${N('r4_before_events')} events in ${N('r4_before_weeks')} weeks. R3 drops March-April 2020, so credit stress is not identified there.`,
['robustness_regressions.csv', 'robustness_group_means.csv (mean and median, predictor = all)']);

def('bk_paths', 'Maanya', 'Sudden and slow discounts follow similar price and NAV paths', (s) => {
  for (const k of ['path_sudden_n', 'path_sudden_weeks', 'path_slow_n', 'path_slow_weeks', 'path_sudden_price_k5', 'path_sudden_nav_k5', 'path_slow_price_k5', 'path_slow_nav_k5']) N(k);
  const img = image(s, 'fig_formation_paths.png', { x: L, y: 1.95 },
    `Two line charts of mean cumulative price and NAV returns from 5 days before to 5 days after the event, in basis points, with 95% bands. Sudden (${V.path_sudden_n.display} events): price ${V.path_sudden_price_k5.display}, NAV ${V.path_sudden_nav_k5.display} at day 5. Slow buildup (${V.path_slow_n.display} events): price ${V.path_slow_price_k5.display}, NAV ${V.path_slow_nav_k5.display}. The paths look alike.`);
  text(s, `All ${N('kept_events')} kept events, including those that did not narrow; intervals clustered by week.`, { x: L, y: img.y + img.h + 0.06, w: W, h: 0.32, fontSize: SZ.small, color: C.ink2 });
}, () => `This is the repo’s Figure 1 redrawn in the deck’s colors. Across all kept events the NAV-led average comes from the ${N('kept_not_narrowed')} that did not narrow (results.md section 2).`,
['event_paths.csv', 'docs/results.md section 2 (Figure 1)']);

def('bk_alldays', 'Maanya', 'On ordinary days NAV does most of the closing; only high yield is precise', (s) => {
  const t = TB('alldays');
  table(s, 'tbl_alldays', t.head, t.rows, { y: 2.0, colW: [4.3, 3.8, 3.833], align: ['left', 'right', 'right'], rowH: 0.5 },
    'Table of implied price shares from all-days regressions at 1 and 5 days, with Driscoll-Kraay and Newey-West standard errors, by category; Treasury split at 2021-01-11. Shares are mostly well below 0.5 and imprecise except for high yield.');
  text(s, 'Every fund-day: 1- and 5-day price and NAV returns regressed on today’s gap; implied share = price slope ÷ (price slope − NAV slope). DK: Driscoll-Kraay (scores summed by date); NW: Newey-West within fund (as spec.md section 11C says). Both use h − 1 lags.',
    { x: L, y: 5.65, w: W, h: 1.05, fontSize: SZ.small, color: C.ink2 });
}, 'Newey-West is smaller where a category pools several funds, because it ignores their shared-date correlation; the two are identical for single-fund EM.',
['alldays_regressions.csv (implied_price_share, share_se, share_se_nw)', 'docs/results.md section 5']);

def('bk_muni', 'Maanya', 'Munis are the only category whose split differs between 2020 and 2022', (s) => {
  const t = TB('muni');
  table(s, 'tbl_muni', t.head, t.rows, { y: 2.0, colW: [1.7, 4.9, 1.7, 1.8, 1.833], align: ['left', 'left', 'right', 'right', 'right'], rowH: 0.45, bold: [5] },
    'Table of differences in the muni implied price share between conditions at 3 and 5 days, with Driscoll-Kraay and Newey-West p-values. At 5 days, credit minus rate stress is +2.36 with p below 0.001 under both.');
  text(s, paras([
    { body: `Muni implied share at 5 days: calm ${N('muni_share_calm')}, 2020 credit stress ${N('muni_share_credit')}, 2022 rate stress ${N('muni_share_rate')}` },
    { body: `This is H4 evidence for munis only: no other category differs by condition with p < ${N('other_cat_p')}. With many comparisons, treat it as a lead.` },
  ], { code: '25CF' }), { x: L, y: 5.3, w: W, h: 1.45, fontSize: SZ.small, paraSpaceAfter: 6 });
}, 'From the all-days interaction model. Munis go the opposite way from H3: more of the gap closed through price in credit stress.',
['alldays_interactions.csv (Muni, share difference and implied share)', 'docs/results.md section 5']);

def('bk_dollar', 'Maanya', 'Exploratory: the discount shrank by similar dollar amounts in every condition', (s) => {
  const t = TB('dollar');
  table(s, 'tbl_dollar', t.head, t.rows, { y: 2.0, colW: [2.9, 1.3, 1.7, 1.7, 2.2, 2.133], align: ['left', 'right', 'right', 'right', 'right', 'right'], rowH: 0.5 },
    'Exploratory table of 5-day changes per $100 of starting NAV: all 212 kept events, price +$0.10, NAV -$0.47, discount -$0.57; calm +$0.43, -$0.15, -$0.58; 2020 credit stress -$0.66, -$1.32, -$0.66; 2022 rate stress -$0.38, -$0.91, -$0.53.');
  text(s, 'Exploratory: added after the original results were seen (exploratory.py). Per $100 of starting NAV over 5 trading days, distributions added back, all kept events including those that widened.',
    { x: L, y: 4.85, w: W, h: 0.75, fontSize: SZ.small, color: C.ink2 });
}, 'Labeled exploratory, as results.md section 8 does. What differed across conditions was whether price and NAV both fell, not how much the discount shrank.',
['exploratory_group_dollar_outcomes.csv', 'docs/results.md section 8']);

// ---- change log, reproducibility, limitations ----------------------------------------------------
def('bk_changelog', 'Om', 'Every change is logged, including those made after seeing results', (s) => {
  N('episodes_blocked'); N('episodes_total');
  const rows = [
    ['2026-11-26', 'Added SUB, a second muni fund (same end date)', 'Yes'],
    ['2026-11-28', 'Two SUB distributions added from iShares records', 'Unclear'],
    ['2026-11-30', 'Spec signed after the Day 2 results existed', 'No'],
    ['2026-11-30', 'Pre-2021 Treasury events excluded (credit window kept); Treasury all-days split', 'No: decided from data quality'],
    ['2026-11-30', 'Median, aggregate and bp contributions primary; mean secondary', 'No'],
    ['2026-11-30', 'Newey-West reported next to Driscoll-Kraay', 'No'],
    ['2026-11-30', `Rule 2 clarified: ${V.episodes_blocked.display} of ${V.episodes_total.display} episodes are continuations`, 'No (documents the code)'],
  ];
  table(s, 'tbl_changelog', ['Date', 'Change', 'Made before seeing affected results?'], rows,
    { y: 2.0, colW: [1.75, 6.9, 3.283] },
    'Table summarizing the spec change log: SUB added (before results), SUB distributions (unclear), and six changes on 2026-11-30 made after results existed, including the Treasury treatment and the switch to median and aggregate summaries.');
}, 'Answers copied from the last column of the spec.md change log. The poster-to-presentation change (not a method change) is omitted.', ['spec.md Change log']);

def('bk_repro', 'Om', 'Anyone can rerun the pipeline from the frozen snapshot and pinned packages', (s) => {
  text(s, 'Run order (README.md)', { x: L, y: 2.0, w: 6.2, h: 0.45, fontSize: SZ.sub, bold: true });
  text(s, paras([
    { body: 'python merge_data.py  (cached data, no network)' },
    { body: 'python analysis.py' },
    { body: 'python analysis.py --price-share-robust' },
    { body: 'python exploratory.py' },
    { body: 'python -m unittest discover -p "test_*.py"' },
  ], { code: 'number' }), { x: L, y: 2.5, w: 6.2, h: 4.2, fontSize: SZ.small, paraSpaceAfter: 8 });
  text(s, paras([
    { body: `Final outputs: Python ${N('final_python')} with exact pinned versions (README.md)` },
    { body: `Second machine: the baseline was regenerated on Om’s (Python ${N('om_python')}) with floating-point differences only (commit ${N('baseline_commit')})` },
    { body: `Bootstrap: ${N('boot_n')} resamples, seed ${N('boot_seed')}` },
    { body: 'Raw data never edited; every fix in data/corrections/ with a reason' },
  ], { code: '2713' }), { x: 7.2, y: 2.0, w: 5.433, h: 4.7, fontSize: SZ.small, paraSpaceAfter: 10 });
}, 'merge_data.py is offline by default and downloads only with --refresh. The digit-level agreement between machines is not stated in any repo file, so it is not on the slide.',
['README.md (Setup, Run everything)', 'docs/data_checks.md section 7', `git log ${NUM.tags['baseline-pre-rerun']}`, 'docs/price_share_robustness.md']);

def('bk_limits', 'Om', 'Small stress samples, an unstable ratio and one issuer limit what we can claim', (s) => {
  text(s, paras([
    { body: `Credit stress is one episode: ${N('credit_weeks')} weeks, ${N('credit_n')} narrowed events; Treasury summaries rest on ${N('tsy_small')} events` },
    { body: 'Price share is unbounded, so the median and aggregate are primary; that switch came after the mean results were seen' },
    { body: `Price return minus NAV return only approximates the gap change: ${N('approx_events')} events have a distribution in the window (largest gap ${N('approx_max')} bp)` },
    { body: 'NAV and the close are not struck at the same moment; the Treasury switch date is undocumented' },
    { body: 'The bottom-5% threshold uses the whole sample (look-ahead)' },
    { body: 'Many comparisons: the rate-stress and muni findings are leads, not confirmed effects' },
    { body: 'One issuer (iShares); munis rest on two funds; fund histories not fully audited' },
  ], { code: '25CF' }), { x: L, y: 2.0, w: W, h: 4.75, fontSize: SZ.small, paraSpaceAfter: 7 });
}, 'From docs/results.md section 9 and the limitations in docs/data_checks.md.', ['docs/results.md section 9', 'docs/data_checks.md Limitations', 'populations.csv (approximation check)']);

// ---- navigation slide, then the backups in section order ------------------------------------------
{
  const BK_NAV = 'Backup slides';
  pres.addSection({ title: BK_NAV });
  const s = newSlide('nav', 'SECTION_BLACK', BK_NAV, { kind: 'divider' });
  title(s, 'Backup slides for questions');
  const items = GROUPS.map((g) => {
    const who = [...new Set(g.ids.map((id) => BK[id].who))].join(', ');
    return { lead: `${RANGE(g.ids[0], g.ids[g.ids.length - 1]).replace(/^s/, 'S')}: `, body: `${g.label} (${who})`, leadColor: C.lime };
  });
  text(s, paras(items, { color: C.white }), { x: L, y: 2.25, w: W, h: 3.7, fontSize: SZ.body, paraSpaceAfter: 12 });
  text(s, 'Each backup slide names who answers it, at the bottom left.', { x: L, y: 6.05, w: W, h: 0.45, fontSize: SZ.sub, color: C.muted });
  notes(s, { presenter: 'Either', seconds: 0, script: 'Navigation only. Jump to a backup slide by typing its number and pressing Enter in slideshow mode.', sources: ['no numbers on this slide'] });
}
for (const g of GROUPS) {
  pres.addSection({ title: g.section });
  for (const id of g.ids) {
    const b = BK[id];
    if (!b) throw new Error(`backup ${id} is in GROUPS but not defined`);
    const s = newSlide(id, `BACKUP_${b.who.toUpperCase()}`, g.section, { kind: 'backup', presenter: b.who, group: g.label });
    title(s, typeof b.ttl === 'function' ? b.ttl() : b.ttl);
    b.build(s);
    notes(s, { presenter: b.who, seconds: 0, script: typeof b.noteText === 'function' ? b.noteText() : b.noteText, sources: b.sources });
  }
}
for (const id of Object.keys(BK)) if (!ORDER.includes(id)) throw new Error(`backup ${id} is defined but not placed`);
if (SLIDES.length !== ORDER.length) throw new Error(`built ${SLIDES.length} slides, ORDER has ${ORDER.length}`);

// =========================================================================================
// WRITE, THEME, POST-PROCESS
// =========================================================================================
function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
const mmss = (sec) => `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}`;

async function main() {
  // Script lengths: 80 to 120 words on every main slide except the 15-second title and 10-second close
  const mains = SLIDES.filter((x) => x.kind === 'main');
  const short = new Set(['title', 'questions']);
  for (const s of mains) {
    const n = words(s.notes.script);
    if (!short.has(s.id) && (n < 80 || n > 120)) throw new Error(`slide ${s.no} script has ${n} words; it must be 80 to 120`);
  }

  await pres.writeFile({ fileName: OUT });
  if (process.env.PPTX_SKILL_DIR) {
    const { applyTheme } = require(path.join(process.env.PPTX_SKILL_DIR, 'scripts', 'apply_theme.js'));
    await applyTheme(OUT, THEME);
  }
  // Post-process: alt text on tables; colored list markers
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT));
  let tablesDone = 0;
  for (let i = 1; i <= SLIDES.length; i++) {
    const p = `ppt/slides/slide${i}.xml`;
    let xml = await zip.file(p).async('string');
    for (const [name, alt] of Object.entries(ALT)) {
      const re = new RegExp(`(<p:cNvPr id="\\d+" name="${name}")/>`);
      if (re.test(xml)) { xml = xml.replace(re, (m, g1) => `${g1} descr="${esc(alt)}"/>`); tablesDone++; }
    }
    const dark = ['DARK_TALL', 'TITLE_BLACK', 'SECTION_BLACK'].includes(SLIDES[i - 1].master);
    if (dark) {
      xml = xml.replace(/<a:buSzPct val="100000"\/><a:buChar char="&#x2713;"\/>/g, `<a:buClr><a:srgbClr val="${C.lime}"/></a:buClr><a:buSzPct val="100000"/><a:buChar char="&#x2713;"/>`);
      xml = xml.replace(/<a:buSzPct val="100000"\/><a:buChar char="&#x2717;"\/>/g, `<a:buClr><a:srgbClr val="${C.mutedDark}"/></a:buClr><a:buSzPct val="100000"/><a:buChar char="&#x2717;"/>`);
    } else {
      xml = xml.replace(/<a:buSzPct val="100000"\/><a:buChar char="&#x(2192|25CF|2713|2013);"\/>/g, (m) => `<a:buClr><a:srgbClr val="${C.ink2}"/></a:buClr>${m}`);
    }
    zip.file(p, xml, { createFolders: false });
  }
  // The master's default style for other text (new text boxes added in PowerPoint) is 18pt; raise it to 20pt
  {
    const mp = 'ppt/slideMasters/slideMaster1.xml';
    let mx = await zip.file(mp).async('string');
    mx = mx.replace(/<p:otherStyle>[\s\S]*?<\/p:otherStyle>/, (blk) => blk.replace(/sz="(\d+)"/g, (m, v) => (Number(v) < 2000 ? 'sz="2000"' : m)));
    if (/sz="1\d{3}"|sz="\d{3}"/.test(mx)) throw new Error('slide master still has a font below 20pt');
    zip.file(mp, mx, { createFolders: false });
  }
  for (const name of Object.keys(zip.files)) if (zip.files[name].dir) zip.remove(name);
  if (tablesDone !== Object.keys(ALT).length) throw new Error(`alt text added to ${tablesDone} of ${Object.keys(ALT).length} tables`);
  fs.writeFileSync(OUT, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));

  // Bookkeeping for sources.md and the checks
  const keys = SLIDES.map((s) => ({ no: s.no, id: s.id, title: s.title, kind: s.kind, section: s.section, tracker: s.tracker || null,
    presenter: s.notes?.presenter, keys: [...s.keys], tables: [...s.tables], images: s.images }));
  fs.writeFileSync(path.join(BUILD, 'slide_keys.json'), JSON.stringify(keys, null, 1) + '\n');

  // speaker_notes.md
  const total = mains.reduce((a, s) => a + s.notes.seconds, 0);
  const by = (who) => mains.filter((s) => s.notes.presenter.startsWith(who)).reduce((a, s) => a + s.notes.seconds, 0);
  const shortNos = mains.filter((s) => short.has(s.id)).map((s) => s.no);
  const longNos = mains.filter((s) => !short.has(s.id)).map((s) => s.no);
  const md = ['# Speaker notes: How Bond ETF Discounts Close', '',
    `NU Disrupt Research talk by Om Patel and Maanya Jagannathan. Main deck about ${mmss(total)} (Om about ${mmss(by('Om'))}, Maanya about ${mmss(by('Maanya'))}), then questions.`,
    'Generated by `presentation/build/build_deck.js` from the same text as the notes inside the .pptx. Numbers come from the repo at the `final-results` tag; `presentation/sources.md` maps each one to its file and column.', '',
    `Word counts are for the spoken script only. Slides ${longNos[0]} to ${longNos[longNos.length - 1]} are 80 to 120 words. Slides ${shortNos.join(' and ')} are shorter on purpose, to fit their 15- and 10-second slots.`, '',
    '| Slide | Section | Presenter | Time | Script words | Title |', '|---|---|---|---|---|---|'];
  for (const s of mains) md.push(`| ${s.no} | ${s.tracker || (s.id === 'title' ? 'Title' : 'Close')} | ${s.notes.presenter} | ${s.notes.seconds}s | ${words(s.notes.script)} | ${s.title} |`);
  md.push('', `Total: ${mmss(total)}.`, '');
  for (const s of mains) {
    md.push(`## Slide ${s.no}. ${s.title}`, '', `**${s.notes.presenter}, about ${s.notes.seconds} seconds (${words(s.notes.script)} words)**`, '', s.notes.script.trim(), '');
    if (s.notes.example) md.push(`*Second example, if useful:* ${s.notes.example.trim()}`, '');
    if (s.notes.extra) md.push(`*Detail:* ${s.notes.extra.trim()}`, '');
    if (s.notes.question) md.push(`*Likely question:* ${s.notes.question.q} *Answer:* ${s.notes.question.a}`, '');
    md.push(`*Sources:* ${s.notes.sources.join('; ')}.`, '');
  }
  md.push('## Backup slides', '', '| Slide | Section | Answers questions | Title | Note |', '|---|---|---|---|---|');
  for (const s of SLIDES.filter((x) => x.kind !== 'main')) md.push(`| ${s.no} | ${s.group || 'Navigation'} | ${s.notes.presenter} | ${s.title} | ${s.notes.script.replace(/\|/g, '/')} |`);
  fs.writeFileSync(path.join(PRES, 'speaker_notes.md'), md.join('\n') + '\n');

  for (const s of mains) console.log(`slide ${s.no}: ${s.notes.presenter}, ${s.notes.seconds}s, ${words(s.notes.script)} words`);
  console.log(`main deck ${mmss(total)} (Om ${mmss(by('Om'))}, Maanya ${mmss(by('Maanya'))})`);
  console.log(`wrote ${OUT} (${SLIDES.length} slides, ${Object.keys(ALT).length} tables with alt text)`);
}
main().catch((e) => { console.error(e); process.exit(1); });
