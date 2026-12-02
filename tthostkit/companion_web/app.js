/* TT HostKit phone companion. Plain JavaScript, no libraries, nothing loaded from anywhere but this PC.
   Text that came from TikTok (names, chat) is only ever put on the page as text, never as markup. */
(() => {
'use strict';

// ---- languages ------------------------------------------------------------------------------
// The texts of this page are written in English, here in the code. The PC sends the catalog of the language in
// use (/api/i18n): t('text', {name: value}), tc('context', 'text') and tn('one', 'many', n) look a text up there
// and give the English when it has none. Keep every text a plain string, whole sentence, {name} for what is
// filled in: the PC's extractor (scripts/i18n_extract.py) reads them from this file. Never name a variable t, tc or tn.
const EN_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const EN_MONTHS_SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const EN_DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const EN_DAYS_SHORT = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const ENGLISH = { lang: 'en', pc: 'en', rtl: false, pseudo: false, strings: {}, plural: ['one', 'other'], number: [',', '.', '3', 1],
  months: EN_MONTHS, months_short: EN_MONTHS_SHORT, weekdays: EN_DAYS, weekdays_short: EN_DAYS_SHORT, languages: [] };
let I18N = ENGLISH, pluralRules = null;
const LANG_KEY = 'tthk.lang';                       // the language chosen on this phone; nothing kept = the PC's
const chosenLang = () => { try { return localStorage.getItem(LANG_KEY) || ''; } catch (e) { return ''; } };
// The testing language ("qps"), made here the way the PC makes it (i18n.pseudo): accented letters, about 40% longer,
// in "[!! … !!]", with {placeholders} left alone. Text still in plain English on a test run is text nobody wrapped.
const ACCENT_FROM = 'AaBbCcDdEeFfGgHhIiJjKkLlNnOoPpRrSsTtUuWwYyZz', ACCENT_TO = 'ÅåƁƀÇçÐðÉéƑƒĜĝĤĥÎîĴĵĶķĻļÑñÖöÞþŔŕŠšŦŧÛûŴŵÝýŽž';
function pseudo(text) {
  let out = '', letters = 0;
  for (let i = 0; i < text.length;) {
    const ch = text[i], next = text[i + 1] || '';
    let end = -1;
    if (ch === '{') end = text.indexOf('}', i);
    else if (ch === '<' && /[A-Za-z/]/.test(next)) end = text.indexOf('>', i);
    else if (ch === '&' && /[A-Za-z0-9#]/.test(next)) { end = text.indexOf(';', i); if (end - i > 9) end = -1; }
    if (end >= 0) { out += text.slice(i, end + 1); i = end + 1; continue; }
    const k = ACCENT_FROM.indexOf(ch);
    out += k >= 0 ? ACCENT_TO[k] : ch;
    if (/\p{L}/u.test(ch)) letters++;
    i++;
  }
  const pad = '~'.repeat(Math.ceil(letters * 0.4));
  if (pad) { const body = out.replace(/\n+$/, ''); out = body + (body.endsWith(' ') ? '' : ' ') + pad + out.slice(body.length); }
  return '[!! ' + out + ' !!]';
}
// {name} becomes its value. In a right-to-left language each value is kept apart (a bidi isolate), so a @username
// or a number keeps its own order and does not reorder the sentence around it.
function fill(text, values) {
  if (!values) return text;
  return text.replace(/\{(\w+)\}/g, (all, name) => { if (!Object.prototype.hasOwnProperty.call(values, name)) return all;
    const v = values[name] == null ? '' : String(values[name]); return I18N.rtl && v ? '\u2068' + v + '\u2069' : v; });
}
// A @username shown by itself or joined to other text by hand: kept left to right inside right-to-left text,
// or the @ would jump to the other end of the name.
const at = handle => I18N.rtl ? '\u2066@' + handle + '\u2069' : '@' + handle;
function translated(key, category) {
  let got = Object.prototype.hasOwnProperty.call(I18N.strings, key) ? I18N.strings[key] : null;
  if (got && typeof got === 'object') got = got[category] || got.other;
  return typeof got === 'string' && got ? got : null;
}
function pluralOf(n) {
  try { if (!pluralRules) pluralRules = new Intl.PluralRules(I18N.lang); return pluralRules.select(Number(n)); } catch (e) { return Number(n) === 1 ? 'one' : 'other'; }
}
function t(text, values) {
  return fill(I18N.pseudo ? pseudo(text) : translated(text, 'other') || text, values);
}
function tc(ctx, text, values) {                    // the same English words, translated differently per place: the key is "text␟context"
  return fill(I18N.pseudo ? pseudo(text) : translated(text + '\u241F' + ctx, 'other') || text, values);
}
function tn(one, many, n, values) {                 // the right plural form for n; {n} is filled with the number, grouped
  const source = Number(n) === 1 ? one : many, all = Object.assign({ n: Number.isInteger(n) ? num(n) : n }, values || {});
  return fill(I18N.pseudo ? pseudo(source) : translated(one, pluralOf(n)) || source, all);
}
// Digits are always the Western ones; how they are grouped follows the language (1,234,567 · 1.234.567 · 12,34,567).
function grouped(digits) {
  const [sep, , how, least] = I18N.number;
  if (digits.length <= 3 || digits.length < 3 + least) return digits;
  let head = digits.slice(0, -3); const parts = [], size = how === 'indian' ? 2 : 3;
  while (head.length > size) { parts.unshift(head.slice(-size)); head = head.slice(0, -size); }
  parts.unshift(head);
  return parts.join(sep) + sep + digits.slice(-3);
}
function num(n) {
  if (n == null) return '–';
  const s = Number(n).toLocaleString('en-GB'), f = I18N.number;
  if (f[0] === ',' && f[1] === '.' && f[2] === '3' && f[3] <= 1) return s;
  const m = s.match(/^(-?)([\d,]+)(?:\.(\d+))?$/);
  return m ? m[1] + grouped(m[2].replace(/,/g, '')) + (m[3] ? f[1] + m[3] : '') : s;
}
// Ask the PC for the texts: in its language, or in the one chosen on this phone (More, Language). English until it answers.
async function loadLang() {
  const want = chosenLang();
  try {
    const r = await fetch('/api/i18n' + (want ? '?lang=' + encodeURIComponent(want) : ''), { cache: 'no-store', credentials: 'same-origin' });
    if (!r.ok) return false;
    const c = await r.json();
    if (!c || typeof c.lang !== 'string' || !c.strings || typeof c.strings !== 'object') return false;
    const names = (k, len) => Array.isArray(c[k]) && c[k].length === len && c[k].every(x => typeof x === 'string' && x) ? c[k] : ENGLISH[k];
    I18N = { lang: c.lang, pc: typeof c.pc === 'string' ? c.pc : c.lang, rtl: !!c.rtl, pseudo: !!c.pseudo, strings: c.strings,
      plural: Array.isArray(c.plural) ? c.plural : ENGLISH.plural, number: Array.isArray(c.number) && c.number.length === 4 ? c.number : ENGLISH.number,
      months: names('months', 12), months_short: names('months_short', 12), weekdays: names('weekdays', 7), weekdays_short: names('weekdays_short', 7),
      languages: Array.isArray(c.languages) ? c.languages : [] };
    pluralRules = null;
  } catch (e) { return false; }
  const root = document.documentElement;
  root.lang = I18N.lang; root.dir = I18N.rtl ? 'rtl' : 'ltr';
  const nav = document.getElementById('tabs'); if (nav) nav.setAttribute('aria-label', t('Sections'));
  return true;
}

// ---- small tools ---------------------------------------------------------------------------
const $ = (s, r = document) => r.querySelector(s);
// A piece that is not there (null) is left out. The browser would otherwise write the word "null" on the page.
for (const name of ['replaceChildren', 'append']) { const real = Element.prototype[name];
  Element.prototype[name] = function (...kids) { return real.apply(this, kids.filter(k => k != null && k !== false)); }; }
const ICONS = {
  home: '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
  replay: '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="m10 9 5 3-5 3z"/>',
  chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  more: '<circle cx="5" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="19" cy="12" r="1.6"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
  back: '<path d="m15 18-6-6 6-6"/>', go: '<path d="m9 18 6-6-6-6"/>', x: '<path d="M18 6 6 18M6 6l12 12"/>',
  plus: '<path d="M12 5v14M5 12h14"/>', refresh: '<path d="M21 12a9 9 0 1 1-2.64-6.36M21 3v6h-6"/>',
  pause: '<rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/>',
  play: '<path d="m7 4 13 8-13 8z"/>', bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
  belloff: '<path d="M8.7 3A6 6 0 0 1 18 8c0 2.3.4 4 1 5.3M17 17H3s3-2 3-9c0-.7.1-1.4.3-2M10.3 21a1.94 1.94 0 0 0 3.4 0M2 2l20 20"/>',
  live: '<circle cx="12" cy="12" r="2.5"/><path d="M7.8 16.2a6 6 0 0 1 0-8.4M16.2 7.8a6 6 0 0 1 0 8.4M4.9 19.1a10 10 0 0 1 0-14.2M19.1 4.9a10 10 0 0 1 0 14.2"/>',
  gift: '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/>',
  gem: '<path d="M6 3h12l4 6-10 13L2 9z"/><path d="M11 3 8 9l4 13 4-13-3-6M2 9h20"/>',
  chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  heart: '<path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', flag: '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1zM4 22v-7"/>',
  rec: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4" fill="currentColor" stroke="none"/>',
  ext: '<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
  film: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 3v18M17 3v18M3 8h4M3 16h4M17 8h4M17 16h4M3 12h18"/>',
  down: '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>', star: '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.200l1-6.2L3 9.600l6.200-.9z"/>',
  disk: '<path d="M22 12H2M5.5 5.100 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.500-6.900A2 2 0 0 0 16.800 4H7.200a2 2 0 0 0-1.700 1.100zM6 16h.01M10 16h.01"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.900 4.900l1.400 1.400M17.700 17.700l1.400 1.400M2 12h2M20 12h2M4.900 19.100l1.400-1.400M17.700 6.300l1.400-1.400"/>',
  phone: '<rect x="6" y="2" width="12" height="20" rx="3"/><path d="M11 18h2"/>', info: '<circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>', pen: '<path d="M12 20h9M16.500 3.500a2.100 2.100 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  copy: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/>',
  up: '<path d="M3 17 9 11l4 4 8-8M15 7h6v6"/>', lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
};
const icon = (n, cls = 'i') => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('class', cls); s.innerHTML = ICONS[n] || ICONS.info; return s; };
function h(tag, attrs, ...kids) {
  const [name, ...cls] = tag.split('.');
  const el = document.createElement(name || 'div');
  if (cls.length) el.className = cls.join(' ');
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'on') for (const [ev, fn] of Object.entries(v)) el.addEventListener(ev, fn);
    else if (k === 'cls') el.className += ' ' + v;
    else if (k === 'css') el.style.cssText = v;
    else if (k in el && k !== 'list') el[k] = v;
    else el.setAttribute(k, v);
  }
  for (const k of kids.flat(Infinity)) if (k != null && k !== false) el.append(k.nodeType ? k : document.createTextNode(String(k)));
  return el;
}
const short = n => { if (n == null) return '–'; n = Number(n); const a = Math.abs(n);
  return a >= 1e9 ? (n / 1e9).toFixed(1).replace(/\.0$/, '') + 'B' : a >= 1e6 ? (n / 1e6).toFixed(1).replace(/\.0$/, '') + 'M' : a >= 1e4 ? (n / 1e3).toFixed(1).replace(/\.0$/, '') + 'K' : num(n); };
const clock = s => { s = Math.max(0, Math.floor(s)); const hh = Math.floor(s / 3600), mm = Math.floor(s % 3600 / 60), ss = s % 60;
  return (hh ? hh + ':' + String(mm).padStart(2, '0') : mm) + ':' + String(ss).padStart(2, '0'); };
const dur = s => { s = Math.max(0, s); const hh = Math.floor(s / 3600), mm = Math.round(s % 3600 / 60); return hh ? t('{h} h {m} min', { h: hh, m: mm }) : t('{m} min', { m: Math.max(1, mm) }); };
const ago = ts => { const d = Date.now() / 1000 - ts; if (d < 50) return t('just now'); if (d < 3600) return t('{n} min ago', { n: Math.round(d / 60) }); if (d < 86400) return t('{n} h ago', { n: Math.round(d / 3600) });
  if (d < 172800) return t('yesterday'); if (d < 7 * 86400) return tn('{n} day ago', '{n} days ago', Math.round(d / 86400)); return day(ts); };
// Dates. In English they are written as they always were. In another language the names of the months and days come
// from the catalog, and the order of the pieces is itself a text a translator can change. Digits stay Western.
const day = ts => { const d = new Date(ts * 1000), thisYear = d.getFullYear() === new Date().getFullYear();
  if (I18N.lang === 'en') return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: thisYear ? undefined : 'numeric' });
  const v = { day: d.getDate(), month: I18N.months_short[d.getMonth()], year: d.getFullYear() };
  return thisYear ? t('{day} {month}', v) : t('{day} {month} {year}', v); };
