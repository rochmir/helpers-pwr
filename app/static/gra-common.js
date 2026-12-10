// Wspolne funkcje gry (Symulator HLA): ksztalty genotypu i ich rysowanie.
import { h, icon } from './common.js';

// Ksztalty genotypu to ikony Tabler (webfont hostowany lokalnie): 0 trojkat, 1 kolo, 2 kwadrat, 3 gwiazdka.
export const SHAPE_ICONS = ['ti-triangle-filled', 'ti-circle-filled', 'ti-square-filled', 'ti-star-filled'];
export const SHAPE_NAMES = ['trójkąt', 'koło', 'kwadrat', 'gwiazdka'];

/** Pojedynczy ksztalt genotypu (ikona + kolor + aria-label z polska nazwa). */
export function shapeEl(n, extraClass) {
  const idx = Number(n);
  const ok = idx >= 0 && idx < SHAPE_ICONS.length;
  return h('span', {
    class: 'shape shape-' + (ok ? idx : 'x') + (extraClass ? ' ' + extraClass : ''),
    role: 'img',
    'aria-label': ok ? SHAPE_NAMES[idx] : 'nieznany',
  }, ok ? icon(SHAPE_ICONS[idx]) : '?');
}

/** Rysuje genotyp jako komorki ksztaltow. mark: opcjonalny genotyp do porownania (klasy match / miss). */
export function renderGenotype(container, genotype, mark) {
  container.textContent = '';
  const g = String(genotype || '');
  for (let i = 0; i < g.length; i++) {
    container.append(shapeEl(g[i], mark ? (mark[i] === g[i] ? 'match' : 'miss') : ''));
  }
}
