import { api, $, h, formatDateRange, getConfig, fillGame } from './common.js';
import { countUp } from './akcja-common.js';

// E-mail przechodzi na /login przez sessionStorage, zeby nie trafial do adresu (i logow po drodze).
$('#vol-entry-form').addEventListener('submit', (ev) => {
  ev.preventDefault();
  try { sessionStorage.setItem('hp_login', $('#vol-entry-email').value.trim()); } catch (e) { /* tryb prywatny */ }
  location.assign('/login');
});

/** Os czasu: kroki pojawiaja sie kolejno przy wjezdzie w viewport (bez JS wszystko jest widoczne). */
function revealTimeline() {
  const list = $('#timeline');
  if (!list || !('IntersectionObserver' in window)) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const steps = [...list.children];
  list.classList.add('js-reveal');
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      // widoczny albo juz przewiniety powyzej ekranu
      if (!e.isIntersecting && e.boundingClientRect.top > 0) continue;
      const i = steps.indexOf(e.target);
      e.target.style.transitionDelay = (i * 0.15) + 's';
      e.target.classList.add('in');
      io.unobserve(e.target);
    }
  }, { threshold: 0, rootMargin: '0px 0px -10% 0px' });
  steps.forEach((s) => io.observe(s));
}

/** Odmiana: 1 zarejestrowany Dawca, 2-4 zarejestrowani Dawcy, reszta zarejestrowanych Dawcow. */
function dawcy(n) {
  if (n === 1) return 'zarejestrowany Dawca';
  const m10 = n % 10, m100 = n % 100;
  if (m10 >= 2 && m10 <= 4 && !(m100 >= 12 && m100 <= 14)) return 'zarejestrowani Dawcy';
  return 'zarejestrowanych Dawców';
}

async function liveTotal() {
  try {
    const s = await api('GET', '/api/stats/live');
    const total = Number(s.total);
    if (!Number.isFinite(total)) return;
    const num = $('#live-total'), label = $('#live-label');
    num.hidden = false;
    label.hidden = false;
    label.textContent = dawcy(total);
    countUp(num, 0, total, 1000, () => { label.textContent = dawcy(total); });
    $('#live-n').textContent = Number(s.total_nowy) || 0;
    $('#live-z').textContent = Number(s.total_zarejestrowany) || 0;
    $('#live-f').textContent = Number(s.total_faktyczny) || 0;
    $('#live-split').hidden = total <= 0;
  } catch (e) { /* zostaje sam link */ }
}

/** Lista stoisk z terminami (te same dane i formatowanie dat co w /graj). */
async function loadBooths() {
  const list = $('#booth-places'), empty = $('#booth-empty');
  try {
    const d = await api('GET', '/api/booths/public');
    const booths = d.booths || [];
    if (!booths.length) { empty.hidden = false; return; }
    for (const b of booths) {
      list.append(h('li', {},
        b.building ? h('strong', { class: 'place-building' }, b.building) : null,
        h('span', { class: 'place-name' }, b.name),
        h('span', { class: 'place-dates' }, [formatDateRange(b.date_from, b.date_to), b.hours ? 'godz. ' + b.hours : ''].filter(Boolean).join(', '))));
    }
    list.hidden = false;
    if (d.hours && booths.some((b) => !b.hours)) {
      $('#booth-hours').textContent = (booths.some((b) => b.hours) ? 'Pozostałe stanowiska: ' : 'Godziny: ') + d.hours;
      $('#booth-hours').hidden = false;
    }
  } catch (e) {
    empty.hidden = false;
  }
}

revealTimeline();
liveTotal();
loadBooths();
getConfig().then(fillGame).catch(() => { /* zostaje tekst z HTML */ });