const when = ts => { const d = new Date(ts * 1000);
  if (I18N.lang === 'en') return d.toLocaleString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  return t('{weekday} {day} {month}, {time}', { weekday: I18N.weekdays_short[(d.getDay() + 6) % 7], day: d.getDate(), month: I18N.months_short[d.getMonth()], time: hm(ts) }); };
const hm = ts => new Date(ts * 1000).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
const bytes = b => b >= 1e9 ? t('{n} GB', { n: (b / 1e9).toFixed(1) }) : b >= 1e6 ? t('{n} MB', { n: (b / 1e6).toFixed(0) }) : b >= 1e3 ? t('{n} KB', { n: (b / 1e3).toFixed(0) }) : t('{n} B', { n: b });
const buzz = () => { try { navigator.vibrate && navigator.vibrate(8); } catch (e) { /* not every phone */ } };
const HUES = [262, 199, 338, 28, 152, 290, 12, 174];
function avatar(p, size = 44, ring = false) {
  const name = p.name || p.handle || '?';
  const css = `width:${size}px;height:${size}px;font-size:${Math.round(size * .42)}px`;
  if (p.avatar) return h('img.av', { src: p.avatar, alt: '', loading: 'lazy', css, cls: ring ? 'ring' : '' });
  let k = 0; for (const c of (p.handle || name)) k = (k * 31 + c.charCodeAt(0)) >>> 0;
  const hue = HUES[k % HUES.length];
  return h('div.av', { css: css + `;background:linear-gradient(135deg,hsl(${hue} 85% 62%),hsl(${(hue + 40) % 360} 80% 46%))`, cls: ring ? 'ring' : '' }, name.replace(/^@/, '').charAt(0).toUpperCase());
}

// ---- talking to the PC ----------------------------------------------------------------------
let META = { state: {}, insights: [], periods: [] };
async function get(path) {
  const r = await fetch(path, { cache: 'no-store', credentials: 'same-origin' });
  if (r.status === 401) { location.replace('/pair'); throw new Error('unpaired'); }
  if (!r.ok) throw new Error(r.status === 404 ? t('That is no longer there.') : t('The PC did not answer ({status}).', { status: r.status }));
  return r.json();
}
async function send(path, body) {                 // every change goes through here; the PC decides whether it is allowed
  buzz();
  try {
    const r = await fetch(path, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-TTHK': '1' }, body: JSON.stringify(body) });
    if (r.status === 401) { location.replace('/pair'); return null; }
    if (r.status === 403) { toast(t('You are signed in as view only, so nothing was changed.'), true); return null; }
    const j = await r.json();
    if (!j.ok) { toast(j.error || t('That did not work.'), true); return null; }
    return j;
  } catch (e) { toast(t('The PC could not be reached.'), true); return null; }
}
async function act(action, args = {}, done) {
  const j = await send('/api/do', { action, ...args });
  if (j && done) toast(done);
  return j;
}
// Put a text on the phone's clipboard. This page is served over plain http on the home network, where browsers do
// not offer navigator.clipboard, so the old way (select a hidden box, copy) is the one that works; the new way is tried first.
async function copyText(text) {
  let ok = false;
  try { if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); ok = true; } } catch (e) { ok = false; }
  if (!ok) { const ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
    document.body.appendChild(ta); ta.select(); ta.setSelectionRange(0, text.length);
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; } ta.remove(); }
  toast(ok ? t('Copied') : t('This browser would not copy. Press and hold the text to copy it.'), !ok);
  return ok;
}
function toast(text, bad) {
  const el = h('div.toast', { cls: bad ? 'bad' : '' }, text);
  $('#toasts').append(el);
  setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 300); }, bad ? 4200 : 2600);
}
function sheet(build) {
  const s = $('#sheet'), b = $('#sheet-back');
  s.replaceChildren(); build(s);
  s.hidden = b.hidden = false;
  const close = () => { s.hidden = b.hidden = true; s.replaceChildren(); };
  b.onclick = close;
  return close;
}
const canDo = () => !!(META.state && META.state.control);
const me = () => (META.state && META.state.me) || {};          // who this phone is paired as
const viewOnly = () => me().access === 'view';
const canNote = () => !!(META.state && META.state.notes);

