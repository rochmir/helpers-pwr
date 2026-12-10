// Czesc panelu admina dla gry (Symulator HLA): genotypy i liczniki stoisk, linki do ekranu i symulatora,
// trafienia 10/10, narzedzia testowe gry i weryfikacja Tokenu Losu. Reszta panelu (akcja) jest w admin.js.
import { api, $, h, icon, setMessage, formatWarsaw, qrUrl } from './common.js';
import { renderGenotype } from './gra-common.js';
import { renderPlayerCert, renderResultCert, showDownload } from './cert.js';

const msg = $('#panel-msg');
// Zaleznosci z admin.js (guard, loadBooths, loadDays, toggleRowBox, fillDeadline, getBooths); ustawiane raz przez initGameAdmin.
let ctx = null;
const guard = (fn) => ctx.guard(fn);

/** Wywolywane przez admin.js przy wczytaniu modulu, zanim zadziala jakakolwiek sekcja gry. */
export function initGameAdmin(deps) {
  ctx = deps;
}

/** Mini genotyp do tabel (stoiska, trafienia). */
export function genotypeCell(g, label = 'Genotyp') {
  const el = h('div', { class: 'genotype genotype-mini', 'aria-label': label });
  renderGenotype(el, g);
  return el;
}

// ---------- stoiska: akcje gry ----------
/** Pozycje gry w menu „Więcej” wiersza stoiska (przed usunieciem stoiska). act: fabryka przyciskow z admin.js. */
export function boothGameMenu(b, act) {
  return [act('playlink', 'ti-link', 'Link do symulatora', 'Link do symulatora (ważny ok. 1-2 min)'),
    b.is_lecture ? act('gamelink', 'ti-dice-5', 'Stały link do gry') : act('screen', 'ti-device-desktop', 'Link ekranu', 'Stały link ekranu stoiska bez logowania'),
    act('reset-stats', 'ti-eraser', 'Wyzeruj liczniki', 'Zeruje próby i trafienia 10/10 tego stanowiska'),
    act('reset', 'ti-refresh', 'Resetuj genotyp')];
}

/** Obsluga przyciskow gry w wierszu stoiska. Zwraca false, gdy akcja nie dotyczy gry (obsluguje ja admin.js). */
export async function boothGameAction(btn) {
  const action = btn.dataset.action;
  if (action === 'screen') { await toggleScreenRow(btn); return true; }
  if (action === 'gamelink') { await toggleGameRow(btn); return true; }
  if (!['reset-stats', 'playlink', 'reset'].includes(action)) return false;
  const id = btn.dataset.id;
  const b = ctx.getBooths().find((x) => x.id === id);
  const enc = encodeURIComponent(id);
  await guard(async () => {
    switch (action) {
      case 'reset-stats':
        if (!confirm('Wyzerować liczniki stanowiska „' + (b ? b.name : id) + '” (próby: ' + (b ? b.rolls_count : '?') +
          ', trafienia 10/10: ' + (b ? b.matches_count : '?') + ')? Zgłoszenia do statystyk i tokeny trafień zostają. Tej operacji nie można cofnąć.')) return;
        await api('POST', '/api/admin/booths/' + enc + '/reset-stats');
        await ctx.loadBooths();
        setMessage(msg, 'Liczniki stanowiska wyzerowane.', 'ok');
        return;
      case 'playlink':
        await showPlayLink(id, $('#booth-link-out'));
        return;
      case 'reset':
        if (!confirm('Zresetować genotyp stoiska „' + id + '”?')) return;
        await api('POST', '/api/admin/booths/' + enc + '/reset-genotype');
        break;
    }
    await ctx.loadBooths();
  });
  return true;
}

/** Rozwija pod wierszem stoiska pole z linkiem do ekranu (zwija, gdy jest już otwarte). */
async function toggleScreenRow(btn) {
  const box = ctx.toggleRowBox(btn, 'screen');
  if (!box) return;
  await guard(async () => {
    renderScreenLink(btn.dataset.id, box, (await api('GET', '/api/admin/booths/' + encodeURIComponent(btn.dataset.id) + '/screen')).url);
  });
}

