// Certyfikaty i grafiki rysowane na canvasie w stylu plakatow akcji „DKMS x Studenci”.
// Wszystkie grafiki (gracz 10/10, dawca, dawca faktyczny, wynik gry, social) korzystaja z jednej ramki drawFrame
// (blekitne tlo, kremowe karty z twardym cieniem: napis akcji, tresc z czerwona fala w rogu, logotypy) i jednego
// ukladu tresci: lista blokow (tytul, akcent, tekst...) ustawiana pionowo na srodku karty tresci.
// Prywatnosc: imiona/ksywki sa uzywane wylacznie w canvasie, nigdy nie trafiaja na serwer.

import { h, icon, facultyLabel, formatWarsaw, getConfig } from './common.js';

export const FONT_FAMILY = "'Inter', system-ui, sans-serif";
// odręczny krój nagłówków jak na plakatach akcji „DKMS x Studenci” (Caveat Brush, SIL OFL, z polskimi znakami)
const HAND_FAMILY = "'Caveat Brush', 'Inter', system-ui, sans-serif";

// paleta plakatów akcji: błękitne tło, kremowe karty z twardym cieniem, czerwone odręczne nagłówki
const C = {
  red: '#E2001A', black: '#1F1F1F', dark: '#2B2B2B', grey: '#4A4A4A', light: '#E4DED3',
  sky: '#9CC3E0', skyText: '#5B8DB8', card: '#FFF9F1', shadow: '#5B6B7A', xGrey: '#4A4A4A',
};
const FONT_DIR = '/static/fonts/';
const FONT_SUBSETS = {
  'latin-ext': 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF',
  latin: 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD',
};
const FONT_WEIGHTS = ['400', '600', '800'];

let fontsPromise = null;
/** Laduje Inter (400/600/800, latin + latin-ext) z /static/fonts/ przez FontFace; po cichu spada na system-ui. */
export function ensureFonts() {
  if (!fontsPromise) {
    fontsPromise = (async () => {
      const jobs = [];
      for (const [subset, unicodeRange] of Object.entries(FONT_SUBSETS)) {
        for (const weight of FONT_WEIGHTS) {
          jobs.push((async () => {
            const face = new FontFace('Inter', 'url(' + FONT_DIR + 'inter-' + subset + '-' + weight + '-normal.woff2)',
              { weight, style: 'normal', unicodeRange });
            await face.load();
            document.fonts.add(face);
          })());
        }
        jobs.push((async () => {
          const face = new FontFace('Caveat Brush', 'url(' + FONT_DIR + 'caveat-brush-' + subset + '-400-normal.woff2)',
            { weight: '400', style: 'normal', unicodeRange });
          await face.load();
          document.fonts.add(face);
        })());
      }
      // brak pliku albo wolna sieć = font systemowy; nie czekamy dłużej niż 3 s, żeby grafika zawsze powstała
      const timeout = new Promise((resolve) => setTimeout(resolve, 3000));
      await Promise.race([Promise.allSettled(jobs).then(() => (document.fonts ? document.fonts.ready : null)).catch(() => null), timeout]);
    })();
  }
  return fontsPromise;
}

// ---------- logotypy ----------

// ratio to tylko zapas: właściwe proporcje bierzemy z wymiarów wczytanego pliku (logo nie może być zniekształcone)
const LOGO_FILES = {
  pwr: { url: '/static/brand/logoPWr_PL_poziom_wDwa_kolor_v1.png', ratio: 882 / 313 },
  ss: { url: '/static/brand/samorzad-studencki.svg', ratio: 221.3 / 60.9 },
  splash: { url: '/static/brand/splash.svg', ratio: 600 / 800 }, // dekoracja: czerwona fala w rogu karty
};
const logoCache = {};

/** Ładuje obraz przez onload/onerror (decode() bywa zawodne dla SVG w WebKit); po timeoucie albo błędzie zwraca null. */
export function loadImage(url, timeoutMs = 4000) {
  return new Promise((resolve) => {
    const img = new Image();
    let done = false;
    const finish = (v) => { if (!done) { done = true; clearTimeout(timer); resolve(v); } };
    const timer = setTimeout(() => finish(null), timeoutMs);
    img.onload = () => finish(img);
    img.onerror = () => finish(null);
    img.src = url;
  });
}

function loadLogo(key) {
  if (!logoCache[key]) {
    logoCache[key] = (async () => {
      const img = await loadImage(LOGO_FILES[key].url);
      if (!img) return null; // brak logo = pomijamy
      const w = img.naturalWidth || img.width;
      const hh = img.naturalHeight || img.height;
      return { img, ratio: w && hh ? w / hh : LOGO_FILES[key].ratio };
    })();
  }
  return logoCache[key];
}

async function loadLogos() {
  const [pwr, ss, splash] = await Promise.all(['pwr', 'ss', 'splash'].map(loadLogo));
  return { pwr, ss, splash };
}

