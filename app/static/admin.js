// Czesc panelu dla administratora. Logowanie i wybor rangi robi login.js, tu tylko sekcje admina.
import { api, $, h, icon, setMessage, formatWarsaw, formatDateTime, formatDateRange, renderGenotype, getConfig, facultyLabel, qrUrl } from './common.js';
import { initStats } from './stats-admin.js';
import { initClosures } from './closures-admin.js';
import { renderSocial, renderPlayerCert, renderDonorCert, renderResultCert, showDownload, makeGraphic } from './cert.js';

const msg = $('#panel-msg');
let booths = [];
let faculties = [];
let adminRole = 'admin'; // admin albo coordinator: koordynator nie usuwa stoisk ani kont innych rang

async function guard(fn, target = msg) {
  setMessage(target, '');
  try { return await fn(); } catch (e) {
    if (e.status === 401) { location.reload(); return undefined; }
    setMessage(target, e.detail || e.message, 'error');
    return undefined;
  }
}

/** Wczytuje wszystkie sekcje admina (wywolywane raz po zalogowaniu administratora). */
export async function initAdmin(role = 'admin') {
  adminRole = role;
  const options = role === 'admin' ? [['admin', 'Administrator'], ['coordinator', 'Koordynator'], ['volunteer', 'Wolontariusz']]
    : [['volunteer', 'Wolontariusz']]; // koordynator zakłada tylko wolontariuszy
  $('#vol-role').replaceChildren(...options.map(([v, t]) => h('option', { value: v }, t)));
  const shared = [loadBooths(), loadVolunteers(), loadHours(), loadVotes(), initStats(), initClosures()];
  if (role !== 'admin') { await Promise.all(shared); return; }
  await Promise.all([...shared, loadDictionary(), loadDays(), refreshTestStatus(), loadDefaultPassword(), loadWins(),
    loadPartners(), loadSettings(), loadLegal()]);
}

async function loadHours() {
  await guard(async () => { $('#booth-hours').value = (await api('GET', '/api/admin/booth-hours')).hours; });
}

// ---------- stoiska ----------
async function loadBooths() {
  await guard(async () => {
    booths = await api('GET', '/api/admin/booths');
    const body = $('#booths-body');
    body.textContent = '';
    for (const b of booths) {
      const act = (a, ico, label, title, cls = '') => h('button', { class: 'btn btn-small ' + cls, type: 'button', 'data-action': a, 'data-id': b.id, title: title || label }, icon(ico), label);
      const genotypeCell = h('div', { class: 'genotype genotype-mini', 'aria-label': 'Genotyp stoiska' });
      renderGenotype(genotypeCell, b.current_genotype);
      const more = h('details', { class: 'row-menu' }, h('summary', { class: 'btn btn-small' }, icon('ti-dots'), 'Więcej'),
        h('div', { class: 'row-menu-list' }, act('playlink', 'ti-link', 'Link do symulatora', 'Link do symulatora (ważny ok. 1-2 min)'),
          b.is_lecture ? act('gamelink', 'ti-dice-5', 'Stały link do gry') : act('screen', 'ti-device-desktop', 'Link ekranu', 'Stały link ekranu stoiska bez logowania'),
          act('reset-stats', 'ti-eraser', 'Wyzeruj liczniki', 'Zeruje próby i trafienia 10/10 tego stanowiska'),
          act('reset', 'ti-refresh', 'Resetuj genotyp'),
          ...(b.is_lecture || adminRole !== 'admin' ? [] : [act('delete', 'ti-trash', 'Usuń stoisko', 'Usuń stoisko', 'btn-danger')])));
      body.append(h('tr', {},
        h('td', { class: 'booth-name-cell', 'data-label': 'Nazwa' }, b.name, h('small', { class: 'booth-note mono' }, b.id),
          b.is_lecture ? h('small', { class: 'booth-note' }, 'bez wolontariusza, poza wykazami') : null),
        h('td', { 'data-label': 'Miejsce i termin' }, [b.building, formatDateRange(b.date_from, b.date_to), b.hours ? 'godz. ' + b.hours : ''].filter(Boolean).join(', ')),
        h('td', { class: 'num', 'data-label': 'Zgłoszenia' }, b.registered),
        h('td', { class: 'num', 'data-label': '10/10' }, b.matches_count), h('td', { class: 'num', 'data-label': 'Próby' }, b.rolls_count),
        h('td', { 'data-label': 'Genotyp' }, genotypeCell),
        h('td', { class: 'actions', 'data-label': 'Akcje' },
          h('a', { class: 'btn btn-small', href: '/stoisko/' + encodeURIComponent(b.id), target: '_blank', rel: 'noopener', title: 'Otwórz ekran stoiska' }, icon('ti-device-tv'), 'Ekran'),
          b.is_lecture ? act('screen', 'ti-presentation', 'Link prezentacyjny', 'Ekran z kodem QR', 'btn-primary btn-present') : null,
          act('edit', 'ti-pencil', 'Edytuj', 'Nazwa, budynek, termin i godziny'), more)));
    }
    fillBoothSelects();
    const voteBooth = $('#vote-add-booth');
    const chosen = voteBooth.value;
    voteBooth.replaceChildren(h('option', { value: '' }, 'Wybierz stoisko'), ...booths.map((b) => h('option', { value: b.id }, b.name)));
    voteBooth.value = booths.some((b) => b.id === chosen) ? chosen : '';
  });
}

