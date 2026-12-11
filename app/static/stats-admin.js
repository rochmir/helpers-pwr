// Sekcja „Statystyki” (admin i koordynator): filtry, kafelki, tabela stoisk, wykresy, eksport CSV, grafika.
import { api, $, h, icon, setMessage } from './common.js';
import { renderSocial, showDownload, makeGraphic } from './cert.js';

const CATS = [['nowy', 'Nowi'], ['zarejestrowany', 'Zarejestrowani'], ['faktyczny', 'Faktyczni']];
const today = () => new Date().toLocaleDateString('sv', { timeZone: 'Europe/Warsaw' });
const shift = (iso, n) => { const d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const nf = (n) => Number(n || 0).toLocaleString('pl-PL');
const pct = (v) => (v === null || v === undefined ? '–' : String(v).replace('.', ',') + '%');

const st = { sel: new Set(), booths: [], seq: 0 };

function query() {
  const p = new URLSearchParams();
  if (st.from.value) p.set('date_from', st.from.value);
  if (st.to.value) p.set('date_to', st.to.value);
  if (st.sel.size) p.set('booths', [...st.sel].join(','));
  return p;
}

const legend = () => h('ul', { class: 'legend' }, ...CATS.map(([k, l]) => h('li', {}, h('span', { class: 'swatch seg-' + k }), l)));
const tableOf = (heads, rows, cap) => h('div', { class: 'table-wrap' }, h('table', { class: 'table' },
  h('caption', { class: 'st-sr' }, cap),
  h('thead', {}, h('tr', {}, ...heads.map((t) => h('th', { scope: 'col' }, t)))),
  h('tbody', {}, ...rows.map((r) => h('tr', {}, ...r.map((c, i) => h(i ? 'td' : 'th', i ? { 'data-label': heads[i] } : { scope: 'row', 'data-label': heads[0] }, c)))))));

/** Skumulowany pasek (poziomy); width = % dlugosci wzgledem max. */
function hbar(r, max) {
  const g = h('span', { class: 'seg-group', style: 'width:' + (max ? r.total / max * 100 : 0) + '%' },
    ...CATS.map(([k]) => h('span', { class: 'seg seg-' + k, style: 'width:' + (r.total ? r[k] / r.total * 100 : 0) + '%' })));
  return h('div', { class: 'stack st-bar', role: 'img', 'aria-label': CATS.map(([k, l]) => l + ': ' + r[k]).join(', ') }, g);
}

/** Wykres kolumnowy (skumulowany); items: [{label, title, parts:{nowy..}, total}]. */
function columns(items, cap) {
  const max = Math.max(1, ...items.map((i) => i.total));
  const cols = items.map((i) => h('div', { class: 'st-col', title: i.title },
    h('div', { class: 'st-colbar', style: 'height:' + i.total / max * 100 + '%' },
      ...CATS.map(([k]) => h('span', { class: 'seg-' + k, style: 'flex:' + (i.parts[k] || 0) }))),
    h('span', { class: 'st-collbl' }, i.label)));
  return h('div', { class: 'st-chartwrap' },
    h('div', { class: 'st-cols', role: 'img', 'aria-label': cap, style: '--n:' + items.length }, ...cols));
}

function tile(label, value, sub) {
  return h('div', { class: 'st-tile' }, h('strong', {}, value), h('span', {}, label), sub ? h('small', {}, sub) : null);
}

function render(d) {
  const c = d.categories, o = d.overall, g = d.game;
  st.kpi.replaceChildren(
    tile('zgłoszeń', nf(c.total)), tile('nowych', nf(c.nowy)), tile('zarejestrowanych', nf(c.zarejestrowany)),
    tile('faktycznych', nf(c.faktyczny)), tile('wskaźnik zaangażowania', pct(o.wz), nf(o.registered) + ' z ' + nf(o.students) + ' studentów'),
    tile('graczy', nf(g.players)), tile('prób', nf(g.rolls)), tile('trafień', nf(g.matches)));
  st.note.hidden = false;
  const empty = !c.total;
  st.empty.hidden = !empty;
  st.body.hidden = empty && !g.players && !g.rolls;
  if (st.body.hidden) return;

  const bmax = Math.max(0, ...d.booths.map((b) => b.total));
  const rows = d.booths.map((b) => [b.name, b.nowy, b.zarejestrowany, b.faktyczny, b.total]);
  rows.push(['Razem', c.nowy, c.zarejestrowany, c.faktyczny, c.total]);
  st.boothBox.replaceChildren(
    tableOf(['Stoisko', 'Nowi', 'Zarejestrowani', 'Faktyczni', 'Razem'], rows, 'Zgłoszenia według stoiska i kategorii'),
    d.booths.length ? h('div', { class: 'st-hbars' }, legend(), ...d.booths.map((b) => h('div', { class: 'st-hrow' },
      h('span', { class: 'st-hname' }, b.name), hbar(b, bmax), h('strong', {}, nf(b.total))))) : null);

  const dayItems = d.days.map((x) => ({ label: x.date.slice(8) + '.' + x.date.slice(5, 7), parts: x, total: x.total,
    title: x.date + ': ' + x.total }));
  const hourItems = d.hours.map((n, i) => ({ label: String(i), parts: { faktyczny: n }, total: n, title: i + ':00 – ' + n }));
  const fmax = Math.max(1, ...d.faculties.map((f) => f.count));
  const dayView = h('div', {}, legend(), columns(dayItems, 'Zgłoszenia na dzień'),
    h('details', {}, h('summary', {}, 'Tabela danych'), tableOf(['Dzień', 'Nowi', 'Zarejestrowani', 'Faktyczni', 'Razem'],
      d.days.map((x) => [x.date, x.nowy, x.zarejestrowany, x.faktyczny, x.total]), 'Zgłoszenia na dzień')));
  const hourView = h('div', {}, h('p', { class: 'hint' }, 'Godzina (Europe/Warsaw), wszystkie kategorie razem.'),
    columns(hourItems, 'Rozkład godzinowy zgłoszeń'),
    h('details', {}, h('summary', {}, 'Tabela danych'), tableOf(['Godzina', 'Zgłoszenia'],
      d.hours.map((n, i) => [i + ':00', n]), 'Rozkład godzinowy')));
  const facView = h('div', {}, legend(),
    tableOf(['Wydział', 'Zgłoszenia', 'Nowi', 'Zarejestrowani', 'Faktyczni', 'Studenci', 'WZ'],
      d.faculties.map((f) => [f.code === 'INNE' ? f.name : f.code + ' - ' + f.name, f.count, f.nowy, f.zarejestrowany,
        f.faktyczny, f.students ?? '–', pct(f.wz)]), 'Wydziały'),
    h('div', { class: 'st-hbars' }, ...d.faculties.map((f) => h('div', { class: 'st-hrow' },
      h('span', { class: 'st-hname' }, f.code), hbar({ ...f, total: f.count }, fmax), h('strong', {}, nf(f.count))))));
  const views = [['Dni', dayView], ['Godziny', hourView], ['Wydziały', facView]];
  const show = (i) => {
    views.forEach(([, v], j) => { v.hidden = j !== i; });
    [...st.tabs.children].forEach((b, j) => b.setAttribute('aria-selected', String(j === i)));
  };
  st.tabs.replaceChildren(...views.map(([l], i) => h('button', { type: 'button', role: 'tab', class: 'st-chip', 'aria-selected': 'false' }, l)));
  [...st.tabs.children].forEach((b, i) => b.addEventListener('click', () => show(i)));
  st.charts.replaceChildren(...views.map(([, v]) => v));
  show(0);
}

async function load() {
  const seq = ++st.seq;
  setMessage(st.msg, '');
  try {
    const d = await api('GET', '/api/admin/stats?' + query());
    if (seq === st.seq) render(d);
  } catch (e) {
    if (seq === st.seq) setMessage(st.msg, e.detail || 'Nie udało się wczytać statystyk.', 'error');
  }
}

function drawChips() {
  const chip = (label, on, fn) => {
    const b = h('button', { type: 'button', class: 'st-chip', 'aria-pressed': String(on) }, label);
    b.addEventListener('click', fn);
    return b;
  };
  st.chips.replaceChildren(chip('Wszystkie', !st.sel.size, () => { st.sel.clear(); drawChips(); load(); }),
    ...st.booths.map((b) => chip(b.name, st.sel.has(String(b.id)), () => {
      const k = String(b.id);
      if (!st.sel.delete(k)) st.sel.add(k);
      drawChips(); load();
    })));
}

export async function initStats() {
  const root = $('#stats-section');
  const mk = (cls, tag = 'div') => h(tag, { class: cls });
  Object.assign(st, { chips: mk('st-chips'), kpi: mk('st-kpis'), note: h('p', { class: 'hint', hidden: true },
    'Gracze i próby nie są dzielone na stoiska (filtr stoisk ich nie dotyczy).'),
  empty: h('p', { class: 'msg', hidden: true }, 'Brak zgłoszeń dla wybranych filtrów.'),
  msg: h('p', { class: 'msg', role: 'alert', hidden: true }), boothBox: mk('st-booths'), tabs: h('div', { class: 'st-chips', role: 'tablist', 'aria-label': 'Wykresy' }),
  charts: mk('st-charts'), body: h('div', {}), out: h('div', { class: 'download', hidden: true }), gmsg: h('p', { class: 'msg', role: 'alert', hidden: true }) });
  st.from = h('input', { type: 'date', id: 'st-from' });
  st.to = h('input', { type: 'date', id: 'st-to' });
  const range = (a, b) => { st.from.value = a; st.to.value = b; load(); };
  const short = (label, fn) => { const b = h('button', { type: 'button', class: 'btn btn-inverted btn-sm' }, label); b.addEventListener('click', fn); return b; };
  for (const el of [st.from, st.to]) el.addEventListener('change', load);

  const fmt = h('select', { id: 'st-format' }, h('option', { value: '4:5' }, '4:5 (1080×1350)'),
    h('option', { value: '1:1' }, '1:1 (1080×1080)'), h('option', { value: '9:16' }, '9:16 (1080×1920)'));
  const gbtn = h('button', { type: 'button', class: 'btn btn-primary' }, icon('ti-photo'), ' Generuj grafikę z tego wyboru');
  gbtn.addEventListener('click', () => makeGraphic(gbtn, st.out, st.gmsg, async () => {
    const p = query();
    p.delete('date_from');
    p.set('date', st.from.value || 'all');
    const summary = await api('GET', '/api/admin/summary?' + p);
    const canvas = await renderSocial(summary, fmt.value);
    await showDownload(canvas, st.out, 'statystyki-' + (st.from.value || 'cala-akcja') + '-' + fmt.value.replace(':', 'x') + '.png');
  }));
  const csv = (set, label) => {
    const a = h('a', { class: 'btn btn-inverted btn-sm', href: '#' }, icon('ti-download'), ' ' + label);
    a.addEventListener('click', () => { const p = query(); p.set('set', set); a.href = '/api/admin/export-csv?' + p; });
    return a;
  };

  st.body.append(
    h('h3', {}, 'Stoiska'), st.boothBox,
    h('h3', {}, 'Wykresy'), st.tabs, st.charts,
    h('h3', {}, 'Eksport i grafika'),
    h('div', { class: 'st-actions' }, csv('punkty', 'CSV: punkty'), csv('stoiska', 'CSV: stoiska'), csv('zestawienie', 'CSV: zestawienie'),
      csv('gra', 'CSV: symulator HLA'), csv('gra-godziny', 'CSV: symulator wg godzin')),
    h('div', { class: 'st-actions' }, h('label', { for: 'st-format' }, 'Format grafiki'), fmt, gbtn), st.gmsg, st.out);
  root.append(
    h('p', { class: 'hint' }, 'Stoiska (bez wyboru = wszystkie):'), st.chips,
    h('div', { class: 'st-range' },
      h('label', { for: 'st-from' }, 'Od'), st.from, h('label', { for: 'st-to' }, 'Do'), st.to,
      short('Dziś', () => range(today(), today())),
      short('Wczoraj', () => range(shift(today(), -1), shift(today(), -1))),
      short('Cała akcja', () => range('', ''))),
    st.msg, st.kpi, st.note, st.empty, st.body);

  try {
    const list = await api('GET', '/api/booths');
    st.booths = Array.isArray(list) ? list : [];
  } catch (e) { st.booths = []; }
  drawChips();
  await load();
}
