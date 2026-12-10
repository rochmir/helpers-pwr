// Sekcja „Zakończenie dnia” (admin i koordynator).
import { api, $, h, icon, setMessage, formatDateTime } from './common.js';

const STATUS = {
  missing: ['Brak zamknięcia', 'ti-alert-triangle'],
  pending: ['Czeka na zatwierdzenie', 'ti-clock'],
  approved: ['Zatwierdzone', 'ti-check'],
};

const isoDay = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const key = (r) => encodeURIComponent(r.booth_id) + '/' + r.date;

export async function initClosures() {
  const root = $('#closures-section');
  if (!root) return;
  const from = new Date();
  from.setDate(from.getDate() - 14);
  const msg = h('p', { class: 'msg', role: 'status', hidden: true });
  const summary = h('p', { class: 'status-line', role: 'status' });
  const body = h('tbody');
  const dFrom = h('input', { type: 'date', value: isoDay(from) });
  const dTo = h('input', { type: 'date' });
  const onlyIssues = h('input', { type: 'checkbox', checked: true }); // domyślnie tylko dni do załatwienia (lista bywa długa)
  let rows = [];

  const run = async (fn, ok) => {
    try { await fn(); if (ok) setMessage(msg, ok, 'ok'); await load(); } catch (e) { setMessage(msg, e.detail || e.message, 'error'); }
  };

  function render() {
    body.textContent = '';
    const missing = rows.filter((r) => r.status === 'missing').length;
    const pending = rows.filter((r) => r.status === 'pending').length;
    summary.textContent = 'Brak zamknięcia: ' + missing + ', czeka na zatwierdzenie: ' + pending + ' (łącznie wierszy: ' + rows.length + ').';
    const shown = onlyIssues.checked ? rows.filter((r) => r.status !== 'approved') : rows;
    if (!shown.length) body.append(h('tr', {}, h('td', { colspan: 7 }, 'Brak wyników dla wybranych filtrów.')));
    for (const r of shown) {
      const [label, ic] = STATUS[r.status] || [r.status, 'ti-help'];
      const input = h('input', { type: 'number', min: 0, step: 1, inputmode: 'numeric', value: r.reported ?? '', 'aria-label': 'Wpisano: ' + r.booth_name + ', ' + r.date });
      const save = h('button', { class: 'btn btn-small', type: 'button' }, icon('ti-device-floppy'), 'Zapisz');
      save.addEventListener('click', () => {
        if (!/^\d+$/.test(input.value.trim())) return setMessage(msg, 'Podaj liczbę całkowitą, 0 lub więcej.', 'error');
        run(() => api('PUT', '/api/admin/closures/' + key(r), { count: Number(input.value) }), 'Zapisano liczbę: ' + r.booth_name + ', ' + r.date + '.');
      });
      const approve = h('button', { class: 'btn btn-small' + (r.status === 'pending' ? ' btn-primary' : ''), type: 'button', disabled: r.status !== 'pending' }, icon('ti-check'), 'Zatwierdź');
      approve.addEventListener('click', () => run(() => api('POST', '/api/admin/closures/' + key(r) + '/approve', {}), 'Zatwierdzono: ' + r.booth_name + ', ' + r.date + '.'));
      const undo = h('button', { class: 'btn btn-small', type: 'button', disabled: r.status === 'missing' }, icon('ti-arrow-back-up'), 'Cofnij');
      undo.title = 'Cofnij zamknięcie dnia';
      undo.addEventListener('click', () => {
        if (!confirm('Cofnąć zamknięcie dnia: ' + r.booth_name + ', ' + r.date + '? Wpis i dopisane zgłoszenia „Inne” zostaną usunięte.')) return;
        run(() => api('DELETE', '/api/admin/closures/' + key(r)), 'Cofnięto zamknięcie: ' + r.booth_name + ', ' + r.date + '.');
      });
      let diff = '-';
      if (r.reported !== null && r.reported !== undefined) {
        const d = r.reported - r.system;
        diff = d < 0
          ? h('span', { class: 'status-tag' }, icon('ti-alert-triangle'), ' ' + d + ' (mniej niż w systemie)')
          : (d > 0 ? '+' : '') + d + (r.added ? ' (dopisano: ' + r.added + ')' : '');
      }
      body.append(h('tr', {},
        h('td', { 'data-label': 'Dzień', class: 'cl-day' }, r.date),
        h('td', { 'data-label': 'Stoisko' }, r.booth_name),
        h('td', { 'data-label': 'W systemie' }, r.system),
        h('td', { 'data-label': 'Wpisano' }, input, ' ', save),
        h('td', { 'data-label': 'Różnica' }, diff),
        h('td', { 'data-label': 'Status' }, h('span', { class: 'status-tag ' + (r.status === 'approved' ? 'tag-active' : '') }, icon(ic), ' ' + label),
          r.submitted_by ? h('small', { class: 'booth-note' }, r.submitted_by + ', ' + formatDateTime(r.submitted_at)) : null),
        h('td', { class: 'actions', 'data-label': 'Akcje' }, approve, undo)));
    }
  }

  async function load() {
    const q = new URLSearchParams();
    if (dFrom.value) q.set('date_from', dFrom.value);
    if (dTo.value) q.set('date_to', dTo.value);
    try {
      rows = await api('GET', '/api/admin/closures?' + q);
      render();
    } catch (e) { setMessage(msg, e.detail || e.message, 'error'); }
  }

  const refresh = h('button', { class: 'btn btn-small', type: 'button' }, icon('ti-refresh'), 'Odśwież');
  refresh.addEventListener('click', load);
  dFrom.addEventListener('change', load);
  dTo.addEventListener('change', load);
  onlyIssues.addEventListener('change', render);

  root.append(
    h('p', { class: 'hint' }, 'Liczby wpisane przez wolontariuszy trafiają do statystyk dopiero po zatwierdzeniu. Nadwyżka ponad system jest dopisywana jako nowi dawcy (wydział „Inne”).'),
    h('div', { class: 'cl-filters' },
      h('label', {}, 'Od ', dFrom), ' ', h('label', {}, 'Do ', dTo), ' ',
      h('label', { class: 'cl-check' }, onlyIssues, ' tylko wymagające uwagi'), ' ', refresh),
    msg, summary,
    h('div', { class: 'table-wrap' }, h('table', { class: 'table cl-table' },
      h('thead', {}, h('tr', {}, ...['Dzień', 'Stoisko', 'W systemie', 'Wpisano', 'Różnica', 'Status', 'Akcje'].map((t) => h('th', { scope: 'col' }, t)))),
      body)));
  await load();
}
