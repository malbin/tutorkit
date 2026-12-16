/* The index's opening picture, moving (tools/build_site.py inlines this file when the course has one). The piston, connecting
   rod and crankshaft of Lesson 2's exploded view (explodedView in l02-figures.js) run slowly, ease to a stop with the crankpin
   at the top, come apart along the drawing's assembly lines into exactly the still picture (cover.svg), hold, go back
   together and run again. Same parts, sizes, viewpoint and projection as that figure, drawn from the crank angle and from
   how far each part has come out. Plain browser JS, no libraries.

   window.CoverMotion, for the tests: at(ms) (crank angle, how far apart, closeness of the view), pose(angle, apart) and
   solids(angle, apart) (the parts in the drawing's own coordinates), drawing(angle, apart, close) (an SVG of that moment). */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const deg = a => a * Math.PI / 180;
  const ease = p => p <= 0 ? 0 : p >= 1 ? 1 : 0.5 - 0.5 * Math.cos(Math.PI * p);
  const span = (u, a, b) => ease((u - a) / (b - a));

  // ---- The drawing's own numbers (explodedView). World x = crankshaft axis, y = sideways, z = up; isometric projection.
  const M = [145, 470], c = 70, L = 150;                      // left end of the center line on screen; crank radius; rod length
  const proj = (x, y, z) => [M[0] + 0.866 * (x - y), M[1] + 0.5 * (x + y) - z];
  const ROD = [85, 101], SHELL = [86, 100], PX = 93, PR = 52, PH = 92, HOLE = 32, WALL = PX + PR;   // rod and shells along x; piston
  const PIN = { r: 11, x0: 45, x1: 141 };                     // the pin put together: centered in the piston
  // How far each part goes when it is fully out (the still picture): along the rod (rod, shells, rod cap), up (piston, off
  // the rod), along x (pin) and down (main bearing cap and shell). And the share of the coming-apart time each one moves in:
  // the order a person takes them out, overlapping a little.
  const OUT = { cap: 178, shellL: 150, rod: 82, shellU: 38, pin: 140, piston: 104, mainShell: 34, mainCap: 60 };
  const WHEN = { cap: [0, 0.34], rod: [0.2, 0.55], shellU: [0.25, 0.47], pin: [0.4, 0.8], piston: [0.62, 0.95], main: [0.66, 1] };

  const circ = (r, cz, a0 = 0, a1 = 360, n = 24) => Array.from({ length: n + 1 }, (_, i) => {
    const t = deg(a0 + (a1 - a0) * i / n); return [r * Math.cos(t), cz + r * Math.sin(t)]; });
  const ring = (R, r, a0, a1) => circ(R, 0, a0, a1, 12).concat(circ(r, 0, a0, a1, 12).reverse());
  function hull(ps) {
    ps = ps.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = [];
    for (const p of ps) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of ps.slice().reverse()) { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  }
  // Faces in each part's own frame (sideways, up), centered on the part's center.
  const F = {
    journal: circ(22, 0).slice(0, -1),
    web: hull(circ(38, 0).concat(circ(30, c))),            // crank frame: the crankpin straight up
    crankpin: circ(20, 0).slice(0, -1),
    rod: circ(34, 0, 0, 70, 5).concat([[9, L - 14]], circ(18, L, -60, 240, 14), [[-9, L - 14]], circ(34, 0, 110, 180, 5), circ(22, 0, 0, 180, 12).reverse()),
    shellU: ring(24, 21, 0, 180), shellL: ring(24, 21, 180, 360), cap: ring(34, 22, 180, 360),
    mainShell: ring(26, 22, 180, 360),
    mainCap: [[-44, 0]].concat(circ(30, 0, 180, 360, 10), [[44, 0], [44, -34], [-44, -34]]),
    pin: circ(PIN.r, 0).slice(0, -1),
  };

  // ---- Where everything is, from the crank angle (degrees from TDC) and how far apart (0 together, 1 the still picture).
  function apart(u) {
    const o = {};
    for (const k of ["cap", "rod", "shellU", "pin", "piston"]) o[k] = span(u, WHEN[k][0], WHEN[k][1]);
    o.shellL = o.cap; o.mainShell = o.mainCap = span(u, WHEN.main[0], WHEN.main[1]);
    return o;
  }
  function pose(theta, u) {
    const t = deg(theta), a = apart(u || 0);
    const C = [-c * Math.sin(t), c * Math.cos(t)];          // crankpin center: clockwise on screen, as the course's other crank figures
    const s = c * Math.cos(t) + Math.sqrt(L * L - c * c * Math.sin(t) ** 2);
    const d = [-C[0] / L, (s - C[1]) / L], n = [d[1], -d[0]];   // along the rod (big end to pin) and across it
    const along = (p, k) => [p[0] + k * d[0], p[1] + k * d[1]];
    const B = along(C, OUT.rod * a.rod), eye = along(B, L);
    const pin = [eye[0], eye[1] + OUT.piston * a.piston];   // the piston's pin hole: the piston lifts straight up off the rod
    const slide = OUT.pin * a.pin;
    return { theta, u: u || 0, apart: a, C, s, d, n, B, eye, pin,
      shellU: along(C, OUT.shellU * a.shellU), shellL: along(C, -OUT.shellL * a.shellL), cap: along(C, -OUT.cap * a.cap),
      pinX: [PIN.x0 + slide, PIN.x1 + slide], piston: [PX, pin[0], pin[1] - HOLE],
      mainShell: -OUT.mainShell * a.mainShell, mainCap: -OUT.mainCap * a.mainCap };
  }
  // Every part in the drawing's coordinates: x from x0 to x1, its face as [sideways, up] points.
  function solids(theta, u) {
    const p = pose(theta, u), t = deg(theta), ct = Math.cos(t), st = Math.sin(t);
    const crank = f => f.map(([y, z]) => [y * ct - z * st, y * st + z * ct]);
    const rodF = (o, f) => f.map(([y, z]) => [o[0] + y * p.n[0] + z * p.d[0], o[1] + y * p.n[1] + z * p.d[1]]);
    const at = (o, f) => f.map(([y, z]) => [o[0] + y, o[1] + z]);
    return { pose: p,
      mainCap: { x: [3, 37], face: at([0, p.mainCap], F.mainCap) }, mainShell: { x: [6, 34], face: at([0, p.mainShell], F.mainShell) },
      mainJ1: { x: [0, 40], face: F.journal }, web1: { x: [40, 58], face: crank(F.web) }, crankpin: { x: [58, 128], face: at(p.C, F.crankpin) },
      shellU: { x: SHELL, face: rodF(p.shellU, F.shellU) }, shellL: { x: SHELL, face: rodF(p.shellL, F.shellL) },
      rod: { x: ROD, face: rodF(p.B, F.rod) }, cap: { x: ROD, face: rodF(p.cap, F.cap) },
      web2: { x: [128, 146], face: crank(F.web) }, mainJ2: { x: [146, 186], face: F.journal },
      pin: { x: p.pinX, face: at(p.pin, F.pin) },
      piston: { x: [PX - PR, PX + PR], bottom: p.piston[2], top: p.piston[2] + PH, r: PR } };
  }

  // ---- The loop, in milliseconds. Running at one turn in 3 s; easing in and out keeps speed continuous everywhere.
  const W = 360 / 3000;                                      // degrees per ms
  const PHASES = [["start", 2000], ["run", 6500], ["stop", 3000], ["apart", 3000], ["hold", 4000], ["together", 2500]];
  const T = PHASES.reduce((a, p) => a + p[1], 0);
  const BEGIN = 2000 + 6500 + 3000 + 3000 + 1500;            // the first frame: the still picture, part way through the hold
  const sinc = x => Math.sin(Math.PI * x) / (2 * Math.PI);
  function at(ms) {
    let t = ((ms % T) + T) % T, theta = 0, u = 0, phase;
    for (const [name, len] of PHASES) {
      if (t < len || name === "together") {
        const p = Math.min(1, t / len); phase = name;
        if (name === "start") theta = W * len * (p / 2 - sinc(p));                       // speed 0 to full
        else if (name === "run") theta = W * 1000 + W * t;
        else if (name === "stop") theta = W * 1000 + W * 6500 + W * len * (p / 2 + sinc(p));  // full speed to 0, at TDC
        else if (name === "apart") u = p;
        else if (name === "hold") u = 1;
        else u = 1 - p;
        break;
      }
      t -= len;
    }
    theta = theta % 360;
    return { phase, theta, u, close: 1 - span(u, 0, 0.7) };
  }

  // ---- The view: the still picture's box, or closer in while the parts are together (same shape, so the page never moves).
  const STILL = [104, 8, 300, 664], NEAR = [89, 125, 273, 604.24];
  const box = k => STILL.map((v, i) => v + (NEAR[i] - v) * k);

  // ---- Drawing. Elements are made once; each frame only sets points and positions.
  const f1 = v => (Math.round(v * 10) / 10).toFixed(1);
  const pts = a => a.map(p => f1(p[0]) + "," + f1(p[1])).join(" ");
  function make(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) {
      if ((k === "fill" || k === "stroke") && String(attrs[k]).includes("var(")) e.style[k] = attrs[k];
      else e.setAttribute(k, attrs[k]);
    }
    if (parent) parent.appendChild(e);
    return e;
  }
  const edge = { stroke: "var(--x-edge)", "stroke-width": 0.6, "stroke-linejoin": "round" };
  const poly = (g, fill, extra) => make("polygon", Object.assign({ fill }, edge, extra || {}), g);
  // A slab: the face at x0 and x1 and the sides between. Convex: one outline for the sides. Otherwise one strip per edge.
  function slab(g, tone, size, convex) {
    const side = `var(--x-${tone}-side)`;
    const strips = convex ? [poly(g, side)] : Array.from({ length: size }, () => poly(g, side, { stroke: side, "stroke-width": 0.5 }));
    const front = poly(g, `var(--x-${tone})`);
    return (x0, x1, face) => {
      const b = face.map(([y, z]) => proj(x0, y, z)), f = face.map(([y, z]) => proj(x1, y, z));
      if (convex) strips[0].setAttribute("points", pts(hull(b.concat(f))));
      else face.forEach((_, i) => { const j = (i + 1) % face.length; strips[i].setAttribute("points", pts([b[i], b[j], f[j], f[i]])); });
      front.setAttribute("points", pts(f));
    };
  }

  function drawing() {
    const svg = make("svg", { viewBox: STILL.join(" "), "aria-hidden": "true", focusable: "false", class: "cover-drawing" });
    const G = () => make("g", {}, svg);
    const set = (e, a) => { for (const k in a) e.setAttribute(k, a[k]); };
    const S = {};
    S.mainCap = slab(G(), "iron", F.mainCap.length);
    S.mainShell = slab(G(), "brg", F.mainShell.length);
    slab(G(), "steel", 0, true)(0, 40, F.journal);
    S.web1 = slab(G(), "steel", 0, true);
    S.crankpin = slab(G(), "steel", 0, true);
    S.shellU = slab(G(), "brg", F.shellU.length);
    S.shellL = slab(G(), "brg", F.shellL.length);
    S.rod = slab(G(), "rod", F.rod.length);
    const eye = make("ellipse", { rx: 6.3, ry: 11, fill: "var(--x-hole)", stroke: "var(--x-edge)", "stroke-width": 0.6 }, G());
    S.cap = slab(G(), "rod", F.cap.length);
    // The crankpin where it comes out in front of the rod: drawn again over the big end, its outline without the seam.
    let g = G();
    const pinFill = make("polygon", { fill: "var(--x-steel-side)", stroke: "none" }, g), pinFace = poly(g, "var(--x-steel)");
    const pinLine = make("polyline", Object.assign({ fill: "none" }, edge), g);
    S.web2 = slab(G(), "steel", 0, true);
    slab(G(), "steel", 0, true)(146, 186, F.journal);
    g = G();
    const rline = make("line", { stroke: "var(--brass)", "stroke-width": 3, "stroke-linecap": "round" }, g);
    const r0 = make("circle", { r: 3, fill: "var(--brass)" }, g), r1 = make("circle", { r: 3, fill: "var(--brass)" }, g);
    // The piston, drawn once where the still picture has it and moved as a whole: it never tilts or turns.
    const piston = G(), still = pose(0, 1).piston;
    const rim = (z, a0 = 0, a1 = 360, step = 15) => { const o = []; for (let a = a0; a <= a1; a += step) o.push(proj(still[0] + PR * Math.cos(deg(a)), still[1] + PR * Math.sin(deg(a)), still[2] + z)); return o; };
    poly(piston, "var(--x-al-side)").setAttribute("points", pts(hull(rim(0).concat(rim(PH)))));
    for (const z of [PH - 12, PH - 22, PH - 32]) make("polyline", { points: pts(rim(z, -30, 150, 6)), fill: "none", stroke: "var(--x-edge)", "stroke-width": 1.4 }, piston);
    poly(piston, "var(--x-al)").setAttribute("points", pts(rim(PH)));
    const hole = proj(still[0] + PR - 2, still[1], still[2] + HOLE);
    const ellipse = (fill, parent) => make("ellipse", { cx: hole[0], cy: hole[1], rx: 6.3, ry: 11, transform: `rotate(30 ${hole[0]} ${hole[1]})`, fill, stroke: "var(--x-edge)", "stroke-width": 0.6 }, parent);
    ellipse("var(--x-hole)", piston);
    const pinEnd = ellipse("var(--x-steel)", piston);       // the pin's end, seen in the hole while the pin is in
    S.pin = slab(g = G(), "steel", 0, true);
    const pinG = g;
    const dash = () => make("line", { stroke: "var(--muted)", "stroke-width": 1, "stroke-dasharray": "3 4", "pointer-events": "none" }, svg);
    const dashes = [dash(), dash(), dash(), dash()];
    g = G();
    const c0 = proj(-30, 0, 0), c1 = proj(230, 0, 0);
    make("line", { x1: c0[0], y1: c0[1], x2: c1[0], y2: c1[1], stroke: "var(--muted)", "stroke-width": 1.2, "stroke-dasharray": "10 4 2 4" }, g);

    function draw(theta, u, close) {
      const s = solids(theta, u), p = s.pose;
      for (const k of ["mainCap", "mainShell", "web1", "crankpin", "shellU", "shellL", "rod", "cap", "web2"]) S[k](s[k].x[0], s[k].x[1], s[k].face);
      const e = proj(ROD[1], p.eye[0], p.eye[1]);
      set(eye, { cx: e[0], cy: e[1], transform: `rotate(30 ${e[0]} ${e[1]})` });
      // the crankpin in front of the rod
      const back = s.crankpin.face.map(([y, z]) => Object.assign(proj(ROD[1], y, z), { back: true }));
      const front = s.crankpin.face.map(([y, z]) => proj(128, y, z)), h = hull(back.concat(front));
      pinFill.setAttribute("points", pts(h));
      pinFace.setAttribute("points", pts(front));
      const k = h.findIndex((q, i) => q.back && !h[(i + 1) % h.length].back), line = [h[k]];
      for (let i = 1; i < h.length; i++) { const q = h[(k + i) % h.length]; line.push(q); if (q.back) break; }
      pinLine.setAttribute("points", pts(line));
      const a = proj(146, 0, 0), b = proj(146, p.C[0], p.C[1]);
      set(rline, { x1: a[0], y1: a[1], x2: b[0], y2: b[1] }); set(r0, { cx: a[0], cy: a[1] }); set(r1, { cx: b[0], cy: b[1] });
      const o = proj(...p.piston), o0 = proj(...still);
      piston.setAttribute("transform", `translate(${f1(o[0] - o0[0])} ${f1(o[1] - o0[1])})`);
      // the pin: only what is outside the piston's wall shows
      const out = p.pinX[1] > WALL + 0.05;
      pinEnd.style.display = p.pinX[0] < WALL && !out ? "" : "none";
      pinG.style.display = out ? "" : "none";
      if (out) S.pin(Math.max(WALL, p.pinX[0]), p.pinX[1], s.pin.face);
      // assembly lines, each from where its part came from to where it is now, fading in as the gap opens
      const lines = [
        [[WALL, 0, p.pin[1]], [p.pinX[0], 0, p.pin[1]]],
        [[PX, p.eye[0], p.eye[1] + 18], [PX, p.eye[0], p.piston[2] - 2]],
        [[PX, 0, c - 20], [PX, 0, p.shellL[1] - 2]],
        [[20, 0, -22], [20, 0, p.mainShell - 2]],
      ];
      const ap = p.apart, gaps = [p.pinX[0] - WALL, OUT.piston * ap.piston - 52, OUT.shellL * ap.shellL - 18, -p.mainShell - 20];
      lines.forEach(([A, B], i) => {
        const len = gaps[i];
        const q = proj(...A), r = proj(...B);
        set(dashes[i], { x1: q[0], y1: q[1], x2: r[0], y2: r[1] });
        dashes[i].style.opacity = len > 0.5 ? Math.min(1, len / 24).toFixed(2) : "0";
      });
      svg.setAttribute("viewBox", box(close).map(v => +v.toFixed(2)).join(" "));
    }
    return { svg, draw };
  }

  // ---- On the page: replace the still picture by the same drawing, moving, with a pause and play button.
  function mount(cover) {
    const still = cover.querySelector("svg");
    if (!still || cover.dataset.moving) return null;
    cover.dataset.moving = "1";
    const d = drawing();
    const btn = document.createElement("button");
    btn.type = "button"; btn.className = "cover-play";
    cover.appendChild(btn);
    const reduced = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    let wanted = !reduced, inView = true, ms = BEGIN, last = null, raf = 0, shown = false;
    const icon = play => play ? '<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M5 3.5v9l7.5-4.5z" fill="currentColor"/></svg>'
      : '<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><rect x="4" y="3.5" width="2.6" height="9" rx=".6" fill="currentColor"/><rect x="9.4" y="3.5" width="2.6" height="9" rx=".6" fill="currentColor"/></svg>';
    const label = () => { const t = wanted ? "Pause the moving picture" : "Play the moving picture"; btn.setAttribute("aria-label", t); btn.title = t; btn.innerHTML = icon(!wanted); };
    const frame = now => {
      raf = 0;
      if (last != null) ms += Math.min(64, now - last);
      last = now;
      const s = at(ms);
      d.draw(s.theta, s.u, s.close);
      if (!shown) { cover.replaceChild(d.svg, still); shown = true; }
      tick();
    };
    const tick = () => {
      const go = wanted && inView && document.visibilityState !== "hidden";
      if (go && !raf) raf = requestAnimationFrame(frame);
      if (!go) { if (raf) cancelAnimationFrame(raf); raf = 0; last = null; }
    };
    btn.addEventListener("click", () => { wanted = !wanted; label(); tick(); });
    document.addEventListener("visibilitychange", tick);
    if (window.IntersectionObserver) new IntersectionObserver(es => { inView = es[es.length - 1].isIntersecting; tick(); }).observe(cover);
    label(); tick();
    const ctl = { button: btn, get running() { return !!raf; }, drawAt(t) { const s = at(t); d.draw(s.theta, s.u, s.close); } };
    window.CoverMotion.mounted.push(ctl);
    return ctl;
  }

  window.CoverMotion = { at, pose, solids, apart, T, BEGIN, PHASES, OUT, WALL, box, STILL, NEAR, mounted: [],
    drawing(theta, u, close) { const d = drawing(); d.draw(theta, u, close == null ? 0 : close); return d.svg; } };
  const start = () => document.querySelectorAll(".cover").forEach(mount);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