$('#booths-body').addEventListener('click', async (ev) => {
  const btn = ev.target.closest('button[data-action]');
  if (!btn) return;
  btn.closest('details.row-menu')?.removeAttribute('open');
  const id = btn.dataset.id;
  if (btn.dataset.action === 'screen') { await toggleScreenRow(btn); return; }
  if (btn.dataset.action === 'gamelink') { await toggleGameRow(btn); return; }
  if (btn.dataset.action === 'edit') { toggleEditRow(btn); return; }
  const b = booths.find((x) => x.id === id);
  const enc = encodeURIComponent(id);
  await guard(async () => {
    switch (btn.dataset.action) {
      case 'reset-stats':
        if (!confirm('Wyzerować liczniki stanowiska „' + (b ? b.name : id) + '” (próby: ' + (b ? b.rolls_count : '?') +
          ', trafienia 10/10: ' + (b ? b.matches_count : '?') + ')? Zgłoszenia do statystyk i tokeny trafień zostają. Tej operacji nie można cofnąć.')) return;
        await api('POST', '/api/admin/booths/' + enc + '/reset-stats');
        await loadBooths();
        setMessage(msg, 'Liczniki stanowiska wyzerowane.', 'ok');
        return;
      case 'playlink':
        await showPlayLink(id, $('#booth-link-out'));
        return;
      case 'reset':
        if (!confirm('Zresetować genotyp stoiska „' + id + '”?')) return;
        await api('POST', '/api/admin/booths/' + enc + '/reset-genotype');
        break;
      case 'delete':
        if (!confirm('Usunąć stoisko „' + id + '”? Tej operacji nie można cofnąć.')) return;
        await api('DELETE', '/api/admin/booths/' + enc);
        break;
    }
    await loadBooths();
  });
});

/** Rozwija pod wierszem stoiska dodatkowy wiersz rodzaju kind (zwija, gdy jest już otwarty; inny rodzaj zastępuje).
 *  Zwraca kontener albo null, gdy wiersz został zwinięty. */
function toggleRowBox(btn, kind, span = 7) {
  const row = btn.closest('tr');
  const next = row.nextElementSibling;
  if (next && next.classList.contains('screen-row')) {
    next.remove();
    if (next.dataset.kind === kind) return null;
  }
  const box = h('div', { class: 'inline-form' });
  row.after(h('tr', { class: 'screen-row', 'data-kind': kind }, h('td', { colspan: span }, box)));
  return box;
}

/** Formularz edycji stoiska pod wierszem: nazwa, budynek, daty i własne godziny. */
function toggleEditRow(btn) {
  const box = toggleRowBox(btn, 'edit');
  if (!box) return;
  const b = booths.find((x) => x.id === btn.dataset.id);
  const field = (id, label, attrs) => h('div', {}, h('label', { for: id }, label), h('input', { id, ...attrs }));
  const p = 'eb-' + b.id + '-';
  const form = h('form', { class: 'booth-edit', 'data-id': b.id },
    h('div', { class: 'field-row' },
      field(p + 'name', 'Nazwa', { type: 'text', name: 'name', required: true, maxlength: 80, value: b.name }),
      field(p + 'building', 'Budynek', { type: 'text', name: 'building', maxlength: 40, placeholder: 'np. C-13', value: b.building || '' })),
    h('div', { class: 'field-row' },
      field(p + 'from', 'Od', { type: 'date', name: 'date_from', value: b.date_from || '' }),
      field(p + 'to', 'Do', { type: 'date', name: 'date_to', value: b.date_to || '' })),
    field(p + 'hours', 'Godziny tego stanowiska (puste = wspólne godziny)', { type: 'text', name: 'hours', maxlength: 60, placeholder: 'np. 10:00-16:00', value: b.hours || '' }),
    h('div', { class: 'copy-row' },
      h('button', { class: 'btn btn-primary', type: 'submit' }, icon('ti-device-floppy'), 'Zapisz'),
      h('button', { class: 'btn', type: 'button', 'data-edit': 'cancel' }, 'Anuluj')));
  box.append(form);
  form.elements.name.focus();
}

$('#booths-body').addEventListener('submit', async (ev) => {
  const form = ev.target.closest('form.booth-edit');
  if (!form) return;
  ev.preventDefault();
  const f = form.elements;
  await guard(async () => {
    await api('PATCH', '/api/admin/booths/' + encodeURIComponent(form.dataset.id), { name: f.name.value.trim(),
      building: f.building.value.trim(), date_from: f.date_from.value, date_to: f.date_to.value, hours: f.hours.value.trim() });
    await loadBooths();
    setMessage(msg, 'Zapisano zmiany stoiska.', 'ok');
  });
});

$('#booths-body').addEventListener('click', (ev) => {
  const btn = ev.target.closest('button[data-edit="cancel"]');
  if (btn) btn.closest('tr').remove();
});

/** Rozwija pod wierszem stoiska pole z linkiem do ekranu (zwija, gdy jest już otwarte). */
async function toggleScreenRow(btn) {
  const box = toggleRowBox(btn, 'screen');
  if (!box) return;
  await guard(async () => {
    renderScreenLink(btn.dataset.id, box, (await api('GET', '/api/admin/booths/' + encodeURIComponent(btn.dataset.id) + '/screen')).url);
  });
}

