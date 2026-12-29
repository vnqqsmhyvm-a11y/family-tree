/* Leach & Caffey Family Tree — plain JS, no build step. All content comes from data.json. */
(function () {
  'use strict';

  // ---------------------------------------------------------------- utils
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const SVGNS = 'http://www.w3.org/2000/svg';
  function el(tag, attrs, html) { const e = document.createElementNS(SVGNS, tag); for (const k in (attrs || {})) e.setAttribute(k, attrs[k]); if (html != null) e.innerHTML = html; return e; }
  const pad2 = (n) => String(n).padStart(2, '0');

  let D = null;                 // data.json
  const P = {};                 // people by id
  const A = {};                 // artifacts by id
  const PL = {};                // places by id
  const EV = {};                // events by id
  const state = { view: 'tree', depth: 7, showLeads: false, selected: null, highlight: null, artMode: 'gallery', artFilter: 'All', tlMode: 'stories', placeFilter: 'all' };

  const isDark = () => document.documentElement.getAttribute('data-theme') === 'dark';
  const BRANCH_COLORS = {
    light: { leach: '#cfdcc8', caffey: '#cbd8e6', kepley: '#ecdfc4', spell: '#dcd4ea', smith: '#efd3d3', schroeder: '#cfe3e1', collateral: '#e4e2de' },
    dark: { leach: '#3f5a44', caffey: '#34495f', kepley: '#6a5732', spell: '#4a4266', smith: '#6b4248', schroeder: '#2f5654', collateral: '#34343a' }
  };
  const branchColor = (b) => (BRANCH_COLORS[isDark() ? 'dark' : 'light'][b] || BRANCH_COLORS.light.collateral);

  function confBadge(p) {
    if (p.confidence === 'verified') return '<span class="badge verified">✓ Verified</span>';
    if (p.confidence === 'probable') return '<span class="badge probable">Probable</span>';
    if (p.confidence === 'placeholder') return '<span class="badge uncertain">Unknown · placeholder</span>';
    return '<span class="badge uncertain">Unconfirmed lead</span>';
  }
  function initials(p) {
    const clean = (p.short || p.name).replace(/\(.*?\)|"[^"]*"/g, ' ').replace(/[^A-Za-z\s]/g, ' ').trim().split(/\s+/);
    if (/^Infant/.test(p.name)) return '·';
    const first = clean[0] ? clean[0][0] : '';
    const last = clean.length > 1 ? clean[clean.length - 1][0] : '';
    return (first + last).toUpperCase();
  }
  function cap(s) { return s ? s[0].toUpperCase() + s.slice(1) : s; }
  function relationLabel(p) { return p.id === 'P-MAX' ? 'Starting person' : cap(p.relation || ''); }

  // ---------------------------------------------------------------- theme
  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    try { localStorage.setItem('ft-theme', t); } catch (e) {}
    $('#themeToggle').setAttribute('aria-label', t === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
    if (state.view === 'tree') renderFan();
    if (map) setMapTiles();
  }
  $('#themeToggle').addEventListener('click', () => applyTheme(isDark() ? 'light' : 'dark'));

  // ---------------------------------------------------------------- load
  fetch('data.json', { cache: 'no-cache' }).then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then((d) => { D = d; init(); })
    .catch((err) => { const e = $('#loadError'); e.hidden = false; e.textContent = 'Could not load data.json (' + err.message + '). If you opened this file directly, serve the folder over HTTP, e.g. python3 -m http.server.'; });

  function init() {
    D.people.forEach((p) => { P[p.id] = p; });
    D.artifacts.forEach((a) => { A[a.id] = a; });
    D.places.forEach((p) => { PL[p.id] = p; });
    D.events.forEach((e) => { EV[e.id] = e; });
    bindNav();
    bindSearch();
    bindViewer();
    bindPanel();
    bindFanInteractions();
    renderLegend();
    renderArtifacts();
    renderTimeline();
    renderSummary();
    const h = (location.hash || '').replace('#', '');
    setView(['tree', 'artifacts', 'timeline', 'places', 'summary'].includes(h) ? h : 'tree');
    window.addEventListener('hashchange', () => { const v = location.hash.replace('#', ''); if (v && v !== state.view) setView(v); });
  }

  // ---------------------------------------------------------------- navigation
  function bindNav() {
    $$('#tabs button').forEach((b) => b.addEventListener('click', () => setView(b.dataset.view)));
  }
  function setView(v) {
    state.view = v;
    $$('.view').forEach((s) => { s.hidden = s.dataset.view !== v; });
    $$('#tabs button').forEach((b) => b.classList.toggle('on', b.dataset.view === v));
    if (location.hash.replace('#', '') !== v) history.replaceState(null, '', '#' + v);
    closePanel();
    closeLeads();
    renderCtx();
    if (v === 'tree') { renderFan(); }
    if (v === 'places') { initMap(); setTimeout(() => { if (map) { map.invalidateSize(); fitMap(); } }, 60); }
    if (v === 'summary') { updateRail(); }
    if (v === 'artifacts') { layoutGallery(); }
  }

  function renderCtx() {
    const c = $('#ctx');
    const v = state.view;
    if (v === 'tree') {
      c.innerHTML = '<select class="select" id="depthSel" aria-label="Generations">' + [3, 4, 5, 6, 7].map((g) => '<option value="' + g + '"' + (g === state.depth ? ' selected' : '') + '>' + g + ' generations</option>').join('') + '</select>' +
        '<button class="btn' + (state.showLeads ? ' on' : '') + '" id="leadsToggle" title="Show unconfirmed research leads">Research leads</button>' +
        '<div class="ctl"><button id="zoomOut" aria-label="Zoom out">−</button><span class="lvl" id="zoomLvl">100%</span><button id="zoomIn" aria-label="Zoom in">+</button></div>' +
        '<button class="btn" id="recenter" aria-label="Recenter">Recenter</button>';
      $('#depthSel').addEventListener('change', (e) => { state.depth = +e.target.value; renderFan(); fitFan(false); });
      $('#leadsToggle').addEventListener('click', () => { state.showLeads = !state.showLeads; renderCtx(); renderFan(); fitFan(false); renderLegend(); openLeads(); });
      $('#zoomOut').addEventListener('click', () => zoomBy(1 / 1.25));
      $('#zoomIn').addEventListener('click', () => zoomBy(1.25));
      $('#recenter').addEventListener('click', () => fitFan(true));
      updateZoomLabel();
    } else if (v === 'artifacts') {
      c.innerHTML = '<select class="select" id="artTypeSel" aria-label="Filter by type">' + ['All'].concat(ART_TYPES).map((t) => '<option' + (t === state.artFilter ? ' selected' : '') + '>' + esc(t) + '</option>').join('') + '</select>';
      $('#artTypeSel').addEventListener('change', (e) => { state.artFilter = e.target.value; renderArtifacts(); });
    } else if (v === 'places') {
      c.innerHTML = '<select class="select" id="placeSel" aria-label="Filter by years"><option value="all">All years</option><option value="1700">1700s</option><option value="1800">1800s</option><option value="1900">1900s–present</option></select>' +
        '<div class="ctl"><button id="mZoomOut" aria-label="Zoom out">−</button><button id="mFit" aria-label="Fit all places" style="font-size:12.5px">Fit</button><button id="mZoomIn" aria-label="Zoom in">+</button></div>';
      $('#placeSel').value = state.placeFilter;
      $('#placeSel').addEventListener('change', (e) => { state.placeFilter = e.target.value; closePanel(); drawPlaces(); });
      $('#mZoomOut').addEventListener('click', () => map && map.zoomOut());
      $('#mZoomIn').addEventListener('click', () => map && map.zoomIn());
      $('#mFit').addEventListener('click', () => fitMap());
    } else if (v === 'summary') {
      c.innerHTML = '<button class="btn primary" id="printBtn"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M7 8V3h10v5M7 17H5a2 2 0 0 1-2-2v-4a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2h-2M7 14h10v7H7z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>Print / Save PDF</button>';
      $('#printBtn').addEventListener('click', () => window.print());
    } else {
      c.innerHTML = '';
    }
  }

  // ---------------------------------------------------------------- TREE (fan chart)
  // Layout model: a half-disk pedigree. Ring g holds 2^(g-1) ancestor slots.
  // Slot numbering is ahnentafel, but only Max's paternal line is traced, so the
  // mother's side (slots 3, 6, 7 …) is drawn as a quiet "not traced" area.
  const fan = { k: 1, tx: 0, ty: 0, base: 1, cx: 0, cy: 0 };
  const RINGS = [0, 78, 150, 236, 322, 404, 470, 522, 566]; // outer radius per generation (index = gen)
  const INNER = 0;

  function genOf(slot) { return Math.floor(Math.log2(slot)) + 1; }
  function slotAngles(slot) {
    const g = genOf(slot), n = Math.pow(2, g - 1), i = slot - n;
    const span = Math.PI / n;
    const a0 = Math.PI - i * span;       // left edge
    return { a0: a0, a1: a0 - span, g: g };
  }
  function pt(r, a) { return [fan.cx + r * Math.cos(a), fan.cy - r * Math.sin(a)]; }
  function sector(r0, r1, a0, a1) {
    const [x0, y0] = pt(r1, a0), [x1, y1] = pt(r1, a1);
    const large = (a0 - a1) > Math.PI ? 1 : 0;
    if (r0 <= 0) { const [xa, ya] = pt(r0, a0); return 'M ' + fan.cx + ' ' + fan.cy + ' L ' + x0 + ' ' + y0 + ' A ' + r1 + ' ' + r1 + ' 0 ' + large + ' 1 ' + x1 + ' ' + y1 + ' Z'; }
    const [x2, y2] = pt(r0, a1), [x3, y3] = pt(r0, a0);
    return 'M ' + x0 + ' ' + y0 + ' A ' + r1 + ' ' + r1 + ' 0 ' + large + ' 1 ' + x1 + ' ' + y1 + ' L ' + x2 + ' ' + y2 + ' A ' + r0 + ' ' + r0 + ' 0 ' + large + ' 0 ' + x3 + ' ' + y3 + ' Z';
  }

  // Custom pedigree layout (angles in degrees, 180 = left, 0 = right).
  // Two-sided fan: the left half is Max's father's side (Robert; from Gen 3 John S. Leach's
  // side, parents unknown, and Ora Bell Caffey's side). The right half is Max's mother's side
  // (Carol Ann (Smith) Leach; from Gen 3 her father, a Smith, and her mother, a Schroeder).
  const LAYOUT = [
    { slot: 1, g: 1, a0: 180, a1: 0 },
    { slot: 3, g: 2, a0: 90, a1: 0 },
    { slot: 2, g: 2, a0: 180, a1: 90 },
    { slot: 4, g: 3, a0: 180, a1: 135 },
    { slot: 5, g: 3, a0: 135, a1: 90 },
    { slot: 8, g: 4, a0: 180, a1: 157.5, unknown: "John's parents unknown" },
    { slot: 9, g: 4, a0: 157.5, a1: 135, unknown: "John's parents unknown" },
    { slot: 10, g: 4, a0: 135, a1: 112.5 },
    { slot: 11, g: 4, a0: 112.5, a1: 90 },
    { g: 5, a0: 180, a1: 135, unknown: "Unknown", merge: true },
    { slot: 20, g: 5, a0: 135, a1: 123.75 },
    { slot: 21, g: 5, a0: 123.75, a1: 112.5 },
    { slot: 22, g: 5, a0: 112.5, a1: 101.25 },
    { slot: 23, g: 5, a0: 101.25, a1: 90 },
    { g: 6, a0: 180, a1: 135, unknown: "Unknown", merge: true },
    { slot: 40, g: 6, a0: 135, a1: 129.375 },
    { slot: 41, g: 6, a0: 129.375, a1: 123.75 },
    { slot: 42, g: 6, a0: 123.75, a1: 118.125 },
    { slot: 43, g: 6, a0: 118.125, a1: 112.5 },
    { g: 6, a0: 112.5, a1: 90, unknown: "", merge: true },
    { g: 7, a0: 180, a1: 135, unknown: "Unknown", merge: true },
    { slot: 80, g: 7, a0: 135, a1: 132.188 },
    { slot: 81, g: 7, a0: 132.188, a1: 129.375 },
    { g: 7, a0: 129.375, a1: 90, unknown: "", merge: true },
    { slot: 160, g: 8, a0: 135, a1: 133.594, lead: true },
    { slot: 161, g: 8, a0: 133.594, a1: 132.188, lead: true },
    { slot: 6, g: 3, a0: 90, a1: 45 },
    { slot: 7, g: 3, a0: 45, a1: 0 },
    { g: 4, a0: 90, a1: 67.5, unknown: "Parents of Carol's father not yet known", side: "smith" },
    { g: 4, a0: 67.5, a1: 45, unknown: "Parents of Carol's father not yet known", side: "smith" },
    { g: 4, a0: 45, a1: 22.5, unknown: "Parents of Carol's mother not yet known", side: "schroeder" },
    { g: 4, a0: 22.5, a1: 0, unknown: "Parents of Carol's mother not yet known", side: "schroeder" },
    { g: 5, a0: 90, a1: 45, unknown: "Smith line", side: "smith", merge: true },
    { g: 5, a0: 45, a1: 0, unknown: "Schroeder line", side: "schroeder", merge: true },
  ];
  const RAD = Math.PI / 180;
  function fanSlots() {
    const maxGen = state.showLeads ? Math.min(8, state.depth + 1) : state.depth;
    return LAYOUT.filter((s) => s.g <= maxGen && (!s.lead || state.showLeads)).map((s) => {
      const o = Object.assign({}, s);
      if (s.slot && !s.unknown) o.pid = s.lead ? D.fan.leadSlots[s.slot] : D.fan.slots[s.slot];
      if (s.merge) o.gEnd = Math.min(state.depth, maxGen);
      return o;
    }).filter((o) => o.pid || o.unknown !== undefined);
  }
  function shortLabel(p, g, spanDeg) {
    if (g >= 6 && spanDeg < 8) {
      const m = { 'P-WHC': 'Wm. H. Caffey', 'P-MS': 'M. Shellcoat', 'P-WSPELL': 'Wm. Spell', 'P-EDAVIS': 'Eliza Davis', 'P-JC7': 'John Caffey', 'P-MB': 'M. Buchanan' };
      return m[p.id] || p.short;
    }
    return p.short || p.name;
  }

  function renderFan() {
    if (!D) return;
    const svg = $('#fan');
    const box = $('#treeCanvas').getBoundingClientRect();
    const W = box.width, H = box.height;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    fan.cx = 0; fan.cy = 0;
    svg.innerHTML = '';
    const root = el('g', { id: 'fanRoot' });
    svg.appendChild(root);
    const labels = el('g', { class: 'fan-labels', 'pointer-events': 'none' });
    const defs = el('defs'); root.appendChild(defs); let pathId = 0;
    const slots = fanSlots();
    slots.forEach((s) => {
      const a0 = s.a0 * RAD, a1 = s.a1 * RAD;
      const r0 = s.g === 1 ? 0 : RINGS[s.g - 1];
      const r1 = s.merge ? RINGS[s.gEnd] : RINGS[s.g];
      const grp = el('g', { class: 'wedge' });
      if (!s.pid) {
        grp.classList.add('unknown');
        grp.appendChild(el('path', { d: sector(r0, r1, a0, a1) }));
        if (s.unknown) {
          const mid = (a0 + a1) / 2;
          const rr = s.g === 4 ? (r0 + RINGS[4]) / 2 : (RINGS[4] + r1) / 2;
          const [tx, ty] = pt(rr, mid);
          const t = el('text', { x: tx, y: ty, 'text-anchor': 'middle', 'dominant-baseline': 'middle', 'font-size': 11.5 });
          t.textContent = s.side ? (s.g === 4 ? 'Not yet known' : (s.gEnd > 5 ? s.unknown + ': not yet traced' : '')) : s.g === 4 ? 'Unknown' : (s.gEnd > 5 ? "John's ancestry unknown" : '');
          if (s.g === 4) { const tt = el('title'); tt.textContent = s.unknown; grp.appendChild(tt); }
          labels.appendChild(t);
        }
        root.appendChild(grp);
        return;
      }
      const p = P[s.pid];
      const conf = s.lead ? 'uncertain' : p.confidence;
      if (conf === 'probable' || conf === 'placeholder') grp.classList.add('probable');
      if (conf === 'uncertain') grp.classList.add('uncertain');
      if (state.highlight && state.highlight !== p.id) grp.classList.add('dim');
      if (state.highlight === p.id) grp.classList.add('hl');
      grp.dataset.pid = p.id;
      const path = el('path', { d: sector(r0, r1, a0, a1), fill: branchColor(p.branch) });
      if (conf === 'probable' || conf === 'uncertain' || conf === 'placeholder') path.setAttribute('fill-opacity', isDark() ? '0.62' : '0.72');
      grp.appendChild(path);

      const mid = (a0 + a1) / 2;
      const spanDeg = s.a0 - s.a1;
      const yrs = p.living ? '' : (p.years || '');
      const name = shortLabel(p, s.g, spanDeg);
      if (s.g === 1) {
        labels.appendChild(el('text', { x: 0, y: -36, 'text-anchor': 'middle', 'font-size': 13.5 }, esc(name)));
      } else if (s.g === 2) {
        const m2 = mid; const [x, y] = pt((r0 + r1) / 2, m2);
        labels.appendChild(el('text', { x: x, y: y, 'text-anchor': 'middle', 'dominant-baseline': 'middle', 'font-size': 14 }, esc(name)));
      } else if (s.g === 3 && s.slot >= 6) {
        // Carol's parents: curved labels along the ring, so longer names stay inside the wedge
        const rm = (r0 + r1) / 2 + 5;
        const id = 'fanArc' + (pathId++);
        const [sx, sy] = pt(rm, a0), [ex, ey] = pt(rm, a1);
        defs.appendChild(el('path', { id: id, d: 'M ' + sx + ' ' + sy + ' A ' + rm + ' ' + rm + ' 0 0 1 ' + ex + ' ' + ey, fill: 'none' }));
        const t = el('text', { 'font-size': 13, 'text-anchor': 'middle' });
        const tp = el('textPath', { startOffset: '50%' }, esc(name));
        tp.setAttribute('href', '#' + id);
        t.appendChild(tp);
        labels.appendChild(t);
      } else if (s.g <= 4) {
        // radial labels, reading outward
        const [x, y] = pt(r0 + 9, mid);
        const t = el('text', { 'font-size': 13, 'dominant-baseline': 'middle', 'text-anchor': 'start' }, esc(name));
        t.setAttribute('transform', 'translate(' + x + ' ' + y + ') rotate(' + (-(mid / RAD)) + ')');
        labels.appendChild(t);
      } else {
        // radial labels for the narrow outer rings
        const flip = mid < Math.PI / 2 - 0.001;
        const fs = s.g >= 7 ? 10 : s.g === 6 ? 10.5 : 12;
        const t = el('text', { 'font-size': fs, 'dominant-baseline': 'middle', 'text-anchor': flip ? 'end' : 'start' });
        const showYrs = yrs && s.g === 5;
        t.innerHTML = esc(name) + (showYrs ? ' <tspan class="years" dx="4">' + esc(yrs) + '</tspan>' : '');
        let x, y;
        if (flip) { [x, y] = pt(r1 - 9, mid); } else { [x, y] = pt(r0 + 9, mid); }
        t.setAttribute('transform', 'translate(' + x + ' ' + y + ') rotate(' + (-(mid / RAD)) + ')');
        labels.appendChild(t);
      }
      grp.addEventListener('click', (e) => { e.stopPropagation(); openPerson(p.id); });
      grp.addEventListener('mouseenter', (e) => showTip(p, e));
      grp.addEventListener('mousemove', (e) => moveTip(e));
      grp.addEventListener('mouseleave', hideTip);
      root.appendChild(grp);
    });
    root.appendChild(labels);
    const outerR = RINGS[state.showLeads ? Math.min(8, state.depth + 1) : state.depth];
    root.appendChild(el('line', { x1: -outerR, y1: 0, x2: outerR, y2: 0, stroke: 'var(--line-2)', 'stroke-width': 1 }));
    applyFanTransform();
    if (!fan.fitted) fitFan(false);
  }

  function applyFanTransform() {
    const root = $('#fanRoot');
    if (root) root.setAttribute('transform', 'translate(' + fan.tx + ' ' + fan.ty + ') scale(' + fan.k + ')');
    updateZoomLabel();
  }
  function updateZoomLabel() { const z = $('#zoomLvl'); if (z) z.textContent = Math.round((fan.k / fan.base) * 100) + '%'; }
  function fitFan(animate) {
    const box = $('#treeCanvas').getBoundingClientRect();
    const W = box.width, H = box.height;
    const outer = RINGS[state.showLeads ? Math.min(8, state.depth + 1) : state.depth] + 14;
    const panelOpen = $('#panel').classList.contains('open') && W > 820;
    const availW = W - (panelOpen ? 440 : 0);
    const narrow = W <= 820;
    const k = Math.min((availW - (narrow ? 16 : 250)) / (outer * 2), (H - (narrow ? 60 : 70)) / outer);
    fan.base = k; fan.k = k;
    fan.tx = (narrow ? 0 : 110) + availW / 2 - (narrow ? 0 : 0);
    if (!narrow) fan.tx = 110 + (availW - 110) / 2;
    fan.ty = H - (narrow ? 8 : 18);
    fan.fitted = true;
    applyFanTransform();
  }
  function zoomBy(f, cx, cy) {
    const box = $('#treeCanvas').getBoundingClientRect();
    cx = cx == null ? box.width / 2 : cx; cy = cy == null ? box.height / 2 : cy;
    const nk = Math.max(fan.base * 0.5, Math.min(fan.base * 5, fan.k * f));
    const ratio = nk / fan.k;
    fan.tx = cx - (cx - fan.tx) * ratio;
    fan.ty = cy - (cy - fan.ty) * ratio;
    fan.k = nk;
    applyFanTransform();
  }
  function bindFanInteractions() {
    const c = $('#treeCanvas');
    let dragging = false, sx = 0, sy = 0, ox = 0, oy = 0, moved = false;
    const pointers = new Map(); let pinchDist = 0;
    c.addEventListener('pointerdown', (e) => {
      pointers.set(e.pointerId, e);
      if (pointers.size === 2) { const [a, b] = [...pointers.values()]; pinchDist = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); }
      dragging = true; moved = false; sx = e.clientX; sy = e.clientY; ox = fan.tx; oy = fan.ty; c.classList.add('drag');
    });
    c.addEventListener('pointermove', (e) => {
      if (pointers.has(e.pointerId)) pointers.set(e.pointerId, e);
      if (pointers.size === 2) {
        const [a, b] = [...pointers.values()];
        const d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
        if (pinchDist) { const r = c.getBoundingClientRect(); zoomBy(d / pinchDist, (a.clientX + b.clientX) / 2 - r.left, (a.clientY + b.clientY) / 2 - r.top); }
        pinchDist = d; return;
      }
      if (!dragging) return;
      const dx = e.clientX - sx, dy = e.clientY - sy;
      if (Math.abs(dx) + Math.abs(dy) > 3) moved = true;
      fan.tx = ox + dx; fan.ty = oy + dy; applyFanTransform();
    });
    const up = (e) => { pointers.delete(e.pointerId); if (pointers.size < 2) pinchDist = 0; dragging = false; c.classList.remove('drag'); };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up); c.addEventListener('pointerleave', up);
    c.addEventListener('wheel', (e) => { e.preventDefault(); const r = c.getBoundingClientRect(); zoomBy(e.deltaY < 0 ? 1.12 : 1 / 1.12, e.clientX - r.left, e.clientY - r.top); }, { passive: false });
    c.addEventListener('click', (e) => { if (!moved && !e.target.closest('.wedge')) { /* click empty space */ } });
    window.addEventListener('resize', () => { if (state.view === 'tree') { renderFan(); fitFan(false); } if (state.view === 'artifacts') layoutGallery(); if (map) map.invalidateSize(); });
  }
  function showTip(p, e) {
    const t = $('#fanTip');
    const yrs = p.living ? '' : (p.years || '');
    t.innerHTML = '<b>' + esc(p.name) + (yrs ? ' <span style="font-weight:400">' + esc(yrs) + '</span>' : '') + '</b><span>' + esc(relationLabel(p)) + (p.confidence !== 'verified' ? ' · ' + (p.confidence === 'probable' ? 'Probable' : p.confidence === 'placeholder' ? 'Unknown placeholder' : 'Unconfirmed lead') : '') + '</span>';
    t.hidden = false; moveTip(e);
  }
  function moveTip(e) { const t = $('#fanTip'); const r = $('#treeCanvas').getBoundingClientRect(); t.style.left = Math.min(e.clientX - r.left + 14, r.width - 270) + 'px'; t.style.top = (e.clientY - r.top + 16) + 'px'; }
  function hideTip() { $('#fanTip').hidden = true; }

  function renderLegend() {
    if (!D) return;
    const L = $('#fanLegend');
    const items = [['leach', 'Leach'], ['caffey', 'Caffey'], ['kepley', 'Kepley'], ['spell', 'Spell / Buchanan'], ['smith', "Smith (Carol's father)"], ['schroeder', "Schroeder (Carol's mother)"]];
    L.innerHTML = items.map(([k, n]) => '<div class="lg"><i style="background:' + branchColor(k) + '"></i>' + n + '</div>').join('') +
      '<div class="sep"></div><div class="lg"><i class="dash"></i>Probable link</div>' +
      (state.showLeads ? '<div class="lg"><i class="dash" style="border-style:dotted"></i>Unconfirmed lead</div>' : '');
  }

  // ---------------------------------------------------------------- PANEL
  function bindPanel() {
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (!$('#viewer').hidden) return closeViewer();
        if (!$('#searchModal').hidden) return closeSearch();
        if (!$('#leadsPop').hidden) return closeLeads();
        closePanel();
      }
    });
  }
  function openPanel(html) {
    const p = $('#panel');
    p.innerHTML = '<button class="panel-close" aria-label="Close panel">✕</button><div class="panel-inner">' + html + '</div>';
    p.classList.add('open'); p.setAttribute('aria-hidden', 'false');
    $('.panel-close', p).addEventListener('click', closePanel);
    $('.panel-inner', p).scrollTop = 0;
  }
  function closePanel() {
    const p = $('#panel');
    const was = p.classList.contains('open');
    p.classList.remove('open'); p.setAttribute('aria-hidden', 'true');
    state.selected = null;
    $$('.wedge.sel').forEach((w) => w.classList.remove('sel'));
    if (was && state.view === 'tree' && window.innerWidth > 820 && fan.shifted) { fan.tx += fan.shifted; fan.shifted = 0; applyFanTransform(); }
  }

  function pathToMax(id) {
    // shortest chain from Max down to id through parent links
    const prev = {}; const q = ['P-MAX']; const seen = new Set(['P-MAX']);
    while (q.length) {
      const cur = q.shift();
      if (cur === id) break;
      const p = P[cur];
      const next = [].concat(p.parents || [], p.children || [], p.spouses || [], p.siblings || [], p.halfSiblings || []);
      next.forEach((n) => { if (P[n] && !seen.has(n)) { seen.add(n); prev[n] = cur; q.push(n); } });
    }
    if (id !== 'P-MAX' && !prev[id]) return [id];
    const chain = [id]; let c = id;
    while (prev[c]) { c = prev[c]; chain.unshift(c); }
    return chain;
  }

  const EV_ICON = { birth: '✦', death: '✝', marriage: '⚭', migration: '➜', travel: '✈', military: '★', other: '•' };

  function personArtifacts(id) { return D.artifacts.filter((a) => (a.people || []).includes(id)); }

  function famCard(id, label) {
    const p = P[id]; if (!p) return '';
    const yrs = p.living ? '' : (p.years || '');
    return '<button class="fam-card" data-person="' + esc(id) + '"><span class="avatar" style="background:' + branchColor(p.branch) + '">' + esc(initials(p)) + '</span><span><span class="n">' + esc(p.name) + '</span><br><span class="m">' + esc(label) + (yrs ? ' · ' + esc(yrs) : '') + (p.confidence === 'uncertain' ? ' · Unconfirmed lead' : p.confidence === 'probable' ? ' · Probable' : p.confidence === 'placeholder' ? ' · Unknown placeholder' : '') + '</span></span></button>';
  }

  function openPerson(id, tab) {
    const p = P[id]; if (!p) return;
    if (state.view !== 'tree' && state.view !== 'places') { /* keep */ }
    state.selected = id;
    const yrs = p.living ? '' : (p.years || '');
    let html = '<div class="p-head"><div class="avatar" style="background:' + branchColor(p.branch) + '">' + esc(initials(p)) + '</div><div>' +
      '<h2 class="p-name">' + esc(p.name) + '</h2>' +
      '<div class="p-rel">' + esc(relationLabel(p)) + '</div>' +
      (yrs ? '<div class="p-years">' + esc(yrs) + '</div>' : '') +
      '<div class="badges">' + confBadge(p) + (p.living ? '<span class="badge living">Living · name only</span>' : '') + '</div></div></div>';
    const inFan = Object.values(D.fan.slots).includes(id) || Object.values(D.fan.leadSlots).includes(id);
    html += '<div class="p-actions">' + (inFan ? '<button class="btn" id="hlBtn">' + (state.highlight === id ? 'Clear highlight' : 'Highlight in tree') + '</button>' : '') + '</div>';
    html += '<div class="ptabs" role="tablist"><button data-tab="story" class="on">Story</button><button data-tab="family">Family</button><button data-tab="sources">Sources</button><button data-tab="notes">Notes</button></div>';
    html += '<div class="ptab" id="tab-story">' + storyTab(p) + '</div><div class="ptab" id="tab-family" hidden>' + familyTab(p) + '</div><div class="ptab" id="tab-sources" hidden>' + sourcesTab(p) + '</div><div class="ptab" id="tab-notes" hidden>' + notesTab(p) + '</div>';
    openPanel(html);
    const inner = $('#panelInner');
    $$('.ptabs button', inner).forEach((b) => b.addEventListener('click', () => {
      $$('.ptabs button', inner).forEach((x) => x.classList.toggle('on', x === b));
      $$('.ptab', inner).forEach((t) => { t.hidden = t.id !== 'tab-' + b.dataset.tab; });
    }));
    if (tab) { const b = $('.ptabs button[data-tab="' + tab + '"]', inner); if (b) b.click(); }
    const hl = $('#hlBtn', inner);
    if (hl) hl.addEventListener('click', () => {
      state.highlight = state.highlight === id ? null : id;
      if (state.view !== 'tree') setView('tree');
      if (Object.values(D.fan.leadSlots).includes(id) && !state.showLeads) { state.showLeads = true; renderLegend(); }
      renderCtx(); renderFan(); openPerson(id);
    });
    wireLinks(inner);
    if (state.view === 'tree') {
      $$('.wedge').forEach((w) => w.classList.toggle('sel', w.dataset.pid === id));
      if (window.innerWidth > 820 && !fan.shifted) { fan.shifted = 215; fan.tx -= 215; applyFanTransform(); }
    }
  }

  function wireLinks(root) {
    $$('[data-person]', root).forEach((b) => b.addEventListener('click', (e) => { e.stopPropagation(); openPerson(b.dataset.person); }));
    $$('[data-artifact]', root).forEach((b) => b.addEventListener('click', (e) => { e.stopPropagation(); openViewer(b.dataset.artifact); }));
    $$('[data-place]', root).forEach((b) => b.addEventListener('click', (e) => { e.stopPropagation(); if (state.view !== 'places') setView('places'); setTimeout(() => openPlace(b.dataset.place), 80); }));
  }

  function storyTab(p) {
    let h = '';
    const chain = pathToMax(p.id);
    h += '<div class="path">' + chain.map((c, i) => (i ? '<span class="arr">→</span>' : '') + '<button data-person="' + c + '">' + esc(P[c].short || P[c].name) + '</button>').join('') + '</div>';
    h += '<div class="bio">' + esc(p.bio || '') + '</div>';
    if (p.living) h += '<p class="muted" style="font-size:12.5px">Living relative: shown by name and family relationship only.</p>';
    const arts = personArtifacts(p.id);
    if (arts.length) {
      h += '<div class="sec-title">Records &amp; artifacts</div><div class="art-row">' + arts.map((a) => '<button class="art-mini" data-artifact="' + a.id + '"><div class="t">' + esc(a.type) + (a.year ? ' · ' + esc(a.year) : '') + '</div><div class="n">' + esc(a.title) + '</div></button>').join('') + '</div>';
    }
    const evs = (p.events || []).map((e) => EV[e]).filter(Boolean);
    const facts = [];
    if (!p.living) {
      if (p.birth && (p.birth.date || p.birth.place)) facts.push({ icon: 'birth', d: p.birth.date, t: 'Born', pl: p.birth.place });
      (p.marriages || []).forEach((m) => facts.push({ icon: 'marriage', d: m.date, t: 'Married ' + (m.spouse || ''), pl: m.place }));
      if (p.death && (p.death.date || p.death.place)) facts.push({ icon: 'death', d: p.death.date, t: 'Died', pl: p.death.place, note: p.death.note });
      if (p.burial) facts.push({ icon: 'other', d: '', t: 'Buried', pl: p.burial });
    }
    const extra = evs.filter((e) => !['birth', 'death', 'marriage'].includes(e.type));
    if (facts.length || extra.length) {
      h += '<div class="sec-title">Life events</div><ul class="life">';
      facts.forEach((f) => { h += '<li><span class="ic">' + EV_ICON[f.icon] + '</span><div>' + (f.d ? '<div class="d">' + esc(f.d) + '</div>' : '') + '<div class="x">' + esc(f.t) + '</div>' + (f.pl ? '<div class="pl">' + esc(f.pl) + '</div>' : '') + (f.note ? '<div class="pl">' + esc(f.note) + '</div>' : '') + '</div></li>'; });
      extra.forEach((e) => { h += '<li><span class="ic">' + (EV_ICON[e.type] || '•') + '</span><div><div class="d">' + esc(e.date) + '</div><div class="x">' + esc(e.description) + '</div>' + (e.place ? '<div class="pl">' + esc(e.place) + '</div>' : '') + '</div></li>'; });
      (p.migration || []).forEach((m) => { if (!extra.some((e) => e.type === 'migration')) h += '<li><span class="ic">➜</span><div><div class="x">' + esc(m) + '</div></div></li>'; });
      h += '</ul>';
    }
    if (!p.living && p.military && !extra.some((e) => e.type === 'military')) h += '<div class="sec-title">Military</div><div class="note">' + esc(p.military) + '</div>';
    if (!p.living && p.occupation) h += '<div class="sec-title">Occupation</div><div class="note">' + esc(p.occupation) + '</div>';
    return h;
  }

  function familyTab(p) {
    let h = '';
    const grp = (title, ids, label) => { if (!ids || !ids.length) return; h += '<div class="sec-title">' + title + '</div><div class="fam-group">' + ids.map((i) => famCard(i, typeof label === 'function' ? label(i) : label)).join('') + '</div>'; };
    grp('Parents', p.parents, (i) => (P[i].name.includes('(') && /Smith/.test(P[i].name)) ? 'Mother' : 'Parent');
    if (p.id === 'P-MAX' || p.id === 'P-JENNIFER') { /* labels fine */ }
    grp('Spouse(s)', p.spouses, 'Spouse');
    if (p.spouseNames && p.spouseNames.length) { h += '<div class="sec-title">Spouse</div>' + p.spouseNames.map((n) => '<div class="fam-card static"><span class="avatar" style="background:var(--b-collateral)">' + esc(n.split(' ').map((w) => w[0]).slice(0, 2).join('')) + '</span><span><span class="n">' + esc(n) + '</span><br><span class="m">Spouse</span></span></div>').join(''); }
    grp('Siblings', p.siblings, 'Sibling');
    grp('Half-siblings', p.halfSiblings, 'Half-sibling');
    grp('Children', p.children, 'Child');
    if (p.id === 'P-JOHN') h += '<div class="sec-title">Parents</div><div class="note lead"><b class="lbl">Unknown</b>No record read so far names John\'s parents. See the Notes tab for an unconfirmed lead.</div>';
    if (!h) h = '<p class="muted">No other family links recorded.</p>';
    return h;
  }

  function sourcesTab(p) {
    const ids = (p.sources || []).filter((s) => A[s]);
    if (!ids.length) return '<p class="muted">No sources recorded.</p>';
    return ids.map((s) => { const a = A[s]; return '<button class="src-item" data-artifact="' + s + '"><div class="t">' + esc(a.type) + (a.lead ? ' · related to an unconfirmed lead' : '') + '</div><div class="n">' + esc(a.title) + '</div>' + (a.excerpt ? '<div class="e">“' + esc(a.excerpt) + '”</div>' : '') + '</button>'; }).join('');
  }

  function notesTab(p) {
    let h = '';
    (p.notes || []).forEach((n) => { h += '<div class="note">' + esc(n) + '</div>'; });
    if (p.id === 'P-AJ') { /* discrepancy in death.note already */ }
    const related = D.leads.filter((l) => leadRelates(l, p.id));
    related.forEach((l) => { h += leadHtml(l); });
    if ((p.questions || []).length) { h += '<div class="sec-title">Open questions for the family</div>' + p.questions.map((q) => '<div class="note">' + esc(q) + '</div>').join(''); }
    h += '<div class="sec-title">Family records</div><div class="note future">Scanned paper records, photos and family stories will be attached here after Christmas.</div>';
    return h;
  }
  function leadRelates(l, id) {
    const map = { 'U-FO': ['P-JOHN', 'P-ORA'], 'U-CAFFEY-DEEP': ['P-JC7', 'P-JC8', 'P-MC', 'P-JC10', 'P-SOPHIA', 'P-SE'], 'U-AJ-DEATH': ['P-AJ'], 'U-JOHNNY-1934': ['P-JOHN'], 'U-NOT-SAME': ['P-JOHN'] };
    return (map[l.id] || []).includes(id);
  }
  function leadHtml(l) {
    let h = '<div class="note lead"><b class="lbl">' + (l.confidence === 'different people' ? 'Not the same person' : l.confidence === 'unresolved' ? 'Unresolved discrepancy' : 'Unconfirmed lead') + '</b><b>' + esc(l.title) + '</b>';
    if (l.detail) h += '<div>' + esc(l.detail) + '</div>';
    if (l.evidence_for) h += '<div style="margin-top:6px"><i>For:</i><ul>' + l.evidence_for.map((x) => '<li>' + esc(x) + '</li>').join('') + '</ul></div>';
    if (l.evidence_against_or_missing) h += '<div><i>Against / missing:</i><ul>' + l.evidence_against_or_missing.map((x) => '<li>' + esc(x) + '</li>').join('') + '</ul></div>';
    if (l.next_steps) h += '<div><i>Next steps:</i> ' + esc(l.next_steps.join('; ')) + '</div>';
    if (l.sources && l.sources.length) h += '<div class="pills" style="margin-top:6px">' + l.sources.filter((s) => A[s]).map((s) => '<button class="pill-src" data-artifact="' + s + '">' + esc(A[s].title) + '</button>').join('') + '</div>';
    return h + '</div>';
  }

  // Research leads popover (tree view)
  const leadsPop = document.createElement('div'); leadsPop.className = 'leads-pop'; leadsPop.id = 'leadsPop'; leadsPop.hidden = true; document.body.appendChild(leadsPop);
  function openLeads() {
    if (!state.showLeads) return closeLeads();
    leadsPop.innerHTML = '<button class="panel-close" aria-label="Close">✕</button><h3>Research Leads</h3><p class="muted" style="font-size:12.5px;margin-top:-4px">Unconfirmed leads are kept separate from the proven tree. The dotted outer ring on the chart shows the unconfirmed 8th-generation Caffey lead.</p>' + D.leads.map(leadHtml).join('');
    leadsPop.hidden = false;
    $('.panel-close', leadsPop).addEventListener('click', () => { closeLeads(); });
    wireLinks(leadsPop);
  }
  function closeLeads() { leadsPop.hidden = true; }

  // ---------------------------------------------------------------- ARTIFACTS
  const ART_TYPES = ['Obituary', 'Cemetery', 'Marriage', 'RootsWeb/Genealogy', 'Personal Note', 'Historical'];
  function filteredArtifacts() { return D.artifacts.filter((a) => state.artFilter === 'All' || a.type === state.artFilter); }
  function renderArtifacts() {
    const list = filteredArtifacts();
    $('#artCount').textContent = list.length + ' document' + (list.length === 1 ? '' : 's');
    const gal = $('#artGallery');
    gal.innerHTML = list.map((a, i) => '<button class="g-card' + (a.lead ? ' lead' : '') + '" data-artifact="' + a.id + '" data-i="' + i + '">' + (a.lead ? '<span class="leadtag">Unconfirmed lead</span>' : '') +
      '<div class="top"><span class="doc-badge">' + esc(a.type) + '</span><span class="yr">' + esc(a.year || '') + '</span></div><h3>' + esc(a.title) + '</h3><p>' + esc(a.excerpt || '') + '</p></button>').join('');
    $('#artFilters').innerHTML = ['All'].concat(ART_TYPES).map((t) => '<button class="chip' + (t === state.artFilter ? ' on' : '') + '" data-t="' + esc(t) + '">' + esc(t) + '</button>').join('');
    $$('#artFilters .chip').forEach((b) => b.addEventListener('click', () => { state.artFilter = b.dataset.t; renderArtifacts(); renderCtx(); }));
    $('#artIndexGrid').innerHTML = list.map((a) => '<button class="i-card" data-artifact="' + a.id + '"><div class="top"><span class="doc-badge">' + esc(a.type) + '</span>' + (a.lead ? '<span class="badge uncertain">Unconfirmed lead</span>' : '') + '</div><h3>' + esc(a.title) + '</h3><p>' + esc(a.excerpt || '') + '</p><div class="meta">' + esc([a.date, a.place].filter(Boolean).join(' · ')) + '</div></button>').join('');
    $$('[data-artifact]', $('#view-artifacts')).forEach((b) => b.addEventListener('click', () => openViewer(b.dataset.artifact)));
    setArtMode(state.artMode);
  }
  function setArtMode(m) {
    state.artMode = m;
    $$('#artSeg button').forEach((b) => b.classList.toggle('on', b.dataset.mode === m));
    $('#artGallery').hidden = m !== 'gallery';
    $('#artIndex').hidden = m !== 'index';
    if (m === 'gallery') layoutGallery();
  }
  // deterministic pseudo-random for stable scatter
  function rnd(seed) { let x = Math.sin(seed * 9301 + 49297) * 233280; return x - Math.floor(x); }
  function layoutGallery() {
    const gal = $('#artGallery'); if (!gal || gal.hidden) return;
    const cards = $$('.g-card', gal);
    const W = gal.clientWidth;
    const narrow = W < 820;
    const cw = narrow ? 200 : 236, ch = narrow ? 190 : 200;
    const gapX = narrow ? 14 : 26, gapY = narrow ? 18 : 30;
    const cols = Math.max(1, Math.floor((W - 40) / (cw + gapX)));
    const totalW = cols * cw + (cols - 1) * gapX;
    const offX = (W - totalW) / 2;
    cards.forEach((c, i) => {
      const col = i % cols, row = Math.floor(i / cols);
      const jx = (rnd(i + 1) - 0.5) * (narrow ? 8 : 22), jy = (rnd(i + 50) - 0.5) * (narrow ? 8 : 20);
      const rot = (rnd(i + 100) - 0.5) * 7;
      c.style.left = (offX + col * (cw + gapX) + jx) + 'px';
      c.style.top = (14 + row * (ch + gapY) + jy) + 'px';
      c.style.width = cw + 'px';
      c.style.minHeight = ch - 20 + 'px';
      c.style.transform = 'rotate(' + rot.toFixed(2) + 'deg)';
      c.style.zIndex = String(i + 1);
    });
    // Resolve overlaps: cards vary in height, so push each card below the ones above it in the same column.
    const placed = [];
    cards.forEach((c) => {
      const left = parseFloat(c.style.left), w = c.offsetWidth;
      let top = parseFloat(c.style.top);
      placed.forEach((q) => {
        if (left < q.right + 6 && left + w > q.left - 6 && top < q.bottom + gapY && top + c.offsetHeight > q.top) top = Math.max(top, q.bottom + gapY);
      });
      c.style.top = top + 'px';
      placed.push({ left, right: left + w, top, bottom: top + c.offsetHeight });
    });
    const maxB = placed.reduce((m, q) => Math.max(m, q.bottom), 0);
    gal.style.height = (maxB + 50) + 'px';
  }
  $$('#artSeg button').forEach((b) => b.addEventListener('click', () => setArtMode(b.dataset.mode)));

  // ---------------------------------------------------------------- VIEWER
  let vList = [], vIdx = 0, vSide = null, docZoom = 1;
  function bindViewer() {
    $('#viewerClose').addEventListener('click', closeViewer);
    $('#viewerPrev').addEventListener('click', () => stepViewer(-1));
    $('#viewerNext').addEventListener('click', () => stepViewer(1));
    $('#viewerInfo').addEventListener('click', () => toggleSide('info'));
    $('#viewerText').addEventListener('click', () => toggleSide('text'));
    $('#docZoomIn').addEventListener('click', () => setDocZoom(docZoom + 0.15));
    $('#docZoomOut').addEventListener('click', () => setDocZoom(docZoom - 0.15));
    document.addEventListener('keydown', (e) => {
      if ($('#viewer').hidden) return;
      if (e.key === 'ArrowLeft') stepViewer(-1);
      if (e.key === 'ArrowRight') stepViewer(1);
    });
  }
  function setDocZoom(z) { docZoom = Math.max(0.6, Math.min(2.2, z)); $('#viewerDoc').style.transform = 'scale(' + docZoom + ')'; $('#docZoomLvl').textContent = Math.round(docZoom * 100) + '%'; }
  function openViewer(id) {
    vList = filteredArtifacts().map((a) => a.id);
    if (!vList.includes(id)) vList = D.artifacts.map((a) => a.id);
    vIdx = Math.max(0, vList.indexOf(id));
    vSide = null; setDocZoom(1);
    $('#viewer').hidden = false;
    renderViewer();
  }
  function closeViewer() { $('#viewer').hidden = true; }
  function stepViewer(d) { vIdx = (vIdx + d + vList.length) % vList.length; setDocZoom(1); renderViewer(); }
  function renderViewer() {
    const a = A[vList[vIdx]];
    $('#viewerCounter').textContent = pad2(vIdx + 1) + ' / ' + pad2(vList.length);
    const people = (a.people || []).filter((p) => P[p]);
    $('#viewerDoc').innerHTML = '<div class="top"><span class="doc-badge">' + esc(a.type) + '</span>' + (a.lead ? '<span class="badge uncertain">Unconfirmed lead</span>' : '<span class="yr" style="font-family:var(--serif)">' + esc(a.year || '') + '</span>') + '</div>' +
      '<h2>' + esc(a.title) + '</h2><div class="meta">' + [a.date, a.place].filter(Boolean).map((x) => '<span>' + esc(x) + '</span>').join('') + '</div>' +
      (a.image ? '<img src="' + esc(a.image) + '" alt="' + esc(a.title) + '">' : '') +
      (a.excerpt ? '<blockquote>“' + esc(a.excerpt) + '”</blockquote>' : '') +
      (people.length ? '<div class="tags">' + people.map((p) => '<button class="tag" data-person="' + p + '"><span class="dot" style="background:' + branchColor(P[p].branch) + ';filter:saturate(1.6)"></span>' + esc(P[p].name) + '</button>').join('') + '</div>' : '') +
      (a.url ? '<a class="ext" href="' + esc(a.url) + '" target="_blank" rel="noopener">Open original source ↗</a>' : '');
    $$('#viewerDoc [data-person]').forEach((b) => b.addEventListener('click', () => { closeViewer(); openPerson(b.dataset.person); }));
    renderSide(a);
  }
  function toggleSide(which) { vSide = vSide === which ? null : which; renderSide(A[vList[vIdx]]); }
  function renderSide(a) {
    const s = $('#viewerSide');
    $('#viewerInfo').setAttribute('aria-pressed', String(vSide === 'info'));
    $('#viewerText').setAttribute('aria-pressed', String(vSide === 'text'));
    $('.viewer-body').classList.toggle('side-open', !!vSide);
    if (!vSide) { s.hidden = true; return; }
    s.hidden = false;
    if (vSide === 'info') {
      const people = (a.people || []).filter((p) => P[p]);
      s.innerHTML = '<h4>Info</h4><dl><dt>Type</dt><dd>' + esc(a.sourceType || a.type) + '</dd><dt>Date</dt><dd>' + esc(a.date || '—') + '</dd><dt>Place</dt><dd>' + esc(a.place || '—') + '</dd><dt>Record ID</dt><dd>' + esc(a.id) + '</dd>' +
        (a.url ? '<dt>Source</dt><dd><a href="' + esc(a.url) + '" target="_blank" rel="noopener" style="text-decoration:underline">Original ↗</a></dd>' : '') +
        (a.archive ? '<dt>Archive</dt><dd><a href="' + esc(a.archive) + '" target="_blank" rel="noopener" style="text-decoration:underline">Archived copy ↗</a></dd>' : '') + '</dl>' +
        '<h4>People tagged</h4><div>' + (people.length ? people.map((p) => '<button class="tag" data-person="' + p + '">' + esc(P[p].name) + '</button>').join('') : '<span style="color:#9a9aa2">None tagged</span>') + '</div>' +
        '<h4 style="margin-top:18px">Provenance</h4><div style="font-size:13.5px">' + esc(a.provenance || '') + (a.lead ? ' This document relates to an unconfirmed research lead.' : '') + '</div>';
    } else {
      s.innerHTML = '<h4>Parsed Text</h4><pre>' + esc(a.text || a.excerpt || 'No transcription available.') + '</pre>';
    }
    $$('[data-person]', s).forEach((b) => b.addEventListener('click', () => { closeViewer(); openPerson(b.dataset.person); }));
  }

  // ---------------------------------------------------------------- TIMELINE
  $$('#tlSeg button').forEach((b) => b.addEventListener('click', () => { state.tlMode = b.dataset.mode; renderTimeline(); }));
  function yearOf(s) { const m = String(s).match(/\d{4}/); return m ? m[0] : ''; }
  function personPills(ids) { return (ids || []).filter((i) => P[i]).map((i) => '<button class="tag" data-person="' + i + '"><span class="dot" style="background:' + branchColor(P[i].branch) + ';filter:saturate(1.5) brightness(.9)"></span>' + esc(P[i].short || P[i].name) + '</button>').join(''); }
  function placePills(ids) { return (ids || []).filter((i) => PL[i]).map((i) => '<button class="tag pill-place" data-place="' + i + '">⌖ ' + esc(PL[i].short || PL[i].name) + '</button>').join(''); }
  function srcChips(ids) { return (ids || []).filter((i) => A[i]).map((i) => '<button class="pill-src" data-artifact="' + i + '">' + esc(A[i].title) + '</button>').join(''); }
  function renderTimeline() {
    $$('#tlSeg button').forEach((b) => b.classList.toggle('on', b.dataset.mode === state.tlMode));
    const T = $('#timeline');
    let rows = [];
    if (state.tlMode === 'stories') {
      rows = D.stories.map((s) => ({ year: s.year, html: '<div class="tl-card"><h3>' + esc(s.title) + '</h3><p>' + esc(s.text) + '</p><div class="pills">' + personPills(s.people) + placePills(s.places) + srcChips(s.sources) + '</div></div>' }));
    } else {
      rows = D.events.map((e) => ({ year: yearOf(e.date) || yearOf(e.sort), html: '<div class="tl-card event"><div class="tl-date">' + esc(e.date) + ' · ' + esc(cap(e.type)) + (e.confidence && e.confidence !== 'verified' ? ' · ' + esc(cap(String(e.confidence))) : '') + '</div><h3>' + esc(e.description) + '</h3>' + (e.place ? '<p>' + esc(e.place) + '</p>' : '') + '<div class="pills">' + personPills(e.people) + (e.placeId ? placePills([e.placeId]) : '') + srcChips(e.sources) + '</div></div>' }));
    }
    T.innerHTML = rows.map((r) => '<div class="tl-row"><div class="tl-year">' + esc(r.year) + '</div><div class="tl-rail"><i></i></div><div>' + r.html + '</div></div>').join('');
    wireLinks(T);
  }

  // ---------------------------------------------------------------- PLACES
  let map = null, tileLayer = null, placeLayer = null, tileErrors = 0;
  // Esri Canvas basemaps (key-free, minimalist gray). CARTO basemaps now stamp "API KEY REQUIRED" on tiles.
  const TILES = {
    light: 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
    dark: 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}'
  };
  const TILE_ATTR = 'Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ';
  function setMapTiles() {
    if (!map || !window.L) return;
    if (tileLayer) map.removeLayer(tileLayer);
    tileErrors = 0;
    tileLayer = L.tileLayer(TILES[isDark() ? 'dark' : 'light'], { attribution: TILE_ATTR, maxZoom: 16 });
    tileLayer.on('tileerror', () => { tileErrors++; if (tileErrors > 6) $('#map').classList.add('tiles-failed'); });
    tileLayer.addTo(map);
  }
  function initMap() {
    if (map || !window.L) { if (!window.L) $('#mapFallback').hidden = false; return; }
    map = L.map('map', { zoomControl: false, worldCopyJump: false, minZoom: 2, attributionControl: true });
    setMapTiles();
    placeLayer = L.layerGroup().addTo(map);
    fitMap();
    map.on('zoomend moveend', drawPlaces);
  }
  function fitMap() {
    if (!map) return;
    const pts = visiblePlaces().filter((p) => p.region !== 'South America').map((p) => [p.lat, p.lon]);
    if (pts.length) map.fitBounds(L.latLngBounds(pts), { padding: [60, 60] });
  }
  function yearNum(s) { const m = String(s || '').match(/\d{3,4}/); return m ? +m[0] : null; }
  function personYears(pid) {
    const p = P[pid]; if (!p || p.living) return [];
    return [yearNum(p.birth && p.birth.date), yearNum(p.death && p.death.date)].filter(Boolean);
  }
  function placeData(pl) {
    const people = (pl.people || []).filter((id) => P[id] && P[id].inMainTree !== false || (P[id] && state.showLeads));
    const events = D.events.filter((e) => e.placeId === pl.id);
    const years = [];
    people.forEach((id) => years.push(...personYears(id)));
    events.forEach((e) => { const y = yearNum(e.sort); if (y) years.push(y); });
    return { people, events, years, min: years.length ? Math.min(...years) : null, max: years.length ? Math.max(...years) : null };
  }
  function visiblePlaces() {
    return D.places.filter((pl) => {
      if (pl.lead && !state.showLeads) return false;
      const f = state.placeFilter;
      if (f === 'all') return true;
      const d = placeData(pl);
      if (!d.years.length) return false;
      if (f === '1700') return d.years.some((y) => y >= 1700 && y < 1800);
      if (f === '1800') return d.years.some((y) => y >= 1800 && y < 1900);
      if (f === '1900') return d.years.some((y) => y >= 1900);
      return true;
    });
  }
  function drawPlaces() {
    if (!map || !placeLayer) return;
    placeLayer.clearLayers();
    const pts = visiblePlaces().map((pl) => ({ pl, xy: map.latLngToLayerPoint([pl.lat, pl.lon]), d: placeData(pl) }));
    // greedy clustering in pixel space
    const R = 46;
    const clusters = [];
    pts.forEach((p) => {
      let c = clusters.find((c) => c.items.length && Math.hypot(c.x - p.xy.x, c.y - p.xy.y) < R);
      if (c) { c.items.push(p); c.x = c.items.reduce((s, i) => s + i.xy.x, 0) / c.items.length; c.y = c.items.reduce((s, i) => s + i.xy.y, 0) / c.items.length; }
      else clusters.push({ x: p.xy.x, y: p.xy.y, items: [p] });
    });
    clusters.forEach((c) => {
      const count = c.items.reduce((s, i) => s + Math.max(1, i.d.people.length), 0);
      const size = Math.max(30, Math.min(54, 26 + count * 2));
      if (c.items.length === 1) {
        const it = c.items[0];
        const n = it.d.people.length;
        const icon = L.divIcon({ className: '', html: '<div class="cluster town' + (it.pl.lead ? ' leadpin' : '') + '" style="width:' + size + 'px;height:' + size + 'px;position:relative">' + n + '<span class="town-label">' + esc(it.pl.short) + '</span></div>', iconSize: [size, size], iconAnchor: [size / 2, size / 2] });
        L.marker([it.pl.lat, it.pl.lon], { icon, title: it.pl.name }).addTo(placeLayer).on('click', () => openPlace(it.pl.id));
      } else {
        const icon = L.divIcon({ className: '', html: '<div class="cluster" style="width:' + size + 'px;height:' + size + 'px">' + count + '</div>', iconSize: [size, size], iconAnchor: [size / 2, size / 2] });
        const ll = map.layerPointToLatLng([c.x, c.y]);
        L.marker(ll, { icon }).addTo(placeLayer).on('click', () => {
          const b = L.latLngBounds(c.items.map((i) => [i.pl.lat, i.pl.lon]));
          if (b.getNorthEast().equals(b.getSouthWest()) || map.getZoom() >= 12) openCluster(c.items.map((i) => i.pl));
          else map.fitBounds(b, { padding: [80, 80], maxZoom: 13 });
        });
      }
    });
  }
  function openCluster(pls) { openPlace(pls[0].id); }
  function openPlace(id, filter) {
    const pl = PL[id]; if (!pl) return;
    const d = placeData(pl);
    const span = d.min ? (d.min + '–' + (d.max && d.max !== d.min ? d.max : '')) : '';
    let h = '<div class="p-head"><div><div class="muted" style="font-size:11.5px;letter-spacing:.1em;text-transform:uppercase">' + esc(pl.region) + (pl.lead ? ' · Unconfirmed lead' : '') + '</div><h2 class="p-name">' + esc(pl.name) + '</h2>' +
      (span ? '<div class="p-years">Active years ' + esc(span) + '</div>' : '') + '</div></div>' +
      (pl.note ? '<p class="muted" style="margin:8px 0 0">' + esc(pl.note) + '</p>' : '') +
      '<div class="loc-stats"><span><b>' + d.people.length + '</b> people</span><span><b>' + d.events.length + '</b> events</span></div>' +
      '<input class="loc-search" id="locSearch" placeholder="Filter people &amp; events…" value="' + esc(filter || '') + '">' +
      '<div id="locList"></div>' +
      (pl.approx ? '<p class="muted" style="font-size:12px">Pin placed approximately.</p>' : '');
    openPanel(h);
    const fill = (q) => {
      q = (q || '').toLowerCase();
      let s = '';
      const ppl = d.people.filter((pid) => !q || P[pid].name.toLowerCase().includes(q));
      const evs = d.events.filter((e) => !q || (e.description + ' ' + e.date).toLowerCase().includes(q));
      if (ppl.length) s += '<div class="sec-title">People</div>' + ppl.map((pid) => famCard(pid, relationLabel(P[pid]))).join('');
      if (evs.length) s += '<div class="sec-title">Events</div>' + evs.map((e) => '<button class="loc-item" ' + (e.person ? 'data-person="' + e.person + '"' : '') + '><span class="k">' + esc(e.date) + '</span><span>' + esc(e.description) + '</span></button>').join('');
      if (!s) s = '<p class="muted">No matches.</p>';
      $('#locList').innerHTML = s;
      wireLinks($('#locList'));
    };
    fill(filter);
    $('#locSearch').addEventListener('input', (e) => fill(e.target.value));
    if (map && state.view === 'places') map.panTo([pl.lat, pl.lon]);
  }

  // ---------------------------------------------------------------- SUMMARY
  let footIndex = {};
  function renderSummary() {
    const S = D.summary;
    footIndex = {}; let fn = 0;
    const footnotes = [];
    const inline = (t) => esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\[\^(S-[A-Z0-9-]+)\]/g, (m, id) => {
      if (!A[id]) return '';
      if (!footIndex[id]) { footIndex[id] = ++fn; footnotes.push(id); }
      return '<sup><a href="#fn-' + footIndex[id] + '" data-fn="' + id + '" title="' + esc(A[id].title) + '">' + footIndex[id] + '</a></sup>';
    });
    // Editorial split (hero layout 01): title and subtitle left, decorative lineage graphic right,
    // then a three-column strip of chapter links. Buttons, not hash links, because the hash selects the view.
    const lineage = '<svg class="lineage" viewBox="0 0 320 260" role="img" aria-label="Decorative lineage diagram">'
      + '<g fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round">'
      + '<path d="M160 222 V176"/><path d="M96 176 H224"/><path d="M96 176 V140"/><path d="M224 176 V140"/>'
      + '<path d="M64 140 H128"/><path d="M192 140 H256"/><path d="M64 140 V104"/><path d="M128 140 V104"/><path d="M192 140 V104"/><path d="M256 140 V104"/>'
      + '<path d="M48 104 H80"/><path d="M112 104 H144"/><path d="M176 104 H208"/><path d="M240 104 H272"/>'
      + '<path d="M48 104 V76"/><path d="M80 104 V76"/><path d="M112 104 V76"/><path d="M144 104 V76"/><path d="M176 104 V76"/><path d="M208 104 V76"/><path d="M240 104 V76"/><path d="M272 104 V76"/>'
      + '</g>'
      + '<g class="ln-node" fill="var(--bg)" stroke="currentColor" stroke-width="1.4">'
      + '<circle cx="160" cy="232" r="10"/>'
      + '<circle cx="96" cy="140" r="8"/><circle cx="224" cy="140" r="8"/>'
      + '<circle cx="64" cy="104" r="6.5"/><circle cx="128" cy="104" r="6.5"/><circle cx="192" cy="104" r="6.5"/><circle cx="256" cy="104" r="6.5"/>'
      + '<circle cx="48" cy="70" r="5.5"/><circle cx="80" cy="70" r="5.5"/><circle cx="112" cy="70" r="5.5"/><circle cx="144" cy="70" r="5.5"/>'
      + '<circle cx="176" cy="70" r="5.5"/><circle cx="208" cy="70" r="5.5"/><circle cx="240" cy="70" r="5.5"/><circle cx="272" cy="70" r="5.5"/>'
      + '</g>'
      + '<path d="M40 246 H280" stroke="currentColor" stroke-width="1" opacity=".35"/>'
      + '</svg>';
    const chapters = S.chapters.map((c, i) => '<li><button type="button" class="ch-link" data-ch="ch-' + c.id + '"><span class="num">Chapter ' + (i + 1) + '</span><span class="cht">' + esc(c.title) + '</span></button></li>').join('');
    let h = '<header class="sum-hero"><div class="sum-hero-text"><div class="kicker">Family Archive · Summary</div><h1>' + esc(S.title) + '</h1><p class="sub">' + esc(S.subtitle) + '</p></div>'
      + '<div class="sum-hero-art" aria-hidden="false">' + lineage + '</div></header>'
      + '<nav class="chapter-strip" aria-label="Chapters"><ol>' + chapters + '</ol></nav>';
    S.chapters.forEach((c, i) => {
      h += '<h2 id="ch-' + c.id + '"><span class="num">Chapter ' + (i + 1) + '</span>' + esc(c.title) + '</h2>';
      c.blocks.forEach((b) => {
        if (typeof b === 'string') h += '<p>' + inline(b) + '</p>';
        else if (b.list) h += '<ul>' + b.list.map((x) => '<li>' + inline(x) + '</li>').join('') + '</ul>';
        else if (b.leads) h += D.leads.map((l) => '<div class="lead-card"><h4><span class="badge uncertain">' + (l.confidence === 'different people' ? 'Not the same person' : l.confidence === 'unresolved' ? 'Unresolved' : 'Unconfirmed lead') + '</span> ' + esc(l.title) + '</h4>' +
          (l.detail ? '<p style="margin:0 0 6px">' + esc(l.detail) + '</p>' : '') +
          (l.evidence_for ? '<div><i>For:</i><ul>' + l.evidence_for.map((x) => '<li>' + esc(x) + '</li>').join('') + '</ul></div>' : '') +
          (l.evidence_against_or_missing ? '<div><i>Against / missing:</i><ul>' + l.evidence_against_or_missing.map((x) => '<li>' + esc(x) + '</li>').join('') + '</ul></div>' : '') +
          (l.sources && l.sources.length ? '<div class="pills">' + srcChips(l.sources) + '</div>' : '') + '</div>').join('');
      });
    });
    h += '<div class="footnotes"><h3>Sources</h3><ol>' + footnotes.map((id, i) => '<li id="fn-' + (i + 1) + '"><button data-artifact="' + id + '">' + esc(A[id].title) + '</button>' + (A[id].url ? ' · <a href="' + esc(A[id].url) + '" target="_blank" rel="noopener">link ↗</a>' : '') + '</li>').join('') + '</ol></div>';
    const root = $('#summary');
    root.innerHTML = h;
    wireLinks(root);
    $$('.ch-link', root).forEach((b) => b.addEventListener('click', () => {
      const t = document.getElementById(b.dataset.ch);
      if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }));
    $$('sup a', root).forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); openViewer(a.dataset.fn); }));
    // progress rail ticks
    const rail = $('#progressRail');
    rail.innerHTML = Array.from({ length: 22 }, () => '<i></i>').join('');
    $('#view-summary').addEventListener('scroll', updateRail);
  }
  function updateRail() {
    const v = $('#view-summary'); const ticks = $$('#progressRail i');
    if (!ticks.length) return;
    const max = v.scrollHeight - v.clientHeight;
    const frac = max > 0 ? v.scrollTop / max : 0;
    const idx = Math.round(frac * (ticks.length - 1));
    ticks.forEach((t, i) => t.classList.toggle('on', i <= idx));
  }

  // ---------------------------------------------------------------- SEARCH
  let srItems = [], srSel = 0;
  function bindSearch() {
    $('#searchBtn').addEventListener('click', openSearch);
    document.addEventListener('keydown', (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); $('#searchModal').hidden ? openSearch() : closeSearch(); }
    });
    $('#searchModal').addEventListener('click', (e) => { if (e.target.id === 'searchModal') closeSearch(); });
    $('#searchInput').addEventListener('input', (e) => runSearch(e.target.value));
    $('#searchInput').addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') { e.preventDefault(); srSel = Math.min(srItems.length - 1, srSel + 1); paintSel(); }
      if (e.key === 'ArrowUp') { e.preventDefault(); srSel = Math.max(0, srSel - 1); paintSel(); }
      if (e.key === 'Enter' && srItems[srSel]) { e.preventDefault(); pickSearch(srItems[srSel]); }
    });
  }
  function openSearch() { $('#searchModal').hidden = false; $('#searchInput').value = ''; runSearch(''); setTimeout(() => $('#searchInput').focus(), 30); }
  function closeSearch() { $('#searchModal').hidden = true; }
  function runSearch(q) {
    q = q.trim().toLowerCase();
    const items = [];
    const hit = (...fields) => !q || fields.some((f) => f && String(f).toLowerCase().includes(q));
    D.people.forEach((p) => { if (hit(p.name, p.short, p.relation, p.nickname)) items.push({ kind: 'Person', n: p.name, m: relationLabel(p) + (!p.living && p.years ? ' · ' + p.years : '') + (p.confidence === 'uncertain' ? ' · Unconfirmed lead' : ''), go: () => openPerson(p.id) }); });
    D.places.forEach((p) => { if (hit(p.name, p.region)) items.push({ kind: 'Place', n: p.name, m: p.region, go: () => { if (state.view !== 'places') setView('places'); setTimeout(() => openPlace(p.id), 100); } }); });
    D.events.forEach((e) => { if (q && hit(e.description, e.date, e.place)) items.push({ kind: 'Event', n: e.description, m: e.date + (e.place ? ' · ' + e.place : ''), go: () => { state.tlMode = 'events'; setView('timeline'); renderTimeline(); } }); });
    D.stories.forEach((s) => { if (q && hit(s.title, s.text)) items.push({ kind: 'Story', n: s.title, m: s.year, go: () => { state.tlMode = 'stories'; setView('timeline'); renderTimeline(); } }); });
    D.artifacts.forEach((a) => { if (hit(a.title, a.excerpt, a.type)) items.push({ kind: 'Source', n: a.title, m: a.type + (a.year ? ' · ' + a.year : ''), go: () => openViewer(a.id) }); });
    srItems = items.slice(0, 40); srSel = 0;
    const R = $('#searchResults');
    R.innerHTML = srItems.length ? srItems.map((it, i) => '<button class="sr" data-i="' + i + '" role="option"><span class="kind">' + it.kind + '</span><span class="txt"><span class="n">' + esc(it.n) + '</span><br><span class="m">' + esc(it.m) + '</span></span></button>').join('') : '<div class="sr-empty">No matches</div>';
    $$('.sr', R).forEach((b) => { b.addEventListener('click', () => pickSearch(srItems[+b.dataset.i])); b.addEventListener('mouseenter', () => { srSel = +b.dataset.i; paintSel(); }); });
    paintSel();
  }
  function paintSel() { $$('#searchResults .sr').forEach((b, i) => b.classList.toggle('sel', i === srSel)); const s = $('#searchResults .sr.sel'); if (s) s.scrollIntoView({ block: 'nearest' }); }
  function pickSearch(it) { closeSearch(); it.go(); }

  // expose for debugging
  window.FT = { openPerson, openViewer, setView, openPlace, state };
})();