// ---- the frame: bar, tabs, routes -----------------------------------------------------------
const TABS = [['home', 'home'], ['accounts', 'users'], ['lives', 'replay'], ['insights', 'chart'], ['more', 'more']];   // [route, icon]
const tabLabel = k => ({ home: t('Home'), accounts: t('Accounts'), lives: t('Replays'), insights: t('Insights'), more: t('More') })[k];
let cleanup = [], current = '', depth = 0, liveCount = 0;
const every = (ms, fn) => { const timer = setInterval(fn, ms); cleanup.push(() => clearInterval(timer)); };
function bar(title, sub, opts = {}) {
  const b = $('#bar'); b.replaceChildren();
  if (opts.back) b.append(h('button.ib.plain', { 'aria-label': t('Back'), on: { click: () => history.length > 1 && depth > 0 ? history.back() : go(opts.back) } }, icon('back', 'i flip')));
  else b.append(h('img.brand', { src: '/icon.png', alt: '' }));
  b.append(h('h1', {}, title, sub ? h('small', {}, sub) : null));
  if (viewOnly()) b.append(h('span.pill.vo', { title: t('You can look, and change nothing') }, t('View only')));
  for (const x of opts.actions || []) b.append(x);
}
function tabs(active) {
  const n = $('#tabs'); n.replaceChildren();
  for (const [k, ic] of TABS)
    n.append(h('button', { cls: k === active ? 'on' : '', 'aria-current': k === active ? 'page' : null, on: { click: () => { buzz(); go(k); } } }, icon(ic, ''), tabLabel(k),
      k === 'home' && liveCount ? h('span.dot', {}, liveCount) : null));
}
const go = (path) => { location.hash = '#/' + path; };
const skeleton = (...hs) => hs.map(x => h('div.sk', { css: `height:${x}px` }));
function fail(view, e) {
  if (String(e.message) === 'unpaired') return;
  view.replaceChildren(h('div.empty', {}, icon('info'), h('b', {}, t('Could not load this')), e.message || t('The PC could not be reached. Is TT HostKit open, and is the phone on the same Wi-Fi?'),
    h('div', { css: 'margin-top:16px' }, h('button.btn.pri', { on: { click: route } }, icon('refresh'), t('Try again')))));
}
const ROUTES = {};
async function route(soft) {
  const hash = location.hash.replace(/^#\/?/, '') || 'home';
  const [name, ...args] = hash.split('/').map(decodeURIComponent);
  const fn = ROUTES[name] || ROUTES.home;
  const view = $('#view');
  if (soft !== true) {
    cleanup.forEach(f => f()); cleanup = [];
    view.className = current && TABS.some(x => x[0] === name) && !TABS.some(x => x[0] === current.split('/')[0]) ? 'back' : '';
    view.style.animation = 'none'; void view.offsetWidth; view.style.animation = '';
    window.scrollTo(0, 0);
    current = hash;
  }
  const tab = TABS.find(x => x[0] === name) ? name : ({ account: 'accounts', people: 'accounts', person: 'accounts', live: 'lives', room: 'home', activity: 'more', search: 'more', storage: 'more' }[name] || 'home');
  tabs(tab);
  try { await fn(view, args, soft === true); } catch (e) { fail(view, e); }
  // the PC's language was changed while this phone was not listening: fetch the texts again (a phone with its own choice keeps it)
  if (!langBusy && META.state && META.state.lang && META.state.lang !== I18N.pc) { langBusy = true; try { await newTexts(); } finally { langBusy = false; } }
}
let langBusy = false;
async function newTexts() {                           // the texts again, then the screen again in them
  if (!(await loadLang())) return;
  try { META = await get('/api/meta'); } catch (e) { return; }
  route(true);
}
window.addEventListener('hashchange', () => { depth++; route(); });
window.addEventListener('scroll', () => $('#bar').classList.toggle('scrolled', window.scrollY > 4), { passive: true });

// ---- shared pieces --------------------------------------------------------------------------
const EVK = { live_start: ['live', 'live'], live_end: ['live', ''], recording_done: ['rec', 'live'], recording_start: ['rec', 'live'], new_post: ['film', 'blue'], post_takeoff: ['up', 'good'], download_done: ['down', 'blue'],
  followers_milestone: ['up', 'good'], guest_watched: ['star', 'gold'], audience_spotted: ['eye', 'gold'], profile_bio: ['pen', ''], profile_nickname: ['pen', ''], profile_avatar: ['user', ''],
  postlive: ['chart', 'good'], update: ['refresh', 'good'], keyword: ['chat', 'gold'], gift: ['gift', 'gold'] };
function eventRow(e) {
  const [ic, tone] = EVK[e.kind] || ['bell', ''];
  return h('button.row.evr', { on: { click: () => e.account_id ? go('account/' + e.account_id) : null } }, h('div.ev', { cls: tone }, icon(ic)),
    h('div.t', {}, h('b', {}, e.title), e.body ? h('span', {}, e.body) : null), h('div.e', {}, ago(e.ts)));
}
function accountRow(a) {
  return h('button.row', { on: { click: () => go('account/' + a.id) } }, avatar(a, 48, a.live),
    h('div.t', {}, h('b', {}, a.name), h('span', {}, a.followers != null ? t('{handle} · {n} followers', { handle: at(a.handle), n: short(a.followers) }) : at(a.handle))),
    a.live ? h('span.pill.live', {}, t('LIVE')) : a.issue ? h('span.pill.warn', {}, t('Issue')) : !a.enabled ? h('span.pill', {}, t('Off')) : icon('go', 'i go'));
}
function liveCard(l, withWho = true) {
  return h('button.lv', { on: { click: () => go('live/' + encodeURIComponent(l.key)) } },
    h('div.a', {}, h('b', {}, withWho ? l.name : (l.title || when(l.start))), l.open ? h('span.pill.live', {}, t('LIVE')) : l.recorded ? h('span.pill.ok', {}, t('Recorded')) : null, h('span', {}, dur(l.duration))),
    h('div.w', {}, withWho ? when(l.start) + (l.title ? ' · ' + l.title : '') : (l.title ? when(l.start) : '')),
    h('div.m', {}, h('span.d', {}, icon('gem'), short(l.diamonds)), h('span', {}, icon('eye'), l.peak != null ? short(l.peak) : '–'), h('span', {}, icon('chat'), short(l.comments)), h('span', {}, icon('gift'), short(l.gifts))));
}
function tiles(list, cls = '') {
  return h('div.tiles', { cls }, list.map(x => h(x.go ? 'button.tile' : 'div.tile', { cls: x.tone || '', on: x.go ? { click: () => go(x.go) } : null },
    h('div.k', {}, x.label), h('div.v.num', {}, typeof x.value === 'number' ? short(x.value) : x.value), x.note ? h('div.n', {}, x.note) : null)));
}
function switchRow(label, sub, on, change) {
  const sw = h('span.sw', { cls: on ? 'on' : '', role: 'switch', 'aria-checked': String(!!on) });
  return h('button.row.tight', { disabled: !canDo(), on: { click: async () => { const next = !sw.classList.contains('on'); sw.classList.toggle('on', next); if (!(await change(next))) sw.classList.toggle('on', !next); } } },
    h('div.t', {}, h('b', {}, label), sub ? h('span.wrap', {}, sub) : null), sw);
}
function leaderboard(rows, key = 'diamonds', onTap) {
  const top = Math.max(1, ...rows.map(r => r[key] || 0));
  return h('div.card.flush', {}, rows.map((r, i) => h('button.row', { on: { click: () => onTap && onTap(r) } }, h('span.rank', {}, i + 1), avatar(r, 40),
    h('div.t', {}, h('b', {}, r.name, r.noted ? icon('pen', 'nb') : null), h('div.bar', {}, h('i', { css: `width:${Math.max(3, (r[key] || 0) / top * 100)}%` }))),
    h('div.e', {}, h('b.num', {}, short(r[key])), key === 'diamonds' ? (r.money || t('diamonds')) : key))));
}
// A line or bar chart drawn as SVG; touch it to read a value.
function chart(points, { kind = 'line', label = '', fmtX = x => x, fmtY = short, height = 150 } = {}) {
  const W = 340, H = height, P = 6;
  const ys = points.map(p => Number(p[1]) || 0), lo = kind === 'bars' ? 0 : Math.min(...ys), hi = Math.max(...ys), span = (hi - lo) || 1;
  const n = points.length, X = i => kind === 'bars' ? P + (i + .5) * ((W - 2 * P) / n) : P + i * ((W - 2 * P) / Math.max(1, n - 1)), Y = v => H - P - (v - lo) / span * (H - 2 * P - 8);
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const id = 'g' + Math.random().toString(36).slice(2, 8);
  let inner = `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--accent)" stop-opacity=".45"/><stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient></defs>`;
  if (kind === 'bars') {
    const bw = Math.max(2, (W - 2 * P) / n * .68), best = ys.indexOf(hi);
    inner += ys.map((v, i) => { const y = Y(v), hh = Math.max(2, H - P - y); return `<rect x="${(X(i) - bw / 2).toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${hh.toFixed(1)}" rx="${Math.min(4, bw / 2)}" fill="${i === best ? 'var(--gold)' : 'var(--accent)'}" opacity="${i === best ? 1 : .85}"/>`; }).join('');
  } else {
    const d = ys.map((v, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1)).join(' ');
    inner += `<path d="${d} L${X(n - 1).toFixed(1)} ${H} L${X(0).toFixed(1)} ${H}Z" fill="url(#${id})"/><path d="${d}" fill="none" stroke="var(--accent)" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>`;
  }
  inner += `<line class="cur" y1="0" y2="${H}" stroke="var(--line2)" stroke-width="1" opacity="0"/><circle class="dot" r="5" fill="var(--bg)" stroke="var(--accent)" stroke-width="2.5" opacity="0"/>`;
  svg.innerHTML = inner;
  const tip = h('div.tip'), box = h('div.chart', {}, svg, tip, h('div.ax', {}, h('span', {}, fmtX(points[0][0])), label ? h('span', {}, label) : null, h('span', {}, fmtX(points[n - 1][0]))));
  const show = ev => {
    const r = svg.getBoundingClientRect(), pt = ev.touches ? ev.touches[0] : ev, fx = (pt.clientX - r.left) / r.width * W;
    let i = kind === 'bars' ? Math.floor((fx - P) / ((W - 2 * P) / n)) : Math.round((fx - P) / ((W - 2 * P) / Math.max(1, n - 1)));
    i = Math.max(0, Math.min(n - 1, i));
    const cur = svg.querySelector('.cur'), dot = svg.querySelector('.dot');
    cur.setAttribute('x1', X(i)); cur.setAttribute('x2', X(i)); cur.setAttribute('opacity', 1);
    dot.setAttribute('cx', X(i)); dot.setAttribute('cy', Y(ys[i])); dot.setAttribute('opacity', kind === 'bars' ? 0 : 1);
    tip.textContent = fmtY(ys[i]) + ' · ' + fmtX(points[i][0]); tip.style.left = Math.max(60, Math.min(r.width - 60, X(i) / W * r.width)) + 'px'; tip.style.opacity = 1;
  };
  const hide = () => { tip.style.opacity = 0; svg.querySelector('.cur').setAttribute('opacity', 0); svg.querySelector('.dot').setAttribute('opacity', 0); };
  svg.addEventListener('touchstart', show, { passive: true }); svg.addEventListener('touchmove', show, { passive: true }); svg.addEventListener('touchend', hide);
  svg.addEventListener('mousemove', show); svg.addEventListener('mouseleave', hide);
  return box;
}

// ---- notes people share: a note about a viewer, the handover note on an account. Always shown as text. ----
let saving = 0;
const editedLine = n => { if (!n || !n.ts) return ''; const v = { name: n.author, when: ago(n.ts) };
  if (n.note) return n.author ? t('Last edited by {name}, {when}', v) : t('Last edited by the owner, on the PC, {when}', v);
  return n.author ? t('Cleared by {name}, {when}', v) : t('Cleared by the owner, on the PC, {when}', v); };
function noteCard({ title, n, empty, edit, history }) {
  n = n || {};
  return h('div.card.notec', {}, h('div.nh', {}, icon('pen'), h('b', {}, title),
      n.ts && history ? h('button.lnk', { on: { click: history } }, t('History')) : null, edit ? h('button.lnk', { on: { click: edit } }, n.note ? t('Edit') : t('Write')) : null),
    n.note ? h('div.nt', {}, n.note) : h('div.note', {}, empty), n.ts ? h('div.note.by', {}, editedLine(n)) : null);
}
function editNote({ title, hint, n, max, save, done }) {
  const was = (n && n.note) || '';
  const area = h('textarea', { maxLength: max, rows: 6, placeholder: hint, value: was, 'aria-label': title });
  const left = h('span.num'), count = () => { left.textContent = t('{n} of {max}', { n: area.value.length, max }); };
  const safe = () => area.value === was || confirm(t('Close without saving what you typed?'));
  const close = sheet(s => {
    const btn = h('button.btn.pri', { on: { click: async () => { btn.disabled = true; saving = Date.now(); const r = await save(area.value); btn.disabled = false; if (!r) return; close();
      const by = r.previous && r.previous.author;
      toast(!r.changed ? t('Note saved') : by ? t('{name} changed this note while you were writing. Yours is saved; theirs is in History.', { name: by })
        : t('Someone changed this note while you were writing. Yours is saved; theirs is in History.')); done(); } } }, t('Save'));
    area.addEventListener('input', count); count();
    s.append(h('h3', {}, title), h('p', {}, t('Plain text. Everyone paired with this PC can read it, and your name is shown beside it.')), area, h('div.note.cnt', {}, left),
      h('div.two', {}, h('button.btn', { on: { click: () => safe() && close() } }, t('Cancel')), btn));
    setTimeout(() => area.focus(), 250);
  });
  $('#sheet-back').onclick = () => safe() && close();           // a tap outside never throws typed text away unasked
}
function historySheet(title, rows) {
  const close = sheet(s => s.append(h('h3', {}, title), h('p', {}, t('Every saved version, newest first.')),
    rows.length ? h('div.hist', {}, rows.map(r => h('div.hv', {}, h('div.note', {}, (r.author || t('The owner, on the PC')) + ' · ' + when(r.ts)), h('div.nt', { cls: r.note ? '' : 'gone' }, r.note || t('Cleared the note')))))
      : h('div.note', {}, t('Nothing has been saved yet.')), h('div', { css: 'margin-top:14px' }, h('button.btn.wide', { on: { click: () => close() } }, t('Close')))));
}
function stateLine(s) { return (s.paused ? t('Checking is paused') : s.checking ? t('Watching from {pc}', { pc: s.pc }) : t('Open on {pc}, not checking', { pc: s.pc })) + (s.dnd ? ' · ' + t('alerts quiet') : ''); }

// ---- Home -----------------------------------------------------------------------------------
// One section of the home screen, as the PC worked it out (home.overview): the same words and numbers as on the PC.
function homeSection(sec) {
  const head = more => h('div.sec', {}, h('h2', {}, sec.title), more || null), out = [];
  const sum = sec.summary ? h('div.note.hs', {}, sec.summary) : null;
  const acc = r => r.account_id ? () => go('account/' + r.account_id) : null;
  if (sec.id === 'recorded') {
    out.push(head(h('button', { on: { click: () => go('lives') } }, t('All lives'))), sum);
    if (sec.problems.length) out.push(h('div.card.attn', {}, h('ul.answer', {}, sec.problems.map(x => h('li', {}, x)))));
    if (sec.rows.length) out.push(h('div.card.flush', {}, sec.rows.map(r => h(r.url ? 'a.row' : 'div.row', r.url ? { href: r.url, target: '_blank', rel: 'noopener', 'aria-label': r.plays ? t('Play the recording of {name}', { name: r.name }) : t('Save the recording of {name}', { name: r.name }) } : {},
      avatar(r, 44), h('div.t', {}, h('b', {}, r.name), h('span', {}, [r.when, r.length, r.size].filter(Boolean).join(' · '))),
      r.now ? h('span.pill.rec', {}, t('REC')) : r.url ? icon(r.plays ? 'play' : 'down', 'i go') : null))));
    if (sec.missed.length) out.push(h('div.card.flush', {}, sec.missed.map(m => h(m.account_id ? 'button.row' : 'div.row', { on: m.account_id ? { click: acc(m) } : null },
      h('div.ev.gold', {}, icon('rec')), h('div.t', {}, h('b.wrap', {}, t('{name}: {what}', { name: m.name, what: m.what })), h('span.wrap', {}, [m.when, m.reason].filter(Boolean).join(' · ')))))));
  } else if (sec.id === 'usual') {
    out.push(head(), sum);
    for (const r of sec.rows) out.push(h('div.card', {}, h('button.row.hrow', { on: { click: () => r.key ? go('live/' + encodeURIComponent(r.key)) : null } }, avatar(r, 40),
        h('div.t', {}, h('b', {}, r.name), h('span', {}, [r.when, r.title].filter(Boolean).join(' · '))), icon('go', 'i go')),
      tiles(r.measures.map(m => ({ label: m.label, value: m.value_text, note: m.verdict === 'not_enough' || m.verdict === 'unknown' ? m.words : m.words + (m.usual_text ? ' (' + m.usual_text + ')' : ''),
        tone: m.verdict === 'above' ? 'good' : m.verdict === 'below' ? 'danger' : '' })), 'three')));
  } else if (sec.id === 'week') {
    out.push(head(), sum);
    out.push(h('div.card.flush', {}, sec.rows.map(r => h('button.row', { on: { click: acc(r) } }, avatar(r, 44),
      h('div.t', {}, h('b', {}, r.name), h('span', {}, [tn('{n} live', '{n} lives', r.lives), r.value, r.take_home ? t('take home {amount}', { amount: r.take_home }) : ''].filter(Boolean).join(' · '))),
      h('div.e', {}, h('b.num', { css: 'color:var(--gold)' }, short(r.diamonds)), t('diamonds'))))));
    if (sec.rows.length > 1) out.push(h('div.note.hs', {}, [t('{n} diamonds in all', { n: num(sec.diamonds) }), sec.value, sec.take_home ? t('take home {amount}', { amount: sec.take_home }) : ''].filter(Boolean).join(', ')));
  } else if (sec.id === 'thanks') {
    out.push(head(sec.text ? h('button', { on: { click: () => copyText(sec.text) } }, t('Copy all')) : null), sum);
    for (const lv of sec.lives) out.push(h('div.card', {}, h('div.thh', {}, avatar(lv, 32), h('b', {}, lv.name), h('span', {}, lv.when)),
      h('div.thp', {}, lv.people.concat(lv.returning).map(x => h('span.pill.thx', {}, x.name, x.diamonds ? h('em', {}, '◆ ' + short(x.diamonds)) : null, x.returning ? h('i', {}, t('again')) : null))),
      lv.text ? h('button.btn.wide', { css: 'margin-top:12px', on: { click: () => copyText(lv.text) } }, icon('copy'), t('Copy the thank-you')) : null));
  } else if (sec.id === 'disk') {
    out.push(head(h('button', { on: { click: () => go('storage') } }, t('Storage'))));
    out.push(h('div.card', { cls: sec.tone === 'warning' ? 'attn' : '' }, sec.rows.map(r => h('div.dk', {}, h('div.dkt', {}, h('b', {}, r.label), h('span', {}, r.text)),
      r.total ? h('div.meter', { cls: r.low ? 'low' : '' }, h('i', { css: 'width:' + Math.max(2, Math.min(100, Math.round(100 * (1 - r.free / r.total)))) + '%' })) : null)), sec.note ? h('div.note', {}, sec.note) : null));
  } else if (sec.id === 'trend') {
    if (!sec.points || sec.points.length < 2) return [];
    out.push(head(sec.account ? h('button', { on: { click: () => go('account/' + sec.account.account_id) } }, sec.account.name) : null), sum);
    out.push(h('div.card', {}, chart(sec.points, { kind: 'line', fmtX: x => day(x), fmtY: short, height: 120 })));
  }
  return out.filter(Boolean);
}
ROUTES.home = async (view, _a, soft) => {
  if (!soft) { bar('TT HostKit'); view.replaceChildren(...skeleton(64, 170, 150, 320)); }
  const d = await get('/api/home'); META.state = d.state; liveCount = d.live.length; tabs('home');
  const s = d.state, hr = new Date().getHours();
  bar('TT HostKit', null, { actions: [h('button.ib', { 'aria-label': t('Search'), on: { click: () => go('search') } }, icon('search'))] });
  const kids = [h('div.hello', {}, h('h2', {}, hr < 12 ? t('Good morning') : hr < 18 ? t('Good afternoon') : t('Good evening')), h('p', {}, h('i', { cls: s.paused || !s.checking ? 'off' : '' }), stateLine(s)))];
  if (canDo()) kids.push(h('div.acts', {},
    h('button.btn.pri', { on: { click: () => act('check', {}, t('Checking every account now')) } }, icon('refresh'), t('Check all')),
    h('button.btn', { on: { click: async () => { if (await act('pause', { on: !s.paused }, s.paused ? t('Checking resumed') : t('Checking paused'))) route(true); } } }, icon(s.paused ? 'play' : 'pause'), s.paused ? t('Resume') : t('Pause')),
    h('button.btn', { on: { click: async () => { if (await act('dnd', { on: !s.dnd }, s.dnd ? t('Alerts are back on') : t('Alerts are quiet'))) route(true); } } }, icon(s.dnd ? 'belloff' : 'bell'), s.dnd ? t('Quiet on') : t('Quiet'))));
  const liveNow = () => { if (!d.live.length) return;
    kids.push(h('div.sec', {}, h('h2', {}, t('Live now'))));
    kids.push(h('div.lives', {}, d.live.map(a => h('button.lc', { on: { click: () => go('room/' + a.handle) } },
      h('div.top', {}, avatar(a, 50), h('div', { css: 'min-width:0;flex:1' }, h('b', {}, a.name), h('span', {}, at(a.handle)))),
      h('div.ttl', {}, a.live_title || t('Live right now')),
      h('div.foot', {}, h('span.pill.live', {}, t('LIVE')), a.live_since ? h('span.pill.num', { 'data-since': a.live_since }, clock(Date.now() / 1000 - a.live_since)) : null, a.recording ? h('span.pill', {}, '● ' + t('REC')) : null,
        h('span.btn', {}, t('Open'))))))); };
  const recent = () => { kids.push(h('div.sec', {}, h('h2', {}, t('Recent activity')), h('button', { on: { click: () => go('activity') } }, t('See all'))));
    kids.push(d.recent.length ? h('div.card.flush', {}, d.recent.slice(0, 10).map(eventRow)) : h('div.empty', {}, icon('bell'), h('b', {}, t('Nothing yet')), t('Alerts appear here as the accounts you watch go live, post or change.'))); };
  if (d.attention && d.attention.length) kids.push(h('div.card.attn', { role: 'status' }, h('b', {}, t('Needs attention')), h('ul.answer', {}, d.attention.map(x => h('li', {}, x)))));
  if (!d.sections) { liveNow(); kids.push(tiles(d.tiles)); recent(); }   // the plain home, when the sections could not be worked out
  else {
    // the same sections as the home screen on the PC, in the order chosen there (Customise, on the PC)
    kids.push(tiles(d.tiles));
    if (!d.sections.some(x => x.id === 'live')) liveNow();                // a live is never hidden on the phone
    for (const sec of d.sections) { if (sec.id === 'live') liveNow(); else if (sec.id === 'activity') recent(); else kids.push(...homeSection(sec)); }
  }
  view.replaceChildren(...kids);
  if (!soft) every(1000, () => document.querySelectorAll('[data-since]').forEach(el => { el.textContent = clock(Date.now() / 1000 - Number(el.dataset.since)); }));
};

// ---- Accounts -------------------------------------------------------------------------------
ROUTES.accounts = async (view, _a, soft) => {
  if (!soft) { bar(t('Accounts')); view.replaceChildren(...skeleton(48, 420)); }
  const d = await get('/api/accounts'); META.state = d.state;
  bar(t('Accounts'), t('{n} watched', { n: d.accounts.length }));
  const list = h('div.card.flush');
  const draw = q => { const rows = d.accounts.filter(a => !q || (a.name + ' ' + a.handle).toLowerCase().includes(q)); list.replaceChildren(...(rows.length ? rows.map(accountRow) : [h('div.empty', {}, t('No account matches.'))])); };
  const keep = soft && $('#acc-q') ? $('#acc-q').value : '';
  const input = h('input', { id: 'acc-q', type: 'search', placeholder: t('Find an account'), value: keep, autocomplete: 'off', on: { input: e => draw(e.target.value.trim().toLowerCase()) } });
  draw(keep.trim().toLowerCase());
  view.replaceChildren(h('label.field', {}, icon('search'), input), d.accounts.length ? list : h('div.empty', {}, icon('users'), h('b', {}, t('No accounts yet')), t('Add a TikTok username to start watching it.')),
    canDo() ? h('button.fab', { 'aria-label': t('Add an account'), on: { click: addAccount } }, icon('plus')) : null);
};
function addAccount() {
  const close = sheet(s => {
    const input = h('input', { type: 'text', placeholder: t('username'), autocapitalize: 'none', autocomplete: 'off', autocorrect: 'off', spellcheck: false });
    const add = async () => { const r = await act('add', { handle: input.value }, t('Added. The first check is starting')); if (r) { close(); go('account/' + r.account_id); } };
    input.addEventListener('keydown', e => e.key === 'Enter' && add());
    s.append(h('h3', {}, t('Add an account')), h('p', {}, t('Any public TikTok account, yours or someone else’s. No login is needed.')),
      h('label.field', {}, h('span', { css: 'color:var(--faint);font-weight:700' }, '@'), input), h('div', { css: 'margin-top:14px' }, h('button.btn.pri.wide', { on: { click: add } }, t('Add'))));
    setTimeout(() => input.focus(), 250);
  });
}
ROUTES.account = async (view, [id, range], soft) => {
  const days = range === 'all' ? 0 : Number(range) || 30;
  if (!soft) { bar(t('Account'), null, { back: 'accounts' }); view.replaceChildren(...skeleton(210, 70, 190, 160)); }
  const d = await get(`/api/account/${id}?days=${days}`); META.state = d.state;
  const a = d.account;
  bar(a.name, at(a.handle), { back: 'accounts', actions: [h('a.ib', { href: 'https://www.tiktok.com/@' + a.handle, target: '_blank', rel: 'noopener', 'aria-label': t('Open on TikTok') }, icon('ext'))] });
  const kids = [h('div.hero', {}, avatar(a, 96, a.live), h('h2', {}, a.name), h('div.h', {}, [at(a.handle), a.verified ? t('verified') : '', a.private ? t('private') : ''].filter(Boolean).join(' · ')), a.bio ? h('div.bio', {}, a.bio) : null),
    h('div.stats', {}, [[t('Followers'), a.followers], [t('Following'), a.following], [t('Likes'), a.hearts], [t('Videos'), a.videos]].map(([k, v]) => h('div', {}, h('b.num', {}, short(v)), h('span', {}, k))))];
  if (a.issue) kids.push(h('div.card', { css: 'border-color:rgba(255,176,32,.4)' }, h('b', { css: 'color:var(--warn)' }, t('The last check had a problem')), h('div.note', {}, a.issue)));
  const hn = d.handover || {};                                            // the note for whoever is on next: first thing on the screen
  const editHand = canNote() ? () => editNote({ title: t('Handover note'), hint: t('For whoever is on next: what is planned, what was promised, what to watch for.'), n: hn, max: 500,
    save: text => send('/api/handover', { account_id: a.id, note: text, base: hn.ts || 0 }), done: () => route(true) }) : null;
  const histHand = async () => { try { historySheet(t('Handover note: history'), (await get('/api/handover/' + a.id)).history); } catch (e) { toast(t('The history could not be loaded.'), true); } };
  if (hn.note) kids.unshift(noteCard({ title: t('Handover note'), n: hn, edit: editHand, history: histHand }));
  const acts = [];
  if (a.live) acts.push(h('button.btn.live', { on: { click: () => go('room/' + a.handle) } }, icon('live'), t('Open the live')));
  if (canDo()) acts.push(h('button.btn', { on: { click: () => act('check', { account_id: a.id }, t('Checking {handle} now', { handle: at(a.handle) })) } }, icon('refresh'), t('Check now')));
  acts.push(h('button.btn', { on: { click: () => go('people/' + a.id) } }, icon('gem'), t('Supporters')));
  acts.push(h('button.btn', { on: { click: () => { localStorage.setItem('tthk.acc', a.id); go('insights'); } } }, icon('chart'), t('Insights')));
  kids.push(h('div.acts', {}, acts));
  if (!hn.note && editHand) kids.push(h('button.addnote', { on: { click: editHand } }, icon('pen'), h('span', {}, t('Leave a handover note for whoever is on next')),
    hn.ts ? h('span.lnk', { on: { click: e => { e.stopPropagation(); histHand(); } } }, t('History')) : null));
  kids.push(h('div.sec', {}, h('h2', {}, t('Follower trend'))));
  kids.push(h('div.chips', {}, [['7', t('7 days')], ['30', t('30 days')], ['90', t('90 days')], ['all', t('All')]].map(([k, l]) => h('button.chip', { cls: String(range || '30') === k ? 'on' : '', on: { click: () => { history.replaceState(null, '', `#/account/${id}/${k}`); route(true); } } }, l))));
  if (d.history.length > 1) {
    const first = d.history[0][1], last = d.history[d.history.length - 1][1], diff = last - first;
    kids.push(h('div.card', {}, h('div', { css: 'display:flex;align-items:baseline;gap:10px' }, h('b.num', { css: 'font-size:24px;font-weight:780' }, num(last)),
      h('span.num', { css: `font-weight:700;color:${diff >= 0 ? 'var(--good)' : 'var(--bad)'}` }, (diff >= 0 ? '+' : '') + num(diff))), chart(d.history, { fmtX: day, fmtY: num })));
  } else kids.push(h('div.card', {}, h('div.note', { css: 'margin:0' }, t('Not enough readings in this range yet. The app notes the follower count each time it checks.'))));
  kids.push(h('div.sec', {}, h('h2', {}, t('On this account'))));
  const set = (key, done) => async on => !!(await act('set', { account_id: a.id, key, on }, done(on)));
  kids.push(h('div.card.flush', {}, switchRow(t('Watch this account'), t('Check it for lives, posts and changes'), d.switches.enabled, set('enabled', on => on ? t('Watching again') : t('No longer watched'))),
    switchRow(t('Alerts'), t('Pop-ups and phone alerts for this account'), d.switches['notify.enabled'], set('notify.enabled', on => on ? t('Alerts on') : t('Alerts off'))),
    switchRow(t('Record every live'), t('Start recording by itself when it goes live'), d.switches['live.auto_record'], set('live.auto_record', on => on ? t('Lives will be recorded') : t('Lives will not be recorded')))));
  if (!canDo()) kids.push(h('div.note', {}, viewOnly() ? t('You are signed in as view only, so these cannot be changed from this phone.') : t('Changes from the phone are switched off in the app’s settings on the PC.')));
  kids.push(h('div.sec', {}, h('h2', {}, t('Lives')), d.lives.length ? h('button', { on: { click: () => { localStorage.setItem('tthk.lives', a.id); go('lives'); } } }, t('See all')) : null));
  kids.push(...(d.lives.length ? d.lives.slice(0, 5).map(l => liveCard(l, false)) : [h('div.card', {}, h('div.note', { css: 'margin:0' }, t('No lives saved yet. When this account goes live, its chat, gifts and recording are kept here.')))]));
  if (d.posts.length) {
    kids.push(h('div.sec', {}, h('h2', {}, t('Latest posts'))));
    kids.push(h('div.grid', {}, d.posts.map(p => {
      const open = () => p.video ? sheet(s => s.append(h('h3', {}, p.title || t('Post')), h('p', {}, [p.ts ? day(p.ts) : '', p.views != null ? t('{n} views', { n: short(p.views) }) : ''].filter(Boolean).join(' · ')), h('video', { src: p.video, controls: true, autoplay: true, playsInline: true }))) : p.url && (/^https:\/\//.test(p.url || '') && window.open(p.url, '_blank', 'noopener'));
      return h('button.post', { 'aria-label': p.title || t('Post'), on: { click: open } }, p.thumb ? h('img', { src: p.thumb, alt: '', loading: 'lazy' }) : null, p.video ? h('span.pl', {}, icon('play', '')) : null,
        h('span.m', {}, p.views != null ? [icon('eye', ''), short(p.views)] : p.ts ? day(p.ts) : ''));
    })));
  }
  view.replaceChildren(...kids);
};

// ---- Replays --------------------------------------------------------------------------------
ROUTES.lives = async (view, _a, soft) => {
  if (!soft) { bar(t('Replays')); view.replaceChildren(...skeleton(40, 110, 110, 110, 110)); }
  const sel = localStorage.getItem('tthk.lives') || '';
  const [accs, d] = await Promise.all([get('/api/accounts'), get('/api/lives?limit=60' + (sel ? '&account=' + sel : ''))]);
  bar(t('Replays'), t('Every saved live'));
  const pick = v => { v ? localStorage.setItem('tthk.lives', v) : localStorage.removeItem('tthk.lives'); route(true); };
  view.replaceChildren(h('div.chips', {}, h('button.chip', { cls: sel ? '' : 'on', on: { click: () => pick('') } }, t('All')),
    accs.accounts.map(a => h('button.chip', { cls: String(a.id) === sel ? 'on' : '', on: { click: () => pick(String(a.id)) } }, a.name))),
    ...(d.lives.length ? d.lives.map(l => liveCard(l, !sel)) : [h('div.empty', {}, icon('replay'), h('b', {}, t('No lives saved yet')), t('When an account you watch goes live, the app keeps its chat, gifts and battles, and the video if recording is on.'))]));
};
ROUTES.live = async (view, [key]) => {
  bar(t('Replay'), null, { back: 'lives' }); view.replaceChildren(...skeleton(200, 90, 44, 400));
  const d = await get('/api/live/' + encodeURIComponent(key));
  const l = d.live, parts = d.parts.filter(p => p.plays);
  bar(l.name, when(l.start), { back: 'lives' });
  let video = null, part = 0, rows = [], shown = [], following = true, filter = '', query = '', drawn = 0, nowEl = null;
  const pos = () => video ? parts[part].at + video.currentTime : 0;
  const seek = at => {
    if (!video) return;
    let n = 0; parts.forEach((p, i) => { if (at >= p.at - 1) n = i; });
    const to = Math.max(0, at - parts[n].at);
    if (n !== part) { part = n; video.src = parts[n].url; video.addEventListener('loadedmetadata', () => { video.currentTime = to; video.play().catch(() => {}); }, { once: true }); drawParts(); }
    else { video.currentTime = to; video.play().catch(() => {}); }
    buzz();
  };
  const partsBox = h('div.parts');
  const drawParts = () => partsBox.replaceChildren(...(parts.length > 1 ? parts.map((p, i) => h('button.chip', { cls: i === part ? 'on' : '', on: { click: () => seek(p.at) } }, t('Part {n}', { n: i + 1 }) + ' · ' + clock(p.at))) : []));
  const kids = [];
  if (parts.length) {
    video = h('video', { src: parts[0].url, controls: true, playsInline: true, preload: 'metadata' });
    video.addEventListener('ended', () => { if (part + 1 < parts.length) seek(parts[part + 1].at); });
    drawParts();
    kids.push(h('div.player', {}, video, parts.length > 1 ? partsBox : null));
    cleanup.push(() => { video.pause(); video.removeAttribute('src'); video.load(); });
  } else kids.push(h('div.card', {}, h('b', {}, d.parts.length ? t('The recording cannot play in a phone browser') : l.open ? t('This live is still on') : t('No recording for this live')),
    h('div.note', {}, d.parts.length ? t('It was saved as {format}. Recordings saved as MP4 play here; set that in Settings, Live, Recording format.', { format: d.parts[0].name.split('.').pop().toUpperCase() })
      : t('The chat, gifts and numbers were still saved, and are below. Switch on “Record every live” for this account to keep the video too.'))));
  kids.push(tiles([{ label: t('Diamonds'), value: l.diamonds, note: d.money, tone: 'gold' }, { label: t('Peak viewers'), value: l.peak == null ? '–' : l.peak, note: l.avg != null ? t('average {n}', { n: short(l.avg) }) : '' },
    { label: t('Comments'), value: l.comments }, { label: t('Length'), value: dur(l.duration), note: t('{gifters} gifters · {follows} follows', { gifters: num(l.gifters), follows: num(l.follows) }) }]));
  const body = h('div');
  const TABSX = [['chat', t('Chat')], ['gifters', t('Gifters')], ['moments', t('Moments')], ['chart', t('Chart')], ['guests', t('Guests')]].filter(x => x[0] !== 'guests' || d.guests.length);
  let tab = 'chat';
  const seg = h('div.seg', {}, TABSX.map(([k, label]) => h('button', { cls: k === tab ? 'on' : '', 'data-k': k, on: { click: () => { tab = k; seg.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === k)); draw(); } } }, label)));
  kids.push(seg, body);
  const followBtn = h('button.follow', { hidden: true, on: { click: () => { following = true; followBtn.hidden = true; sync(true); } } }, icon('play', ''), t('Follow the video'));
  kids.push(followBtn);
  const line = r => { const el = h('button.cl', { cls: r[1], on: { click: () => seek(r[0]) } }, h('time', {}, clock(r[0])),
    h('div', {}, r[2] ? h('b', {}, r[2]) : null, r[3], r[1] === 'g' && r[4] ? h('em', {}, '◆ ' + num(r[4])) : null)); el._at = r[0]; return el; };
  const list = h('div.chat'), sentinel = h('div', { css: 'height:1px' });
  const more = () => { const next = shown.slice(drawn, drawn + 150); next.forEach(r => list.insertBefore(line(r), sentinel)); drawn += next.length; };
  const refill = () => { shown = rows.filter(r => (!filter || r[1] === filter) && (!query || (r[2] + ' ' + r[3]).toLowerCase().includes(query))); drawn = 0; list.replaceChildren(sentinel); more();
    if (!shown.length) list.prepend(h('div.empty', {}, rows.length ? t('Nothing matches.') : t('Nothing was said or given in this live.'))); };
  const io = new IntersectionObserver(es => es.some(e => e.isIntersecting) && more(), { rootMargin: '600px' });
  io.observe(sentinel); cleanup.push(() => io.disconnect());
  // keep the chat in step with the video: the line being said is marked, and kept in view while following
  const sync = force => {
    if (!video || tab !== 'chat' || !shown.length) return;
    const p = pos(); let lo = 0, hi = shown.length - 1, i = -1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (shown[m][0] <= p) { i = m; lo = m + 1; } else hi = m - 1; }
    if (i < 0) return;
    while (drawn <= i) more();
    const el = list.children[i];
    if (el === nowEl && !force) return;
    if (nowEl) nowEl.classList.remove('now');
    nowEl = el; el.classList.add('now');
    if (following && (!video.paused || force)) el.scrollIntoView({ block: 'center', behavior: 'smooth' });
  };
  if (video) { every(700, sync); video.addEventListener('seeked', () => sync(true));
    const stop = () => { if (!video.paused && following) { following = false; followBtn.hidden = false; } };
    window.addEventListener('touchmove', stop, { passive: true }); cleanup.push(() => window.removeEventListener('touchmove', stop)); }
  const draw = () => {
    followBtn.hidden = !(tab === 'chat' && video && !following);
    if (tab === 'chat') {
      body.replaceChildren(h('label.field', {}, icon('search'), h('input', { type: 'search', placeholder: t('Search the chat'), value: query, on: { input: e => { query = e.target.value.trim().toLowerCase(); refill(); } } })),
        h('div.chips', {}, [['', t('Everything')], ['c', t('Chat')], ['g', t('Gifts')], ['f', t('Follows')], ['u', t('Guests')], ['b', t('Battles')]].map(([k, label]) => h('button.chip', { cls: k === filter ? 'on' : '', on: { click: e => { filter = k; e.target.parentNode.querySelectorAll('.chip').forEach(c => c.classList.remove('on')); e.target.classList.add('on'); refill(); } } }, label))), list);
      refill();
    } else if (tab === 'gifters') body.replaceChildren(d.gifters.length ? leaderboard(d.gifters, 'diamonds', r => d.account && r.id && go(`person/${d.account.id}/${encodeURIComponent(r.id)}`)) : h('div.empty', {}, icon('gift'), t('No gifts in this live.')));
    else if (tab === 'moments') body.replaceChildren(d.moments.length ? h('div.card.flush', {}, d.moments.map(m => h('button.row', { on: { click: () => seek(m.at) } },
      h('div.ev', { cls: m.kind === 'gift' ? 'gold' : m.kind === 'chat' ? 'blue' : m.kind === 'follow' ? 'good' : m.kind === 'marker' ? 'live' : '' }, icon({ gift: 'gift', chat: 'chat', follow: 'user', viewers: 'eye', marker: 'flag' }[m.kind] || 'star')),
      h('div.t', {}, h('b', {}, m.label), h('span', {}, m.detail)), h('div.e.num', {}, clock(m.at))))) : h('div.empty', {}, icon('star'), t('No stand-out moments were found in this live.')));
    else if (tab === 'guests') body.replaceChildren(h('div.card.flush', {}, d.guests.map(g => h('button.row', { on: { click: () => seek(g.at) } }, avatar(g, 40), h('div.t', {}, h('b', {}, g.name), h('span', {}, g.handle ? at(g.handle) : '')), h('div.e', {}, h('b.num', {}, clock(g.at)), t('on for {time}', { time: dur(g.stayed) }))))));
    else { const v = d.series.filter(s => s[1] != null).map(s => [s[0], s[1]]), g = d.series.map(s => [s[0], s[2]]);
      body.replaceChildren(v.length > 1 ? h('div.card', {}, h('b', {}, t('Viewers')), chart(v, { fmtX: clock, fmtY: num })) : null, g.some(p => p[1]) ? h('div.card', {}, h('b', {}, t('Diamonds, minute by minute')), chart(g, { kind: 'bars', fmtX: clock, fmtY: num })) : null,
        v.length < 2 && !g.some(p => p[1]) ? h('div.empty', {}, icon('chart'), t('There are no numbers to chart for this live.')) : null); }
  };
  view.replaceChildren(...kids);
  draw();
  for (let start = 0, total = 1; start < total;) {                         // the whole chat, a few thousand lines at a time
    const page = await get(`/api/live/${encodeURIComponent(key)}/timeline?start=${start}&count=4000`);
    if (current.split('/')[0] !== 'live') return;
    rows = rows.concat(page.rows); total = page.total; start += page.rows.length || total;
    if (tab === 'chat') refill();
  }
};

