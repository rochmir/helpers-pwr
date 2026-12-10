import { $, h, facultyLabel } from './common.js';
import { setCount, pollLive, updateBars, categorySplit } from './akcja-common.js';

/** WZ z API jest w procentach (3 miejsca); pokazujemy go „na 1000 studentów” (x10, 2 miejsca, ta sama wartość). */
const fmtWz = (n) => (Math.round(Number(n) * 1000) / 100).toLocaleString('pl-PL', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' na 1000 studentów';

/** Linia WZ pod liczbami wydzialu: „WZ 0,313% · 3 200 studentów” albo informacja, ze WZ nie ma. */
function wzLine(r) {
  if (r.wz === null || r.wz === undefined) {
    return h('span', { class: 'wz-line wz-none' }, r.code === 'INNE' ? 'bez WZ (pozycja „Inne”)' : 'bez WZ (brak liczby studentów)');
  }
  return h('span', { class: 'wz-line' }, 'WZ ', h('b', {}, fmtWz(r.wz)), ' (wydział: ' + Number(r.students).toLocaleString('pl-PL') + ' studentów)');
}

/** Wykres wydzialow malejaco wg WZ (kolejnosc z API): slupek = liczba osob (LD), pod nim kategorie i WZ. */
function faculties(rows) {
  updateBars($('#faculties-list'), rows.map((r) => ({
    key: r.code || facultyLabel(r),
    label: facultyLabel(r),
    value: r.count,
    countText: r.count,
    segments: [{ key: 'nowy', value: r.nowy || 0 }, { key: 'zarejestrowany', value: r.zarejestrowany || 0 }, { key: 'faktyczny', value: r.faktyczny || 0 }],
    aria: facultyLabel(r) + ': ' + r.count + ' osób (' + (r.nowy || 0) + ' nowych, ' + (r.zarejestrowany || 0) +
      ' zarejestrowanych, ' + (r.faktyczny || 0) + ' faktycznych)' + (r.wz === null || r.wz === undefined ? '' : ', WZ ' + fmtWz(r.wz)),
    sub: h('span', {}, categorySplit(r), wzLine(r)),
  })), 'Brak danych');
}

function overall(o) {
  const has = o && o.wz !== null && o.wz !== undefined;
  $('#total-wz').textContent = has ? fmtWz(o.wz) : '-';
  $('#total-wz-detail').textContent = has ? '(' + o.registered + ' osób z wydziałów z podaną liczbą studentów / ' + Number(o.students).toLocaleString('pl-PL') + ' studentów)' : '';
}

function booths(listEl, rows) {
  listEl.textContent = '';
  if (!rows.length) { listEl.append(h('li', { class: 'empty' }, 'Brak danych')); return; }
  for (const b of rows) {
    listEl.append(h('li', {},
      h('span', { class: 'booth-name' }, b.name),
      h('span', { class: 'booth-figs' },
        h('span', {}, h('b', {}, b.registered), ' zgłoszeń'),
        h('span', { class: 'split-nowy' }, h('b', {}, b.nowy || 0), ' nowych'),
        h('span', { class: 'split-zarejestrowany' }, h('b', {}, b.zarejestrowany || 0), ' zarejestrowanych'),
        h('span', { class: 'split-faktyczny' }, h('b', {}, b.faktyczny || 0), ' faktycznych'),
        h('span', {}, h('b', {}, b.matches_count), ' trafień 10/10'),
        h('span', {}, h('b', {}, b.rolls_count), ' prób'))));
  }
}

pollLive($('#stats-status'), (s) => {
  setCount($('#total'), s.total);
  setCount($('#total-n'), s.total_nowy);
  setCount($('#total-z'), s.total_zarejestrowany);
  setCount($('#total-f'), s.total_faktyczny);
  faculties(s.faculties || []);
  overall(s.overall);
  $('#students-source').textContent = s.students_source && String(s.students_source).trim() ? s.students_source : 'organizatorzy nie podali jeszcze źródła.';
  booths($('#booths-list'), s.booths || []);
  const g = s.game || {};
  setCount($('#g-players'), g.players ?? '-');
  setCount($('#g-rolls'), g.rolls ?? '-');
  setCount($('#g-matches'), g.matches ?? '-');
});