/** Staly link prosto do gry Prezentacji: kopiowanie, pobranie QR (SVG), wymiana. */
async function toggleGameRow(btn) {
  const box = ctx.toggleRowBox(btn, 'game');
  if (!box) return;
  const render = (r) => {
    box.textContent = '';
    const rotate = h('button', { class: 'btn' + (r.url ? '' : ' btn-primary'), type: 'button' }, icon(r.url ? 'ti-refresh' : 'ti-plus'), r.url ? 'Wygeneruj nowy' : 'Utwórz stały link do gry');
    rotate.addEventListener('click', () => {
      if (r.url && !confirm('Wygenerować nowy stały link do gry? Poprzedni link i jego kod QR przestaną działać.')) return;
      guard(async () => render(await api('POST', '/api/admin/presentation-play-link')));
    });
    if (!r.url) { box.append(rotate); return; }
    box.append(h('label', {}, 'Stały link prosto do gry (bez kodu QR zmienianego co minutę)'),
      h('input', { type: 'text', class: 'link-input', readonly: true, value: r.url }),
      h('div', { class: 'copy-row' },
        h('button', { class: 'btn btn-primary', type: 'button', 'data-screen': 'copy' }, icon('ti-copy'), 'Kopiuj'),
        h('a', { class: 'btn', href: qrUrl(r.path), download: 'qr-gra-prezentacja.svg' }, icon('ti-download'), 'Pobierz QR (SVG)'),
        rotate,
        h('span', { class: 'hint', role: 'status' })));
  };
  await guard(async () => render(await api('GET', '/api/admin/presentation-play-link')));
}

/** Pokazuje link do ekranu stoiska albo przycisk jego utworzenia, gdy linku jeszcze nie ma. */
function renderScreenLink(id, box, url) {
  box.textContent = '';
  if (!url) {
    box.append(h('button', { class: 'btn btn-primary', type: 'button', 'data-screen': 'create', 'data-id': id }, icon('ti-plus'), 'Utwórz link'));
    return;
  }
  box.append(h('label', {}, 'Link do ekranu stoiska'),
    h('input', { type: 'text', class: 'link-input', readonly: true, value: url }),
    h('div', { class: 'copy-row' },
      h('button', { class: 'btn btn-primary', type: 'button', 'data-screen': 'copy' }, icon('ti-copy'), 'Kopiuj'),
      h('button', { class: 'btn', type: 'button', 'data-screen': 'rotate', 'data-id': id }, icon('ti-refresh'), 'Wygeneruj nowy'),
      h('span', { class: 'hint', role: 'status' })));
}

$('#booths-body').addEventListener('focusin', (ev) => { if (ev.target.classList.contains('link-input')) ev.target.select(); });

$('#booths-body').addEventListener('click', async (ev) => {
  const btn = ev.target.closest('button[data-screen]');
  if (!btn) return;
  const box = btn.closest('.inline-form');
  const kind = btn.dataset.screen;
  if (kind === 'copy') {
    const input = box.querySelector('input');
    const status = box.querySelector('.hint');
    try {
      await navigator.clipboard.writeText(input.value);
      status.textContent = 'Skopiowano.';
    } catch (e) {
      input.focus();
      input.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
      status.textContent = ok ? 'Skopiowano.' : 'Zaznaczono link, skopiuj go ręcznie (Ctrl+C).';
    }
    return;
  }
  const lecture = btn.dataset.id === 'zajecia';
  if (kind === 'rotate' && !confirm(lecture ? 'Wygenerować nowy link prezentacyjny? Poprzednie linki nadal będą działać.' : 'Wygenerować nowy link? Poprzedni przestanie działać, a ekrany otwarte ze starym linkiem stracą kod QR.')) return;
  await guard(async () => {
    renderScreenLink(btn.dataset.id, box, (await api('POST', '/api/admin/booths/' + encodeURIComponent(btn.dataset.id) + '/screen')).url);
    if (kind === 'rotate') box.querySelector('.hint').textContent = (lecture ? 'Nowy link gotowy. Poprzednie nadal działają.' : 'Nowy link gotowy. Poprzedni nie działa.');
  });
});

$('#reset-all-stats').addEventListener('click', async () => {
  const word = prompt('Wyzerować liczniki prób i trafień 10/10 WSZYSTKICH stanowisk (także Prezentacji)? Zgłoszenia do statystyk i tokeny trafień zostają.\n\nWpisz ZERUJ, aby potwierdzić:');
  if (word === null) return;
  if (word.trim().toUpperCase() !== 'ZERUJ') { setMessage(msg, 'Nie wyzerowano: potwierdzenie musi brzmieć ZERUJ.', 'error'); return; }
  await guard(async () => {
    const r = await api('POST', '/api/admin/booths/reset-stats');
    await ctx.loadBooths();
    setMessage(msg, 'Wyzerowano liczniki ' + r.booths + ' stanowisk.', 'ok');
  });
});