// ---- a live that is on now --------------------------------------------------------------------
ROUTES.room = async (view, [handle]) => {
  bar(t('Live'), at(handle), { back: 'home' }); view.replaceChildren(...skeleton(130, 180, 300));
  let last = 0, first = true;
  const stats = h('div'), lead = h('div'), chat = h('div.chat'), head = h('div');
  const load = async () => {
    const d = await get('/api/now/' + encodeURIComponent(handle)); META.state = d.state;
    const a = d.account;
    bar(a.name, a.live ? t('Live now') : t('Not live'), { back: 'home', actions: [h('a.ib', { href: `https://www.tiktok.com/@${a.handle}/live`, target: '_blank', rel: 'noopener', 'aria-label': t('Open the live on TikTok') }, icon('ext'))] });
    const acts = [];
    if (canDo() && a.live) acts.push(h('button.btn', { cls: a.recording ? 'live' : 'pri', on: { click: async () => { if (await act('record', { handle: a.handle }, a.recording ? t('Stopping the recording') : t('Starting to record'))) setTimeout(load, 1500); } } }, icon('rec'), a.recording ? t('Stop recording') : t('Record')));
    if (canDo() && d.connected) acts.push(h('button.btn', { on: { click: () => act('mark', { handle: a.handle }, t('Moment marked')) } }, icon('flag'), t('Mark moment')));
    head.replaceChildren(h('div.card', { css: 'display:flex;align-items:center;gap:14px' }, avatar(a, 60, a.live), h('div', { css: 'flex:1;min-width:0' }, h('b', { css: 'display:block;font-size:17px' }, d.title || a.live_title || (a.live ? t('Live right now') : t('Not live at the moment'))),
      h('div.note', { css: 'margin-top:4px;display:flex;gap:6px;flex-wrap:wrap' }, a.live ? h('span.pill.live', {}, t('LIVE')) : null, a.recording ? h('span.pill.rec', {}, t('REC')) : null, d.started ? h('span.pill.num', { 'data-since': d.started }, clock(Date.now() / 1000 - d.started)) : null))), acts.length ? h('div.acts', {}, acts) : null);
    if (!d.connected) { stats.replaceChildren(h('div.card', {}, h('b', {}, a.live ? t('The app is not connected to this live’s chat') : t('This account is not live')), h('div.note', {}, a.live ? t('The numbers appear here once the app has joined the room. That is the “Auto-connect to live chat” setting on the PC.') : t('When it goes live, the viewers, gifts and chat show here as they happen.')))); lead.replaceChildren(); chat.replaceChildren(); return; }
    stats.replaceChildren(tiles([{ label: t('Watching now'), value: d.viewers, note: t('peak {n}', { n: short(d.peak) }), tone: 'live' }, { label: t('Diamonds'), value: d.diamonds, note: d.money, tone: 'gold' },
      { label: t('Comments'), value: d.comments }, { label: t('Likes'), value: d.likes }, { label: t('Gifts'), value: d.gifts }, { label: t('New followers'), value: d.follows }]));
    lead.replaceChildren(d.gifters.length ? h('div.sec', {}, h('h2', {}, t('Top gifters so far'))) : null, d.gifters.length ? leaderboard(d.gifters.slice(0, 5), 'diamonds', r => r.id && go(`person/${a.id}/${encodeURIComponent(r.id)}`)) : null);
    const fresh = d.chat.filter(r => r[0] > last);
    if (first) chat.replaceChildren(h('div.sec', { css: 'margin-bottom:6px' }, h('h2', {}, t('Chat'))));
    const near = window.innerHeight + window.scrollY > document.body.scrollHeight - 220;
    for (const r of fresh) { chat.append(h('div.cl', { cls: r[1] }, h('time', {}, hm(r[0])), h('div', {}, r[2] ? h('b', {}, r[2]) : null, r[3], r[1] === 'g' && r[4] ? h('em', {}, '◆ ' + num(r[4])) : null))); last = r[0]; }
    while (chat.children.length > 220) chat.children[1].remove();
    if (fresh.length && !first && near) window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });
    first = false;
  };
  view.replaceChildren(head, stats, lead, chat);
  await load();
  every(2500, () => load().catch(() => {}));
  every(1000, () => document.querySelectorAll('[data-since]').forEach(el => { el.textContent = clock(Date.now() / 1000 - Number(el.dataset.since)); }));
};

