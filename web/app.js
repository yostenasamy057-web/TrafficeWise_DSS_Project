/* TrafficWise DSS front end.
   Contains NO AHP/TOPSIS maths. It collects inputs, POSTs them to /api/calculate
   (which calls dynamic_backend.run_dss) and renders whatever the backend returns. */
(function () {
"use strict";

/* ------------------------------------------------------------------ icons */
const ICONS = {
  dashboard:'<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/>',
  problem:'<rect width="8" height="4" x="8" y="2" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M12 11h4"/><path d="M12 16h4"/><path d="M8 11h.01"/><path d="M8 16h.01"/>',
  table:'<path d="M12 3v18"/><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/>',
  ahp:'<rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/>',
  topsis:'<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  award:'<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
  compare:'<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7"/><path d="M11 18H8a2 2 0 0 1-2-2V9"/>',
  car:'<path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/>',
  scale:'<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
  check:'<path d="M20 6 9 17l-5-5"/>',
  building:'<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>',
  reset:'<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
  calculator:'<rect width="16" height="20" x="4" y="2" rx="2"/><line x1="8" x2="16" y1="6" y2="6"/><line x1="16" x2="16" y1="14" y2="18"/><path d="M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01"/>',
  trophy:'<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
  bulb:'<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
  warn:'<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
  x:'<path d="M18 6 6 18"/><path d="m6 6 12 12"/>'
};
function icon(name, cls) { return '<svg class="ic ' + (cls || '') + '" viewBox="0 0 24 24" aria-hidden="true">' + ICONS[name] + '</svg>'; }
document.querySelectorAll('svg.ic[data-icon]').forEach(function (s) { s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = ICONS[s.dataset.icon]; });

/* ------------------------------------------------------------------ constants */
const CCOLORS = ['#2f66dd', '#2a9d62', '#ee9f2f', '#7a5bc4', '#1fb0c0'];
// Display scale for the decision matrix: stored value (backend units) = displayed value * SCALE
const SCALE = [1e6, 0.01, 1, 1, 0.01];
const COLHEAD = [
  ['Cost', '(M EGP)', '↓'], ['Traffic', 'Reduction (%)', '↑'], ['Travel Time', '(min)', '↓'],
  ['Safety', '(1–10)', '↑'], ['CO₂ Reduction', '(%)', '↑']
];
const SHORT_NAME = ['Cost', 'Traffic Reduction', 'Travel Time', 'Safety', 'CO₂ Reduction'];
const LIMITS = [[0, Infinity], [0, 100], [0, Infinity], [0, 10], [0, 100]];   // display units
const ALT_DESC = {
  A1: 'Adaptive signal timing that responds to live traffic flow at intersections.',
  A2: 'Diverting traffic onto parallel routes to relieve the main corridor.',
  A3: 'Adding road capacity to the corridor.',
  A4: 'A BRT-based package with dedicated bus lanes to shift trips from cars to buses.',
  A5: 'Sensors and monitoring that detect incidents and congestion for faster response.'
};

const S = { base: null, cur: null, X: null, A: null, invalid: {}, busy: false, view: 'dashboard', error: null };

/* ------------------------------------------------------------------ helpers */
const $ = function (s, r) { return (r || document).querySelector(s); };
const $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
function f(v, d) { return (v === null || v === undefined || !isFinite(v)) ? '–' : Number(v).toFixed(d === undefined ? 3 : d); }
function clone(a) { return JSON.parse(JSON.stringify(a)); }
function close(a, b) { return Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b)); }
function dispCell(j, raw) { const v = raw / SCALE[j]; return String(+v.toFixed(j === 0 ? 3 : 4)); }
function fmtFrac(v) {
  if (close(v, 1)) return '1';
  if (v < 1) { const n = 1 / v; if (close(n, Math.round(n))) return '1/' + Math.round(n); return v.toFixed(2); }
  return String(+v.toFixed(2));
}
function parseFrac(txt) {
  const t = String(txt).trim().replace(',', '.');
  if (!t) return NaN;
  const m = t.match(/^(\d+(?:\.\d+)?)\s*\/\s*(\d+(?:\.\d+)?)$/);
  if (m) return Number(m[2]) === 0 ? NaN : Number(m[1]) / Number(m[2]);
  return /^\d*\.?\d+$/.test(t) ? Number(t) : NaN;
}
function parseNum(txt) { const t = String(txt).trim().replace(',', '.'); return /^\d*\.?\d+$/.test(t) ? Number(t) : NaN; }
function altName(a) { return a.id + ' – ' + a.name; }
function shortAlt(a) { return a.id + ' – ' + a.name.replace('BRT-Based Dedicated Bus Lanes Package', 'BRT Package'); }
function table(head, rows, cls) {
  return '<table class="t ' + (cls || '') + '"><thead><tr>' + head.map(function (h) { return '<th>' + h + '</th>'; }).join('') +
    '</tr></thead><tbody>' + rows.join('') + '</tbody></table>';
}
function tr(cells, cls) { return '<tr' + (cls ? ' class="' + cls + '"' : '') + '>' + cells.join('') + '</tr>'; }
function td(v, cls) { return '<td' + (cls ? ' class="' + cls + '"' : '') + '>' + v + '</td>'; }
function critHead() { return S.base.criteria.map(function (c, j) { return '<th>' + c.id + '<span class="sub">' + SHORT_NAME[j] + '</span></th>'; }); }