/** Staly link prosto do gry Prezentacji: kopiowanie, pobranie QR (SVG), wymiana. */
async function toggleGameRow(btn) {
  const box = toggleRowBox(btn, 'game');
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

$('#booth-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await guard(async () => {
    await api('POST', '/api/admin/booths', { id: $('#nb-id').value.trim(), name: $('#nb-name').value.trim(),
      building: $('#nb-building').value.trim(), date_from: $('#nb-from').value || null, date_to: $('#nb-to').value || null });
    ev.target.reset();
    await loadBooths();
    setMessage(msg, 'Stoisko utworzone.', 'ok');
  });
});

$('#reset-all-stats').addEventListener('click', async () => {
  const word = prompt('Wyzerować liczniki prób i trafień 10/10 WSZYSTKICH stanowisk (także Prezentacji)? Zgłoszenia do statystyk i tokeny trafień zostają.\n\nWpisz ZERUJ, aby potwierdzić:');
  if (word === null) return;
  if (word.trim().toUpperCase() !== 'ZERUJ') { setMessage(msg, 'Nie wyzerowano: potwierdzenie musi brzmieć ZERUJ.', 'error'); return; }
  await guard(async () => {
    const r = await api('POST', '/api/admin/booths/reset-stats');
    await loadBooths();
    setMessage(msg, 'Wyzerowano liczniki ' + r.booths + ' stanowisk.', 'ok');
  });
});

$('#hours-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await guard(async () => {
    const r = await api('PUT', '/api/admin/booth-hours', { hours: $('#booth-hours').value });
    $('#booth-hours').value = r.hours;
    setMessage(msg, 'Godziny stanowisk zapisane.', 'ok');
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

// ---------- konta wolontariuszy ----------
async function loadVolunteers() {
  await guard(async () => {
    const list = await api('GET', '/api/admin/volunteers');
    const body = $('#vol-body');
    body.textContent = '';
    $('#vol-empty').hidden = list.length > 0;
    for (const v of list) {
      const roleSel = h('select', { 'data-role-login': v.login, 'aria-label': 'Ranga konta ' + v.login },
        h('option', { value: 'volunteer' }, 'Wolontariusz'), h('option', { value: 'coordinator' }, 'Koordynator'),
        h('option', { value: 'admin' }, 'Administrator'));
      roleSel.value = v.role;
      const locked = adminRole !== 'admin' && v.role !== 'volunteer'; // koordynator zarządza tylko wolontariuszami
      roleSel.disabled = adminRole !== 'admin';
      const byMail = v.login.includes('@');
      body.append(h('tr', {},
        h('td', { class: 'mono' }, v.login), h('td', {}, roleSel),
        h('td', {}, v.must_change ? 'hasło startowe' : 'hasło własne', h('small', { class: 'booth-note' },
          v.last_login ? 'logowanie ' + formatDateTime(v.last_login) : 'nigdy się nie logował(a)')),
        h('td', { class: 'actions' },
          byMail && v.role === 'volunteer'
            ? h('button', { class: 'btn btn-small', type: 'button', 'data-vol': 'default', 'data-login': v.login }, icon('ti-key'), 'Przywróć hasło startowe')
            : h('button', { class: 'btn btn-small', type: 'button', 'data-vol': 'reset', 'data-login': v.login, disabled: locked }, icon('ti-key'), 'Nowe hasło'),
          h('button', { class: 'btn btn-small', type: 'button', 'data-vol': 'delete', 'data-login': v.login, disabled: locked }, icon('ti-trash'), 'Usuń'))));
    }
  });
}

async function showCredentials(login, password) {
  const cfg = await getConfig();
  const base = ((cfg && cfg.public_url) || location.origin).replace(/\/+$/, '');
  $('#vol-message').value = "Cześć! Masz konto wolontariusza w akcji Helpers' Generation na PWr.\n"
    + 'Panel: ' + base + '/login?login=' + encodeURIComponent(login) + '\n'
    + 'Login: ' + login + '\n'
    + 'Hasło: ' + password + '\n'
    + 'Po zalogowaniu wybierz swoje stoisko.';
  $('#vol-copy-status').textContent = '';
  $('#vol-out').hidden = false;
  $('#vol-message').scrollIntoView({ block: 'nearest' });
}

$('#vol-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await guard(async () => {
    const body = { login: $('#vol-login').value.trim().toLowerCase() };
    if ($('#vol-password').value) body.password = $('#vol-password').value;
    body.role = $('#vol-role').value;
    const r = await api('POST', '/api/admin/volunteers', body);
    ev.target.reset();
    await showCredentials(r.login, r.password);
    setMessage(msg, 'Konto utworzone.', 'ok');
    await loadVolunteers();
  });
});

$('#vol-body').addEventListener('change', async (ev) => {
  const sel = ev.target.closest && ev.target.closest('select[data-role-login]');
  if (!sel) return;
  const login = sel.dataset.roleLogin;
  await guard(async () => {
    try {
      await api('PATCH', '/api/admin/volunteers/' + encodeURIComponent(login), { role: sel.value });
      setMessage(msg, 'Ranga konta „' + login + '” zmieniona.', 'ok');
    } finally {
      await loadVolunteers();
    }
  });
});

