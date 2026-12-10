import { api, $, h, setMessage, getConfig, proby } from './common.js';
import { renderDonorCert, showDownload, makeGraphic } from './cert.js';

const msg = $('#state-msg');
let daily = 5; // daily_attempts z /api/config; bez niego 5 jak w tekstach ponizej

/** Pobiera config.game raz przy starcie; blad zostawia 5. */
async function loadDaily() {
  try {
    const n = Number((await getConfig()).game.daily_attempts);
    if (n > 0) daily = Math.round(n);
  } catch (e) { /* zostaje 5 */ }
}
const form = $('#vote-form');
const LABELS = { nowy: 'Nowy dawca', zarejestrowany: 'Zarejestrowany dawca', faktyczny: 'Faktyczny dawca' };
const ICONS = { nowy: 'ti-user-plus', zarejestrowany: 'ti-id-badge', faktyczny: 'ti-droplet' };
// Jedna grupa przycisków statusu (kody z /api/dictionary/faculties; kolejność jak w config.STUDY_YEARS).
const YEAR_LAYOUT = [
  { title: '', items: [['1', '1. rok'], ['2', '2. rok'], ['3', '3. rok'], ['4', '4. rok'], ['5', '5. rok'],
    ['dr', 'Szkoła doktorska'], ['pracownik', 'Pracownik']] },
];
const submitBtn = $('#submit-btn');
const picks = { faculty: '', year: '' };
let busy = false;
let claimInfo = null; // { category, booth_name }

function showOnly(id) {
  for (const x of ['vote-form', 'post-done', 'done-section']) $('#' + x).hidden = x !== id;
}

/** Komunikat w polu stanu; bez formularza (nic do zrobienia). */
function showState(text, kind = 'info') {
  showOnly(null);
  setMessage(msg, text, kind);
}

function showForm(info) {
  claimInfo = info;
  setMessage(msg, '');
  $('#vote-label-text').textContent = (LABELS[info.category] || info.category) + (info.booth_name ? ', stoisko: ' + info.booth_name : '');
  $('#vote-icon').className = 'ti ' + (ICONS[info.category] || 'ti-droplet');
  showOnly('vote-form');
}

function showPost(r) {
  setMessage(msg, '');
  $('#post-text').textContent = 'Masz ' + r.bonus_attempts_granted + ' dodatkowych prób w HLA Match Maker'
    + (r.booth_name ? ' (stoisko: ' + r.booth_name + ')' : '') + '. Dodatkowe próby wykorzystujesz najpierw, przed ' + daily + ' ' + proby(daily, true) + ' na dobę danego stanowiska, i nie znikają o północy.';
  if (r.play_path) $('#post-play').href = r.play_path;
  showOnly('post-done');
}

function syncSubmit() {
  submitBtn.disabled = busy || !(picks.faculty && picks.year);
}

/** Zaznacza jeden przycisk w grupie (aria-checked) i ustawia ukryte pole formularza. */
function choose(group, btn, key, value, hidden) {
  for (const b of group.querySelectorAll('[role="radio"]')) {
    b.setAttribute('aria-checked', String(b === btn));
    b.classList.toggle('on', b === btn);
  }
  picks[key] = value;
  hidden.value = value;
  syncSubmit();
}

function buildFaculties(faculties) {
  const grid = $('#faculty-grid');
  const picked = $('#faculty-picked');
  for (const f of faculties) {
    const other = f.code === 'INNE';
    const btn = h('button', { type: 'button', class: 'chip' + (other ? ' chip-other' : ''), role: 'radio', 'aria-checked': 'false',
      title: f.name },
      h('b', {}, other ? 'Inne' : f.code), other ? '' : h('small', {}, f.name));
    btn.addEventListener('click', () => {
      choose(grid, btn, 'faculty', f.code, $('#faculty'));
      picked.textContent = 'Wybrano: ' + (other ? f.name : f.code + ': ' + f.name);
    });
    grid.append(btn);
  }
}