/* ------------------------------------------------------------------ banner / status */
function showBanner(msg, kind) {
  const b = $('#banner');
  if (!msg) { b.hidden = true; b.textContent = ''; return; }
  b.className = 'banner' + (kind === 'warn' ? ' warn' : '');
  b.textContent = msg; b.hidden = false;
}
function inputsDiffer(a, b) {
  for (let i = 0; i < a.length; i++) for (let j = 0; j < a[i].length; j++) if (!close(a[i][j], b[i][j])) return true;
  return false;
}
function updateStatus() {
  const chip = $('#statusChip');
  const bad = Object.keys(S.invalid).length;
  let txt, cls;
  if (!S.cur) { txt = 'Loading baseline…'; cls = ''; }
  else if (bad) { txt = bad + ' invalid input' + (bad > 1 ? 's' : ''); cls = 'bad'; }
  else if (inputsDiffer(S.X, S.cur.inputs.decision_matrix) || inputsDiffer(S.A, S.cur.inputs.pairwise)) { txt = 'Inputs changed – press Calculate'; cls = 'stale'; }
  else { const mod = isModified(); txt = mod ? 'Results match modified inputs' : 'Results match baseline inputs'; cls = 'ok'; }
  chip.textContent = txt; chip.className = 'chip ' + cls;
}
function isModified() {
  return inputsDiffer(S.X, S.base.inputs.decision_matrix) || inputsDiffer(S.A, S.base.inputs.pairwise);
}

/* ------------------------------------------------------------------ editable inputs */
function renderMatrixInputs() {
  const html = (function () {
    const head = '<tr><th>Alternative</th>' + COLHEAD.map(function (h) { return '<th>' + h[0] + '<br>' + h[1] + '<span class="dir">' + h[2] + '</span></th>'; }).join('') + '</tr>';
    const rows = S.base.alternatives.map(function (a, i) {
      return '<tr><td class="rowlabel">' + esc(shortAlt(a)) + '</td>' + S.base.criteria.map(function (c, j) {
        return '<td><input class="cell" inputmode="decimal" autocomplete="off" data-kind="x" data-i="' + i + '" data-j="' + j + '" aria-label="' + esc(a.id + ' ' + c.name) + '" value="' + dispCell(j, S.X[i][j]) + '"></td>';
      }).join('') + '</tr>';
    }).join('');
    return '<table class="t in"><thead>' + head + '</thead><tbody>' + rows + '</tbody></table>';
  })();
  $$('[data-matrix-input]').forEach(function (el) { el.innerHTML = html; });
  markEdited();
}
function renderPairwiseInputs() {
  const ids = S.base.criteria.map(function (c) { return c.id; });
  const head = '<tr><th></th>' + ids.map(function (id) { return '<th>' + id + '</th>'; }).join('') + '</tr>';
  const rows = ids.map(function (rid, i) {
    return '<tr><td class="rowlabel">' + rid + '</td>' + ids.map(function (cid, j) {
      return '<td><input class="cell" inputmode="decimal" autocomplete="off" data-kind="a" data-i="' + i + '" data-j="' + j + '"' + (i === j ? ' readonly tabindex="-1"' : '') +
        ' aria-label="' + rid + ' versus ' + cid + '" value="' + fmtFrac(S.A[i][j]) + '"></td>';
    }).join('') + '</tr>';
  }).join('');
  const html = '<table class="t in"><thead>' + head + '</thead><tbody>' + rows + '</tbody></table>';
  $$('[data-pairwise-input]').forEach(function (el) { el.innerHTML = html; });
  markEdited();
}
function markEdited() {
  $$('input.cell').forEach(function (inp) {
    const i = +inp.dataset.i, j = +inp.dataset.j, k = inp.dataset.kind;
    const key = k + i + '_' + j;
    const ed = k === 'x' ? !close(S.X[i][j], S.base.inputs.decision_matrix[i][j]) : (i !== j && !close(S.A[i][j], S.base.inputs.pairwise[i][j]));
    inp.classList.toggle('edited', ed && !S.invalid[key]);
    inp.classList.toggle('invalid', !!S.invalid[key]);
    if (S.invalid[key]) inp.title = S.invalid[key]; else inp.removeAttribute('title');
  });
}
function syncInputs(kind, i, j, except) {
  $$('input.cell[data-kind="' + kind + '"][data-i="' + i + '"][data-j="' + j + '"]').forEach(function (inp) {
    if (inp !== except) inp.value = kind === 'x' ? dispCell(j, S.X[i][j]) : fmtFrac(S.A[i][j]);
  });
}
function onInput(e) {
  const inp = e.target;
  if (!inp.classList || !inp.classList.contains('cell')) return;
  const k = inp.dataset.kind, i = +inp.dataset.i, j = +inp.dataset.j, key = k + i + '_' + j;
  if (k === 'x') {
    const v = parseNum(inp.value);
    const nm = S.base.alternatives[i].id + ' / ' + S.base.criteria[j].name;
    if (isNaN(v)) S.invalid[key] = nm + ': enter a non-negative number.';
    else if (v < LIMITS[j][0] || v > LIMITS[j][1]) S.invalid[key] = nm + ': value must be between ' + LIMITS[j][0] + ' and ' + LIMITS[j][1] + '.';
    else { delete S.invalid[key]; S.X[i][j] = v * SCALE[j]; syncInputs('x', i, j, inp); }
  } else {
    const v = parseFrac(inp.value);
    const nm = S.base.criteria[i].id + ' vs ' + S.base.criteria[j].id;
    const mk = 'a' + j + '_' + i;
    if (isNaN(v) || v < 1 / 9 - 1e-9 || v > 9 + 1e-9) { S.invalid[key] = nm + ': enter a value between 1/9 and 9 (e.g. 3 or 1/3).'; }
    else {
      delete S.invalid[key]; delete S.invalid[mk];
      S.A[i][j] = v; S.A[j][i] = 1 / v;
      syncInputs('a', i, j, inp); syncInputs('a', j, i, null);
    }
  }
  markEdited(); updateStatus(); refreshStaleMarks();
}
function onBlur(e) {
  const inp = e.target;
  if (!inp.classList || !inp.classList.contains('cell') || inp.readOnly) return;
  const k = inp.dataset.kind, i = +inp.dataset.i, j = +inp.dataset.j, key = k + i + '_' + j;
  if (!S.invalid[key]) inp.value = k === 'x' ? dispCell(j, S.X[i][j]) : fmtFrac(S.A[i][j]);
}
function onKey(e) {
  if (e.key === 'Enter' && e.target.classList && e.target.classList.contains('cell')) { e.preventDefault(); calculate(); }
}
function refreshStaleMarks() { /* chip carries the stale state; results stay visible until recalculated */ }