function drawLogo(ctx, logo, x, y, height, align = 'left') {
  if (!logo) return;
  const w = height * logo.ratio;
  try {
    ctx.drawImage(logo.img, align === 'right' ? x - w : x, y, w, height);
  } catch (e) { console.error('Nie udało się narysować logo', e); } // jedno logo nie może zepsuć całej grafiki
}

// ---------- pomocnicze ----------

function makeCanvas(w, h_) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h_;
  return c;
}

/** Dzieli tekst na linie miescace sie w maxWidth (lamie tez bardzo dlugie slowa). */
export function wrapLines(ctx, text, maxWidth) {
  const lines = [];
  for (const para of String(text).split('\n')) {
    let line = '';
    for (const word of para.split(/\s+/).filter(Boolean)) {
      let w = word;
      while (ctx.measureText(w).width > maxWidth && w.length > 1) {
        let cut = w.length - 1;
        while (cut > 1 && ctx.measureText(w.slice(0, cut)).width > maxWidth) cut--;
        if (line) { lines.push(line); line = ''; }
        lines.push(w.slice(0, cut));
        w = w.slice(cut);
      }
      const test = line ? line + ' ' + w : w;
      if (line && ctx.measureText(test).width > maxWidth) { lines.push(line); line = w; } else line = test;
    }
    lines.push(line);
  }
  return lines;
}

/** Zmniejsza font, az tekst zmiesci sie w jednej linii (min 28px). Zwraca uzyty rozmiar. */
function fitFont(ctx, text, maxWidth, startPx, weight = '800') {
  let px = startPx;
  do {
    ctx.font = weight + ' ' + px + 'px ' + FONT_FAMILY;
    px -= 4;
  } while (px > 28 && ctx.measureText(text).width > maxWidth);
  return px + 4;
}


// ---------- partnerzy ----------

/** Pobiera liste partnerow (/api/partners) i ich obrazy. Blad lub brak = pusta lista (pasek sie nie rysuje). */
async function loadPartners() {
  let list = [];
  try {
    const res = await fetch('/api/partners', { headers: { Accept: 'application/json' }, credentials: 'same-origin' });
    if (res.ok) list = await res.json();
  } catch (e) { list = []; }
  if (!Array.isArray(list)) return [];
  const loaded = await Promise.all(list.map(async (p) => {
    try {
      const img = await loadImage(p.url);
      if (!img) return null;
      const w = img.naturalWidth || img.width;
      const hh = img.naturalHeight || img.height;
      if (!w || !hh) return null;
      return { img, ratio: w / hh };
    } catch (e) { return null; }
  }));
  return loaded.filter(Boolean);
}

// ---------- ramka wspolna dla wszystkich grafik ----------
// Styl plakatów akcji „DKMS x Studenci”: błękitne tło, kremowe karty z zaokrąglonymi rogami i twardym cieniem
// w prawo-w dół, u góry karta z napisem DKMS x Studenci, na dole karta z logotypami, w środku karta z treścią.

const SHAPE_COLORS = ['#2c5a82', '#e2001a', '#30783e', '#ffb500']; // jak w grze (style.css: --shape-0..3)