function buildYears(years) {
  const known = new Set(years.map((y) => y.code));
  const box = $('#year-groups');
  for (const g of YEAR_LAYOUT) {
    const items = g.items.filter(([code]) => known.has(code));
    if (!items.length) continue;
    const row = h('div', { class: 'chip-grid year-row', role: 'radiogroup', 'aria-label': g.title || 'Rok studiów' });
    if (g.title) row.append(h('span', { class: 'year-title' }, g.title));
    for (const [code, text] of items) {
      const btn = h('button', { type: 'button', class: 'chip chip-year', role: 'radio', 'aria-checked': 'false' }, text);
      btn.addEventListener('click', () => choose(box, btn, 'year', code, $('#study-year')));
      row.append(btn);
    }
    box.append(row);
  }
}

async function init() {
  await loadDaily();
  let dict = { faculties: [], study_years: [] };
  try {
    dict = await api('GET', '/api/dictionary/faculties');
  } catch (e) {
    setMessage(msg, 'Nie udało się pobrać listy wydziałów: ' + e.detail, 'error');
  }
  buildFaculties(dict.faculties);
  buildYears(dict.study_years || []);

  const t = new URLSearchParams(location.search).get('t');
  try {
    if (t) {
      let r;
      try {
        r = await api('POST', '/api/cup/claim', { t });
      } finally {
        // Token ma zniknąć z paska adresu zawsze (historia, zrzuty ekranu, udostępnianie linku).
        try { history.replaceState(null, '', '/potwierdz'); } catch (e) { /* ignoruj */ }
      }
      if (r.kind === 'post') showPost(r);
      else showForm({ category: r.category, booth_name: r.booth_name });
      return;
    }
    const me = await api('GET', '/api/cup/me');
    if (me.voted) showState('Twoje zgłoszenie jest już w statystykach akcji. Dziękujemy!', 'ok');
    else if (me.claim) showForm({ category: me.claim.category, booth_name: me.claim.booth_name });
    else showState('Zeskanuj kod QR u wolontariusza na stoisku Helpers\' Generation', 'info');
  } catch (e) {
    showState(e.detail || e.message, 'error');
  }
}

form.addEventListener('submit', (ev) => {
  ev.preventDefault();
  if (busy) return;
  if (!picks.faculty || !picks.year) { setMessage(msg, 'Wybierz wydział i status.', 'error'); return; }
  busy = true;
  const name = $('#donor-name').value; // tylko lokalnie
  const btn = submitBtn;
  btn.disabled = true;
  setMessage(msg, '');
  (async () => {
    let r;
    try {
      r = await api('POST', '/api/cup/vote', { faculty: $('#faculty').value, study_year: $('#study-year').value });
    } catch (e) {
      // Błąd z serwera pokazujemy dosłownie (m.in. „Kod wygasł…”, koniec zbierania, drugie zgłoszenie).
      if (e.status === 403 || e.status === 409 || e.status === 410) showState(e.detail || e.message, 'error');
      else setMessage(msg, e.detail || e.message, 'error');
      busy = false;
      syncSubmit();
      return;
    }
    showOnly('done-section');
    $('#done-text').textContent = 'Zgłoszenie przyjęte' + (r.booth_name ? ' (stoisko: ' + r.booth_name + ')' : '')
      + '. Twój wydział jest już w statystykach akcji. Poniżej Twój certyfikat.';
    if (r.bonus_attempts_granted) {
      $('#bonus-title').textContent = 'Masz ' + r.bonus_attempts_granted + ' dodatkowych prób w HLA Match Maker';
      $('#bonus-text').textContent = 'To podziękowanie za zgłoszenie do statystyk akcji. Dodatkowe próby wykorzystujesz najpierw, przed ' + daily + ' ' + proby(daily, true) + ' na dobę danego stanowiska, i nie znikają o północy.';
      if (r.play_path) $('#bonus-play').href = r.play_path;
      $('#bonus-box').hidden = false;
    }
    // Certyfikat: błąd rysowania nie może cofać już wysłanego zgłoszenia.
    const out = $('#cert-output');
    let errEl = $('#cert-error');
    if (!errEl) {
      errEl = h('p', { class: 'msg', id: 'cert-error', role: 'alert', hidden: true });
      out.before(errEl);
    }
    await makeGraphic(null, out, errEl, async () => {
      const canvas = await renderDonorCert({ name, facultyName: r.faculty === 'INNE' ? '' : r.faculty_name, category: r.category });
      await showDownload(canvas, out, 'certyfikat-dawcy-pwr.png');
    });
    busy = false;
  })();
});

init();
