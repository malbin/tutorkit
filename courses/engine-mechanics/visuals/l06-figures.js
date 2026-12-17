/* Figures for L06 (balance, counterweights and the vibration damper). Uses FigureKit (figure-kit.js).
   arrows-and-waves: how arrows add (opposite pulls, pulls the same way, three pulls 120 degrees apart, each from the dot and
     then tip to tail) and a turning hand with the wave its tip's height traces (once per turn; with a second, half-length hand
     turning twice as fast, twice per turn). No engine parts.
   round-and-up-down: one crank throw seen along the crankshaft, with its counterweight, rod and piston. Parts that go round are
     hatched, parts that go up and down are plain outlines. Optional pulls (the throw's parts and the counterweight, equal and
     opposite) and a heavier counterweight whose leftover pull is split into an up-and-down part and a sideways part.
   two-waves: the inertia force on the engine over one turn as a once-per-turn wave plus a twice-per-turn wave 1/R as tall,
     their sum and (dotted) the exact piston acceleration of Heywood eq. 13.17, for rod ratios 3 to 6, with the pieces at TDC and BDC.
   adding-arrows: in-line four or six: one arrow per cylinder along its throw (once per turn) and one at twice its angle, a quarter
     as long (twice per turn, rod ratio 4), tip-to-tail sums and the force on the engine (covered at first), and a side strip of
     each cylinder's force with the mirror pairs.
   crankshaft-twist: a six-throw crankshaft with a painted line, a flywheel and a vibration damper; a power stroke's push winds
     the shaft up and it springs back (damped, exaggerated, slowed down); the twist grows with the length of shaft the push has to turn.
   damper-inside: half sections and end views of a bonded-rubber and a friction-clutch vibration damper, and what the outer ring
     does when the crankshaft's front end suddenly speeds up and then unwinds (illustrative motion, slowed down, no scale). The
     friction type is dry friction on the difference in speed: the heavy ring's speed changes toward the hub's only at a limited
     rate while the clutch slips, and the two lock together once their speeds match. The rubber type is a sketch.
   Live captions (aria-live) change only when the state they describe changes, or when Play stops, never on every frame.
   Every number a figure shows comes from the formulas written in this file; tools/test_fig_l06.py recomputes them in Python.
   Parts are described by shape, outline and hatching, never by colour: the page draws figures inverted in dark theme. */