/** Pokazuje aktualny link do symulatora stoiska (token QR; admin dostaje go ze stanu stoiska). */
async function showPlayLink(boothId, el) {
  const st = await api('GET', '/api/booth/' + encodeURIComponent(boothId) + '/state');
  if (!st.play_path) throw new Error('Nie udało się pobrać linku do symulatora.');
  el.hidden = false;
  el.className = 'inline-result msg msg-info';
  el.textContent = '';
  el.append(h('p', {}, 'Link do symulatora dla stoiska „' + boothId + '” (ważny ok. 2-3 minut od teraz; przepustka po wejściu trwa 30 minut):'),
    h('a', { href: st.play_path, target: '_blank', rel: 'noopener' }, location.origin + st.play_path));
}

// ---------- trafienia 10/10 ----------
let allWins = [];

function renderWins() {
  const q = $('#wins-filter').value.trim().toUpperCase();
  const rows = allWins.filter((w) => !q || String(w.token).toUpperCase().includes(q));
  const body = $('#wins-body');
  body.textContent = '';
  for (const w of rows) {
    body.append(h('tr', {}, h('td', {}, w.seq), h('td', { class: 'mono' }, w.token), h('td', {}, genotypeCell(w.genotype)),
      h('td', {}, w.booth_name || w.booth_id), h('td', {}, formatWarsaw(w.won_at)),
      h('td', {}, w.submitted_at
        ? h('span', { class: 'status-tag tag-used' }, 'wykorzystany ' + formatWarsaw(w.submitted_at))
        : h('span', { class: 'status-tag tag-active' }, 'niewykorzystany'))));
  }
  $('#wins-empty').hidden = rows.length > 0;
  $('#wins-empty').textContent = allWins.length ? 'Brak trafień pasujących do filtra.' : 'Brak trafień.';
}

export async function loadWins() {
  await guard(async () => {
    const r = await api('GET', '/api/admin/wins');
    allWins = r.wins || [];
    $('#wins-count').textContent = 'Prawdziwych trafień 10/10: ' + r.count;
    renderWins();
  });
}
$('#wins-filter').addEventListener('input', renderWins);
$('#wins-refresh').addEventListener('click', loadWins);

// ---------- podglad grafik gry (tylko lokalnie, bez zapisu na serwerze) ----------
/** Podglady certyfikatu gracza i wyniku symulatora. graphicButton: wspolna obsluga przyciskow grafik z admin.js. */
export function wireGamePreviews(graphicButton) {
  graphicButton('#pv-player-btn', '#pv-player-out', async (out) => {
    const canvas = await renderPlayerCert({ nick: $('#pv-player-nick').value, genotype: '0123012301', wonAt: new Date().toISOString(),
      token: 'HG-TEST-0001', boothName: 'Stoisko testowe' });
    await showDownload(canvas, out, 'podglad-certyfikat-gracza.png');
  });

  graphicButton('#pv-result-btn', '#pv-result-out', async (out) => {
    const best = Math.max(0, Math.min(10, Number($('#pv-result-best').value) || 0));
    const canvas = await renderResultCert({ nick: $('#pv-result-nick').value, best, boothName: 'Stoisko testowe', date: new Date().toISOString() });
    await showDownload(canvas, out, 'podglad-wynik-symulatora.png');
  });
}

// ---------- testy ----------
export const T = '/api/admin/test/';

export function updateTestLinks() {
  const id = $('#t-booth').value;
  $('#t-watch-link').href = id ? '/stoisko/' + encodeURIComponent(id) : '/';
}
$('#t-booth').addEventListener('change', updateTestLinks);
$('#t-play-link').addEventListener('click', () => runTest($('#t-arm-result'), async () => {
  const id = $('#t-booth').value;
  if (!id) throw new Error('Wybierz stoisko.');
  await showPlayLink(id, $('#t-arm-result'));
}));

/** Wynik/blad pod przyciskiem testowym. */
export function testResult(el, text, kind) {
  el.hidden = !text;
  el.textContent = text || '';
  el.className = 'inline-result msg msg-' + kind;
}

