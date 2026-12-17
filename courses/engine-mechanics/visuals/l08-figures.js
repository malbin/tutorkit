/* Figures for L08 (how the cam opens the valve: lift, timing angles and lash). Uses FigureKit (figure-kit.js).
   cam-lift: an overhead camshaft acting directly on one valve, turned by a slider (0 to 360 camshaft degrees, with play), beside a
     chart of the valve's lift against camshaft and crankshaft degrees.
   rocker-lever: a pushrod engine's rocker arm turning on its shaft, driven by a slider of lifter rise (0 to 8 mm).
   spring-speed: a static sketch of the parts near the top of the lobe, and two bars (force the spring gives, force needed) at two
     engine speeds.
   timing-circle: the DOE handbook's example valve timing on a circle of crankshaft positions, and the same with the intake opening
     10 degrees earlier.
   two-lobes: one cylinder's intake and exhaust lobes on a camshaft seen end-on, for three valve timings, turned by a slider; and the
     intake lobes of a six-cylinder engine, 60 camshaft degrees apart in its firing order (static).
   lash-lift: the lift a lobe would pass on, and the valve's lift, without and with a gap.
   hydraulic-lifter: a hydraulic lifter cut in half, filling on the round part of the cam and lifting on the lobe.
   valves-closed: six cylinders' valve open periods (DOE timing, firing order 1-5-3-6-2-4) against crankshaft degrees from cylinder 1's TDC on compression; a "now" line marks the crank's position.
   Live captions (aria-live) change only when the state they describe changes, never on every frame. Every number a figure shows
   comes from the arithmetic written in this file; tools/test_fig_l08.py recomputes it in Python.
   Parts are told apart by shape, outline and hatching, never by colour: the page draws figures inverted in the dark theme.
   Every valve drawn here uses FIG-L07's valve-and-seat geometry (valveGeom, headGeom), copied below without change; the test
   checks that the copy gives the same shapes as the original for the same inputs. */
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
    if (document.getElementById("l08-figures-css")) return;
    const s = document.createElement("style");
    s.id = "l08-figures-css";
    s.textContent = `
.fig.fig-l8 { display: block; }
.l8-panels { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 18px; align-items: start; }
.l8-panel { min-width: 0; }
.l8-panel svg { width: 100%; height: auto; display: block; max-height: none; max-width: 440px; }
.l8-panel h4 { margin: 0 0 4px; font-family: var(--display); font-size: 17px; font-weight: 600; }
.l8-btns { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 0; align-items: center; }
.l8-btns button[aria-pressed="true"] { background: var(--ink); color: var(--panel); border-color: var(--ink); }
.l8-btns .l8-lab { font-size: 14px; color: var(--muted); margin-right: 2px; }
.l8-cap { margin: 8px 0 0; font-size: 14px; line-height: 1.4; min-height: 2.8em; border-left: 3px solid var(--brass); padding-left: 10px; }
.l8-note { margin: 6px 0 0; font-size: 13px; line-height: 1.45; color: var(--muted); }
.l8-read { font-family: var(--mono); font-size: 14px; line-height: 1.6; margin: 8px 0 0; display: flex; flex-wrap: wrap; gap: 0 18px; }
.l8-slide { display: grid; gap: 4px; margin-top: 10px; font-family: var(--mono); font-size: 13px; color: var(--muted); }
.l8-slide input { width: 100%; margin: 0; box-sizing: border-box; accent-color: var(--brass); min-height: 28px; }
.l8-sticky { position: sticky; top: 0; z-index: 3; background: var(--panel); padding: 0 0 6px; border-bottom: 1px solid var(--line); }
.l8-keybox { margin-top: 10px; }
.l8-keybox summary { cursor: pointer; font-size: 14px; min-height: 24px; }
.l8-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; margin: 8px 0 0; padding: 0; list-style: none; font-size: 13px; }
.l8-legend li { display: flex; align-items: center; gap: 6px; }
.l8-legend svg { flex: none; width: 48px; height: 26px; }
.l8-table { border-collapse: collapse; font-size: 13px; margin: 8px 0 0; width: 100%; }
.l8-table th, .l8-table td { text-align: left; padding: 3px 6px; border-bottom: 1px solid var(--line); vertical-align: top; }
.l8-table th { font-weight: 600; }
`;
    (document.head || document.documentElement).appendChild(s);
  })();

  const CHW = 7.56;       // the width of one character of the drawn words (monospace, 12.6 units), for placing leaders
  const FS = 12.6;        // every drawn word is at least this many drawing units: about 11 px on a 375 px phone, where the drawings are 294 px wide
  const T = (parent, x, y, s, size, extra) => {
    const t = el("text", Object.assign({ x, y, "font-size": Math.max(size || FS, FS) }, MONO, extra || {}), parent);
    t.textContent = s; return t;
  };
  const pts = a => a.map(p => p.join(",")).join(" ");
  const mirror = a => a.map(([x, y]) => [-x, y]);
  const fmt = (v, d) => { const s = (+v).toFixed(d == null ? 0 : d); return /^-0(\.0+)?$/.test(s) ? s.slice(1) : s; };
  const r2 = v => Math.round(v * 100) / 100;
  const xy = (x, y) => `${r2(x)},${r2(y)}`;
  // a live caption is rewritten only when its words change, so a screen reader hears each state once
  const put = (box, text) => { if (box.textContent !== text) box.textContent = text; };

  // Hatching and other fills, drawn as lines and dots (never shades): one set per drawing, ids unique on the page.
  const BOXIDS = new WeakMap();
  function patternId(svg) {
    const box = svg.parentNode;
    if (!box) return "l8p" + (++UID);
    if (!BOXIDS.has(box)) BOXIDS.set(box, "l8p" + (++UID));
    return BOXIDS.get(box);
  }
  function patterns(svg) {
    const id = patternId(svg), defs = el("defs", {}, svg);
    const line = (p, x1, y1, x2, y2, w) => el("line", { x1, y1, x2, y2, stroke: "var(--ink)", "stroke-width": w || 1 }, p);
    const mk = (name, w, hgt, rot, draw) => { const p = el("pattern", { id: `${id}-${name}`, width: w, height: hgt, patternUnits: "userSpaceOnUse", patternTransform: `rotate(${rot})` }, defs); draw(p); };
    mk("metal", 6, 6, 45, p => line(p, 0, 0, 6, 0, 1));              // cut metal (head, block, shafts): lines at 45 degrees
    mk("guide", 5, 5, -45, p => line(p, 0, 0, 5, 0, 1));             // the valve guide, cut: lines the other way, closer
    mk("dots", 6, 6, 0, p => el("circle", { cx: 3, cy: 3, r: 0.9, fill: "var(--ink)" }, p));
    mk("hlines", 5, 5, 0, p => line(p, 0, 2.5, 5, 2.5, 0.9));
    mk("vlines", 6, 6, 0, p => line(p, 3, 0, 3, 6, 0.9));
    mk("oil", 5, 5, 0, p => el("circle", { cx: 2.5, cy: 2.5, r: 0.8, fill: "var(--ink)" }, p));                 // oil: small dots
    mk("trapped", 3.2, 3.2, 0, p => el("circle", { cx: 1.6, cy: 1.6, r: 1.05, fill: "var(--ink)" }, p));       // trapped oil: dots, closer and larger
    mk("cross", 6, 6, 45, p => { line(p, 0, 0, 6, 0, 1); line(p, 0, 0, 0, 6, 1); });                             // a cross-hatch
    const u = n => `url(#${id}-${n})`;
    return { metal: u("metal"), guide: u("guide"), dots: u("dots"), hlines: u("hlines"), vlines: u("vlines"), oil: u("oil"), trapped: u("trapped"), cross: u("cross") };
  }
  // A small drawn swatch for a legend, defined in the swatch's own svg so that it matches the drawing exactly.
  // kind: a pattern name; o.dash: a dashed outline; o.line: a line sample instead of a box (o.width, o.dash).
  function swatch(kind, o) {
    o = o || {};
    const svg = el("svg", { viewBox: "0 0 48 26", "aria-hidden": "true", focusable: "false" });
    if (o.line) { el("line", Object.assign({ x1: 3, y1: 13, x2: 45, y2: 13, stroke: "var(--ink)", "stroke-width": o.width || 1.5 }, o.dash ? { "stroke-dasharray": o.dash } : {}), svg); return svg; }
    const p = patterns(svg);
    el("rect", Object.assign({ x: 2, y: 2, width: 44, height: 22, fill: kind ? p[kind] : "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, o.dash ? { "stroke-dasharray": o.dash } : {}), svg);
    return svg;
  }
  function arrow(parent, x1, y1, x2, y2, o) {
    o = o || {};
    const w = o.width || 1.5, len = Math.hypot(x2 - x1, y2 - y1), g = el("g", {}, parent);
    if (len < 0.5) return g;
    const ux = (x2 - x1) / len, uy = (y2 - y1) / len, hl = Math.min(o.head || 7, len * 0.6), hw = hl * 0.45;
    const bx = x2 - ux * hl, by = y2 - uy * hl;
    el("line", Object.assign({ x1, y1, x2: bx + ux * 0.5, y2: by + uy * 0.5, stroke: "var(--ink)", "stroke-width": w }, o.dash ? { "stroke-dasharray": o.dash } : {}), g);
    el("polygon", { points: `${x2},${y2} ${bx - uy * hw},${by + ux * hw} ${bx + uy * hw},${by - ux * hw}`, fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1 }, g);
    if (o.back) {
      const cx = x1 + ux * hl, cy = y1 + uy * hl;
      el("polygon", { points: `${x1},${y1} ${cx - uy * hw},${cy + ux * hw} ${cx + uy * hw},${cy - ux * hw}`, fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1 }, g);
    }
    return g;
  }
  // A hollow (outline) arrow, for "moving" as against the solid arrow of a force.
  function hollowArrow(parent, x1, y1, x2, y2, wdt) {
    const len = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / len, uy = (y2 - y1) / len, nx = -uy, ny = ux, sw = wdt || 4, hl = 11, hw = 8;
    const bx = x2 - ux * hl, by = y2 - uy * hl;
    const P = [[x1 + nx * sw, y1 + ny * sw], [bx + nx * sw, by + ny * sw], [bx + nx * hw, by + ny * hw], [x2, y2], [bx - nx * hw, by - ny * hw], [bx - nx * sw, by - ny * sw], [x1 - nx * sw, y1 - ny * sw]];
    return el("polygon", { points: pts(P.map(p => p.map(r2))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, parent);
  }
  // A label with a dot on the part and a leader to the text, hidden from screen readers (the part itself is announced).
  // lines: one string or an array. anchor "start": text to the right of (tx, ty); "end": to the left; "middle": centred.
  function lab(svg, key, dot, tx, ty, lines, anchor) {
    const g = el("g", { "data-part": key, class: "fig-part l8-lab", "aria-hidden": "true" }, svg);
    const L = el("line", { stroke: "var(--ink)", "stroke-width": 0.9, "stroke-dasharray": "2 2", class: "l8-leader" }, g);
    const C = el("circle", { r: 2.4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1, class: "l8-dot" }, g);
    const t = T(g, tx, ty, "", 12);
    const set = (d, x, y, ls, an) => {
      an = an || anchor || "start";
      const arr = Array.isArray(ls) ? ls : [ls];
      t.setAttribute("text-anchor", an); t.setAttribute("x", r2(x)); t.setAttribute("y", r2(y));
      if (t.dataset.words !== arr.join("|")) {
        t.textContent = ""; t.dataset.words = arr.join("|");
        arr.forEach((s, i) => { const sp = el("tspan", { dy: i ? 14 : 0 }, t); sp.textContent = s; });
      }
      [...t.children].forEach(sp => sp.setAttribute("x", r2(x)));
      // the leader runs from the dot to the nearest point of the text's box (widened by 3), so it never crosses its own words
      const n = arr.length, wd = Math.max(...arr.map(w => w.length)) * CHW;
      const x0 = (an === "start" ? x : an === "end" ? x - wd : x - wd / 2) - 3, x1 = x0 + wd + 6, y0 = y - 12, y1 = y + (n - 1) * 14 + 4;
      let lx = Math.max(x0, Math.min(x1, d[0])), ly = Math.max(y0, Math.min(y1, d[1]));
      if (lx > x0 && lx < x1 && ly > y0 && ly < y1) { const c = [[x0 - d[0], 0], [x1 - d[0], 0], [0, y0 - d[1]], [0, y1 - d[1]]].sort((p, q) => Math.hypot(...p) - Math.hypot(...q))[0]; lx = d[0] + c[0]; ly = d[1] + c[1]; }
      t.dataset.box = [x0, y0, x1, y1].map(r2).join(",");
      L.setAttribute("x1", r2(d[0])); L.setAttribute("y1", r2(d[1])); L.setAttribute("x2", r2(lx)); L.setAttribute("y2", r2(ly));
      C.setAttribute("cx", r2(d[0])); C.setAttribute("cy", r2(d[1]));
    };
    set(dot, tx, ty, lines, anchor);
    g.move = set;
    return g;
  }

  // A control row of buttons that each set one value (aria-pressed shows which is on).
  const seg = (label, items) => `<div class="l8-btns" role="group" aria-label="${label}"><span class="l8-lab">${label}:</span>${items.map(([k, v, text]) => `<button type="button" data-${k}="${v}" aria-pressed="false">${text}</button>`).join("")}</div>`;
  const setPressed = (root, attr, value) => root.querySelectorAll(`[data-${attr}]`).forEach(b => b.setAttribute("aria-pressed", String(b.dataset[attr] === String(value))));
  // The list of the parts drawn, under a figure: one entry for each part in the figure's drawings as they are now, in the order given.
  function keyBox(host, table, order) {
    const old = host.querySelector(":scope > .l8-keybox");
    const open = !!(old && old.open);
    if (old) old.remove();
    const box = h("details", { class: "l8-keybox" });
    box.appendChild(h("summary", {}, "List of the parts drawn, with what each does"));
    host.appendChild(box);
    const drawn = new Set([...host.querySelectorAll("svg [data-part]")].map(n => n.dataset.part)), keys = order.filter(k => drawn.has(k) && table[k]);
    box.dataset.parts = keys.join(" ");
    partsKey(box, table, keys);
    box.open = open;
    return box;
  }

  /* --------------------------------------------------------------------------- the valve in its head (copied from FIG-L07) */
  // Local drawing units: the valve's axis is x = 0, y grows downward, the cylinder head's lower face (the fire deck) is y = 0 and
  // its top face y = -92. The cylinder is below (y > 0). A general example, not any engine's parts: the sizes are for the picture.
  // G, VG, SEAT_DECK, THROAT, valveGeom and headGeom are FIG-L07's (visuals/l07-figures.js), unchanged.
  const G = {
    HW: 60, TOP: -92, WALL: 48,
    GUIDE: { top: -106, bottom: -34, bore: 4.8, outer: 11 },
    PORT: -46,
    STEM: 4, STEMTOP: -172,
    SPRING: { bottom: -92, top: -147, turns: 7 },
  };
  const VG = { R: 34, MARGIN: 3, FACE: 9, BAND: 7, THROAT_Y: -14, NECK: 22 };
  const SEAT_DECK = VG.R + VG.MARGIN;
  const THROAT = SEAT_DECK + VG.THROAT_Y;
  function valveGeom(o) {
    o = Object.assign({ stem: G.STEM, stemTop: G.STEMTOP, lift: 0 }, o || {});
    const { R, MARGIN: M, FACE: F, BAND: W } = VG, s = o.stem, L = o.lift, r2 = v => Math.round(v * 100) / 100;
    const A = [R, -M], B = [R - F, -M - F], C = [s + 8, B[1] - 4], E = [s, B[1] - VG.NECK];
    const curve = [];
    for (let i = 1; i <= 10; i++) { const t = i / 10, u = 1 - t; curve.push([u * u * B[0] + 2 * t * u * C[0] + t * t * E[0], u * u * B[1] + 2 * t * u * C[1] + t * t * E[1]]); }
    const right = [[R, 0], A, B, ...curve];
    const mv = p => [r2(p[0]), r2(p[1] + L)];
    const head = [...right.slice().reverse(), ...mirror(right)].map(mv);
    const outline = [[s, o.stemTop], ...right.slice().reverse(), ...mirror(right), [-s, o.stemTop]].map(mv);
    const face = [A, B, [B[0] - W, B[1]], [A[0] - W, A[1]]].map(mv);
    return { head, outline, face, A: mv(A), B: mv(B), neck: r2(E[1] + L), stem: s, top: r2(o.stemTop + L), lift: L };
  }
  function headGeom(insert) {
    const D = SEAT_DECK, TY = VG.THROAT_Y, T = THROAT, I = 44, IY = -17;
    const floor = [[G.HW, -28], [52, -26], [45, -22], [31, IY]];
    const wall = [[-42, G.PORT], [-42, -25], [-31, IY]];
    const up = [[-G.HW, G.TOP], [G.HW, G.TOP], [G.HW, -66], [30, -58], [11, G.PORT], ...wall,
      ...(insert ? [[-I, IY], [-I, 0]] : [[-T, TY], [-D, 0]]), [-G.HW, 0]];
    const low = [...floor, ...(insert ? [[I, IY], [I, 0]] : [[T, TY], [D, 0]]), [G.HW, 0]];
    const port = [[-T, TY], ...wall.slice().reverse(), [11, G.PORT], [30, -58], [G.HW, -66], ...floor, [T, TY]];
    const ring = [[D, 0], [T, TY], [31, IY], [I, IY], [I, 0]];
    const band = [[D, 0], [T, TY], [T + 6, TY], [D + 6, 0]];
    return { up, low, port, ring, band, cone: [[D, 0], [T, TY]] };
  }
  const HEAD = headGeom(false);

  /* --------------------------------------------------------------------------- the lobe's shape and the lift it gives */
  // The lift rule of every lobe in this file (the spec's rule, the same on both sides of the top):
  //   L(theta) = Lmax (1 + cos(pi (theta - thetaC) / h)) / 2 for |theta - thetaC| < h, else 0 (angles in camshaft degrees).
  // h is half the open period in camshaft degrees. The shape is illustrative: no engine's lobe.
  const wrap180 = d => ((((d + 180) % 360) + 360) % 360) - 180;
  function lift(theta, c, hh, Lmax) {
    const d = wrap180(theta - c);
    return Math.abs(d) < hh ? Lmax * (1 + Math.cos(Math.PI * d / hh)) / 2 : 0;
  }
  function liftSlope(theta, c, hh, Lmax) {            // dL/dtheta, per radian of camshaft turn
    const d = wrap180(theta - c);
    return Math.abs(d) < hh ? -Lmax / 2 * Math.sin(Math.PI * d / hh) * (Math.PI / hh) * (180 / Math.PI) : 0;
  }
  // The outline of a cam for a flat-faced lifter, in the cam's own frame (centre at 0,0; screen axes, y down), made so that the
  // lifter's face, at screen direction delta (degrees, 90 = straight down) from the centre, is at distance r0 + L(theta) when the
  // cam has been turned to theta (clockwise on screen, as SVG's rotate turns it). The face's distance in cam direction psi is
  // h(psi) = r0 + L(delta - psi); the outline is the envelope of those faces: h u + h' u', sampled every half degree.
  function camOutline(o) {
    const out = [];
    for (let i = 0; i < 720; i++) {
      const psi = i / 2, a = rad(psi), th = o.delta - psi;
      const hh = o.r0 + lift(th, o.c, o.h, o.Lmax), hp = -liftSlope(th, o.c, o.h, o.Lmax);
      out.push([r2(hh * Math.cos(a) - hp * Math.sin(a)), r2(hh * Math.sin(a) + hp * Math.cos(a))]);
    }
    return out;
  }
  // the screen direction (degrees) the top of the lobe points at, with the cam turned to theta
  const noseDir = (o, theta) => o.delta - o.c + theta;
  const dirXY = (deg, r) => [r * Math.cos(rad(deg)), r * Math.sin(rad(deg))];

  /* --------------------------------------------------------------------------------------------- parts and what they do */
  const VP = {
    camshaft: ["Camshaft", "The shaft that carries the cam lobes. In a four-stroke engine it turns once for every two turns of the crankshaft."],
    camLobe: ["Cam lobe", "The raised part of the cam. As it comes round it pushes the lifter away from the camshaft's centre; its shape sets how the valve moves."],
    baseCircle: ["Round part of the cam", "The part of the cam with no rise. While it is under the lifter, nothing moves and the valve stays shut."],
    lifter: ["Lifter", "The part that rides on the cam lobe and passes its movement on (also called the cam follower)."],
    lifters: ["Lifters", "One lifter rides on each lobe. Seen along the camshaft, the two lifters line up one behind the other: the solid outline is the intake valve's lifter, the narrower dashed one the exhaust valve's."],
    pushrod: ["Pushrod", "A rod that carries the push from the lifter up to the rocker arm."],
    rockerArm: ["Rocker arm", "A lever that turns on its shaft: the pushrod pushes one end up, and the other end pushes the valve stem down."],
    rockerShaft: ["Rocker shaft", "The shaft the rocker arm turns on, between its two ends. Drawn in section, end-on."],
    valve: ["Valve", "Its head sits on the seat at the bottom, in the combustion chamber. It opens by moving down, into the cylinder."],
    valveSeat: ["Valve seat", "The ring in the cylinder head that the valve's face closes against. The valve head is wider than the opening above it."],
    valveSpring: ["Valve spring", "A coil spring round the stem, between the head and the retainer. It holds the valve shut, is squeezed shorter as the valve opens, and pushes it back up to its seat."],
    retainer: ["Valve spring retainer", "The cup at the top of the spring, locked to the stem by the keepers; it moves with the valve."],
    valveGuide: ["Valve guide", "The bore in the head that the stem slides in."],
    head: ["Cylinder head", "The casting on top of the cylinder. It carries the valve seats and guides and has the ports in it."],
    chamber: ["Combustion chamber", "The space above the piston and below the cylinder head and the closed valves."],
    block: ["Block", "The cylinder block, cut. The lifter slides up and down in a bore in it."],
    pushrodSide: ["Pushrod side", "The length of the rocker arm from the rocker shaft's centre to where the pushrod pushes: 30 mm in the lesson's made-up example."],
    valveSide: ["Valve side", "The length from the rocker shaft's centre to where the arm pushes the valve stem: 45 mm in the lesson's made-up example."],
    moving: ["Still moving away from the cam", "Near the top of the lobe the lifter, pushrod and rocker arm are still moving away from the cam, and the valve still opening."],
    springPush: ["Spring pushes them back", "The spring's force, up on the valve; through the rocker arm it pushes the pushrod and lifter down onto the lobe."],
    // charts
    valveLift: ["Valve lift", "How far the valve has moved off its seat at each moment."],
    maxLift: ["Maximum valve lift", "The most the valve opens, at the top of the lobe."],
    openPt: ["Opening point", "Where the valve just begins to open."],
    closePt: ["Closing point", "Where the valve just finishes closing."],
    duration: ["Duration", "How long the valve stays open, from its opening point to its closing point, in crankshaft degrees."],
    tdc: ["TDC", "Top dead centre: the piston at the top of its stroke."],
    bdc: ["BDC", "Bottom dead centre: the piston at the bottom of its stroke."],
    overlap: ["Valve overlap", "The crankshaft degrees around TDC, between the exhaust and intake strokes, when both valves are open: from the intake's opening point to the exhaust's closing point. Cross-hatched."],
    intakeArc: ["Intake open", "The crankshaft positions over which the intake valve is open: a solid line, from its opening point to its closing point."],
    exhaustArc: ["Exhaust open", "The crankshaft positions over which the exhaust valve is open: a dashed line, from its opening point to its closing point."],
    turning: ["Direction of turning", "The crankshaft turns clockwise as drawn."],
    turningCam: ["Direction of turning", "The camshaft turns clockwise as drawn."],
    lobeIn: ["Cam lobe, intake", "The lobe that opens the intake valve, drawn with a solid outline. The solid line runs from the camshaft's centre through its top."],
    lobeEx: ["Cam lobe, exhaust", "The lobe that opens the exhaust valve, drawn with a dashed outline. The dashed line runs from the camshaft's centre through its top."],
    angle: ["Angle between the lobe tops", "The angle between the two lines through the tops of the lobes, in camshaft degrees."],
    lobeLine: ["Intake lobe of one cylinder", "A line from the camshaft's centre to the top of one cylinder's intake lobe, with the cylinder's number."],
    passedOn: ["Lifter rise, passed on", "The movement the lobe would give the valve with no gap: the lifter's rise passed on through the valve train. A thin dashed line."],
    lashGap: ["Valve lash (gap)", "The gap the lifter must take up before the valve moves, drawn as it is measured at the valve: the space between the two humps at their tops. Drawn far larger than real."],
    liftStart: ["Lifter starts to rise", "Where the lobe starts lifting the lifter. With a gap, the valve has not moved yet."],
    liftEnd: ["Lifter back down", "Where the lifter is back on the round part of the cam."],
    // hydraulic lifter
    body: ["Lifter body", "The outer part of a hydraulic lifter: a hollow cylinder that rides on the cam lobe."],
    plunger: ["Plunger", "A close-fitting piece that slides inside the lifter body. The pushrod rests in a seat that closes its top. Cut in half, like the body."],
    check: ["Check valve", "A small valve at the bottom of the plunger, drawn as a ball over a hole (the army manual's text calls it a check ball). It lets oil into the space under the plunger and does not let it back out."],
    oil: ["Oil from the engine", "Oil under pressure from the engine's lubrication system, through a passage in the block and a hole in the side of the lifter body."],
    space: ["Space under the plunger", "The space inside the body, below the plunger. Oil fills it through the check valve."],
    trapped: ["Trapped oil", "The oil in the space under the plunger, held there by the closed check valve. It makes the lifter one solid piece while the lobe lifts it."],
    // six cylinders
    now: ["Now", "Where the crankshaft is now. At 0°, cylinder 1 is at TDC on its compression stroke; with the crank turned 20° too far, the line is at +20°."],
    firing: ["Firing order", "The order in which the cylinders fire: 1-5-3-6-2-4, as in the army manual's example six."],
    inBar: ["Intake open", "A period over which a cylinder's intake valve is open: solid outline, horizontal lines."],
    exBar: ["Exhaust open", "A period over which a cylinder's exhaust valve is open: dashed outline, dots."],
  };

  const solidLine = { fill: "none", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" };
  const box = (attrs) => Object.assign({ fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, attrs || {});
  const hatched = (g, shape, attrs, pat) => { el(shape, Object.assign({ fill: "var(--panel)", stroke: "none" }, attrs), g); return el(shape, Object.assign({ fill: pat, stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }, attrs), g); };

  // The valve, its seat, guide, spring, retainer and keepers in the head, with the valve moved down by lift (local units).
  // Returns the groups that move, so that a figure can redraw them.
  function valveInHead(svg, g, pat, o) {
    o = o || {};
    if (o.chamber !== false) {
      const cb = part(VP, "chamber", g);
      el("rect", { x: -G.WALL, y: 0, width: 2 * G.WALL, height: o.chamberDepth || 40, fill: "transparent" }, cb);
      [-G.WALL, G.WALL].forEach(x => el("line", { x1: x, y1: 0, x2: x, y2: o.chamberDepth || 40, stroke: "var(--ink)", "stroke-width": 1.2 }, cb));
    }
    const hd = part(VP, "head", g);
    [HEAD.up, HEAD.low].forEach(poly => hatched(hd, "polygon", { points: pts(poly), "data-vg": "metal" }, pat.metal));
    const st = part(VP, "valveSeat", g);
    [1, -1].forEach(s => el("polygon", { points: pts(HEAD.band.map(([x, y]) => [s * x, y])), "data-vg": "seat", fill: "transparent", stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "2 1.5" }, st));
    const gd = part(VP, "valveGuide", g);
    [1, -1].forEach(s => hatched(gd, "rect", { x: Math.min(s * G.GUIDE.bore, s * G.GUIDE.outer), y: G.GUIDE.top, width: G.GUIDE.outer - G.GUIDE.bore, height: G.GUIDE.bottom - G.GUIDE.top }, pat.guide));
    el("line", { x1: -26, y1: G.TOP, x2: 26, y2: G.TOP, stroke: "var(--ink)", "stroke-width": 1.4 }, g);    // the spring's seat on the head's top face
    const valve = part(VP, "valve", g), spring = part(VP, "valveSpring", g), ret = part(VP, "retainer", g);
    return { valve, spring, ret };
  }
  function drawValve(m, L, turns) {   // the valve itself, from the one geometry, lift L (down); turns: the spring's coils (7 as in FIG-L07)
    m.valve.textContent = "";
    const V = valveGeom({ lift: L }), s = G.STEM;
    el("rect", { x: -s, y: V.top, width: 2 * s, height: V.neck + 2 - V.top, fill: "var(--panel)", stroke: "none" }, m.valve);
    [-s, s].forEach(x => el("line", { x1: x, y1: V.top, x2: x, y2: V.neck + 2, stroke: "var(--ink)", "stroke-width": 1.5 }, m.valve));
    el("line", { x1: -s, y1: V.top, x2: s, y2: V.top, stroke: "var(--ink)", "stroke-width": 1.5 }, m.valve);
    el("polygon", { points: pts(V.head), "data-vg": "head", fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, m.valve);
    [1, -1].forEach(sg => el("polygon", { points: pts(V.face.map(([x, y]) => [sg * x, y])), "data-vg": "face", fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1 }, m.valve));
    m.valve.setAttribute("data-lift", String(r2(L)));
    // the spring, squeezed between the head (y = -92) and the retainer (its lower face at -147 + L)
    m.spring.textContent = "";
    const S = G.SPRING, n = turns || S.turns, top = S.top + L, pitch = (S.bottom - top) / n, wire = [];
    for (let i = 0; i < n; i++) { const y = S.bottom - 4 * (S.bottom - top) / 55 - i * pitch; wire.push([17, y], [-17, y - pitch / 2]); }
    el("polyline", { points: pts(wire.map(p => p.map(r2))), fill: "none", stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }, m.spring);
    wire.forEach(([x, y]) => el("circle", { cx: x, cy: r2(y), r: 2.7, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, m.spring));
    m.spring.setAttribute("data-length", String(r2(S.bottom - top))); m.spring.setAttribute("data-pitch", String(r2(pitch)));
    m.ret.textContent = "";
    const both = (ptsList, attrs) => [1, -1].forEach(sg => el("polygon", Object.assign({ points: pts(ptsList.map(([x, y]) => [sg * x, r2(y + L)])) }, attrs), m.ret));
    both([[10.4, -166], [17, -166], [18, -155], [27, -153], [27, -147], [9.2, -147], [9.2, -152]], box({ "stroke-width": 1.4 }));
    both([[4, -166], [10.4, -166], [9.2, -152], [4, -152]], { fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1 });   // the keepers
  }

  /* ------------------------------------------------------------------------- F1 One turn of the cam, one lift of the valve */
  // The lobe: open period 125.5 camshaft degrees (h = 62.75), the DOE example's 251 crankshaft degrees; top under the lifter at
  // 180; the lifter straight below the camshaft (delta = 90); round part radius 40 and greatest lift 10 (local units).
  const C1 = { r0: 40, Lmax: 10, c: 180, h: 62.75, delta: 90 };
  const F1 = { W: 330, X: 165, Y0: 336, S: 1.2, CAMY: -222, LX: 88, RX: 242, LIFT_W: 34, LIFT_IN: 29, LIFT_TOP: -182, SKIRT: -140 };
  // the chart: camshaft 0..360 across, lift up
  const CH1 = { W: 330, X0: 96, X1: 306, BASE: 150, TOP: 60 };
  const ch1x = th => CH1.X0 + th * (CH1.X1 - CH1.X0) / 360;
  const ch1y = L => CH1.BASE - L * (CH1.BASE - CH1.TOP) / C1.Lmax;
  function f1State(th) {
    const d = th - C1.c;
    if (Math.abs(d) >= C1.h) return "closed";
    return d < 0 ? "opening" : d === 0 ? "top" : "closing";
  }
  const F1WORDS = {
    closed: "The round part of the cam is under the lifter: the valve is closed and nothing moves.",
    opening: "The lobe is pushing the lifter down: the valve is opening, moving down away from its seat.",
    top: "The top of the lobe is under the lifter: the valve is at its maximum lift.",
    closing: "The lobe is turning away: the spring pushes the valve back up toward its seat.",
  };
  function camLift(host) {
    host.classList.add("fig", "fig-l8");
    const id = "l8cl-" + (++UID);
    host.innerHTML = `<div class="l8-sticky"><div class="l8-slide"><label for="${id}">Turn the camshaft (0° to 360°)</label>
        <input id="${id}" type="range" min="0" max="360" step="1" value="0" data-r="slider"></div>
      <div class="l8-btns"><button type="button" data-act="play" aria-pressed="false">Play</button></div>
      <p class="l8-read"><span data-r="cam">Camshaft: 0°</span><span data-r="crank">Crankshaft: 0°</span></p></div>
      <p class="l8-cap" aria-live="polite" data-r="cap"></p>
      <div class="l8-panels">
        <div class="l8-panel"><h4>The cam, lifter and valve</h4><div class="fig-engine" data-r="mech"></div></div>
        <div class="l8-panel"><h4>Valve lift at each angle</h4><div class="fig-engine" data-r="chart"></div></div></div>
      <p class="l8-note">The camshaft turns clockwise as drawn (the direction is not a fact about engines). The lifter moves only straight up and down. Drawn without the lash gap. Play turns it slowly, not at engine speed. Both angles start where the slider starts, an arbitrary point, not at TDC. A general example: the lobe's shape is illustrative, not any engine's.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    const { X, Y0, S } = F1, P = (x, y) => [X + x * S, Y0 + y * S];
    // ---- the mechanism
    const svg = el("svg", { viewBox: `0 0 ${F1.W} 392`, role: "group", "aria-label": "An overhead camshaft over one valve, seen from the side: the camshaft at the top, a cup-shaped lifter under the cam resting on the top of the valve stem, the valve spring between the cylinder head and the retainer, the valve stem going down through the head, and the valve head at the bottom against its seat, over the combustion chamber. As the lobe turns down onto the lifter, the lifter and the valve move down and the valve opens into the combustion chamber." }, R("mech"));
    const pat = patterns(svg);
    const g = el("g", { transform: `translate(${X} ${Y0}) scale(${S})` }, svg);
    const m = valveInHead(svg, g, pat, {});
    // the lifter's bore: two walls of the head standing up round the lifter
    const tower = part(VP, "head", g);
    [[-46, -150, 11, 58], [35, -150, 11, 58]].forEach(([x, y, w, hh]) => hatched(tower, "rect", { x, y, width: w, height: hh }, pat.metal));
    const lifterG = part(VP, "lifter", g);
    const camG = el("g", {}, g);
    const cam = part(VP, "camLobe", camG);
    const outline = camOutline(C1);
    const camPath = el("polygon", { points: pts(outline), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round", "data-cam": "1" }, cam);
    const shaft = part(VP, "camshaft", camG);
    hatched(shaft, "circle", { cx: 0, cy: 0, r: 10 }, pat.metal);
    el("circle", { cx: 0, cy: 0, r: 2.2, fill: "var(--ink)" }, shaft);
    // the turning arrow, inside the round part, round the shaft (it stays still while the cam turns)
    const ar = el("g", { "aria-hidden": "true", "data-r": "turn" }, g);
    const arcR = 22, a0 = -170, a1 = -100;
    el("path", { d: `M${r2(arcR * Math.cos(rad(a0)))},${r2(F1.CAMY + arcR * Math.sin(rad(a0)))} A${arcR},${arcR} 0 0 1 ${r2(arcR * Math.cos(rad(a1)))},${r2(F1.CAMY + arcR * Math.sin(rad(a1)))}`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.5 }, ar);
    { const ex = arcR * Math.cos(rad(a1)), ey = F1.CAMY + arcR * Math.sin(rad(a1)), tx = -Math.sin(rad(a1)), ty = Math.cos(rad(a1));
      el("polygon", { points: pts([[ex + tx * 5, ey + ty * 5], [ex - ty * 3, ey + tx * 3], [ex + ty * 3, ey - tx * 3]].map(p => p.map(r2))), fill: "var(--ink)" }, ar); }
    // labels: fixed text slots, dots that follow the moving parts
    const LB = {
      camshaft: lab(svg, "camshaft", [0, 0], 0, 0, "Camshaft", "end"),
      camLobe: lab(svg, "camLobe", [0, 0], 0, 0, "Cam lobe", "start"),
      baseCircle: lab(svg, "baseCircle", [0, 0], 0, 0, ["round part", "of the cam"], "end"),
      lifter: lab(svg, "lifter", [0, 0], F1.LX, 162, "Lifter", "end"),
      valveSpring: lab(svg, "valveSpring", [0, 0], F1.RX, 190, ["Valve", "spring"], "start"),
      head: lab(svg, "head", P(50, -78), F1.RX, 246, ["Cylinder", "head"], "start"),
      valveSeat: lab(svg, "valveSeat", P(-35.5, -3.5), F1.LX, 318, ["Valve", "seat"], "end"),
      valve: lab(svg, "valve", [0, 0], X, 380, "Valve", "middle"),
    };
    const CY = Y0 + F1.CAMY * S;
    function placeMech(th, L) {
      camG.setAttribute("transform", `translate(0 ${F1.CAMY}) rotate(${th})`);
      camG.setAttribute("data-angle", String(th));
      const nd = noseDir(C1, th);
      const nose = dirXY(nd, C1.r0 + C1.Lmax), noseIn = dirXY(nd, C1.r0 + C1.Lmax - 8), rIn = dirXY(nd + 180, C1.r0 - 7);
      cam.setAttribute("data-nose", xy(nose[0], F1.CAMY + nose[1]));
      cam.setAttribute("data-centre", xy(0, F1.CAMY));
      // lifter: a cup, its inner bottom on the stem's top end (-172 + L), its top face at -182 + L
      lifterG.textContent = "";
      const t = F1.LIFT_TOP + L, sk = F1.SKIRT + L, w = F1.LIFT_W, wi = F1.LIFT_IN, ib = G.STEMTOP + L;
      el("path", { d: `M${-w},${r2(sk)} L${-w},${r2(t)} L${w},${r2(t)} L${w},${r2(sk)} L${wi},${r2(sk)} L${wi},${r2(ib)} L${-wi},${r2(ib)} L${-wi},${r2(sk)} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, lifterG);
      lifterG.setAttribute("data-top", String(r2(t))); lifterG.setAttribute("data-inner", String(r2(ib))); lifterG.setAttribute("data-x", "0");
      drawValve(m, L);
      // which side each cam label goes: the lobe's label on the side the lobe leans to, the others opposite
      const sx = Math.sin(rad(th)), side = sx > 1e-9 || (Math.abs(sx) <= 1e-9 && Math.cos(rad(th)) > 0) ? 1 : -1;
      const colX = s => s > 0 ? F1.RX : F1.LX, anc = s => s > 0 ? "start" : "end";
      const N = [X + noseIn[0] * S, CY + noseIn[1] * S], Rd = [X + rIn[0] * S, CY + rIn[1] * S], Cs = [X - side * 10 * S, CY];
      LB.camLobe.move(N, colX(side), CY - 26, "Cam lobe", anc(side));
      if (Rd[1] < CY) { LB.baseCircle.move(Rd, colX(-side), CY - 40, ["round part", "of the cam"], anc(-side)); LB.camshaft.move(Cs, colX(-side), CY + 26, "Camshaft", anc(-side)); }
      else { LB.camshaft.move(Cs, colX(-side), CY - 26, "Camshaft", anc(-side)); LB.baseCircle.move(Rd, colX(-side), CY + 22, ["round part", "of the cam"], anc(-side)); }
      LB.lifter.move(P(-F1.LIFT_W, -150 + L), F1.LX, 162, "Lifter", "end");
      LB.valveSpring.move(P(19, (G.SPRING.bottom + G.SPRING.top + L) / 2), F1.RX, 190, ["Valve", "spring"], "start");
      LB.valve.move(P(0, L + 1), X, 380, "Valve", "middle");
    }
    // ---- the chart
    const csvg = el("svg", { viewBox: `0 0 ${CH1.W} 222`, role: "group", "aria-label": "A chart of valve lift against the camshaft's angle, 0 to 360 degrees, with the crankshaft's angle, 0 to 720 degrees, under it, both counted from an arbitrary start, not from TDC. The lift is zero for most of the turn and rises in one smooth hump, the same on both sides, highest in the middle of the turn." }, R("chart"));
    el("line", { x1: CH1.X0, y1: CH1.BASE, x2: CH1.X1, y2: CH1.BASE, stroke: "var(--ink)", "stroke-width": 1.2 }, csvg);
    const vl = part(VP, "valveLift", csvg);
    arrow(vl, CH1.X0, CH1.BASE, CH1.X0, CH1.TOP - 14, { width: 1.2, head: 6 });
    const curve = [];
    for (let th = 0; th <= 360; th += 1) curve.push([r2(ch1x(th)), r2(ch1y(lift(th, C1.c, C1.h, C1.Lmax)))]);
    el("polyline", { points: pts(curve), fill: "none", stroke: "var(--ink)", "stroke-width": 2.4, "stroke-linejoin": "round", "data-curve": "lift" }, vl);
    [0, 90, 180, 270, 360].forEach(th => {
      const x = ch1x(th);
      el("line", { x1: x, y1: CH1.BASE, x2: x, y2: CH1.BASE + 5, stroke: "var(--ink)", "stroke-width": 1 }, csvg);
      T(csvg, x, 198, `${th}°`, 12, { "text-anchor": "middle" });
      T(csvg, x, 216, `${2 * th}°`, 12, { "text-anchor": "middle" });
    });
    T(csvg, 8, 198, "camshaft", 12); T(csvg, 8, 216, "crankshaft", 12);
    const op = C1.c - C1.h, cl = C1.c + C1.h;
    const du = part(VP, "duration", csvg);
    [op, cl].forEach(th => el("line", { x1: ch1x(th), y1: CH1.BASE + 2, x2: ch1x(th), y2: CH1.BASE + 18, stroke: "var(--ink)", "stroke-width": 0.9, "stroke-dasharray": "2 2" }, du));
    arrow(du, ch1x(op), CH1.BASE + 13, ch1x(cl), CH1.BASE + 13, { width: 1.2, head: 6, back: true });
    T(du, ch1x(C1.c), CH1.BASE + 29, "Duration", 12, { "text-anchor": "middle" });
    lab(csvg, "valveLift", [CH1.X0, CH1.TOP + 6], 84, CH1.TOP + 10, ["Valve", "lift"], "end");
    lab(csvg, "maxLift", [ch1x(C1.c), CH1.TOP], ch1x(C1.c), 40, "maximum valve lift", "middle");
    lab(csvg, "openPt", [ch1x(op), CH1.BASE], ch1x(op) - 8, 106, ["Opening", "point"], "end");
    lab(csvg, "closePt", [ch1x(cl), CH1.BASE], ch1x(cl) + 8, 106, ["Closing", "point"], "start");
    const cur = el("g", { "aria-hidden": "true", "data-r": "cursor" }, csvg);
    const curLine = el("line", { stroke: "var(--ink)", "stroke-width": 1.2 }, cur);
    const curTri = el("polygon", { fill: "var(--ink)" }, cur);
    const curDot = el("circle", { r: 4.2, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, cur);
    attachLabels(svg, R("mech"), VP);
    attachLabels(csvg, R("chart"), VP);
    // ---- state
    const slider = R("slider"), cap = R("cap"), playB = host.querySelector('[data-act="play"]');
    let theta = 0, raf = 0, lastT = 0;
    function render(th) {
      theta = th;
      const L = lift(th, C1.c, C1.h, C1.Lmax);
      placeMech(th, L);
      const x = ch1x(th), y = ch1y(L);
      curLine.setAttribute("x1", r2(x)); curLine.setAttribute("x2", r2(x)); curLine.setAttribute("y1", CH1.BASE); curLine.setAttribute("y2", r2(y));
      curTri.setAttribute("points", pts([[x, CH1.BASE + 1], [x - 4, CH1.BASE + 8], [x + 4, CH1.BASE + 8]].map(p => p.map(r2))));
      curDot.setAttribute("cx", r2(x)); curDot.setAttribute("cy", r2(y));
      cur.setAttribute("data-x", String(r2(x))); cur.setAttribute("data-y", String(r2(y)));
      slider.value = String(th);
      R("cam").textContent = `Camshaft: ${th}°`; R("crank").textContent = `Crankshaft: ${2 * th}°`;
      slider.setAttribute("aria-valuetext", `camshaft ${th} degrees, crankshaft ${2 * th} degrees`);
      host.dataset.cam = String(th); host.dataset.lift = String(L); host.dataset.state = f1State(th);
      put(cap, F1WORDS[f1State(th)]);
    }
    const next = th => (th + 1) % 360;
    slider.addEventListener("input", () => { stop(); render(+slider.value); });
    function stop() { if (raf) cancelAnimationFrame(raf); raf = 0; playB.setAttribute("aria-pressed", "false"); playB.textContent = "Play"; }
    function tick(t) { if (t - lastT > 40) { lastT = t; render(next(theta)); } raf = requestAnimationFrame(tick); }
    playB.addEventListener("click", () => { if (raf) stop(); else { playB.setAttribute("aria-pressed", "true"); playB.textContent = "Pause"; raf = requestAnimationFrame(tick); } });
    if (STILL) playB.hidden = true;
    host.l8next = next;
    render(0);
    keyBox(host, VP, ["camshaft", "camLobe", "baseCircle", "lifter", "valveSpring", "retainer", "valve", "valveGuide", "valveSeat", "head", "chamber", "valveLift", "maxLift", "openPt", "closePt", "duration"]);
  }

  /* --------------------------------------------------------------------------------------- F2 The rocker arm as a lever */
  // Lengths: the lesson's made-up example, pushrod side 30 mm and valve side 45 mm, drawn at K2 drawing units per mm. The arm
  // turns by phi = asin(x / 30) about the rocker shaft's centre for a lifter rise x (mm); both ends turn through phi, so the
  // pushrod end rises 30 sin(phi) = x and the valve end goes down 45 sin(phi) = 1.5 x. The valve's axis is set where the arm's end
  // passes over the middle of the stem top across the arm's travel.
  const K2 = 3 / 2;                                   // drawing units per mm
  const R2 = { PX: 150, PY: 76, A: 30, B: 45, XMAX: 8 };
  const PHIMAX = Math.asin(R2.XMAX / R2.A);
  const R2G = { VX: R2.PX + R2.B * K2 * (1 + Math.cos(PHIMAX)) / 2, LX: R2.PX - R2.A * K2, DECK: R2.PY - G.STEMTOP, LIFT_TOP: 270, LIFT_H: 34, LIFT_W: 19, CAM_R0: 40, WALL: [250, 280], TURNS: 6 };
  // the lobe under the lifter: F1's rule with the lift scaled to the lifter's rise (8 mm at the top), lifter straight above (delta -90)
  const C2 = { r0: R2G.CAM_R0, Lmax: R2.XMAX * K2, c: 0, h: 62.75, delta: -90 };
  function rockerAt(x) {
    const phi = Math.asin(x / R2.A), a = R2.A * K2, b = R2.B * K2;
    return { phi, pushEnd: [R2.PX - a * Math.cos(phi), R2.PY - a * Math.sin(phi)], valveEnd: [R2.PX + b * Math.cos(phi), R2.PY + b * Math.sin(phi)],
      lifterRise: x * K2, valveLift: b * Math.sin(phi), camAngle: C2.c - (C2.h / Math.PI) * Math.acos(Math.max(-1, Math.min(1, 2 * x / R2.XMAX - 1))) };
  }
  const tenths15 = n => Math.floor((15 * n + 1) / 2);          // 1.5 x in tenths of a millimetre, rounded half up, for a lifter rise x of n halves
  const valveLiftText = x => { const t = tenths15(Math.round(2 * x)); return `${Math.floor(t / 10)}.${t % 10}`; };
  // Draws a pushrod engine's valve train at lifter rise x (mm) into svg; returns the parts that tests read.
  function pushrodTrain(svg, pat, x, o) {
    o = o || {};
    const k = rockerAt(x), out = { k };
    // the valve, in its head
    const g = el("g", { transform: `translate(${r2(R2G.VX)} ${R2G.DECK})`, "data-axis": String(r2(R2G.VX)) }, svg);
    const m = valveInHead(svg, g, pat, { chamber: false });
    drawValve(m, k.valveLift, R2G.TURNS);
    el("line", { x1: R2G.VX - 72, y1: R2G.DECK, x2: R2G.VX + 60, y2: R2G.DECK, stroke: "var(--ink)", "stroke-width": 1.4 }, svg);
    // the block round the lifter, cut
    const bl = part(VP, "block", svg);
    [[R2G.LX - R2G.LIFT_W - 17, R2G.WALL[0], 17, R2G.WALL[1] - R2G.WALL[0]], [R2G.LX + R2G.LIFT_W, R2G.WALL[0], 17, R2G.WALL[1] - R2G.WALL[0]]].forEach(([bx, by, w, hh]) => hatched(bl, "rect", { x: bx, y: by, width: w, height: hh }, pat.metal));
    // the lifter, risen x * K2
    const lt = R2G.LIFT_TOP - k.lifterRise;
    const lf = part(VP, "lifter", svg);
    el("rect", { x: R2G.LX - R2G.LIFT_W, y: r2(lt), width: 2 * R2G.LIFT_W, height: R2G.LIFT_H, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, lf);
    lf.setAttribute("data-top", String(r2(lt))); lf.setAttribute("data-x", String(R2G.LX));
    // the cam under it, turned so that its lobe holds the lifter where it is
    const cy = R2G.LIFT_TOP + R2G.LIFT_H + C2.r0;
    const cg = el("g", { transform: `translate(${R2G.LX} ${cy}) rotate(${r2(k.camAngle)})` }, svg);
    const cam = part(VP, "camLobe", cg);
    el("polygon", { points: pts(camOutline(C2)), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round", "data-cam": "1" }, cam);
    hatched(cam, "circle", { cx: 0, cy: 0, r: 8 }, pat.metal);
    cg.setAttribute("data-angle", String(r2(k.camAngle)));
    cam.setAttribute("data-centre", xy(R2G.LX, cy));
    // the pushrod: from a ball in the lifter's top to a ball under the arm's end (it tilts very slightly as the arm's end swings)
    const pr = part(VP, "pushrod", svg);
    const CAP = 3.5, top = [k.pushEnd[0], k.pushEnd[1] + CAP], bot = [R2G.LX, lt + 4];          // CAP: the round end, half the 7-unit stroke
    const brk = (top[1] + bot[1]) / 2, bx = top[0] + (bot[0] - top[0]) * 0.5;
    el("line", { x1: r2(top[0]), y1: r2(top[1]), x2: r2(bx), y2: r2(brk - 6), stroke: "var(--ink)", "stroke-width": 7, "stroke-linecap": "round" }, pr);
    el("line", { x1: r2(top[0]), y1: r2(top[1]), x2: r2(bx), y2: r2(brk - 6), stroke: "var(--panel)", "stroke-width": 4, "stroke-linecap": "round" }, pr);
    el("line", { x1: r2(bx), y1: r2(brk + 6), x2: r2(bot[0]), y2: r2(bot[1]), stroke: "var(--ink)", "stroke-width": 7, "stroke-linecap": "round" }, pr);
    el("line", { x1: r2(bx), y1: r2(brk + 6), x2: r2(bot[0]), y2: r2(bot[1]), stroke: "var(--panel)", "stroke-width": 4, "stroke-linecap": "round" }, pr);
    el("path", { d: `M${r2(bx - 9)},${r2(brk - 3)} l6,-4 l6,8 l6,-4`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.2 }, pr);   // the break: drawn shortened
    el("path", { d: `M${r2(bx - 9)},${r2(brk + 5)} l6,-4 l6,8 l6,-4`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.2 }, pr);
    pr.setAttribute("data-top", xy(top[0], top[1] - CAP)); pr.setAttribute("data-bottom", xy(bot[0], bot[1] - 4)); pr.setAttribute("data-cap", String(CAP));
    pr.setAttribute("data-line-top", xy(top[0], top[1]));
    // the arm, rigid, turned by phi about the shaft
    const deg = k.phi * 180 / Math.PI, a = R2.A * K2, b = R2.B * K2;
    const arm = part(VP, "rockerArm", svg);
    const ag = el("g", { transform: `rotate(${r2(deg)} ${R2.PX} ${R2.PY})` }, arm);
    el("path", { d: `M${R2.PX - a - 6},${R2.PY} L${R2.PX - a - 6},${R2.PY - 10} L${R2.PX + b + 7},${R2.PY - 10} L${R2.PX + b + 7},${R2.PY - 3} Q${R2.PX + b + 7},${R2.PY} ${R2.PX + b + 3},${R2.PY} L${R2.PX + b - 3},${R2.PY} Q${R2.PX + b - 7},${R2.PY} ${R2.PX + b - 7},${R2.PY - 3} L${R2.PX + 12},${R2.PY - 3} A12,12 0 0 1 ${R2.PX - 12},${R2.PY - 3} L${R2.PX - a + 6},${R2.PY - 3} Q${R2.PX - a + 6},${R2.PY} ${R2.PX - a + 3},${R2.PY} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, ag);
    arm.setAttribute("data-push", xy(k.pushEnd[0], k.pushEnd[1])); arm.setAttribute("data-valve", xy(k.valveEnd[0], k.valveEnd[1]));
    arm.setAttribute("data-angle", String(r2(deg)));
    const sh = part(VP, "rockerShaft", svg);
    hatched(sh, "circle", { cx: R2.PX, cy: R2.PY, r: 6 }, pat.metal);
    sh.setAttribute("data-pivot", xy(R2.PX, R2.PY));
    out.arm = ag; out.g = g; out.m = m;
    return out;
  }
  function rockerLever(host) {
    host.classList.add("fig", "fig-l8");
    const id = "l8rl-" + (++UID);
    host.innerHTML = `<div class="l8-sticky"><div class="l8-slide"><label for="${id}">Lifter rise (0 to 8 mm)</label>
        <input id="${id}" type="range" min="0" max="8" step="0.5" value="0" data-r="slider"></div>
      <p class="l8-read"><span data-r="rise">Lifter rise: 0 mm</span><span data-r="vlift">Valve lift: 0.0 mm</span></p></div>
      <p class="l8-cap" aria-live="polite" data-r="cap"></p>
      <div class="l8-panels"><div class="l8-panel"><div class="fig-engine" data-r="svg"></div></div></div>
      <p class="l8-note">Made-up lengths, from the lesson's example (30 mm and 45 mm); real rocker arms' lengths come from their maker. The pushrod is drawn shortened. The arm's turn is drawn to scale. A general example, not any engine's parts.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`), slider = R("slider"), cap = R("cap");
    let x = 0;
    function draw() {
      const box = R("svg"); box.textContent = "";
      const svg = el("svg", { viewBox: "0 0 330 404", role: "group", "aria-label": "A pushrod engine's rocker arm, seen from the side. The rocker shaft is between the arm's two ends. On the left the pushrod comes up from a lifter on a cam lobe and pushes up on the arm; on the right the arm's end pushes down on the top of the valve stem. The valve spring and the valve are below the right end, the valve head at the bottom against its seat. As the lifter rises, the left end goes up, the arm turns on its shaft, and the right end pushes the valve down, open, farther than the lifter rose." }, box);
      const pat = patterns(svg);
      const o = pushrodTrain(svg, pat, x);
      const k = o.k, deg = k.phi * 180 / Math.PI, a = R2.A * K2, b = R2.B * K2;
      // dimension lines, parallel to the arm, above it; the words stay upright
      const dim = (key, from, to, words, tx, anchor) => {
        const dg = part(VP, key, svg);
        const gg = el("g", { transform: `rotate(${r2(deg)} ${R2.PX} ${R2.PY})` }, dg);
        const yy = R2.PY - 24;
        [from, to].forEach(xx => el("line", { x1: xx, y1: R2.PY - 14, x2: xx, y2: yy - 4, stroke: "var(--ink)", "stroke-width": 0.9 }, gg));
        arrow(gg, from + 1, yy, to - 1, yy, { width: 1, head: 5, back: true });
        const t = T(dg, tx, 20, "", 12, { "text-anchor": anchor });
        words.forEach((w, i) => { const sp = el("tspan", { x: tx, dy: i ? 14 : 0 }, t); sp.textContent = w; });
        dg.setAttribute("data-from", String(from)); dg.setAttribute("data-to", String(to));
      };
      dim("pushrodSide", R2.PX - a, R2.PX, ["pushrod side", "30 mm"], 142, "end");
      dim("valveSide", R2.PX, R2.PX + b, ["valve side", "45 mm"], 158, "start");
      const V = R2G.VX, D = R2G.DECK, vl = k.valveLift;
      const rot = (px, py) => { const c = Math.cos(k.phi), s2 = Math.sin(k.phi); return [R2.PX + (px - R2.PX) * c - (py - R2.PY) * s2, R2.PY + (px - R2.PX) * s2 + (py - R2.PY) * c]; };
      lab(svg, "rockerArm", rot(R2.PX + b - 14, R2.PY - 6), 246, 96, ["Rocker", "arm"], "start");
      lab(svg, "rockerShaft", [R2.PX - 3, R2.PY + 5], 118, 114, ["Rocker", "shaft"], "start");
      lab(svg, "pushrod", [k.pushEnd[0] + (R2G.LX - k.pushEnd[0]) * 0.25 + 2, R2.PY + 5 + (R2G.LIFT_TOP - k.lifterRise - R2.PY) * 0.25], 92, 140, "Pushrod", "end");
      lab(svg, "lifter", [R2G.LX - R2G.LIFT_W + 2, R2G.LIFT_TOP + 26 - k.lifterRise], 62, 304, "Lifter", "end");
      const cy = R2G.LIFT_TOP + R2G.LIFT_H + C2.r0, nd = noseDir(C2, k.camAngle), nIn = dirXY(nd + 40, C2.r0 + 2);
      lab(svg, "camLobe", [R2G.LX + nIn[0], cy + nIn[1]], 162, 336, "Cam lobe", "start");
      lab(svg, "valveSpring", [V + 19, D + (G.SPRING.bottom + G.SPRING.top + vl) / 2], 246, 128, ["Valve", "spring"], "start");
      lab(svg, "valve", [V + 24, D + vl + 1], 262, 290, "Valve", "start");
      attachLabels(svg, box, VP);
      return svg;
    }
    function render(v) {
      x = v; slider.value = String(v);
      draw();
      const t = valveLiftText(v);
      R("rise").textContent = `Lifter rise: ${fmt(v, Number.isInteger(v) ? 0 : 1)} mm`;
      R("vlift").textContent = `Valve lift: ${t} mm`;
      slider.setAttribute("aria-valuetext", `lifter rise ${fmt(v, Number.isInteger(v) ? 0 : 1)} millimetres, valve lift ${t} millimetres`);
      host.dataset.rise = String(v);
      put(cap, v === 0 ? "The lifter is down: the arm rests level and the valve is closed." : "Both ends of the arm turn through the same angle; the valve end, half as far again from the shaft, moves 1.5 times as far as the pushrod end.");
      keyBox(host, VP, ["camLobe", "lifter", "block", "pushrod", "rockerArm", "rockerShaft", "pushrodSide", "valveSide", "valveSpring", "retainer", "valve", "valveGuide", "valveSeat", "head"]);
    }
    slider.addEventListener("input", () => render(+slider.value));
    render(0);
  }

  /* --------------------------------------------------------------------------------- F3 What the spring must do, slow and fast */
  // The sketch: F2's valve train with the lobe 12 camshaft degrees before its top, on the rising side, where the parts are still
  // moving away from the cam but must already be slowed (the lesson: "near the top of the lobe they are still moving away").
  const F3 = { BEFORE: 12, UNIT: 34, BASE: 214, SPRING: 2, NEED: { slow: 1, fast: 4 } };
  const f3Rise = () => R2.XMAX * (1 + Math.cos(Math.PI * F3.BEFORE / C2.h)) / 2;
  function springSpeed(host) {
    host.classList.add("fig", "fig-l8");
    host.innerHTML = `${seg("Engine speed", [["speed", "slow", "slow"], ["speed", "fast", "twice as fast"]])}
      <p class="l8-cap" aria-live="polite" data-r="cap"></p>
      <div class="l8-panels">
        <div class="l8-panel"><h4>Near the top of the lobe</h4><div class="fig-engine" data-r="sketch"></div></div>
        <div class="l8-panel"><h4>Forces at that moment</h4><div class="fig-engine" data-r="bars"></div></div></div>
      <p class="l8-note">Bar sizes are illustrative, with no scale: only their ratio is from the rule (the force needed goes as the square of the engine speed; the spring's force does not change with speed). A general example, not any engine's parts.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`), cap = R("cap");
    // ---- the sketch (static)
    (function sketch() {
      const box = R("sketch");
      const svg = el("svg", { viewBox: "0 0 330 404", role: "group", "aria-label": "A pushrod engine's valve train near the top of the lobe: the lobe is just short of its top under the lifter, the pushrod and rocker arm are pushed up at the left, and the valve is open, its head down from its seat. Hollow arrows on the pushrod (up) and under the valve (down): still moving away from the cam. A solid arrow beside the spring points up on the valve: the spring pushes them back." }, box);
      const pat = patterns(svg);
      const x = f3Rise(), o = pushrodTrain(svg, pat, x), k = o.k;
      svg.setAttribute("data-rise", String(r2(x)));
      svg.setAttribute("data-cam-before", String(F3.BEFORE));
      const V = R2G.VX, D = R2G.DECK, vl = k.valveLift;
      const mv = part(VP, "moving", svg);
      hollowArrow(mv, R2G.LX - 24, 206, R2G.LX - 24, 160, 3.5);
      hollowArrow(mv, V, D + vl + 6, V, D + vl + 40, 3.5);
      mv.setAttribute("data-dir", "up-at-pushrod,down-at-valve");
      const sp = part(VP, "springPush", svg);
      arrow(sp, V + 23, D - 117 + vl, V + 23, D - 147 + vl, { width: 2.6, head: 9 });      // up into the retainer's underside (-147 + lift), outside the coils
      sp.setAttribute("data-tip", xy(V + 23, D - 147 + vl));
      sp.setAttribute("data-dir", "up-on-valve");
      lab(svg, "moving", [R2G.LX - 28, 184], 6, 96, ["still moving", "away from", "the cam"], "start");
      lab(svg, "springPush", [V + 24, D - 128 + vl], 258, 92, ["spring", "pushes", "them back"], "start");
      { const cy = R2G.LIFT_TOP + R2G.LIFT_H + C2.r0, nd = noseDir(C2, k.camAngle), nIn = dirXY(nd + 30, C2.r0 + 3);
        lab(svg, "camLobe", [R2G.LX + nIn[0], cy + nIn[1]], 162, 336, "Cam lobe", "start"); }
      lab(svg, "lifter", [R2G.LX - R2G.LIFT_W + 2, R2G.LIFT_TOP + 26 - k.lifterRise], 62, 304, "Lifter", "end");
      lab(svg, "pushrod", [k.pushEnd[0] + 1, 228], 92, 232, "Pushrod", "end");
      lab(svg, "rockerArm", [k.valveEnd[0] - 20, k.valveEnd[1] - 9], 252, 40, ["Rocker", "arm"], "start");
      lab(svg, "valveSpring", [V - 19, D + (G.SPRING.bottom + G.SPRING.top + vl) / 2], 184, 126, ["Valve", "spring"], "end");
      lab(svg, "valve", [V + 24, D + vl + 1], 262, 296, "Valve", "start");
      attachLabels(svg, box, VP);
    })();
    // ---- the bars
    const bbox = R("bars");
    const bsvg = el("svg", { viewBox: "0 0 330 290", role: "group", "aria-label": "Two bars. Left: the force the spring gives. Right: the force needed to turn the parts back." }, bbox);
    const bpat = patterns(bsvg);
    const XS = 90, XN = 240, BW = 64, U = F3.UNIT, B = F3.BASE;
    el("line", { x1: 20, y1: B, x2: 310, y2: B, stroke: "var(--ink)", "stroke-width": 1.2 }, bsvg);
    const sb = part({ springBar: ["Force the spring gives", "How hard the squeezed spring pushes back at this point of the lobe. It does not depend on the engine's speed."] }, "springBar", bsvg);
    el("rect", { x: XS - BW / 2, y: B - F3.SPRING * U, width: BW, height: F3.SPRING * U, fill: bpat.hlines, stroke: "var(--ink)", "stroke-width": 1.5, "data-h": String(F3.SPRING) }, sb);
    const nb = part({ needBar: ["Force needed to turn the parts back", "The force needed to slow the parts and send them back so that they follow the lobe. It goes as the square of the engine's speed."] }, "needBar", bsvg);
    const ex = part({ excess: ["More than the spring gives", "The part of the force needed that the spring cannot give: the lifter would leave the lobe."] }, "excess", bsvg);
    const level = el("line", { x1: XS - BW / 2, y1: B - F3.SPRING * U, x2: XN + BW / 2 + 6, y2: B - F3.SPRING * U, stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "4 3", "aria-hidden": "true" }, bsvg);
    level.setAttribute("data-level", String(F3.SPRING));
    const tl = (x, y, lines) => { const t = T(bsvg, x, y, "", 12, { "text-anchor": "middle" }); lines.forEach((w, i) => { const s = el("tspan", { x, dy: i ? 14 : 0 }, t); s.textContent = w; }); };
    tl(XS, B + 20, ["force the", "spring gives"]);
    tl(XN, B + 20, ["force needed", "to turn the", "parts back"]);
    let exLab = null;
    const NB = {
      needBar: ["Force needed to turn the parts back", "The force needed to slow the parts and send them back so that they follow the lobe. It goes as the square of the engine's speed."],
      springBar: ["Force the spring gives", "How hard the squeezed spring pushes back at this point of the lobe. It does not depend on the engine's speed."],
      excess: ["More than the spring gives", "The part of the force needed that the spring cannot give: the lifter would leave the lobe."],
    };
    function render(speed) {
      setPressed(host, "speed", speed);
      nb.textContent = ""; ex.textContent = "";
      const need = F3.NEED[speed];
      const inside = Math.min(need, F3.SPRING);
      el("rect", { x: XN - BW / 2, y: B - inside * U, width: BW, height: inside * U, fill: bpat.dots, stroke: "var(--ink)", "stroke-width": 1.5, "stroke-dasharray": "5 3" }, nb);
      nb.setAttribute("data-h", String(need));
      if (need > F3.SPRING) {
        el("rect", { x: XN - BW / 2, y: B - need * U, width: BW, height: (need - F3.SPRING) * U, fill: "var(--panel)", stroke: "none" }, ex);
        el("rect", { x: XN - BW / 2, y: B - need * U, width: BW, height: (need - F3.SPRING) * U, fill: bpat.metal, stroke: "var(--ink)", "stroke-width": 1.5, "stroke-dasharray": "5 3" }, ex);
        ex.setAttribute("data-h", String(need - F3.SPRING));
      } else ex.removeAttribute("data-h");
      if (exLab) { exLab.remove(); exLab = null; }
      if (need > F3.SPRING) exLab = lab(bsvg, "excess", [XN - BW / 2 + 4, B - (F3.SPRING + 1.2) * U], 12, 44, ["more than the", "spring gives:", "the lifter", "would leave", "the lobe"], "start");
      host.dataset.speed = speed;
      put(cap, speed === "slow"
        ? "Slow: the spring gives more force than is needed to turn the parts back, so the lifter follows the lobe."
        : "Twice as fast: the same lobe needs four times the force; the spring gives the same force as before, which is less than is needed.");
      keyBox(host, Object.assign({}, VP, NB), ["camLobe", "lifter", "block", "pushrod", "rockerArm", "rockerShaft", "valveSpring", "retainer", "valve", "valveGuide", "valveSeat", "head", "moving", "springPush", "springBar", "needBar", "excess"]);
    }
    attachLabels(bsvg, bbox, NB);
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-speed]"); if (b && host.contains(b)) render(b.dataset.speed); });
    render("slow");
  }

  /* ------------------------------------------------------------------------------------------------ F4 Valve timing on a circle */
  // Angles round the circle from TDC, clockwise positive (the crankshaft turns clockwise as drawn): a point at angle a is at
  // (cx + r sin a, cy - r cos a). DOE ME-01: intake opens 28 before TDC (-28) and is fully closed 43 after BDC (223); exhaust opens
  // 48 before BDC (132) and is fully closed 23 after TDC (383).
  const T4 = { doe: { inOpen: 28, inClose: 43, exOpen: 48, exClose: 23 }, early: { inOpen: 38, inClose: 43, exOpen: 48, exClose: 23 } };
  function timing(t) {
    const inFrom = -t.inOpen, inTo = 180 + t.inClose, exFrom = 180 - t.exOpen, exTo = 360 + t.exClose;
    return { inFrom, inTo, exFrom, exTo, inDur: inTo - inFrom, exDur: exTo - exFrom, overlap: t.exClose + t.inOpen, ovFrom: inFrom, ovTo: t.exClose };
  }
  const F4 = { CX: 165, CY: 178, RI: 104, RE: 80 };
  const onCircle = (a, r) => [F4.CX + r * Math.sin(rad(a)), F4.CY - r * Math.cos(rad(a))];
  const arcPath = (a0, a1, r) => { const p0 = onCircle(a0, r), p1 = onCircle(a1, r); return `M${r2(p0[0])},${r2(p0[1])} A${r},${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${r2(p1[0])},${r2(p1[1])}`; };
  function timingCircle(host) {
    host.classList.add("fig", "fig-l8");
    host.innerHTML = `${seg("Timing", [["t", "doe", "DOE example"], ["t", "early", "Intake opens 10° earlier"]])}
      <p class="l8-cap" aria-live="polite" data-r="cap"></p>
      <div class="l8-panels"><div class="l8-panel"><div class="fig-engine" data-r="svg"></div></div>
      <div class="l8-panel"><ul class="l8-legend" data-r="legend" aria-label="Key"></ul></div></div>
      <p class="l8-note">Each number is in crankshaft degrees, counted from the dead centre its thin arc starts at, TDC or BDC. The DOE handbook's generic four-stroke diesel example. The handbook says its timing marks vary from engine to engine; every engine's own timing comes from its manual.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`), cap = R("cap");
    function render(which) {
      setPressed(host, "t", which);
      const t = T4[which], m = timing(t);
      const box = R("svg"); box.textContent = "";
      const svg = el("svg", { viewBox: "0 0 330 360", role: "group", "aria-label": `A circle of crankshaft positions, TDC at the top and BDC at the bottom, turning clockwise. Intake, solid line: opens ${t.inOpen} degrees before TDC, left of the top, and closes ${t.inClose} degrees after BDC, on the lower left. Exhaust, dashed line: opens ${t.exOpen} degrees before BDC, on the lower right, and closes ${t.exClose} degrees after TDC, right of the top. Near TDC both are open: the valve overlap, hatched.` }, box);
      const pat = patterns(svg);
      svg.setAttribute("data-t", which);
      // the overlap: a hatched sector between the two arcs' radii
      const ov = part(VP, "overlap", svg);
      const o0 = m.ovFrom, o1 = m.ovTo, rA = F4.RE - 6, rB = F4.RI + 6;
      const pa = onCircle(o0, rB), pb = onCircle(o1, rB), pc = onCircle(o1, rA), pd = onCircle(o0, rA);
      el("path", { d: `M${r2(pa[0])},${r2(pa[1])} A${rB},${rB} 0 0 1 ${r2(pb[0])},${r2(pb[1])} L${r2(pc[0])},${r2(pc[1])} A${rA},${rA} 0 0 0 ${r2(pd[0])},${r2(pd[1])} Z`, fill: pat.cross, stroke: "var(--ink)", "stroke-width": 0.9 }, ov);
      ov.setAttribute("data-from", String(o0)); ov.setAttribute("data-to", String(o1));
      // the dead centres
      const dc = (key, a, word) => {
        const g = part(VP, key, svg), p0 = onCircle(a, 30), p1 = onCircle(a, F4.RI + 22);
        el("line", { x1: r2(p0[0]), y1: r2(p0[1]), x2: r2(p1[0]), y2: r2(p1[1]), stroke: "var(--ink)", "stroke-width": 1 }, g);
        const p = onCircle(a, F4.RI + (a === 0 ? 30 : 42));
        T(g, r2(p[0]), r2(p[1]), word, 13, { "text-anchor": "middle" });
        g.setAttribute("data-angle", String(a));
      };
      dc("tdc", 0, "TDC"); dc("bdc", 180, "BDC");
      // the two arcs
      const ia = part(VP, "intakeArc", svg);
      el("path", { d: arcPath(m.inFrom, m.inTo, F4.RI), fill: "none", stroke: "var(--ink)", "stroke-width": 3 }, ia);
      ia.setAttribute("data-from", String(m.inFrom)); ia.setAttribute("data-to", String(m.inTo)); ia.setAttribute("data-r", String(F4.RI));
      const ea = part(VP, "exhaustArc", svg);
      el("path", { d: arcPath(m.exFrom, m.exTo, F4.RE), fill: "none", stroke: "var(--ink)", "stroke-width": 3, "stroke-dasharray": "8 5" }, ea);
      ea.setAttribute("data-from", String(m.exFrom)); ea.setAttribute("data-to", String(m.exTo)); ea.setAttribute("data-r", String(F4.RE));
      // the opening and closing points: a bar across each arc's end, with its number of degrees
      // each number is counted from a dead centre: a thin arc from that dead centre (from) to the mark, with a small head at the mark
      const mark = (key, a, r, text, outR, kind, from) => {
        const g = part(VP, key, svg), p0 = onCircle(a, r - 8), p1 = onCircle(a, r + 8);
        const dr = r + (outR > r ? 9 : -9), lo = Math.min(from, a), hi = Math.max(from, a), d0 = onCircle(lo, dr), d1 = onCircle(hi, dr);
        el("path", { d: `M${r2(d0[0])},${r2(d0[1])} A${dr},${dr} 0 0 1 ${r2(d1[0])},${r2(d1[1])}`, fill: "none", stroke: "var(--ink)", "stroke-width": 0.9, "data-dim": `${from},${a}` }, g);
        { const e = onCircle(a, dr), sg = a > from ? 1 : -1, tx = Math.cos(rad(a)) * sg, ty = Math.sin(rad(a)) * sg, b = [e[0] - tx * 5, e[1] - ty * 5];
          el("polygon", { points: pts([e, [b[0] - ty * 2.4, b[1] + tx * 2.4], [b[0] + ty * 2.4, b[1] - tx * 2.4]].map(q => q.map(r2))), fill: "var(--ink)" }, g); }
        g.setAttribute("data-from", String(from));
        el("line", { x1: r2(p0[0]), y1: r2(p0[1]), x2: r2(p1[0]), y2: r2(p1[1]), stroke: "var(--ink)", "stroke-width": 2.4 }, g);
        const p = onCircle(a, outR);
        T(g, r2(p[0]), r2(p[1] + 4.5), text, 13, { "text-anchor": "middle" });
        g.setAttribute("data-angle", String(a)); g.setAttribute("data-kind", kind);
      };
      mark("openPt", m.inFrom, F4.RI, `${t.inOpen}°`, F4.RI + 26, "intake", 0);
      mark("closePt", m.inTo, F4.RI, `${t.inClose}°`, F4.RI + 26, "intake", 180);
      mark("openPt", m.exFrom, F4.RE, `${t.exOpen}°`, F4.RE - 26, "exhaust", 180);
      mark("closePt", m.exTo, F4.RE, `${t.exClose}°`, F4.RE - 26, "exhaust", 360);
      // the direction of turning: an arrow inside, on the left, going up (clockwise)
      const tg = part(VP, "turning", svg), a0 = 235, a1 = 300, rr = 54, q0 = onCircle(a0, rr), q1 = onCircle(a1, rr);
      el("path", { d: `M${r2(q0[0])},${r2(q0[1])} A${rr},${rr} 0 0 1 ${r2(q1[0])},${r2(q1[1])}`, fill: "none", stroke: "var(--ink)", "stroke-width": 2 }, tg);
      { const tx = Math.cos(rad(a1)), ty = Math.sin(rad(a1));             // the direction of increasing angle at a1
        el("polygon", { points: pts([[q1[0] + tx * 8, q1[1] + ty * 8], [q1[0] - ty * 4.5, q1[1] + tx * 4.5], [q1[0] + ty * 4.5, q1[1] - tx * 4.5]].map(p => p.map(r2))), fill: "var(--ink)" }, tg); }
      tg.setAttribute("data-from", String(a0)); tg.setAttribute("data-to", String(a1));
      lab(svg, "overlap", onCircle((o0 + o1) / 2, rB - 4), 300, 22, ["Valve", "overlap"], "middle");
      attachLabels(svg, box, VP);
      // the key
      const lg = R("legend"); lg.textContent = "";
      const li = (sw, text) => { const l = h("li"); l.appendChild(sw); l.appendChild(h("span", {}, text)); lg.appendChild(l); };
      li(swatch(null, { line: true, width: 3 }), `Intake (solid): opening point ${t.inOpen}° before TDC, closing point ${t.inClose}° after BDC; duration ${m.inDur}°.`);
      li(swatch(null, { line: true, width: 3, dash: "8 5" }), `Exhaust (dashed): opening point ${t.exOpen}° before BDC, closing point ${t.exClose}° after TDC; duration ${m.exDur}°.`);
      li(swatch("cross"), `Valve overlap (hatched): both valves open, ${m.overlap}° around TDC.`);
      host.dataset.t = which;
      put(cap, which === "doe"
        ? "The DOE example: each valve is open for 251 crankshaft degrees, and both are open for 51 degrees around TDC."
        : "Intake opening 10° earlier: the intake is open for 261 degrees and the overlap grows to 61 degrees; the exhaust is unchanged.");
      keyBox(host, VP, ["tdc", "bdc", "intakeArc", "exhaustArc", "openPt", "closePt", "overlap", "turning"]);
    }
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-t]"); if (b && host.contains(b)) render(b.dataset.t); });
    render("doe");
  }

  /* --------------------------------------------------------------------------------------------- F5 Two lobes for one cylinder */
  // The angle between the lobe tops, in camshaft degrees, is half the distance between the middles of the two open periods in
  // crankshaft degrees (each lobe symmetric, its top under the lifter at the middle of its valve's open period). Each lobe is
  // F1's lift rule with h = half its open period in camshaft degrees. The lifters are straight above the camshaft (delta -90).
  const T5 = {
    textbook: { label: "Valves at the dead centres (90°)", ex: [180, 360], inn: [360, 540] },
    doe: { label: "DOE example (100°)", ex: [132, 383], inn: [332, 583] },
    early: { label: "DOE, intake opening 10° earlier (97.5°)", ex: [132, 383], inn: [322, 583] },
  };
  const C5 = { r0: 60, Lmax: 7.5, delta: -90 };
  function lobes(which) {
    const t = T5[which], mid = p => (p[0] + p[1]) / 2;
    const sep = (mid(t.inn) - mid(t.ex)) / 2, he = (t.ex[1] - t.ex[0]) / 4, hi = (t.inn[1] - t.inn[0]) / 4;
    // turned to 0, the line halfway between the two tops points straight down; the cam turns clockwise
    const ce = 180 - sep / 2, ci = ce + sep;
    return { sep, ex: { r0: C5.r0, Lmax: C5.Lmax, c: ce, h: he, delta: C5.delta }, inn: { r0: C5.r0, Lmax: C5.Lmax, c: ci, h: hi, delta: C5.delta } };
  }
  const F5 = { CX: 165, CY: 150, IW: 26, EW: 19, LH: 28 };
  const SIX = [1, 5, 3, 6, 2, 4];
  function twoLobes(host) {
    host.classList.add("fig", "fig-l8");
    const id = "l8tl-" + (++UID);
    host.innerHTML = `<div class="l8-sticky">${seg("Valve timing", Object.keys(T5).map(k => ["lobes", k, T5[k].label]))}
      <div class="l8-slide"><label for="${id}">Turn the camshaft in the left drawing (0° to 359°)</label><input id="${id}" type="range" min="0" max="359" step="1" value="0" data-r="slider"></div>
      <p class="l8-read"><span data-r="cam">Camshaft: 0°</span><span data-r="ex">Exhaust lifter: not lifted</span><span data-r="in">Intake lifter: not lifted</span></p></div>
      <p class="l8-cap" aria-live="polite" data-r="cap"></p>
      <div class="l8-panels">
        <div class="l8-panel"><h4>One cylinder's two lobes</h4><div class="fig-engine" data-r="one"></div></div>
        <div class="l8-panel"><h4>Six cylinders' intake lobes</h4><div class="fig-engine" data-r="six"></div></div></div>
      <p class="l8-note">Seen along the camshaft, which turns clockwise as drawn. Each lobe is assumed symmetric, so that its top meets the lifter at the middle of its valve's open period; the lobe shapes are illustrative. The two lobes are at different places along the shaft, so their lifters line up one behind the other. The slider turns the left drawing only; the six-cylinder drawing stays still. Not any engine's camshaft.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`), slider = R("slider"), cap = R("cap");
    const st = { which: "doe", th: 0 };
    // ---- panel 1
    const svg = el("svg", { viewBox: "0 0 330 250", role: "group", "aria-label": "A camshaft seen end-on with one cylinder's two lobes drawn over each other: the intake lobe with a solid outline and the exhaust lobe with a dashed outline. A line from the centre through each lobe's top, and the angle between the lines in camshaft degrees. Two lifters above the camshaft, one behind the other." }, R("one"));
    const pat = patterns(svg);
    const { CX, CY } = F5;
    const lifters = part(VP, "lifters", svg);
    const inL = el("rect", { x: CX - F5.IW, width: 2 * F5.IW, height: F5.LH, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, lifters);
    const exL = el("rect", { x: CX - F5.EW, width: 2 * F5.EW, height: F5.LH, fill: "none", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-dasharray": "5 3" }, lifters);
    const camG = el("g", {}, svg);
    const lin = part(VP, "lobeIn", camG), lex = part(VP, "lobeEx", camG);
    const inPoly = el("polygon", { fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round", "data-cam": "in" }, lin);
    const exPoly = el("polygon", { fill: "none", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round", "stroke-dasharray": "5 3", "data-cam": "ex" }, lex);
    const inLine = el("line", { x1: 0, y1: 0, stroke: "var(--ink)", "stroke-width": 1.4 }, lin);
    const exLine = el("line", { x1: 0, y1: 0, stroke: "var(--ink)", "stroke-width": 1.4, "stroke-dasharray": "5 3" }, lex);
    const shaft = part(VP, "camshaft", camG);
    hatched(shaft, "circle", { cx: 0, cy: 0, r: 11 }, pat.metal);
    const ang = part(VP, "angle", camG);
    const angArc = el("path", { fill: "none", stroke: "var(--ink)", "stroke-width": 1.2 }, ang);
    const angText = T(svg, 0, 0, "", 13, { "text-anchor": "middle", "data-r": "angle" });
    const LB = {
      lobeIn: lab(svg, "lobeIn", [0, 0], 0, 0, ["Cam lobe,", "intake"], "start"),
      lobeEx: lab(svg, "lobeEx", [0, 0], 0, 0, ["Cam lobe,", "exhaust"], "start"),
      lifters: lab(svg, "lifters", [CX - F5.IW, 0], 96, 40, "Lifters", "end"),
      camshaft: lab(svg, "camshaft", [CX - 8, CY + 8], 96, CY + 92, "Camshaft", "end"),
    };
    attachLabels(svg, R("one"), VP);
    let geom = null;
    function setLobes(which) {
      geom = lobes(which);
      inPoly.setAttribute("points", pts(camOutline(geom.inn)));
      exPoly.setAttribute("points", pts(camOutline(geom.ex)));
      const ni = dirXY(noseDir(geom.inn, 0), C5.r0 + C5.Lmax), ne = dirXY(noseDir(geom.ex, 0), C5.r0 + C5.Lmax);
      inLine.setAttribute("x2", r2(ni[0])); inLine.setAttribute("y2", r2(ni[1]));
      exLine.setAttribute("x2", r2(ne[0])); exLine.setAttribute("y2", r2(ne[1]));
      const di = noseDir(geom.inn, 0), de = noseDir(geom.ex, 0), ra = 18;    // the arc from the intake's line round to the exhaust's (clockwise)
      const p0 = dirXY(di, ra), p1 = dirXY(de, ra);
      angArc.setAttribute("d", `M${r2(p0[0])},${r2(p0[1])} A${ra},${ra} 0 0 1 ${r2(p1[0])},${r2(p1[1])}`);
      angText.textContent = `${fmt(geom.sep, geom.sep % 1 ? 1 : 0)}°`;
      ang.setAttribute("data-angle", String(geom.sep));
    }
    const isLifted = (o, th) => Math.abs(wrap180(th - o.c)) < o.h;
    function place(th) {
      camG.setAttribute("transform", `translate(${CX} ${CY}) rotate(${th})`);
      const Li = lift(th, geom.inn.c, geom.inn.h, C5.Lmax), Le = lift(th, geom.ex.c, geom.ex.h, C5.Lmax);
      const yi = CY - C5.r0 - Li, ye = CY - C5.r0 - Le;
      inL.setAttribute("y", r2(yi - F5.LH)); exL.setAttribute("y", r2(ye - F5.LH));
      lifters.setAttribute("data-in", String(r2(yi))); lifters.setAttribute("data-ex", String(r2(ye)));
      const ndI = noseDir(geom.inn, th), ndE = noseDir(geom.ex, th);
      const nI = dirXY(ndI, C5.r0 + C5.Lmax), nE = dirXY(ndE, C5.r0 + C5.Lmax);
      lin.setAttribute("data-nose", xy(CX + nI[0], CY + nI[1])); lex.setAttribute("data-nose", xy(CX + nE[0], CY + nE[1]));
      camG.setAttribute("data-angle", String(th));
      // the angle's number: inside the round part, on the line halfway between the two tops
      const mid = ndE - geom.sep / 2, tp = dirXY(mid, 37);
      angText.setAttribute("x", r2(CX + tp[0])); angText.setAttribute("y", r2(CY + tp[1] + 4.5));
      // labels: each lobe's on the side its top is on; two on one side are stacked in the order of their dots
      const dI = dirXY(ndI, C5.r0 + C5.Lmax - 6), dE = dirXY(ndE, C5.r0 + C5.Lmax - 6);
      const items = [["lobeIn", [CX + dI[0], CY + dI[1]], ["Cam lobe,", "intake"]], ["lobeEx", [CX + dE[0], CY + dE[1]], ["Cam lobe,", "exhaust"]]];
      const sideOf = p => p[0] >= CX ? 1 : -1;
      const slots = { "1": [], "-1": [] };
      items.forEach(it => slots[String(sideOf(it[1]))].push(it));
      Object.entries(slots).forEach(([s, list]) => {
        list.sort((a, b) => a[1][1] - b[1][1]);
        const ys = list.length === 2 ? [CY - 40, CY + 26] : [list.length ? Math.max(CY - 60, Math.min(CY + 40, list[0][1][1])) : 0];
        list.forEach((it, i) => LB[it[0]].move(it[1], +s > 0 ? 246 : 84, ys[i], it[2], +s > 0 ? "start" : "end"));
      });
      LB.lifters.move([CX - F5.IW, yi - F5.LH / 2], 96, 40, "Lifters", "end");
      // the camshaft's label on the side away from the angle's number, so that its leader never crosses it
      const cs = tp[0] < 0 ? 1 : -1;
      LB.camshaft.move([CX + cs * 8, CY + 8], cs > 0 ? 234 : 96, CY + 92, "Camshaft", cs > 0 ? "start" : "end");
      return { Li, Le, inLifted: isLifted(geom.inn, th), exLifted: isLifted(geom.ex, th) };
    }
    // ---- panel 2 (static): the six intake lobes
    (function six() {
      const s2 = el("svg", { viewBox: "0 0 330 250", role: "group", "aria-label": "The intake lobes of a six-cylinder engine with the firing order 1-5-3-6-2-4, seen along the camshaft: six lines from the centre, 60 camshaft degrees apart, each labelled with its cylinder number. Going round against the direction of turning from cylinder 1, they read 1, 5, 3, 6, 2, 4; cylinder 6 is opposite cylinder 1." }, R("six"));
      const cx = 165, cy = 126, rr = 70;
      el("circle", { cx, cy, r: rr, fill: "none", stroke: "var(--ink)", "stroke-width": 1.2, "stroke-dasharray": "2 3" }, s2);
      const g = part(VP, "lobeLine", s2);
      SIX.forEach((cyl, i) => {
        const a = -60 * i;                            // against the turning (counterclockwise) from cylinder 1 at the top
        const p = [cx + rr * Math.sin(rad(a)), cy - rr * Math.cos(rad(a))], q = [cx + (rr + 18) * Math.sin(rad(a)), cy - (rr + 18) * Math.cos(rad(a))];
        el("line", { x1: cx, y1: cy, x2: r2(p[0]), y2: r2(p[1]), stroke: "var(--ink)", "stroke-width": 2, "data-cyl": String(cyl), "data-angle": String(a) }, g);
        el("circle", { cx: r2(p[0]), cy: r2(p[1]), r: 3, fill: "var(--ink)" }, g);
        T(g, r2(q[0]), r2(q[1] + 4.5), String(cyl), 14, { "text-anchor": "middle", "data-cyl": String(cyl) });
      });
      hatched(part(VP, "camshaft", s2), "circle", { cx, cy, r: 11 }, patterns(s2).metal);
      const tg = part(VP, "turningCam", s2), a0 = 40, a1 = 100, r3 = rr + 36;
      const q0 = [cx + r3 * Math.sin(rad(a0)), cy - r3 * Math.cos(rad(a0))], q1 = [cx + r3 * Math.sin(rad(a1)), cy - r3 * Math.cos(rad(a1))];
      el("path", { d: `M${r2(q0[0])},${r2(q0[1])} A${r3},${r3} 0 0 1 ${r2(q1[0])},${r2(q1[1])}`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.8 }, tg);
      { const tx = Math.cos(rad(a1)), ty = Math.sin(rad(a1));
        el("polygon", { points: pts([[q1[0] + tx * 8, q1[1] + ty * 8], [q1[0] - ty * 4.5, q1[1] + tx * 4.5], [q1[0] + ty * 4.5, q1[1] - tx * 4.5]].map(p => p.map(r2))), fill: "var(--ink)" }, tg); }
      T(s2, 8, 236, "Firing order 1-5-3-6-2-4; 60° apart", 12);
      attachLabels(s2, R("six"), VP);
    })();
    function render() {
      setPressed(host, "lobes", st.which);
      const s = place(st.th);
      slider.value = String(st.th);
      R("cam").textContent = `Camshaft: ${st.th}°`;
      R("ex").textContent = `Exhaust lifter: ${s.exLifted ? "lifted" : "not lifted"}`;
      R("in").textContent = `Intake lifter: ${s.inLifted ? "lifted" : "not lifted"}`;
      slider.setAttribute("aria-valuetext", `camshaft ${st.th} degrees; exhaust lifter ${s.exLifted ? "lifted" : "not lifted"}, intake lifter ${s.inLifted ? "lifted" : "not lifted"}`);
      host.dataset.which = st.which; host.dataset.cam = String(st.th);
      host.dataset.inLifted = String(s.inLifted); host.dataset.exLifted = String(s.exLifted);
      put(cap, `${T5[st.which].label}: the lobe tops are ${fmt(geom.sep, geom.sep % 1 ? 1 : 0)} camshaft degrees apart, half the ${fmt(2 * geom.sep, 0)} crankshaft degrees between the middles of the exhaust and intake open periods. The exhaust lobe comes to its lifter first.`);
    }
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-lobes]"); if (b && host.contains(b)) { st.which = b.dataset.lobes; setLobes(st.which); render(); } });
    slider.addEventListener("input", () => { st.th = +slider.value; render(); });
    setLobes(st.which); render();
    keyBox(host, VP, ["camshaft", "lobeIn", "lobeEx", "angle", "lifters", "lobeLine", "turningCam"]);
  }

  /* ------------------------------------------------------------------------------------------ F6 What lash does to the valve's lift */
  // The passed-on rise P is F1's hump in crankshaft degrees (half-width 125.5, centred at 360); the valve lift is V = max(0, P - g),
  // with one gap g, a tenth of the hump's height, drawn far too large so that it shows.
  const F6 = { C: 360, HW: 125.5, PMAX: 10, GAP: 1, X0: 30, X1: 310, A0: 180, A1: 540, BASE: 200, TOP: 76 };
  const P6 = th => lift(th / 2, F6.C / 2, F6.HW / 2, F6.PMAX);      // in camshaft degrees, the same rule as F1
  const V6 = (th, gap) => Math.max(0, P6(th) - gap);
  const f6x = th => F6.X0 + (th - F6.A0) * (F6.X1 - F6.X0) / (F6.A1 - F6.A0);
  const f6y = L => F6.BASE - L * (F6.BASE - F6.TOP) / F6.PMAX;
  const f6open = gap => F6.C - F6.HW * Math.acos(2 * gap / F6.PMAX - 1) / Math.PI;     // where P = gap, on the rising side
  function lashLift(host) {
    host.classList.add("fig", "fig-l8");
    host.innerHTML = `${seg("Valve lash", [["gap", "none", "No gap"], ["gap", "gap", "With a gap"]])}
      <div class="l8-btns"><button type="button" data-m="take">Take up the gap</button></div>
      <p class="l8-cap" aria-live="polite" data-r="cap"></p>
      <div class="l8-panels"><div class="l8-panel"><div class="fig-engine" data-r="svg"></div></div></div>
      <ul class="l8-legend" aria-label="Key"><li data-r="k1"></li><li data-r="k2"></li></ul>
      <p class="l8-note">Drawn with one gap, far larger than a real one, at the valve; shapes illustrative. The crankshaft degrees count from an arbitrary start, not from TDC. The lash value, where it is set and whether hot or cold come from the engine's manual.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`), cap = R("cap");
    R("k1").appendChild(swatch(null, { line: true, width: 1.2, dash: "5 3" })); R("k1").appendChild(h("span", {}, "lifter rise, passed on (what would reach the valve with no gap)"));
    R("k2").appendChild(swatch(null, { line: true, width: 3 })); R("k2").appendChild(h("span", {}, "valve lift"));
    // "Take up the gap", on one press (the gap drawn as above, so the valve lift is the passed-on rise lowered by the gap):
    // the gap is laid as a band along the bottom of the passed-on hump, from zero up to the gap's height or the hump, whichever
    // is lower; then a copy of the hump slides down by s, from 0 to the gap, with the band; what goes below the base line is
    // cut off. At every moment the copy is max(0, P - s), the valve lift for a gap s, and the band is what of the gap is not
    // yet below the line. At s = gap the copy lies on the valve lift and the band is gone: the movement the gap took up.
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" });
    layer.style.display = "none";
    const band = el("polygon", { fill: "var(--ink)", "fill-opacity": 0.22, stroke: "var(--ink)", "stroke-width": 0.8, "data-move": "band" }, layer);
    const copy = el("polyline", { fill: "none", stroke: "var(--ink)", "stroke-width": 2.6, "stroke-dasharray": "2 3", "data-move": "copy" }, layer);
    const ease = p => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, p)));
    function slide(sh) {                                   // sh: how far the copy has come down, in lift units (0 to the gap)
      const top = [], bot = [], line = [];
      for (let th = F6.A0; th <= F6.A1; th += 1) {
        const P = P6(th), hi = Math.min(P, F6.GAP) - sh, lo = -sh;
        line.push([r2(f6x(th)), r2(f6y(Math.max(0, P - sh)))]);
        if (hi > 0) { top.push([r2(f6x(th)), r2(f6y(hi))]); bot.push([r2(f6x(th)), r2(f6y(Math.max(0, lo)))]); }
      }
      band.setAttribute("points", top.length ? pts([...top, ...bot.reverse()]) : "");
      band.style.display = top.length ? "" : "none";
      copy.setAttribute("points", pts(line));
      layer.setAttribute("data-shift", String(r2(sh)));
    }
    let prev = "none";
    const OPEN = "The shaded strip is the gap, measured at the valve. Watch the dotted copy of the lifter rise, passed on, slide down by the gap onto the valve lift.";
    const move = oneMove(host, host.querySelector('[data-m="take"]'), cap, layer, {
      T: 4200,
      start: () => { prev = host.dataset.gap || "none"; render("gap", true); put(cap, OPEN); },
      clear: () => { if (prev !== "gap") { const said = cap.textContent; render(prev, true); put(cap, said); } },
      frame: p => {                                        // the band shows (to 0.2), then the copy and band slide down (0.25 to 0.85)
        band.setAttribute("fill-opacity", (0.22 * Math.min(1, p / 0.2)).toFixed(3));
        slide(F6.GAP * ease((p - 0.25) / 0.6));
      },
      done: "The gap was taken out of the bottom of the lifter rise, passed on: what slid below the line never reached the valve. So the valve opened later, closed earlier and lifted less.",
    });
    function render(which, keep) {
      if (!keep) move.stop();
      setPressed(host, "gap", which);
      const gap = which === "gap" ? F6.GAP : 0;
      const box = R("svg"); box.textContent = "";
      const svg = el("svg", { viewBox: "0 0 330 290", role: "group", "aria-label": which === "gap"
        ? "Lift against crankshaft degrees. A thin dashed hump: the lifter's rise, passed on. A thick solid hump under it: the valve lift, the dashed hump lowered by the gap as measured at the valve and cut off at zero. The valve opens after the lifter starts to rise, closes before the lifter is back down, and lifts less."
        : "Lift against crankshaft degrees. With no gap, the valve lift is the same hump as the lifter's rise, passed on: the thick and thin lines lie on each other." }, box);
      el("line", { x1: F6.X0, y1: F6.BASE, x2: F6.X1, y2: F6.BASE, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
      [180, 270, 360, 450, 540].forEach(th => { const x = f6x(th); el("line", { x1: x, y1: F6.BASE, x2: x, y2: F6.BASE + 5, stroke: "var(--ink)", "stroke-width": 1 }, svg); T(svg, x, F6.BASE + 66, `${th}°`, 12, { "text-anchor": "middle" }); });
      T(svg, 165, F6.BASE + 84, "crankshaft degrees (arbitrary start)", 12, { "text-anchor": "middle", "data-title": "axis" });   // centred on the 330-wide drawing
      const P = [], V = [];
      for (let th = F6.A0; th <= F6.A1; th += 1) { P.push([r2(f6x(th)), r2(f6y(P6(th)))]); V.push([r2(f6x(th)), r2(f6y(V6(th, gap)))]); }
      const pg = part(VP, "passedOn", svg);
      el("polyline", { points: pts(P), fill: "none", stroke: "var(--ink)", "stroke-width": 1.2, "stroke-dasharray": "5 3", "data-curve": "passed" }, pg);
      const vg = part(VP, "valveLift", svg);
      el("polyline", { points: pts(V), fill: "none", stroke: "var(--ink)", "stroke-width": 3, "stroke-linejoin": "round", "data-curve": "valve" }, vg);
      svg.setAttribute("data-gap", String(gap));
      lab(svg, "valveLift", [f6x(330), f6y(V6(330, gap)) + 3], f6x(360), F6.BASE - 24, "Valve lift", "middle");
      if (gap) {
        const o = f6open(gap), c = 2 * F6.C - o, s = F6.C - F6.HW, e = F6.C + F6.HW;
        const pm = part(VP, "liftStart", svg), om = part(VP, "openPt", svg), cm = part(VP, "closePt", svg), em = part(VP, "liftEnd", svg);
        [[pm, s], [om, o], [cm, c], [em, e]].forEach(([g, th]) => { el("circle", { cx: r2(f6x(th)), cy: F6.BASE, r: 3.2, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, g); g.setAttribute("data-angle", String(r2(th))); });
        lab(svg, "liftStart", [f6x(s), F6.BASE], f6x(s) - 6, 140, ["lifter", "starts", "to rise"], "end");
        lab(svg, "openPt", [f6x(o), F6.BASE], f6x(o) + 4, F6.BASE + 22, ["Opening", "point"], "start");
        lab(svg, "closePt", [f6x(c), F6.BASE], f6x(c) - 4, F6.BASE + 22, ["Closing", "point"], "end");
        lab(svg, "liftEnd", [f6x(e), F6.BASE], f6x(e) + 6, 140, ["lifter", "back", "down"], "start");
        const lg = part(VP, "lashGap", svg), x = f6x(F6.C);
        arrow(lg, x, f6y(F6.PMAX) + 0.5, x, f6y(F6.PMAX - gap) - 0.5, { width: 1.2, head: 5, back: true });
        lg.setAttribute("data-from", String(r2(f6y(F6.PMAX)))); lg.setAttribute("data-to", String(r2(f6y(F6.PMAX - gap))));
        lab(svg, "lashGap", [x, f6y(F6.PMAX) - 1], x, 46, "valve lash (gap)", "middle");
      }
      attachLabels(svg, box, VP);
      svg.appendChild(layer);                              // the move's band and copy over the drawing
      host.dataset.gap = which;
      put(cap, which === "gap"
        ? "With a gap: the lifter rises first and takes up the gap; the valve opens later, closes earlier and lifts less than the lobe alone would make it."
        : "No gap: the valve moves as soon as the lifter does, and lifts as far as the lobe pushes it.");
      keyBox(host, VP, ["passedOn", "valveLift", "liftStart", "openPt", "closePt", "liftEnd", "lashGap"]);
    }
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-gap]"); if (b && host.contains(b)) render(b.dataset.gap); });
    render("none");
  }

  /* ---------------------------------------------------------------------------------------------- F7 Inside a hydraulic lifter */
  // After TM 9-8000 para 3-13 h(2) and Fig. 3-56: oil enters the body through a hole in its side, fills the plunger, and passes the
  // check valve into the space under the plunger; when the lobe lifts the lifter, the check valve closes and the trapped oil makes
  // the lifter one solid piece. The body has a recessed band round its outside (as TM's drawing shows), level with the block's
  // oil passage; drawn here as wide as the lifter's travel, so the passage faces the band at both positions.
  const F7 = { X: 120, FACE: 232, BW: 39, BORE: 30, PW: 29, PIN: 20, TOPB: 172, PTOP: 146, PBOT: 68, FLOOR: 13, HOLE: 5, BALL: 8, OFF: 6,
    BAND: [83, 125], PASS: 104, PASS_H: 10, LIFT: 16, CAM: { r0: 50, Lmax: 16, c: 0, h: 62.75, delta: -90 } };
  function hydraulic(host) {
    host.classList.add("fig", "fig-l8");
    host.innerHTML = `${seg("State", [["hl", "fill", "Filling: round part of the cam under the lifter"], ["hl", "lift", "Lifting: the lobe pushes the body up"]])}
      <p class="l8-cap" aria-live="polite" data-r="cap"></p>
      <div class="l8-panels"><div class="l8-panel"><div class="fig-engine" data-r="svg"></div></div>
      <div class="l8-panel"><ul class="l8-legend" data-r="legend" aria-label="Key"></ul></div></div>
      <p class="l8-note">A general example, after the army manual's description. Not drawn: the check valve's retainer and the spring the army manual's drawing shows under the plunger; the block is drawn on the oil passage's side only. Whether oil keeps coming in while the lifter is raised is not drawn.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`), cap = R("cap");
    const lg = R("legend");
    [["oil", "oil (from the engine's lubrication system)"], ["trapped", "trapped oil, with the check valve closed"], ["metal", "metal, cut"]].forEach(([k, t]) => { const l = h("li"); l.appendChild(swatch(k)); l.appendChild(h("span", {}, t)); lg.appendChild(l); });
    function render(which) {
      setPressed(host, "hl", which);
      const up = which === "lift" ? F7.LIFT : 0, X = F7.X, F = F7.FACE - up;          // F: the body's face (bottom), raised by up
      const box = R("svg"); box.textContent = "";
      const svg = el("svg", { viewBox: "0 0 330 352", role: "group", "aria-label": which === "lift"
        ? "A hydraulic lifter cut in half, raised by the top of the cam lobe. The check valve's ball is on its seat, the oil under the plunger is trapped, and the body, plunger and pushrod, its round end in the seat at the plunger's top, have moved up together."
        : "A hydraulic lifter cut in half, standing on the round part of the cam. Oil comes from the engine's passage through the side of the body into the plunger, pushes the check valve's ball off its seat and fills the space under the plunger. The pushrod's round end rests in a seat that closes the plunger's top." }, box);
      const pat = patterns(svg);
      svg.setAttribute("data-state", which);
      // the block on the right, with the oil passage (fixed)
      const bl = part(VP, "block", svg);
      const PY = F7.FACE - F7.PASS, PH = F7.PASS_H, bx0 = X + F7.BW + 1, bx1 = bx0 + 30, by0 = F7.FACE - 168, by1 = F7.FACE - 56;
      hatched(bl, "rect", { x: bx0, y: by0, width: bx1 - bx0, height: PY - PH / 2 - by0 }, pat.metal);
      hatched(bl, "rect", { x: bx0, y: PY + PH / 2, width: bx1 - bx0, height: by1 - PY - PH / 2 }, pat.metal);
      const oilG = part(VP, "oil", svg);
      el("rect", { x: bx0, y: PY - PH / 2, width: bx1 - bx0 + 10, height: PH, fill: pat.oil, stroke: "none" }, oilG);
      [PY - PH / 2, PY + PH / 2].forEach(y => el("line", { x1: bx0, y1: y, x2: bx1 + 10, y2: y, stroke: "var(--ink)", "stroke-width": 1.2 }, oilG));
      bl.setAttribute("data-passage", String(PY));
      // the cam: round part under the lifter (filling) or the top of the lobe (lifting)
      const C = F7.CAM, cy = F7.FACE + C.r0, th = which === "lift" ? C.c : C.c + 180;
      const cg = el("g", { transform: `translate(${X} ${cy}) rotate(${th})` }, svg);
      const cam = part(VP, "camLobe", cg);
      el("polygon", { points: pts(camOutline(C)), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round", "data-cam": "1" }, cam);
      hatched(cam, "circle", { cx: 0, cy: 0, r: 9 }, pat.metal);
      cam.setAttribute("data-top", String(r2(cy - C.r0 - lift(th, C.c, C.h, C.Lmax))));
      cam.setAttribute("data-centre", xy(X, cy)); cam.setAttribute("data-r0", String(C.r0));
      // the body: walls cut (hatched), the floor, the band and the hole
      const body = part(VP, "body", svg);
      const bT = F - F7.TOPB, b0 = F - F7.BAND[1], b1 = F - F7.BAND[0], hy = F - F7.PASS;
      const wallL = [[X - F7.BW, bT], [X - F7.BORE, bT], [X - F7.BORE, F - F7.FLOOR], [X - F7.BW, F - F7.FLOOR]];
      const wallR = [[X + F7.BORE, bT], [X + F7.BW, bT], [X + F7.BW, b0], [X + F7.BW - 4, b0], [X + F7.BW - 4, hy - 3], [X + F7.BORE, hy - 3]];
      const wallR2 = [[X + F7.BORE, hy + 3], [X + F7.BW - 4, hy + 3], [X + F7.BW - 4, b1], [X + F7.BW, b1], [X + F7.BW, F - F7.FLOOR], [X + F7.BORE, F - F7.FLOOR]];
      [wallL, wallR, wallR2].forEach(p => hatched(body, "polygon", { points: pts(p) }, pat.metal));
      hatched(body, "rect", { x: X - F7.BW, y: F - F7.FLOOR, width: 2 * F7.BW, height: F7.FLOOR }, pat.metal);
      body.setAttribute("data-face", String(F)); body.setAttribute("data-band", `${b0},${b1}`); body.setAttribute("data-hole", String(hy));
      body.setAttribute("data-bore", String(F7.BORE));
      // oil in the band and the hole
      const oil2 = part(VP, "oil", svg);
      el("rect", { x: X + F7.BW - 4, y: b0, width: 5, height: b1 - b0, fill: pat.oil, stroke: "none" }, oil2);
      el("rect", { x: X + F7.BORE, y: hy - 3, width: F7.BW - 4 - F7.BORE, height: 6, fill: pat.oil, stroke: "none" }, oil2);
      // the plunger, cut and hatched like the body: walls with a side hole, a floor with a hole, and a seat closing its top (TM's
      // Fig. 3-56 draws a cup there that the pushrod seats in). The seat's dish is a circle of the pushrod end's radius, so the rod's
      // round end lies in it: centre SC, radius SR, lowest point pT + SD.
      const pl = part(VP, "plunger", svg), pT = F - F7.PTOP, pB = F - F7.PBOT, ST = 10, SR = 7, SD = 5, SC = [X, pT + SD - SR];
      const sx = Math.sqrt(SR * SR - (pT - SC[1]) * (pT - SC[1])), dish = [];
      for (let i = 0; i <= 12; i++) { const a = Math.PI - Math.asin((pT - SC[1]) / SR) - i * (Math.PI - 2 * Math.asin((pT - SC[1]) / SR)) / 12; dish.push([r2(SC[0] + SR * Math.cos(a)), r2(SC[1] + SR * Math.sin(a))]); }
      const seat = [[X - F7.PW, pT], ...dish, [X + F7.PW, pT], [X + F7.PW, pT + ST], [X - F7.PW, pT + ST]];
      const plL = [[X - F7.PW, pT + ST], [X - F7.PIN, pT + ST], [X - F7.PIN, pB - 6], [X - F7.HOLE, pB - 6], [X - F7.HOLE, pB], [X - F7.PW, pB]];
      const plR1 = [[X + F7.PIN, pT + ST], [X + F7.PW, pT + ST], [X + F7.PW, hy - 3], [X + F7.PIN, hy - 3]];
      const plR2 = [[X + F7.PIN, hy + 3], [X + F7.PW, hy + 3], [X + F7.PW, pB], [X + F7.HOLE, pB], [X + F7.HOLE, pB - 6], [X + F7.PIN, pB - 6]];
      [seat, plL, plR1, plR2].forEach(p => hatched(pl, "polygon", { points: pts(p) }, pat.metal));
      pl.setAttribute("data-top", String(pT)); pl.setAttribute("data-bottom", String(pB)); pl.setAttribute("data-width", String(F7.PW)); pl.setAttribute("data-inner", String(F7.PIN));
      pl.setAttribute("data-seat", `${SC[0]},${SC[1]},${SR},${pT + SD}`); pl.setAttribute("data-dish", pts(dish));
      // oil inside the plunger and in the space under it
      const oil3 = part(VP, "oil", svg);
      el("polygon", { points: pts([[X - F7.PIN, pT + ST], [X + F7.PIN, pT + ST], [X + F7.PIN, pB - 6], [X - F7.PIN, pB - 6]]), fill: pat.oil, stroke: "none" }, oil3);
      el("rect", { x: X + F7.PIN, y: hy - 3, width: F7.PW - F7.PIN, height: 6, fill: pat.oil, stroke: "none" }, oil3);
      const sp = part(VP, which === "lift" ? "trapped" : "space", svg);
      el("rect", { x: X - F7.BORE, y: pB, width: 2 * F7.BORE, height: F - F7.FLOOR - pB, fill: which === "lift" ? pat.trapped : pat.oil, stroke: "none" }, sp);
      sp.setAttribute("data-top", String(pB)); sp.setAttribute("data-bottom", String(F - F7.FLOOR));
      // the check valve: a ball under the floor's hole; on its seat (touching the hole's edge) or pushed down off it
      const ck = part(VP, "check", svg), seatY = pB + Math.sqrt(F7.BALL * F7.BALL - F7.HOLE * F7.HOLE), by = which === "lift" ? seatY : seatY + F7.OFF;
      el("circle", { cx: X, cy: r2(by), r: F7.BALL, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, ck);
      ck.setAttribute("data-ball", String(r2(by))); ck.setAttribute("data-seat", String(r2(seatY))); ck.setAttribute("data-r", String(F7.BALL)); ck.setAttribute("data-hole", String(F7.HOLE));
      // the pushrod, its round end (radius SR, about SC) lying in the seat's dish
      const pr = part(VP, "pushrod", svg), prB = pT + SD;
      el("path", { d: `M${X - SR},14 L${X - SR},${SC[1]} A${SR},${SR} 0 0 0 ${X + SR},${SC[1]} L${X + SR},14`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, pr);
      pr.setAttribute("data-end", `${X},${SC[1]},${SR}`);
      el("path", { d: `M${X - 11},16 l5.5,-5 l5.5,6 l5.5,-6 l5.5,5`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.1 }, pr);
      pr.setAttribute("data-bottom", String(prB));
      // the oil's way in (filling only)
      if (which === "fill") {
        const ag = el("g", { "aria-hidden": "true", "data-r": "flow" }, svg);
        arrow(ag, bx1 + 8, PY, X + F7.PIN - 2, PY, { width: 1.6, head: 6 });
        arrow(ag, X + 6, PY + 6, X + 6, pB - 12, { width: 1.6, head: 6 });
        arrow(ag, X - 11, by + 2, X - 19, by + 14, { width: 1.4, head: 5 });
        arrow(ag, X + 11, by + 2, X + 19, by + 14, { width: 1.4, head: 5 });
      }
      // labels
      lab(svg, "pushrod", [X - 7, 40], 70, 44, "Pushrod", "end");
      lab(svg, "plunger", [X - F7.PW + 3, pT + 34], 70, F - 108, "Plunger", "end");
      lab(svg, "body", [X - F7.BW + 3, F - 78], 70, F - 72, ["Lifter", "body"], "end");
      lab(svg, "check", [X - F7.BALL + 1, by], 70, F - 34, ["Check", "valve"], "end");
      const cd = which === "lift" ? dirXY(noseDir(C, th) - 25, C.r0 + 4) : dirXY(noseDir(C, th), C.r0 + C.Lmax - 3);   // on the raised part
      lab(svg, "camLobe", [X + cd[0], cy + cd[1]], 70, cy + 34, ["Cam", "lobe"], "end");
      lab(svg, "oil", [bx1 + 6, PY], bx1 + 14, PY - 34, ["oil from the", "engine's", "lubrication", "system"], "start");
      if (which === "lift") lab(svg, "trapped", [X + 12, F - 28], bx1 + 14, F - 26, ["trapped oil:", "a solid link"], "start");
      attachLabels(svg, box, VP);
      host.dataset.hl = which;
      put(cap, which === "lift"
        ? "Lifting: the check valve (a ball here) is on its seat, so the oil under the plunger cannot get out. The trapped oil is a solid link: body, plunger and pushrod rise together."
        : "Filling: oil from the engine comes in through the side of the body and the plunger, pushes the check valve (a ball here) off its seat and fills the space under the plunger. The pushrod rests in the seat at the plunger's top: no gap anywhere.");
      keyBox(host, VP, ["camLobe", "body", "plunger", "check", "space", "trapped", "pushrod", "oil", "block"]);
    }
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-hl]"); if (b && host.contains(b)) render(b.dataset.hl); });
    render("fill");
  }

  /* --------------------------------------------------------------- F8 Which valves are closed? Cylinder 1 at TDC on compression */
  // Cylinder k places after cylinder 1 in the firing order is at theta_k = (-120 k) mod 720 crankshaft degrees after its own TDC on
  // compression. DOE timing on that count: intake open from 332 to 583, exhaust from 132 to 383 (open strictly between). An event at
  // count E is drawn at ((E - theta + 360) mod 720) - 360 degrees from cylinder 1's TDC on compression. Shown from -300 to +300 degrees.
  const V8 = { inOpen: 332, inClose: 583, exOpen: 132, exClose: 383, WIN: 300 };
  const mod720 = v => ((v % 720) + 720) % 720;
  const theta8 = (k, extra) => mod720(-120 * k + (extra || 0));
  function valveNow(theta, open, close) {
    const o = mod720(open), c = mod720(close), t = mod720(theta);
    const isOpen = o < c ? t > o && t < c : t > o || t < c;
    return isOpen ? { open: true } : { open: false, ago: mod720(theta - close), opensIn: mod720(open - theta) };
  }
  const nowText = v => v.open ? "open" : `closed ${v.ago}° ago, opens in ${v.opensIn}°`;
  const F8 = { X0: 46, X1: 318, TOP: 44, ROW: 34 };
  const f8x = d => F8.X0 + (d + V8.WIN) * (F8.X1 - F8.X0) / (2 * V8.WIN);
  function valvesClosed(host) {
    host.classList.add("fig", "fig-l8");
    host.innerHTML = `${seg("Crankshaft", [["nw", "0", "Now"], ["nw", "20", "Crank turned 20° too far"]])}
      <p class="l8-cap" aria-live="polite" data-r="cap"></p>
      <div class="l8-panels"><div class="l8-panel"><div class="fig-engine" data-r="svg"></div></div>
      <div class="l8-panel"><ul class="l8-legend" data-r="legend" aria-label="Key"></ul><table class="l8-table" data-r="table"><caption class="l8-note" style="caption-side: top; text-align: left">At the "now" line, crankshaft degrees</caption><thead><tr><th scope="col">Cylinder</th><th scope="col">Intake</th><th scope="col">Exhaust</th></tr></thead><tbody></tbody></table></div></div>
      <p class="l8-note">The army manual's example six with the DOE handbook's example timing on every cylinder. A valve's lash can be checked only with its lifter on the round part of the cam; how close to an opening or closing is too close, and which valves to check at which position, come from the engine's manual.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`), cap = R("cap");
    const lg = R("legend");
    [["hlines", {}, "intake open (solid outline)"], ["dots", { dash: "5 3" }, "exhaust open (dashed outline)"], ["cross", {}, "valve overlap: both open, around that cylinder's TDC between its exhaust and intake strokes"], [null, { line: true, width: 2.2 }, "now: where the crankshaft is (0° is cylinder 1 at TDC on its compression stroke)"]].forEach(([k, o, t]) => { const l = h("li"); l.appendChild(swatch(k, o)); l.appendChild(h("span", {}, t)); lg.appendChild(l); });
    // the bars do not move: only the "now" line does
    const svg = el("svg", { viewBox: "0 0 330 312", role: "group", "aria-label": "Six rows, one per cylinder in the firing order 1, 5, 3, 6, 2, 4, against crankshaft degrees, 0 where cylinder 1 is at TDC on its compression stroke. In each row, bars show when the intake valve (solid outline) and the exhaust valve (dashed outline) are open. Each row is the row above shifted 120 degrees to the right. A vertical line marks where the crankshaft is now: at 0, or at 20 with the crank turned 20 degrees too far." }, R("svg"));
    const pat = patterns(svg);
    const BOT = F8.TOP + 6 * F8.ROW;
    el("line", { x1: F8.X0, y1: BOT, x2: F8.X1, y2: BOT, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
    [-240, -120, 0, 120, 240].forEach(d => { const x = f8x(d); el("line", { x1: x, y1: BOT, x2: x, y2: BOT + 5, stroke: "var(--ink)", "stroke-width": 1 }, svg); T(svg, x, BOT + 20, `${d > 0 ? "+" : ""}${d}°`, 12, { "text-anchor": "middle" }); });
    T(svg, (F8.X0 + F8.X1) / 2, BOT + 38, "crankshaft degrees", 12, { "text-anchor": "middle" });
    T(svg, (F8.X0 + F8.X1) / 2, BOT + 55, "(0°: cylinder 1 at TDC on compression)", 12, { "text-anchor": "middle" });
    const fo = part(VP, "firing", svg);
    T(fo, 6, F8.TOP - 22, "Firing order", 12);
    arrow(fo, 18, F8.TOP - 14, 18, F8.TOP + 6 * F8.ROW - 8, { width: 1, head: 5 });
    const bars = { in: part(VP, "inBar", svg), ex: part(VP, "exBar", svg) }, ovG = part(VP, "overlap", svg);
    const drawn = [];
    SIX.forEach((cyl, k) => {
      const y = F8.TOP + k * F8.ROW, th = theta8(k);
      T(svg, 36, y + 22, String(cyl), 14, { "text-anchor": "middle", "data-row": String(cyl) });
      el("line", { x1: F8.X0, y1: y + F8.ROW, x2: F8.X1, y2: y + F8.ROW, stroke: "var(--ink)", "stroke-width": 0.5, "stroke-dasharray": "1 3" }, svg);
      // the overlap: where this row's intake and exhaust are both open, a cross-hatched band between its two bars
      { const so = mod720(V8.inOpen - th + 360) - 360, len = V8.exClose - V8.inOpen;
        [so - 720, so, so + 720].forEach(a => {
          const lo = Math.max(a, -V8.WIN), hi = Math.min(a + len, V8.WIN);
          if (hi <= lo) return;
          el("rect", { x: r2(f8x(lo)), y: y + 13, width: r2(f8x(hi) - f8x(lo)), height: 8, fill: pat.cross, stroke: "var(--ink)", "stroke-width": 0.9, "data-cyl": String(cyl), "data-from": String(a), "data-to": String(a + len) }, ovG);
          drawn.push([cyl, "overlap", a, a + len]);
        }); }
      [["in", V8.inOpen, V8.inClose, y + 3, pat.hlines, null], ["ex", V8.exOpen, V8.exClose, y + 21, pat.dots, "5 3"]].forEach(([kind, o, c, by, fill, dash]) => {
        const s = mod720(o - th + 360) - 360, len = c - o;
        [s - 720, s, s + 720].forEach(a => {
          const lo = Math.max(a, -V8.WIN), hi = Math.min(a + len, V8.WIN);
          if (hi <= lo) return;
          el("rect", Object.assign({ x: r2(f8x(lo)), y: by, width: r2(f8x(hi) - f8x(lo)), height: 10, fill, stroke: "var(--ink)", "stroke-width": 1.3, "data-cyl": String(cyl), "data-from": String(a), "data-to": String(a + len) }, dash ? { "stroke-dasharray": dash } : {}), bars[kind]);
          drawn.push([cyl, kind, a, a + len]);
        });
      });
    });
    const nowG = part(VP, "now", svg);
    const nowLine = el("line", { y1: F8.TOP - 8, y2: BOT, stroke: "var(--ink)", "stroke-width": 2.2 }, nowG);
    const nowT = T(nowG, 0, F8.TOP - 12, "now", 13, { "text-anchor": "middle" });
    attachLabels(svg, R("svg"), VP);
    host.l8bars = drawn;
    function render(extra) {
      setPressed(host, "nw", extra);
      const x = f8x(+extra);
      nowLine.setAttribute("x1", r2(x)); nowLine.setAttribute("x2", r2(x)); nowT.setAttribute("x", r2(x));
      nowG.setAttribute("data-at", String(extra));
      const tb = R("table").querySelector("tbody"); tb.textContent = "";
      SIX.forEach((cyl, k) => {
        const th = theta8(k, +extra), i = valveNow(th, V8.inOpen, V8.inClose), e = valveNow(th, V8.exOpen, V8.exClose);
        const tr = h("tr", { "data-cyl": String(cyl) });
        tr.appendChild(h("th", { scope: "row" }, String(cyl))); tr.appendChild(h("td", {}, nowText(i))); tr.appendChild(h("td", {}, nowText(e)));
        tb.appendChild(tr);
      });
      host.dataset.extra = String(extra);
      put(cap, +extra
        ? "The crank turned 20° too far: every cylinder's position (crank degrees after its own TDC on the compression stroke) grows by 20. Each closed valve's last closing is 20° further back and its next opening 20° nearer."
        : "Now: cylinder 1 at TDC on its compression stroke. For each valve, open, or how long ago it finished closing and how soon it next begins to open.");
      keyBox(host, VP, ["now", "firing", "inBar", "exBar", "overlap"]);
    }
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-nw]"); if (b && host.contains(b)) render(b.dataset.nw); });
    render("0");
  }

  K.register("cam-lift", camLift);
  K.register("rocker-lever", rockerLever);
  K.register("spring-speed", springSpeed);
  K.register("timing-circle", timingCircle);
  K.register("two-lobes", twoLobes);
  K.register("lash-lift", lashLift);
  K.register("hydraulic-lifter", hydraulic);
  K.register("valves-closed", valvesClosed);

  window.L08Model = { valveGeom, headGeom, VG, G, lift, camOutline, noseDir, C1, F1, CH1, rockerAt, R2, R2G, K2, C2, valveLiftText, F3, f3Rise,
    T4, timing, T5, lobes, C5, F6, P6, V6, f6open, F7, V8, theta8, valveNow, SIX };
})();
