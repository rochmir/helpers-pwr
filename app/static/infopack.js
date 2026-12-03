// Infopack dla wolontariuszy (podglad i edytor administratora). Moduly ES; brak zaleznosci zewnetrznych.
import { api, $, setMessage, storageGet, storageSet, formatWarsaw } from './common.js';

const SEEN_KEY = 'hp_infopack_seen';
const MAX_IMAGE_BYTES = 3_000_000;

let viewerWired = false;
let adminWired = false;
let adminLoaded = false;
let currentUpdatedAt = null;

async function guard(fn) {
  const msgEl = $('#infopack-msg');
  setMessage(msgEl, '');
  try {
    return await fn();
  } catch (e) {
    if (e.status === 401) { location.reload(); return undefined; }
    setMessage(msgEl, e.detail || e.message, 'error');
    return undefined;
  }
}

function setExternalLinks(root) {
  for (const a of root.querySelectorAll('a')) {
    a.target = '_blank';
    a.rel = 'noopener';
  }
}

function readBase64(file) {
  return new Promise((resolve, reject) => {
    const fr = new FileReader();
    fr.onload = () => resolve(String(fr.result).split(',')[1] || '');
    fr.onerror = () => reject(new Error('Nie udało się odczytać pliku.'));
    fr.readAsDataURL(file);
  });
}

function insertAtCursor(el, text) {
  const start = typeof el.selectionStart === 'number' ? el.selectionStart : el.value.length;
  const end = typeof el.selectionEnd === 'number' ? el.selectionEnd : el.value.length;
  el.value = el.value.slice(0, start) + text + el.value.slice(end);
  const pos = start + text.length;
  el.focus();
  if (typeof el.setSelectionRange === 'function') el.setSelectionRange(pos, pos);
}

async function loadViewer() {
  const details = $('#infopack');
  const body = $('#infopack-body');
  const badge = $('#infopack-new');
  if (!details || !body) return;
  const data = await api('GET', '/api/infopack');
  const html = (data && data.html) ? data.html : '';
  if (!html.trim()) {
    details.hidden = true;
    details.open = false;
    body.textContent = '';
    if (badge) badge.hidden = true;
    currentUpdatedAt = null;
    return;
  }
  currentUpdatedAt = data.updated_at || null;
  body.innerHTML = html; // HTML z serwera: Markdown bez surowego HTML
  setExternalLinks(body);
  details.open = false;
  details.hidden = false;
  if (badge) {
    badge.hidden = !currentUpdatedAt || storageGet(SEEN_KEY) === currentUpdatedAt;
  }
}

function wireViewer() {
  if (viewerWired) return;
  const details = $('#infopack');
  if (!details) return;
  viewerWired = true;
  details.addEventListener('toggle', () => {
    if (details.open && currentUpdatedAt) {
      storageSet(SEEN_KEY, currentUpdatedAt);
      const badge = $('#infopack-new');
      if (badge) badge.hidden = true;
    }
  });
}

async function loadAdmin() {
  const data = await api('GET', '/api/admin/infopack');
  const md = $('#infopack-md');
  if (md) md.value = (data && data.body_md) || '';
  adminLoaded = true;
}

function wireAdmin() {
  if (adminWired) return;
  const mdEl = $('#infopack-md');
  const saveBtn = $('#infopack-save');
  const previewBtn = $('#infopack-preview-btn');
  const imageInput = $('#infopack-image');
  if (!mdEl || !saveBtn || !previewBtn || !imageInput) return;
  adminWired = true;

  saveBtn.addEventListener('click', async (ev) => {
    ev.preventDefault();
    await guard(async () => {
      const r = await api('PUT', '/api/admin/infopack', { body_md: mdEl.value });
      await loadViewer();
      const stamp = r && r.updated_at ? ' (' + formatWarsaw(r.updated_at) + ')' : '';
      setMessage($('#infopack-msg'), 'Infopack zapisany' + stamp + '.', 'ok');
    });
  });

  previewBtn.addEventListener('click', async (ev) => {
    ev.preventDefault();
    await guard(async () => {
      const r = await api('POST', '/api/admin/infopack/preview', { body_md: mdEl.value });
      const box = $('#infopack-preview');
      if (box) {
        box.innerHTML = (r && r.html) || ''; // HTML z serwera: Markdown bez surowego HTML
        setExternalLinks(box);
        box.hidden = false;
      }
    });
  });

  imageInput.addEventListener('change', async () => {
    const file = imageInput.files && imageInput.files[0];
    if (!file) return;
    await guard(async () => {
      try {
        if (file.size > MAX_IMAGE_BYTES) throw new Error('Plik jest za duży (maksymalnie 3 MB).');
        const data = await readBase64(file);
        const r = await api('POST', '/api/admin/infopack/images', { filename: file.name, data_base64: data });
        insertAtCursor(mdEl, r.markdown);
        setMessage($('#infopack-msg'), 'Wstawiono obrazek do treści. Kliknij „Zapisz”, aby zapisać zmiany.', 'info');
      } finally {
        imageInput.value = '';
      }
    });
  });
}

/** Inicjalizuje podglad (i edytor dla admina). Bezpieczne przy wielokrotnym wywolaniu. */
export async function initInfopack(role) {
  wireViewer();
  if (role === 'admin') wireAdmin();
  await guard(loadViewer);
  if (role === 'admin' && !adminLoaded) {
    const save = $('#infopack-save');
    save.disabled = true; // dopóki treść się nie wczyta, zapis skasowałby ją pustym polem
    await guard(async () => { await loadAdmin(); save.disabled = false; });
  }
}