$('#vol-body').addEventListener('click', async (ev) => {
  const btn = ev.target.closest('button[data-vol]');
  if (!btn) return;
  const login = btn.dataset.login;
  await guard(async () => {
    if (btn.dataset.vol === 'reset') {
      if (!confirm('Ustawić nowe hasło dla „' + login + '”? Wolontariusz zostanie wylogowany.')) return;
      const r = await api('POST', '/api/admin/volunteers/' + encodeURIComponent(login) + '/reset-password', {});
      await showCredentials(r.login, r.password);
      setMessage(msg, 'Nowe hasło ustawione.', 'ok');
    } else if (btn.dataset.vol === 'default') {
      if (!confirm('Przywrócić hasło startowe dla „' + login + '”? Konto zostanie wylogowane i przy logowaniu ustawi nowe hasło.')) return;
      await api('POST', '/api/admin/volunteers/' + encodeURIComponent(login) + '/default-password');
      setMessage(msg, 'Przywrócono hasło startowe.', 'ok');
    } else {
      if (!confirm('Usunąć konto „' + login + '”? Wolontariusz zostanie wylogowany.')) return;
      await api('DELETE', '/api/admin/volunteers/' + encodeURIComponent(login));
      $('#vol-out').hidden = true;
      setMessage(msg, 'Konto usunięte.', 'ok');
    }
    await loadVolunteers();
  });
});

let votesLimit = 50;
let votesList = [];
const VOTE_KINDS = { nowy: 'Nowy dawca', zarejestrowany: 'Zarejestrowany', faktyczny: 'Faktyczny' };

for (const [value, text] of Object.entries(VOTE_KINDS)) $('#vote-add-category').append(h('option', { value }, text));

$('#vote-add-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const f = ev.target.elements;
  const btn = ev.target.querySelector('button');
  btn.disabled = true;
  await guard(async () => {
    await api('POST', '/api/admin/votes', { booth_id: f.booth_id.value, category: f.category.value });
    await Promise.all([loadVotes(), loadBooths()]);
    setMessage(msg, 'Dodano zgłoszenie.', 'ok');
  });
  btn.disabled = false;
});

async function loadVotes() {
  await guard(async () => {
    const r = await api('GET', '/api/admin/votes?limit=' + votesLimit);
    const body = $('#votes-body');
    body.textContent = '';
    votesList = r.votes;
    $('#votes-count').textContent = 'Zgłoszeń: ' + r.total + (r.votes.length < r.total ? ' (widać ' + r.votes.length + ' najnowszych)' : '');
    $('#votes-more').hidden = r.votes.length >= r.total || votesLimit >= 5000;
    for (const v of r.votes) {
      const label = formatDateTime(v.created_at) + ', ' + v.faculty + ', ' + (VOTE_KINDS[v.category] || v.category);
      body.append(h('tr', {},
        h('td', {}, formatDateTime(v.created_at)), h('td', {}, v.faculty), h('td', {}, VOTE_KINDS[v.category] || v.category),
        h('td', {}, v.status_label || '-'), h('td', {}, v.booth_name || '-'),
        h('td', { class: 'actions' },
          h('button', { class: 'btn btn-small', type: 'button', 'data-vote-edit': v.id, title: 'Zmień wydział, rodzaj i status' }, icon('ti-pencil'), 'Edytuj'),
          h('button', { class: 'btn btn-small btn-danger', type: 'button', 'data-vote': v.id, 'data-label': label }, icon('ti-trash'), 'Usuń'))));
    }
  });
}

/** Formularz poprawki zgłoszenia pod wierszem: wydział, rodzaj i status (listy jak na potwierdzeniu zgłoszenia). */
async function toggleVoteEdit(btn) {
  const box = toggleRowBox(btn, 'vote-edit', 6);
  if (!box) return;
  const v = votesList.find((x) => String(x.id) === btn.dataset.voteEdit);
  if (!v) return;
  await guard(async () => {
    const dict = await api('GET', '/api/dictionary/faculties');
    // Nieznana wartość (np. stary kod statusu) zostaje jako osobna opcja, żeby zapis po cichu nie zmienił jej na inną.
    const select = (name, items, current) => {
      const sel = h('select', { name, required: true });
      for (const [value, text] of items) sel.append(h('option', { value }, text));
      if (!items.some(([value]) => value === current)) sel.prepend(h('option', { value: current }, current));
      sel.value = current;
      return sel;
    };
    const faculty = select('faculty', dict.faculties.map((f) => [f.code, facultyLabel(f)]), v.faculty);
    const category = select('category', Object.entries(VOTE_KINDS), v.category);
    const studyYear = select('study_year', (dict.study_years || []).map((y) => [y.code, y.label]), v.study_year);
    const form = h('form', { class: 'vote-edit', 'data-id': v.id },
      h('div', { class: 'field-row' },
        h('label', {}, 'Wydział', faculty), h('label', {}, 'Rodzaj', category)),
      h('label', {}, 'Status', studyYear),
      h('div', { class: 'copy-row' },
        h('button', { class: 'btn btn-primary', type: 'submit' }, icon('ti-device-floppy'), 'Zapisz'),
        h('button', { class: 'btn', type: 'button', 'data-vote-edit': 'cancel' }, 'Anuluj')));
    box.append(form);
    faculty.focus();
  });
}

$('#votes-body').addEventListener('submit', async (ev) => {
  const form = ev.target.closest('form.vote-edit');
  if (!form) return;
  ev.preventDefault();
  const f = form.elements;
  await guard(async () => {
    await api('PATCH', '/api/admin/votes/' + encodeURIComponent(form.dataset.id),
      { faculty: f.faculty.value, category: f.category.value, study_year: f.study_year.value });
    await loadVotes();
    setMessage(msg, 'Zapisano zmiany zgłoszenia.', 'ok');
  });
});