(function () {
  "use strict";
  const K = window.FigureKit;
  if (!K) return;
  const { el, h, part, attachLabels, partsKey, oneMove } = K;
  const rad = d => d * Math.PI / 180;
  const MONO = { "font-family": "var(--mono)", fill: "var(--ink)" };
  const STILL = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  let UID = 0;
  (function addStyle() {
    if (document.getElementById("l06-figures-css")) return;
    const s = document.createElement("style");
    s.id = "l06-figures-css";
    s.textContent = `
.fig.fig-l6 { display: block; }
.l6-panels { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 18px; align-items: start; }
.l6-panel { min-width: 0; }
.l6-panel svg, .l6-box svg { width: 100%; height: auto; display: block; max-height: none; }
.l6-panel h4, .l6-box h4 { margin: 0 0 4px; font-family: var(--display); font-size: 17px; font-weight: 600; }
.l6-note { margin: 4px 0 0; font-size: 13px; line-height: 1.45; color: var(--muted); }
.l6-btns { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
.l6-btns button[aria-pressed="true"] { background: var(--ink); color: var(--panel); border-color: var(--ink); }
.l6-legend { display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 10px 0 0; padding: 0; list-style: none; font-size: 14px; }
.l6-legend li { display: flex; align-items: center; gap: 6px; min-width: 0; }
.l6-legend i { flex: none; display: inline-block; width: 30px; height: 0; border-top: 3px solid var(--ink); }
.l6-legend i.dash { border-top-style: dashed; }
.l6-legend i.dot { border-top-style: dotted; }
.l6-legend i.thin { border-top-width: 1.5px; }
.l6-legend i.cutdot { height: 5px; border: 0; background: repeating-linear-gradient(90deg, var(--panel) 0 2px, transparent 2px 5px) center / 100% 1.5px no-repeat, var(--ink); }
.l6-legend i.thick { border-top-width: 5px; }
.l6-legend i.box { width: 18px; height: 12px; border: 1.5px solid var(--ink); }
.l6-legend i.hatch { background: repeating-linear-gradient(45deg, var(--ink) 0 1.2px, var(--panel) 1.2px 4px); }
.l6-legend i.dots { background: radial-gradient(circle, var(--ink) 0 1px, transparent 1.4px) 0 0 / 5px 5px, var(--panel); }
.l6-legend i.plain { background: var(--panel); }
.l6-legend i.cross { background: var(--panel); position: relative; }
.l6-legend i.cross::before, .l6-legend i.cross::after { content: ""; position: absolute; left: 50%; top: 50%; width: 10px; height: 0; border-top: 1.5px solid var(--ink); transform: translate(-50%, -50%) rotate(45deg); }
.l6-legend i.cross::after { transform: translate(-50%, -50%) rotate(-45deg); }
.l6-flex { display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: flex-start; }
.l6-flex > .l6-svg { flex: 1 1 260px; max-width: 340px; min-width: 0; }
.l6-flex > .l6-svg.sm { flex-basis: 220px; max-width: 280px; }
.l6-flex > .l6-ctl { flex: 1 1 250px; min-width: 0; display: grid; gap: 10px; align-content: start; }
.l6-sec + .l6-sec { margin-top: 22px; padding-top: 14px; border-top: 1px solid var(--line); }
.l6-row { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px; align-items: start; margin-top: 14px; }
@media (max-width: 760px) { .l6-row { grid-template-columns: 1fr; } }
.l6-row.wide { grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); }
@media (max-width: 760px) { .l6-row.wide { grid-template-columns: 1fr; } }
.l6-cols { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }
@media (max-width: 640px) { .l6-cols { grid-template-columns: 1fr; } }
.l6-check { display: flex; gap: 8px; align-items: center; font-size: 15px; }
.l6-check input { width: 18px; height: 18px; accent-color: var(--brass); flex: none; }
.l6-check[aria-disabled="true"] { opacity: .5; }
.l6-controls { display: grid; gap: 10px; min-width: 0; }
.l6-cap { margin: 2px 0 0; font-size: 14px; line-height: 1.4; min-height: 2.8em; }
.l6-cap.on { border-left: 3px solid var(--brass); padding-left: 10px; }
.l6-eq { font-family: var(--mono); font-size: 14px; line-height: 1.6; margin: 0; }
.l6-eq b { font-weight: 600; }
.l6-strip svg { width: 100%; max-width: 420px; margin: 0 auto; }
@media (min-width: 641px) { .l6-h2 { min-height: 2.7em; } }
.l6-dim [data-k="end"], .l6-dim [data-k="num"] { opacity: .18; }
.l6-mv [data-k="end"], .l6-mv [data-k="num"], .l6-mv-g { transition: opacity .6s; }
.l6-mv-g.l6-faint { opacity: .3; }
.l6-movebtn { margin: 0 0 8px; }
`;
    (document.head || document.documentElement).appendChild(s);
  })();

  const T = (parent, x, y, s, size, extra) => {
    const t = el("text", Object.assign({ x, y, "font-size": size || 13 }, MONO, extra || {}), parent);
    t.textContent = s; return t;
  };
  const halo = t => { t.style.paintOrder = "stroke"; t.style.stroke = "var(--panel)"; t.style.strokeWidth = "3px"; t.style.strokeLinejoin = "round"; return t; };
  const fmt = (v, d) => { const s = (+v).toFixed(d == null ? 2 : d); return /^-0(\.0+)?$/.test(s) ? s.slice(1) : s; };
  const sgn = (v, d) => (v > 0.0000001 ? "+" : "") + fmt(v, d);
  const MINUS = "−";
  const mn = s => s.replace("-", MINUS);
  // direction of an angle counted clockwise from straight up, as a screen vector
  const dirOf = a => [Math.sin(rad(a)), -Math.cos(rad(a))];
  // Hatching, drawn as lines: one set of patterns per drawing (the ids must not repeat on a page).
  function patterns(svg) {
    const id = "l6p" + (++UID), defs = el("defs", {}, svg);
    const mk = (name, size, lines) => {
      const p = el("pattern", { id: `${id}-${name}`, width: size, height: size, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
      lines.forEach(y => el("line", { x1: 0, y1: y, x2: size, y2: y, stroke: "var(--ink)", "stroke-width": 1.2 }, p));
    };
    mk("hatch", 5, [0]);
    const cp = el("pattern", { id: `${id}-cross2`, width: 5, height: 5, patternUnits: "userSpaceOnUse", patternTransform: "rotate(-45)" }, defs);
    el("line", { x1: 0, y1: 0, x2: 5, y2: 0, stroke: "var(--ink)", "stroke-width": 1.2 }, cp);
    const st = el("pattern", { id: `${id}-dots`, width: 6, height: 6, patternUnits: "userSpaceOnUse" }, defs);
    el("circle", { cx: 3, cy: 3, r: 1, fill: "var(--ink)" }, st);
    const dn = el("pattern", { id: `${id}-dense`, width: 2.6, height: 2.6, patternUnits: "userSpaceOnUse" }, defs);
    el("line", { x1: 0, y1: 0, x2: 0, y2: 2.6, stroke: "var(--ink)", "stroke-width": 1.3 }, dn);
    const cov = el("pattern", { id: `${id}-cover`, width: 9, height: 9, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
    el("line", { x1: 0, y1: 0, x2: 9, y2: 0, stroke: "var(--muted)", "stroke-width": 1 }, cov);
    return { hatch: `url(#${id}-hatch)`, cross: `url(#${id}-cross2)`, dots: `url(#${id}-dots)`, dense: `url(#${id}-dense)`, cover: `url(#${id}-cover)` };
  }
  // An arrow from (x1, y1) to (x2, y2): a line and a filled head; style: width, dash, head size.
  function arrow(parent, x1, y1, x2, y2, o) {
    o = o || {};
    const w = o.width || 2, len = Math.hypot(x2 - x1, y2 - y1), g = el("g", { class: "l6-arrow" }, parent);
    if (len < 0.5) return g;
    const ux = (x2 - x1) / len, uy = (y2 - y1) / len, hl = Math.min(o.head || 6 + 1.6 * w, len * 0.6), hw = hl * 0.5;
    const bx = x2 - ux * hl, by = y2 - uy * hl;
    el("line", Object.assign({ x1, y1, x2: bx + ux * 0.5, y2: by + uy * 0.5, stroke: "var(--ink)", "stroke-width": w, "stroke-linecap": "butt" }, o.dash ? { "stroke-dasharray": o.dash } : {}), g);
    el("polygon", { points: `${x2},${y2} ${bx - uy * hw},${by + ux * hw} ${bx + uy * hw},${by - ux * hw}`, fill: o.hollow ? "var(--panel)" : "var(--ink)", stroke: "var(--ink)", "stroke-width": 1 }, g);
    if (o.back) {                                     // a second head at the start (double-headed arrow)
      const cx = x1 + ux * hl, cy = y1 + uy * hl;
      el("polygon", { points: `${x1},${y1} ${cx - uy * hw},${cy + ux * hw} ${cx + uy * hw},${cy - ux * hw}`, fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1 }, g);
    }
    return g;
  }
  // A play button that moves a value along while it is on; with reduced motion there is no play button (the slider does the job).
  // onStop runs when it stops (paused or at the end), so that a live caption skipped while playing is written once.
  function player(btn, step, onStop) {
    let on = false, raf = 0, last = 0;
    if (STILL) { btn.hidden = true; return { stop() {}, get on() { return false; } }; }
    const frame = t => {
      if (!on) return;
      const dt = Math.min(0.05, (t - last) / 1000); last = t;
      if (step(dt) === false) { stop(); return; }
      raf = requestAnimationFrame(frame);
    };
    function stop() { on = false; cancelAnimationFrame(raf); btn.textContent = btn.dataset.play; btn.setAttribute("aria-pressed", "false"); if (onStop) onStop(); }
    btn.dataset.play = btn.textContent;
    btn.addEventListener("click", () => {
      if (on) { stop(); return; }
      on = true; btn.textContent = "Pause"; btn.setAttribute("aria-pressed", "true"); last = performance.now(); raf = requestAnimationFrame(frame);
    });
    return { stop, get on() { return on; } };
  }
  const norm360 = d => ((d % 360) + 360) % 360;
  // a live caption is rewritten only when its words change, so a screen reader hears each state once
  const put = (box, text) => { if (box.textContent !== text) box.textContent = text; };

  /* ------------------------------------------------------------------------------------------------ F0 arrows and waves */
  const AP = {
    dot: ["The object pulled", "The dot stands for the thing the pulls act on, such as a box on ropes."],
    pull: ["A pull", "One arrow. Its length is how hard the pull is and it points the way the pull acts."],
    total: ["The total", "The one arrow that does the work of all the pulls together. Put the pulls tip to tail: the total runs from the first tail to the last tip."],
    level: ["The level line", "A horizontal line through the center of the turning hand. The height of the tip is measured up or down from it."],
    hand: ["The turning hand", "It turns steadily about its center. Its tip goes round in a circle."],
    height: ["Height of the tip", "How far the tip is above the level line (up is positive) or below it."],
    wave: ["The wave", "The height of the tip drawn against the angle turned, from 0° to 360°."],
  };
  const PRESETS = [
    { key: "opp", name: "Two pulls, opposite", arrows: [[270, 80], [90, 80]], same: "the two arrows point opposite ways and are equally long" },
    { key: "same", name: "Two pulls, the same way", arrows: [[90, 88], [90, 56]], same: "both arrows point the same way" },
    { key: "three", name: "Three pulls, 120° apart", arrows: [[0, 74], [120, 74], [240, 74]], same: "three equally long arrows point 120° apart" },
  ];
  function arrowsWaves(host) {
    host.classList.add("fig", "fig-l6");
    const wrap = h("div", { class: "l6-stack" });
    host.appendChild(wrap);
    // ---- panel A: adding arrows
    const A = h("div", { class: "l6-sec" });
    wrap.appendChild(A);
    A.innerHTML = `<h4>Adding arrows</h4><div class="l6-flex"><div class="fig-engine l6-svg"></div><div class="l6-ctl">
      <div class="l6-btns" role="group" aria-label="Choose the pulls">${PRESETS.map((p, i) => `<button type="button" data-p="${i}">${p.name}</button>`).join("")}</div>
      <div class="l6-btns"><button type="button" data-a="tt" aria-pressed="false">Put them tip to tail</button></div>
      <p class="l6-cap on" aria-live="polite" data-r="capA"></p></div></div>`;
    const boxA = A.querySelector(".fig-engine");
    const svgA = el("svg", { viewBox: "0 0 320 200", role: "group", "aria-label": "Arrows standing for pulls on a dot, from the dot or put tip to tail, with their total" }, boxA);
    const gA = el("g", {}, svgA);
    let pre = 0, tt = false;
    const C0 = { x: 160, y: 92 };
    function drawA() {
      gA.innerHTML = "";
      const P = PRESETS[pre], arrows = P.arrows.map(([a, l]) => ({ a, l, v: [dirOf(a)[0] * l, dirOf(a)[1] * l] }));
      const tot = arrows.reduce((s, r) => [s[0] + r.v[0], s[1] + r.v[1]], [0, 0]);
      const zero = Math.hypot(tot[0], tot[1]) < 1e-6;
      const dotAt = (x, y) => { const g = part(AP, "dot", gA); el("circle", { cx: x, cy: y, r: 7, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, g); el("circle", { cx: x, cy: y, r: 2, fill: "var(--ink)" }, g); };
      if (!tt) {
        // each arrow from the dot; arrows that lie on one line are drawn side by side so that both can be seen
        const line = pre !== 2;
        const n0 = [-dirOf(arrows[0].a)[1], dirOf(arrows[0].a)[0]];
        arrows.forEach((r, i) => {
          const off = line ? (i - 0.5) * 16 : 0, n = n0;
          const g = part(AP, "pull", gA);
          arrow(g, C0.x + n[0] * off, C0.y + n[1] * off, C0.x + n[0] * off + r.v[0], C0.y + n[1] * off + r.v[1], { width: 3 });
        });
        dotAt(C0.x, C0.y);
        if (pre === 2) {
          const r = 24, a0 = rad(0), a1 = rad(120), m = rad(60);
          el("path", { d: `M${C0.x + r * Math.sin(a0)} ${C0.y - r * Math.cos(a0)} A${r} ${r} 0 0 1 ${C0.x + r * Math.sin(a1)} ${C0.y - r * Math.cos(a1)}`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.5 }, gA);
          halo(T(gA, C0.x + 40 * Math.sin(m) + 4, C0.y - 40 * Math.cos(m) + 5, "120°", 14, { "font-weight": 700 }));
        }
        if (line) T(gA, 160, 192, "Drawn side by side so both show.", 12, { "text-anchor": "middle", fill: "var(--muted)" });
      } else {
        // tip to tail: each arrow starts where the one before it ends; centered by its bounding box
        const pts = [[0, 0]];
        arrows.forEach(r => { const q = pts[pts.length - 1]; pts.push([q[0] + r.v[0], q[1] + r.v[1]]); });
        const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
        const sx = C0.x - (Math.min(...xs) + Math.max(...xs)) / 2, sy = C0.y - (Math.min(...ys) + Math.max(...ys)) / 2;
        const S = pts.map(p => [p[0] + sx, p[1] + sy]);
        const line = pre !== 2;
        const n0 = [-dirOf(arrows[0].a)[1], dirOf(arrows[0].a)[0]];
        arrows.forEach((r, i) => {
          const n = n0, off = line && pre === 0 ? (i ? 8 : -8) : 0;
          const g = part(AP, "pull", gA);
          arrow(g, S[i][0] + n[0] * off, S[i][1] + n[1] * off, S[i + 1][0] + n[0] * off, S[i + 1][1] + n[1] * off, { width: 2.5 });
        });
        const g = part(AP, "total", gA);
        if (zero) {
          dotAt(S[0][0], S[0][1]);
          halo(T(g, S[0][0], S[0][1] + (pre === 2 ? 24 : -16), "total: zero", 14, { "text-anchor": "middle", "font-weight": 700 }));
        } else {
          const n = [0, -1], off = 18;                                   // beside the path, which it lies along
          arrow(g, S[0][0] + n[0] * off, S[0][1] + n[1] * off, S[arrows.length][0] + n[0] * off, S[arrows.length][1] + n[1] * off, { width: 5, head: 15 });
          halo(T(g, (S[0][0] + S[arrows.length][0]) / 2, S[0][1] - off - 10, "total", 14, { "text-anchor": "middle", "font-weight": 700 }));
          dotAt(S[0][0], S[0][1]);
        }
        if (pre === 2) {
          // the turn from the first arrow to the second is 120 degrees
          const tip = S[1], d0 = dirOf(0), r = 22;
          el("line", { x1: tip[0], y1: tip[1], x2: tip[0] + d0[0] * 34, y2: tip[1] + d0[1] * 34, stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "2 3" }, gA);
          el("path", { d: `M${tip[0] + d0[0] * r} ${tip[1] + d0[1] * r} A${r} ${r} 0 0 1 ${tip[0] + dirOf(120)[0] * r} ${tip[1] + dirOf(120)[1] * r}`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.5 }, gA);
          halo(T(gA, tip[0] + 34, tip[1] + 2, "120°", 14, { "font-weight": 700 }));
        }
        if (pre !== 2) T(gA, 160, 192, "Drawn slightly apart so both show.", 12, { "text-anchor": "middle", fill: "var(--muted)" });
      }
      A.querySelectorAll("[data-p]").forEach(b => b.setAttribute("aria-pressed", String(+b.dataset.p === pre)));
      A.querySelector('[data-a="tt"]').setAttribute("aria-pressed", String(tt));
      A.querySelector('[data-r="capA"]').textContent = `${P.name}: ${P.same}. ` + (!tt ? "Shown from the dot." :
        zero ? "Put tip to tail, the path comes back to where it started: total: zero." : "Put tip to tail, the total runs from the first tail to the last tip, as long as the arrows together.");
    }
    A.querySelectorAll("[data-p]").forEach(b => b.addEventListener("click", () => { pre = +b.dataset.p; drawA(); }));
    A.querySelector('[data-a="tt"]').addEventListener("click", () => { tt = !tt; drawA(); });
    attachLabels(svgA, boxA, AP);

    // ---- panel B: a turning hand and its wave
    const B = h("div", { class: "l6-sec" });
    wrap.appendChild(B);
    B.innerHTML = `<h4>A turning hand and its wave</h4>
      <div class="l6-flex"><div class="fig-engine l6-svg sm" data-r="hand"></div><div class="fig-engine l6-svg" data-r="graph"></div><div class="l6-ctl">
      <ul class="l6-legend"><li><i></i>once per turn</li><li data-r="legend2" hidden><i class="dash"></i>twice per turn</li><li><i class="thick"></i>height of the tip</li></ul>
      <dl class="fig-readout">
        <div><dt>Turned</dt><dd data-r="ang"></dd></div>
        <div><dt>Height of the tip</dt><dd data-r="h1"></dd></div>
        <div data-r="h2box" hidden><dt>Second tip (half as long)</dt><dd data-r="h2"></dd></div>
      </dl>
      <div class="l6-controls">
        <label class="fig-speed">Turn <input type="range" min="0" max="360" step="1" value="0" data-a="turn" aria-label="Turn the hand, in degrees from 0 to 360"></label>
        <div class="l6-btns"><button type="button" data-a="play" aria-pressed="false">Play</button></div>
        <label class="l6-check"><input type="checkbox" data-a="two"> Add a hand turning twice as fast</label>
      </div>
      <p class="l6-cap on" aria-live="polite" data-r="capB"></p></div></div>`;
    const R_ = k => B.querySelector(`[data-r="${k}"]`), tur = B.querySelector('[data-a="turn"]'), two = B.querySelector('[data-a="two"]');
    const svgH = el("svg", { viewBox: "0 0 260 230", role: "group", "aria-label": "A hand turning about its center with a level line through the center" }, R_("hand"));
    const svgG = el("svg", { viewBox: "0 0 260 230", role: "group", "aria-label": "Graph of the height of the hand's tip against the angle turned, from 0 to 360 degrees" }, R_("graph"));
    const gH = el("g", {}, svgH), gG = el("g", {}, svgG);
    const O = { x: 130, y: 112 }, RH = 78, GX0 = 40, GX1 = 244, GY = 112, GA = 78;
    let th = 0, second = false, playingB = false;
    const wave = (a, amp, k) => amp * Math.cos(rad(k * a));
    function drawB() {
      gH.innerHTML = ""; gG.innerHTML = "";
      // hand view
      const lg = part(AP, "level", gH);
      el("line", { x1: 4, y1: O.y, x2: 256, y2: O.y, stroke: "var(--ink)", "stroke-width": 1.2, "stroke-dasharray": "6 3" }, lg);
      halo(T(lg, 4, O.y - 6, "level", 13, { "text-anchor": "start" }));
      el("circle", { cx: O.x, cy: O.y, r: RH, fill: "none", stroke: "var(--line)", "stroke-dasharray": "2 4" }, gH);
      const tipOf = (a, l) => [O.x + l * Math.sin(rad(a)), O.y - l * Math.cos(rad(a))];
      const hg = part(AP, "hand", gH), t1 = tipOf(th, RH);
      el("line", { x1: O.x, y1: O.y, x2: t1[0], y2: t1[1], stroke: "var(--ink)", "stroke-width": 3, "stroke-linecap": "round" }, hg);
      const hh = part(AP, "height", gH);
      el("line", { x1: t1[0], y1: O.y, x2: t1[0], y2: t1[1], stroke: "var(--ink)", "stroke-width": 5, "stroke-linecap": "butt", opacity: 0.85 }, hh);
      el("circle", { cx: t1[0], cy: t1[1], r: 5.5, fill: "var(--ink)" }, hg);
      let t2 = null;
      if (second) {
        t2 = tipOf(2 * th, RH / 2);
        el("line", { x1: O.x, y1: O.y, x2: t2[0], y2: t2[1], stroke: "var(--ink)", "stroke-width": 2.5, "stroke-dasharray": "6 4" }, hg);
        el("line", { x1: t2[0] + 6, y1: O.y, x2: t2[0] + 6, y2: t2[1], stroke: "var(--ink)", "stroke-width": 3, "stroke-dasharray": "3 3" }, hh);
        el("circle", { cx: t2[0], cy: t2[1], r: 4.5, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, hg);
      }
      el("circle", { cx: O.x, cy: O.y, r: 4, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, gH);
      // graph
      const gx = a => GX0 + (GX1 - GX0) * a / 360, gy = v => GY - GA * v;
      const ax = part(AP, "wave", gG);
      el("line", { x1: GX0, y1: GY, x2: GX1, y2: GY, stroke: "var(--ink)", "stroke-dasharray": "6 3", "stroke-width": 1.2 }, ax);
      el("line", { x1: GX0, y1: gy(1) - 8, x2: GX0, y2: gy(-1) + 8, stroke: "var(--ink)", "stroke-width": 1.2 }, ax);
      [0, 90, 180, 270, 360].forEach(a => {
        el("line", { x1: gx(a), y1: GY - 4, x2: gx(a), y2: GY + 4, stroke: "var(--ink)" }, ax);
        el("line", { x1: gx(a), y1: gy(1), x2: gx(a), y2: gy(-1), stroke: "var(--line)", "stroke-dasharray": "2 4" }, ax);
        T(ax, a === 0 ? gx(a) - 6 : a === 360 ? gx(a) + 8 : gx(a), 210, `${a}°`, 12, { "text-anchor": a === 0 ? "start" : a === 360 ? "end" : "middle", fill: "var(--muted)" });
      });
      T(ax, 142, 226, "turned", 12, { "text-anchor": "middle", fill: "var(--muted)" });
      const yl = T(ax, 16, 112, "height of the tip", 12, { "text-anchor": "middle", fill: "var(--muted)" });
      yl.setAttribute("transform", "rotate(-90 16 112)");
      T(ax, GX0 - 4, gy(1) + 4, "1", 12, { "text-anchor": "end", fill: "var(--muted)" });
      T(ax, GX0 - 4, gy(-1) + 4, MINUS + "1", 12, { "text-anchor": "end", fill: "var(--muted)" });
      const trace = (amp, k) => { let d = ""; for (let a = 0; a <= th; a += 2) d += (d ? "L" : "M") + gx(a) + " " + gy(wave(a, amp, k)); return d + `L${gx(th)} ${gy(wave(th, amp, k))}`; };
      el("path", { d: trace(1, 1), fill: "none", stroke: "var(--ink)", "stroke-width": 3 }, gG);
      el("circle", { cx: gx(th), cy: gy(wave(th, 1, 1)), r: 5, fill: "var(--ink)" }, gG);
      if (second) {
        el("path", { d: trace(0.5, 2), fill: "none", stroke: "var(--ink)", "stroke-width": 2.5, "stroke-dasharray": "6 4" }, gG);
        el("circle", { cx: gx(th), cy: gy(wave(th, 0.5, 2)), r: 4.5, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, gG);
      }
      const h1 = wave(th, 1, 1), h2 = wave(th, 0.5, 2);
      R_("ang").textContent = `${th}°`;
      R_("h1").textContent = mn(fmt(h1));
      R_("h2").textContent = mn(fmt(h2));
      R_("h2box").hidden = !second; R_("legend2").hidden = !second;
      tur.setAttribute("aria-valuetext", `${th} degrees, height of the tip ${fmt(h1)}`);
      const word = v => Math.abs(v) < 0.005 ? "level" : v > 0 ? "above the level line" : "below the level line";
      if (!playingB) put(R_("capB"), `Turned ${th}°. The tip is ${word(h1)}` + (Math.abs(h1) < 0.005 ? "" : `, height ${mn(fmt(h1))} of the hand's length`) + "." +
        (second ? ` The second hand has turned ${2 * th}° (${norm360(2 * th)}° round the circle) and its tip is ${word(h2)}.` : ""));
    }
    tur.addEventListener("input", () => { th = +tur.value; drawB(); });
    two.addEventListener("change", () => { second = two.checked; drawB(); });
    let ph = 0;
    player(B.querySelector('[data-a="play"]'), dt => {
      if (ph >= 360 || Math.round(ph) !== th) ph = th >= 360 ? 0 : th;           // start again from the slider's place
      playingB = true; ph = Math.min(360, ph + 60 * dt); th = Math.round(ph); tur.value = th; drawB(); return th < 360;
    }, () => { playingB = false; drawB(); });
    attachLabels(svgH, R_("hand"), AP); attachLabels(svgG, R_("graph"), AP);
    drawA(); drawB();
  }

  /* ------------------------------------------------------------------------------------------------ F1 parts that go round, parts that go up and down */
  const RP = {
    crankshaft: ["Crankshaft", "Seen from its end: the center is the line it turns about. The crankpin goes round it in a circle, and the throw and counterweight go with it."],
    main: ["Main journal", "On the crankshaft's center line, so it turns in place. Marked here with a cross."],
    throw: ["Crank throw", "The crankpin and the two side pieces that hold it out from the center. Seen from the end, the side piece hides the other one."],
    crankpin: ["Crankpin", "The offset pin the big end of the connecting rod turns on. It goes round the center in a circle (the dotted circle)."],
    bigend: ["Big end", "The round end of the connecting rod that fits round the crankpin. It goes round with the crankpin."],
    rod: ["Connecting rod", "Joins the piston to the crankpin. Its big end goes round with the crankpin and its upper end goes up and down with the piston, so it belongs to both groups. This drawing does not show where one stops and the other starts."],
    counterweight: ["Counterweight", "A weight on the crankshaft, 180° from its throw, on the other side of the center."],
    piston: ["Piston", "Slides up and down in the cylinder. Its rings and its pin go with it."],
    pin: ["Piston pin", "Joins the piston to the upper end of the connecting rod."],
    cylinder: ["Cylinder", "The round bore the piston slides in, drawn here as two walls and the head at the top."],
    tdc: ["TDC", "Top dead center: the piston's highest place. The line marks the top of the piston there."],
    bdc: ["BDC", "Bottom dead center: the piston's lowest place. The line marks the top of the piston there."],
    pulls: ["The pulls", "Each part going round pulls the crankshaft outward along its own throw, and the pull turns with the crankshaft."],
  };
  const R1 = { A: 40, L: 160, OX: 140, OY: 322, CWr: 60, CWr2: 82 };
  function roundUpDown(host) {
    host.classList.add("fig", "fig-l6");
    const row = h("div", { class: "l6-row" });
    host.appendChild(row);
    const left = h("div", { class: "fig-engine l6-box" });
    const side = h("div", { class: "l6-controls" });
    row.appendChild(left); row.appendChild(side);
    const W = 280, H = 458, O = { x: R1.OX, y: R1.OY }, A = R1.A, L = R1.L;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "group", "aria-label": "One crank throw seen along the crankshaft, with its counterweight, connecting rod and piston in a cylinder above" }, left);
    const pat = patterns(svg), g = el("g", {}, svg);
    side.innerHTML = `
      <dl class="fig-readout">
        <div><dt>Crank angle</dt><dd data-r="ang"></dd></div>
        <div><dt>Piston</dt><dd class="small" data-r="pis"></dd></div>
      </dl>
      <label class="fig-speed">Turn the crankshaft <input type="range" min="0" max="360" step="1" value="30" data-a="turn" aria-label="Turn the crankshaft, crank angle in degrees from 0 to 360"></label>
      <label class="l6-check"><input type="checkbox" data-a="pulls"> Show the pulls</label>
      <label class="l6-check" data-r="hvbox"><input type="checkbox" data-a="heavy"> Heavier counterweight</label>
      <p class="l6-cap on" aria-live="polite" data-r="cap"></p>
      <div data-r="split" hidden>
        <div class="fig-engine l6-box"><h4>The leftover pull, in two parts</h4></div>
        <dl class="fig-readout">
          <div><dt>Leftover pull</dt><dd data-r="lo"></dd></div>
          <div><dt>Up-and-down part</dt><dd data-r="ud"></dd></div>
          <div><dt>Sideways part</dt><dd data-r="sw"></dd></div>
        </dl>
        <ul class="l6-legend"><li><i class="thick"></i>up-and-down part: along the cylinder</li><li><i class="dot thick"></i>sideways force: no piston force to cancel it</li></ul>
        <p class="l6-note" data-r="splitnote"></p>
      </div>
      <ul class="l6-legend">
        <li><i class="box hatch"></i>goes round with the crankshaft</li>
        <li><i class="box plain"></i>goes up and down</li>
        <li><i class="box cross"></i>on the center line</li>
        <li><i class="dot thin"></i>path of the crankpin</li>
        <li data-r="lgA" hidden><i></i>pull of the parts that go round</li>
        <li data-r="lgB" hidden><i class="dash"></i>pull of the counterweight</li>
      </ul>
      <p class="l6-note">The rod belongs to both: its big end goes round, its upper end goes up and down. Where the rod's weight is counted as one or the other is not drawn.</p>`;
    const Rr = k => side.querySelector(`[data-r="${k}"]`), sl = side.querySelector('[data-a="turn"]');
    const chkP = side.querySelector('[data-a="pulls"]'), chkH = side.querySelector('[data-a="heavy"]');
    const splitBox = Rr("split").querySelector(".fig-engine");
    const svg2 = el("svg", { viewBox: "0 0 260 176", role: "group", "aria-label": "The leftover pull of a heavier counterweight split into an up-and-down part along the cylinder and a sideways part" }, splitBox);
    let th = +sl.value, pulls = false, heavy = false;
    const slide = a => {                       // piston pin height above the crank center, and the crankpin
      const t = rad(a), s = A * Math.cos(t) + Math.sqrt(L * L - A * A * Math.sin(t) ** 2);
      return { s, C: [O.x + A * Math.sin(t), O.y - A * Math.cos(t)] };
    };
    const sector = (r0, r1, a0, a1) => {
      const P = (r, a) => `${O.x + r * Math.sin(rad(a))} ${O.y - r * Math.cos(rad(a))}`;
      return `M${P(r1, a0)} A${r1} ${r1} 0 0 1 ${P(r1, a1)} L${P(r0, a1)} A${r0} ${r0} 0 0 0 ${P(r0, a0)} Z`;
    };
    function draw() {
      g.innerHTML = "";
      const k = slide(th), C = k.C, P = [O.x, O.y - k.s];
      const k0 = slide(0), k1 = slide(180);
      const crownTDC = O.y - k0.s - 30, crownBDC = O.y - k1.s - 30;
      // cylinder
      const cg = part(RP, "cylinder", g);
      el("line", { x1: O.x - 25, y1: crownTDC - 24, x2: O.x - 25, y2: crownBDC + 78, stroke: "var(--ink)", "stroke-width": 2.5 }, cg);
      el("line", { x1: O.x + 25, y1: crownTDC - 24, x2: O.x + 25, y2: crownBDC + 78, stroke: "var(--ink)", "stroke-width": 2.5 }, cg);
      el("line", { x1: O.x - 33, y1: crownTDC - 24, x2: O.x + 33, y2: crownTDC - 24, stroke: "var(--ink)", "stroke-width": 5 }, cg);
      // TDC and BDC lines (top of the piston)
      for (const [y, name, key] of [[crownTDC, "TDC", "tdc"], [crownBDC, "BDC", "bdc"]]) {
        const tg = part(RP, key, g);
        el("line", { x1: O.x - 70, y1: y, x2: O.x + 62, y2: y, stroke: "var(--muted)", "stroke-dasharray": "3 4" }, tg);
        T(tg, O.x + 100, y + 4, name, 13, { "text-anchor": "start", fill: "var(--muted)" });
        el("line", { x1: O.x + 66, y1: y, x2: O.x + 96, y2: y, stroke: "var(--muted)", "stroke-dasharray": "3 4" }, tg);
      }
      // the up-and-down double arrow along the cylinder
      arrow(g, O.x + 50, crownTDC + 6, O.x + 50, crownBDC + 54, { width: 2, back: true, head: 10 });
      // dotted path of the crankpin
      el("circle", { cx: O.x, cy: O.y, r: A, fill: "none", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-dasharray": "1.5 4.5", "stroke-linecap": "round" }, g);
      // counterweight (hatched): 180 degrees from the throw
      const cwr = heavy ? R1.CWr2 : R1.CWr;
      const cw = part(RP, "counterweight", g);
      el("path", { d: sector(14, cwr, th + 180 - 38, th + 180 + 38), fill: pat.hatch, stroke: "var(--ink)", "stroke-width": 2 }, cw);
      el("path", { d: sector(14, cwr, th + 180 - 38, th + 180 + 38), fill: "none", stroke: "var(--ink)", "stroke-width": 2 }, cw);
      // connecting rod: outlined with a dashed line, the whole shank belongs to both groups
      const rg = part(RP, "rod", g);
      const dx = C[0] - P[0], dy = C[1] - P[1], len = Math.hypot(dx, dy), ux = dx / len, uy = dy / len, nx = -uy, ny = ux;
      const q = (p, n, w) => `${p[0] + nx * w * n},${p[1] + ny * w * n}`;
      el("polygon", { points: [q(P, 1, 8), q(C, 1, 11), q(C, -1, 11), q(P, -1, 8)].join(" "), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2, "stroke-dasharray": "7 4" }, rg);
      // throw: a capsule from the center to the crankpin, hatched
      const tg = part(RP, "throw", g);
      el("rect", { x: O.x - 11, y: O.y - A - 11, width: 22, height: A + 22, rx: 11, fill: pat.hatch, stroke: "var(--ink)", "stroke-width": 2, transform: `rotate(${th} ${O.x} ${O.y})` }, tg);
      // big end: a ring round the crankpin, hatched
      const bg = part(RP, "bigend", g);
      el("circle", { cx: C[0], cy: C[1], r: 17, fill: pat.hatch, stroke: "var(--ink)", "stroke-width": 2 }, bg);
      const cpg = part(RP, "crankpin", g);
      el("circle", { cx: C[0], cy: C[1], r: 9, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, cpg);
      el("circle", { cx: C[0], cy: C[1], r: 9, fill: pat.cross, stroke: "var(--ink)", "stroke-width": 2 }, cpg);
      // piston: an open outline with its rings and pin; the rod's upper end is inside it
      const pg = part(RP, "piston", g);
      el("rect", { x: O.x - 22, y: P[1] - 30, width: 44, height: 56, rx: 3, fill: "none", stroke: "var(--ink)", "stroke-width": 2.5 }, pg);
      [P[1] - 24, P[1] - 19, P[1] - 14].forEach(y => el("line", { x1: O.x - 22, y1: y, x2: O.x + 22, y2: y, stroke: "var(--ink)", "stroke-width": 1.2 }, pg));
      const pn = part(RP, "pin", g);
      el("circle", { cx: P[0], cy: P[1], r: 6, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, pn);
      el("circle", { cx: P[0], cy: P[1], r: 1.6, fill: "var(--ink)" }, pn);
      // main journal on the center line
      const mj = part(RP, "main", g);
      el("circle", { cx: O.x, cy: O.y, r: 10, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, mj);
      el("line", { x1: O.x - 6, y1: O.y - 6, x2: O.x + 6, y2: O.y + 6, stroke: "var(--ink)", "stroke-width": 1.5 }, mj);
      el("line", { x1: O.x - 6, y1: O.y + 6, x2: O.x + 6, y2: O.y - 6, stroke: "var(--ink)", "stroke-width": 1.5 }, mj);
      // the pulls: equal arrows, the throw's solid and the counterweight's dashed (the counterweight's grows when it is heavier)
      if (pulls) {
        const pg2 = part(RP, "pulls", g), u = dirOf(th), v = dirOf(th + 180), s0 = 16, lenT = 72, lenC = heavy ? lenT * 1.5 : lenT;
        arrow(pg2, O.x + u[0] * s0, O.y + u[1] * s0, O.x + u[0] * (s0 + lenT), O.y + u[1] * (s0 + lenT), { width: 3.5, head: 14 });
        arrow(pg2, O.x + v[0] * s0, O.y + v[1] * s0, O.x + v[0] * (s0 + lenC), O.y + v[1] * (s0 + lenC), { width: 3.5, head: 14, dash: "7 4" });
      }
      // readouts
      Rr("ang").textContent = `${th}°`;
      const where = th === 0 ? "at TDC" : th === 180 ? "at BDC" : th === 360 ? "at TDC" : (th < 180 ? "going down (first half turn)" : "going up (second half turn)");
      Rr("pis").textContent = where;
      sl.setAttribute("aria-valuetext", `${th} degrees, piston ${where}`);
      Rr("lgA").hidden = Rr("lgB").hidden = !pulls;
      chkH.parentElement.setAttribute("aria-disabled", String(!pulls)); chkH.disabled = !pulls;
      Rr("split").hidden = !(pulls && heavy);
      Rr("cap").textContent = !pulls
        ? `Crank angle ${th}°. The crankpin, throw, big end and counterweight go round; the piston and its pin go up and down.`
        : heavy ? `Crank angle ${th}°. The counterweight's pull (dashed) is now longer than the pull of the parts that go round (solid): the difference is left over.`
          : `Crank angle ${th}°. The two pulls (solid and dashed) are equal and point opposite ways, at every crank angle: they cancel.`;
      if (pulls && heavy) drawSplit();
    }
    // the leftover pull of a heavier counterweight: its size is the difference of the two pulls (1.5 - 1 = 0.5 of the throw's pull)
    const HEAVY = 1.5, LEFT = HEAVY - 1;
    function splitParts(a) { return { ud: Math.abs(LEFT * Math.cos(rad(a))), sw: Math.abs(LEFT * Math.sin(rad(a))) }; }
    function drawSplit() {
      svg2.innerHTML = "";
      const O2 = { x: 130, y: 90 }, S = 150, v = dirOf(th + 180), tip = [O2.x + v[0] * LEFT * S, O2.y + v[1] * LEFT * S];
      el("line", { x1: 16, y1: O2.y, x2: 244, y2: O2.y, stroke: "var(--line)", "stroke-dasharray": "2 4" }, svg2);
      el("line", { x1: O2.x, y1: 22, x2: O2.x, y2: 170, stroke: "var(--line)", "stroke-dasharray": "2 4" }, svg2);
      T(svg2, O2.x, 14, "along the cylinder", 12, { fill: "var(--muted)", "text-anchor": "middle" });
      // the two parts: along the cylinder (thick) and sideways (dotted, thick)
      el("line", { x1: O2.x, y1: O2.y, x2: O2.x, y2: tip[1], stroke: "var(--ink)", "stroke-width": 5 }, svg2);
      el("line", { x1: O2.x, y1: tip[1], x2: tip[0], y2: tip[1], stroke: "var(--ink)", "stroke-width": 5, "stroke-dasharray": "2 5", "stroke-linecap": "round" }, svg2);
      arrow(svg2, O2.x, O2.y, tip[0], tip[1], { width: 2.5, dash: "7 4", head: 12 });
      el("circle", { cx: O2.x, cy: O2.y, r: 4, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, svg2);
      const pp = splitParts(th);
      Rr("lo").textContent = fmt(LEFT);
      Rr("ud").textContent = fmt(pp.ud);
      Rr("sw").textContent = fmt(pp.sw);
      Rr("splitnote").textContent = `Sizes are shares of the throw's pull. The up-and-down part works against the piston's once-per-turn force; the piston's force acts only along the cylinder, so it cancels none of the sideways part. This drawing does not say how large a counterweight real engines use.`;
    }
    sl.addEventListener("input", () => { th = +sl.value; draw(); });
    chkP.addEventListener("change", () => { pulls = chkP.checked; if (!pulls) { heavy = false; chkH.checked = false; } draw(); });
    chkH.addEventListener("change", () => { heavy = chkH.checked; draw(); });
    attachLabels(svg, left, RP);
    partsKey(left, RP, ["crankshaft", "main", "throw", "crankpin", "bigend", "rod", "counterweight", "piston", "pin", "cylinder", "tdc", "bdc"]);
    /* Lay the counterweight's pull on the throw's pull, at the crank angle that is set: copies of the two pulls (as "Show the
       pulls" draws them: the throw's 72 units long from 16 out, the counterweight's as long, or 1.5 times as long when it is
       heavier) appear; the throw's copy is carried, unturned, to the clear space left of the cylinder, and the counterweight's
       copy slides, keeping its length and direction, until its tail sits on the tip of the throw's copy, drawn 12 units to one
       side so that the two can be told apart. Where the two are laid is searched for once per press: the spot nearest the
       space left of the cylinder whose chain keeps clear of the cylinder, its head and the crank (CLEAR); near level, the
       chain is too long for that space and goes above the cylinder instead. While the move runs the pulls and their key are
       shown, whatever "Show the pulls" says, and the reader's setting comes back with the drawing. What is left runs from the tail of the throw's copy to the tip of the moved
       one: nothing for the equal counterweight; for the heavier one, 0.5 of the throw's pull pointing the counterweight's
       way, with its part along the cylinder and its sideways part drawn when it has both. */
    const LAY = { S0: 16, LT: 72, OFF: 12, BOX: [56, 126] };
    // the clear space for the laid chain, keeping m units from its edge: above the cylinder head, beside its top right,
    // left of the cylinder above the crank, and far left beside the crank
    const CLEAR = (x, y, m) => x >= 3 + m && x <= W - 3 - m && y >= 3 + m &&
      (y <= 62 - m || (x >= 180 + m && y <= 80 - m) || (x <= 110 - m && y <= 238 - m) || (x <= 52 - m && y <= H - 6 - m));
    function chainPoints(A, u, lc) {             // points along everything the move draws once laid, heads included
      const v = [-u[0], -u[1]], n = [-u[1], u[0]], P = [];
      const seg = (p, q, hw) => {
        const L = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.max(1, Math.round(L / 4));
        for (let i = 0; i <= k; i++) P.push([p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k]);
        if (hw && L > 0) {
          const ux = (q[0] - p[0]) / L, uy = (q[1] - p[1]) / L, bx = q[0] - ux * 2 * hw, by = q[1] - uy * 2 * hw;
          P.push([bx - uy * hw, by + ux * hw], [bx + uy * hw, by - ux * hw]);
        }
      };
      const t = [A[0] + u[0] * LAY.LT, A[1] + u[1] * LAY.LT]; seg(A, t, 7);
      const T0 = [t[0] + n[0] * LAY.OFF, t[1] + n[1] * LAY.OFF]; seg(T0, [T0[0] + v[0] * lc, T0[1] + v[1] * lc], 7);
      const e = [A[0] + u[0] * (LAY.LT - lc), A[1] + u[1] * (LAY.LT - lc)]; seg(A, e, 6);
      P.push([A[0], e[1]], [A[0] - 8, A[1]], [A[0] + 8, A[1]], [A[0], A[1] - 8], [A[0], A[1] + 8]);
      return P;
    }
    function layStart(u, lc) {                   // the chain's start: its middle nearest BOX, as far from the edge as can be
      const c = (LAY.LT + Math.min(0, LAY.LT - lc)) / 2;
      for (const m of [6, 4, 2, 0]) {
        let best = null;
        for (let mx = 0; mx <= W; mx += 2) for (let my = 0; my <= 300; my += 2) {
          const d = (mx - LAY.BOX[0]) ** 2 + (my - LAY.BOX[1]) ** 2;
          if (best && d >= best.d) continue;
          const A = [mx - u[0] * c, my - u[1] * c];
          if (chainPoints(A, u, lc).every(q => CLEAR(q[0], q[1], m))) best = { d, A };
        }
        if (best) return best.A;
      }
      return [LAY.BOX[0] - u[0] * c, LAY.BOX[1] - u[1] * c];
    }
    const btnBox = h("div", { class: "l6-btns l6-movebtn" });
    btnBox.innerHTML = '<button type="button" data-m="lay">Lay the counterweight\u2019s pull on the throw\u2019s</button>';
    left.insertBefore(btnBox, left.firstChild);
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, svg);
    layer.style.display = "none";
    const ease = p => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, p)));
    let mv = null;
    function laySentence(m) {
      if (!m.heavy) return "Laid tip to tail, the counterweight\u2019s pull ended where the throw\u2019s pull began: nothing was left over. The same happens at every crank angle.";
      const first = "Laid tip to tail, the heavier counterweight\u2019s pull went past the start: half the throw\u2019s pull was left over, pointing the counterweight\u2019s way.";
      const a = ((m.th % 180) + 180) % 180;
      if (a === 0) return first + " At this crank angle all of it was along the cylinder, against the piston\u2019s once-per-turn force; with the throw level it would all be sideways.";
      if (a === 90) return first + " At this crank angle, with the throw level, all of it was sideways; the piston\u2019s force acts only along the cylinder, so it cancels none of it.";
      return first + " At this crank angle part of it was along the cylinder, against the piston\u2019s once-per-turn force, and part was sideways, which the piston\u2019s force, acting only along the cylinder, does not cancel.";
    }
    // the move's closing sentence, directly under the drawing, so that it is read with the end state
    const said = h("p", { class: "l6-cap on l6-said", "aria-live": "polite", "data-r": "said" });
    said.hidden = true;
    left.insertBefore(said, svg.nextSibling);
    let held = null;
    const move = oneMove(host, btnBox.querySelector("button"), said, layer, {
      T: 3600, hold: 2600,
      start: () => {
        said.hidden = true; said.textContent = "";
        held = pulls ? null : { pulls };                      // the reader's setting, given back when the drawing goes
        if (held) { pulls = true; chkP.checked = true; }
        draw(); g.classList.add("l6-mv-g", "l6-faint");
        const u = dirOf(th), lc = heavy ? LAY.LT * HEAVY : LAY.LT;
        mv = { th, heavy, u, v: dirOf(th + 180), lc, A: layStart(u, lc) };
      },
      frame: p => {
        layer.innerHTML = "";
        const { u, v, lc } = mv, n = [-u[1], u[0]], P0 = [O.x + u[0] * LAY.S0, O.y + u[1] * LAY.S0];
        const A = mv.A;                                          // where the chain is laid (layStart)
        const a = ease(p / 0.3), m = ease((p - 0.22) / 0.38);
        const t0 = [P0[0] + (A[0] - P0[0]) * a, P0[1] + (A[1] - P0[1]) * a];    // the throw's copy, carried out to the clear space
        const from = [O.x + v[0] * LAY.S0, O.y + v[1] * LAY.S0];                // the counterweight's copy, moved from where it is drawn
        const to = [A[0] + u[0] * LAY.LT + n[0] * LAY.OFF, A[1] + u[1] * LAY.LT + n[1] * LAY.OFF];
        const tail = [from[0] + (to[0] - from[0]) * m, from[1] + (to[1] - from[1]) * m];
        const ga = el("g", { "data-k": "throwPull" }, layer), gb = el("g", { "data-k": "cwPull" }, layer);
        arrow(ga, t0[0], t0[1], t0[0] + u[0] * LAY.LT, t0[1] + u[1] * LAY.LT, { width: 3.5, head: 14 });
        arrow(gb, tail[0], tail[1], tail[0] + v[0] * lc, tail[1] + v[1] * lc, { width: 3.5, head: 14, dash: "7 4" });
        if (p < 0.64) return;
        ga.setAttribute("opacity", ".4"); gb.setAttribute("opacity", ".4");
        if (!mv.heavy) {                                        // nothing left: the moved copy ends beside where the throw's copy starts
          el("circle", { cx: A[0], cy: A[1], r: 6, fill: "none", stroke: "var(--ink)", "stroke-width": 2.5, "data-k": "nothing" }, layer);
          return;
        }
        const rest = LAY.LT - lc, end = [A[0] + u[0] * rest, A[1] + u[1] * rest];      // rest < 0: it points the counterweight's way
        // its part along the cylinder (solid) and its sideways part (dotted), drawn only when it has both
        const both = Math.abs(end[1] - A[1]) > 0.5 && Math.abs(end[0] - A[0]) > 0.5;
        if (p >= 0.8 && both) {
          el("line", { x1: A[0], y1: A[1], x2: A[0], y2: end[1], stroke: "var(--ink)", "stroke-width": 3, "data-k": "along" }, layer);
          el("line", { x1: A[0], y1: end[1], x2: end[0], y2: end[1], stroke: "var(--ink)", "stroke-width": 3, "stroke-dasharray": "2 4", "stroke-linecap": "round", "data-k": "sideways" }, layer);
        }
        gb.querySelector("polygon").setAttribute("opacity", ".3");      // the copy's head fades, so the leftover's head reads
        arrow(el("g", { "data-k": "leftover" }, layer), A[0], A[1], end[0], end[1], { width: 3, head: 12 });
      },
      clear: () => {
        layer.innerHTML = ""; g.classList.remove("l6-faint");
        if (held) { pulls = held.pulls; chkP.checked = pulls; held = null; draw(); }
      },
      done: () => { said.hidden = false; return laySentence(mv); },
    });
    const quiet = () => { said.hidden = true; said.textContent = ""; };
    sl.addEventListener("input", () => { move.stop(); quiet(); }, true);
    chkP.addEventListener("change", () => { held = null; move.stop(); quiet(); }, true);
    chkH.addEventListener("change", () => { held = null; move.stop(); quiet(); }, true);
    draw();
  }

  /* ------------------------------------------------------------------------------------------------ F2 one curve, two waves */
  // Force on the engine over one turn, in units of m*r*w^2, counted positive away from the crankshaft; R = rod ratio.
  const once = a => Math.cos(rad(a));
  const twice = (a, R) => Math.cos(rad(2 * a)) / R;
  const sum2 = (a, R) => once(a) + twice(a, R);
  // Heywood eq. 13.17 (in these units): cos + (R^2 cos 2a + sin^4 a) / (R^2 - sin^2 a)^(3/2); equal to the slider-crank acceleration
  const exact = (a, R) => { const s = Math.sin(rad(a)); return Math.cos(rad(a)) + (R * R * Math.cos(rad(2 * a)) + s ** 4) / Math.pow(R * R - s * s, 1.5); };
  const maxGap = R => { let m = 0; for (let a = 0; a <= 360; a++) m = Math.max(m, Math.abs(exact(a, R) - sum2(a, R))); return m; };
  const WP = {
    once: ["Once-per-turn wave", "Peaks at +1 at TDC and −1 at BDC: equal peaks, opposite ways. It is what the force would be with a very long rod that hardly tilts."],
    twice: ["Twice-per-turn wave", "Peaks at 1 ÷ R at TDC and at BDC (both away from the crankshaft) and at −1 ÷ R at 90° and 270°. It comes from the rod's tilt."],
    total: ["Total", "The two waves added: the force the reciprocating parts put on the engine. At TDC they add and at BDC they subtract."],
    exact: ["Exact curve", "The piston's acceleration from Heywood's equation 13.17, in the same units. It lies so close to the total that it is drawn as a dotted line inside the thick line."],
    axis: ["The axes", "Across: crank angle from TDC. Up: the force on the engine in units of m·r·ω² (reciprocating mass × crank radius × angular speed squared); up is away from the crankshaft, down is toward it."],
  };
  function twoWaves(host) {
    host.classList.add("fig", "fig-l6");
    const left = h("div", { class: "fig-engine l6-box" }), right = h("div", { class: "l6-row" });
    left.style.maxWidth = "500px";           // labels are sized for phone width; this keeps them near text size on a desktop
    host.appendChild(left); host.appendChild(right);
    const W = 390, X0 = 56, X1 = 380, Y0 = 130, S = 82, FS = 15;    // FS: label size, legible at phone width
    const svg = el("svg", { viewBox: `0 0 ${W} 306`, role: "group", "aria-label": "Chart of the force on the engine over one turn: a once-per-turn wave, a smaller twice-per-turn wave and their total" }, left);
    const g = el("g", {}, svg);
    right.innerHTML = `<div class="l6-controls">
      <label class="fig-speed">Rod ratio R <input type="range" min="3" max="6" step="0.5" value="4" data-a="R" aria-label="Rod ratio, from 3 to 6 in steps of one half"></label>
      <p class="l6-eq" aria-live="polite" data-r="eq"></p>
      <ul class="l6-legend">
        <li><i></i>once-per-turn wave</li><li><i class="dash"></i>twice-per-turn wave</li>
        <li><i class="thick"></i>total</li><li><i class="cutdot"></i>exact (Heywood eq. 13.17): dotted, inside the thick line</li>
      </ul>
      <p class="l6-note">Force on the engine in units of m·r·ω², where m is the reciprocating mass, r the crank radius and ω the angular speed. Up is away from the crankshaft. Rod ratio 4 is the example used in the lesson; the slider shows what a longer or shorter rod does.</p></div>
      <div class="fig-engine l6-box"><h4>The pieces at TDC and at BDC</h4></div>`;
    const Rr = k => right.querySelector(`[data-r="${k}"]`), sl = right.querySelector('[data-a="R"]');
    const pieces = el("svg", { viewBox: "0 0 360 176", role: "group", "aria-label": "Two bars: at TDC the twice-per-turn piece is added to the once-per-turn bar; at BDC it is taken off" }, right.querySelector(".fig-engine"));
    const gx = a => X0 + (X1 - X0) * a / 360, gy = v => Y0 - S * v;
    let R = 4;
    const path = (f, w) => { let d = ""; for (let a = 0; a <= 360; a += 2) d += (d ? "L" : "M") + gx(a).toFixed(1) + " " + gy(f(a)).toFixed(1); return d; };
    function draw() {
      g.innerHTML = "";
      const ax = part(WP, "axis", g);
      [0, 90, 180, 270, 360].forEach(a => {
        el("line", { x1: gx(a), y1: gy(1.45), x2: gx(a), y2: gy(-1.1), stroke: "var(--line)", "stroke-dasharray": "2 4" }, ax);
        // the angle, and under it TDC or BDC, so that the labels stay apart at phone width
        const x = a === 0 ? gx(a) - 8 : a === 360 ? gx(a) + 8 : gx(a), anchor = a === 0 ? "start" : a === 360 ? "end" : "middle";
        T(ax, x, 264, `${a}°`, FS, { "text-anchor": anchor, fill: "var(--muted)" });
        if (a % 180 === 0) T(ax, x, 281, a === 180 ? "BDC" : "TDC", FS, { "text-anchor": anchor, fill: "var(--muted)" });
      });
      el("line", { x1: X0, y1: Y0, x2: X1, y2: Y0, stroke: "var(--ink)", "stroke-width": 1.3 }, ax);
      el("line", { x1: X0, y1: gy(1.45), x2: X0, y2: gy(-1.1), stroke: "var(--ink)", "stroke-width": 1.3 }, ax);
      [1, 0, -1].forEach(v => { el("line", { x1: X0 - 4, y1: gy(v), x2: X0, y2: gy(v), stroke: "var(--ink)" }, ax); T(ax, X0 - 7, gy(v) + 5, mn(String(v)), FS, { "text-anchor": "end", fill: "var(--muted)" }); });
      T(ax, X0 + 6, 17, "away from the crankshaft", FS, { fill: "var(--muted)" });
      T(ax, X0 + 6, 244, "toward the crankshaft", FS, { fill: "var(--muted)" });
      T(ax, (X0 + X1) / 2, 301, "crank angle from TDC", FS, { "text-anchor": "middle", fill: "var(--muted)" });
      el("path", { d: path(once), fill: "none", stroke: "var(--ink)", "stroke-width": 2 }, part(WP, "once", g));
      el("path", { d: path(a => twice(a, R)), fill: "none", stroke: "var(--ink)", "stroke-width": 2, "stroke-dasharray": "7 4" }, part(WP, "twice", g));
      el("path", { d: path(a => sum2(a, R)), fill: "none", stroke: "var(--ink)", "stroke-width": 4.5, "stroke-linejoin": "round" }, part(WP, "total", g));
      // the exact curve lies within the thick line's width, so it is drawn on top as a dotted line cut out of it
      el("path", { d: path(a => exact(a, R)), fill: "none", stroke: "var(--panel)", "stroke-width": 1.6, "stroke-dasharray": "1.5 3.5" }, part(WP, "exact", g));
      // dots at TDC and BDC on the total
      [[0, "+"], [180, "-"]].forEach(([a]) => el("circle", { cx: gx(a), cy: gy(sum2(a, R)), r: 5, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2.5 }, g));
      // readouts
      const r = fmt(1 / R), tdc = fmt(1 + 1 / R), bdc = fmt(1 - 1 / R), gap = maxGap(R) * 100;
      Rr("eq").innerHTML = `<b>at TDC:</b> 1 + 1 ÷ ${R} = ${tdc}<br><b>at BDC:</b> 1 ${MINUS} 1 ÷ ${R} = ${bdc} (toward the crankshaft)<br><b>twice-per-turn peak:</b> 1 ÷ ${R} = ${r}<br><b>exact curve differs from the total by at most</b> ${gap.toFixed(2)}% of m·r·ω²`;
      sl.setAttribute("aria-valuetext", `rod ratio ${R}`);
      drawPieces();
    }
    function drawPieces() {
      pieces.innerHTML = "";
      const defs = patterns(pieces);
      const U = 180, X = 8, p = U / R;
      // TDC
      T(pieces, X, 17, "At TDC the pieces add", 14, { "font-weight": 700 });
      el("rect", { x: X, y: 24, width: U, height: 26, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, pieces);
      el("rect", { x: X + U, y: 24, width: p, height: 26, fill: defs.hatch, stroke: "var(--ink)", "stroke-width": 2, "stroke-dasharray": "5 3" }, pieces);
      T(pieces, X + U / 2, 42, "once per turn: 1", 14, { "text-anchor": "middle" });
      T(pieces, X + U + p / 2, 66, "1 ÷ R", 14, { "text-anchor": "middle" });
      T(pieces, X + U + p + 8, 42, `= ${fmt(1 + 1 / R)}`, 15, { "font-weight": 700 });
      // BDC
      T(pieces, X, 98, "At BDC the 1 ÷ R piece is taken off", 14, { "font-weight": 700 });
      el("rect", { x: X, y: 104, width: U - p, height: 26, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, pieces);
      el("rect", { x: X + U - p, y: 104, width: p, height: 26, fill: "none", stroke: "var(--ink)", "stroke-width": 2, "stroke-dasharray": "5 3" }, pieces);
      T(pieces, X + (U - p) / 2, 122, "what is left", 14, { "text-anchor": "middle" });
      T(pieces, X + U - p / 2, 148, "taken off", 14, { "text-anchor": "middle" });
      T(pieces, X + U + 8, 122, `= ${fmt(1 - 1 / R)}`, 15, { "font-weight": 700 });
    }
    sl.addEventListener("input", () => { R = +sl.value; draw(); });
    attachLabels(svg, left, WP);
    draw();
  }

  /* ------------------------------------------------------------------------------------------------ F3 adding the arrows */
  // Throw directions in degrees clockwise from straight up, with cylinder 1's crank angle added; TM 9-8000's numbering.
  const ENGINES = {
    four: { name: "In-line four", n: 4, base: [0, 180, 180, 0], pairs: [[1, 4], [2, 3]], order: [1, 4, 2, 3] },
    six: { name: "In-line six", n: 6, base: [0, 240, 120, 120, 240, 0], pairs: [[1, 6], [2, 5], [3, 4]], order: [1, 6, 3, 4, 2, 5] },
  };
  const ROD = 4;                                          // the rod ratio of the drawing: the twice-per-turn arrow is 1/4 as long
  // the vertical (along-the-cylinder) heights and the sums, in units of the once-per-turn peak m*r*w^2
  function sums(key, phi) {
    const E = ENGINES[key], out = { once: [], twice: [], onceV: [0, 0], twiceV: [0, 0] };
    for (let i = 0; i < E.n; i++) {
      const a1 = phi + E.base[i], a2 = 2 * a1;
      out.once.push(Math.cos(rad(a1))); out.twice.push(Math.cos(rad(a2)) / ROD);
      out.onceV[0] += Math.sin(rad(a1)); out.onceV[1] += Math.cos(rad(a1));
      out.twiceV[0] += Math.sin(rad(a2)) / ROD; out.twiceV[1] += Math.cos(rad(a2)) / ROD;
    }
    out.onceTotal = out.once.reduce((a, b) => a + b, 0); out.twiceTotal = out.twice.reduce((a, b) => a + b, 0);
    return out;
  }
  const FP = {
    arrow1: ["Once-per-turn arrow", "One per cylinder. It points along that cylinder's throw, and its height is that cylinder's once-per-turn force. All are the same length."],
    arrow2: ["Twice-per-turn arrow", "One per cylinder, drawn at twice the angle of its throw and a quarter as long (rod ratio 4). A drawing aid: no part of these engines turns twice as fast."],
    chain: ["The arrows put tip to tail", "Each arrow starts where the one before ends. The total runs from the first tail to the last tip."],
    total: ["Total", "The one arrow that does the work of all the arrows together. If the path closes, the total is zero."],
    bar: ["Force on the engine", "The height of the total arrow: up is away from the crankshaft, down is toward it. In units of the once-per-turn peak, m·r·ω²."],
    cyl: ["Cylinder", "One cylinder seen from the side, with its number. Cylinders with the same outline pattern are a mirror pair about the middle."],
    plank: ["Rocking", "A plank pushed up at one end and down at the other rocks. If the forces at the front half mirror those at the back half, nothing rocks, and the plank stays level."],
  };
  const OUTLINE = [null, "8 4", "2 4"];                  // pair 1 solid, pair 2 dashed, pair 3 dotted
  function addingArrows(host) {
    host.classList.add("fig", "fig-l6");
    host.innerHTML = `
      <div class="l6-btns" role="group" aria-label="Engine"><button type="button" data-e="four">In-line four</button><button type="button" data-e="six">In-line six</button></div>
      <div class="l6-btns"><button type="button" data-m="double">Double the angles</button></div>
      <div class="l6-cols" style="margin-top:12px">
        <div class="l6-box"><h4 class="l6-h2">Once per turn</h4><div class="fig-engine" data-r="c0"></div><p class="l6-cap on l6-said" aria-live="polite" data-r="said" hidden></p></div>
        <div class="l6-box"><h4 class="l6-h2">Twice per turn <span style="font-weight:400;font-size:14px">(a drawing aid: no part of these engines turns twice as fast)</span></h4><div class="fig-engine" data-r="c1"></div></div>
      </div>
      <p class="l6-note" data-r="note"></p>
      <div class="l6-controls" style="margin-top:10px">
        <label class="fig-speed">Turn the crankshaft <input type="range" min="0" max="360" step="1" value="0" data-a="turn" aria-label="Turn the crankshaft, crank angle of cylinder 1 in degrees from 0 to 360"></label>
        <div class="l6-btns"><button type="button" data-a="play" aria-pressed="false">Play</button><button type="button" data-a="show" aria-pressed="false">Show the sums</button></div>
        <dl class="fig-readout">
          <div><dt>Crank angle of cylinder 1</dt><dd data-r="ang"></dd></div>
          <div><dt>Force on the engine</dt><dd class="small" data-r="tot"></dd></div>
        </dl>
        <p class="l6-cap on" aria-live="polite" data-r="cap"></p>
      </div>
      <div class="l6-box" style="margin-top:14px"><h4>Each cylinder's force, side by side</h4>
        <div class="l6-btns" role="group" aria-label="Which force the side view shows"><button type="button" data-s="0">Once per turn</button><button type="button" data-s="1">Twice per turn</button></div>
        <div class="fig-engine l6-strip" data-r="strip"></div>
        <p class="l6-note" data-r="stripnote"></p>
        <ul class="l6-legend" data-r="pairs"></ul>
        <p class="l6-note">Rocking moment: the plank stays level in both engines, because the front half mirrors the back half. Cylinder numbers are TM 9-8000's example, not your engine's. Which way a real engine turns, and how its cylinders are numbered, come from its manual. The crankshaft turns clockwise in the end views.</p>
      </div>`;
    const Rr = k => host.querySelector(`[data-r="${k}"]`), sl = host.querySelector('[data-a="turn"]');
    const W = 260, Hh = 470, CX = 130, CY = 108, RING = 82, SC = 42, SY = 354, BX = 224;
    const mkSvg = (box, label) => el("svg", { viewBox: `0 0 ${W} ${Hh}`, role: "group", "aria-label": label }, Rr(box));
    const svgs = [mkSvg("c0", "End view of the crankshaft with one once-per-turn arrow for each cylinder, the arrows put tip to tail, and the force on the engine"),
                  mkSvg("c1", "End view of the crankshaft with one twice-per-turn arrow for each cylinder, the arrows put tip to tail, and the force on the engine")];
    const strip = el("svg", { viewBox: "0 0 340 258", role: "group", "aria-label": "Side view: the cylinders in a row with each one's force as an arrow, and a plank under them" }, Rr("strip"));
    let eng = "four", phi = 0, shown = false, sideChoice = 0, playingF = false;
    const dLayer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" });
    dLayer.style.display = "none";
    function endView(svg, which, E, S) {
      svg.innerHTML = "";
      const pat = patterns(svg), len = which === 0 ? 1 : 1 / ROD;
      const rr = RING * len;
      // clock face
      const face = part(FP, which === 0 ? "arrow1" : "arrow2", svg);
      el("circle", { cx: CX, cy: CY, r: RING, fill: "none", stroke: which === 0 ? "var(--ink)" : "var(--line)", "stroke-width": 1, "stroke-dasharray": "2 4" }, face);
      // arrows grouped by direction; arrows that point the same way are drawn side by side
      const groups = [];
      for (let i = 0; i < E.n; i++) {
        const ang = norm360((which === 0 ? 1 : 2) * (phi + E.base[i])), gr = groups.find(q => Math.abs(((q.ang - ang + 540) % 360) - 180) < 1e-6);
        if (gr) gr.cyl.push(i + 1); else groups.push({ ang, cyl: [i + 1] });
      }
      groups.forEach(gr => {
        const u = dirOf(gr.ang), n = [-u[1], u[0]], L = RING * len;
        gr.cyl.forEach((c, k) => {
          const off = (k - (gr.cyl.length - 1) / 2) * 7, g = part(FP, which === 0 ? "arrow1" : "arrow2", face.parentNode);
          g.setAttribute("data-k", "end");
          arrow(g, CX + n[0] * off, CY + n[1] * off, CX + n[0] * off + u[0] * L, CY + n[1] * off + u[1] * L, which === 0 ? { width: 3 } : { width: 2.5, dash: "5 3", head: 8 });
        });
        const R2 = L + 14, anchor = u[0] > 0.35 ? "start" : u[0] < -0.35 ? "end" : "middle";
        halo(T(svg, CX + u[0] * R2, Math.max(16, CY + u[1] * R2 + (u[1] > 0.35 ? 10 : u[1] < -0.35 ? -2 : 5)), gr.cyl.join(", "), 14, { "text-anchor": anchor, "font-weight": 700, "data-k": "num" }));
      });
      el("circle", { cx: CX, cy: CY, r: 3.5, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, svg);
      // tip to tail, and the force on the engine, covered until asked for
      const chain = [], lenC = SC * len;
      E.order.forEach(c => { const a = (which === 0 ? 1 : 2) * (phi + E.base[c - 1]), u = dirOf(a); chain.push({ c, v: [u[0] * lenC, u[1] * lenC] }); });
      const pts = [[0, 0]];
      chain.forEach(l => pts.push([pts[pts.length - 1][0] + l.v[0], pts[pts.length - 1][1] + l.v[1]]));
      const tot = pts[pts.length - 1], zero = Math.hypot(tot[0], tot[1]) < 1e-6;
      T(svg, 10, SY - 112, "Tip to tail", 13, { "font-weight": 700 });
      if (shown) {
        const S0 = [100, SY];
        const gc = part(FP, "chain", svg);
        const par = E.n === 4;                                              // arrows on one line: draw the two groups side by side
        chain.forEach((l, i) => {
          const off = par && which === 0 ? (i < 2 ? -7 : 7) : 0, u = [l.v[0], l.v[1]], m = Math.hypot(u[0], u[1]), n = [-u[1] / m, u[0] / m];
          arrow(gc, S0[0] + pts[i][0] + n[0] * off, S0[1] + pts[i][1] + n[1] * off, S0[0] + pts[i + 1][0] + n[0] * off, S0[1] + pts[i + 1][1] + n[1] * off, { width: 2, head: which === 0 ? 8 : 5 });
        });
        const gt = part(FP, "total", svg);
        if (zero) {
          el("circle", { cx: S0[0], cy: S0[1], r: 5, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2.5 }, gt);
          halo(T(gt, S0[0], S0[1] + 22, "total: zero", 14, { "text-anchor": "middle", "font-weight": 700 }));
        } else {
          const tl = Math.hypot(tot[0], tot[1]), tn = [-tot[1] / tl, tot[0] / tl], o2 = 16;            // beside the path, which it lies along
          arrow(gt, S0[0] + tn[0] * o2, S0[1] + tn[1] * o2, S0[0] + tn[0] * o2 + tot[0], S0[1] + tn[1] * o2 + tot[1], { width: 5, head: 13 });
          halo(T(gt, S0[0] + tn[0] * (o2 + 14) + tot[0] / 2, S0[1] + tn[1] * (o2 + 14) + tot[1] / 2 + 5, "total", 14, { "text-anchor": "middle", "font-weight": 700 }));
        }
        // the bar: height of the total
        const gb = part(FP, "bar", svg), hv = -tot[1] / SC, BH = 62;               // units of the once-per-turn peak
        el("line", { x1: BX, y1: SY - BH, x2: BX, y2: SY + BH, stroke: "var(--ink)", "stroke-width": 1.2 }, gb);
        el("line", { x1: BX - 10, y1: SY, x2: BX + 10, y2: SY, stroke: "var(--ink)", "stroke-width": 1.5 }, gb);
        el("rect", { x: BX - 7, y: SY - Math.max(0, hv) * BH, width: 14, height: Math.abs(hv) * BH, fill: pat.hatch, stroke: "var(--ink)", "stroke-width": 2 }, gb);
        T(gb, BX + 12, SY + 4, "0", 12, { fill: "var(--muted)" });
        T(gb, 258, SY - BH - 22, "away from the", 11, { "text-anchor": "end", fill: "var(--muted)" });
        T(gb, 258, SY - BH - 10, "crankshaft", 11, { "text-anchor": "end", fill: "var(--muted)" });
        T(gb, 258, SY + BH + 16, "toward the", 11, { "text-anchor": "end", fill: "var(--muted)" });
        T(gb, 258, SY + BH + 28, "crankshaft", 11, { "text-anchor": "end", fill: "var(--muted)" });
        const lab = T(gb, BX - 14, SY - 6, "force on the engine", 11, { "text-anchor": "middle", fill: "var(--ink)" });
        lab.setAttribute("transform", `rotate(-90 ${BX - 14} ${SY - 6})`);
      } else {
        el("rect", { x: 6, y: SY - 100, width: W - 12, height: 200, fill: pat.cover, stroke: "var(--ink)", "stroke-width": 1.2, "stroke-dasharray": "5 3", opacity: 0.55 }, svg);
        el("rect", { x: 26, y: SY - 22, width: W - 52, height: 44, rx: 6, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
        T(svg, W / 2, SY - 3, "Covered: add the arrows", 13, { "text-anchor": "middle" });
        T(svg, W / 2, SY + 13, "yourself first", 13, { "text-anchor": "middle" });
      }
      if (which === 0) svg.appendChild(dLayer);               // the move's arrows stay over the redrawn end view
    }
    function drawStrip(E, S) {
      strip.innerHTML = ""; const pat = patterns(strip), vals = sideChoice === 0 ? S.once : S.twice, PITCH = 54, MID = 170, X0 = MID - PITCH * (E.n - 1) / 2, YB = 120, SCL = 46;
      const sp = k => OUTLINE[E.pairs.findIndex(p => p.includes(k + 1))];
      T(strip, 6, 14, sideChoice === 0 ? "once per turn" : "twice per turn", 13, { "font-weight": 700 });
      el("line", { x1: MID, y1: 30, x2: MID, y2: 200, stroke: "var(--muted)", "stroke-dasharray": "2 4" }, strip);
      for (let i = 0; i < E.n; i++) {
        const cx = X0 + PITCH * i, g = part(FP, "cyl", strip), v = vals[i];
        el("rect", { x: cx - 20, y: YB - 24, width: 40, height: 48, rx: 3, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 3, "stroke-dasharray": sp(i) || "none" }, g);
        T(g, cx, YB + 7, String(i + 1), 19, { "text-anchor": "middle", "font-weight": 700 });
        const len = v * SCL;
        if (Math.abs(len) > 0.6) {
          // up is away from the crankshaft, drawn above the cylinder; down is toward it, drawn below
          const base = len > 0 ? YB - 28 : YB + 28;
          arrow(strip, cx, base, cx, base - len, { width: 3, head: 9, dash: sideChoice === 0 ? null : "4 3" });
        }
        if (shown) halo(T(strip, cx, 30, mn(sgn(v)), 13, { "text-anchor": "middle" }));        // the numbers stay covered with the sums
      }
      // the plank under the row, level, on a pivot in the middle
      const pg = part(FP, "plank", strip);
      el("rect", { x: X0 - 34, y: 208, width: PITCH * (E.n - 1) + 68, height: 10, rx: 2, fill: pat.hatch, stroke: "var(--ink)", "stroke-width": 2 }, pg);
      el("polygon", { points: `${MID - 9},218 ${MID + 9},218 ${MID},230`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, pg);
      T(pg, MID, 250, "rocking: none", 14, { "text-anchor": "middle", "font-weight": 700 });
    }
    function paint() {
      const E = ENGINES[eng], S = sums(eng, phi);
      endView(svgs[0], 0, E, S); endView(svgs[1], 1, E, S);
      drawStrip(E, S);
      Rr("stripnote").textContent = shown ? "The number over each cylinder is its force, in units of m·r·ω²." : "Each cylinder's force value is covered with the sums; the arrows show which way it pushes.";
      host.querySelectorAll("[data-e]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.e === eng)));
      host.querySelectorAll("[data-s]").forEach(b => b.setAttribute("aria-pressed", String(+b.dataset.s === sideChoice)));
      const showB = host.querySelector('[data-a="show"]');
      showB.setAttribute("aria-pressed", String(shown)); showB.textContent = shown ? "Cover the sums" : "Show the sums";
      showB.setAttribute("aria-label", (shown ? "Cover the sums for the " : "Show the sums for the ") + E.name.toLowerCase());
      Rr("ang").textContent = `${phi}°`;
      Rr("tot").textContent = shown ? `once per turn ${mn(sgn(S.onceTotal))}; twice per turn ${mn(sgn(S.twiceTotal))} (units of m·r·ω²)` : "covered";
      Rr("note").textContent = `${E.name}. Each arrow is one cylinder's force: its height is the force. The once-per-turn arrows all have the same length. With rod ratio ${ROD}, each twice-per-turn arrow is a quarter as long as a once-per-turn arrow. Where arrows point the same way they are drawn side by side.`;
      const pairs = Rr("pairs"); pairs.innerHTML = "";
      const mid = h("li"); mid.innerHTML = '<i class="dot"></i>'; mid.appendChild(document.createTextNode("the middle of the engine")); pairs.appendChild(mid);
      E.pairs.forEach((p, k) => { const li = h("li"); li.innerHTML = `<i class="box" style="border-style:${k === 0 ? "solid" : k === 1 ? "dashed" : "dotted"};border-width:3px"></i>`; li.appendChild(document.createTextNode(`mirror pair: cylinders ${p.join(" and ")}`)); pairs.appendChild(li); });
      const level = v => Math.abs(v[1]) < 1e-9 ? ", but the total arrow points sideways, so its height (the force on the engine) is zero at this moment" : "";
      if (!playingF) put(Rr("cap"), `${E.name}, cylinder 1 at ${phi}°. ` + (shown
        ? `Once per turn the arrows ${Math.abs(S.onceTotal) < 1e-9 && Math.hypot(...S.onceV) < 1e-9 ? "close up: the total is zero" : "do not close up" + level(S.onceV)}; twice per turn they ${Math.hypot(...S.twiceV) < 1e-9 ? "close up: the total is zero" : "do not close up: the total is not zero" + level(S.twiceV)}.`
        : "The sums are covered. Work out where each cylinder's arrows point, add them tip to tail, and then show the sums to check."));
      sl.setAttribute("aria-valuetext", `${phi} degrees`);
    }
    /* Double the angles, in the once-per-turn end view: every cylinder's arrow turns from its throw's angle a to 2a, all of them
       at once (at each moment arrow i is at a_i(1 + s), s from 0 to 1, so each one turns twice as fast as the crankshaft would
       turn it), and shrinks to half: it then points the way that cylinder's twice-per-turn arrow points, drawn twice as long
       as the right-hand end view draws it (a quarter of the once-per-turn arrow, rod ratio 4), so that the chain can be seen;
       the about text says so. Then the arrows are laid tip to tail in the order of "Show the sums", the chain centered on
       the end view: the six make a closed triangle, two arrows to a side (cylinders 1 and 6, 3 and 4, 2 and 5 point the same way), and end where they began; the four all point the same way and stack to
       four arrows. All the arrows keep one length, so the sums are the same as at the true size. */
    const DORD = { four: [1, 4, 2, 3], six: [1, 6, 3, 4, 2, 5] }, DLEN = RING / 2;
    const ease = p => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, p)));
    let dm = null;
    const offsets = angs => {                                 // side-by-side offsets for arrows that point the same way, as the end view draws them
      const out = [], seen = [];
      angs.forEach((a, i) => { const gr = seen.find(q => Math.abs(((q.a - a + 540) % 360) - 180) < 1e-6); if (gr) gr.i.push(i); else seen.push({ a, i: [i] }); });
      seen.forEach(gr => gr.i.forEach((i, k) => { out[i] = (k - (gr.i.length - 1) / 2) * 7; }));
      return out;
    };
    // the four's stack points sideways when twice the crank angle is level (cylinder 1 at 45, 135, 225 or 315 degrees)
    const dSaid = d => d.key === "four"
      ? "Turned to twice its crank angle, each arrow became its cylinder\u2019s twice-per-turn arrow, whose height is the twice-per-turn force; at twice the angle it comes round twice per crankshaft turn. Laid tip to tail, all four pointed the same way and stacked to four times one arrow: nothing cancelled" + (norm360(2 * d.a1[0]) % 180 === 90
        ? ". At this crank angle the stack pointed sideways, so its height, the force, was zero; an eighth of a turn later it pointed straight up or down. So the four shakes up and down twice per turn."
        : ", so the four shakes up and down twice per turn.")
      : "Turned to twice its crank angle, each arrow became its cylinder\u2019s twice-per-turn arrow, whose height is the twice-per-turn force; at twice the angle it comes round twice per crankshaft turn. Laid tip to tail, the six made a closed triangle, two arrows to a side, and ended where they began: nothing was left over.";
    const said = Rr("said");                                 // the closing sentence, directly under the drawing it explains
    const dMove = oneMove(host, host.querySelector('[data-m="double"]'), said, dLayer, {
      T: 5200, hold: 2600,
      start: () => {
        said.hidden = true; said.textContent = "";
        paint();
        const E = ENGINES[eng], a1 = E.base.map(b => norm360(phi + b)), a2 = a1.map(a => norm360(2 * a));
        dm = { key: eng, E, a1, off1: offsets(a1), off2: offsets(a2) };
        svgs[0].classList.add("l6-mv", "l6-dim");
      },
      frame: p => {
        dLayer.innerHTML = "";
        const { E, a1, off1, off2 } = dm, s = ease(p / 0.45), m = ease((p - 0.5) / 0.38), Lend = DLEN;
        const chain = {}, pts = [[0, 0]]; let at = [0, 0];
        DORD[dm.key].forEach(c => { chain[c] = at; const u = dirOf(2 * a1[c - 1]); at = [at[0] + u[0] * Lend, at[1] + u[1] * Lend]; pts.push(at); });
        const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]), mid = [(Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2];
        Object.keys(chain).forEach(c => { chain[c] = [chain[c][0] - mid[0], chain[c][1] - mid[1]]; });
        for (let i = 0; i < E.n; i++) {
          const ang = a1[i] * (1 + s), L = RING + (DLEN - RING) * s, u = dirOf(ang), nrm = [-u[1], u[0]];
          const off = off1[i] + (off2[i] - off1[i]) * s, c = chain[i + 1];
          const x0 = CX + nrm[0] * off * (1 - m) + c[0] * m, y0 = CY + nrm[1] * off * (1 - m) + c[1] * m;
          const g = el("g", { "data-k": "dbl", "data-c": i + 1 }, dLayer);
          arrow(g, x0, y0, x0 + u[0] * L, y0 + u[1] * L, { width: 3 });
        }
        if (p >= 0.92 && Math.hypot(at[0], at[1]) < 1e-6) el("circle", { cx: CX - mid[0], cy: CY - mid[1], r: 7, fill: "none", stroke: "var(--ink)", "stroke-width": 2.5, "data-k": "closed" }, dLayer);
      },
      clear: () => { dLayer.innerHTML = ""; svgs[0].classList.remove("l6-dim"); },
      done: () => { said.hidden = false; return dSaid(dm); },
    });
    host.querySelectorAll("[data-e], [data-s], [data-a]").forEach(c => c.addEventListener(c.tagName === "INPUT" ? "input" : "click", () => { dMove.stop(); said.hidden = true; said.textContent = ""; }, true));
    host.querySelectorAll("[data-e]").forEach(b => b.addEventListener("click", () => { eng = b.dataset.e; shown = false; paint(); }));
    host.querySelectorAll("[data-s]").forEach(b => b.addEventListener("click", () => { sideChoice = +b.dataset.s; paint(); }));
    host.querySelector('[data-a="show"]').addEventListener("click", () => { shown = !shown; paint(); });
    sl.addEventListener("input", () => { phi = +sl.value; paint(); });
    let ph = 0;
    const pl = player(host.querySelector('[data-a="play"]'), dt => { if (ph >= 360 || Math.round(ph) !== phi) ph = phi >= 360 ? 0 : phi; playingF = true; ph = Math.min(360, ph + 40 * dt); phi = Math.round(ph); sl.value = phi; paint(); return phi < 360; },
      () => { playingF = false; paint(); });
    // pressing Double the angles while the crankshaft plays first stops it, by the reader's own press on Play
    host.querySelector('[data-m="double"]').addEventListener("click", () => { if (pl.on) host.querySelector('[data-a="play"]').click(); }, true);
    svgs.forEach(s => attachLabels(s, s.parentNode, FP));
    attachLabels(strip, Rr("strip"), FP);
    paint();
  }

  /* ------------------------------------------------------------------------------------------------ F4 a crankshaft twisting and springing back */
  // Twist model (illustrative, not any engine's): after a push at throw i, the angle by which a place on the shaft is ahead of
  // steady turning is  a(u, t) = AMP * lenfrac * f(t) * share(u),  where t is time on a slowed-down scale with no unit, and
  //   f(t) = K * exp(-G t) * sin(2 pi t / P)   (wind up, unwind, swing back past straight, settle; K makes its biggest value 1)
  //   share(u) = FLY + (1 - FLY) * min(1, (U_FLY - u) / (U_FLY - u_push))   (the push winds the shaft between its throw and the flywheel;
  //              beyond the throw, toward the front, the shaft rides along; the flywheel end moves almost not at all)
  //   lenfrac = (U_FLY - u_push) / (U_FLY - u_first): a push further from the flywheel winds more shaft, so twists more.
  const TW = { P: 1.4, G: 1.0, AMP: 50, FLY: 0.05, TEND: 3.0, U_FLY: 460, U0: 90, PITCH: 62, RJ: 12, AT: 30 };
  const tstar = Math.atan(2 * Math.PI / TW.P / TW.G) / (2 * Math.PI / TW.P);
  TW.K = 1 / (Math.exp(-TW.G * tstar) * Math.sin(2 * Math.PI / TW.P * tstar));
  const fT = t => TW.K * Math.exp(-TW.G * t) * Math.sin(2 * Math.PI * t / TW.P);
  const twistAt = (u, push, t) => {
    const up = TW.U0 + TW.PITCH * push, len = (TW.U_FLY - up) / (TW.U_FLY - TW.U0);
    return TW.AMP * len * fT(t) * (TW.FLY + (1 - TW.FLY) * Math.min(1, (TW.U_FLY - u) / (TW.U_FLY - up)));
  };
  const CP = {
    crankshaft: ["Crankshaft", "The long shaft with a throw for each cylinder. In this drawing it is not turning: only the twist on top of the steady turning is shown."],
    main: ["Main journal", "A plain length of the shaft between the throws. The painted line runs along its surface."],
    crankpin: ["Crankpin", "The offset pin of a throw. A power stroke pushes on it."],
    flywheel: ["Flywheel (output end)", "The heavy wheel at the end where the engine drives its load. It and the load hold this end of the shaft comparatively steady."],
    damper: ["Vibration damper", "Fitted at the end of the crankshaft away from the flywheel, where the twisting motion is largest."],
    line: ["The painted line", "A straight line painted along the shaft's surface from end to end. Where the shaft is twisted the line winds into a slight spiral. The dotted line shows where it would be with no twist."],
    push: ["The push", "A power stroke pushes this throw round. The curved arrow stands for that turning push."],
    dial: ["The dials", "Each dial shows how far that end of the shaft is ahead of (needle to the right) or behind (needle to the left) steady turning."],
    tv: ["Torsional vibration", "The shaft's twisting and unwinding, over and over: one part getting ahead of the rest and falling behind it."],
  };
  function crankTwist(host) {
    host.classList.add("fig", "fig-l6");
    host.innerHTML = `
      <div class="fig-engine l6-box" data-r="box"></div>
      <div class="l6-row">
        <div class="l6-controls">
          <div class="l6-btns" role="group" aria-label="Where the push comes from">
            <button type="button" data-k="0">Push from a front cylinder</button><button type="button" data-k="5">Push from a rear cylinder</button></div>
          <div class="l6-btns"><button type="button" data-a="play" aria-pressed="false">Play</button><button type="button" data-a="one">One power stroke</button></div>
          <label class="fig-speed">Time after the push (slowed right down) <input type="range" min="0" max="${TW.TEND}" step="0.05" value="0" data-a="t" aria-label="Time after the push, slowed right down, from 0 to ${TW.TEND}"></label>
        </div>
        <div class="l6-controls">
          <dl class="fig-readout"><div><dt>Front end</dt><dd class="small" data-r="f"></dd></div><div><dt>Flywheel end</dt><dd class="small" data-r="r"></dd></div></dl>
          <p class="l6-cap on" aria-live="polite" data-r="cap"></p>
          <ul class="l6-legend"><li><i class="thick"></i>painted line</li><li><i class="dot thin"></i>where it would be with no twist</li></ul>
        </div>
      </div>
      <p class="l6-note">Twist exaggerated many times. Only the twist is drawn, not the steady turning of the shaft. On a dial, a needle to the right means ahead of steady turning and to the left behind. The movement is slowed right down: in a running four-stroke six a power stroke comes every 120° of crankshaft turn, many times a second. Its size and speed are illustrative, not any engine's.</p>`;
    const Rr = k => host.querySelector(`[data-r="${k}"]`), box = Rr("box"), tsl = host.querySelector('[data-a="t"]');
    const svg = el("svg", { role: "group" }, box), pat = patterns(svg), g = el("g", {}, svg);
    let push = 0, t = 0, wide = true;
    const uv = (u, v) => wide ? [70 + u, 130 - v] : [190 + v, 64 + u];
    const rectUV = (parent, u0, v0, u1, v1, at) => {
      const a = uv(u0, v0), b = uv(u1, v1);
      return el("rect", Object.assign({ x: Math.min(a[0], b[0]), y: Math.min(a[1], b[1]), width: Math.abs(a[0] - b[0]), height: Math.abs(a[1] - b[1]) }, at), parent);
    };
    const line = (parent, p, q, at) => { const a = uv(...p), b = uv(...q); return el("line", Object.assign({ x1: a[0], y1: a[1], x2: b[0], y2: b[1] }, at), parent); };
    // label size: 13 units in the wide drawing (11 px or more from 600 px), 14 in the narrow one (11 px or more at phone width)
    const label = (parent, p, lines, anchor, size) => lines.forEach((s, i) => { const a = uv(...p), z = size || (wide ? 13 : 14); halo(T(parent, a[0], a[1] + i * (z + 4), s, z, { "text-anchor": anchor || "middle" })); });
    const word = a => Math.abs(a) < 1 ? "level with steady turning" : a > 0 ? "ahead of steady turning" : "behind steady turning";
    function draw() {
      g.innerHTML = "";
      svg.setAttribute("viewBox", wide ? "0 0 640 300" : "0 0 360 620");
      svg.setAttribute("aria-label", "A six-throw crankshaft seen from the side, with a vibration damper at the front end, a flywheel at the rear end and a painted line along the shaft that winds into a spiral when the shaft twists");
      const up = TW.U0 + TW.PITCH * push;
      const ang = u => twistAt(u, push, t), U1 = 28, UF = TW.U_FLY;
      // where the painted line would be with no twist
      line(g, [U1, 0], [UF, 0], { stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "2 4" });
      // the painted line: v = radius * sin(angle), seen on the shaft's near surface
      let d = ""; for (let u = U1; u <= UF; u += 4) { const p = uv(u, TW.RJ * Math.sin(rad(ang(u)))); d += (d ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1); }
      const pl = part(CP, "line", g);
      el("path", { d, fill: "none", stroke: "var(--ink)", "stroke-width": 3.5, "stroke-linejoin": "round" }, pl);
      // main journals
      const mj = part(CP, "main", g), xs = [U1];
      for (let i = 0; i < 6; i++) xs.push(TW.U0 + TW.PITCH * i - 20, TW.U0 + TW.PITCH * i + 20);
      xs.push(UF);
      for (let i = 0; i < xs.length; i += 2) rectUV(mj, xs[i], TW.RJ, xs[i + 1], -TW.RJ, { fill: "none", stroke: "var(--ink)", "stroke-width": 2 });
      for (let i = 0; i < 6; i++) {
        const u = TW.U0 + TW.PITCH * i, a = ENGINES.six.base[i] + ang(u), pv = TW.AT * Math.cos(rad(a)), tg = part(CP, "crankpin", g);
        const lo = Math.min(0, pv) - 8, hi = Math.max(0, pv) + 8;
        rectUV(tg, u - 20, hi, u - 10, lo, { fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2, rx: 4 });
        rectUV(tg, u + 10, hi, u + 20, lo, { fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2, rx: 4 });
        rectUV(tg, u - 17, pv + 7, u + 17, pv - 7, { fill: pat.hatch, stroke: "var(--ink)", "stroke-width": 2 });
      }
      // damper at the front, flywheel at the rear (both drawn as plain parts)
      const dg = part(CP, "damper", g);
      rectUV(dg, 0, 46, U1, -46, { fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2.5 });
      line(dg, [9, 46], [9, -46], { stroke: "var(--ink)", "stroke-width": 1.2 });
      const fg = part(CP, "flywheel", g);
      rectUV(fg, UF, 72, UF + 40, -72, { fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2.5 });
      line(fg, [UF + 14, 72], [UF + 14, -72], { stroke: "var(--ink)", "stroke-width": 1.2 });
      // the push: a curved arrow round the shaft at the pushed throw
      const ps = part(CP, "push", g), a0 = uv(up + 28, 52), a1 = uv(up + 28 + 22, 30), a2 = uv(up + 28 + 22, -30), a3 = uv(up + 28, -52);
      el("path", { d: `M${a0[0]} ${a0[1]} C${a1[0]} ${a1[1]} ${a2[0]} ${a2[1]} ${a3[0]} ${a3[1]}`, fill: "none", stroke: "var(--ink)", "stroke-width": 4, "stroke-linecap": "round" }, ps);
      { const e = uv(up + 28, -52), b = uv(up + 28 + 5, -40), dx = e[0] - b[0], dy = e[1] - b[1], m = Math.hypot(dx, dy);
        el("polygon", { points: `${e[0] + dx / m * 7},${e[1] + dy / m * 7} ${e[0] - dy / m * 8},${e[1] + dx / m * 8} ${e[0] + dy / m * 8},${e[1] - dx / m * 8}`, fill: "var(--ink)" }, ps); }
      // labels
      if (wide) {
        label(g, [14, 80], ["Vibration damper", "front"], "middle");
        label(g, [UF + 20, 92], ["Flywheel (output end)", "rear"], "middle");
        const pp = uv(up + 28, 52), end = push === 5; halo(T(g, pp[0] + (end ? -6 : 6), pp[1] - 8, "push of a power stroke", 14, { "text-anchor": end ? "end" : "start" }));
      } else {
        label(g, [14, -58], ["Vibration", "damper", "front"], "end");
        label(g, [UF + 20, -78], ["Flywheel", "(output end)", "rear"], "end");
        const pp = uv(up + (push === 5 ? 0 : 44), 66); halo(T(g, pp[0], pp[1] + 4, "push of a", 14, { "text-anchor": "start" })); halo(T(g, pp[0], pp[1] + 22, "power stroke", 14, { "text-anchor": "start" }));
      }
      // dials: needle straight up is steady turning; to the right is ahead, to the left behind
      const dial = (cx, cy, a, name, key, sides) => {
        const dgp = part(CP, "dial", g);
        el("circle", { cx, cy, r: 26, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, dgp);
        el("line", { x1: cx, y1: cy - 26, x2: cx, y2: cy - 17, stroke: "var(--ink)", "stroke-width": 2 }, dgp);
        const q = dirOf(Math.max(-80, Math.min(80, a)));
        const n = el("line", { x1: cx, y1: cy, x2: cx + q[0] * 22, y2: cy + q[1] * 22, stroke: "var(--ink)", "stroke-width": 3, "stroke-linecap": "round", "data-dial": key, "data-angle": a.toFixed(2) }, dgp);
        el("circle", { cx, cy, r: 3, fill: "var(--ink)" }, dgp);
        if (sides) { halo(T(g, cx - 30, cy - 2, "behind", 13, { "text-anchor": "end", fill: "var(--muted)" })); halo(T(g, cx + 30, cy - 2, "ahead", 13, { "text-anchor": "start", fill: "var(--muted)" })); }
        halo(T(g, cx, cy + 44, name, 14, { "text-anchor": "middle" }));
      };
      const aF = ang(0), aR = ang(UF);
      if (wide) { dial(110, 236, aF, "front end", "front", true); dial(570, 236, aR, "flywheel end", "rear", true); }
      else { dial(300, 100, aF, "front end", "front", false); dial(300, 560, aR, "flywheel end", "rear", false); }
      Rr("f").textContent = word(aF); Rr("r").textContent = word(aR);
      tsl.setAttribute("aria-valuetext", `${t.toFixed(2)} of ${TW.TEND.toFixed(2)} on the slowed-down time scale`);
      put(Rr("cap"), `A power stroke's push at ${push === 0 ? "a front" : "a rear"} cylinder. The front end is ${word(aF)}; the flywheel end is ${word(aR)}${Math.abs(aR) < 1 ? "" : ", by much less"}.`);
      host.querySelectorAll("[data-k]").forEach(b => b.setAttribute("aria-pressed", String(+b.dataset.k === push)));
    }
    host.querySelectorAll("[data-k]").forEach(b => b.addEventListener("click", () => { push = +b.dataset.k; draw(); }));
    tsl.addEventListener("input", () => { t = +tsl.value; pl.stop(); draw(); });
    const pl = player(host.querySelector('[data-a="play"]'), dt => { t = Math.min(TW.TEND, t + dt); tsl.value = t; draw(); return t < TW.TEND; });
    host.querySelector('[data-a="one"]').addEventListener("click", () => {
      t = 0; tsl.value = 0; draw();
      if (!STILL) { const b = host.querySelector('[data-a="play"]'); if (b.getAttribute("aria-pressed") !== "true") b.click(); }
    });
    attachLabels(svg, box, CP);
    partsKey(box, CP, ["crankshaft", "main", "crankpin", "line", "push", "flywheel", "damper", "dial", "tv"]);
    // the wide drawing is used only where its smallest labels (13 units in a 640-unit box) come out at 11 px or more
    if (window.ResizeObserver) new ResizeObserver(es => { const w = es[0].contentRect.width; if (w > 0 && (w >= 600) !== wide) { wide = w >= 600; draw(); } }).observe(box);
    wide = (box.clientWidth || 640) >= 600;
    draw();
  }

  /* ------------------------------------------------------------------------------------------------ F5 inside a vibration damper */
  // Illustrative motion (no scale, slowed down; t has no unit): how far the hub and the outer ring are ahead of steady turning, in
  // degrees, after the crankshaft's front end suddenly speeds up and then unwinds.
  //   hub (prescribed, the same for both types): D * smoothstep(t / T1) while speeding up (t < T1), then
  //        D * (1 - smoothstep((t - T1) / (T2 - T1))) while unwinding, then 0; its speed and its rate of change of speed in closed form.
  //   friction type: dry friction on the difference in speed. The heavy ring keeps its speed except for what the clutch passes
  //        to it, and the clutch can pass only a limited turning force, so while the two turn at different speeds (the clutch
  //        slips) the ring's speed changes toward the hub's by at most A per unit of time. When the speeds match and the hub's
  //        rate of change of speed is within A, they lock and turn together, with whatever offset the marks have by then.
  //   rubber type (a sketch, not worked out from the ring's weight): the ring follows the hub through the rubber,
  //        o' = (hub - o) / TAU.
  //   Explicit steps of DT from t = 0. tools/test_fig_l06.py repeats the same arithmetic in Python.
  //   LINE: one threshold for "lined up" in the readout and for "back at rest" in the words, so the two always agree.
  //   TEND: each type's own run length: the rubber type's lasts until its ring is within LINE; the friction type's ends shortly
  //   after the clutch has locked with both at rest (from 2.25), so Play does not sit on an unchanging drawing.
  const DM = { D: 28, T1: 1.0, T2: 2.2, TEND: { rubber: 4.0, friction: 2.5 }, TAU: 0.35, A: 80, DT: 0.005, MOVE: 2, LINE: 0.05 };
  const smooth = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
  const hubAt = t => t < DM.T1 ? DM.D * smooth(t / DM.T1) : t < DM.T2 ? DM.D * (1 - smooth((t - DM.T1) / (DM.T2 - DM.T1))) : 0;
  const hubV = t => { if (t < DM.T1) { const x = t / DM.T1; return DM.D / DM.T1 * 6 * x * (1 - x); }
    if (t < DM.T2) { const L = DM.T2 - DM.T1, y = (t - DM.T1) / L; return -DM.D / L * 6 * y * (1 - y); } return 0; };
  const hubA = t => { if (t < DM.T1) { const x = t / DM.T1; return DM.D / DM.T1 / DM.T1 * 6 * (1 - 2 * x); }
    if (t < DM.T2) { const L = DM.T2 - DM.T1, y = (t - DM.T1) / L; return -DM.D / L / L * 6 * (1 - 2 * y); } return 0; };
  function damperAt(kind, t) {
    const n = Math.round(t / DM.DT);
    let o = 0, w = 0, locked = true, off = 0;
    for (let k = 0; k < n; k++) {
      const tk = k * DM.DT;
      if (kind === "rubber") { w = (hubAt(tk) - o) / DM.TAU; o += DM.DT * w; continue; }
      const hv = hubV(tk), ha = hubA(tk);
      if (locked && Math.abs(ha) > DM.A) locked = false;            // the clutch cannot pass the turning force needed: it slips
      if (locked) w = hv;
      else {
        const dv = hv - w;
        if (Math.abs(dv) <= DM.A * DM.DT) { w = hv; if (Math.abs(ha) <= DM.A) { locked = true; off = hubAt(tk) - o; } }
        else w += DM.A * DM.DT * (dv > 0 ? 1 : -1);
      }
      o = locked ? hubAt((k + 1) * DM.DT) - off : o + w * DM.DT;
    }
    const tn = n * DM.DT;
    if (kind === "rubber") w = (hubAt(tn) - o) / DM.TAU;
    return { hub: hubAt(tn), outer: o, hubSpeed: hubV(tn), ringSpeed: w, locked: kind === "friction" && locked };
  }
  // the state the words describe, from the model's state; key is for the tests, words are what the drawing says
  function damperState(kind, t, st) {
    const gap = st.hub - st.outer, small = 0.02 * DM.D;
    const still = Math.abs(st.hubSpeed) < DM.MOVE && Math.abs(st.ringSpeed) < DM.MOVE;
    if (t === 0) return ["rest", "At rest:", "the marks are lined up"];
    if (kind === "friction") {
      if (!st.locked) return ["slip", "Clutch slips:", "the outer ring tends to keep its speed"];
      if (!still) return ["hold", "Clutch holds:", "the outer ring turns with the hub"];
      return Math.abs(gap) <= small ? ["rest", "At rest:", "the marks are lined up"] : ["offset", "Clutch holds, both at rest:", "the marks stay offset"];
    }
    if (t > DM.T1 && still && Math.abs(st.hub) < DM.LINE && Math.abs(st.outer) < DM.LINE) return ["back", "Back at rest:", "the marks are lined up again"];
    const growing = gap * (st.hubSpeed - st.ringSpeed) > 0;
    if (Math.abs(gap) <= small) {
      if (st.hubSpeed > 0) return ["squeeze", "Rubber squeezed:", "energy stored"];
      // the marks pass each other only while the hub is moving; once it has stopped, the ring is only creeping back into line
      return Math.abs(st.hubSpeed) >= DM.MOVE ? ["cross", "The marks line up for a moment:", "the rubber is not squeezed"]
        : ["settle", "Nearly back at rest:", "the outer ring is easing back into line"];
    }
    if (!growing) return ["release", "Rubber springs back:", "energy given back"];
    return gap > 0 ? ["squeeze", "Rubber squeezed:", "energy stored"] : ["squeeze-back", "Rubber squeezed the other way:", "energy stored"];
  }
  const DP = {
    hub: ["Hub", "The inner piece, fixed on the crankshaft's front end. It twists and unwinds with the shaft."],
    rubber: ["Rubber isolator", "Rubber bonded between the hub and the outer ring. It links them, and is squeezed when they move against each other."],
    outer: ["Outer ring", "The heavy outer piece. It tends to keep its speed when the hub's speed changes suddenly. TM 9-8000's drawing labels it “damper”."],
    shaft: ["Crankshaft (front end)", "The front end of the crankshaft. The hub is fixed on it."],
    clutch: ["Friction clutch", "The adjustable friction link between the hub and the outer ring: two rubbing surfaces, pressed together by springs on the adjusting screws."],
    screw: ["Adjusting screw", "A screw with a spring: it sets how hard the clutch's surfaces are pressed together."],
    marks: ["The two marks", "One mark on the hub and one on the outer ring, lined up when nothing is happening. The dotted line is steady turning."],
  };
  function damperInside(host) {
    host.classList.add("fig", "fig-l6");
    host.innerHTML = `
      <div class="l6-row wide">
        <div class="fig-engine l6-box" data-r="box"></div>
        <div class="l6-controls">
          <div class="l6-btns" role="group" aria-label="Type of damper"><button type="button" data-k="rubber">Rubber type</button><button type="button" data-k="friction">Friction type</button></div>
          <div class="l6-btns"><button type="button" data-a="go">Sudden speed-up, then unwind</button></div>
          <label class="fig-speed">Time after the speed-up (slowed right down) <input type="range" min="0" max="${DM.TEND.rubber}" step="0.05" value="0" data-a="t" aria-label="Time after the speed-up, slowed right down, from 0 to ${DM.TEND.rubber}"></label>
          <dl class="fig-readout"><div><dt>Hub's mark</dt><dd data-r="hub"></dd></div><div><dt>Outer ring's mark</dt><dd data-r="out"></dd></div></dl>
          <p class="l6-cap on" aria-live="polite" data-r="cap"></p>
          <ul class="l6-legend"><li>▲ mark on the hub</li><li>◇ mark on the outer ring</li><li><i class="dot thin"></i>steady turning</li><li><i class="box hatch"></i>cut metal</li><li data-r="lgr"><i class="box dots"></i>rubber</li></ul>
        </div>
      </div>
      <p class="l6-note" data-r="note"></p>`;
    const Rr = k => host.querySelector(`[data-r="${k}"]`), tsl = host.querySelector('[data-a="t"]');
    const VW = 420, VH = 612, FS = 16;                 // FS: label size; 16 units come out at about 11 px or more at phone width
    Rr("box").style.maxWidth = "460px";               // and at most about 17.5 px on a desktop
    const svg = el("svg", { viewBox: `0 0 ${VW} ${VH}`, role: "group", "aria-label": "A half section through a vibration damper, cut along the crankshaft's axis, and below it an end view with a mark on the hub and a mark on the outer ring" }, Rr("box"));
    const pat = patterns(svg), g = el("g", {}, svg);
    let kind = "rubber", t = 0, raf = 0;
    const YA = 232, KS = 1.35, PX = x => 210 + (x - 210) * KS, PY = r => YA - r * KS;
    const poly = (parent, pts, at) => el("polygon", Object.assign({ points: pts.map(([x, r]) => `${x},${YA - r}`).join(" ") }, at), parent);
    const rectXR = (parent, x0, r0, x1, r1, at) => el("rect", Object.assign({ x: x0, y: YA - r1, width: x1 - x0, height: r1 - r0 }, at), parent);
    const CW = FS * 0.6;                               // width of one character of the monospaced labels
    // a label of one or more lines with a dashed leader from its end (from: "end", text to the left), its start ("start", text to
    // the right) or its top ("top", text below the part) to the dot on the part
    const lab = (parent, lines, tx, ty, anchor, px, py, from) => {
      const lg = el("g", { "aria-hidden": "true" }, parent), wmax = Math.max(...lines.map(l => l.length)) * CW;
      const x1 = from === "top" ? (anchor === "end" ? tx - wmax / 2 : tx + wmax / 2) : from === "end" ? tx + lines[0].length * CW + 4 : tx - 4;
      const y1 = from === "top" ? ty - FS : ty - FS * 0.3;
      el("line", { x1, y1, x2: px, y2: py, stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "2 2" }, lg);
      el("circle", { cx: px, cy: py, r: 3, fill: "var(--ink)", stroke: "var(--panel)" }, lg);
      lines.forEach((s, i) => halo(T(lg, tx, ty + i * (FS + 4), s, FS, { "text-anchor": anchor })));
    };
    const pol = (r, a, cx, cy) => [cx + r * Math.sin(rad(a)), cy - r * Math.cos(rad(a))];
    let lastKey = "";
    function draw() {
      g.innerHTML = "";
      const st = damperAt(kind, t), hubA_ = st.hub, outA = st.outer;
      const cut = { stroke: "var(--ink)", "stroke-width": 2 };
      // ---- half section (axis at the bottom)
      const sec = el("g", { transform: `translate(210 ${YA}) scale(${KS}) translate(-210 ${-YA})` }, g);
      const sg = part(DP, "shaft", sec);
      rectXR(sg, 120, 0, 340, 16, Object.assign({ fill: pat.hatch }, cut));
      el("line", { x1: 100, y1: YA, x2: 350, y2: YA, stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "10 3 2 3" }, sec);   // axis
      T(g, PX(100), YA + FS + 4, "axis", FS, { "text-anchor": "start", fill: "var(--muted)" });
      if (kind === "rubber") {
        const hg = part(DP, "hub", sec);
        poly(hg, [[130, 16], [250, 16], [250, 34], [192, 34], [192, 72], [168, 72], [168, 34], [130, 34]], Object.assign({ fill: pat.hatch }, cut));
        const rg = part(DP, "rubber", sec);
        rectXR(rg, 162, 72, 198, 88, Object.assign({ fill: pat.dots }, cut));
        const og = part(DP, "outer", sec);
        rectXR(og, 152, 88, 208, 124, Object.assign({ fill: pat.cross }, cut));
        lab(g, ["Outer ring"], 6, 70, "start", PX(170), PY(112), "end");
        lab(g, ["Rubber", "isolator"], 6, 132, "start", PX(168), PY(80), "end");
        lab(g, ["Hub"], 6, 204, "start", PX(140), PY(26), "end");
      } else {
        const hg = part(DP, "hub", sec);
        poly(hg, [[130, 16], [260, 16], [260, 34], [192, 34], [192, 76], [176, 76], [176, 34], [130, 34]], Object.assign({ fill: pat.hatch }, cut));
        const cg = part(DP, "clutch", sec);
        rectXR(cg, 170, 44, 176, 76, Object.assign({ fill: pat.dense }, cut));
        rectXR(cg, 192, 44, 198, 76, Object.assign({ fill: pat.dense }, cut));
        const og = part(DP, "outer", sec);
        poly(og, [[158, 48], [170, 48], [170, 100], [210, 100], [210, 124], [158, 124]], Object.assign({ fill: pat.cross }, cut));
        rectXR(og, 198, 56, 210, 100, Object.assign({ fill: pat.cross }, cut));
        const sc = part(DP, "screw", sec);
        el("line", { x1: 170, y1: YA - 88, x2: 232, y2: YA - 88, stroke: "var(--ink)", "stroke-width": 3 }, sc);
        rectXR(sc, 232, 82, 242, 94, Object.assign({ fill: "var(--panel)" }, cut));
        let d = `M210 ${YA - 88}`; for (let i = 0; i < 6; i++) d += ` L${213 + i * 3.4} ${YA - 88 + (i % 2 ? 6 : -6)}`; d += ` L232 ${YA - 88}`;
        el("path", { d, fill: "none", stroke: "var(--ink)", "stroke-width": 1.8 }, sc);
        lab(g, ["Outer ring"], 6, 70, "start", PX(182), PY(112), "end");
        lab(g, ["Friction", "clutch"], 6, 132, "start", PX(173), PY(62), "end");
        lab(g, ["Hub"], 6, 204, "start", PX(140), PY(26), "end");
        lab(g, ["Adjusting", "screw"], 290, 84, "start", PX(237), PY(88), "start");
      }
      lab(g, ["Crankshaft", "(front end)"], 414, 268, "end", PX(320), PY(8), "top");
      // ---- end view
      const CX = 210, CY = 430, rIn = 16, rHub = 72, rLink = 88, rOut = 124;
      T(g, 6, 306, "End view", FS, { "font-weight": 700 });
      const ev = part(DP, "marks", g);
      el("line", { x1: CX, y1: CY - rOut - 10, x2: CX, y2: CY, stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "1.5 4" }, ev);   // steady turning
      const ringAt = (r0, r1, fill, a, w) => el("path", { d: `M${CX + r1} ${CY} A${r1} ${r1} 0 1 1 ${CX - r1} ${CY} A${r1} ${r1} 0 1 1 ${CX + r1} ${CY} M${CX + r0} ${CY} A${r0} ${r0} 0 1 0 ${CX - r0} ${CY} A${r0} ${r0} 0 1 0 ${CX + r0} ${CY} Z`, "fill-rule": "evenodd", fill, stroke: "var(--ink)", "stroke-width": w || 2 }, g);
      ringAt(rLink, rOut, "var(--panel)", 0, 2.5);
      ringAt(rIn, rHub, "var(--panel)", 0, 2.5);
      // the link between hub and outer ring
      if (kind === "rubber") {
        const N = 18;
        for (let k = 0; k < N; k++) {
          const a = k * 360 / N, p = pol(rHub, a + hubA_, CX, CY), q = pol(rLink, a + outA, CX, CY);
          el("line", { x1: p[0], y1: p[1], x2: q[0], y2: q[1], stroke: "var(--ink)", "stroke-width": 3 }, g);
        }
        // the rubber's bounding arcs: the hub's rim and the outer ring's inner face
        el("circle", { cx: CX, cy: CY, r: rHub, fill: "none", stroke: "var(--ink)", "stroke-width": 2.5 }, g);
      } else {
        el("circle", { cx: CX, cy: CY, r: (rHub + rLink) / 2, fill: "none", stroke: "var(--ink)", "stroke-width": 3, "stroke-dasharray": "3 3" }, g);
        el("circle", { cx: CX, cy: CY, r: rHub, fill: "none", stroke: "var(--ink)", "stroke-width": 2.5 }, g);
      }
      el("circle", { cx: CX, cy: CY, r: rIn, fill: pat.hatch, stroke: "var(--ink)", "stroke-width": 2 }, g);
      // marks: a filled triangle on the hub rim, an open diamond on the outer ring
      const tri = pol(rHub - 6, hubA_, CX, CY), tl = pol(rHub - 24, hubA_ - 5, CX, CY), tr = pol(rHub - 24, hubA_ + 5, CX, CY);
      el("polygon", { points: `${tri} ${tl} ${tr}`, fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1.5, "data-mark": "hub", "data-angle": hubA_.toFixed(2) }, g);
      const dr = 8;
      const dm = [pol(rOut - 14 + dr, outA, CX, CY), pol(rOut - 14, outA + 4, CX, CY), pol(rOut - 14 - dr, outA, CX, CY), pol(rOut - 14, outA - 4, CX, CY)];
      el("polygon", { points: dm.map(p => p.join(",")).join(" "), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2.5, "data-mark": "outer", "data-angle": outA.toFixed(2), "data-speed": st.ringSpeed.toFixed(3) }, g);
      // the state, in two lines under the end view, from the same model state
      const [key, head, rest] = damperState(kind, t, st);
      const sayG = el("g", { "data-say": key }, g);
      halo(T(sayG, 210, 576, head, FS, { "text-anchor": "middle", "font-weight": 700 }));
      halo(T(sayG, 210, 598, rest, FS, { "text-anchor": "middle" }));
      const ah = a => Math.abs(a) < DM.LINE ? "0° (lined up)" : `${fmt(Math.abs(a), 1)}° ${a < 0 ? "behind" : "ahead"}`;
      Rr("hub").textContent = ah(hubA_); Rr("out").textContent = ah(outA);
      Rr("lgr").hidden = kind !== "rubber";
      // the live caption changes only when the state changes, not with every step of the motion
      if (key + kind !== lastKey) { lastKey = key + kind; put(Rr("cap"), `${kind === "rubber" ? "Rubber type" : "Friction type"}. ${head} ${rest}.`); }
      tsl.setAttribute("aria-valuetext", `${t.toFixed(2)} of ${DM.TEND[kind].toFixed(2)} on the slowed-down time scale; ${head} ${rest}`);
      Rr("note").textContent = "Simplified: drawn from the idea in TM 9-8000's drawing, not any particular damper, and not to scale. The movement is slowed right down, and the marks are turned by far more than a real damper turns. The hub's motion is the same for both types: the figure shows how the link behaves, not how much the twisting is reduced. " +
        (kind === "friction" ? "Friction type: the clutch can pass only a limited turning force, so it changes the heavy ring's speed only gradually. It slips while the two turn at different speeds and holds once their speeds match, wherever the marks are by then."
          : "Rubber type: a sketch. It shows the ring lagging behind the hub and catching up through the rubber; it is not worked out from the ring's weight. " +
            "The rubber is squeezed whenever the hub and the ring are out of line: one way while the hub runs ahead, the other way while it falls back past the ring. Each time, it gives the energy back as they come into line again. The lesson text gives the short version of this.");
      host.querySelectorAll("[data-k]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.k === kind)));
    }
    host.querySelectorAll("[data-k]").forEach(b => b.addEventListener("click", () => { kind = b.dataset.k; stop(); t = 0; setRun(); tsl.value = 0; rekey(); draw(); }));
    // each type has its own run length: the slider's end and its spoken name follow the type shown
    function setRun() { tsl.max = DM.TEND[kind]; tsl.setAttribute("aria-label", `Time after the speed-up, slowed right down, from 0 to ${DM.TEND[kind]}`); }
    tsl.addEventListener("input", () => { stop(); t = +tsl.value; draw(); });
    function stop() { cancelAnimationFrame(raf); raf = 0; }
    host.querySelector('[data-a="go"]').addEventListener("click", () => {
      stop(); t = 0; tsl.value = 0; draw();
      if (STILL) return;                                           // with reduced motion, the slider steps through it
      let last = performance.now();                                 // a frame time before the click counts as no time
      const step = now => { t = Math.min(DM.TEND[kind], t + Math.max(0, Math.min(0.05, (now - last) / 1000))); last = now; t = Math.round(t * 100) / 100; tsl.value = t; draw(); if (t < DM.TEND[kind]) raf = requestAnimationFrame(step); };
      raf = requestAnimationFrame(step);
    });
    attachLabels(svg, Rr("box"), DP);
    // the parts list under the drawing names only the parts of the type shown, so it is rebuilt when the type changes
    function rekey() {
      Rr("box").querySelectorAll(":scope > .fig-key, :scope > .fig-key-desc").forEach(n => n.remove());
      partsKey(Rr("box"), DP, kind === "rubber" ? ["hub", "rubber", "outer", "shaft", "marks"] : ["hub", "outer", "clutch", "screw", "shaft", "marks"]);
    }
    rekey();
    draw();
  }

  K.register("arrows-and-waves", arrowsWaves);
  K.register("round-and-up-down", roundUpDown);
  K.register("two-waves", twoWaves);
  K.register("adding-arrows", addingArrows);
  K.register("crankshaft-twist", crankTwist);
  K.register("damper-inside", damperInside);
})();
