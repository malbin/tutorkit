/* Figures for L03 (forces in the running engine). Uses FigureKit (figure-kit.js).
   piston-acceleration: the piston's acceleration over one crankshaft turn, in units of r*omega^2 (crank radius times
     the square of the rotation rate), computed from the exact slider-crank motion. At TDC it is (1 + r/l) toward the
     crank, at BDC (1 - r/l) away from it. Every part is labelled on the drawing. A second panel splits the piston's
     height into the crankpin's height and the rod's vertical reach (rod length minus the drop from rod tilt), from the
     same slider-crank geometry: s = r cos(theta) + sqrt(l^2 - r^2 sin^2(theta)).
   rod-load: the dead-center force balance on the piston, F_rod = p*A - m*a (compression positive), at TDC on the
     compression stroke, TDC on the exhaust stroke and BDC, for an illustrative diesel; relative sizes only. Beside the
     bars, an isometric big end (rod, rod cap, rod bearing shells, rod bolts, crankpin) shows the direction of the load
     at the chosen position: pushed or pulled, never its size. */
(function () {
  "use strict";
  const K = window.FigureKit;
  if (!K) return;
  const { el, h, part, attachLabels, partsKey, sliderCrank, oneMove } = K;
  const deg = x => x * Math.PI / 180;
  const MONO = { "font-family": "var(--mono)", fill: "var(--ink)" };
  (function addStyle() {                                 // layout rules for this module only (figures.css is shared)
    if (document.getElementById("l03-figures-css")) return;
    const s = document.createElement("style");
    s.id = "l03-figures-css";
    s.textContent = `
.fig.fig-accel { grid-template-columns: minmax(0, 5fr) minmax(0, 3fr); }
.fig.fig-rodload { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.fig.fig-strokespeed { grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); }
.fig .fig-wide { grid-column: 1 / -1; }
.fig-charts { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; }
.fig-chart-title { margin: 0 0 2px; font-size: 14px; font-weight: 600; }
.fig-charts .fig-hint { margin: 0 0 6px; }
.fig-charts svg { width: 100%; height: auto; display: block; }
.fig-rodload .fig-side { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.fig-rodload .fig-side > p { grid-column: 1 / -1; }
.fig-rodload .l03-row { cursor: pointer; }
.fig-rodload [data-r="said"]:empty { display: none; }
.fig-rodload .l03-push * { stroke: var(--ink) !important; stroke-width: 3px !important; }
.fig-rodload .l03-pull * { stroke: var(--exhaust) !important; stroke-width: 3px !important; }
.fig-rodload .l03-push.l03-shell * { fill: var(--ink) !important; }
.fig-rodload .l03-pull.l03-shell * { fill: var(--exhaust) !important; }
@media (max-width: 760px) { .fig.fig-accel, .fig.fig-rodload, .fig.fig-strokespeed, .fig-charts, .fig-rodload .fig-side { grid-template-columns: 1fr; } }`;
    (document.head || document.documentElement).appendChild(s);
  })();

  // Labels in a column, each with a dot on its part and a dashed leader; sorted by anchor height so leaders keep their
  // order. items: [name, [ax, ay], text or [line, line...]]; a part that is long (a rod, a crank) may give a list of
  // anchors along it, [[ax, ay], ...], and the first one whose layout keeps every leader clear of every other label's
  // dot is used. Drawn into `layer` (the top layer), hidden from screen readers: the part itself is announced.
  const CLEAR = 6;                                         // least distance from a leader to another label's dot
  const segDist = (p, a, b) => {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy;
    const t = L ? Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L)) : 0;
    return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
  };
  function labelColumn(layer, items, colX, side, gap, size, minY, maxY) {
    const lx = side === "right" ? colX - 4 : colX + 4;
    const alts = items.map(it => Array.isArray(it[1][0]) ? it[1] : [it[1]]);
    // every choice of anchors, the preferred ones first; the first layout that keeps every leader clear is used, else
    // the one whose closest leader-to-dot distance is largest
    let picks = [items.map(() => 0)];
    alts.forEach((a, i) => { if (a.length > 1) picks = picks.flatMap(pk => a.map((_, k) => pk.map((v, j) => j === i ? k : v))); });
    picks.sort((x, y) => x.reduce((s, v) => s + v, 0) - y.reduce((s, v) => s + v, 0));
    let its = null, best = -1;
    for (const pick of picks) {
      const try_ = placeColumn(items.map((it, i) => [it[0], alts[i][pick[i]], it[2], i]), colX, side, gap, size, minY, maxY);
      let near = Infinity;
      for (const p of try_) for (const q of try_) if (p !== q) near = Math.min(near, segDist(q.a, p.a, [lx, p.y]));
      if (near > best) { best = near; its = try_; }
      if (near >= CLEAR) break;
    }
    for (const it of its) {
      const lg = el("g", { "data-part": it.name, class: "fig-part", "aria-hidden": "true" }, layer);
      el("circle", { cx: it.a[0], cy: it.a[1], r: 2.4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1 }, lg);
      el("line", { x1: it.a[0], y1: it.a[1], x2: lx, y2: it.y, stroke: "var(--ink)", "stroke-width": 0.8, "stroke-dasharray": "2 2" }, lg);
      const t = el("text", Object.assign({ x: colX, y: it.y + size * 0.35, "font-size": size, "text-anchor": side === "right" ? "start" : "end" }, MONO), lg);
      it.lines.forEach((s, i) => {
        const sp = el("tspan", { x: colX, dy: i ? size * 1.2 : 0 }, t);
        if (s.startsWith("(")) sp.style.fill = "var(--muted)";
        sp.textContent = s;
      });
    }
  }
  function placeColumn(items, colX, side, gap, size, minY, maxY) {
    // order by where each leader would meet the column at a gentle downward slope, so an anchor nearer the column
    // gets the label nearer its own height when two anchors are at about the same height
    const key = ([, [ax, ay]]) => ay + 0.5 * Math.abs(colX - ax);
    const its = items.slice().sort((a, b) => key(a) - key(b)).map(([name, a, text, i]) => {
      const lines = [].concat(text);
      return { name, a, lines, i, extra: (lines.length - 1) * size * 1.2 };
    });
    let last = minY - gap;
    its.forEach(it => { it.y = Math.max(it.a[1], last + gap); last = it.y + it.extra; });
    let next = maxY + gap;
    for (let i = its.length - 1; i >= 0; i--) { its[i].y = Math.min(its[i].y, next - gap - its[i].extra); next = its[i].y; }
    // if two leaders still cross (anchors in a line, as on the crank), swap their label slots
    const lx = side === "right" ? colX - 4 : colX + 4;
    const cross = (p, q) => {
      const o = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
      const A = p.a, B = [lx, p.y], C = q.a, D = [lx, q.y];
      return o(C, D, A) * o(C, D, B) < 0 && o(A, B, C) * o(A, B, D) < 0;
    };
    for (let pass = 0, swapped = true; swapped && pass < 20; pass++) {
      swapped = false;
      for (let i = 0; i < its.length; i++) for (let j = i + 1; j < its.length; j++)
        if (its[i].extra === its[j].extra && cross(its[i], its[j])) { [its[i].y, its[j].y] = [its[j].y, its[i].y]; swapped = true; }
    }
    return its;
  }
  const arrowHead = (g, x, y, ux, uy, size, fill) => el("path", {
    d: `M${x} ${y} L${x - ux * size - uy * size * 0.55} ${y - uy * size + ux * size * 0.55} L${x - ux * size + uy * size * 0.55} ${y - uy * size - ux * size * 0.55} Z`, fill }, g);

  // acceleration toward the crank, as a multiple of r*omega^2 (second derivative of the pin height, sign flipped)
  function accel(theta, R) {
    const e = 0.05, s = t => sliderCrank(t, 1, R).s;
    return -(s(theta + e) - 2 * s(theta) + s(theta - e)) / (deg(e) ** 2);
  }
  // drop from rod tilt, in crank radii: rod length minus the rod's vertical reach
  const dropOf = (theta, R) => R - Math.sqrt(R * R - Math.sin(deg(theta)) ** 2);
  const PARTS = {
    piston: ["Piston", "Its speed changes all the time: it stops and reverses at each dead center."],
    rod: ["Connecting rod", "Joins the piston to the crankpin. Together with the gas force, it supplies the force that slows, stops and reverses the piston."],
    crank: ["Crank throw", "The offset part of the crankshaft that carries the crankpin. Turns at a steady speed in this figure."],
    crankpin: ["Crankpin", "The offset journal the rod's lower end turns on. It travels round a circle whose radius is the crank radius."],
    journal: ["Crankshaft axis", "The crank turns about this axis."],
    wall: ["Cylinder wall", "The bore the piston slides in."],
    accelArrow: ["Piston acceleration", "Arrow length shows how hard the piston is being sped up or slowed down, and which way. Largest at TDC, smaller at BDC."],
    cpHeight: ["Crankpin height", "How far the crankpin is above the crankshaft axis (below it, between 90° and 270°). It follows the crankpin round its circle."],
    reach: ["Rod's vertical reach", "How far the rod reaches up from the crankpin to the piston pin. It equals the rod's length only when the rod is upright, at TDC and BDC."],
    drop: ["Drop from rod tilt", "How much less the rod's vertical reach is than the rod's length, because the rod is tilted. Zero at TDC and BDC, largest at 90° and 270°."],
  };

  function pistonAcceleration(host) {
    host.classList.add("fig", "fig-accel");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 496 450", role: "group", "aria-label": "Piston, rod and crank with an arrow showing the piston's acceleration, and the piston's height split into the crankpin's height and the rod's vertical reach" }, box);
    const O = { x: 254, y: 385 }, A = 50, g = {};
    const BAR1 = 178, BAR2 = 190;                    // x of the crankpin-height bar and of the rod-reach bar
    const wall = part(PARTS, "wall", svg);
    el("rect", { x: 202, y: 16, width: 10, height: 302, fill: "var(--metal)" }, wall);
    el("rect", { x: 296, y: 16, width: 10, height: 302, fill: "var(--metal)" }, wall);
    el("circle", { cx: O.x, cy: O.y, r: A, fill: "none", stroke: "var(--line)", "stroke-dasharray": "3 4" }, svg);
    const dims = el("g", {}, svg);
    g.crankG = part(PARTS, "crank", svg);
    g.crank = el("line", { x1: O.x, y1: O.y, stroke: "var(--metal)", "stroke-width": 14, "stroke-linecap": "round" }, g.crankG);
    g.rodG = part(PARTS, "rod", svg);
    g.rod = el("line", { stroke: "var(--metal-dark)", "stroke-width": 9, "stroke-linecap": "round" }, g.rodG);
    g.pistonG = part(PARTS, "piston", svg);
    g.piston = el("rect", { x: 214, width: 80, height: 46, rx: 3, fill: "var(--metal)", stroke: "var(--metal-dark)" }, g.pistonG);
    g.pin = el("circle", { r: 5, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.2 }, g.pistonG);
    g.cpG = part(PARTS, "crankpin", svg);
    g.cp = el("circle", { r: 7, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, g.cpG);
    const jg = part(PARTS, "journal", svg);
    el("circle", { cx: O.x, cy: O.y, r: 8, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, jg);
    g.arrowG = part(PARTS, "accelArrow", svg);
    g.arrow = el("line", { x1: O.x, x2: O.x, stroke: "var(--exhaust)", "stroke-width": 5, "stroke-linecap": "round" }, g.arrowG);
    g.head = el("path", { fill: "var(--exhaust)" }, g.arrowG);
    const labels = el("g", {}, svg);
    attachLabels(svg, box, PARTS);
    partsKey(box, PARTS, ["piston", "rod", "crankpin", "crank", "journal", "wall", "accelArrow", "cpHeight", "reach", "drop"]);

    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <dl class="fig-readout">
        <div><dt>Crank angle</dt><dd data-r="th"></dd></div>
        <div><dt>Piston acceleration</dt><dd class="small" data-r="acc"></dd></div>
      </dl>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <div class="fig-controls">
        <button type="button" data-a="tdc">TDC</button>
        <button type="button" data-a="bdc">BDC</button>
      </div>
      <label class="fig-speed">Turn the crank <input type="range" min="0" max="360" value="20" data-a="th"></label>
      <div class="fig-controls" role="group" aria-label="Rod length">
        <span class="fig-hint" style="margin:0">Rod length:</span>
        <button type="button" data-r3="3">3 × crank radius</button>
        <button type="button" data-r3="3.5" class="primary">3.5 ×</button>
        <button type="button" data-r3="4">4 ×</button>
        <button type="button" data-r3="1000">very long</button>
      </div>`;

    // Two charts under the drawing, both following the crank: the acceleration, and where the piston's height comes from.
    const charts = h("div", { class: "fig-charts fig-wide" });
    host.appendChild(charts);
    const T = (svgEl, x, y, s, a, extra) => { const t = el("text", Object.assign({ x, y, "text-anchor": a || "start", "font-size": 13 }, MONO, extra || {}), svgEl); t.textContent = s; return t; };
    const X = t => 56 + 326 * t / 360;
    const c1 = h("div", { class: "fig-chart" }, '<p class="fig-chart-title">Piston acceleration toward the crank (× r·ω²)</p>');   // plain charts: page scrolling works on them
    charts.appendChild(c1);
    const chart = el("svg", { viewBox: "0 0 400 186", role: "img", "aria-label": "Piston acceleration toward the crank over one turn, in units of crank radius times rotation rate squared" }, c1);
    const Y = v => 92 - 50 * v;
    el("line", { x1: X(0), x2: X(360), y1: Y(0), y2: Y(0), stroke: "var(--line)" }, chart);
    for (const v of [-1, 1]) {
      el("line", { x1: X(0), x2: X(360), y1: Y(v), y2: Y(v), stroke: "var(--line)", "stroke-dasharray": "2 4" }, chart);
      T(chart, X(0) - 6, Y(v) + 4, v > 0 ? "+1" : "−1", "end", { fill: "var(--muted)" });
    }
    T(chart, X(0) - 6, Y(0) + 4, "0", "end", { fill: "var(--muted)" });
    for (const [t, lab] of [[0, "TDC"], [180, "BDC"], [360, "TDC"]]) T(chart, X(t), 178, lab, t === 0 ? "start" : t === 360 ? "end" : "middle", { fill: "var(--muted)" });
    const curve = el("polyline", { fill: "none", stroke: "var(--exhaust)", "stroke-width": 2.5 }, chart);
    const dot = el("circle", { r: 5, fill: "var(--exhaust)", stroke: "var(--ink)" }, chart);

    const c2 = h("div", { class: "fig-chart" }, `<p class="fig-chart-title">Where the piston's height comes from</p>
      <p class="fig-hint">Piston height = crankpin height + rod's vertical reach, and the reach is the rod's length minus the drop from rod tilt. Near TDC both lower the piston as the crank turns on, so they add; near BDC the crankpin rises while the rod's tilt still lowers the piston, so they oppose.</p>`);
    charts.appendChild(c2);
    const hc = el("svg", { viewBox: "0 0 400 232", role: "img", "aria-label": "Crankpin height and the drop from rod tilt over one turn: near TDC both lower the piston, near BDC they work against each other" }, c2);
    const Y1 = v => 62 - 40 * v, Y2 = d => 150 + 160 * d;        // crankpin height (crank radii); drop drawn 4 × taller
    for (const [a, b] of [[0, 30], [150, 210], [330, 360]]) el("rect", { x: X(a), y: 22, width: X(b) - X(a), height: 164, fill: "var(--line)", opacity: 0.35 }, hc);
    el("line", { x1: 30, x2: 50, y1: 10, y2: 10, stroke: "var(--intake)", "stroke-width": 3 }, hc);
    T(hc, 56, 14, "crankpin height (× crank radius)");
    el("line", { x1: X(0), x2: X(360), y1: Y1(0), y2: Y1(0), stroke: "var(--line)" }, hc);
    for (const v of [-1, 1]) {
      el("line", { x1: X(0), x2: X(360), y1: Y1(v), y2: Y1(v), stroke: "var(--line)", "stroke-dasharray": "2 4" }, hc);
      T(hc, X(0) - 6, Y1(v) + 4, v > 0 ? "+1" : "−1", "end", { fill: "var(--muted)" });
    }
    T(hc, X(0) - 6, Y1(0) + 4, "0", "end", { fill: "var(--muted)" });
    el("line", { x1: 30, x2: 50, y1: 124, y2: 124, stroke: "var(--brass)", "stroke-width": 3 }, hc);
    T(hc, 56, 128, "drop from rod tilt (drawn 4 × taller)");
    el("line", { x1: X(0), x2: X(360), y1: Y2(0), y2: Y2(0), stroke: "var(--line)" }, hc);
    el("line", { x1: X(0), x2: X(360), y1: Y2(0.1), y2: Y2(0.1), stroke: "var(--line)", "stroke-dasharray": "2 4" }, hc);
    T(hc, X(0) - 6, Y2(0) + 4, "0", "end", { fill: "var(--muted)" });
    T(hc, X(0) - 6, Y2(0.1) + 4, "−0.1", "end", { fill: "var(--muted)" });
    for (const [t, lab] of [[0, "TDC"], [180, "BDC"], [360, "TDC"]]) T(hc, X(t), 202, lab, t === 0 ? "start" : t === 360 ? "end" : "middle", { fill: "var(--muted)" });
    T(hc, X(0), 224, "add", "start"); T(hc, X(180), 224, "oppose", "middle"); T(hc, X(360), 224, "add", "end");
    const tr1 = el("polyline", { fill: "none", stroke: "var(--intake)", "stroke-width": 2.5 }, hc);
    const tr2 = el("polyline", { fill: "none", stroke: "var(--brass)", "stroke-width": 2.5 }, hc);
    const turnArrows = el("g", {}, hc);                // which way each trace goes as the crank turns on from TDC and BDC
    const cursor = el("line", { y1: 22, y2: 186, stroke: "var(--muted)", "stroke-dasharray": "3 3" }, hc);
    const dot1 = el("circle", { r: 4.5, fill: "var(--intake)", stroke: "var(--ink)" }, hc);
    const dot2 = el("circle", { r: 4.5, fill: "var(--brass)", stroke: "var(--ink)" }, hc);

    const R_ = k => side.querySelector(`[data-r="${k}"]`), slider = side.querySelector('[data-a="th"]');
    let th = 20, R = 3.5;
    function recurve() {
      const pts = [], p1 = [], p2 = [];
      for (let t = 0; t <= 360; t += 2) {
        pts.push(`${X(t).toFixed(1)},${Y(accel(t, R)).toFixed(1)}`);
        p1.push(`${X(t).toFixed(1)},${Y1(Math.cos(deg(t))).toFixed(1)}`);
        p2.push(`${X(t).toFixed(1)},${Y2(dropOf(t, R)).toFixed(1)}`);
      }
      curve.setAttribute("points", pts.join(" "));
      tr1.setAttribute("points", p1.join(" ")); tr2.setAttribute("points", p2.join(" "));
      turnArrows.innerHTML = "";
      const along = (f, c, t0) => {
        const ps = []; for (let t = t0 + 4; t <= t0 + 34; t += 2) ps.push([X(t), f(t)]);
        el("polyline", { points: ps.map(p => p.join(",")).join(" "), fill: "none", stroke: c, "stroke-width": 5, opacity: 0.55 }, turnArrows);
        const [a, b] = [ps[ps.length - 2], ps[ps.length - 1]], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
        arrowHead(turnArrows, b[0] + 6 * (b[0] - a[0]) / L, b[1] + 6 * (b[1] - a[1]) / L, (b[0] - a[0]) / L, (b[1] - a[1]) / L, 9, c);
      };
      for (const t0 of [0, 180]) {
        along(t => Y1(Math.cos(deg(t))), "var(--intake)", t0);
        if (R < 100) along(t => Y2(dropOf(t, R)), "var(--brass)", t0);
      }
      side.querySelectorAll("[data-r3]").forEach(b => b.classList.toggle("primary", +b.dataset.r3 === R));
    }
    function update() {
      const Rd = R === 1000 ? 4 : R;                              // the drawing keeps a drawable rod; the curves use R
      const k = sliderCrank(th, A, Rd);
      const P = { x: O.x, y: O.y - k.s }, C = { x: O.x + k.cx, y: O.y - k.cy };
      const top = C.y - k.l;                                     // where the pin would be with the rod upright
      g.piston.setAttribute("y", P.y - 28);
      g.pin.setAttribute("cx", P.x); g.pin.setAttribute("cy", P.y);
      g.rod.setAttribute("x1", P.x); g.rod.setAttribute("y1", P.y); g.rod.setAttribute("x2", C.x); g.rod.setAttribute("y2", C.y);
      g.crank.setAttribute("x2", C.x); g.crank.setAttribute("y2", C.y);
      g.cp.setAttribute("cx", C.x); g.cp.setAttribute("cy", C.y);
      const a = accel(th, R), len = 40 * Math.abs(a), crown = P.y - 34;
      const dir = a >= 0 ? 1 : -1;                                // toward the crank = down the page
      const y0 = dir > 0 ? crown - len : crown, y1 = dir > 0 ? crown : crown - len;   // tail, head
      g.arrow.setAttribute("y1", y0); g.arrow.setAttribute("y2", y1 - dir * Math.min(8, len));
      g.arrow.style.display = len < 3 ? "none" : "";
      g.head.setAttribute("d", len < 3 ? "" : `M${O.x - 8} ${y1 - dir * 10} L${O.x} ${y1} L${O.x + 8} ${y1 - dir * 10} Z`);
      // the height split, as dimension bars left of the cylinder
      dims.innerHTML = "";
      const line = (gr, x1, y1_, x2, y2, c, w, dash) => el("line", Object.assign({ x1, y1: y1_, x2, y2, stroke: c, "stroke-width": w }, dash ? { "stroke-dasharray": dash } : {}), gr);
      line(dims, O.x - 9, O.y, BAR1 - 6, O.y, "var(--muted)", 0.7, "2 3");
      line(dims, C.x - 8, C.y, BAR1 - 6, C.y, "var(--muted)", 0.7, "2 3");
      line(dims, 214, P.y, BAR2 - 6, P.y, "var(--muted)", 0.7, "2 3");
      const g1 = part(PARTS, "cpHeight", dims);
      line(g1, BAR1, O.y, BAR1, C.y, "var(--intake)", 3);
      for (const y of [O.y, C.y]) line(g1, BAR1 - 5, y, BAR1 + 5, y, "var(--intake)", 1.5);
      const g2 = part(PARTS, "reach", dims);
      line(g2, BAR2, C.y, BAR2, P.y, "var(--metal-dark)", 3);
      for (const y of [C.y, P.y]) line(g2, BAR2 - 5, y, BAR2 + 5, y, "var(--metal-dark)", 1.5);
      const g3 = part(PARTS, "drop", dims);
      line(g3, BAR2, P.y, BAR2, top, "var(--brass)", 5);
      line(g3, BAR2 - 6, top, BAR2 + 6, top, "var(--brass)", 1.5);
      // labels: parts on the right, the height split on the left
      labels.innerHTML = "";
      const amid = len < 3 ? crown : (y0 + y1) / 2;
      labelColumn(labels, [
        ["accelArrow", [O.x, amid], ["Piston", "acceleration"]],
        ["piston", [286, P.y - 14], "Piston"],
        ["rod", [0.4, 0.25, 0.55, 0.15, 0.7, 0.85].map(f => [P.x + f * (C.x - P.x), P.y + f * (C.y - P.y)]), "Connecting rod"],
        ["wall", [306, 300], "Cylinder wall"],
        ["crankpin", [[C.x, C.y], [C.x, C.y - 5], [C.x, C.y + 5], [C.x - 5, C.y], [C.x + 5, C.y]], "Crankpin"],
        ["crank", [0.55, 0.35, 0.75].flatMap(f => [0, 5, -5].map(o => { const L = Math.hypot(C.x - O.x, C.y - O.y) || 1;   // along the throw, or to either side of its middle line
          return [O.x + f * (C.x - O.x) - o * (C.y - O.y) / L, O.y + f * (C.y - O.y) + o * (C.x - O.x) / L]; })), "Crank throw"],
        ["journal", [O.x, O.y], "Crankshaft axis"],
      ], 342, "right", 20, 13, 16, 442);
      labelColumn(labels, [
        ["cpHeight", [BAR1, (O.y + C.y) / 2], "Crankpin height"],
        ["reach", [BAR2, (C.y + P.y) / 2], "Rod's vertical reach"],
        ["drop", [BAR2, (P.y + top) / 2], "Drop from rod tilt"],
      ], 166, "left", 20, 13, 16, 442);
      R_("th").textContent = `${Math.round(th)}°`;
      R_("acc").textContent = Math.abs(a) < 0.005 ? "about zero" : `${Math.abs(a).toFixed(2)} × r·ω², ${a > 0 ? "toward the crank" : "away from the crank"}`;
      const at = ((th % 360) + 360) % 360;
      R_("state").textContent = at < 1 || at > 359
        ? `At TDC the piston is stopping and reversing: ${(1 + 1 / R).toFixed(2)} × r·ω² toward the crank, the largest value in the turn.` +
          (R < 100 ? " As the crank turns on, the crankpin drops and the rod's tilt lowers the piston as well: the two add." : "")
        : Math.abs(at - 180) < 1
          ? `At BDC it reverses more gently: ${(1 - 1 / R).toFixed(2)} × r·ω², away from the crank.` +
            (R < 100 ? " As the crank turns on, the crankpin rises, but the rod's tilt still lowers the piston: the two oppose." : "")
          : "At twice the rpm, r·ω² is four times as large, so every acceleration in the turn is four times as large; the curve's shape stays the same.";
      if (R === 1000) R_("state").textContent += " (The drawing still shows a 4 × rod; the curves are for a very long one, with almost no drop from rod tilt.)";
      dot.setAttribute("cx", X(th)); dot.setAttribute("cy", Y(a));
      cursor.setAttribute("x1", X(th)); cursor.setAttribute("x2", X(th));
      dot1.setAttribute("cx", X(th)); dot1.setAttribute("cy", Y1(Math.cos(deg(th))));
      dot2.setAttribute("cx", X(th)); dot2.setAttribute("cy", Y2(dropOf(th, R)));
      slider.value = Math.round(th);
    }
    slider.addEventListener("input", () => { th = +slider.value; update(); });
    side.querySelector('[data-a="tdc"]').addEventListener("click", () => { th = 0; update(); });
    side.querySelector('[data-a="bdc"]').addEventListener("click", () => { th = 180; update(); });
    side.querySelectorAll("[data-r3]").forEach(b => b.addEventListener("click", () => { R = +b.dataset.r3; recurve(); update(); }));
    recurve(); update();
  }

  // ---------------------------------------------------------------- rod load at the dead centers (relative sizes)
  // Illustrative diesel in arbitrary units: gas force at TDC on the compression stroke = 60 (compression alone) + 60 x load;
  // near zero at the other two positions. Inertia = 20 x speed^2 x (1 + 1/R) at TDC and (1 - 1/R) at BDC, R = 3.5,
  // so even at full speed and light load the firing-TDC push (60) exceeds the inertia pull (about 26), as the lesson says.
  const RPARTS = {
    gas: ["Gas force", "The push of cylinder pressure on the piston, toward the crank. Large only around firing TDC: the end of the compression stroke and the start of the power stroke."],
    inertia: ["Inertia force", "At TDC the piston has to be turned back toward the crank: this takes away from the gas push, and whatever the gas force cannot supply, the rod must pull. At BDC the rod must push the piston back up: this adds compression."],
    net: ["Load on the rod", "Gas force minus the inertia part at TDC, or plus it at BDC. Right of the line: the rod is pushed (compression). Left: it is pulled (tension), which the rod cap and its rod bolts carry."],
  };
  // The big end, assembled round the crankpin (isometric; world X = crankshaft axis, Z = up). Simplified shapes.
  const BPARTS = {
    rod: ["Connecting rod", "Its lower end, the big end, fits round the crankpin; the rod continues up to the piston pin."],
    shellU: ["Rod bearing shell (upper half)", "Sits in the big end. When the rod is pushed, the push goes through this shell onto the crankpin."],
    shellL: ["Rod bearing shell (lower half)", "Sits in the rod cap. When the rod is pulled, the crankpin bears on this shell."],
    cap: ["Rod cap", "The lower, removable part of the big end, held on by the rod bolts."],
    bolt: ["Rod bolt", "One of the two bolts that hold the rod cap on (dashed: the part inside the cap and rod). When the rod is pulled, they carry the pull. How they are tightened, and whether they can be reused, comes only from the engine manual."],
    crankpin: ["Crankpin", "The offset journal of the crankshaft that the big end turns on, drawn cut off at the face of the rod."],
    load: ["Load on the rod", "Direction only, not size: pushed toward the crankpin, or pulled away from it."],
  };
  const IX = [0.866, 0.5], IY = [-0.866, 0.5];
  const ISO = 1.25;                                      // drawing units per model unit
  const P3 = (o, x, y, z) => [o[0] + ISO * (x * IX[0] + y * IY[0]), o[1] + ISO * (x * IX[1] + y * IY[1] - z)];
  const pts = a => a.map(p => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
  const circ = (r, cz, a0 = 0, a1 = 360, n = 24) => Array.from({ length: n + 1 }, (_, i) => {
    const t = deg(a0 + (a1 - a0) * i / n); return [r * Math.cos(t), cz + r * Math.sin(t)]; });
  const ring = (R, r, a0, a1, cz) => circ(R, cz, a0, a1, 12).concat(circ(r, cz, a0, a1, 12).reverse());
  function hull(ps) {
    ps = ps.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = [];
    for (const p of ps) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of ps.slice().reverse()) { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  }
  const poly = (g, a, fill, extra) => el("polygon", Object.assign({ points: pts(a), fill, stroke: "var(--x-edge)", "stroke-width": 0.6, "stroke-linejoin": "round" }, extra || {}), g);
  // A flat shape in the plane across the crankshaft axis (coordinates: sideways y, up z), given thickness t along the axis.
  function slab(g, face, o, s, t, tone, convex) {
    const back = face.map(([y, z]) => P3(o, s, y, z)), fr = face.map(([y, z]) => P3(o, s + t, y, z));
    if (convex) poly(g, hull(back.concat(fr)), `var(--x-${tone}-side)`);
    else face.forEach((_, i) => { const j = (i + 1) % face.length; poly(g, [back[i], back[j], fr[j], fr[i]], `var(--x-${tone}-side)`, { stroke: `var(--x-${tone}-side)`, "stroke-width": 0.5 }); });
    poly(g, fr, `var(--x-${tone})`);
  }
  // An upright cylinder (a bolt head): side only; its top is against the cap.
  function uprightCyl(g, o, x, y, r, z0, z1, tone) {
    const rim = z => Array.from({ length: 24 }, (_, i) => P3(o, x + r * Math.cos(deg(i * 15)), y + r * Math.sin(deg(i * 15)), z));
    poly(g, hull(rim(z0).concat(rim(z1))), `var(--x-${tone}-side)`);
    el("polyline", { points: pts(rim(z0).filter((_, i) => i <= 3 || i >= 15)), fill: "none", stroke: "var(--x-edge)", "stroke-width": 0.6 }, g);
  }
  function bigEnd(svg, parts, anchorsOut) {
    const M = [158, 203], t = 20, ZT = 260;
    const G = name => { const g = part(parts, name, svg); return g; };
    const out = {};
    const pinBack = G("crankpin"); slab(pinBack, circ(26, 0).slice(0, -1), M, -34, 34 + t, "steel", true);
    const far = G("bolt"); uprightCyl(far, M, t / 2, -53, 10, -22, -36, "steel");
    const rodFace = [[31, 0], [66, 0], [66, 22], [52, 32], [16, 84], [12, ZT], [-12, ZT], [-16, 84], [-52, 32], [-66, 22], [-66, 0], [-31, 0]]
      .concat(circ(31, 0, 180, 0, 12).slice(1, -1));
    const capFace = [[-31, 0]].concat(circ(31, 0, 180, 360, 12).slice(1, -1), [[31, 0], [66, 0], [66, -22], [42.6, -22]],
      circ(48, 0, -27.3, -152.7, 12).slice(1, -1), [[-42.6, -22], [-66, -22], [-66, 0]]);
    const capG = G("cap"); slab(capG, capFace, M, 0, t, "rod");    // the cap first: its top is hidden under the rod
    out.rod = G("rod"); slab(out.rod, rodFace, M, 0, t, "rod");
    const capEdge = G("cap");                                // the joint where the cap meets the rod
    const joint = [[-66, 0], [-31, 0], [31, 0], [66, 0]].map(([y, z]) => P3(M, t, y, z));
    el("polyline", { points: pts(joint.slice(0, 2)), fill: "none", stroke: "var(--x-edge)", "stroke-width": 1.6 }, capEdge);
    el("polyline", { points: pts(joint.slice(2)), fill: "none", stroke: "var(--x-edge)", "stroke-width": 1.6 }, capEdge);
    el("polyline", { points: pts([P3(M, 0, 66, 0), P3(M, t, 66, 0)]), fill: "none", stroke: "var(--x-edge)", "stroke-width": 1.6 }, capEdge);
    out.cap = [capG, capEdge];
    // the shells sit inside the big end and cap: only their front edges show
    out.shellU = G("shellU"); out.shellU.classList.add("l03-shell"); poly(out.shellU, ring(31, 26, 0, 180, 0).map(([y, z]) => P3(M, t, y, z)), "var(--x-brg)");
    out.shellL = G("shellL"); out.shellL.classList.add("l03-shell"); poly(out.shellL, ring(31, 26, 180, 360, 0).map(([y, z]) => P3(M, t, y, z)), "var(--x-brg)");
    const near = G("bolt"); uprightCyl(near, M, t / 2, 53, 10, -22, -36, "steel");
    const hid = G("bolt");                                   // each bolt's hidden length, up through the cap into the rod
    for (const y of [-53, 53]) {
      const a = P3(M, t / 2, y, -22), b = P3(M, t / 2, y, 20);
      for (const dx of [-6, 6]) el("line", { x1: a[0] + dx, y1: a[1], x2: b[0] + dx, y2: b[1], stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "3 2" }, hid);
      el("line", { x1: b[0] - 6, y1: b[1], x2: b[0] + 6, y2: b[1], stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "3 2" }, hid);
    }
    out.bolts = [far, near, hid];
    const pinFace = G("crankpin"); poly(pinFace, circ(26, 0).slice(0, -1).map(([y, z]) => P3(M, t, y, z)), "var(--x-steel)");   // cut off at the rod's face
    out.crankpin = [pinBack, pinFace];
    anchorsOut.rod = P3(M, t, -8, 66);
    anchorsOut.shellU = P3(M, t, -16, 24.5);
    anchorsOut.crankpin = P3(M, t, -8, -6);
    anchorsOut.shellL = P3(M, t, -10, -27);
    anchorsOut.cap = P3(M, t, -40, -14);
    anchorsOut.bolt = P3(M, t / 2 + 7, -53, -32);
    out.loadX = P3(M, t, 0, 0)[0];
    return out;
  }

  function rodLoad(host) {
    host.classList.add("fig", "fig-rodload");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 420 330", role: "group", "aria-label": "Bars showing gas force, inertia and the resulting load on the connecting rod at three crank positions" }, box);
    const Z = 180, S = 1.8;                          // x of zero load, pixels per unit
    const T = (x, y, s, a, extra, parent) => { const t = el("text", Object.assign({ x, y, "text-anchor": a || "start", "font-size": 13 }, MONO, extra || {}), parent || svg); t.textContent = s; return t; };
    T(Z - 6, 16, "← pulled (tension)", "end", { fill: "var(--muted)" }); T(Z + 6, 16, "pushed (compression) →", "start", { fill: "var(--muted)" });
    const ROWS = [["fire", "TDC, compression stroke", 40], ["exh", "TDC, exhaust stroke", 140], ["bdc", "BDC, end of intake stroke", 240]];
    const BARS = [["gas", 16, "var(--gas-hot)", "gas force"], ["inertia", 36, "var(--intake)", "inertia force"], ["net", 56, "var(--metal-dark)", "load on the rod"]];
    const bars = {}, rowBox = {};
    for (const [k, label, y] of ROWS) {
      const rg = el("g", { class: "l03-row", "data-row": k }, svg);
      rowBox[k] = el("rect", { x: 1, y: y - 10, width: 418, height: 88, rx: 6, fill: "none", stroke: "var(--brass)", "stroke-width": 1.5, opacity: 0 }, rg);
      T(4, y + 6, label, "start", {}, rg);
      el("line", { x1: Z, x2: Z, y1: y + 12, y2: y + 74, stroke: "var(--ink)", "stroke-width": 1.2 }, rg);   // zero, below the label
      bars[k] = {};
      for (const [p, dy, c, text] of BARS) {
        const g = part(RPARTS, p, rg);
        bars[k][p] = el("rect", { y: y + dy, height: 14, rx: 2, fill: c }, g);
        T(126, y + dy + 11, text, "end", { fill: "var(--muted)" }, g);
      }
    }
    attachLabels(svg, box, RPARTS);
    const layBox = h("div", {}, `<div class="fig-controls"><button type="button" data-m="lay">Lay the inertia force on the gas force</button></div>
      <p class="fig-state" aria-live="polite" data-r="said"></p>`);
    box.appendChild(layBox);                                  // under the bars it moves, so both are in view on a phone

    // the big end, beside the bars: direction of the load at the chosen position
    const box2 = h("div", { class: "fig-engine" });
    host.appendChild(box2);
    box2.innerHTML = `<div class="fig-controls" role="group" aria-label="Crank position">
        <button type="button" data-pos="fire">TDC, compression stroke</button>
        <button type="button" data-pos="exh">TDC, exhaust stroke</button>
        <button type="button" data-pos="bdc">BDC, end of intake stroke</button></div>`;
    const svg2 = el("svg", { viewBox: "0 0 420 296", role: "group", "aria-label": "The rod's big end clamped round the crankpin by the rod cap and two rod bolts, with an arrow for the direction of the load on the rod" }, box2);
    const anchors = {};
    const be = bigEnd(svg2, BPARTS, anchors);
    const loadG = part(BPARTS, "load", svg2);
    const shaft = el("line", { x1: be.loadX, x2: be.loadX, stroke: "var(--ink)", "stroke-width": 7 }, loadG);
    const head = el("path", { stroke: "var(--panel)", "stroke-width": 1 }, loadG);
    const loadText = el("text", Object.assign({ x: 132, y: 42, "font-size": 13, "text-anchor": "end" }, MONO), loadG);
    const labels2 = el("g", {}, svg2);
    labelColumn(labels2, [
      ["rod", anchors.rod, "Connecting rod"],
      ["shellU", anchors.shellU, ["Rod bearing shell", "(upper half)"]],
      ["crankpin", anchors.crankpin, "Crankpin"],
      ["shellL", anchors.shellL, ["Rod bearing shell", "(lower half)"]],
      ["cap", anchors.cap, "Rod cap"],
      ["bolt", anchors.bolt, "Rod bolt"],
    ], 280, "right", 22, 13, 60, 288);
    attachLabels(svg2, box2, BPARTS);
    const say = h("p", { class: "fig-state", "aria-live": "polite" });
    box2.appendChild(say);
    partsKey(box2, BPARTS, ["rod", "shellU", "crankpin", "shellL", "cap", "bolt", "load"]);

    const side = h("div", { class: "fig-side fig-wide" });
    host.appendChild(side);
    side.innerHTML = `
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <label class="fig-speed">Engine speed: <span data-r="spd"></span> <input type="range" min="0" max="100" value="90" data-a="spd"></label>
      <label class="fig-speed">Load: <span data-r="load"></span> <input type="range" min="0" max="100" value="100" data-a="load"></label>
      <p class="fig-hint">Relative sizes for an illustrative diesel, not to scale and not this engine's numbers. The big end shows only the direction of the load, never its size; click a row or a button to choose the position.</p>`;
    const R_ = k => side.querySelector(`[data-r="${k}"]`), spd = side.querySelector('[data-a="spd"]'), ld = side.querySelector('[data-a="load"]');
    const Rr = 3.5;
    let pos = "fire";
    function setBar(r, v) {
      const w = Math.abs(v) * S;
      r.setAttribute("x", v >= 0 ? Z : Z - w); r.setAttribute("width", Math.max(0.5, w));
    }
    function showLoad(v) {                                   // direction only: fixed arrow size
      const mark = (gs, cls) => [].concat(gs).flat().forEach(g => g.classList.add(cls));
      svg2.querySelectorAll(".l03-push, .l03-pull").forEach(n => n.classList.remove("l03-push", "l03-pull"));
      for (const k in rowBox) rowBox[k].setAttribute("opacity", k === pos ? 1 : 0);
      box2.querySelectorAll("[data-pos]").forEach(b => b.classList.toggle("primary", b.dataset.pos === pos));
      const x = be.loadX, c = v > 0 ? "var(--ink)" : "var(--exhaust)";
      loadG.style.display = Math.abs(v) < 0.5 ? "none" : "";
      if (Math.abs(v) < 0.5) {
        say.textContent = "About zero: almost no load on the rod at this position (the engine is barely turning).";
        return;
      }
      const yTail = v > 0 ? 28 : 92, yTip = v > 0 ? 92 : 28, d = v > 0 ? 1 : -1;
      shaft.setAttribute("y1", yTail); shaft.setAttribute("y2", yTip - d * 12); shaft.style.stroke = c;
      head.setAttribute("d", `M${x - 11} ${yTip - d * 16} L${x} ${yTip} L${x + 11} ${yTip - d * 16} Z`); head.style.fill = c;
      loadText.innerHTML = "";
      (v > 0 ? ["Rod pushed", "toward the", "crankpin"] : ["Rod pulled", "away from the", "crankpin"]).forEach((s, i) => {
        const sp = el("tspan", { x: 132, dy: i ? 16 : 0 }, loadText); sp.textContent = s; });
      loadText.style.fill = c;
      if (v > 0) {
        mark(be.shellU, "l03-push");
        say.textContent = "Pushed: the rod presses toward the crankpin, and the push goes through the upper bearing shell onto the crankpin. The rod bolts are not in this path.";
      } else {
        mark([be.shellL, be.cap].concat(be.bolts), "l03-pull");
        say.textContent = "Pulled: the rod is pulled away from the crankpin. The crankpin holds back the rod cap through the lower bearing shell, so the rod bolts that hold the cap on carry the pull.";
      }
    }
    let net = {}, gas = {}, inert = {};
    function update() {
      const sp = +spd.value / 100, load = +ld.value / 100;
      const iT = 20 * sp * sp * (1 + 1 / Rr), iB = 20 * sp * sp * (1 - 1 / Rr);         // inertia stays below the compression push
      gas = { fire: 60 + 60 * load, exh: 0, bdc: 0 };
      inert = { fire: -iT, exh: -iT, bdc: iB };                                    // signed effect on rod compression
      for (const k of ["fire", "exh", "bdc"]) {
        net[k] = gas[k] + inert[k];
        setBar(bars[k].gas, gas[k]);
        setBar(bars[k].inertia, inert[k]);
        setBar(bars[k].net, net[k]);
        bars[k].net.style.fill = net[k] < 0 ? "var(--exhaust)" : "var(--metal-dark)";
      }
      R_("spd").textContent = sp < 0.34 ? "low" : sp < 0.67 ? "medium" : "high";
      R_("load").textContent = load < 0.34 ? "light" : load < 0.67 ? "medium" : "full";
      const word = v => Math.abs(v) < 0.5 ? "about zero" : (v < 0 ? "pulled" : "pushed") + (Math.abs(v) < 15 ? ", lightly" : Math.abs(v) < 60 ? ", moderately" : ", hard");
      R_("state").textContent = `Load on the rod: TDC on the compression stroke ${word(gas.fire + inert.fire)}; TDC on the exhaust stroke ${word(gas.exh + inert.exh)}; BDC at the end of the intake stroke ${word(gas.bdc + inert.bdc)}.`;
      showLoad(net[pos]);
    }
    // Lay the inertia force on the gas force, at the chosen position and the current speed and load: a copy of the row's
    // inertia bar rises onto the gas bar's line with its tail at the gas bar's tip, pointing the way it acts; then what is
    // left, measured from zero, is outlined and drops onto the row's own load bar, which it covers exactly.
    const RY = { fire: 40, exh: 140, bdc: 240 };
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, svg);
    layer.style.display = "none";
    const copy = el("rect", { height: 14, rx: 2, fill: "var(--intake)", "fill-opacity": 0.45, stroke: "var(--intake)", "stroke-width": 2, "stroke-dasharray": "5 3" }, layer);
    const left = el("rect", { height: 14, rx: 2, fill: "none", "stroke-width": 2.5, "stroke-dasharray": "5 3" }, layer);
    let mv = null;
    const span = (r, a, b, y) => {                           // a rectangle from x = a to x = b (either order) at height y
      r.setAttribute("x", Math.min(a, b).toFixed(2)); r.setAttribute("width", Math.max(0.5, Math.abs(b - a)).toFixed(2)); r.setAttribute("y", y.toFixed(2));
    };
    const ease = p => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, p)));
    // says what the inertia part does to the load on the rod (adds to the push, takes away from it, or pulls), never which
    // way the inertia force itself points: the lesson defines that force as the one the reversal needs
    function sentence(m) {
      const pulled = m.n < 0, tdc = m.k !== "bdc";
      if (Math.abs(m.i) < 0.5) return "The engine is barely turning, so the inertia part is almost zero: the load on the rod is the gas force alone" + (m.g < 0.5 ? ", about zero here." : ".");
      if (!tdc) return "At BDC the inertia part adds to the push on the rod: the rod has to push the piston up for its reversal. At the end of the intake stroke there is almost no gas force, so all of the push comes from the reversal.";
      if (m.g < 0.5) return "At TDC on the exhaust stroke there is almost no gas force to take the inertia part away from, so it pulls on the rod: the rod is pulled (tension) by the whole inertia force.";
      return pulled
        ? "At TDC the inertia part takes away from the push on the rod; here it is larger than the gas force, so the rod is pulled (tension)."
        : "At TDC the inertia part takes away from the push on the rod: the gas force supplies the piston's reversal, and what is left still pushes the rod (compression), by less than the gas force.";
    }
    const move = oneMove(host, layBox.querySelector('[data-m="lay"]'), layBox.querySelector('[data-r="said"]'), layer, {
      T: 2400,
      start: () => {
        mv = { k: pos, y: RY[pos], g: gas[pos], i: inert[pos], n: net[pos] };
        left.style.stroke = mv.n < 0 ? "var(--exhaust)" : "var(--ink)";
      },
      frame: p => {
        const a = ease(p / 0.5), c = ease((p - 0.6) / 0.4);  // rise onto the gas bar; then the rest drops onto the load bar
        const tail = Z + a * mv.g * S;
        span(copy, tail, tail + mv.i * S, mv.y + 36 - 20 * a);
        span(left, Z, Z + mv.n * S, mv.y + 16 + 40 * c);
        left.style.display = p >= 0.5 ? "" : "none";
      },
      done: () => sentence(mv),
    });
    const said = layBox.querySelector('[data-r="said"]'), quiet = () => { move.stop(); said.textContent = ""; };   // the sentence fits one case only
    const choose = k => { quiet(); pos = k; showLoad(net[pos]); };
    svg.querySelectorAll("[data-row]").forEach(r => r.addEventListener("click", () => choose(r.dataset.row)));
    box2.querySelectorAll("[data-pos]").forEach(b => b.addEventListener("click", () => choose(b.dataset.pos)));
    spd.addEventListener("input", () => { quiet(); update(); }); ld.addEventListener("input", () => { quiet(); update(); });
    update();
  }

  // ---------------------------------------------------------------- same displacement, same mean piston speed
  /* Two cylinders with the same displacement: strokes 3 and 2 units (an example), so the bores are in the ratio
     1 : sqrt(1.5) (bore^2 x stroke equal); both rods are 3.5 crank radii long. Run at the same mean piston speed, the
     tall one makes 2 turns while the short one makes 3, both from TDC to TDC; each piston's distance travelled is the
     exact slider-crank distance at that moment (4r per turn), 12 units for both at the end. */
  const SPARTS = {
    wall: ["Cylinder wall", "The bore the piston slides in."],
    piston: ["Piston", "Goes up and down once each turn: two strokes per turn."],
    rod: ["Connecting rod", "Joins the piston to the crankpin. In both cylinders it is 3.5 times the crank radius."],
    crank: ["Crank throw", "Turns at a steady speed. Its crank radius is half the stroke."],
    bore: ["Bore", "The width of the cylinder. The short cylinder is wider, so that both have the same displacement."],
    stroke: ["Stroke", "How far the piston goes from TDC to BDC: 3 units in the tall cylinder, 2 in the short one."],
    travel: ["Distance travelled", "How far the piston has moved, up and down added together, since the start. Each mark is one stroke."],
    turns: ["Turn counter", "How many whole turns the crank has made since the start."],
  };
  const travelled = (th, r, R) => {                       // distance the pin has moved since TDC, for a crank angle th (degrees)
    const s = t => sliderCrank(t, r, R).s, f = Math.floor(th / 360), t = th - 360 * f;
    return f * 4 * r + (t <= 180 ? s(0) - s(t) : 2 * r + s(t) - s(180));
  };
  function strokeSpeed(host) {
    host.classList.add("fig", "fig-strokespeed");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 420 404", role: "group", "aria-label": "Two cylinders with the same displacement, one tall and narrow, one short and wide, with bore and stroke marked, a bar for the distance each piston has travelled and a turn counter for each" }, box);
    const U = 30, DU = 20, RR = 3.5, YC = 318, YB = 318;     // px per unit (drawing), px per unit (bars), rod ratio, crank axis, bar base
    const T = (x, y, s, a, extra, parent) => { const t = el("text", Object.assign({ x, y, "text-anchor": a || "start", "font-size": 13 }, MONO, extra || {}), parent || svg); t.textContent = s; return t; };
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, svg);
    layer.style.display = "none";
    const cyl = [
      { k: "tall", S: 3, B: 2.2, x: 86, bar: 152, name: "narrow, long stroke", turns: 2 },
      { k: "short", S: 2, B: 2.2 * Math.sqrt(1.5), x: 282, bar: 350, name: "wide, short stroke", turns: 3 },
    ].map(c => {
      const r = c.S / 2 * U, l = RR * r, bw = c.B * U, crown = YC - r - l - 14, head = crown - 5, bdcCrown = crown + 2 * r;
      const g = { r, l, bw };
      T(c.x, 18, c.name, "middle", { fill: "var(--muted)" });
      const wall = part(SPARTS, "wall", svg);
      for (const x of [c.x - bw / 2 - 8, c.x + bw / 2]) el("rect", { x, y: head, width: 8, height: bdcCrown + 40 + 6 - head, fill: "var(--metal)" }, wall);
      el("rect", { x: c.x - bw / 2 - 8, y: head - 10, width: bw + 16, height: 10, fill: "var(--metal-dark)" }, wall);
      el("line", { x1: c.x - bw / 2, x2: c.x + bw / 2, y1: bdcCrown, y2: bdcCrown, stroke: "var(--muted)", "stroke-dasharray": "3 3" }, svg);
      el("circle", { cx: c.x, cy: YC, r, fill: "none", stroke: "var(--line)", "stroke-dasharray": "3 4" }, svg);
      const bo = part(SPARTS, "bore", svg), by = head - 22;
      el("line", { x1: c.x - bw / 2 + 2, x2: c.x + bw / 2 - 2, y1: by, y2: by, stroke: "var(--ink)", "stroke-width": 1.5 }, bo);
      el("path", { d: `M${c.x - bw / 2} ${by} l8 -4 v8 z M${c.x + bw / 2} ${by} l-8 -4 v8 z`, fill: "var(--ink)" }, bo);
      for (const x of [c.x - bw / 2, c.x + bw / 2]) el("line", { x1: x, x2: x, y1: by - 6, y2: head - 12, stroke: "var(--muted)", "stroke-width": 0.8 }, bo);
      T(c.x, by - 8, "bore", "middle", {}, bo);
      const st = part(SPARTS, "stroke", svg), sx = c.x - bw / 2 - 20;
      for (const y of [crown, bdcCrown]) el("line", { x1: sx - 5, x2: c.x - bw / 2 - 9, y1: y, y2: y, stroke: "var(--muted)", "stroke-width": 0.8, "stroke-dasharray": "2 3" }, st);
      el("line", { x1: sx, x2: sx, y1: crown + 2, y2: bdcCrown - 2, stroke: "var(--ink)", "stroke-width": 1.5 }, st);
      el("path", { d: `M${sx} ${crown} l-4 8 h8 z M${sx} ${bdcCrown} l-4 -8 h8 z`, fill: "var(--ink)" }, st);
      const sl = T(sx - 7, (crown + bdcCrown) / 2, `stroke ${c.S}`, "middle", {}, st);
      sl.setAttribute("transform", `rotate(-90 ${sx - 7} ${(crown + bdcCrown) / 2})`);
      g.crankG = part(SPARTS, "crank", svg);
      g.crank = el("line", { x1: c.x, y1: YC, stroke: "var(--metal)", "stroke-width": 12, "stroke-linecap": "round" }, g.crankG);
      g.rodG = part(SPARTS, "rod", svg);
      g.rod = el("line", { stroke: "var(--metal-dark)", "stroke-width": 7, "stroke-linecap": "round" }, g.rodG);
      g.pistonG = part(SPARTS, "piston", svg);
      g.piston = el("rect", { x: c.x - bw / 2, width: bw, height: 40, rx: 3, fill: "var(--metal)", stroke: "var(--metal-dark)" }, g.pistonG);
      g.pin = el("circle", { r: 4, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.2 }, g.pistonG);
      g.cp = el("circle", { r: 5, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.2 }, g.crankG);
      el("circle", { cx: c.x, cy: YC, r: 6, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.2 }, g.crankG);
      // the distance bar: an empty frame 12 units tall with a mark at every stroke; its fill is part of the move
      const tr = part(SPARTS, "travel", svg), top = YB - 12 * DU;
      el("rect", { x: c.bar, y: top, width: 16, height: 12 * DU, fill: "none", stroke: "var(--ink)", "stroke-width": 1 }, tr);
      for (let d = c.S; d < 12; d += c.S) el("line", { x1: c.bar, x2: c.bar + 16, y1: YB - d * DU, y2: YB - d * DU, stroke: "var(--ink)", "stroke-width": 0.8 }, tr);
      T(c.bar + 21, YB + 4, "0", "start", { fill: "var(--muted)" }, tr);
      T(c.bar + 21, top + 4, "12", "start", { fill: "var(--muted)" }, tr);
      g.fill = el("rect", { x: c.bar + 2, width: 12, fill: "var(--brass)" }, layer);
      const tg = el("g", { "data-part": "turns", class: "fig-part" }, layer);
      g.count = T(c.x, 396, "", "middle", {}, tg);
      return Object.assign(c, { g, crown, bdcCrown, head, top });
    });
    el("line", { x1: cyl[0].bar - 4, x2: cyl[1].bar + 20, y1: cyl[0].top, y2: cyl[0].top, stroke: "var(--line)", "stroke-dasharray": "2 4" }, svg);
    svg.appendChild(layer);                                  // the move's bars and counters over the drawing
    attachLabels(svg, box, SPARTS);
    partsKey(box, SPARTS, ["wall", "piston", "rod", "crank", "bore", "stroke", "travel", "turns"]);
    function pose(c, th) {                                   // the drawing at crank angle th (degrees from TDC; may exceed 360)
      const k = sliderCrank(th, c.g.r, RR), P = YC - k.s, C = { x: c.x + k.cx, y: YC - k.cy };
      c.g.piston.setAttribute("y", (P - 14).toFixed(2));
      c.g.pin.setAttribute("cx", c.x); c.g.pin.setAttribute("cy", P.toFixed(2));
      c.g.rod.setAttribute("x1", c.x); c.g.rod.setAttribute("y1", P.toFixed(2)); c.g.rod.setAttribute("x2", C.x.toFixed(2)); c.g.rod.setAttribute("y2", C.y.toFixed(2));
      c.g.crank.setAttribute("x2", C.x.toFixed(2)); c.g.crank.setAttribute("y2", C.y.toFixed(2));
      c.g.cp.setAttribute("cx", C.x.toFixed(2)); c.g.cp.setAttribute("cy", C.y.toFixed(2));
      const d = travelled(th, c.S / 2, RR) * DU;
      c.g.fill.setAttribute("y", (YB - d).toFixed(2)); c.g.fill.setAttribute("height", d.toFixed(2));
      c.g.count.textContent = `turns: ${Math.floor(th / 360 + 1e-9)}`;
    }
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    const REST = "Same displacement: the tall cylinder's stroke is 3 units, the short one's 2, and the short one's bore is wider to make up for it.";
    side.innerHTML = `
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <div class="fig-controls"><button type="button" data-m="run">Run both at the same mean piston speed</button></div>
      <p class="fig-hint">Hover or tap a part, or use the list under the drawing.</p>`;
    side.querySelector('[data-r="state"]').textContent = REST;
    oneMove(host, side.querySelector('[data-m="run"]'), side.querySelector('[data-r="state"]'), layer, {
      T: 4800,
      frame: p => cyl.forEach(c => pose(c, 360 * c.turns * p)),
      clear: () => cyl.forEach(c => pose(c, 0)),
      done: "Both pistons travelled 12 units in the same time, so their mean piston speeds are equal, but the short-stroke crank made 3 turns to the long-stroke crank's 2.",
    });
    cyl.forEach(c => pose(c, 0));
  }

  // ---------------------------------------------------------------- twice the rpm, counted
  /* One reversal, from a quarter turn before TDC, going up, to a quarter turn after, going down (crank 90 degrees either
     side of TDC; with a finite rod the piston is a little below mid-stroke there, which does not matter here): the
     piston's speed goes from r*omega upward to r*omega downward (exactly, whatever the rod length, since cos(theta) = 0
     there), a change of 2 r omega, in half a turn. Drawn as a block one unit of time wide and one unit of speed change high,
     with a straight ramp: the average over the reversal. At twice the rpm every speed is twice as large and every time
     half as long, so the change is twice as large and takes half the time; carried on at that steepness for the original
     time it reaches four units: four unit blocks, counted. */
  const TPARTS = {
    unit: ["One reversal", "From a quarter turn before TDC, going up, to a quarter turn after, going down. Its height is how much the piston's speed changes; its width is how long that takes."],
    ramp: ["Speed change so far", "Drawn straight: the average over the reversal. How steep it is says how quickly the speed changes: the acceleration."],
    axes: ["Time and speed change", "Time runs to the right; the change of the piston's speed since the reversal began goes up. No numbers: only sizes are compared."],
  };
  function twiceRpm(host) {
    host.classList.add("fig", "fig-twice");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 440 352", role: "group", "aria-label": "One reversal of the piston drawn as a block: its height is the change of the piston's speed, its width the time it takes" }, box);
    const X0 = 70, Y0 = 296, WU = 140, HU = 62, SX = X0 + WU + 24, FS = 15;
    const T = (x, y, s, a, extra, parent) => { const t = el("text", Object.assign({ x, y, "text-anchor": a || "start", "font-size": FS }, MONO, extra || {}), parent || svg); t.textContent = s; return t; };
    const f2 = v => v.toFixed(2);
    const rect = (r, x, y, w, hh) => { r.setAttribute("x", f2(x)); r.setAttribute("y", f2(y)); r.setAttribute("width", f2(w)); r.setAttribute("height", f2(hh)); };
    const ax = part(TPARTS, "axes", svg);
    el("line", { x1: X0, x2: 426, y1: Y0, y2: Y0, stroke: "var(--ink)", "stroke-width": 1.2 }, ax);
    el("path", { d: `M434 ${Y0} l-10 -5 v10 z`, fill: "var(--ink)" }, ax);
    el("line", { x1: X0, x2: X0, y1: Y0, y2: 38, stroke: "var(--ink)", "stroke-width": 1.2 }, ax);
    el("path", { d: `M${X0} 30 l-5 10 h10 z`, fill: "var(--ink)" }, ax);
    T(X0 - 10, 20, "change of the piston's speed", "start", {}, ax);
    T(432, Y0 - 10, "time", "end", {}, ax);
    const ug = part(TPARTS, "unit", svg);
    el("rect", { x: X0, y: Y0 - HU, width: WU, height: HU, fill: "var(--ink)", "fill-opacity": 0.07, stroke: "var(--muted)", "stroke-width": 1.5, "stroke-dasharray": "5 3", "data-k": "unit" }, ug);
    T(X0 + WU / 2, Y0 + 22, "time for one reversal", "middle", {}, ug);
    const sc = T(X0 + WU + 8, Y0 - HU / 2 + 5, "speed change", "start", { "data-k": "sc" }, ug);
    const rg = part(TPARTS, "ramp", svg);
    el("line", { x1: X0, y1: Y0, x2: X0 + WU, y2: Y0 - HU, stroke: "var(--muted)", "stroke-width": 2.5, "data-k": "unitRamp" }, rg);
    // the move
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, svg);
    layer.style.display = "none";
    const copies = [0, 1, 2, 3].map(k => {
      const g = el("g", { "data-k": "copy" }, layer);
      const r = el("rect", { fill: "var(--intake)", "fill-opacity": 0.22, stroke: "var(--intake)", "stroke-width": 1.5 }, g);
      const n = T(0, 0, String(k + 1), "middle", { "font-size": 18, "font-weight": 600 }, g);
      return { g, r, n };
    });
    const blk = el("rect", { fill: "var(--exhaust)", "fill-opacity": 0.18, stroke: "var(--exhaust)", "stroke-width": 2, "data-k": "block" }, layer);
    const ramp = el("line", { x1: X0, y1: Y0, stroke: "var(--exhaust)", "stroke-width": 3.5, "stroke-linecap": "round", "data-k": "ramp" }, layer);
    // past the doubled block the ramp is dashed: the same steepness carried on, no longer part of one reversal
    const rampOn = el("line", { stroke: "var(--exhaust)", "stroke-width": 2.5, "stroke-dasharray": "7 5", "data-k": "rampOn" }, layer);
    const reach = el("line", { stroke: "var(--exhaust)", "stroke-width": 1.2, "stroke-dasharray": "3 3", "data-k": "reach" }, layer);
    const twice = T(X0 + WU + 8, Y0 - HU + 5, "twice the speed change", "start", { fill: "var(--exhaust)", "data-k": "twice" }, layer);
    const half = T(X0 + WU / 4, Y0 + 44, "in half the time", "middle", { fill: "var(--exhaust)", "data-k": "half" }, layer);
    attachLabels(svg, box, TPARTS);
    partsKey(box, TPARTS, ["unit", "ramp", "axes"]);
    // phases in ms: grow, pause, squeeze, pause, two unit blocks stacked, then the ramp carries on as two more are stacked
    const GROW = 1000, P1 = 1700, SQ = 2700, P2 = 3400, C2 = 4200, END = 5800;
    const ease = p => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, p)));
    const show = (n, v) => { n.style.display = v ? "" : "none"; };
    const frame = p => {
      const t = p * END;
      const hgt = HU * (1 + ease(t / GROW)), wid = WU * (1 - 0.5 * ease((t - P1) / (SQ - P1)));
      rect(blk, X0, Y0 - hgt, wid, hgt);
      const rx = t < C2 ? wid : WU / 2 + (WU / 2) * Math.min(1, (t - C2) / (END - C2));   // the ramp keeps the block's steepness
      const ry = hgt * rx / wid;
      const sx = Math.min(rx, wid), sy = hgt * sx / wid;                                 // the solid part ends with the block
      ramp.setAttribute("x2", f2(X0 + sx)); ramp.setAttribute("y2", f2(Y0 - sy));
      show(rampOn, rx > wid + 0.5);
      rampOn.setAttribute("x1", f2(X0 + sx)); rampOn.setAttribute("y1", f2(Y0 - sy)); rampOn.setAttribute("x2", f2(X0 + rx)); rampOn.setAttribute("y2", f2(Y0 - ry));
      twice.setAttribute("x", f2(X0 + wid + 8)); twice.setAttribute("y", f2(Y0 - hgt + 5));   // beside the doubled block's top
      copies.forEach((c, k) => {
        const t0 = k < 2 ? P2 + 400 * k : C2 + 800 * (k - 2), d = k < 2 ? 400 : 800, s = Math.min(1, (t - t0) / d);
        show(c.g, s > 0); show(c.n, s >= 1);
        const x = X0 + ease(s) * (SX - X0), y = (Y0 - HU) + ease(s) * (-k * HU);
        rect(c.r, x, y, WU, HU); c.n.setAttribute("x", f2(x + WU / 2)); c.n.setAttribute("y", f2(y + HU / 2 + 6));
      });
      show(reach, t >= C2); reach.setAttribute("x1", f2(X0 + rx)); reach.setAttribute("x2", SX); reach.setAttribute("y1", f2(Y0 - ry)); reach.setAttribute("y2", f2(Y0 - ry));
      show(twice, t >= GROW && t < P2); show(half, t >= SQ && t < C2); show(sc, t < P2);
    };
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <p class="fig-state" aria-live="polite" data-r="state">In one reversal the piston goes from moving up to moving down. The block shows how much its speed changes, and how long that takes.</p>
      <div class="fig-controls"><button type="button" data-m="double">Double the rpm</button></div>`;
    oneMove(host, side.querySelector('[data-m="double"]'), side.querySelector('[data-r="state"]'), layer, {
      T: END, hold: 2500, frame, clear: () => show(sc, true),
      done: "At twice the rpm the speed changes twice as much in half the time; in the same time that is four times as much, so the acceleration, and the force, is four times as large.",
    });
  }

  K.register("piston-acceleration", pistonAcceleration);
  K.register("rod-load", rodLoad);
  K.register("stroke-speed", strokeSpeed);
  K.register("twice-rpm", twiceRpm);
})();
