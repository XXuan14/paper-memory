/* 首頁互動：知識圖譜、查筆記（關鍵字＋時間軸）。AI 聊天在 chat.js，打開分頁時才載入。
   資料全部來自 data/papers.json（由 tools/build_index.py 從 vault/ 產生）。 */

const $ = id => document.getElementById(id);

/** 建立元素。文字一律走 textContent，不用 innerHTML。 */
export function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null && v !== false) node.setAttribute(k, v);
  node.append(...children.filter(c => c != null && c !== false));
  return node;
}

const response = await fetch('data/papers.json').catch(() => null);
if (!response?.ok) {
  $('ask-out').append(el('p', { class: 'warn' }, '讀不到 data/papers.json，請重新整理頁面。（本機預覽要用 python -m http.server -d docs 8000 開啟）'));
  throw new Error('papers.json 載入失敗');
}
export const data = await response.json();
const bySlug = new Map(data.papers.map(p => [p.slug, p]));   // 已依時間與繼承順序排好
const name = p => `${p.short} ${p.year}`;

/* ── 引用 chip：點一下展開原文 ── */
export function cite(slug, id) {
  const paper = bySlug.get(slug), quote = paper?.quotes[id];
  if (!quote) return el('span', { class: 'cite bad', title: `${slug} ${id}` }, '⚠️ 找不到出處');
  const chip = el('button', { type: 'button', class: 'cite', 'aria-expanded': 'false' }, `📄 ${paper.short} p.${quote.page}`);
  let box = null;
  chip.addEventListener('click', () => {
    if (box) { box.remove(); box = null; }
    else {
      box = el('blockquote', { class: 'quote' }, `“${quote.text}”`,
        el('a', { href: paper.url }, `${name(paper)}・p.${quote.page}・${id}　看導讀 →`));
      const host = chip.closest('li, p');
      if (host.tagName === 'LI') host.append(box); else host.after(box);
    }
    chip.setAttribute('aria-expanded', String(!!box));
  });
  return chip;
}

/* ── 分頁 ── */
const tabs = [...document.querySelectorAll('[role=tab]')];
function openTab(tab) {
  for (const t of tabs) {
    t.setAttribute('aria-selected', String(t === tab));
    t.tabIndex = t === tab ? 0 : -1;
    $(t.getAttribute('aria-controls')).hidden = t !== tab;
  }
  if (tab.id === 'tab-chat') import('./chat.js');
}
tabs.forEach((tab, i) => {
  tab.addEventListener('click', () => openTab(tab));
  tab.addEventListener('keydown', e => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    const next = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
    openTab(next);
    next.focus();
  });
});

/* ── 知識圖譜 ── */
const nodes = [...document.querySelectorAll('.gn')], edges = [...document.querySelectorAll('.ge')];
let selected = null;
function select(id) {
  selected = selected === id ? null : id;
  const near = new Set([selected]);
  for (const e of edges) {
    const on = e.dataset.a === selected || e.dataset.b === selected;
    if (on) near.add(e.dataset.a).add(e.dataset.b);
    e.classList.toggle('dim', !!selected && !on);
  }
  for (const n of nodes) {
    n.classList.toggle('dim', !!selected && !near.has(n.dataset.id));
    n.setAttribute('aria-pressed', String(n.dataset.id === selected));
  }
  $('ginfo').replaceChildren(...(selected ? describe(selected) : []));
}
function describe(id) {
  const paper = bySlug.get(id);
  if (paper) return [
    el('h3', {}, name(paper)),
    el('p', {}, paper.oneliner),
    paper.builds_on.length > 0 && el('p', {}, '建立在：', paper.builds_on.map(s => name(bySlug.get(s) ?? { short: s, year: '' })).join('、')),
    paper.url && el('p', {}, el('a', { href: paper.url }, '看導讀簡報 →')),
  ].filter(Boolean);
  const concept = data.concepts.find(c => `c:${c.name}` === id);
  return [
    el('h3', {}, concept.name),
    el('p', {}, concept.definition),
    el('ul', {}, ...concept.papers.map(({ slug, role }) =>
      el('li', {}, el('a', { href: bySlug.get(slug).url ?? '#' }, name(bySlug.get(slug))), role && `：${role}`))),
  ];
}
for (const n of nodes) {
  n.addEventListener('click', () => select(n.dataset.id));
  n.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); select(n.dataset.id); }
  });
}

/* ── 查筆記：BM25（和 tools/retrieve.py 同一套公式，中文用兩字一組） ── */
const STOP_EN = new Set('a an the of to in on for and or is are was were be by with as at from that this it its we how what why do does did'.split(' '));
const FILLER = /是怎麼|怎麼樣|怎麼|如何|為什麼|為何|什麼|哪些|哪裡|一步步|發展|演進|歷史|論文|筆記|請問|有沒有|的|了|嗎|呢/g;
const words = s => (s.toLowerCase().match(/[a-z0-9]+/g) ?? []).filter(w => w.length > 1 && !STOP_EN.has(w));
const runs = s => s.match(/[\u3400-\u9fff]+/g) ?? [];
const bigrams = run => Array.from({ length: run.length - 1 }, (_, i) => run.slice(i, i + 2));
const tokenize = s => [...words(s), ...runs(s).flatMap(bigrams)];

