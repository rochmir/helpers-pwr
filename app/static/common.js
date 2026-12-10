// Wspolne funkcje frontendu. Moduly ES; brak zaleznosci zewnetrznych.

export function storageGet(key) {
  try { return localStorage.getItem(key); } catch (e) { return null; }
}
export function storageSet(key, value) {
  try { localStorage.setItem(key, value); } catch (e) { /* ignoruj */ }
}
export function storageRemove(key) {
  try { localStorage.removeItem(key); } catch (e) { /* ignoruj */ }
}

/** JSON fetch. Rzuca Error z polami status i detail. */
export async function api(method, path, body) {
  const headers = { Accept: 'application/json' };
  const opts = { method, headers, credentials: 'same-origin' };
  // Serwer wymaga JSON przy kazdym zapytaniu zmieniajacym dane (ochrona CSRF), takze bez tresci.
  if (body === undefined && method !== 'GET' && method !== 'HEAD') body = {};
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(path, opts);
  } catch (e) {
    const err = new Error('Brak połączenia z serwerem.');
    err.status = 0;
    err.detail = err.message;
    throw err;
  }
  let data = null;
  const text = await res.text();
  if (text) {
    try { data = JSON.parse(text); } catch (e) { data = null; }
  }
  if (!res.ok) {
    let detail = data && data.detail;
    if (Array.isArray(detail)) detail = detail.map((d) => d.msg || String(d)).join('; ');
    if (!detail) detail = 'Błąd serwera (' + res.status + ').';
    const err = new Error(String(detail));
    err.status = res.status;
    err.detail = String(detail);
    err.data = data;
    throw err;
  }
  return data;
}

/** Tworzy element: h('div', {class:'x', 'data-a':'b'}, 'tekst', child...) */
export function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k === 'text') el.textContent = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children) {
    if (c === null || c === undefined) continue;
    el.append(c.nodeType ? c : document.createTextNode(String(c)));
  }
  return el;
}

export const $ = (sel, root = document) => root.querySelector(sel);

/** Pokazuje komunikat w elemencie (kind: 'error' | 'ok' | 'info'). Pusty tekst ukrywa. */
export function setMessage(el, text, kind = 'info') {
  if (!el) return;
  el.textContent = text || '';
  el.hidden = !text;
  el.className = el.className.replace(/\bmsg-(error|ok|info)\b/g, '').trim() + ' msg msg-' + kind;
}

export function formatDateTime(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (isNaN(d)) return String(iso);
  return d.toLocaleString('pl-PL', { dateStyle: 'short', timeStyle: 'short' });
}

/** Ikona Tabler: icon('ti-download') -> <i class="ti ti-download" aria-hidden="true"></i> */
export function icon(name) {
  return h('i', { class: 'ti ' + name, 'aria-hidden': 'true' });
}

export const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/** Data i godzina (do minuty) w strefie Europe/Warsaw z znacznika UTC serwera, np. "26.10.2026, 14:37".
 *  Celowo nie uzywa zegara ani strefy przegladarki. */
export function formatWarsaw(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '';
  return new Intl.DateTimeFormat('pl-PL', {
    timeZone: 'Europe/Warsaw', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit',
  }).format(d);
}

/** Data i godzina po polsku w strefie Europe/Warsaw z znacznika UTC serwera, np. "11 grudnia 2026, 16:00". */
export function formatWarsawLong(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '';
  const date = new Intl.DateTimeFormat('pl-PL', { timeZone: 'Europe/Warsaw', day: 'numeric', month: 'long', year: 'numeric' }).format(d);
  const time = new Intl.DateTimeFormat('pl-PL', { timeZone: 'Europe/Warsaw', hour: '2-digit', minute: '2-digit' }).format(d);
  return date + ', ' + time;
}

/** Etykieta wydzialu: "W4N - Wydzial ..."; wydzial "Inne" bez kodu. */
export function facultyLabel(f) {
  return f.code === 'INNE' ? f.name : f.code + ' - ' + f.name;
}

const MONTHS_GEN = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia',
  'września', 'października', 'listopada', 'grudnia'];

function parseIsoDate(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
  return m ? { y: Number(m[1]), m: Number(m[2]) - 1, d: Number(m[3]) } : null;
}