$('#votes-body').addEventListener('click', (ev) => {
  const edit = ev.target.closest('button[data-vote-edit]');
  if (!edit) return;
  if (edit.dataset.voteEdit === 'cancel') edit.closest('tr').remove();
  else toggleVoteEdit(edit);
});

$('#votes-refresh').addEventListener('click', loadVotes);
$('#votes-more').addEventListener('click', () => { votesLimit = Math.min(votesLimit * 4, 5000); loadVotes(); });
$('#votes-body').addEventListener('click', async (ev) => {
  const btn = ev.target.closest('button[data-vote]');
  if (!btn || !confirm('Usunąć zgłoszenie: ' + btn.dataset.label + '? Tej operacji nie można cofnąć.')) return;
  btn.disabled = true;
  await guard(async () => {
    await api('DELETE', '/api/admin/votes/' + btn.dataset.vote);
    setMessage(msg, 'Zgłoszenie usunięte.', 'ok');
  });
  await Promise.all([loadVotes(), loadBooths()]);
});

async function loadDefaultPassword() {
  await guard(async () => {
    const r = await api('GET', '/api/admin/default-password');
    $('#default-password-state').textContent = r.set
      ? 'Hasło startowe jest ustawione (nie można go odczytać, można tylko zmienić). Zmiana dotyczy kont, które nie mają jeszcze własnego.'
      : 'Hasło startowe nie jest ustawione. Bez niego nie dodasz listy e-maili.';
  });
}

$('#default-password-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await guard(async () => {
    const r = await api('PUT', '/api/admin/default-password', { password: $('#default-password').value });
    ev.target.reset();
    await loadDefaultPassword();
    setMessage(msg, 'Hasło startowe zapisane (zaktualizowane konta: ' + r.updated_accounts + ').', 'ok');
  });
});

/** Najpierw podglad (co dojdzie, co zniknie), zapis dopiero po potwierdzeniu. */
$('#emails-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  const btn = $('#emails-form button[type=submit]');
  btn.disabled = true;
  await guard(async () => {
    const text = $('#emails-text').value;
    const out = $('#emails-result');
    out.textContent = '';
    const p = await api('PUT', '/api/admin/volunteer-emails', { text, apply: false });
    const bad = p.invalid.length ? 'Pominięte, niepoprawne: ' + p.invalid.join(', ') : '';
    const list = (a) => a.slice(0, 15).join('\n') + (a.length > 15 ? '\n… i ' + (a.length - 15) + ' więcej' : '');
    if (!p.add.length && !p.remove.length) { out.textContent = 'Bez zmian. ' + bad; return; }
    const question = 'Nowe konta: ' + p.add.length + '\nBez zmian: ' + p.keep + '\nDo usunięcia: ' + p.remove.length
      + (p.remove.length ? '\n' + list(p.remove) : '') + (bad ? '\n\n' + bad : '') + '\n\nZapisać?';
    if (!confirm(question)) return;
    const r = await api('PUT', '/api/admin/volunteer-emails', { text, apply: true });
    out.textContent = 'Zapisano: dodane ' + r.add.length + ', usunięte ' + r.remove.length + '. ' + bad;
    await loadVolunteers();
  });
  btn.disabled = false;
});

$('#vol-copy').addEventListener('click', async () => {
  const ta = $('#vol-message');
  const status = $('#vol-copy-status');
  try {
    await navigator.clipboard.writeText(ta.value);
    status.textContent = 'Skopiowano.';
  } catch (e) {
    ta.focus();
    ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
    status.textContent = ok ? 'Skopiowano.' : 'Zaznaczono tekst, skopiuj go ręcznie (Ctrl+C).';
  }
});

// ---------- słownik ----------
async function loadDictionary() {
  await guard(async () => {
    const d = await api('GET', '/api/admin/dictionary');
    $('#dictionary').value = JSON.stringify(d, null, 2);
    const sel = $('#pv-donor-faculty');
    sel.textContent = '';
    faculties = d.faculties || [];
    for (const f of faculties) sel.append(h('option', { value: f.code }, facultyLabel(f)));
    await loadStudents();
  });
}

$('#dict-save').addEventListener('click', async () => {
  const out = $('#dict-msg');
  let parsed;
  try { parsed = JSON.parse($('#dictionary').value); } catch (e) {
    setMessage(out, 'Niepoprawny JSON: ' + e.message, 'error');
    return;
  }
  await guard(async () => {
    await api('PUT', '/api/admin/dictionary', parsed);
    setMessage(out, 'Zapisano słownik.', 'ok');
  }, out);
});

// ---------- grafika social ----------
async function loadDays() {
  await guard(async () => {
    const days = await api('GET', '/api/admin/days');
    const sel = $('#social-date');
    sel.textContent = '';
    sel.append(h('option', { value: 'all' }, 'Cała akcja'));
    for (const d of days) {
      const v = typeof d === 'string' ? d : d.date;
      sel.append(h('option', { value: v }, v));
    }
  });
}

/** Komunikat błędu grafiki tuż przed polem wyniku (tworzony przy pierwszym użyciu). */
function graphicMsg(out) {
  let el = out.previousElementSibling;
  if (!el || !el.classList.contains('graphic-msg')) {
    el = h('p', { class: 'msg graphic-msg', role: 'alert', hidden: true });
    out.before(el);
  }
  return el;
}

/** Przycisk „pokaż grafikę”: wspólna obsługa postępu i błędów (makeGraphic). */
function graphicButton(btnSel, outSel, fn) {
  $(btnSel).addEventListener('click', (ev) => {
    const out = $(outSel);
    return makeGraphic(ev.currentTarget, out, graphicMsg(out), () => fn(out));
  });
}