export async function runTest(el, fn) {
  try { await fn(); } catch (e) {
    if (e.status === 401) { location.reload(); return; }
    testResult(el, e.detail || e.message, 'error');
  }
}

export async function refreshTestStatus() {
  const el = $('#t-status');
  try {
    const st = await api('GET', T + 'status');
    el.textContent = (st.game_session ? 'Sesja gry: jest' : 'Sesja gry: brak (otwórz link do symulatora w tej przeglądarce)')
      + ' · Uzbrojone 10/10: ' + (st.armed ? 'tak' : 'nie')
      + ' · Pozostałe próby: ' + (st.attempts_left === null ? '-' : st.attempts_left);
  } catch (e) {
    if (e.status === 401) { location.reload(); return; }
    el.textContent = 'Błąd: ' + (e.detail || e.message);
  }
}
$('#t-refresh').addEventListener('click', refreshTestStatus);

$('#t-arm').addEventListener('click', () => runTest($('#t-arm-result'), async () => {
  await api('POST', T + 'arm-win');
  testResult($('#t-arm-result'), 'Uzbrojone: następna próba w tej przeglądarce da 10/10. Otwórz symulator przez „Link do symulatora”, wybierz stoisko i kliknij „Sprawdź parametry”.', 'ok');
  await refreshTestStatus();
}));

$('#t-reset').addEventListener('click', () => runTest($('#t-arm-result'), async () => {
  const r = await api('POST', T + 'reset-my-game');
  testResult($('#t-arm-result'), 'Próby zresetowane. Pozostałe próby dziś: ' + r.attempts_left + '.', 'ok');
  await refreshTestStatus();
}));

$('#t-force').addEventListener('click', () => runTest($('#t-force-result'), async () => {
  const id = $('#t-booth').value;
  if (!id) throw new Error('Wybierz stoisko.');
  const r = await api('POST', T + 'force-win', { booth_id: id });
  const box = $('#t-force-result');
  box.hidden = false;
  box.className = 'inline-result msg msg-ok';
  box.textContent = '';
  const oldG = h('div', { class: 'genotype genotype-mini' });
  const newG = h('div', { class: 'genotype genotype-mini' });
  renderGenotype(oldG, r.old_genotype);
  renderGenotype(newG, r.new_genotype);
  box.append(h('p', {}, 'Trafienie wymuszone na stoisku „' + id + '”.'),
    h('p', {}, 'Stary genotyp: ', oldG), h('p', {}, 'Nowy genotyp: ', newG),
    h('a', { href: '/stoisko/' + encodeURIComponent(id), target: '_blank', rel: 'noopener' }, 'Zobacz ekran stoiska'));
  await ctx.loadBooths();
}));

$('#t-wipe-confirm').addEventListener('input', () => {
  $('#t-wipe').disabled = $('#t-wipe-confirm').value.trim() !== 'USUŃ';
});

$('#t-wipe').addEventListener('click', () => runTest($('#t-wipe-result'), async () => {
  if (!confirm('Na pewno usunąć wszystkie zgłoszenia i dane graczy? Tej operacji nie można cofnąć.')) return;
  await api('POST', T + 'wipe', { confirm: $('#t-wipe-confirm').value.trim() });
  $('#t-wipe-confirm').value = '';
  $('#t-wipe').disabled = true;
  testResult($('#t-wipe-result'), 'Dane testowe wyczyszczone. Stoiska dostały nowe genotypy.', 'ok');
  await Promise.all([ctx.loadBooths(), ctx.loadDays(), refreshTestStatus()]);
}));

// ---------- weryfikacja Tokenu Losu (Komisja Konkursowa, §6.2 regulaminu) ----------
let checkedToken = null;

function checkLine(el, ok, text) {
  el.textContent = '';
  el.className = ok === null ? '' : ok ? 'check-ok' : 'check-bad';
  el.append(icon(ok === null ? 'ti-info-circle' : ok ? 'ti-circle-check' : 'ti-circle-x'), ' ' + text);
}