// ---- Insights -------------------------------------------------------------------------------
ROUTES.insights = async (view, [tabArg], soft) => {
  if (!soft) { bar(t('Insights')); view.replaceChildren(...skeleton(40, 40, 120, 200, 240)); }
  const accs = (await get('/api/accounts')).accounts;
  if (!accs.length) { view.replaceChildren(h('div.empty', {}, icon('chart'), h('b', {}, t('No accounts yet')), t('Add an account first; its lives are analysed here.'))); return; }
  let acc = localStorage.getItem('tthk.acc'); if (!accs.some(a => String(a.id) === acc)) acc = String(accs[0].id);
  const period = localStorage.getItem('tthk.period') || '30', tab = tabArg || localStorage.getItem('tthk.tab') || 'overview';
  const re = () => route(true);
  const top = [h('div.pick', {}, h('select.sel', { 'aria-label': t('Account'), on: { change: e => { localStorage.setItem('tthk.acc', e.target.value); re(); } } }, accs.map(a => h('option', { value: a.id, selected: String(a.id) === acc }, a.name))),
    h('select.sel', { 'aria-label': t('Period'), on: { change: e => { localStorage.setItem('tthk.period', e.target.value); re(); } } }, META.periods.map(([k, label]) => h('option', { value: k, selected: k === period }, label)))),
    h('div.chips', {}, META.insights.map(([k, label]) => h('button.chip', { cls: k === tab ? 'on' : '', 'data-k': k, on: { click: () => { localStorage.setItem('tthk.tab', k); history.replaceState(null, '', '#/insights/' + k); re(); } } }, label)))];
  const body = h('div', {}, skeleton(110, 180, 220));
  view.replaceChildren(...top, body);
  const on = view.querySelector('.chip.on'); if (on) on.scrollIntoView({ inline: 'center', block: 'nearest' });
  const d = await get(`/api/insight/${tab}?account=${acc}&period=${period}`);
  bar(t('Insights'), d.lives != null ? tn('{n} live in this period', '{n} lives in this period', d.lives) : null);
  const v = d.view;
  if (!v) { body.replaceChildren(h('div.empty', {}, icon('chart'), d.empty || t('Nothing to show.'))); return; }
  const kids = [h('div.card', {}, h('h3', { css: 'font-size:19px;font-weight:760;letter-spacing:-.01em' }, v.title), v.answer.length ? h('ul.answer', { css: 'margin:10px 0 0;padding:0' }, v.answer.map(x => h('li', {}, x))) : d.empty ? h('div.note', {}, d.empty) : null)];
  if (v.tiles.length) kids.push(tiles(v.tiles.map(x => ({ label: x.label, value: x.value, note: x.note, tone: x.tone }))));
  const draw = c => { if (c && c.points.length > 1) { const line = c.kind === 'line';
    kids.push(h('div.card', {}, c.label ? h('b', {}, c.label) : null, chart(c.points, { kind: line ? 'line' : 'bars', fmtX: x => line && typeof x === 'number' && x > 1e9 ? day(x) : String(x), fmtY: num }))); } };
  draw(v.chart);
  // every table says what each of its columns is (kinds: {column: "person" | "chip" | "number" | "text"}), worked out on
  // the PC the same way its own tables are; a column that is not named is plain text
  const kindOf = (part, i) => String((part.kinds && part.kinds[i]) || 'text');
  const colCls = k => k === 'number' ? 'r num' : k === 'person' ? 'who' : '';
  const toneOf = x => { const s = String(x).toLowerCase().replace(/\s+/g, ' ').trim(), tones = v.tones || {}; return tones[s] || tones[s.split(',')[0].trim()] || 'neutral'; };
  const person = c => { const s = String(c || '').trim(); let m = s.match(/^(.*?)\s*\(@([^)]+)\)$/) || s.match(/^(.*\S)\s+@(\S+)$/);
    if (!m && /^@\S+$/.test(s)) m = [s, '', s.slice(1)];
    return m ? h('td.who', {}, h('span.pn', {}, m[1] || at(m[2])), m[1] ? h('span.ph', {}, at(m[2])) : null) : h('td.who', {}, s); };
  const cell = (part, c, i) => { const k = kindOf(part, i);
    return k === 'chip' && c ? h('td', {}, h('span.cchips', {}, String(c).split(/\s*[,;]\s*/).filter(Boolean).map(x => h('span.pill', { cls: 't-' + toneOf(x) }, x))))
      : k === 'person' ? person(c) : h('td', { cls: colCls(k) }, c); };
  if (v.actions && v.actions.length) kids.push(h('div.acts', {}, v.actions.map(a => h('button.btn', { title: a.tip || '', 'aria-label': a.label, on: { click: () => copyText(a.copy) } }, icon('copy'), a.label))));
  for (const part of v.tables) kids.push(h('div.card', {}, h('b', {}, part.title), h('div.tbl', {}, h('table', {}, h('thead', {}, h('tr', {}, part.headers.map((x, i) => h('th', { cls: colCls(kindOf(part, i)) }, x)))), h('tbody', {}, part.rows.map(r => h('tr', {}, r.map((c, i) => cell(part, c, i))))))),
    part.more ? h('div.note', {}, t('{n} more rows are in the app on the PC.', { n: part.more })) : null));
  (v.more || []).forEach(draw);
  if (v.note) kids.push(h('div.note', { css: 'padding:0 4px' }, v.note));
  body.replaceChildren(...kids);
};