graphicButton('#social-btn', '#social-output', async (out) => {
  const summary = await api('GET', '/api/admin/summary?date=' + encodeURIComponent($('#social-date').value));
  const fmt = $('#social-format').value;
  const canvas = await renderSocial(summary, fmt);
  const tag = summary.scope === 'day' ? summary.date : 'cala-akcja';
  await showDownload(canvas, out, 'podsumowanie-' + tag + '-' + fmt.replace(':', 'x') + '.png');
});


// ---------- liczby studentow (Wskaznik Zaangazowania) ----------
async function loadStudents() {
  const d = await api('GET', '/api/admin/students');
  const counts = d.counts || {};
  $('#students-source').value = d.source || '';
  const body = $('#students-body');
  body.textContent = '';
  for (const f of faculties) {
    if (f.code === 'INNE') continue;
    const input = h('input', { type: 'number', min: '1', max: '100000', step: '1', 'data-code': f.code, 'aria-label': 'Liczba studentów: ' + facultyLabel(f) });
    if (counts[f.code] !== null && counts[f.code] !== undefined) input.value = counts[f.code];
    body.append(h('tr', {}, h('td', {}, facultyLabel(f)), h('td', {}, input)));
  }
}

$('#students-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await guard(async () => {
    const counts = {};
    for (const input of document.querySelectorAll('#students-body input[data-code]')) {
      counts[input.dataset.code] = input.value.trim() === '' ? null : Number(input.value);
    }
    await api('PUT', '/api/admin/students', { source: $('#students-source').value.trim(), counts });
    setMessage(msg, 'Liczby studentów zapisane.', 'ok');
    await loadStudents();
  });
});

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

function genotypeCell(g) {
  const el = h('div', { class: 'genotype genotype-mini', 'aria-label': 'Genotyp' });
  renderGenotype(el, g);
  return el;
}

async function loadWins() {
  await guard(async () => {
    const r = await api('GET', '/api/admin/wins');
    allWins = r.wins || [];
    $('#wins-count').textContent = 'Prawdziwych trafień 10/10: ' + r.count;
    renderWins();
  });
}
$('#wins-filter').addEventListener('input', renderWins);
$('#wins-refresh').addEventListener('click', loadWins);

// ---------- partnerzy ----------
let partnerIds = [];

async function loadPartners() {
  await guard(async () => {
    const list = await api('GET', '/api/partners');
    const ul = $('#partners-list');
    ul.textContent = '';
    $('#partners-empty').hidden = list.length > 0;
    partnerIds = list.map((p) => p.id);
    list.forEach((p, i) => {
      ul.append(h('li', { class: 'partner-item' },
        h('img', { src: p.url, alt: p.name }), h('div', {}, (i + 1) + '. ' + p.name),
        h('div', { class: 'partner-actions' },
          h('button', { class: 'btn btn-small', type: 'button', 'data-move': 'up', 'data-partner': p.id, disabled: i === 0, 'aria-label': 'Przesuń wcześniej: ' + p.name }, icon('ti-arrow-up')),
          h('button', { class: 'btn btn-small', type: 'button', 'data-move': 'down', 'data-partner': p.id, disabled: i === list.length - 1, 'aria-label': 'Przesuń później: ' + p.name }, icon('ti-arrow-down')),
          h('button', { class: 'btn btn-small', type: 'button', 'data-partner': p.id }, icon('ti-trash'), 'Usuń'))));
    });
  });
}

function readBase64(file) {
  return new Promise((resolve, reject) => {
    const fr = new FileReader();
    fr.onload = () => resolve(String(fr.result).split(',')[1] || '');
    fr.onerror = () => reject(new Error('Nie udało się odczytać pliku.'));
    fr.readAsDataURL(file);
  });
}

$('#partner-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await guard(async () => {
    const file = $('#partner-file').files[0];
    if (!file) throw new Error('Wybierz plik z logo.');
    if (file.size > 1.5 * 1024 * 1024) throw new Error('Plik jest za duży (maksymalnie 1,5 MB).');
    const data = await readBase64(file);
    await api('POST', '/api/admin/partners', { name: $('#partner-name').value.trim(), filename: file.name, data_base64: data });
    ev.target.reset();
    setMessage(msg, 'Partner dodany.', 'ok');
    await loadPartners();
  });
});

$('#partners-list').addEventListener('click', async (ev) => {
  const btn = ev.target.closest && ev.target.closest('button[data-partner]');
  if (!btn) return;
  if (btn.dataset.move) {
    const i = partnerIds.indexOf(Number(btn.dataset.partner));
    const j = btn.dataset.move === 'up' ? i - 1 : i + 1;
    if (i < 0 || j < 0 || j >= partnerIds.length) return;
    const ids = partnerIds.slice();
    [ids[i], ids[j]] = [ids[j], ids[i]];
    await guard(async () => {
      await api('PUT', '/api/admin/partners/order', { ids });
      await loadPartners();
    });
    return;
  }
  if (!confirm('Usunąć tego partnera z grafik?')) return;
  await guard(async () => {
    await api('DELETE', '/api/admin/partners/' + encodeURIComponent(btn.dataset.partner));
    await loadPartners();
  });
});