function showToken(r) {
  checkedToken = r.exists ? r.token : null;
  $('#token-result').hidden = false;
  checkLine($('#tc-exists'), r.exists, r.exists ? '1. Token istnieje w rejestrze wygranych 10/10.' : '1. Tokenu nie ma w rejestrze wygranych 10/10 (' + r.token + ').');
  const g = $('#token-genotype');
  g.hidden = !r.exists;
  if (r.exists) renderGenotype(g, r.genotype);
  checkLine($('#tc-pattern'), null, r.exists
    ? '2. Wzór i data z rejestru (porównaj z grafiką): ' + formatWarsaw(r.won_at) + ', stoisko: ' + (r.booth_name || '-') + '.'
    : '2. Brak wzoru i daty do porównania.');
  checkLine($('#tc-unused'), r.exists ? !r.submitted_at : false, r.exists
    ? (r.submitted_at ? '3. Token był już wykorzystany w zgłoszeniu (' + formatWarsaw(r.submitted_at) + ').' : '3. Token nie został wykorzystany we wcześniejszym zgłoszeniu.')
    : '3. Nie dotyczy.');
  $('#token-meta').textContent = r.exists ? 'Token: ' + r.token : '';
  $('#token-submit').hidden = !(r.exists && !r.submitted_at);
  $('#token-unsubmit').hidden = !(r.exists && r.submitted_at);
}

async function lookupToken(value) {
  await guard(async () => {
    showToken(await api('GET', '/api/admin/tokens/' + encodeURIComponent(value)));
  });
}

$('#token-form').addEventListener('submit', (ev) => {
  ev.preventDefault();
  lookupToken($('#token-input').value);
});

$('#token-submit').addEventListener('click', async () => {
  if (!checkedToken) return;
  await guard(async () => {
    await api('POST', '/api/admin/tokens/' + encodeURIComponent(checkedToken) + '/submit');
    setMessage(msg, 'Token oznaczony jako wykorzystany.', 'ok');
    await Promise.all([lookupToken(checkedToken), loadWins()]);
  });
});

$('#token-unsubmit').addEventListener('click', async () => {
  if (!checkedToken) return;
  if (!confirm('Cofnąć oznaczenie tokenu jako wykorzystanego?')) return;
  await guard(async () => {
    await api('POST', '/api/admin/tokens/' + encodeURIComponent(checkedToken) + '/unsubmit');
    setMessage(msg, 'Oznaczenie cofnięte.', 'ok');
    await Promise.all([lookupToken(checkedToken), loadWins()]);
  });
});

// ---------- szanse i próby (ustawienia gry; tylko administrator) ----------
const BONUS = [['nowy', 'Nowy dawca'], ['zarejestrowany', 'Zarejestrowany dawca'], ['faktyczny', 'Faktyczny dawca'], ['post', 'Post / story']];
const FIELD_PL = {
  win_one_in: 'Szansa 10/10', match_weights: 'Rozkład 0-9', daily_attempts: 'Limit prób',
  bonus: 'Dodatkowe próby', contest_deadline: 'Koniec zgłoszeń do konkursu', facebook_url: 'Link do Facebooka',
};
for (const [k, l] of BONUS) FIELD_PL['bonus.' + k] = 'Dodatkowe próby: ' + l.toLowerCase();
let gameSettings = null; // ostatni stan z serwera (do podsumowania zmian i „Przywróć domyślne”)

const weightInputs = () => [...document.querySelectorAll('#odds-weights input')];
const intOf = (el) => (/^\d+$/.test(el.value.trim()) ? Number(el.value.trim()) : NaN);
const pctPl = (v) => new Intl.NumberFormat('pl-PL', v >= 0.01 ? { maximumFractionDigits: 2 } : { maximumSignificantDigits: 2 }).format(v) + '%';
const deadlineOf = (d) => (d && d.custom ? d.value : '');

function buildOddsForm() {
  const grid = $('#odds-weights');
  for (let k = 0; k < 10; k++) {
    grid.append(h('div', {}, h('label', { for: 'odds-w-' + k }, k + '/10'),
      h('input', { type: 'number', id: 'odds-w-' + k, inputmode: 'numeric', min: '0', max: '100', step: '1', required: '', 'aria-describedby': 'odds-weights-hint odds-sum' })));
  }
  $('#odds-bonus').append(...BONUS.map(([k, l]) => h('div', {}, h('label', { for: 'odds-bonus-' + k }, l),
    h('input', { type: 'number', id: 'odds-bonus-' + k, inputmode: 'numeric', min: '0', max: '100', step: '1', required: '', 'aria-describedby': 'odds-bonus-' + k + '-err' }),
    h('p', { class: 'odds-err', id: 'odds-bonus-' + k + '-err', hidden: '' }))));
}