/** Zakres dat po polsku: "3-7 listopada", "30 października - 2 listopada", "5 listopada"; rok tylko gdy inny niz biezacy. */
export function formatDateRange(from, to, nowYear = new Date().getFullYear()) {
  const a = parseIsoDate(from);
  const b = parseIsoDate(to);
  if (!a && !b) return '';
  const one = (p, withYear) => p.d + ' ' + MONTHS_GEN[p.m] + (withYear ? ' ' + p.y : '');
  if (a && !b) return 'od ' + one(a, a.y !== nowYear);
  if (!a && b) return 'do ' + one(b, b.y !== nowYear);
  const sameDay = a.y === b.y && a.m === b.m && a.d === b.d;
  if (sameDay) return one(a, a.y !== nowYear);
  const needYear = a.y !== nowYear || b.y !== nowYear;
  if (a.y === b.y && a.m === b.m) return a.d + '-' + one(b, needYear);
  if (a.y === b.y) return one(a, false) + ' - ' + one(b, needYear);
  return one(a, true) + ' - ' + one(b, true);
}

export function qrUrl(path) {
  return '/api/qr.svg?path=' + encodeURIComponent(path);
}

let configPromise = null;
export function getConfig() {
  if (!configPromise) {
    configPromise = api('GET', '/api/config').catch((e) => { configPromise = null; throw e; });
  }
  return configPromise;
}

/** Odmiana „próba”: bez `instr` dopełniacz/biernik (1: próbę, 2-4: próby, reszta: prób); z `instr` narzędnik (1: próbą, reszta: próbami). */
export function proby(n, instr = false) {
  if (instr) return n === 1 ? 'próbą' : 'próbami';
  if (n === 1) return 'próbę';
  const m10 = n % 10, m100 = n % 100;
  if (m10 >= 2 && m10 <= 4 && !(m100 >= 12 && m100 <= 14)) return 'próby';
  return 'prób';
}

/** Wypelnia elementy [data-game] liczbami z config.game (GET /api/config). Brak/bledne pole zostawia tekst z HTML.
 *  Klucze: win (win_one_in), daily (daily_attempts), daily-word, daily-instr, post (bonus.post), post-word, post-instr. */
export function fillGame(cfg) {
  const g = cfg && cfg.game;
  if (!g || typeof g !== 'object') return;
  const num = (v) => (Number.isFinite(Number(v)) && Number(v) > 0 ? Math.round(Number(v)) : null);
  const daily = num(g.daily_attempts);
  const post = num(g.bonus && g.bonus.post);
  const win = num(g.win_one_in);
  const set = (key, text) => {
    if (text === null) return;
    for (const el of document.querySelectorAll('[data-game="' + key + '"]')) el.textContent = text;
  };
  if (daily !== null) {
    set('daily', String(daily));
    set('daily-word', proby(daily));
    set('daily-instr', proby(daily, true));
  }
  if (post !== null) {
    set('post', String(post));
    set('post-word', proby(post));
    set('post-instr', proby(post, true));
  }
  if (win !== null) set('win', win.toLocaleString('pl-PL'));
}

/** Tekst stoiska: "Budynek - Nazwa, 3-7 listopada" (lista w /graj). */
export function boothText(b) {
  const label = (b.building ? b.building + ' - ' : '') + b.name;
  const range = formatDateRange(b.date_from, b.date_to);
  return label + (range ? ', ' + range : '') + (b.hours ? ', godz. ' + b.hours : '');
}

/** Tabele `.table`: każda komórka dostaje data-label z nagłówka kolumny (na telefonie wiersze są kartami). */
function labelTable(table) {
  const heads = [...table.querySelectorAll('thead th')].map((th) => th.textContent.trim());
  for (const tr of table.querySelectorAll('tbody tr')) {
    [...tr.children].forEach((td, i) => {
      if (td.tagName === 'TD' && heads[i] && td.dataset.label !== heads[i]) td.dataset.label = heads[i];
    });
  }
}
function watchTables() {
  for (const table of document.querySelectorAll('table.table')) {
    labelTable(table);
    new MutationObserver(() => labelTable(table)).observe(table, { childList: true, subtree: true });
  }
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watchTables);
else watchTables();