/** Wypelniony ksztalt genotypu (0 trojkat, 1 kolo, 2 kwadrat, 3 gwiazdka) wpisany w kolo o promieniu r. */
function drawShape(ctx, idx, cx, cy, r) {
  ctx.fillStyle = SHAPE_COLORS[idx];
  ctx.beginPath();
  if (idx === 0) {
    ctx.moveTo(cx, cy - r);
    ctx.lineTo(cx + r * 0.95, cy + r * 0.8);
    ctx.lineTo(cx - r * 0.95, cy + r * 0.8);
    ctx.closePath();
  } else if (idx === 1) {
    ctx.arc(cx, cy, r * 0.92, 0, Math.PI * 2);
  } else if (idx === 2) {
    const s = r * 0.85;
    ctx.rect(cx - s, cy - s, s * 2, s * 2);
  } else {
    for (let i = 0; i < 10; i++) {
      const rad = i % 2 === 0 ? r : r * 0.45;
      const a = -Math.PI / 2 + (i * Math.PI) / 5;
      const px = cx + Math.cos(a) * rad;
      const py = cy + Math.sin(a) * rad;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.closePath();
  }
  ctx.fill();
}

const FRAME = { margin: 44, gap: 30, radius: 30, shadow: 11 };

/** Kremowa karta z twardym cieniem (bez rozmycia), jak na plakatach. */
function drawCard(ctx, x, y, w, hh) {
  ctx.fillStyle = C.shadow;
  ctx.beginPath();
  roundRectPath(ctx, x + FRAME.shadow, y + FRAME.shadow, w, hh, FRAME.radius);
  ctx.fill();
  ctx.fillStyle = C.card;
  ctx.beginPath();
  roundRectPath(ctx, x, y, w, hh, FRAME.radius);
  ctx.fill();
}

/** Napis akcji „DKMS x Studenci” (DKMS czerwony, x szary, Studenci błękitny), wyśrodkowany w karcie. */
function drawCampaignWordmark(ctx, cx, cy, px) {
  const parts = [['DKMS', C.red], [' x ', C.xGrey], ['Studenci', C.sky]];
  ctx.save();
  ctx.textAlign = 'left';
  ctx.font = '800 ' + px + 'px ' + FONT_FAMILY;
  const total = parts.reduce((a, [t]) => a + ctx.measureText(t).width, 0);
  let x = cx - total / 2;
  for (const [t, color] of parts) {
    ctx.fillStyle = color;
    ctx.fillText(t, x, cy + px * 0.36);
    x += ctx.measureText(t).width;
  }
  ctx.restore();
}

/** Dzieli logotypy na rzędy (1 albo 2), tak by żadne nie było zbyt małe. Element: {img, ratio, scale?}. */
function logoRows(items, w, rowH) {
  const gap = 56;
  const maxW = w - 96;
  const baseH = rowH * 0.62; // jak w drawLogoRow
  const widthOf = (row) => row.reduce((a, p) => a + baseH * (p.scale || 1) * p.ratio, 0) + gap * (row.length - 1);
  if (items.length < 4 || widthOf(items) * 0.7 <= maxW) return [items];
  const half = Math.ceil(items.length / 2);
  return [items.slice(0, half), items.slice(half)];
}

/** Rysuje jeden rząd logotypów wyśrodkowany w pasie [top, top+rowH]; skala zmniejsza się, gdy nie mieszczą się w szerokości. */
function drawLogoRow(ctx, row, x0, top, w, rowH) {
  if (!row.length) return;
  const gap = 56;
  const maxW = w - 96;
  const baseH = rowH * 0.62;
  const widthAt = (k) => row.reduce((a, p) => a + baseH * k * (p.scale || 1) * p.ratio, 0) + gap * k * (row.length - 1);
  const k = widthAt(1) > maxW ? maxW / widthAt(1) : 1;
  let x = x0 + (w - widthAt(k)) / 2;
  for (const p of row) {
    const lh = baseH * k * (p.scale || 1);
    const lw = lh * p.ratio;
    try {
      ctx.drawImage(p.img, x, top + (rowH - lh) / 2, lw, lh);
    } catch (e) { console.error('Nie udało się narysować logo', e); }
    x += lw + gap * k;
  }
}

/** Czerwona fala w prawym dolnym rogu karty treści (splash.svg), przycięta do zaokrąglonej karty. */
function drawSplash(ctx, splash, x, y, w, hh) {
  if (!splash) return 0;
  const sw = Math.round(Math.min(w * 0.2, hh * 0.24));
  const sh = Math.round(sw / splash.ratio);
  ctx.save();
  ctx.beginPath();
  roundRectPath(ctx, x, y, w, hh, FRAME.radius);
  ctx.clip();
  try {
    ctx.drawImage(splash.img, x + w - sw, y + hh - sh, sw, sh);
  } catch (e) { console.error('Nie udało się narysować dekoracji', e); }
  ctx.restore();
  return sw;
}

/** Rysuje cala ramke (tlo, karty, napis akcji, logotypy, podpis); zwraca obszar tresci {top, bottom}. */
export function drawFrame(canvas, { logos, partners = [], dateText = '' }) {
  const W = canvas.width;
  const H = canvas.height;
  const ctx = canvas.getContext('2d');
  const { margin: M, gap: G } = FRAME;
  const small = H < 1200;
  ctx.fillStyle = C.sky;
  ctx.fillRect(0, 0, W, H);
  const cw = W - 2 * M - FRAME.shadow;

  // górna karta: DKMS x Studenci
  const headH = small ? 112 : 140;
  drawCard(ctx, M, M, cw, headH);
  drawCampaignWordmark(ctx, M + cw / 2, M + headH / 2, small ? 68 : 86);

  // dolna karta: logo Politechniki (większe), Samorządu i wszystkich partnerów z /api/partners (1 lub 2 rzędy)
  const logoItems = [logos.pwr && { ...logos.pwr, scale: 1.25 }, logos.ss, ...partners].filter(Boolean);
  const rowH = small ? 104 : 128;
  const rows = logoItems.length ? logoRows(logoItems, cw, rowH) : [];
  const footPad = small ? 10 : 14;
  const footH = rows.length ? rows.length * rowH + 2 * footPad : 0;
  const footTop = H - M - FRAME.shadow - footH;
  if (footH) {
    drawCard(ctx, M, footTop, cw, footH);
    rows.forEach((row, i) => drawLogoRow(ctx, row, M, footTop + footPad + i * rowH, cw, rowH));
  }

  // środkowa karta z treścią i dekoracją
  const mainTop = M + headH + G;
  const mainBottom = footH ? footTop - G : H - M - FRAME.shadow;
  drawCard(ctx, M, mainTop, cw, mainBottom - mainTop);
  const sw = drawSplash(ctx, logos.splash, M, mainTop, cw, mainBottom - mainTop);

  // podpis akcji na dole karty treści, wyśrodkowany w miejscu wolnym od fali
  const capW = cw - 64 - sw * 0.9;
  const caption = "Helpers' Generation  ·  Politechnika Wrocławska" + (dateText ? '  ·  ' + dateText : '');
  ctx.fillStyle = C.grey;
  ctx.textAlign = 'center';
  let capPx = small ? 24 : 28;
  do { ctx.font = '600 ' + capPx + 'px ' + FONT_FAMILY; capPx -= 1; } while (capPx > 16 && ctx.measureText(caption).width > capW);
  ctx.fillText(caption, M + 32 + capW / 2, mainBottom - (small ? 30 : 40));

  ctx.fillStyle = C.black;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  return { top: mainTop + 10, bottom: mainBottom - (small ? 60 : 80) };
}

// ---------- uklad tresci (bloki) ----------

/** Ścieżka prostokąta z zaokrąglonymi rogami bez ctx.roundRect (brak w iOS do 15 i starszych przeglądarkach). */
function roundRectPath(ctx, x, y, w, hh, r) {
  const rr = Math.min(r, w / 2, hh / 2);
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + hh, rr);
  ctx.arcTo(x + w, y + hh, x, y + hh, rr);
  ctx.arcTo(x, y + hh, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
}

/** Rzad ksztaltow genotypu w bialych komorkach z szara ramka, wysrodkowany; top = gorna krawedz. */
function drawGenotypeRow(ctx, genotype, W, top, maxW, cellMax) {
  const n = genotype.length;
  const gap = 10;
  const cell = Math.min(cellMax, Math.floor((maxW - gap * (n - 1)) / n));
  const x0 = (W - (n * cell + (n - 1) * gap)) / 2;
  for (let i = 0; i < n; i++) {
    const x = x0 + i * (cell + gap);
    ctx.fillStyle = '#ffffff';
    ctx.strokeStyle = C.light;
    ctx.lineWidth = 3;
    ctx.beginPath();
    roundRectPath(ctx, x, top, cell, cell, 12);
    ctx.fill();
    ctx.stroke();
    const idx = Number(genotype[i]);
    if (idx >= 0 && idx < SHAPE_COLORS.length) drawShape(ctx, idx, x + cell / 2, top + cell / 2, cell * 0.32);
  }
  return cell;
}

const LINE_H = 1.25;

/**
 * Ustawia bloki pionowo (jedna skala s) od startY. Zwraca y konca. dry=true tylko mierzy.
 * Bloki: {t:'title'|'hero'|'text'|'label'|'fit'|'genotype'|'rule'|'gap', ...}; mt = odstep nad blokiem (px przy s=1).
 */
function layoutBlocks(ctx, W, blocks, s, startY, dry, cx = W / 2, maxW = W - 160) {
  let y = startY;
  for (const b of blocks) {
    y += (b.mt || 0) * s;
    if (b.t === 'gap') continue;
    if (b.t === 'rule') {
      if (!dry) { ctx.fillStyle = C.sky; ctx.beginPath(); roundRectPath(ctx, cx - 70 * s, y, 140 * s, 8 * s, 4 * s); ctx.fill(); }
      y += 8 * s;
      continue;
    }
    if (b.t === 'genotype') {
      const cellMax = Math.round(84 * s);
      const n = b.value.length;
      const cell = Math.min(cellMax, Math.floor((maxW - 10 * (n - 1)) / n));
      if (!dry) drawGenotypeRow(ctx, b.value, cx * 2, y, maxW, cellMax);
      y += cell;
      continue;
    }
    // tytuły i wyróżnienia odręcznym krojem (jak na plakatach); tokeny i reszta Interem
    const hand = b.font ? b.font === 'hand' : (b.t === 'title' || b.t === 'hero');
    const family = hand ? HAND_FAMILY : FONT_FAMILY;
    const weight = hand ? '400' : (b.weight || (b.t === 'title' || b.t === 'hero' ? '800' : b.t === 'label' ? '600' : '400'));
    const text = b.t === 'title' || b.t === 'label' ? String(b.text).toLocaleUpperCase('pl-PL') : b.text;
    const spacing = b.t === 'label' ? 0.14 : 0; // rozstrzelone wersaliki etykiet (em)
    let px = Math.round((b.size || 40) * s * (hand ? 1.15 : 1));
    const setFont = () => {
      ctx.font = weight + ' ' + px + 'px ' + family;
      if ('letterSpacing' in ctx) ctx.letterSpacing = spacing ? Math.round(px * spacing) + 'px' : '0px';
    };
    const wMax = b.narrow ? maxW - 80 : maxW;
    if (b.t === 'hero' || b.t === 'fit' || b.t === 'title') {
      // pojedyncza linia, o ile sie da: zmniejsz font do minimum (28 px), potem zawijaj
      // tytuł jak na plakatach: lepiej duży w 2-3 liniach niż drobny w jednej
      const floor = Math.max(28, Math.round(px * (b.t === 'title' ? 0.8 : 0.55)));
      while (px > floor) {
        setFont();
        if (ctx.measureText(text).width <= wMax) break;
        px -= 2;
      }
    }
    setFont();
    const lh = Math.round(px * (hand ? 1.08 : LINE_H));
    const lines = wrapLines(ctx, text, wMax);
    if (!dry) {
      ctx.fillStyle = b.color || (b.t === 'title' ? C.red : b.t === 'label' ? C.skyText : b.t === 'text' ? C.dark : C.black);
      // letterSpacing dodaje odstęp także za ostatnią literą: przesuń o połowę, żeby środek się zgadzał
      const dx = spacing ? Math.round(px * spacing) / 2 : 0;
      lines.forEach((l, i) => ctx.fillText(l, cx + dx, y + i * lh + (lh - px) / 2 + px * 0.8));
    }
    if ('letterSpacing' in ctx) ctx.letterSpacing = '0px';
    y += lines.length * lh;
  }
  return y;
}

/** Rysuje grafike: ramka + bloki wysrodkowane w pionie (skala maleje, az tresc sie zmiesci).
 *  blocks moze byc lista kolumn (tablica tablic blokow): kolumny obok siebie, kazda wysrodkowana w pionie. */
async function drawGraphic(canvas, blocks, { logos, partners, dateText = '', sMax = 1 }) {
  const ctx = canvas.getContext('2d');
  const W = canvas.width;
  const area = drawFrame(canvas, { logos, partners, dateText });
  const avail = area.bottom - area.top;
  const margin = canvas.height < 1600 ? 24 : 56;
  const cols = Array.isArray(blocks[0]) ? blocks : [blocks];
  const colGap = 40;
  const colW = (W - 160 - colGap * (cols.length - 1)) / cols.length;
  const geo = cols.map((_, i) => ({ cx: 80 + colW / 2 + i * (colW + colGap), maxW: cols.length > 1 ? colW : W - 160 }));
  // każda kolumna ma własną skalę: maleje, aż jej treść się zmieści
  const fitted = cols.map((c, i) => {
    let s = sMax;
    let used = layoutBlocks(ctx, W, c, s, 0, true, geo[i].cx, geo[i].maxW);
    while (used > avail - 2 * margin && s > 0.4) {
      s = Math.max(0.4, s - 0.03);
      used = layoutBlocks(ctx, W, c, s, 0, true, geo[i].cx, geo[i].maxW);
    }
    return { s, used };
  });
  ctx.textAlign = 'center';
  cols.forEach((c, i) => {
    const startY = area.top + Math.max(margin, (avail - fitted[i].used) / 2);
    layoutBlocks(ctx, W, c, fitted[i].s, startY, false, geo[i].cx, geo[i].maxW);
  });
  return { top: area.top, bottom: area.bottom, scale: Math.min(...fitted.map((f) => f.s)) };
}

async function prepare() {
  await ensureFonts();
  const [logos, partners] = await Promise.all([loadLogos(), loadPartners()]);
  return { logos, partners };
}

const DATE_LONG = { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Warsaw' };
function dateLong(d) {
  const dd = d ? new Date(d) : new Date();
  return (Number.isNaN(dd.getTime()) ? new Date() : dd).toLocaleDateString('pl-PL', DATE_LONG);
}
const fmtNum = (n) => String(n).replace('.', ',');

// ---------- certyfikat gracza 10/10 ----------

/** Dane z serwera: genotype, wonAt (ISO UTC), token, boothName. nick tylko do canvasu. */
export async function renderPlayerCert({ nick, genotype, wonAt, token, boothName } = {}) {
  const ctxs = await prepare();
  const canvas = makeCanvas(1080, 1920);
  const when = formatWarsaw(wonAt);
  const name = (nick || '').trim();
  const blocks = [
    { t: 'title', text: 'Genotyp 10/10!', size: 124 },
    { t: 'rule', mt: 30 },
    { t: 'label', text: 'Gratulacje', size: 40, mt: 40 },
  ];
  if (name) blocks.push({ t: 'hero', text: name, size: 92, color: C.red, mt: 8 });
  if (token) {
    blocks.push({ t: 'label', text: 'Token Losu', size: 34, mt: 44 });
    blocks.push({ t: 'hero', text: token, size: 92, color: C.red, mt: 4, weight: '800', font: 'sans' });
  }
  if (genotype) {
    blocks.push({ t: 'label', text: 'Twój wzór', size: 34, mt: 40 });
    blocks.push({ t: 'genotype', value: genotype, mt: 14 });
  }
  if (when) blocks.push({ t: 'text', text: 'Data i godzina: ' + when, size: 38, weight: '600', color: C.black, mt: 36 });
  if (boothName) blocks.push({ t: 'text', text: 'Stanowisko: ' + boothName, size: 38, mt: 4 });
  const oneIn = Number((await getConfig().catch(() => null))?.game?.win_one_in) || 300;
  blocks.push({ t: 'text', text: 'Udało Ci się zostać wirtualnym bliźniakiem genetycznym w symulatorze HLA. W symulatorze 1 do ' + oneIn.toLocaleString('pl-PL') + '. W rzeczywistości szansa na bliźniaka genetycznego to około 1 do 1 000 000.', size: 36, narrow: true, mt: 44 });
  blocks.push({ t: 'text', text: 'Prawdziwego bliźniaka genetycznego możesz uratować w rzeczywistości. Zarejestruj się jako potencjalny Dawca szpiku.', size: 36, narrow: true, mt: 20 });
  await drawGraphic(canvas, blocks, { ...ctxs, dateText: when ? '' : dateLong() });
  return canvas;
}

// ---------- certyfikat dawcy ----------

/** category: 'faktyczny' = Certyfikat Dawcy Szpiku; 'zarejestrowany' i 'nowy' = Certyfikat Potencjalnego Dawcy Szpiku. */
export async function renderDonorCert({ name, facultyName, category } = {}) {
  const ctxs = await prepare();
  const canvas = makeCanvas(1080, 1920);
  const nm = (name || '').trim();
  const actual = category === 'faktyczny';
  const registered = category === 'zarejestrowany';
  const blocks = [
    { t: 'title', text: actual ? 'Certyfikat Dawcy Szpiku' : 'Certyfikat Potencjalnego Dawcy Szpiku', size: 92 },
    { t: 'rule', mt: 30 },
  ];
  if (nm) {
    blocks.push({ t: 'label', text: 'Dla', size: 40, mt: 44 });
    blocks.push({ t: 'hero', text: nm, size: 100, color: C.red, mt: 6 });
  }
  if (facultyName) blocks.push({ t: 'text', text: facultyName, size: 44, weight: '600', mt: 40 });
  blocks.push({ t: 'text', size: 38, narrow: true, mt: 56, text: actual
    ? "Jesteś Dawcą faktycznym. Dziękujemy za Twój dar i za udział w akcji Helpers' Generation na Politechnice Wrocławskiej."
    : registered
      ? "Dziękujemy, że jesteś w gronie potencjalnych Dawców szpiku, i za udział w akcji Helpers' Generation 2026 na Politechnice Wrocławskiej."
      : "Dziękujemy, że dołączasz do grona potencjalnych Dawców szpiku podczas Helpers' Generation 2026 na Politechnice Wrocławskiej." });
  await drawGraphic(canvas, blocks, { ...ctxs, dateText: dateLong() });
  return canvas;
}

// ---------- wynik gry ----------

/** Grafika 9:16 z najlepszym wynikiem gracza. nick tylko do canvasu; best 0..10; date = ISO lub Date. */
export async function renderResultCert({ nick, best, boothName, date } = {}) {
  const ctxs = await prepare();
  let host = location.host;
  try {
    const cfg = await getConfig();
    if (cfg && cfg.public_url) host = String(cfg.public_url).replace(/^https?:\/\//, '').replace(/\/+$/, '');
  } catch (e) { /* zostaje host strony */ }
  const canvas = makeCanvas(1080, 1920);
  const name = (nick || '').trim();
  const blocks = [
    { t: 'title', text: 'Mój wynik\nw HLA Match Maker', size: 96 },
    { t: 'rule', mt: 30 },
  ];
  if (name) blocks.push({ t: 'hero', text: name, size: 84, color: C.black, mt: 40 });
  blocks.push({ t: 'hero', text: Number.isFinite(best) ? best + '/10' : '-', size: 300, color: C.red, mt: 20 });
  blocks.push({ t: 'text', text: 'najlepszy wynik dnia', size: 44, weight: '600', color: C.black, mt: 0 });
  if (boothName) blocks.push({ t: 'text', text: 'Stanowisko: ' + boothName, size: 38, mt: 36 });
  blocks.push({ t: 'text', text: dateLong(date), size: 38, mt: 4 });
  blocks.push({ t: 'text', size: 38, narrow: true, mt: 56,
    text: 'Wzór stoiska należy do pacjenta czekającego na Dawcę. Sprawdź swoje parametry i zobacz, czy Ty jesteś jego bliźniakiem genetycznym.' });
  blocks.push({ t: 'fit', text: 'Sprawdź parametry: ' + host + '/graj', size: 46, weight: '800', color: C.red, mt: 36 });
  await drawGraphic(canvas, blocks, { ...ctxs, dateText: '' });
  return canvas;
}

// ---------- grafika social media ----------

export const SOCIAL_FORMATS = {
  '9:16': { width: 1080, height: 1920 },
  '4:5': { width: 1080, height: 1350 },
  '1:1': { width: 1080, height: 1080 },
};

/** Bloki podsumowania. compact (4:5): mniej linii, żeby tekst został duży i czytelny w poście.
 *  square (1:1): dwie kolumny, lewa z liczbą zgłoszeń i wskaźnikiem, prawa z wydziałami i symulatorem. */
function socialBlocks(sm, compact, square = false) {
  if (square) compact = false;
  const sep = square ? '\n' : ' · '; // w wąskiej kolumnie łamiemy w tych miejscach
  const k = compact ? 0.92 : 1;
  const title = sm.scope === 'day' && sm.date ? dateLong(sm.date + 'T12:00:00') : 'Podsumowanie akcji';
  const blocks = [
    { t: 'title', text: title, size: 78 * k },
    { t: 'hero', text: Number.isFinite(sm.new) ? String(sm.new) : 'Brak danych', size: (compact ? 150 : 210), color: C.red, mt: compact ? 6 : 20 },
    { t: 'text', text: 'nowo zarejestrowanych' + (square ? '\n' : ' ') + (sm.scope === 'day' ? 'tego dnia' : 'w akcji'), size: 46 * k, weight: '600', color: C.dark, mt: 0 },
  ];
  if (sm.scope === 'day' && Number.isFinite(sm.new_total)) {
    blocks.push({ t: 'text', text: 'łącznie w akcji: ' + sm.new_total, size: 40 * k, color: C.grey, mt: 6 });
  }
  // WZ z API w procentach; na grafice „na 1000 studentów” (x10, ta sama wartość)
  const num = (v) => fmtNum((Math.round(v * 1000) / 100).toFixed(2));
  const pct = (v) => num(v) + ' na 1000 stud.';
  blocks.push({ t: 'text', text: 'Wskaźnik Zaangażowania', size: 62 * k, font: 'hand', color: C.red, mt: compact ? 34 : 56 });
  if (sm.scope === 'day') {
    const parts = [];
    if (Number.isFinite(sm.wz)) parts.push(num(sm.wz) + ' tego dnia');
    if (Number.isFinite(sm.wz_total)) parts.push(num(sm.wz_total) + ' łącznie');
    if (parts.length) blocks.push({ t: square ? 'text' : 'fit', text: parts.join(sep) + (square ? '\n' : ' ') + '(na 1000 stud.)', size: 40 * k, weight: '600', color: C.dark, mt: 6 });
  } else if (Number.isFinite(sm.wz)) {
    blocks.push({ t: 'fit', text: 'Cała akcja: ' + pct(sm.wz), size: 40 * k, weight: '600', color: C.dark, mt: 6 });
  }
  const split = blocks.length; // 1:1: lewa kolumna kończy się na wskaźniku, prawa to wydziały i symulator
  const top = Array.isArray(sm.top) ? sm.top.slice(0, 3) : [];
  if (top.length) {
    top.forEach((p, i) => {
      const name = (i + 1) + '. ' + (p.name ? facultyLabel(p) : p.code);
      const stat = Number.isFinite(p.wz) ? 'WZ ' + num(p.wz) + ' · osób: ' + p.count : 'osób: ' + p.count;
      if (compact) {
        blocks.push({ t: 'fit', text: name + '  (' + stat + ')', size: 40, mt: i ? 8 : 18 });
      } else {
        blocks.push({ t: 'fit', text: name, size: 46, weight: '600', color: C.black, mt: i ? 22 : 20 });
        blocks.push({ t: 'text', text: stat, size: 38, color: C.grey, mt: 0 });
      }
    });
  } else {
    blocks.push({ t: 'text', text: 'Brak danych', size: 42, mt: 16 });
  }
  blocks.push({ t: 'text', text: 'Symulator HLA', size: 62 * k, font: 'hand', color: C.red, mt: compact ? 34 : 56 });
  const g = sm.game;
  if (g) {
    if (compact) {
      blocks.push({ t: 'fit', text: 'Uczestników: ' + g.players + ' · prób: ' + g.rolls + ' · 10/10: ' + g.matches, size: 42, mt: 8 });
    } else {
      blocks.push({ t: 'text', text: 'Uczestników: ' + g.players + sep + 'prób: ' + g.rolls, size: 46, mt: 10 });
      blocks.push({ t: 'text', text: 'Trafień 10/10: ' + g.matches, size: 46, weight: '600', color: C.black, mt: 4 });
    }
  } else {
    blocks.push({ t: 'text', text: 'Brak danych', size: 42, mt: 14 });
  }
  if (square) {
    const right = [{ t: 'text', text: 'Najaktywniejsze wydziały', size: 62, font: 'hand', color: C.red }, ...blocks.slice(split)];
    return [blocks.slice(0, split), right];
  }
  return blocks;
}

export async function renderSocial(summary, format = '9:16') {
  const ctxs = await prepare();
  const f = SOCIAL_FORMATS[format] || SOCIAL_FORMATS['9:16'];
  const canvas = makeCanvas(f.width, f.height);
  await drawGraphic(canvas, socialBlocks(summary || {}, f.height < 1600, f.height <= f.width), { ...ctxs, dateText: '' });
  return canvas;
}

// ---------- pobieranie i udostepnianie ----------

function canvasBlob(canvas) {
  return new Promise((resolve) => canvas.toBlob((b) => resolve(b), 'image/png'));
}

let lastObjectUrl = null;

/** Pokazuje PNG jako <img> (przytrzymanie na telefonie), przycisk Pobierz, link „Otwórz obraz” i (gdy przegladarka umie)
 *  Udostepnij. Obraz idzie przez blob: URL (data: bywa ignorowany w iOS i przegladarkach aplikacji); po wszystkim canvas
 *  jest zwalniany (pamiec telefonu). */
export async function showDownload(canvas, container, filename = 'certyfikat.png') {
  const blob = await canvasBlob(canvas); // gotowy przed kliknieciem, bo navigator.share wymaga gestu uzytkownika
  let url;
  if (blob && window.URL && URL.createObjectURL) {
    if (lastObjectUrl) { try { URL.revokeObjectURL(lastObjectUrl); } catch (e) { /* ignoruj */ } }
    url = URL.createObjectURL(blob);
    lastObjectUrl = url;
  } else {
    url = canvas.toDataURL('image/png');
  }
  let file = null;
  try {
    if (blob && typeof File === 'function') file = new File([blob], filename, { type: 'image/png' });
  } catch (e) { file = null; }
  const canShare = !!(file && navigator.share && navigator.canShare && navigator.canShare({ files: [file] }));
  const row = h('div', { class: 'share-row' },
    h('a', { class: 'btn btn-primary download-btn', href: url, download: filename }, icon('ti-download'), 'Pobierz (PNG)'),
    h('a', { class: 'btn btn-inverted open-btn', href: url, target: '_blank', rel: 'noopener' }, icon('ti-external-link'), 'Otwórz obraz'));
  if (canShare) {
    const btn = h('button', { class: 'btn btn-inverted share-btn', type: 'button' }, icon('ti-share'), 'Udostępnij');
    btn.addEventListener('click', async () => {
      try {
        await navigator.share({ files: [file] });
      } catch (e) {
        if (!e || e.name !== 'AbortError') btn.textContent = 'Nie udało się udostępnić, użyj Pobierz';
      }
    });
    row.append(btn);
  }
  container.textContent = '';
  container.append(
    h('img', { class: 'download-img', src: url, alt: 'Wygenerowany obraz do pobrania' }),
    row,
    h('p', { class: 'download-hint' }, 'Na iPhonie przytrzymaj obraz i wybierz Zapisz w Zdjęciach. Na innych telefonach użyj przycisku Pobierz albo przytrzymaj obraz.'),
  );
  if (canShare) {
    container.append(h('p', { class: 'download-hint' }, 'Udostępnij otwiera menu telefonu, wybierz np. Instagram lub Facebook. Obraz nie zapisuje się w galerii.'));
  }
  container.hidden = false;
  canvas.width = canvas.height = 0; // zwolnij pamięć canvasu
}

export const GRAPHIC_ERROR = 'Nie udało się utworzyć grafiki. Spróbuj ponownie albo otwórz stronę w Safari/Chrome.';

/** Obsługa kliknięcia „utwórz grafikę”: blokuje przycisk, pokazuje postęp, a błędy loguje i zgłasza w msgEl
 *  (bez try/catch błąd w async handlerze byłby niewidoczny). fn() robi całą pracę (render + showDownload). */
export async function makeGraphic(btn, out, msgEl, fn) {
  const kids = btn ? Array.from(btn.childNodes) : [];
  if (btn) { btn.disabled = true; btn.textContent = 'Tworzę grafikę…'; }
  if (msgEl) { msgEl.textContent = ''; msgEl.hidden = true; }
  try {
    await fn();
  } catch (e) {
    console.error(e);
    if (out) out.hidden = true;
    if (msgEl) {
      msgEl.textContent = GRAPHIC_ERROR;
      msgEl.hidden = false;
      msgEl.className = (msgEl.className.replace(/\bmsg-(error|ok|info)\b/g, '').trim() + ' msg msg-error').trim();
    }
  } finally {
    if (btn) { btn.replaceChildren(...kids); btn.disabled = false; }
  }
}