function reset(which) {
  if (which === 'matrix') { S.X = clone(S.base.inputs.decision_matrix); Object.keys(S.invalid).forEach(function (k) { if (k[0] === 'x') delete S.invalid[k]; }); renderMatrixInputs(); }
  else { S.A = clone(S.base.inputs.pairwise); Object.keys(S.invalid).forEach(function (k) { if (k[0] === 'a') delete S.invalid[k]; }); renderPairwiseInputs(); }
  showBanner(''); updateStatus();
}

/* ------------------------------------------------------------------ calculate */
function setBusy(b) {
  S.busy = b;
  $$('#calcMain, #calcTop, [data-calc]').forEach(function (btn) {
    btn.disabled = b;
    if (btn.id === 'calcMain') btn.innerHTML = b ? '<span class="spin"></span><span>Calculating…</span>' : icon('calculator') + '<span>Calculate</span>';
  });
}
function calculate() {
  if (S.busy || !S.base) return;
  const bad = Object.keys(S.invalid);
  if (bad.length) { showBanner('Fix the highlighted inputs before calculating. ' + S.invalid[bad[0]], 'err'); updateStatus(); return; }
  setBusy(true); showBanner('');
  fetch('/api/calculate', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ decision_matrix: S.X, pairwise: S.A }) })
    .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
    .then(function (res) {
      if (!res.ok) { showBanner(res.d.error || 'Calculation failed.', 'err'); return; }
      S.cur = res.d; renderResults();
      if (!S.cur.ahp.acceptable) showBanner('Warning: the AHP consistency ratio is ' + f(S.cur.ahp.CR, 3) + ' (limit ' + S.cur.ahp.threshold.toFixed(2) + '). The pairwise judgments are inconsistent, so the weights and ranking should not be treated as reliable. Revise the judgments.', 'warn');
    })
    .catch(function () { showBanner('Could not reach the TrafficWise server. Make sure "python app.py" is still running.', 'err'); })
    .then(function () { setBusy(false); updateStatus(); });
}