/** Podpowiedź z procentem szansy, licznik sumy rozkładu i słupki podglądu. */
function updateOddsPreview() {
  const n = intOf($('#odds-win'));
  $('#odds-win-pct').textContent = n >= 1 ? 'To ' + pctPl(100 / n) + ' na każdą próbę.' : '';
  const ws = weightInputs().map(intOf);
  const sum = ws.reduce((a, w) => a + (Number.isNaN(w) ? 0 : w), 0);
  const ok = sum === 100 && !ws.some(Number.isNaN);
  const el = $('#odds-sum');
  el.className = 'odds-sum' + (ok ? '' : ' odds-sum-bad');
  el.textContent = 'Suma: ' + sum + '%' + (ok ? '' : (sum === 100 ? '. Uzupełnij puste pola.' : '. Błąd: suma musi wynosić 100% (' + (sum < 100 ? 'brakuje ' + (100 - sum) : 'o ' + (sum - 100) + ' za dużo') + ').'));
  $('#odds-bars').replaceChildren(...ws.map((w, k) => {
    const v = Number.isNaN(w) ? 0 : Math.min(w, 100);
    const fill = h('span', { class: 'odds-bar-fill' });
    fill.style.width = v + '%';
    return h('div', { class: 'odds-bar' }, h('span', { class: 'odds-bar-k' }, k + '/10'), h('span', { class: 'odds-bar-track', 'aria-hidden': 'true' }, fill), h('span', { class: 'odds-bar-v' }, v + '%'));
  }));
}

function fillOddsForm(s, withMeta = true) {
  $('#odds-win').value = s.win_one_in;
  weightInputs().forEach((el, k) => { el.value = s.match_weights[k]; });
  $('#odds-daily').value = s.daily_attempts;
  for (const [k] of BONUS) $('#odds-bonus-' + k).value = s.bonus[k];
  if (withMeta) {
    ctx.fillDeadline('#set-contest-deadline', '#set-contest-deadline-hint', s.contest_deadline);
    $('#set-facebook').value = s.facebook_url || '';
  }
  clearOddsErrors();
  updateOddsPreview();
}

function fmtVal(field, v) {
  if (v === null || v === undefined || v === '') return field === 'contest_deadline' ? 'domyślny' : 'brak';
  if (field === 'win_one_in') return '1/' + v;
  if (field === 'contest_deadline' && typeof v === 'object') return v.custom ? v.value : 'domyślny';
  if (Array.isArray(v)) return v.join(' / ');
  if (typeof v === 'object') return BONUS.map(([k, l]) => l + ' ' + v[k]).join(', ');
  return String(v);
}

function renderOddsHistory(list) {
  const ul = $('#odds-history');
  ul.replaceChildren(...(list || []).map((e) => h('li', {}, h('strong', {}, formatWarsaw(e.at) + ', ' + e.login),
    h('ul', {}, ...Object.entries(e.changes || {}).map(([f, [a, b]]) => h('li', {}, (FIELD_PL[f] || f) + ': ' + fmtVal(f, a) + ' → ' + fmtVal(f, b)))))));
  $('#odds-history-empty').hidden = ul.children.length > 0;
}

function applyGameSettings(s) {
  gameSettings = s;
  fillOddsForm(s);
  renderOddsHistory(s.history);
}

export async function loadGameSettings() {
  await guard(async () => applyGameSettings(await api('GET', '/api/admin/game-settings')));
}

function clearOddsErrors() {
  for (const el of document.querySelectorAll('#odds-form .odds-err')) { el.hidden = true; el.textContent = ''; }
  for (const el of document.querySelectorAll('#odds-form [aria-invalid]')) el.removeAttribute('aria-invalid');
}