// ---------- ustawienia ----------
/** ISO "RRRR-MM-DDTGG:MM" (czas Warsaw) -> "11.12.2026, 16:30" do podpowiedzi. */
function deadlineText(v) {
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}:\d{2})/.exec(v || '');
  return m ? m[3] + '.' + m[2] + '.' + m[1] + ', ' + m[4] : '';
}

function fillDeadline(inputSel, hintSel, d) {
  $(inputSel).value = d && d.custom ? d.value : '';
  $(hintSel).textContent = d
    ? (d.custom ? 'Ustawiony w panelu: ' + deadlineText(d.value) + '. ' : 'Obowiązuje domyślny termin. ') + 'Domyślnie: ' + deadlineText(d.default) + '. Wyczyść pole i zapisz, aby wrócić do domyślnego.'
    : '';
  $(inputSel).placeholder = d ? d.default : '';
}

async function loadSettings() {
  await guard(async () => {
    const st = await api('GET', '/api/admin/settings');
    $('#set-facebook').value = st.facebook_url || '';
    fillDeadline('#set-cup-deadline', '#set-cup-deadline-hint', st.cup_deadline);
    fillDeadline('#set-contest-deadline', '#set-contest-deadline-hint', st.contest_deadline);
  });
}

$('#settings-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await guard(async () => {
    const url = $('#set-facebook').value.trim();
    if (url && !url.startsWith('https://')) throw new Error('Adres Facebooka musi zaczynać się od https://.');
    const st = await api('PUT', '/api/admin/settings', {
      facebook_url: url,
      cup_deadline: $('#set-cup-deadline').value || '',
      contest_deadline: $('#set-contest-deadline').value || '',
    });
    $('#set-facebook').value = st.facebook_url || '';
    fillDeadline('#set-cup-deadline', '#set-cup-deadline-hint', st.cup_deadline);
    fillDeadline('#set-contest-deadline', '#set-contest-deadline-hint', st.contest_deadline);
    setMessage(msg, 'Ustawienia zapisane.', 'ok');
  });
});

// ---------- podglad grafik (tylko lokalnie, bez zapisu na serwerze) ----------
graphicButton('#pv-player-btn', '#pv-player-out', async (out) => {
  const canvas = await renderPlayerCert({ nick: $('#pv-player-nick').value, genotype: '0123012301', wonAt: new Date().toISOString(),
    token: 'HG-TEST-0001', boothName: 'Stoisko testowe' });
  await showDownload(canvas, out, 'podglad-certyfikat-gracza.png');
});

graphicButton('#pv-donor-btn', '#pv-donor-out', async (out) => {
  const sel = $('#pv-donor-faculty');
  const fac = faculties.find((f) => f.code === sel.value);
  const facultyName = fac && fac.code !== 'INNE' ? fac.name : '';
  const canvas = await renderDonorCert({ name: $('#pv-donor-name').value, facultyName, category: $('#pv-donor-kind').value });
  await showDownload(canvas, out, 'podglad-certyfikat-dawcy.png');
});

graphicButton('#pv-result-btn', '#pv-result-out', async (out) => {
  const best = Math.max(0, Math.min(10, Number($('#pv-result-best').value) || 0));
  const canvas = await renderResultCert({ nick: $('#pv-result-nick').value, best, boothName: 'Stoisko testowe', date: new Date().toISOString() });
  await showDownload(canvas, out, 'podglad-wynik-symulatora.png');
});

// ---------- testy ----------
const T = '/api/admin/test/';

function fillBoothSelects() {
  for (const [id, withEmpty] of [['#t-booth', false], ['#t-fake-booth', true]]) {
    const sel = $(id);
    const cur = sel.value;
    sel.textContent = '';
    if (withEmpty) sel.append(h('option', { value: '' }, 'losowe'));
    for (const b of booths) {
      if (b.is_lecture && withEmpty) continue; // sztuczne zgłoszenia: na Zajęciach nie ma wolontariusza
      sel.append(h('option', { value: b.id }, b.name + ' (' + b.id + ')'));
    }
    if ([...sel.options].some((o) => o.value === cur)) sel.value = cur;
  }
  updateTestLinks();
}

function updateTestLinks() {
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
function testResult(el, text, kind) {
  el.hidden = !text;
  el.textContent = text || '';
  el.className = 'inline-result msg msg-' + kind;
}

async function runTest(el, fn) {
  try { await fn(); } catch (e) {
    if (e.status === 401) { location.reload(); return; }
    testResult(el, e.detail || e.message, 'error');
  }
}

async function refreshTestStatus() {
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
  await loadBooths();
}));