/* ------------------------------------------------------------------ charts (inline SVG) */
function pieChart(weights, ids) {
  const cx = 90, cy = 90, r = 82; let a0 = -Math.PI / 2; let out = '';
  weights.forEach(function (w, k) {
    const a1 = a0 + w * 2 * Math.PI, large = (a1 - a0) > Math.PI ? 1 : 0;
    const x0 = cx + r * Math.cos(a0), y0 = cy + r * Math.sin(a0), x1 = cx + r * Math.cos(a1), y1 = cy + r * Math.sin(a1);
    out += '<path d="M' + cx + ',' + cy + ' L' + x0.toFixed(2) + ',' + y0.toFixed(2) + ' A' + r + ',' + r + ' 0 ' + large + ' 1 ' + x1.toFixed(2) + ',' + y1.toFixed(2) + ' Z" fill="' + CCOLORS[k] + '" stroke="#fff" stroke-width="1.5"><title>' + ids[k] + ': ' + (w * 100).toFixed(1) + '%</title></path>';
    if (w >= 0.1) { const am = (a0 + a1) / 2; out += '<text x="' + (cx + r * 0.62 * Math.cos(am)).toFixed(1) + '" y="' + (cy + r * 0.62 * Math.sin(am) + 4).toFixed(1) + '" text-anchor="middle" font-size="11.5" font-weight="700" style="fill:#fff">' + (w * 100).toFixed(1) + '%</text>'; }
    a0 = a1;
  });
  return '<svg class="chart" viewBox="0 0 180 180" role="img" aria-label="Criteria weights pie chart">' + out + '</svg>' +
    '<div class="legend">' + ids.map(function (id, k) { return '<span><i style="background:' + CCOLORS[k] + '"></i>' + id + ' ' + (weights[k] * 100).toFixed(1) + '%</span>'; }).join('') + '</div>';
}
function barChart(items, opts) {
  // items: [{label, values:[v...], hl}] ; opts: {max, colors, series}
  const W = opts.w || 300, H = opts.h || 215, L = 30, B = 28, T = 20, pw = W - L - 6, ph = H - B - T;
  const max = opts.max || 1, n = items.length, gw = pw / n, ns = items[0].values.length, bw = Math.min(34, (gw - 10) / ns);
  let out = '';
  for (let g = 0; g <= 4; g++) { const y = T + ph - ph * g / 4; out += '<line x1="' + L + '" x2="' + (W - 6) + '" y1="' + y + '" y2="' + y + '" stroke="#e3e9f3"/><text x="' + (L - 5) + '" y="' + (y + 3.5) + '" text-anchor="end" font-size="10.5" style="fill:#5b6882">' + (max * g / 4).toFixed(2) + '</text>'; }
  items.forEach(function (it, k) {
    const gx = L + gw * k + (gw - bw * ns) / 2;
    it.values.forEach(function (v, s) {
      const h = Math.max(0, ph * v / max), x = gx + bw * s, y = T + ph - h;
      const col = opts.colors ? opts.colors[s] : (it.hl ? '#2a9d62' : '#2f66dd');
      out += '<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + (bw - 2) + '" height="' + h.toFixed(1) + '" rx="2" fill="' + col + '"><title>' + esc(it.label) + ': ' + v.toFixed(3) + '</title></rect>';
      out += '<text x="' + (x + (bw - 2) / 2).toFixed(1) + '" y="' + (y - 4).toFixed(1) + '" text-anchor="middle" font-size="' + (ns > 1 ? 9 : 10.5) + '" font-weight="600">' + v.toFixed(ns > 1 ? 2 : 3) + '</text>';
    });
    out += '<text x="' + (L + gw * k + gw / 2).toFixed(1) + '" y="' + (H - 10) + '" text-anchor="middle" font-size="11" font-weight="600">' + esc(it.label) + '</text>';
  });
  out += '<line x1="' + L + '" x2="' + (W - 6) + '" y1="' + (T + ph) + '" y2="' + (T + ph) + '" stroke="#9aa8c2"/>';
  return '<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(opts.label || 'Bar chart') + '">' + out + '</svg>';
}
function rankBars(d, compact) { return barChart(d.ranking_sorted.map(function (r) { return { label: r.id, values: [r.CC], hl: r.rank === 1 }; }), { max: 1, w: compact ? 215 : 300, h: compact ? 185 : 215, label: 'Closeness coefficient by alternative, best first' }); }