const docs = [];
for (const p of data.papers) {
  docs.push({ slug: p.slug, kind: 'meta', text: [p.title, p.short, p.oneliner, ...p.tags, ...p.concepts].join(' ') });
  // 主張連同英文引文一起建索引，中英文都查得到
  for (const c of p.claims) docs.push({ slug: p.slug, kind: 'claim', claim: c, text: [c.text, ...c.cites.map(id => p.quotes[id].text)].join(' ') });
}
for (const c of data.concepts) docs.push({ kind: 'concept', concept: c, text: `${c.name} ${c.definition}` });
const df = new Map();
for (const d of docs) {
  d.tokens = tokenize(d.text);
  d.tf = new Map();
  for (const t of d.tokens) d.tf.set(t, (d.tf.get(t) ?? 0) + 1);
  for (const t of d.tf.keys()) df.set(t, (df.get(t) ?? 0) + 1);
}
const avgLen = docs.reduce((n, d) => n + d.tokens.length, 0) / docs.length;

function bm25(doc, query, k1 = 1.5, b = 0.75) {
  let score = 0;
  for (const t of query) {
    const tf = doc.tf.get(t);
    if (!tf) continue;
    const idf = Math.log(1 + (docs.length - df.get(t) + 0.5) / (df.get(t) + 0.5));
    score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * doc.tokens.length / avgLen));
  }
  return score;
}

/** 問題裡有多少比例的字，筆記裡出現過（0–1）。 */
function coverage(q) {
  let hit = 0, all = 0;
  for (const w of words(q)) { all += 2; if (df.has(w)) hit += 2; }
  for (const run of runs(q)) {
    if (run.length < 2) continue;
    const known = new Set(bigrams(run).flatMap((g, i) => df.has(g) ? [i, i + 1] : []));
    all += run.length;
    hit += known.size;
  }
  return all ? hit / all : 0;
}

export function search(question) {
  const q = question.replace(FILLER, ' '), query = [...new Set(tokenize(q))], cover = coverage(q);
  const scored = docs.map(d => ({ d, score: bm25(d, query) })).filter(x => x.score > 0).sort((a, b) => b.score - a.score);
  const score = new Map(), claims = new Map();
  for (const { d, score: s } of scored) {
    if (d.kind === 'concept') continue;
    const best = claims.get(d.slug) ?? claims.set(d.slug, []).get(d.slug);
    if (d.kind === 'claim') { if (best.length >= 2) continue; best.push(d.claim); }
    score.set(d.slug, (score.get(d.slug) ?? 0) + s);
  }
  const top = Math.max(0, ...score.values());
  const matched = new Set([...score].filter(([, s]) => s >= top * 0.45).map(([slug]) => slug));
  // 把相關論文的前身也拉進來，時間軸才完整
  const line = new Set(matched);
  for (const slug of line) bySlug.get(slug).builds_on.filter(s => bySlug.has(s)).forEach(s => line.add(s));
  // 概念：優先列名稱有對到的；都沒有才列定義最像的一個
  const hits = scored.filter(x => x.d.kind === 'concept').map(x => x.d.concept);
  const named = hits.filter(c => words(c.name).some(w => query.includes(w)));
  const concepts = named.length ? named.slice(0, 2) : hits.slice(0, 1);
  return { cover, concepts, steps: data.papers.filter(p => line.has(p.slug)).map(p => ({ paper: p, matched: matched.has(p.slug), claims: matched.has(p.slug) ? claims.get(p.slug) : [] })) };
}

function showAnswer(question) {
  const out = $('ask-out');
  const { cover, concepts, steps } = search(question);
  if (!steps.some(s => s.matched) || cover < 0.3) {
    out.replaceChildren(el('p', { class: 'warn' }, '筆記裡沒有找到相關的內容。目前讀過的概念有：', data.concepts.map(c => c.name).join('、')));
    return;
  }
  const shown = new Set(steps.map(s => s.paper.slug));
  out.replaceChildren(...[
    cover < 0.6 && el('p', { class: 'warn' }, '⚠️ 筆記裡只找到問題的一部分，下面的結果不一定相關。'),
    ...concepts.map(c => el('p', { class: 'cdef' }, el('b', {}, c.name), `：${c.definition}`)),
    el('ol', { class: 'timeline' }, ...steps.map(({ paper, matched, claims }) => {
      const parents = paper.builds_on.filter(s => shown.has(s)).map(s => name(bySlug.get(s)));
      return el('li', { class: matched ? 'hit' : 'context' },
        el('div', { class: 'thead' }, el('span', { class: 'year' }, String(paper.year)),
          paper.url ? el('a', { href: paper.url }, paper.short) : el('b', {}, paper.short),
          parents.length > 0 && el('span', { class: 'rel' }, `建立在 ${parents.join('、')} 之上`),
          !matched && el('span', { class: 'rel' }, '（前身）')),
        el('p', {}, paper.oneliner),
        claims.length > 0 && el('ul', {}, ...claims.map(c => el('li', {}, el('span', { class: 'secname' }, c.section), `${c.text} `, ...c.cites.map(id => cite(paper.slug, id))))));
    })),
  ].filter(Boolean));
}

$('ask-form').addEventListener('submit', e => {
  e.preventDefault();
  const q = $('ask-input').value.trim();
  if (q) showAnswer(q);
});
$('ask-sugs').addEventListener('click', e => {
  if (!(e.target instanceof HTMLButtonElement)) return;
  $('ask-input').value = e.target.textContent;
  showAnswer(e.target.textContent);
});