// ---- People ---------------------------------------------------------------------------------
ROUTES.people = async (view, [id, period], soft) => {
  period = period || 'all';
  if (!soft) { bar(t('Supporters'), null, { back: 'account/' + id }); view.replaceChildren(...skeleton(40, 460)); }
  const d = await get(`/api/people/${id}?period=${period}`);
  bar(t('Supporters'), d.account.name + ' · ' + t('{n} lives', { n: d.lives }), { back: 'account/' + id });
  view.replaceChildren(h('div.chips', {}, META.periods.map(([k, label]) => h('button.chip', { cls: k === period ? 'on' : '', on: { click: () => { history.replaceState(null, '', `#/people/${id}/${k}`); route(true); } } }, label))),
    d.people.length ? leaderboard(d.people, 'diamonds', r => r.id && go(`person/${id}/${encodeURIComponent(r.id)}`)) : h('div.empty', {}, icon('gem'), h('b', {}, t('Nobody yet')), t('People who chat or send gifts in this account’s lives are listed here.')));
};
ROUTES.person = async (view, [aid, uid], soft) => {
  if (!soft) { bar(t('Supporter'), null, { back: 'people/' + aid }); view.replaceChildren(...skeleton(180, 90, 300)); }
  const d = await get(`/api/person/${aid}/${encodeURIComponent(uid)}`), p = d.person;
  if (d.state) META.state = d.state;
  const nt = d.note;                                                      // null when notes are kept on the PC only
  const note = !nt ? null : noteCard({ title: t('Note'), n: nt, empty: canNote() ? t('No note yet. Write what is worth remembering: a birthday, what they like, what was promised.') : t('Nobody has written a note about this person yet.'),
    edit: canNote() ? () => editNote({ title: t('Note about {name}', { name: p.name }), hint: t('A birthday, what they like, what was promised…'), n: nt, max: 2000,
      save: text => send('/api/note', { user: uid, note: text, base: nt.ts || 0 }), done: () => route(true) }) : null,
    history: async () => { try { historySheet(t('Note: history'), (await get('/api/notes/' + encodeURIComponent(uid))).history); } catch (e) { toast(t('The history could not be loaded.'), true); } } });
  bar(p.name, p.handle ? at(p.handle) : null, { back: 'people/' + aid, actions: d.tiktok ? [h('a.ib', { href: d.tiktok, target: '_blank', rel: 'noopener', 'aria-label': t('Open on TikTok') }, icon('ext'))] : [] });
  view.replaceChildren(h('div.hero', {}, avatar(p, 88), h('h2', {}, p.name), p.handle ? h('div.h', {}, at(p.handle)) : null),
    tiles([{ label: t('Diamonds'), value: d.diamonds, note: d.money, tone: 'gold' }, { label: t('Gifts'), value: d.gifts }, { label: t('Lives seen in'), value: d.lives.length }], 'three'), note,
    h('div.sec', {}, h('h2', {}, t('Live by live'))), h('div.card.flush', {}, d.lives.map(l => h('button.row.tight', { on: { click: () => go('live/' + encodeURIComponent(l.key)) } }, h('div.t', {}, h('b', {}, when(l.start)), h('span', {}, (l.title || t('Live')) + ' · ' + t('{n} comments', { n: l.comments }))), h('div.e', {}, h('b.num', { css: l.diamonds ? 'color:var(--gold)' : '' }, short(l.diamonds)), t('diamonds')), icon('go', 'i go')))),
    h('div.sec', {}, h('h2', {}, t('Latest from them'))), h('div.chat', {}, d.said.map(s => h('div.cl', { cls: s[1] }, h('time', { css: 'width:74px' }, day(s[0])), h('div', {}, s[2], s[1] === 'g' && s[3] ? h('em', {}, '◆ ' + num(s[3])) : null)))));
};