/* ------------------------------------------------------------------ render: results */
function renderResults() {
  const d = S.cur, b = S.base;
  /* dashboard AHP */
  const w = d.ahp.weights;
  $('#dashAhp').innerHTML = '<div>' + b.criteria.map(function (c, j) {
    return '<div class="wrow"><span class="lbl">' + c.id + ' – ' + SHORT_NAME[j] + '</span><span class="track"><span style="width:' + (w[j] * 100).toFixed(1) + '%;background:' + CCOLORS[j] + '"></span></span><span class="val">' + f(w[j], 3) + '</span></div>';
  }).join('') + '</div><div class="crline"><b>Consistency Ratio (CR): ' + f(d.ahp.CR, 3) + '</b>' + crBadge(d.ahp) + '</div>';
  /* dashboard TOPSIS */
  const best = d.ranking_sorted[0];
  $('#dashTopsis').innerHTML = table(['Alternative', 'Closeness<br>Coefficient', 'Rank'], d.ranking_sorted.map(function (r) {
    return tr([td(esc(shortAlt(r))), td(f(r.CC, 3), 'num'), td(r.rank)], r.rank === 1 ? 'hl' : '');
  })) + '<div class="best-bar">' + icon('trophy') + 'Best Alternative: ' + esc(shortAlt(best)) + '</div>';
  /* dashboard viz */
  $('#dashViz').innerHTML = '<div class="vizcol"><h3>Criteria Weights</h3>' + pieChart(w, b.criteria.map(function (c) { return c.id; })) + '</div>' +
    '<div class="vizcol"><h3>Alternatives Ranking</h3>' + rankBars(d, true) + '<div class="legend"><span><i style="background:#2a9d62"></i>Best</span><span><i style="background:#2f66dd"></i>Others</span></div></div>';
  /* recommendation */
  const reco = recoHTML(d);
  $('#dashReco').innerHTML = reco; $('#resReco').innerHTML = reco;

  /* decision matrix view */
  const t = d.topsis, alts = b.alternatives;
  $('#mxNorm').innerHTML = table(['Alternative'].concat(critHead()), alts.map(function (a, i) { return tr([td('<span class="rowlabel">' + esc(shortAlt(a)) + '</span>')].concat(t.normalized[i].map(function (v) { return td(f(v, 4), 'num'); }))); }).concat([tr([td('<span class="rowlabel">Column norm</span>')].concat(t.denominators.map(function (v) { return td(v >= 1000 ? v.toExponential(3) : f(v, 4), 'num'); })), 'ideal')]));
  $('#mxWeighted').innerHTML = weightedTable(d);
  $('#tpWeighted').innerHTML = weightedTable(d);

  /* AHP view */
  $('#ahpWeights').innerHTML = table(['Criterion', 'Type', 'Weight (row avg.)', 'Eigenvector check'], b.criteria.map(function (c, j) {
    return tr([td(c.id + ' – ' + esc(c.name)), td('<span class="tag-type ' + c.type.toLowerCase() + '">' + c.type + '</span>'), td('<b>' + f(w[j], 4) + '</b>', 'num'), td(f(d.ahp.weights_eig[j], 4), 'num')]);
  }).concat([tr([td('Sum'), td(''), td(f(w.reduce(function (p, c) { return p + c; }, 0), 4), 'num'), td(f(d.ahp.weights_eig.reduce(function (p, c) { return p + c; }, 0), 4), 'num')], 'ideal')])) +
    '<div class="panel-b">' + b.criteria.map(function (c, j) { return '<div class="wrow"><span class="lbl">' + c.id + ' <i>' + SHORT_NAME[j] + '</i></span><span class="track"><span style="width:' + (w[j] * 100).toFixed(1) + '%;background:' + CCOLORS[j] + '"></span></span><span class="val">' + f(w[j], 3) + '</span></div>'; }).join('') + '</div>';
  $('#ahpConsistency').innerHTML = '<dl class="kv"><dt>λ<sub>max</sub></dt><dd>' + f(d.ahp.lambda_max, 4) + '</dd><dt>CI = (λ<sub>max</sub> − n) / (n − 1)</dt><dd>' + f(d.ahp.CI, 5) + '</dd><dt>RI (n = 5)</dt><dd>' + f(d.ahp.RI, 2) + '</dd><dt>CR = CI / RI</dt><dd>' + f(d.ahp.CR, 4) + '</dd><dt>Threshold</dt><dd>&lt; ' + d.ahp.threshold.toFixed(2) + '</dd></dl>' +
    '<div class="crline">' + crBadge(d.ahp) + '</div>' + (d.ahp.acceptable ? '<p class="hint" style="margin-top:10px">Judgments are consistent enough for the weights to be used.</p>' : '<p class="hint" style="margin-top:10px;color:var(--red)">Judgments are inconsistent. Revisit the pairwise comparisons before relying on the ranking.</p>');
  $('#ahpNorm').innerHTML = table([''].concat(b.criteria.map(function (c) { return c.id; })).concat(['Row avg. (weight)']),
    [tr([td('<span class="rowlabel">Column sum</span>')].concat(d.ahp.col_sums.map(function (v) { return td(f(v, 3), 'num'); })).concat([td('')]), 'ideal')].concat(
      b.criteria.map(function (c, i) { return tr([td('<span class="rowlabel">' + c.id + '</span>')].concat(d.ahp.normalized[i].map(function (v) { return td(f(v, 4), 'num'); })).concat([td('<b>' + f(w[i], 4) + '</b>', 'num')])); })));

  /* TOPSIS view */
  $('#tpIdeal').innerHTML = table([''].concat(critHead()), [
    tr([td('<span class="rowlabel">Type</span>')].concat(b.criteria.map(function (c) { return td('<span class="tag-type ' + c.type.toLowerCase() + '">' + c.type + '</span>'); }))),
    tr([td('<span class="rowlabel">Weight</span>')].concat(w.map(function (v) { return td(f(v, 4), 'num'); }))),
    tr([td('<span class="rowlabel">Positive ideal A<sup>+</sup></span>')].concat(t.A_plus.map(function (v) { return td(f(v, 4), 'num'); })), 'ideal'),
    tr([td('<span class="rowlabel">Negative ideal A<sup>−</sup></span>')].concat(t.A_minus.map(function (v) { return td(f(v, 4), 'num'); })), 'ideal')]);
  const byId = d.ranking;
  $('#tpTable').innerHTML = table(['Alternative', 'S<sup>+</sup>', 'S<sup>−</sup>', 'CC', 'Rank'], byId.map(function (r) {
    return tr([td(esc(shortAlt(r))), td(f(r.S_plus, 4), 'num'), td(f(r.S_minus, 4), 'num'), td('<b>' + f(r.CC, 4) + '</b>', 'num'), td(r.rank)], r.rank === 1 ? 'hl' : '');
  }));
  $('#tpChart').innerHTML = rankBars(d) + '<div class="legend"><span><i style="background:#2a9d62"></i>Best</span><span><i style="background:#2f66dd"></i>Others</span></div>';

  /* results view */
  $('#resRank').innerHTML = table(['Rank', 'Alternative', 'S<sup>+</sup>', 'S<sup>−</sup>', 'CC'], d.ranking_sorted.map(function (r) {
    return tr([td(r.rank), td(esc(altName(r)), 'l'), td(f(r.S_plus, 4), 'num'), td(f(r.S_minus, 4), 'num'), td('<b>' + f(r.CC, 4) + '</b>', 'num')], r.rank === 1 ? 'hl' : '');
  }));
  $('#resChart').innerHTML = rankBars(d) + '<div class="legend"><span><i style="background:#2a9d62"></i>Best</span><span><i style="background:#2f66dd"></i>Others</span></div>';
  $('#resSW').innerHTML = table(['Alternative'].concat(b.criteria.map(function (c, j) { return c.id + '<span class="sub">rank</span>'; })).concat(['Strengths', 'Weaknesses']), alts.map(function (a, i) {
    const sw = d.strengths_weaknesses[a.id], pr = d.performance_ranks[i];
    return '<tr><td>' + esc(shortAlt(a)) + '</td>' + pr.map(function (v) { return td(v, v === 1 ? 'best' : (v === 5 ? 'worst' : '')); }).join('') +
      '<td style="text-align:left">' + (sw.strengths.length ? sw.strengths.map(esc).join('<br>') : 'None') + '</td><td style="text-align:left">' + (sw.weaknesses.length ? sw.weaknesses.map(esc).join('<br>') : 'None') + '</td></tr>';
  }));
  if (d.sensitivity) {
    $('#resPersp').innerHTML = table(['Perspective', 'Top alternative', 'Order'], d.sensitivity.perspectives.map(function (p) { return tr([td(esc(p.Description.split(':')[0])), td('<b>' + esc(p.Top_alt) + '</b>'), td(esc(p.Ranking_order))]); }));
    $('#resSens').innerHTML = table(['Scenario set', 'Runs', 'Winner unchanged', 'Winners seen'], d.sensitivity.summary.map(function (s) { return tr([td(esc(s.Set)), td(s.Scenarios), td(s.Top_alt_unchanged + ' / ' + s.Scenarios), td(esc(s.Top_alternatives_seen))]); }));
  }
  renderCompare(); renderProblem();
}
function weightedTable(d) {
  const b = S.base, t = d.topsis;
  return table(['Alternative'].concat(critHead()), b.alternatives.map(function (a, i) { return tr([td('<span class="rowlabel">' + esc(shortAlt(a)) + '</span>')].concat(t.weighted[i].map(function (v, j) { return td(f(v, 4), close(v, t.A_plus[j]) ? 'num best' : (close(v, t.A_minus[j]) ? 'num worst' : 'num')); }))); }).concat([
    tr([td('<span class="rowlabel">A<sup>+</sup> (positive ideal)</span>')].concat(t.A_plus.map(function (v) { return td(f(v, 4), 'num'); })), 'ideal'),
    tr([td('<span class="rowlabel">A<sup>−</sup> (negative ideal)</span>')].concat(t.A_minus.map(function (v) { return td(f(v, 4), 'num'); })), 'ideal')]));
}
function crBadge(a) {
  return a.acceptable ? '<span class="badge ok">' + icon('check') + 'Acceptable</span>' : '<span class="badge bad">' + icon('warn') + 'Not acceptable</span>';
}
function recoHTML(d) {
  const r = d.recommendation, top = d.ranking_sorted[0], sw = d.strengths_weaknesses[top.id];
  const base = S.base.recommendation;
  const changed = S.cur !== S.base && r.recommended_alternative_id !== base.recommended_alternative_id;
  const strengths = sw.strengths.length ? sw.strengths : [];
  const cons = sw.weaknesses.length ? sw.weaknesses : [];
  const sensTxt = r.sensitivity_scenarios ? 'Rank 1 unchanged in ' + r.sensitivity_rank1_unchanged + ' of ' + r.sensitivity_scenarios + ' weight-sensitivity scenarios.' : '';
  const tags = [];
  tags.push('<span>AHP CR ' + f(r.ahp_consistency_ratio, 3) + ' ' + (r.ahp_consistency_acceptable ? '<span class="tag ok">Acceptable</span>' : '<span class="tag bad">Not acceptable</span>') + '</span>');
  if (sensTxt) tags.push('<span>' + sensTxt + '</span>');
  if (changed) tags.push('<span class="tag warn">Recommendation changed from baseline (' + esc(base.recommended_alternative_id) + ' → ' + esc(r.recommended_alternative_id) + ')</span>');
  return '<div class="reco"><div class="reco-ic">' + icon('bulb') + '</div>' +
    '<div class="reco-main"><p class="big">Based on the current analysis, the best strategy is: <b>' + esc(r.recommended_alternative_id) + ' – ' + esc(r.recommended_alternative) + '.</b></p>' +
    '<p>It achieves the highest closeness coefficient (<b>' + f(r.closeness_coefficient, 3) + '</b>), ahead of ' + esc(r.runner_up_id) + ' – ' + esc(r.runner_up) + ' by ' + f(r.margin_over_runner_up, 3) + '.</p>' +
    '<p class="meta">' + esc(r.scope_note) + '</p></div>' +
    '<div class="rbox str"><h4>Key Strengths</h4>' + (strengths.length ? '<ul>' + strengths.map(function (s) { return '<li>' + icon('check') + '<span>' + esc(s) + '</span></li>'; }).join('') + '</ul>' : '<span class="none">No criterion where it ranks in the top two.</span>') + '</div>' +
    '<div class="rbox con"><h4>Considerations</h4>' + (cons.length ? '<ul>' + cons.map(function (s) { return '<li>' + icon('warn') + '<span>' + esc(s) + '</span></li>'; }).join('') + '</ul>' : '<span class="none">No weak criteria flagged for this alternative.</span>') + '</div>' +
    '<div class="reco-foot">' + tags.join('') + '</div></div>';
}

