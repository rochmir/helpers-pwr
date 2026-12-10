// Jedno logowanie dla wolontariuszy i administratorow. Po zalogowaniu ta sama strona pokazuje funkcje wg rangi.
import { api, $, h, setMessage } from './common.js';
import { initVolunteer, stopVolunteer } from './wolontariusz.js';
import { initAdmin } from './admin.js';
import { initInfopack } from './infopack.js';

const msg = $('#panel-msg');
const ROLE_PL = { admin: 'administrator', coordinator: 'koordynator', volunteer: 'wolontariusz' };
// Sekcje panelu koordynatora (przebieg akcji); reszta jest tylko dla administratora.
const COORDINATOR_SECTIONS = new Set(['stats', 'closures', 'votes', 'booths', 'volunteers']);
let adminLoaded = false;
let boothsLoaded = false;
let navWired = false;
let currentMe = null;
const SECTION_KEY = 'hp_admin_section'; // zapamietana sekcja panelu admina (tylko w tej przegladarce)

function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* tryb prywatny */ } }

/** Lista rozwijana sekcji admina: widoczna jest jedna, reszta ma atrybut hidden (DOM i pola formularzy zostaja). */
const BOOTH_SECTION = 'stoisko';

function wireAdminNav(role) {
  if (navWired) return;
  navWired = true;
  const sel = $('#admin-section');
  const all = [...document.querySelectorAll('#admin-part > section.card')];
  const slug = (sec) => sec.id.replace(/-section$/, '');
  const sections = all.filter((sec) => role === 'admin' || COORDINATOR_SECTIONS.has(slug(sec)));
  for (const sec of all) if (!sections.includes(sec)) sec.hidden = true;
  const panel = $('#panel');
  const side = $('#admin-side');
  const ICONS = { stats: 'ti-chart-bar', closures: 'ti-flag-check', votes: 'ti-list-check', infopack: 'ti-info-circle', stoisko: 'ti-qrcode', booths: 'ti-building-store', volunteers: 'ti-users', faculties: 'ti-school', wins: 'ti-trophy', token: 'ti-ticket', legal: 'ti-file-text', partners: 'ti-heart-handshake', settings: 'ti-settings', odds: 'ti-adjustments', preview: 'ti-photo', tests: 'ti-flask' };
  const GROUPS = [['live', 'Na żywo'], ['contest', 'Symulator HLA'], ['setup', 'Przygotowanie'], ['tests', 'Testy']];
  const item = (value, label) => h('button', { type: 'button', class: 'side-item', 'data-section': value }, h('i', { class: 'ti ' + (ICONS[value] || 'ti-point'), 'aria-hidden': 'true' }), label);
  for (const [group, title] of GROUPS) {
    const inGroup = sections.filter((sec) => sec.dataset.group === group);
    const items = inGroup.map((sec) => [slug(sec), sec.querySelector('h2').textContent.trim()]);
    if (group === 'live') items.unshift([BOOTH_SECTION, 'Widok stoiska']); // kody QR jak u wolontariusza
    if (!items.length) continue; // koordynator nie widzi pustych grup
    sel.append(h('optgroup', { label: title }, ...items.map(([v, l]) => h('option', { value: v }, l))));
    side.append(h('p', { class: 'side-group' }, title), ...items.map(([v, l]) => item(v, l)));
  }
  // stare adresy sekcji (przed połączeniem w „Wydziały”)
  const ALIASES = { students: 'faculties', dictionary: 'faculties' };
  const known = (v) => v === BOOTH_SECTION || sections.some((sec) => slug(sec) === v);
  const apply = (v, store) => {
    v = ALIASES[v] || v;
    if (!known(v)) v = 'stats';
    sel.value = v;
    for (const b of side.querySelectorAll('.side-item')) {
      const on = b.dataset.section === v;
      b.classList.toggle('active', on);
      if (on) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current');
    }
    panel.classList.toggle('admin-view-booth', v === BOOTH_SECTION);
    panel.classList.toggle('admin-view-section', v !== BOOTH_SECTION);
    for (const sec of sections) sec.hidden = slug(sec) !== v;
    if (store) {
      lsSet(SECTION_KEY, v);
      try { history.replaceState(null, '', '#' + v); } catch (e) { /* bez hasha */ }
      // przewinięta strona: pokaż początek nowej sekcji zamiast środka
      const top = $('#panel-layout').getBoundingClientRect().top;
      if (top < 0) window.scrollBy({ top: top - 16 });
    }
  };
  const fromHash = () => location.hash.replace(/^#/, '').replace(/-section$/, '');
  apply(fromHash() || lsGet(SECTION_KEY) || '', false);
  sel.addEventListener('change', () => apply(sel.value, true));
  side.addEventListener('click', (ev) => { const b = ev.target.closest('button[data-section]'); if (b) apply(b.dataset.section, true); });
  window.addEventListener('hashchange', () => apply(fromHash(), true));
}

async function showLogin() {
  stopVolunteer();
  $('#password-section').hidden = true;
  $('#panel').hidden = true;
  $('#login-section').hidden = false;
  $('#nav-panel').hidden = true;
  let prefill = new URLSearchParams(location.search).get('login');
  try { prefill = prefill || sessionStorage.getItem('hp_login'); sessionStorage.removeItem('hp_login'); } catch (e) { /* tryb prywatny */ }
  if (prefill && !$('#login').value) {
    $('#login').value = prefill.trim().toLowerCase();
    $('#password').focus();
  }
}

async function loadBoothChoices() {
  if (boothsLoaded) return;
  const sel = $('#booth-pick');
  try {
    for (const b of await api('GET', '/api/booths')) sel.append(h('option', { value: b.id }, b.name));
    boothsLoaded = true;
  } catch (e) {
    setMessage(msg, 'Nie udało się pobrać listy stoisk: ' + (e.detail || e.message), 'error');
  }
}

function showPasswords(on) {
  for (const id of ['#password-current', '#password-new', '#password-repeat']) $(id).type = on ? 'text' : 'password';
}

/** Formularz zmiany hasla; forced = pierwsze logowanie (bez panelu i bez pytania o obecne haslo). */
function showPassword(me, forced) {
  $('#login-section').hidden = true;
  $('#panel').hidden = true;
  $('#password-section').hidden = false;
  $('#password-form').reset();
  showPasswords(false);
  $('#password-user').value = me.login;
  $('#password-hint').textContent = forced
    ? 'To pierwsze logowanie hasłem startowym. Ustaw własne hasło, żeby wejść do panelu.' : '';
  $('#password-current-wrap').hidden = forced;
  $('#password-current').required = !forced;
  $('#password-cancel').textContent = forced ? 'Wyloguj' : 'Anuluj';
  $('#password-cancel').dataset.forced = forced ? '1' : '';
  $('#password-new').focus();
}

/** Po zalogowaniu: wymuszona zmiana hasla, przekierowanie na ?next= albo panel. */
async function enter() {
  const me = await api('GET', '/api/auth/me');
  currentMe = me;
  if (me.must_change) { showPassword(me, true); return; }
  if (await maybeRedirect(me)) return;
  await showPanel(me);
}

async function showPanel(me) {
  $('#password-section').hidden = true;
  // zwykly admin i wolontariusz maja haslo w bazie; konto awaryjne "admin" zmienia sie na serwerze
  $('#password-open').hidden = me.login === 'admin';
  $('#login-section').hidden = true;
  $('#panel').hidden = false;
  $('#nav-panel').hidden = false;
  $('#who-login').textContent = me.login;
  $('#who-role').textContent = ROLE_PL[me.role] || me.role;
  const staff = me.role !== 'volunteer'; // administrator albo koordynator
  $('#login-title').textContent = { admin: 'Panel administratora', coordinator: 'Panel koordynatora' }[me.role] || 'Panel wolontariusza';
  $('#login-lead').textContent = me.role === 'coordinator'
    ? 'Przebieg akcji na żywo: statystyki, zgłoszenia, zakończenie dnia, stoiska i wolontariusze.'
    : me.role === 'admin'
    ? 'Przebieg akcji na żywo, konkurs HLA i przygotowanie akcji. Sekcje wybierzesz z menu.'
    : 'Wybierz stoisko, kategorię i pokaż kod QR osobie po weryfikacji na stoisku.';
  await initInfopack(me.role);
  await loadBoothChoices();
  const booth = me.booth && me.booth.id ? me.booth : null;
  $('#booth-pick').value = booth ? booth.id : '';
  $('#booth-hint').textContent = booth
    ? 'Kody QR i liczniki dotyczą wybranego stoiska. Możesz je zmienić w dowolnej chwili.'
    : 'Wybierz stoisko, przy którym dziś pracujesz. Dopiero wtedy pojawią się kody QR i liczniki.';
  $('#volunteer-part').hidden = !booth;
  await initVolunteer({ role: me.role, booth });
  $('#admin-part').hidden = !staff;
  $('#admin-switch').hidden = !staff;
  $('#admin-side').hidden = !staff;
  $('#panel-layout').classList.toggle('is-admin', staff);
  $('#panel').classList.toggle('role-coordinator', me.role === 'coordinator');
  if (!staff) $('#panel').classList.remove('admin-view-booth', 'admin-view-section');
  if (staff) wireAdminNav(me.role);
  if (staff && !adminLoaded) {
    adminLoaded = true;
    await initAdmin(me.role);
  }
}

/** Docelowa strona po logowaniu: tylko ekran stoiska (/stoisko/{id}), nic spoza tej witryny. */
function nextPath() {
  const n = new URLSearchParams(location.search).get('next') || '';
  return /^\/stoisko\/[a-z0-9]{1,20}$/.test(n) ? n : null;
}

function confirmBooth(id) {
  const opt = [...$('#booth-pick').options].find((o) => o.value === id);
  return confirm('Czy na pewno jesteś na stanowisku „' + (opt ? opt.textContent : id) + '”?');
}

/** Jest ?next=/stoisko/{id}: wolontariusz z innym stoiskiem dostaje je wybrane, potem przechodzimy na ekran. */
async function maybeRedirect(me) {
  const next = nextPath();
  if (!next) return false;
  const id = next.split('/').pop();
  try {
    if (me.role === 'volunteer' && (!me.booth || me.booth.id !== id)) {
      await loadBoothChoices();
      if (!confirmBooth(id)) return false;
      await api('POST', '/api/auth/booth', { booth_id: id });
    }
  } catch (e) {
    setMessage(msg, e.detail || e.message, 'error');
    return false;
  }
  location.replace(next);
  return true;
}

async function init() {
  try {
    await enter();
  } catch (e) {
    if (e.status === 401) await showLogin();
    else setMessage(msg, e.detail || e.message, 'error');
  }
}

$('#login-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  setMessage(msg, '');
  try {
    await api('POST', '/api/auth/login', {
      login: $('#login').value.trim().toLowerCase(),
      password: $('#password').value,
    });
    $('#password').value = '';
    await enter();
  } catch (e) {
    setMessage(msg, e.status === 401 ? 'Błędny login lub hasło.' : (e.detail || e.message), 'error');
  }
});

