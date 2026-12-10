// Zakładka „Panel” w menu: widoczna tylko dla zalogowanego personelu (sprawdzane po stronie klienta,
// żeby HTML strony był taki sam dla wszystkich i mógł być cache'owany).
const link = document.getElementById('nav-panel');
if (link) {
  fetch('/api/auth/me', { credentials: 'same-origin' })
    .then((r) => { if (r.ok) link.hidden = false; })
    .catch(() => {});
}