// ---- More: activity, search, storage, this phone ----------------------------------------------
ROUTES.activity = async (view, _a, soft) => {
  if (!soft) { bar(t('Activity'), null, { back: 'more' }); view.replaceChildren(...skeleton(48, 40, 500)); }
  let kinds = '', q = '', rows = [], more = false;
  const list = h('div.card.flush'), chips = h('div.chips'), foot = h('div', { css: 'margin-top:12px' });
  const NAMES = { live_start: t('Went live'), live_end: t('Live ended'), recording_done: t('Recordings'), new_post: t('New posts'), post_takeoff: t('Posts taking off'), download_done: t('Saved posts'), followers_milestone: t('Milestones'), guest_watched: t('Guests'),
    audience_spotted: t('Spotted'), profile_bio: t('Bio changes'), profile_nickname: t('Name changes'), profile_avatar: t('Picture changes'), postlive: t('After a live'), update: t('Updates') };
  const draw = () => { list.replaceChildren(...(rows.length ? rows.map(eventRow) : [h('div.empty', {}, t('Nothing matches.'))])); foot.replaceChildren(more ? h('button.btn.wide', { on: { click: () => load(true) } }, t('Show older')) : null); };
  const load = async older => { const d = await get(`/api/activity?kinds=${kinds}&q=${encodeURIComponent(q)}${older && rows.length ? '&before=' + rows[rows.length - 1].ts : ''}`);
    rows = older ? rows.concat(d.events) : d.events; more = d.more;
    if (d.kinds.length && !chips.children.length) chips.replaceChildren(h('button.chip.on', { 'data-k': '', on: { click: pick } }, t('Everything')), ...d.kinds.map(k => h('button.chip', { 'data-k': k, on: { click: pick } }, NAMES[k] || k.replace(/_/g, ' '))));
    draw(); };
  const pick = e => { kinds = e.target.dataset.k; chips.querySelectorAll('.chip').forEach(c => c.classList.toggle('on', c === e.target)); load(); };
  let timer; const input = h('input', { type: 'search', placeholder: t('Search activity'), on: { input: e => { clearTimeout(timer); timer = setTimeout(() => { q = e.target.value.trim(); load(); }, 250); } } });
  view.replaceChildren(h('label.field', {}, icon('search'), input), chips, list, foot);
  await load();
};
ROUTES.search = async (view) => {
  bar(t('Search'), null, { back: 'home' });
  const out = h('div'); let timer;
  const run = async q => { if (q.length < 2) { out.replaceChildren(h('div.empty', {}, icon('search'), t('Search accounts, people seen in lives, and activity.'))); return; }
    const d = await get('/api/search?q=' + encodeURIComponent(q)); const kids = [];
    if (d.accounts.length) kids.push(h('div.sec', {}, h('h2', {}, t('Accounts'))), h('div.card.flush', {}, d.accounts.map(accountRow)));
    if (d.people.length) kids.push(h('div.sec', {}, h('h2', {}, t('People'))), h('div.card.flush', {}, d.people.map(p => h(p.handle ? 'a.row' : 'div.row', { href: p.handle ? 'https://www.tiktok.com/@' + p.handle : null, target: '_blank', rel: 'noopener' }, avatar(p, 44), h('div.t', {}, h('b', {}, p.name), h('span', {}, p.handle ? at(p.handle) : '')), p.handle ? icon('ext', 'i go') : null))));
    if (d.events.length) kids.push(h('div.sec', {}, h('h2', {}, t('Activity'))), h('div.card.flush', {}, d.events.map(eventRow)));
    out.replaceChildren(...(kids.length ? kids : [h('div.empty', {}, h('b', {}, t('Nothing found')), t('Try a shorter word or a username.'))])); };
  const input = h('input', { type: 'search', placeholder: t('Search'), autocomplete: 'off', on: { input: e => { clearTimeout(timer); timer = setTimeout(() => run(e.target.value.trim()).catch(() => {}), 220); } } });
  view.replaceChildren(h('label.field', {}, icon('search'), input), out); run(''); setTimeout(() => input.focus(), 200);
};
ROUTES.storage = async (view) => {
  bar(t('Storage'), t('On the PC'), { back: 'more' }); view.replaceChildren(...skeleton(120, 360));
  const d = await get('/api/storage'), total = d.folders.reduce((s, f) => s + f.bytes, 0) || 1;
  view.replaceChildren(d.disk ? h('div.card', {}, h('div', { css: 'display:flex;justify-content:space-between;align-items:baseline' }, h('b', { css: 'font-size:22px;font-weight:780' }, t('{size} free', { size: bytes(d.disk.free) })), h('span.note', { css: 'margin:0' }, t('of {size}', { size: bytes(d.disk.total) }))),
    h('div.bar', { css: 'height:9px;margin-top:12px' }, h('i', { css: `width:${(1 - d.disk.free / d.disk.total) * 100}%` }))) : null,
    h('div.sec', {}, h('h2', {}, t('What TT HostKit has saved'))), h('div.card.flush', {}, d.folders.map(f => h('div.row.tight', {}, h('div.t', {}, h('b', {}, f.label), h('div.bar', {}, h('i', { css: `width:${Math.max(f.bytes ? 2 : 0, f.bytes / total * 100)}%` }))), h('div.e', {}, h('b', {}, bytes(f.bytes)), t('{n} files', { n: num(f.files) }))))),
    h('div.note', { css: 'padding:0 4px' }, t('Cleaning up is done in the app on the PC, so nothing can be deleted from a phone.')));
};
ROUTES.more = async (view) => {
  bar(t('More')); const s = (await get('/api/meta')).state; META.state = s;
  const item = (ic, title, sub, fn, tone) => h('button.row', { on: { click: fn } }, h('div.ev', { cls: tone || '' }, icon(ic)), h('div.t', {}, h('b', {}, title), sub ? h('span.wrap', {}, sub) : null), icon('go', 'i go'));
  const theme = localStorage.getItem('tthk.theme') || 'auto';
  // The language of this page: the PC's, or one chosen here and kept on this phone. English is first and is always written
  // "English", so a person who cannot read the language on the screen still finds the way back. The list is the PC's own.
  const mine = chosenLang(), who = { name: me().name || t('Owner') };
  let marked = false;
  const langs = I18N.languages.map(l => { if (!l) return h('option', { disabled: true }, '────────');
    const on = !marked && l.code === mine; marked = marked || on; return h('option', { value: l.code, selected: on }, l.label); });
  const pickLang = async e => { const code = e.target.value;
    try { code ? localStorage.setItem(LANG_KEY, code) : localStorage.removeItem(LANG_KEY); } catch (err) { /* private browsing: the choice lasts until the page closes */ }
    await loadLang(); route(); };
  view.replaceChildren(h('div.card.flush', {}, item('bell', t('Activity'), t('Everything the app has noticed'), () => go('activity')), item('search', t('Search'), t('Accounts, people and activity'), () => go('search'), 'blue'), item('disk', t('Storage'), t('Space used on the PC'), () => go('storage'), 'good')),
    h('div.sec', {}, h('h2', {}, t('Appearance'))), h('div.seg', {}, [['auto', t('Match phone')], ['dark', t('Dark')], ['light', t('Light')]].map(([k, label]) => h('button', { cls: k === theme ? 'on' : '', on: { click: () => { localStorage.setItem('tthk.theme', k); applyTheme(); route(true); } } }, label))),
    h('div.sec', {}, h('h2', {}, t('Language'))), h('div.pick', {}, h('select.sel', { 'aria-label': t('Language'), on: { change: pickLang } }, h('option', { value: '', selected: !marked }, t('Same as the PC')), langs)),
    h('div.note', {}, t('Only this phone changes. Numbers and reports worked out on the PC stay in the PC’s language.')),
    h('div.sec', {}, h('h2', {}, t('This phone'))), h('div.card.flush', {},
      h('div.row', {}, h('div.ev', { cls: viewOnly() ? 'gold' : 'good' }, icon('user')), h('div.t', {}, h('b.wrap', {}, viewOnly() ? t('Signed in as {name} · view only', who) : t('Signed in as {name} · full access', who)),
        h('span.wrap', {}, viewOnly() ? t('You can look at everything here, and change nothing.') : s.control ? t('You can look, and make the changes a phone is allowed to make.') : t('Changes from a phone are switched off on the PC, so everyone can only look.')))),
      item('phone', t('Put it on your home screen'), t('In your browser’s menu choose “Add to Home screen”. It then opens like an app.'), () => toast(t('Open the browser menu (⋮ or the share button) and choose “Add to Home screen”.'))),
      item('lock', t('Forget this phone'), t('Unpair it. Scan the code on the PC to pair again.'), async () => { if (!confirm(t('Unpair this phone from TT HostKit?'))) return; await fetch('/api/forget', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-TTHK': '1' }, body: '{}' }); location.replace('/pair'); }, 'live')),
    h('div.note', { css: 'text-align:center;margin-top:22px' }, t('{app} {version} on {pc}', { app: s.app, version: s.version, pc: s.pc }), h('br'), s.control ? t('This phone can view and control.') : t('This phone can view only.'), h('br'), t('Works while the phone is on the same network as the PC.')));
};

// ---- start ------------------------------------------------------------------------------------
function applyTheme() {
  const mode = localStorage.getItem('tthk.theme') || 'auto', light = mode === 'light' || (mode === 'auto' && matchMedia('(prefers-color-scheme: light)').matches);
  document.documentElement.dataset.theme = light ? 'light' : 'dark';
  $('meta[name=theme-color]').content = light ? '#f3f5fa' : '#0b0d12';
}
matchMedia('(prefers-color-scheme: light)').addEventListener('change', applyTheme);
function listen() {                                   // the PC says when something changed, so screens stay fresh without tapping
  let timer;
  const es = new EventSource('/api/stream');
  es.onmessage = m => { let ev = {}; try { ev = JSON.parse(m.data); } catch (e) { return; }
    if (ev.type === 'lang') { newTexts(); return; }                       // the PC's language was changed: its texts, and this page's when it follows the PC
    if (ev.type === 'event' && ev.title) toast(ev.title);
    if (ev.type === 'note' || ev.type === 'handover') {                  // someone saved a note: show it, and say so to a person who is writing the same one
      const [nm, a1, a2] = current.split('/').map(decodeURIComponent);
      const here = ev.type === 'note' ? nm === 'person' && a2 === String(ev.user) : nm === 'account' && a1 === String(ev.account_id);
      if (!here || Date.now() - saving < 3000) return;
      if ($('#sheet').hidden) route(true); else toast(ev.by ? t('{name} just changed this note. If you save, yours is shown and theirs stays in History.', { name: ev.by })
        : t('Someone just changed this note. If you save, yours is shown and theirs stays in History.'));
      return;
    }
    const name = current.split('/')[0];
    if (['home', 'accounts', 'account', 'lives'].includes(name) || !name) { clearTimeout(timer); timer = setTimeout(() => { if (!document.hidden && $('#sheet').hidden) route(true); }, 600); } };
  es.onerror = () => { es.close(); setTimeout(listen, 5000); };
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && ['home', 'accounts', 'room'].includes(current.split('/')[0] || 'home')) route(true); });
(async () => {
  applyTheme();
  await loadLang();                                   // before anything is drawn, so no screen is first shown in English
  try { META = await get('/api/meta'); } catch (e) { if (String(e.message) !== 'unpaired') fail($('#view'), e); }
  route(); listen();
})();
})();