/* ------------------------------------------------------------------ render: problem + compare */
function renderProblem() {
  const b = S.base, w = S.cur ? S.cur.ahp.weights : null;
  $('#probAlts').innerHTML = table(['ID', 'Alternative', 'Description'], b.alternatives.map(function (a) { return tr([td('<b>' + a.id + '</b>'), td(esc(a.name)), td('<span style="text-align:left;display:block">' + esc(ALT_DESC[a.id] || '') + '</span>')]); }));
  $('#probCrit').innerHTML = table(['ID', 'Criterion', 'Unit', 'Direction', 'Weight'], b.criteria.map(function (c, j) {
    return tr([td('<b>' + c.id + '</b>'), td(esc(c.name)), td(esc(c.unit.replace('% (fraction)', '%').replace('score 1-10', 'score 1–10'))), td('<span class="tag-type ' + c.type.toLowerCase() + '">' + (c.type === 'Cost' ? 'Minimise' : 'Maximise') + '</span>'), td(w ? f(w[j], 3) : '–', 'num')]);
  }));
}
function renderCompare() {
  const b = S.base, c = S.cur;
    const changed = [];
  b.alternatives.forEach(function (a, i) { b.criteria.forEach(function (cr, j) { if (!close(b.inputs.decision_matrix[i][j], c.inputs.decision_matrix[i][j])) changed.push([a.id + ' – ' + a.name, cr.id + ' ' + cr.name, dispCell(j, b.inputs.decision_matrix[i][j]), dispCell(j, c.inputs.decision_matrix[i][j])]); }); });
  const ids = b.criteria.map(function (x) { return x.id; });
  for (let i = 0; i < 5; i++) for (let j = i + 1; j < 5; j++) if (!close(b.inputs.pairwise[i][j], c.inputs.pairwise[i][j])) changed.push(['AHP judgment', ids[i] + ' vs ' + ids[j], fmtFrac(b.inputs.pairwise[i][j]), fmtFrac(c.inputs.pairwise[i][j])]);
  const bw = b.ahp.weights, cw = c.ahp.weights;
  const bb = b.ranking_sorted[0], cb = c.ranking_sorted[0];
  $('#cmpStatus').innerHTML = changed.length
    ? '<div class="cmp-note chg"><b>' + changed.length + ' input' + (changed.length > 1 ? 's' : '') + ' modified.</b> Best alternative: ' + esc(shortAlt(bb)) + (bb.id === cb.id ? ' (unchanged)' : ' → <b>' + esc(shortAlt(cb)) + '</b>') + '. CR: ' + f(b.ahp.CR, 3) + ' → ' + f(c.ahp.CR, 3) + '.</div>'
    : '<div class="cmp-note same"><b>Current results use the baseline inputs.</b> Edit the Decision Matrix or AHP judgments on the Dashboard and press Calculate to see the differences here.</div>';
  function dl(x) { const v = x; const cls = Math.abs(v) < 5e-5 ? '' : (v > 0 ? 'pos' : 'neg'); return td((v > 0 ? '+' : '') + f(v, 3), 'num ' + cls); }
  $('#cmpWeights').innerHTML = table(['Criterion', 'Baseline', 'Current', 'Change'], b.criteria.map(function (cr, j) { return tr([td(cr.id + ' – ' + SHORT_NAME[j]), td(f(bw[j], 3), 'num'), td('<b>' + f(cw[j], 3) + '</b>', 'num'), dl(cw[j] - bw[j])]); }).concat([tr([td('CR'), td(f(b.ahp.CR, 4), 'num'), td('<b>' + f(c.ahp.CR, 4) + '</b>', 'num'), dl(c.ahp.CR - b.ahp.CR)], 'ideal')]));
  $('#cmpChart').innerHTML = barChart(b.alternatives.map(function (a, i) { return { label: a.id, values: [b.ranking[i].CC, c.ranking[i].CC] }; }), { max: 1, colors: ['#9aa8c2', '#2f66dd'], label: 'Baseline versus current closeness coefficient' }) +
    '<div class="legend"><span><i style="background:#9aa8c2"></i>Baseline</span><span><i style="background:#2f66dd"></i>Current</span></div>';
  $('#cmpRank').innerHTML = table(['Alternative', 'CC baseline', 'CC current', 'Change', 'Rank baseline', 'Rank current', 'Movement'], b.alternatives.map(function (a, i) {
    const br = b.ranking[i].rank, cr = c.ranking[i].rank, mv = br - cr;
    return tr([td(esc(shortAlt(a))), td(f(b.ranking[i].CC, 3), 'num'), td('<b>' + f(c.ranking[i].CC, 3) + '</b>', 'num'), dl(c.ranking[i].CC - b.ranking[i].CC), td(br), td('<b>' + cr + '</b>'), td(mv === 0 ? 'No change' : (mv > 0 ? 'Up ' + mv : 'Down ' + (-mv)), mv > 0 ? 'pos' : (mv < 0 ? 'neg' : ''))], cr === 1 ? 'hl' : '');
  }));
  $('#cmpChanges').innerHTML = changed.length ? table(['Input', 'Item', 'Baseline', 'Current'], changed.map(function (r) { return tr([td(esc(r[0])), td(esc(r[1])), td(esc(r[2]), 'num'), td('<b>' + esc(r[3]) + '</b>', 'num')]); })) : '<div class="empty">No inputs differ from the approved baseline.</div>';
}