$('#t-fake').addEventListener('click', () => runTest($('#t-fake-result'), async () => {
  const body = { count: Number($('#t-fake-count').value) };
  if ($('#t-fake-booth').value) body.booth_id = $('#t-fake-booth').value;
  if ($('#t-fake-date').value) body.date = $('#t-fake-date').value;
  const r = await api('POST', T + 'fake-registrations', body);
  testResult($('#t-fake-result'), 'Dodano testowych zgłoszeń: ' + r.created + '.', 'ok');
  await loadBooths();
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
  await Promise.all([loadBooths(), loadDays(), refreshTestStatus()]);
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

// ---------- regulaminy i dokumenty ----------
const legalForm = $('#legal-form');
const legalMsg = $('#legal-msg');
let legalEditing = null; // slug edytowanego dokumentu; null = nowy

async function loadLegal() {
  await guard(async () => {
    const docs = await api('GET', '/api/admin/legal');
    const body = $('#legal-body');
    body.textContent = '';
    for (const d of docs) {
      body.append(h('tr', {},
        h('td', {}, d.title), h('td', { class: 'mono' }, d.slug), h('td', {}, 'v' + d.version),
        h('td', {}, formatWarsaw(d.updated_at)), h('td', {}, d.published ? 'tak' : 'nie'),
        h('td', { class: 'actions' },
          h('button', { class: 'btn btn-small', type: 'button', 'data-legal': 'edit', 'data-slug': d.slug }, icon('ti-pencil'), 'Edytuj'),
          h('a', { class: 'btn btn-small', href: '/dokumenty/' + encodeURIComponent(d.slug), target: '_blank', rel: 'noopener' }, icon('ti-external-link'), 'Otwórz'),
          d.protected ? '' : h('button', { class: 'btn btn-small', type: 'button', 'data-legal': 'delete', 'data-slug': d.slug }, icon('ti-trash'), 'Usuń'))));
    }
  });
}

function openLegalEditor(doc) {
  legalEditing = doc ? doc.slug : null;
  legalForm.hidden = false;
  $('#legal-form-title').textContent = doc ? 'Edycja: ' + doc.title + ' (wersja ' + doc.version + ')' : 'Nowy dokument';
  $('#legal-slug-wrap').hidden = !!doc;
  $('#legal-slug').required = !doc;
  $('#legal-slug').value = doc ? doc.slug : '';
  $('#legal-title').value = doc ? doc.title : '';
  $('#legal-body-md').value = doc ? doc.body_md : '';
  $('#legal-sort').value = doc ? doc.sort : 0;
  $('#legal-sort').disabled = !doc;
  $('#legal-published').value = !doc || doc.published ? '1' : '0';
  $('#legal-published').disabled = !doc || !!doc.base;
  $('#legal-preview').hidden = true;
  setMessage(legalMsg, '');
  const versions = doc ? doc.versions || [] : [];
  $('#legal-versions-wrap').hidden = versions.length === 0;
  const ul = $('#legal-versions');
  ul.textContent = '';
  for (const v of versions) {
    ul.append(h('li', {}, 'Wersja ' + v.version + ': ' + v.title + ' (zastąpiona ' + formatWarsaw(v.saved_at) + (v.saved_by ? ', ' + v.saved_by : '') + ') ',
      h('button', { class: 'btn btn-small', type: 'button', 'data-version': v.version }, icon('ti-download'), 'Wczytaj do edytora')));
  }
  legalForm.scrollIntoView({ block: 'nearest' });
}

$('#legal-new').addEventListener('click', () => openLegalEditor(null));
$('#legal-cancel').addEventListener('click', () => { legalForm.hidden = true; legalEditing = null; });

$('#legal-body').addEventListener('click', async (ev) => {
  const btn = ev.target.closest && ev.target.closest('button[data-legal]');
  if (!btn) return;
  const slug = btn.dataset.slug;
  await guard(async () => {
    if (btn.dataset.legal === 'edit') {
      openLegalEditor(await api('GET', '/api/admin/legal/' + encodeURIComponent(slug)));
    } else {
      if (!confirm('Usunąć dokument „' + slug + '” razem z historią wersji? Tej operacji nie można cofnąć.')) return;
      await api('DELETE', '/api/admin/legal/' + encodeURIComponent(slug));
      if (legalEditing === slug) legalForm.hidden = true;
      setMessage(msg, 'Dokument usunięty.', 'ok');
      await loadLegal();
    }
  });
});

$('#legal-versions').addEventListener('click', async (ev) => {
  const btn = ev.target.closest && ev.target.closest('button[data-version]');
  if (!btn || !legalEditing) return;
  await guard(async () => {
    const v = await api('GET', '/api/admin/legal/' + encodeURIComponent(legalEditing) + '/versions/' + encodeURIComponent(btn.dataset.version));
    $('#legal-title').value = v.title;
    $('#legal-body-md').value = v.body_md;
    setMessage(legalMsg, 'Wczytano wersję ' + v.version + ' do edytora. Zapisz, żeby ją przywrócić jako nową wersję.', 'info');
  }, legalMsg);
});

$('#legal-preview-btn').addEventListener('click', async () => {
  await guard(async () => {
    const r = await api('POST', '/api/admin/legal/preview', { body_md: $('#legal-body-md').value });
    const box = $('#legal-preview');
    box.innerHTML = r.html; // HTML z serwera: Markdown bez surowego HTML
    box.hidden = false;
  }, legalMsg);
});

legalForm.addEventListener('submit', async (ev) => {
  ev.preventDefault();
  await guard(async () => {
    const title = $('#legal-title').value;
    const body_md = $('#legal-body-md').value;
    let done;
    if (legalEditing === null) {
      const r = await api('POST', '/api/admin/legal', { slug: $('#legal-slug').value.trim(), title, body_md });
      legalEditing = r.slug;
      done = 'Dokument utworzony.';
    } else {
      const r = await api('PUT', '/api/admin/legal/' + encodeURIComponent(legalEditing), {
        title, body_md, sort: Number($('#legal-sort').value) || 0, published: $('#legal-published').value === '1' });
      done = 'Zapisano. Wersja ' + r.version + ', ostatnia zmiana ' + formatWarsaw(r.updated_at) + '.';
    }
    await loadLegal();
    openLegalEditor(await api('GET', '/api/admin/legal/' + encodeURIComponent(legalEditing)));
    setMessage(legalMsg, done, 'ok');
  }, legalMsg);
});