$('#booth-pick').addEventListener('change', async () => {
  setMessage(msg, '');
  const id = $('#booth-pick').value;
  if (!id) return;
  if (!confirmBooth(id)) {
    $('#booth-pick').value = currentMe && currentMe.booth ? currentMe.booth.id : '';
    return;
  }
  try {
    await api('POST', '/api/auth/booth', { booth_id: id });
    currentMe = await api('GET', '/api/auth/me');
    await showPanel(currentMe);
  } catch (e) {
    setMessage(msg, e.detail || e.message, 'error');
  }
});

$('#password-open').addEventListener('click', () => showPassword(currentMe, false));

$('#password-cancel').addEventListener('click', async () => {
  setMessage(msg, '');
  if ($('#password-cancel').dataset.forced) { $('#logout-btn').click(); return; }
  await showPanel(currentMe);
});

$('#password-show').addEventListener('change', (ev) => showPasswords(ev.target.checked));

$('#password-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  setMessage(msg, '');
  if ($('#password-new').value !== $('#password-repeat').value) {
    setMessage(msg, 'Hasła nie są takie same.', 'error');
    return;
  }
  const btn = $('#password-form button[type=submit]');
  btn.disabled = true;
  try {
    await api('POST', '/api/auth/password', { current: $('#password-current').value, new: $('#password-new').value });
    $('#password-form').reset();
    await enter();
    setMessage(msg, 'Hasło zmienione.', 'ok');
  } catch (e) {
    if (e.status === 401) { location.reload(); return; }
    setMessage(msg, e.detail || e.message, 'error');
  } finally {
    btn.disabled = false;
  }
});

$('#logout-btn').addEventListener('click', async () => {
  try { await api('POST', '/api/auth/logout'); } catch (e) { /* ignoruj */ }
  // Przeladowanie czysci stan sekcji admina (nastepny uzytkownik moze miec inna range).
  location.reload();
});

init();