/* ------------------------------------------------------------------ navigation + boot */
function setView(v) {
  S.view = v;
  $$('.view').forEach(function (s) { s.classList.toggle('active', s.id === 'view-' + v); });
  $$('.nav-item').forEach(function (b) { b.classList.toggle('active', b.dataset.view === v); });
  window.scrollTo(0, 0);
  try { history.replaceState(null, '', '#' + v); } catch (e) { /* ignore */ }
}
document.addEventListener('input', onInput);
document.addEventListener('focusout', onBlur);
document.addEventListener('keydown', onKey);
document.addEventListener('click', function (e) {
  const nav = e.target.closest('.nav-item'); if (nav) { setView(nav.dataset.view); return; }
  const rs = e.target.closest('[data-reset]'); if (rs) { reset(rs.dataset.reset); return; }
  if (e.target.closest('#calcMain, #calcTop, [data-calc]')) calculate();
});

fetch('/api/baseline').then(function (r) { if (!r.ok) throw new Error('baseline'); return r.json(); }).then(function (d) {
  S.base = d; S.cur = d; S.X = clone(d.inputs.decision_matrix); S.A = clone(d.inputs.pairwise);
  renderMatrixInputs(); renderPairwiseInputs(); renderResults(); updateStatus();
  const h = (location.hash || '').slice(1); if (h && document.getElementById('view-' + h)) setView(h);
}).catch(function () { showBanner('Could not load the baseline from the TrafficWise server. Start it with "python app.py" and reload this page.', 'err'); $('#statusChip').textContent = 'Server unavailable'; $('#statusChip').className = 'chip bad'; });
})();