/** Sprawdza formularz; błędy obok pól, fokus na pierwszym błędnym. Zwraca dane do PUT albo null. */
function readOddsForm() {
  clearOddsErrors();
  const bad = [];
  const fail = (input, errId, text) => {
    input.setAttribute('aria-invalid', 'true');
    if (errId) { $(errId).textContent = text; $(errId).hidden = false; }
    bad.push(input);
  };
  const range = (el, lo, hi, errId) => {
    const v = intOf(el);
    if (Number.isNaN(v) || v < lo || v > hi) fail(el, errId, 'Wpisz liczbę całkowitą od ' + lo + ' do ' + hi + '.');
    return v;
  };
  const win = range($('#odds-win'), 1, 1000000, '#odds-win-err');
  const weights = weightInputs().map((el) => {
    const v = intOf(el);
    if (Number.isNaN(v) || v < 0 || v > 100) fail(el, null, '');
    return v;
  });
  if (weights.reduce((a, w) => a + w, 0) !== 100) {
    for (const el of weightInputs()) if (!bad.includes(el)) { el.setAttribute('aria-invalid', 'true'); bad.push(el); }
  }
  const daily = range($('#odds-daily'), 1, 100, '#odds-daily-err');
  const bonus = {};
  for (const [k] of BONUS) bonus[k] = range($('#odds-bonus-' + k), 0, 100, '#odds-bonus-' + k + '-err');
  const url = $('#set-facebook').value.trim();
  if (url && !url.startsWith('https://')) fail($('#set-facebook'), '#set-facebook-err', 'Adres Facebooka musi zaczynać się od https://.');
  updateOddsPreview(); // licznik sumy pokazuje błąd rozkładu
  if (bad.length) {
    const first = document.querySelector('#odds-form [aria-invalid="true"]'); // pierwszy w kolejności formularza
    (first || bad[0]).focus();
    setMessage(msg, 'Popraw zaznaczone pola.', 'error');
    return null;
  }
  return { win_one_in: win, match_weights: weights, daily_attempts: daily, bonus,
    contest_deadline: $('#set-contest-deadline').value || '', facebook_url: url };
}

/** Lista zmienionych wartości do okna potwierdzenia. */
function oddsChanges(cur, next) {
  const out = [];
  if (cur.win_one_in !== next.win_one_in) out.push('Szansa 10/10: 1/' + cur.win_one_in + ' → 1/' + next.win_one_in);
  if (cur.match_weights.join() !== next.match_weights.join()) out.push('Rozkład 0-9: zmieniony (' + next.match_weights.join(' / ') + ')');
  if (cur.daily_attempts !== next.daily_attempts) out.push('Limit prób: ' + cur.daily_attempts + ' → ' + next.daily_attempts);
  for (const [k, l] of BONUS) if (cur.bonus[k] !== next.bonus[k]) out.push('Dodatkowe próby, ' + l.toLowerCase() + ': ' + cur.bonus[k] + ' → ' + next.bonus[k]);
  const dl = deadlineOf(cur.contest_deadline);
  if (dl !== next.contest_deadline) out.push('Koniec zgłoszeń do konkursu: ' + (dl || 'domyślny') + ' → ' + (next.contest_deadline || 'domyślny'));
  if ((cur.facebook_url || '') !== next.facebook_url) out.push('Link do Facebooka: ' + (cur.facebook_url || 'brak') + ' → ' + (next.facebook_url || 'brak'));
  return out;
}

let pendingOdds = null;
const oddsSave = $('#odds-save');
const oddsSaveKids = [...oddsSave.childNodes]; // ikona i tekst do przywrócenia po zapisie

buildOddsForm();
$('#odds-form').addEventListener('input', updateOddsPreview);
$('#odds-form').addEventListener('submit', (ev) => {
  ev.preventDefault();
  setMessage(msg, '');
  if (!gameSettings) { loadGameSettings(); return; }
  const data = readOddsForm();
  if (!data) return;
  const changes = oddsChanges(gameSettings, data);
  if (!changes.length) { setMessage(msg, 'Brak zmian do zapisania.', 'info'); return; }
  pendingOdds = data;
  $('#odds-changes').replaceChildren(...changes.map((c) => h('li', {}, c)));
  $('#odds-dialog').showModal();
});
$('#odds-cancel').addEventListener('click', () => $('#odds-dialog').close());
$('#odds-confirm').addEventListener('click', async () => {
  $('#odds-dialog').close();
  const data = pendingOdds;
  if (!data) return;
  oddsSave.disabled = true;
  oddsSave.textContent = 'Zapisywanie…';
  try {
    await guard(async () => {
      applyGameSettings(await api('PUT', '/api/admin/game-settings', data));
      setMessage(msg, 'Szanse i próby zapisane.', 'ok');
    });
  } finally {
    oddsSave.disabled = false;
    oddsSave.replaceChildren(...oddsSaveKids);
  }
});
$('#odds-defaults').addEventListener('click', () => {
  if (!gameSettings || !gameSettings.defaults) return;
  fillOddsForm(gameSettings.defaults, false);
  setMessage(msg, 'Wpisano wartości domyślne. Zapisz, aby je zastosować.', 'info');
});
