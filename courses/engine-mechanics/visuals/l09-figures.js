/* Figures for L09 (how a gasoline engine differs: spark, throttle, knock and spark timing). Uses FigureKit (figure-kit.js).
   fuel-meets-air: one cylinder on its intake stroke with its intake path, in three states: carburetor, port fuel injection, diesel.
   flame-travels: the same combustion chamber in four panels, from the spark to the flame front reaching the far wall.
   throttle-or-fuel: a gasoline engine (left) and a diesel (right) at the end of the intake stroke, at idle, part load and full load.
   pumping-work: pressure against cylinder volume for the exhaust and intake strokes of the ideal cycle, at two intake pressures.
   knock-preignition: the chamber of flame-travels in three panels: normal burning, knock and preignition.
   burn-fraction: the share of the mixture burned against crank angle (Heywood's S-shaped formula), with a slider for the spark.
   spark-best: cylinder pressure against crank angle for a spark too early, best and too late, and torque against spark advance.
   compression-efficiency: the ideal-cycle efficiency against compression ratio.
   Live captions (aria-live) change only when the state they describe changes. Every number a figure shows comes from the
   arithmetic written in this file; tools/test_fig_l09.py recomputes it in Python, and checks the physical facts of each drawing
   from the coordinates the drawing itself carries.
   Parts are told apart by shape, outline and pattern, never by colour: the page draws figures inverted in the dark theme. Fuel and
   air mixed is dotted, air alone is plain, burned gas has lines across, cut metal has slanted lines.
   Every valve drawn here uses FIG-L07's valve-and-seat geometry (valveGeom, headGeom), copied below without change; the test
   checks that the copy gives the same shapes as the original for the same inputs. */
(function () {
  "use strict";
  const K = window.FigureKit;
  if (!K) return;
  const { el, h, part, attachLabels, partsKey, oneMove } = K;
  // A move closes any label tip left pinned in its figure, so the tip does not cover what moves: a click on the drawing
  // itself, off every part, is how attachLabels unpins.
  const closeTips = host => host.querySelectorAll("svg").forEach(s => { if (!s.closest(".fig-move")) s.dispatchEvent(new MouseEvent("click")); });
  const rad = d => d * Math.PI / 180;
  const MONO = { "font-family": "var(--mono)", fill: "var(--ink)" };
  let UID = 0;
  (function addStyle() {
    if (document.getElementById("l09-figures-css")) return;
    const s = document.createElement("style");
    s.id = "l09-figures-css";
    s.textContent = `
.fig.fig-l9 { display: block; }
.l9-panels { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 18px; align-items: start; }
.l9-panel { min-width: 0; }
.l9-panel svg { width: 100%; height: auto; display: block; max-height: none; max-width: 460px; }
.l9-panel h4 { margin: 0 0 4px; font-family: var(--display); font-size: 17px; font-weight: 600; }
.l9-panel .l9-pcap { margin: 4px 0 0; font-size: 14px; line-height: 1.4; }
.l9-btns { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 0; align-items: center; }
.l9-btns button { min-height: 28px; }
.l9-btns button[aria-pressed="true"] { background: var(--ink); color: var(--panel); border-color: var(--ink); }
.l9-btns .l9-lab { font-size: 14px; color: var(--muted); margin-right: 2px; }
.l9-cap { margin: 8px 0 0; font-size: 14px; line-height: 1.4; min-height: 2.8em; border-left: 3px solid var(--brass); padding-left: 10px; }
.l9-said { display: grid; }
.l9-said > p { grid-area: 1 / 1; }
.l9-said > p[aria-hidden="true"] { visibility: hidden; }
.l9-note { margin: 6px 0 0; font-size: 13px; line-height: 1.45; color: var(--muted); }
.l9-read { font-family: var(--mono); font-size: 14px; line-height: 1.6; margin: 8px 0 0; display: flex; flex-wrap: wrap; gap: 0 18px; }
.l9-slide { display: grid; gap: 4px; margin-top: 10px; font-family: var(--mono); font-size: 13px; color: var(--muted); }
.l9-slide input { width: 100%; margin: 0; box-sizing: border-box; accent-color: var(--brass); min-height: 28px; }
.l9-keybox { margin-top: 10px; }
.l9-keybox summary { cursor: pointer; font-size: 14px; min-height: 24px; }
.l9-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; margin: 8px 0 0; padding: 0; list-style: none; font-size: 13px; }
.l9-legend li { display: flex; align-items: center; gap: 6px; }
.l9-legend svg { flex: none; width: 48px; height: 26px; }
`;
    (document.head || document.documentElement).appendChild(s);
  })();

  const CHW = 7.56;       // the width of one character of the drawn words (monospace, 12.6 units), for placing leaders
  const FS = 12.6;        // every drawn word is at least this many drawing units: over 11 px on a 390 px phone
  const T = (parent, x, y, s, size, extra) => {
    const t = el("text", Object.assign({ x, y, "font-size": Math.max(size || FS, FS) }, MONO, extra || {}), parent);
    t.textContent = s; return t;
  };
  const r2 = v => Math.round(v * 100) / 100;
  const pts = a => a.map(p => p.map(r2).join(",")).join(" ");
  const mirror = a => a.map(([x, y]) => [-x, y]);
  const put = (box, text) => { if (box.textContent !== text) box.textContent = text; };
  const trim1 = v => { const s = (Math.round(v * 10) / 10).toFixed(1); return s.endsWith(".0") ? s.slice(0, -2) : s; };

  // Patterns, drawn as dots and lines (never shades): one set per drawing, ids unique on the page.
  // dots: fuel and air mixed (spacing sets how much mixture is in the space); hlines: burned gas; metal: cut metal.
  const MIX = { full: 5, part: 7, idle: 10 };            // the dots' spacing: the closer, the more mixture in the same space
  function patterns(svg) {
    const id = "l9p" + (++UID), defs = el("defs", {}, svg);
    const line = (p, x1, y1, x2, y2, w) => el("line", { x1, y1, x2, y2, stroke: "var(--ink)", "stroke-width": w || 1 }, p);
    const mk = (name, w, hgt, rot, draw) => { const p = el("pattern", { id: `${id}-${name}`, width: w, height: hgt, patternUnits: "userSpaceOnUse", patternTransform: `rotate(${rot})` }, defs); draw(p); };
    mk("metal", 6, 6, 45, p => line(p, 0, 0, 6, 0, 1));
    mk("burned", 4.5, 4.5, 0, p => line(p, 0, 2.25, 4.5, 2.25, 0.9));
    mk("band", 9, 9, 0, p => line(p, 4.5, 0, 4.5, 9, 0.7));
    for (const [k, sp] of Object.entries(MIX)) mk("mix-" + k, sp, sp, 0, p => el("circle", { cx: sp / 2, cy: sp / 2, r: 0.95, fill: "var(--ink)" }, p));
    const u = n => `url(#${id}-${n})`;
    return { id, metal: u("metal"), burned: u("burned"), band: u("band"), mix: u("mix-full"), mixPart: u("mix-part"), mixIdle: u("mix-idle"), mixOf: k => u("mix-" + k) };
  }
  // A small drawn swatch for a legend. kind: "mix", "air", "burned", "metal", or a line sample { line: true, dash, width }.
  function swatch(kind, o) {
    o = o || {};
    const svg = el("svg", { viewBox: "0 0 48 26", "aria-hidden": "true", focusable: "false" });
    if (o.line) { el("line", Object.assign({ x1: 3, y1: 13, x2: 45, y2: 13, stroke: "var(--ink)", "stroke-width": o.width || 1.5, "stroke-linecap": "round" }, o.dash ? { "stroke-dasharray": o.dash } : {}), svg); return svg; }
    const p = patterns(svg);
    const fill = { mix: p.mix, air: "var(--panel)", burned: p.burned, metal: p.metal, band: p.band }[kind];
    el("rect", { x: 2, y: 2, width: 44, height: 22, fill: "var(--panel)", stroke: "none" }, svg);
    el("rect", { x: 2, y: 2, width: 44, height: 22, fill, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
    return svg;
  }
  function legend(host, items) {
    const ul = h("ul", { class: "l9-legend", "data-r": "legend" });
    items.forEach(([kind, text, o]) => { const li = h("li"); li.appendChild(swatch(kind, o)); li.appendChild(h("span", {}, "")).textContent = text; ul.appendChild(li); });
    host.appendChild(ul);
    return ul;
  }
  function arrow(parent, x1, y1, x2, y2, o) {
    o = o || {};
    const w = o.width || 1.5, len = Math.hypot(x2 - x1, y2 - y1), g = el("g", {}, parent);
    if (len < 0.5) return g;
    const ux = (x2 - x1) / len, uy = (y2 - y1) / len, hl = Math.min(o.head || 7, len * 0.6), hw = hl * 0.45;
    const bx = x2 - ux * hl, by = y2 - uy * hl;
    el("line", Object.assign({ x1: r2(x1), y1: r2(y1), x2: r2(bx + ux * 0.5), y2: r2(by + uy * 0.5), stroke: "var(--ink)", "stroke-width": w }, o.dash ? { "stroke-dasharray": o.dash } : {}), g);
    el("polygon", { points: pts([[x2, y2], [bx - uy * hw, by + ux * hw], [bx + uy * hw, by - ux * hw]]), fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1 }, g);
    g.setAttribute("data-from", `${r2(x1)},${r2(y1)}`); g.setAttribute("data-to", `${r2(x2)},${r2(y2)}`);
    return g;
  }
  // A hollow (outline) arrow, for "moving", as against the solid arrow of a flow.
  function hollowArrow(parent, x1, y1, x2, y2, wdt) {
    const len = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / len, uy = (y2 - y1) / len, nx = -uy, ny = ux, sw = wdt || 4, hl = 10, hw = 8;
    const bx = x2 - ux * hl, by = y2 - uy * hl;
    const P = [[x1 + nx * sw, y1 + ny * sw], [bx + nx * sw, by + ny * sw], [bx + nx * hw, by + ny * hw], [x2, y2], [bx - nx * hw, by - ny * hw], [bx - nx * sw, by - ny * sw], [x1 - nx * sw, y1 - ny * sw]];
    const e = el("polygon", { points: pts(P), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, parent);
    e.setAttribute("data-dir", y2 > y1 ? "down" : "up");
    return e;
  }
  // A label with a dot on the part and a leader to the text, hidden from screen readers (the part itself is announced).
  // lines: one string or an array. anchor "start": text to the right of (tx, ty); "end": to the left; "middle": centred.
  function lab(svg, key, dot, tx, ty, lines, anchor) {
    const g = el("g", { "data-part": key, class: "fig-part l9-lab", "aria-hidden": "true" }, svg);
    const L = el("line", { stroke: "var(--ink)", "stroke-width": 0.9, "stroke-dasharray": "2 2", class: "l9-leader" }, g);
    const C = el("circle", { r: 2.4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1, class: "l9-dot" }, g);
    const t = T(g, tx, ty, "", 12);
    const an = anchor || "start", arr = Array.isArray(lines) ? lines : [lines];
    t.setAttribute("text-anchor", an);
    arr.forEach((s, i) => { const sp = el("tspan", { x: r2(tx), dy: i ? 14 : 0 }, t); sp.textContent = s; });
    const n = arr.length, wd = Math.max(...arr.map(w => w.length)) * CHW;
    const x0 = (an === "start" ? tx : an === "end" ? tx - wd : tx - wd / 2) - 3, x1 = x0 + wd + 6, y0 = ty - 12, y1 = ty + (n - 1) * 14 + 4;
    let lx = Math.max(x0, Math.min(x1, dot[0])), ly = Math.max(y0, Math.min(y1, dot[1]));
    if (lx > x0 && lx < x1 && ly > y0 && ly < y1) { const c = [[x0 - dot[0], 0], [x1 - dot[0], 0], [0, y0 - dot[1]], [0, y1 - dot[1]]].sort((p, q) => Math.hypot(...p) - Math.hypot(...q))[0]; lx = dot[0] + c[0]; ly = dot[1] + c[1]; }
    L.setAttribute("x1", r2(dot[0])); L.setAttribute("y1", r2(dot[1])); L.setAttribute("x2", r2(lx)); L.setAttribute("y2", r2(ly));
    C.setAttribute("cx", r2(dot[0])); C.setAttribute("cy", r2(dot[1]));
    g.setAttribute("data-dot", `${r2(dot[0])},${r2(dot[1])}`);
    return g;
  }
  // A control row of buttons that each set one value (aria-pressed shows which is on).
  const seg = (label, key, items) => `<div class="l9-btns" role="group" aria-label="${label}"><span class="l9-lab">${label}:</span>${items.map(([v, text]) => `<button type="button" data-${key}="${v}" aria-pressed="false">${text}</button>`).join("")}</div>`;
  const setPressed = (root, attr, value) => root.querySelectorAll(`[data-${attr}]`).forEach(b => { if (b.tagName === "BUTTON") b.setAttribute("aria-pressed", String(b.dataset[attr] === String(value))); });
  // The list of the parts drawn, under a figure: one entry for each part in the figure's drawings as they are now, in the order given.
  function keyBox(host, table, order) {
    const old = host.querySelector(":scope > .l9-keybox");
    const open = !!(old && old.open);
    if (old) old.remove();
    const box = h("details", { class: "l9-keybox" });
    box.appendChild(h("summary", {}, "List of the parts drawn, with what each does"));
    host.appendChild(box);
    const drawn = new Set([...host.querySelectorAll("svg [data-part]")].map(n => n.dataset.part)), keys = order.filter(k => drawn.has(k) && table[k]);
    box.dataset.parts = keys.join(" ");
    partsKey(box, table, keys);
    box.open = open;
    return box;
  }

  /* --------------------------------------------------------------------------- the valve and its seat (copied from FIG-L07) */
  // G, VG, SEAT_DECK, THROAT, valveGeom and headGeom are FIG-L07's (visuals/l07-figures.js), unchanged. Valve units: the valve's
  // axis is x = 0, y grows downward, the head's lower face (the fire deck) is y = 0; the valve opens by moving down (lift > 0).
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
  const CONE = headGeom(false).cone;     // the seat's slope at the fire deck and at the throat, in valve units (right side)

  // A valve drawn from that one geometry, its axis at screen point (x, y) (the fire deck there), scaled by sc, moved down by lift
  // (valve units). The drawn group carries the transform and the lift so the test can rebuild it.
  const STEMTOP = -200;
  function valveAt(parent, key, VP, x, y, sc, lift, stemTop) {
    const g = part(VP, key, parent), top = stemTop || STEMTOP;
    const t = el("g", { transform: `translate(${r2(x)} ${r2(y)}) scale(${sc})` }, g);
    const V = valveGeom({ lift, stemTop: top });
    el("polygon", { points: pts(V.outline), "data-vg": "outline", fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 / sc, "stroke-linejoin": "round" }, t);
    el("polygon", { points: pts(V.head), "data-vg": "head", fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 / sc, "stroke-linejoin": "round" }, t);
    [1, -1].forEach(sg => el("polygon", { points: pts(V.face.map(([px, py]) => [sg * px, py])), "data-vg": "face", fill: "var(--ink)", stroke: "none" }, t));
    g.dataset.axis = `${r2(x)},${r2(y)}`; g.dataset.scale = String(sc); g.dataset.lift = String(lift); g.dataset.stemTop = String(top);
    return g;
  }

  /* --------------------------------------------------------------------------------------------- parts and what they do */
  const VP = {
    air: ["Air only", "Air with no fuel in it, drawn plain."],
    mixture: ["Fuel and air mixed", "Fuel already spread through the air, drawn as dots. The closer the dots, the more mixture in the same space."],
    airIn: ["Air in", "Air from outside, drawn into the engine on the intake stroke."],
    carburetor: ["Carburetor", "A device in the intake that mixes fuel into the air flowing through it, here above the throttle, and delivers the mixture to the intake manifold. How it measures the fuel is not drawn."],
    fuelIn: ["Fuel", "Fuel coming to the carburetor or the injector."],
    throttle: ["Throttle", "A round plate that tilts on a shaft across the intake. Tilted toward closed, it narrows the way in and lets less through; wide open, it stands edge-on to the flow."],
    noThrottle: ["No throttle", "The diesel's intake has no throttle plate. This one, with no turbocharger, takes in about the same air at every load."],
    manifold: ["Intake manifold", "The passage that carries the air, or the mixture, from the carburetor or throttle to the cylinder's intake port."],
    port: ["Intake port", "The passage in the cylinder head that leads to the intake valve."],
    exPort: ["Exhaust port", "The passage in the cylinder head that leads away from the exhaust valve."],
    portInjector: ["Injector", "Port fuel injection: an injector for each cylinder sprays fuel into the air in that cylinder's intake port, near the intake valve, on its way in."],
    spray: ["Fuel spray", "The injector's spray of fuel into the air in the intake port."],
    dieselInjector: ["Injector", "The diesel's injector, in the cylinder head, pointing into the combustion chamber. Drawn closed here: the diesel sprays its fuel into the cylinder near the end of the compression stroke."],
    dieselSpray: ["Fuel per cycle", "How much fuel the diesel injects each cycle, drawn as the size of its spray (dashed: it comes near the end of the compression stroke, not on the intake stroke)."],
    plug: ["Spark plug", "Screwed into the cylinder head, with two electrodes inside the combustion chamber and a small gap between them. A spark jumps the gap and lights the mixture."],
    intakeValve: ["Intake valve", "Opens by moving down into the cylinder and lets the charge in: fuel and air mixed in these gasoline engines, air alone in a diesel."],
    exhaustValve: ["Exhaust valve", "Lets the burned gas out on the exhaust stroke. Closed here: its head sits on its seat."],
    head: ["Cylinder head", "The casting on top of the cylinder, cut through. It holds the valves and the spark plug or injector, and has the ports in it."],
    wall: ["Cylinder wall", "The wall of the cylinder the piston slides in, cut through."],
    chamber: ["Combustion chamber", "The space above the piston and below the cylinder head and the closed valves, where the mixture burns."],
    piston: ["Piston", "Slides in the cylinder. The arrow shows which way it is moving."],
    cylinder: ["Cylinder", "The space above the piston. On the intake stroke it fills with what comes in through the intake valve."],
    // the burn
    spark: ["Spark", "The spark jumping the plug's gap."],
    front: ["Flame front", "The thin edge of the flame where the burning is taking place, with burned gas behind it and unburned mixture ahead of it."],
    burned: ["Burned gas", "Gas the flame has already passed through, drawn with lines across."],
    unburned: ["Unburned mixture", "Mixture the flame has not reached yet, drawn as dots."],
    selfLit: ["Lights by itself", "A part of the unburned mixture ahead of the flame that lights by itself, before the flame reaches it: knock."],
    hotSpot: ["Hot spot", "Here an overheated exhaust valve head, which lights the mixture before the spark fires: preignition."],
    strip: ["Crank angle", "Crank degrees before and after TDC on the compression stroke, along the strip."],
    tdcMark: ["TDC", "Top dead center at the end of the compression stroke."],
    sparkMark: ["Spark", "The crank position at which the spark fires."],
    nowMark: ["Now", "The crank position at the moment drawn above."],
    startMark: ["Burning starts", "The crank position at which burning started."],
    // pumping work
    exhaustLine: ["Exhaust stroke", "The piston pushes the burned gas out against the exhaust pressure, from the largest volume to the smallest."],
    intakeLine: ["Intake stroke", "The piston pulls the charge in against the pressure in the intake, from the smallest volume to the largest."],
    pumpArea: ["Pumping work", "The area between the two lines: pressure difference times swept volume. Work the crankshaft does on the gas every cycle."],
    swept: ["Swept volume", "The volume the piston sweeps between TDC and BDC: 0.5 L in the lesson's worked example."],
    // burn fraction
    burnCurve: ["Share burned", "How much of the mixture has burned, from the spark on, at each crank angle (the textbook's S-shaped formula)."],
    risingBand: ["Piston still rising", "Before TDC the piston is still coming up on the compression stroke."],
    downBand: ["Piston going down", "After TDC the piston is going down on the power stroke."],
    sparkLine: ["Spark", "Where the spark fires, as set by the slider."],
    atTdc: ["Burned before TDC", "The share of the mixture already burned when the piston reaches TDC."],
    halfPt: ["Half burned", "The crank angle at which half of the mixture has burned."],
    // spark timing
    motored: ["No burning", "The pressure from squeezing and then letting the gas expand again, with no burning: the thin line."],
    early: ["Spark too early", "Dashed. The pressure rises steeply while the piston is still coming up and peaks close to TDC."],
    best: ["Best timing", "The thick line. The pressure peaks some degrees after TDC."],
    late: ["Spark too late", "Dotted. The pressure peaks late and lower, with the piston well on its way down."],
    sparks: ["Spark", "Where each curve's spark fires: a circle on the curve."],
    torque: ["Torque", "The engine's torque against spark advance, at one speed and load: a broad, flat top at the best timing, falling on both sides."],
    bestMark: ["Best timing", "The spark advance that gives the most torque."],
    peakMark: ["Peak pressure", "Where the best timing's pressure peaks: about 16 degrees after TDC in the textbook's rule."],
    // efficiency
    effCurve: ["Ideal efficiency", "The share of the fuel's heat that becomes work in the ideal cycle: 1 − 1 ÷ r^0.3, with gamma = 1.3."],
    pt8: ["Compression ratio 8", "Worked example \"what a higher compression ratio buys\": 0.464."],
    pt10: ["Compression ratio 10", "Worked example \"what a higher compression ratio buys\": 0.499."],
    pt16: ["Compression ratio 16", "Worked example \"what a higher compression ratio buys\": 0.565."],
    gasBand: ["Gasoline engines", "Compression ratios of about 8 to 12 (the textbook, 1988)."],
    dieselBand: ["Diesels", "Compression ratios of about 12 to 24 (the textbook, 1988)."],
    realNote: ["Real engines", "In the engine data the textbook shows, the efficiency gains little more above a ratio of about 14."],
    axisBreak: ["Axis cut", "The torque axis is cut here: it does not start at zero, so the falls on each side of the best timing look larger than they are."],
  };
  // "Less power" draws both pistons at BDC, with no arrow: its own words for the piston.
  const VP3 = Object.assign({}, VP, { piston: ["Piston", "Slides in the cylinder. Drawn at BDC, the bottom of its stroke: the intake stroke has just ended, and the piston will come back up on the compression stroke."] });

  /* ------------------------------------------------------------------------- one cylinder with its intake (F1 and F3) */
  // Local units: the cylinder's axis x = 0, the head's lower face (the fire deck) y = 0, y down; the bore 200 across. P maps to the
  // screen. A general example, not any engine's parts: the sizes are for the picture.
  const CY = { X: 200, Y: 262, k: 0.62, vs: 0.6, IN: -50, EX: 14, BORE: 100, WALL: 16, HL: -116, HR: 130, HTOP: -92, CLR: 6, A: 100, ROD: 3.5, PH: 60, BOT: 300 };
  const P1 = (x, y) => [CY.X + x * CY.k, CY.Y + y * CY.k];
  // the piston's crown below the fire deck at crank angle th (degrees from TDC): clearance + the slider-crank's drop
  const drop = (th, a, R) => { const t = rad(th); return a * (1 - Math.cos(t)) + a * R - Math.sqrt((a * R) ** 2 - (a * Math.sin(t)) ** 2); };
  const crown1 = th => CY.CLR + drop(th, CY.A, CY.ROD);
  // the intake path on the screen: the tube that the air comes down, the throttle in it, the manifold to the head's face
  const PATH = { TX0: 40, TX1: 76, TOP: 28, INLET: 88, THR: 150, MTOP: P1(0, -70)[1], MBOT: P1(0, -34)[1], FACE: P1(CY.HL, 0)[0], PLATE: 35 };
  const TCX = (PATH.TX0 + PATH.TX1) / 2;
  // the plug and the diesel injector share one hole, on the axis u from the gap point (70, 6), 25 degrees from upright
  const PLUG = { G: [70, 6], ang: 25 };
  const along = (o, t, s) => { const a = rad(o.ang), u = [Math.sin(a), -Math.cos(a)], n = [Math.cos(a), Math.sin(a)]; return [o.G[0] + u[0] * t + n[0] * s, o.G[1] + u[1] * t + n[1] * s]; };
  const strip = (o, t0, t1, hw) => [along(o, t0, -hw), along(o, t1, -hw), along(o, t1, hw), along(o, t0, hw)];
  // the port injector: its tip in the port's roof, pointing at the intake valve's throat
  const PINJ = { tip: [-92, -68], aim: [-50, -20] };
  const pinjDir = (() => { const d = [PINJ.aim[0] - PINJ.tip[0], PINJ.aim[1] - PINJ.tip[1]], l = Math.hypot(...d); return [d[0] / l, d[1] / l]; })();
  // Throttle angle from closed (plate across the tube, 0) to wide open (edge-on to the flow, 90).
  const THROTTLE = { idle: 8, part: 40, full: 90, f1: 50 };
  function throttlePlate(th) {
    const a = rad(th), hl = PATH.PLATE / 2;
    return [[TCX - hl * Math.cos(a), PATH.THR - hl * Math.sin(a)], [TCX + hl * Math.cos(a), PATH.THR + hl * Math.sin(a)]];
  }
  // The regions of the intake path and the cylinder, in the order the charge passes them, each with its screen polygon.
  function intakeRegions(o) {
    const L = v => v.map(p => P1(...p));
    const t = PATH, ex = CY.vs * THROAT, ed = CY.vs * SEAT_DECK, ey = CY.vs * VG.THROAT_Y, ix = CY.IN, cr = crown1(o.crank);
    const R = [];
    R.push(["A", [[t.TX0, t.TOP], [t.TX1, t.TOP], [t.TX1, t.INLET], [t.TX0, t.INLET]], 0]);
    R.push(["B", [[t.TX0, t.INLET], [t.TX1, t.INLET], [t.TX1, t.THR], [t.TX0, t.THR]], t.INLET - t.TOP]);
    R.push(["C", [[t.TX0, t.THR], [t.TX1, t.THR], [t.TX1, t.MTOP], [t.FACE, t.MTOP], [t.FACE, t.MBOT], [t.TX0, t.MBOT]], t.THR - t.TOP]);
    const sD = t.MBOT - t.TOP + (t.FACE - TCX);
    R.push(["D", L([[CY.HL, -70], [PINJ.tip[0], -70], [PINJ.tip[0], -34], [CY.HL, -34]]), sD]);
    R.push(["E", L([[PINJ.tip[0], -70], [-58, -70], [-40, -62], [ix + ex, -30], [ix + ex, ey], [ix + ed, 0], [ix - ed, 0], [ix - ex, ey], [ix - ex, -26], [-72, -34], [PINJ.tip[0], -34]]),
      sD + (PINJ.tip[0] - CY.HL) * CY.k]);
    R.push(["F", L([[-CY.BORE, 0], [CY.BORE, 0], [CY.BORE, cr], [-CY.BORE, cr]]), sD + (ix - CY.HL) * CY.k + 70 * CY.k]);
    return R;
  }
  // which regions hold mixture: the carburetor's from the fuel inlet on, port injection's from the injector's tip on, none in a diesel
  const MIXED = { carb: ["B", "C", "D", "E", "F"], port: ["E", "F"], diesel: [] };
  // Draws the cylinder, head and intake path into svg. o: { fuel: "carb" | "port" | "diesel", crank, lift (local units),
  // throttle (degrees from closed, ignored for a diesel), density: one of MIX's keys for the mixture after the throttle, spray: size or 0 }
  function cylinder(svg, pat, o) {
    const g = el("g", { "data-fuel": o.fuel }, svg), L = v => v.map(p => P1(...p));
    const cr = crown1(o.crank);
    // ---- what fills each region (drawn first, under the metal's edges)
    const fills = el("g", { "data-r": "regions" }, g);
    const mixed = new Set(MIXED[o.fuel]);
    intakeRegions(o).forEach(([name, poly, s]) => {
      const isMix = mixed.has(name), dens = isMix ? (name === "B" ? "full" : o.density || "full") : null;
      const key = name === "F" ? "cylinder" : name === "D" || name === "E" ? "port" : name === "A" ? "airIn" : "manifold";
      const pg = part(VP, isMix ? "mixture" : "air", fills);
      el("polygon", { points: pts(poly), fill: "var(--panel)", stroke: "none" }, pg);
      const p = el("polygon", { points: pts(poly), fill: isMix ? pat.mixOf(dens) : "var(--panel)", stroke: "none", "data-region": name, "data-fill": isMix ? "mixture" : "air", "data-density": isMix ? String(MIX[dens]) : "", "data-s": String(r2(s)), "data-key": key }, pg);
      p.dataset.poly = pts(poly);
    });
    // ---- the cylinder walls (cut) and the piston
    const wl = part(VP, "wall", g);
    [[-CY.BORE - CY.WALL, -CY.BORE], [CY.BORE, CY.BORE + CY.WALL]].forEach(([a, b]) => {
      const q = L([[a, 0], [b, 0], [b, CY.BOT], [a, CY.BOT]]);
      el("polygon", { points: pts(q), fill: "var(--panel)", stroke: "none" }, wl);
      el("polygon", { points: pts(q), fill: pat.metal, stroke: "var(--ink)", "stroke-width": 1.3 }, wl);
    });
    const pi = part(VP, "piston", g);
    const pin = P1(0, cr + 38), rodA = Math.asin(Math.sin(rad(o.crank)) / CY.ROD), rl = (CY.BOT + 10 - cr - 38) / Math.cos(rodA);
    const rodEnd = P1(-Math.sin(rodA) * rl, CY.BOT + 10);
    [-7, 7].forEach(dx => el("line", { x1: r2(pin[0] + dx * CY.k), y1: r2(pin[1]), x2: r2(rodEnd[0] + dx * CY.k), y2: r2(Math.min(rodEnd[1], P1(0, CY.BOT)[1])), stroke: "var(--ink)", "stroke-width": 1.4 }, pi));
    el("polygon", { points: pts(L([[-98, cr], [98, cr], [98, cr + CY.PH], [-98, cr + CY.PH]])), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "data-crown": String(r2(P1(0, cr)[1])) }, pi);
    [8, 15, 22].forEach(d => el("line", { x1: r2(P1(-98, 0)[0]), x2: r2(P1(98, 0)[0]), y1: r2(P1(0, cr + d)[1]), y2: r2(P1(0, cr + d)[1]), stroke: "var(--ink)", "stroke-width": 0.9 }, pi));
    el("circle", { cx: r2(pin[0]), cy: r2(pin[1]), r: r2(9 * CY.k), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.3 }, pi);
    pi.dataset.crown = String(r2(P1(0, cr)[1])); pi.dataset.crank = String(o.crank);
    // ---- the head: cut metal, with the ports, the seats and the plug's hole cut out of it
    const hd = part(VP, "head", g);
    const box = L([[CY.HL, CY.HTOP], [CY.HR, CY.HTOP], [CY.HR, 0], [CY.HL, 0]]);
    el("polygon", { points: pts(box), fill: "var(--panel)", stroke: "none" }, hd);
    el("polygon", { points: pts(box), fill: pat.metal, stroke: "none" }, hd);
    const ex = CY.vs * THROAT, ed = CY.vs * SEAT_DECK, ey = CY.vs * VG.THROAT_Y;
    // exhaust port, its opening and seat (up and to the left, out of the head's top); plain: nothing is flowing in it now
    const exPortPoly = [[CY.EX - ex, ey], [CY.EX - ex, -26], [-18, -62], [-30, CY.HTOP], [-6, CY.HTOP], [8, -70], [CY.EX + ex, -30], [CY.EX + ex, ey], [CY.EX + ed, 0], [CY.EX - ed, 0]];
    const xp = part(VP, "exPort", g);
    el("polygon", { points: pts(L(exPortPoly)), fill: "var(--panel)", stroke: "none" }, xp);
    // the plug's (or injector's) hole: the threaded part, then a wider well up to the head's top
    const holeA = strip(PLUG, 4, 24, 7.5), holeB = strip(PLUG, 24, 115, 12);
    el("polygon", { points: pts(L(holeA)), fill: "var(--panel)", stroke: "none" }, hd);
    el("polygon", { points: pts(L(holeB)), fill: "var(--panel)", stroke: "none" }, hd);
    // the intake port's own fill is the region drawn above; cut the metal away there
    const inPort = intakeRegions(o).filter(r => r[0] === "D" || r[0] === "E");
    const portCut = el("g", {}, hd);
    inPort.forEach(([n, poly]) => el("polygon", { points: pts(poly), fill: mixed.has(n) ? pat.mixOf(o.density || "full") : "var(--panel)", stroke: "none" }, portCut));
    // edges: the head's outline (open where the passages leave it), the ports' walls, the seats' slopes, the deck
    const line = (poly, w, extra) => el("polyline", Object.assign({ points: pts(L(poly)), fill: "none", stroke: "var(--ink)", "stroke-width": w || 1.5, "stroke-linejoin": "round" }, extra || {}), hd);
    const topY = CY.HTOP;
    const xTop = p => p[0] + (topY - p[1]) * Math.tan(rad(PLUG.ang));        // where the well's side meets the head's top
    line([[CY.HL, -70], [CY.HL, topY], [-30, topY]]);
    line([[-6, topY], [xTop(along(PLUG, 24, -12)), topY]]);
    line([[xTop(along(PLUG, 24, 12)), topY], [CY.HR, topY], [CY.HR, 0]]);
    line([[CY.HL, -34], [CY.HL, 0]]);
    line([[CY.HL, 0], [CY.IN - ed, 0]]); line([[CY.IN + ed, 0], [CY.EX - ed, 0]]); line([[CY.EX + ed, 0], [along(PLUG, 6.6, -7.5)[0], 0]]); line([[along(PLUG, 6.6, 7.5)[0], 0], [CY.HR, 0]]);
    // intake port walls: the roof, and the floor round to the seat
    line([[CY.HL, -70], [-58, -70], [-40, -62], [CY.IN + ex, -30], [CY.IN + ex, ey], [CY.IN + ed, 0]]);
    line([[CY.HL, -34], [-72, -34], [CY.IN - ex, -26], [CY.IN - ex, ey], [CY.IN - ed, 0]]);
    // exhaust port walls
    line([[CY.EX - ed, 0], [CY.EX - ex, ey], [CY.EX - ex, -26], [-18, -62], [-30, topY]]);
    line([[CY.EX + ed, 0], [CY.EX + ex, ey], [CY.EX + ex, -30], [8, -70], [-6, topY]]);
    // the plug's hole
    line([along(PLUG, 6.6, -7.5), along(PLUG, 24, -7.5), along(PLUG, 24, -12), [xTop(along(PLUG, 24, -12)), topY]]);
    line([along(PLUG, 6.6, 7.5), along(PLUG, 24, 7.5), along(PLUG, 24, 12), [xTop(along(PLUG, 24, 12)), topY]]);
    // ---- the valves (FIG-L07's geometry): intake open by o.lift, exhaust closed
    const sc = CY.k * CY.vs;
    const iv = valveAt(g, "intakeValve", VP, ...P1(CY.IN, 0), sc, (o.lift || 0) / CY.vs);
    const xv = valveAt(g, "exhaustValve", VP, ...P1(CY.EX, 0), sc, 0);
    // ---- the plug (gasoline) or the diesel's injector, in the same hole
    const out = { iv, xv, crown: cr };
    if (o.fuel === "diesel") {
      const dj = part(VP, "dieselInjector", g);
      el("polygon", { points: pts(L(strip(PLUG, -4, 6, 2.6))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.3 }, dj);
      el("polygon", { points: pts(L(strip(PLUG, 6, 24, 7.5))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, dj);
      el("polygon", { points: pts(L(strip(PLUG, 24, 128, 9))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, dj);
      el("polygon", { points: pts(L(strip(PLUG, 108, 118, 11))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.3 }, dj);
      dj.dataset.tip = pts([P1(...along(PLUG, -4, 0))]);
      out.dj = dj;
      if (o.spray) {
        const sp = part(VP, "dieselSpray", g), len = o.spray, half = rad(13), a0 = along(PLUG, -4, 0);
        const dir = [-Math.sin(rad(PLUG.ang)), Math.cos(rad(PLUG.ang))];
        const side = s => [a0[0] + len * (dir[0] * Math.cos(half) - s * dir[1] * Math.sin(half)), a0[1] + len * (dir[1] * Math.cos(half) + s * dir[0] * Math.sin(half))];
        el("polygon", { points: pts(L([a0, side(1), side(-1)])), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4, "stroke-dasharray": "4 3", "stroke-linejoin": "round" }, sp);
        sp.dataset.len = String(len);
        out.spray = sp;
      }
    } else {
      const pl = part(VP, "plug", g);
      el("polygon", { points: pts(L(strip(PLUG, 1.1, 5, 1.5))), fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 0.8 }, pl);       // centre electrode
      el("polyline", { points: pts(L([along(PLUG, 5, 5.5), along(PLUG, -1.1, 5.5), along(PLUG, -1.1, -1.5)])), fill: "none", stroke: "var(--ink)", "stroke-width": 1.8 }, pl);   // ground electrode
      el("polygon", { points: pts(L(strip(PLUG, 5, 24, 7))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, pl);
      [9, 13, 17, 21].forEach(t => el("line", { x1: r2(P1(...along(PLUG, t, -7))[0]), y1: r2(P1(...along(PLUG, t, -7))[1]), x2: r2(P1(...along(PLUG, t + 1.5, 7))[0]), y2: r2(P1(...along(PLUG, t + 1.5, 7))[1]), stroke: "var(--ink)", "stroke-width": 0.8 }, pl));
      el("polygon", { points: pts(L(strip(PLUG, 24, 34, 10.5))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, pl);
      el("polygon", { points: pts(L(strip(PLUG, 34, 118, 5.5))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, pl);
      el("polygon", { points: pts(L(strip(PLUG, 118, 128, 2.8))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.3 }, pl);
      pl.dataset.gap = pts([P1(...PLUG.G)]);
      out.pl = pl;
    }
    // ---- the intake path outside the head: the tube and the manifold (edges), the throttle, the carburetor or the injector
    const mf = part(VP, "manifold", g), t = PATH;
    const wallLine = (a, extra) => el("polyline", Object.assign({ points: pts(a), fill: "none", stroke: "var(--ink)", "stroke-width": 2, "stroke-linejoin": "round" }, extra || {}), mf);
    wallLine([[t.TX0, t.TOP], [t.TX0, t.MBOT], [t.FACE, t.MBOT]]);
    wallLine([[t.TX1, t.TOP], [t.TX1, t.MTOP], [t.FACE, t.MTOP]]);
    const ai = part(VP, "airIn", g);
    arrow(ai, TCX, 4, TCX, t.TOP + 18, { width: 2, head: 8 });
    if (o.fuel === "carb") {
      const cb = part(VP, "carburetor", g);
      el("rect", { x: t.TX0 - 10, y: t.INLET - 22, width: t.TX1 - t.TX0 + 20, height: t.THR + 22 - (t.INLET - 22), fill: "none", stroke: "var(--ink)", "stroke-width": 1.5, rx: 2 }, cb);
      const fi = part(VP, "fuelIn", g);
      el("polygon", { points: pts([[2, t.INLET - 4], [t.TX0 + 8, t.INLET - 4], [t.TX0 + 8, t.INLET + 4], [2, t.INLET + 4]]), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.3 }, fi);
      fi.dataset.outlet = `${t.TX0 + 8},${t.INLET}`;
      out.inletY = t.INLET;
    }
    if (o.fuel !== "diesel") {
      const th = part(VP, "throttle", g), plate = throttlePlate(o.throttle);
      el("line", { x1: r2(plate[0][0]), y1: r2(plate[0][1]), x2: r2(plate[1][0]), y2: r2(plate[1][1]), stroke: "var(--ink)", "stroke-width": 3.2, "stroke-linecap": "round", "data-plate": "1" }, th);
      el("circle", { cx: TCX, cy: t.THR, r: 3.2, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, th);
      th.dataset.angle = String(o.throttle); th.dataset.shaft = `${TCX},${t.THR}`; th.dataset.plate = pts(plate);
      out.th = th;
    }
    if (o.fuel === "port") {
      const pj = part(VP, "portInjector", g), d = pinjDir, b = [-d[0], -d[1]], n = [-d[1], d[0]];
      const at = (t2, s) => P1(PINJ.tip[0] + b[0] * t2 + n[0] * s, PINJ.tip[1] + b[1] * t2 + n[1] * s);
      el("polygon", { points: pts([at(0, -2.6), at(7, -2.6), at(7, 2.6), at(0, 2.6)]), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.3 }, pj);
      el("polygon", { points: pts([at(7, -6.5), at(66, -6.5), at(66, 6.5), at(7, 6.5)]), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, pj);
      pj.dataset.tip = pts([P1(...PINJ.tip)]);
      const fi = part(VP, "fuelIn", g);
      arrow(fi, ...at(92, 0), ...at(69, 0), { width: 1.6, head: 6 });
      const sp = part(VP, "spray", g), half = rad(14), len = 40;
      const side = s => P1(PINJ.tip[0] + len * (d[0] * Math.cos(half) - s * d[1] * Math.sin(half)), PINJ.tip[1] + len * (d[1] * Math.cos(half) + s * d[0] * Math.sin(half)));
      el("polygon", { points: pts([P1(...PINJ.tip), side(1), side(-1)]), fill: "none", stroke: "var(--ink)", "stroke-width": 1.2, "stroke-dasharray": "3 2" }, sp);
      out.pj = pj;
    }
    return out;
  }

  /* --------------------------------------------------------------------------------- F1 Where the fuel meets the air */
  const F1S = {
    carb: { label: "Carburetor", words: "Carburetor: fuel joins the air at the carburetor, above the throttle. Fuel and air mixed pass the throttle, the intake manifold and the intake valve, and fill the cylinder on the intake stroke. The throttle is drawn partly open." },
    port: { label: "Port fuel injection", words: "Port fuel injection: air alone passes the throttle and the intake manifold. The injector sprays fuel into the intake port, just before the intake valve, so the cylinder fills with fuel and air mixed. The throttle is drawn partly open." },
    diesel: { label: "Diesel", words: "Diesel: air alone, with no throttle, all the way into the cylinder. The injector in the cylinder head is closed now; it sprays the fuel in near the end of the compression stroke." },
  };
  const F1CRANK = 90, F1LIFT = 20;      // the intake stroke, crank 90 degrees after TDC: piston going down, intake valve open
  function fuelMeetsAir(host) {
    host.classList.add("fig", "fig-l9");
    host.innerHTML = `${seg("Show", "f1", Object.entries(F1S).map(([k, v]) => [k, v.label]))}
      <p class="l9-cap" aria-live="polite" data-r="cap"></p>
      <div class="l9-panels"><div class="l9-panel"><h4>One cylinder on its intake stroke</h4><div class="fig-engine" data-r="svg"></div></div></div>
      <p class="l9-note">The piston is going down and the intake valve is open, so the cylinder is filling. Only the intake path is drawn; the exhaust port is cut short at the top of the head. A general drawing, not any one engine.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    legend(host, [["mix", "fuel and air mixed"], ["air", "air only"], ["metal", "cut metal"]]);
    const cap = R("cap");
    function render(state) {
      setPressed(host, "f1", state);
      R("svg").textContent = "";
      const alt = {
        carb: "A cylinder cut through on its intake stroke. Air comes in at the top of a tube, picks up fuel at the carburetor, passes the throttle plate, runs along the intake manifold and the intake port, and goes past the open intake valve into the cylinder. Everything from the carburetor on is drawn dotted: fuel and air mixed, with the dots further apart after the partly open throttle. The exhaust valve is closed; a spark plug sits in the head.",
        port: "The same cylinder with port fuel injection. Air alone, drawn plain, comes down the tube, passes the throttle plate and runs along the intake manifold. An injector in the intake port sprays fuel toward the open intake valve; from there on, and in the cylinder, the drawing is dotted: fuel and air mixed. A spark plug sits in the head.",
        diesel: "The same cylinder as a diesel. Air alone, drawn plain, comes down the tube with no throttle, along the manifold and the port, past the open intake valve and into the cylinder, which holds air only. In the head, where the gasoline engine has its spark plug, is the diesel's injector, closed.",
      }[state];
      const svg = el("svg", { viewBox: "0 0 330 460", role: "group", "aria-label": alt }, R("svg"));
      const pat = patterns(svg);
      const o = { fuel: state, crank: F1CRANK, lift: F1LIFT, throttle: THROTTLE.f1, density: "part" };      // the throttle part-open: thinner after it
      const m = cylinder(svg, pat, o);
      const cr = m.crown, pc = P1(70, cr - 46);
      const mv = el("g", { "data-part": "piston" }, svg);
      hollowArrow(mv, pc[0], pc[1], pc[0], pc[1] + 26);
      // labels
      lab(svg, "airIn", [TCX + 3, 14], 92, 16, "air in", "start");
      if (state === "carb") { lab(svg, "carburetor", [PATH.TX1 + 10, 82], 104, 74, "Carburetor", "start"); lab(svg, "fuelIn", [12, PATH.INLET - 4], 4, PATH.INLET - 28, "fuel", "start"); }
      if (state !== "diesel") lab(svg, "throttle", [TCX + 10, PATH.THR + 2], 104, 124, "Throttle", "start");
      else { const t = T(svg, 92, 124, "no throttle"); t.setAttribute("data-part", "noThrottle"); t.classList.add("fig-part"); }
      lab(svg, "manifold", [60, PATH.MBOT - 8], 4, 270, ["Intake", "manifold"], "start");
      if (state === "port") lab(svg, "portInjector", P1(PINJ.tip[0] - pinjDir[0] * 40, PINJ.tip[1] - pinjDir[1] * 40), 128, 146, "Injector", "start");
      if (state === "diesel") lab(svg, "dieselInjector", P1(...along(PLUG, 110, 0)), 266, 150, "Injector", "start");
      else lab(svg, "plug", P1(...along(PLUG, 110, 0)), 266, 150, ["Spark", "plug"], "start");
      lab(svg, "exhaustValve", P1(CY.EX, -108), 208, 166, "Exhaust valve", "middle");
      lab(svg, "intakeValve", P1(CY.IN, F1LIFT - 2), 118, 280, ["Intake", "valve"], "end");
      lab(svg, "piston", P1(-60, cr + 30), 118, P1(0, cr + 30)[1] + 4, "Piston", "end");
      lab(svg, state === "diesel" ? "air" : "mixture", P1(-30, cr - 30), 118, P1(0, cr - 30)[1] + 4, state === "diesel" ? ["air", "only"] : ["fuel and", "air mixed"], "end");
      attachLabels(svg, R("svg"), VP);
      host.dataset.state = state;
      put(cap, F1S[state].words);
      keyBox(host, VP, ["airIn", "carburetor", "fuelIn", "throttle", "noThrottle", "manifold", "port", "portInjector", "spray", "intakeValve", "cylinder", "piston", "exhaustValve", "exPort", "plug", "dieselInjector", "head", "wall", "mixture", "air"]);
    }
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-f1]"); if (b && host.contains(b)) render(b.dataset.f1); });
    render("carb");
  }

  /* ------------------------------------------------------------------- the combustion chamber of F2 and F5 (side plug) */
  // Local units: the bore 200 across, the head's lower face y = 0, a recess in the head 40 deep; the exhaust valve in its roof at
  // x = -50; the spark plug at the other side, its gap at (68, -32). Screen: P2. A general example, not any engine's chamber.
  const CH = { X: 165, Y: 128, k: 0.7, vs: 0.62, EX: -50, BORE: 100, WALL: 16, ROOF: -40, RX: 88, HL: -125, HR: 125, HTOP: -112, CLR: 6, A: 60, ROD: 3.5, PH: 52, BOT: 92 };
  const P2 = (x, y) => [CH.X + x * CH.k, CH.Y + y * CH.k];
  const PLUG2 = { G: [68, -32], ang: 25 };
  const crown2 = th => CH.CLR + drop(th, CH.A, CH.ROD);
  const gasPoly = th => { const c = crown2(th); return [[-CH.BORE, c], [-CH.BORE, 0], [-CH.RX, CH.ROOF], [CH.RX, CH.ROOF], [CH.BORE, 0], [CH.BORE, c]]; };
  // the farthest point of the gas from the plug's gap: the lower corner at the far wall
  const farthest = th => Math.hypot(PLUG2.G[0] + CH.BORE, crown2(th) - PLUG2.G[1]);
  const HOT = [CH.EX, CH.ROOF];          // the hot spot: the middle of the exhaust valve head's lower face
  // The moments drawn (crank degrees from TDC on the compression stroke; not shown as numbers): the spark at 20 before TDC.
  const SPARK = -20;
  const F2P = [
    { key: "spark", title: "1. Spark", at: -20, r: 0, spark: true, words: "The spark jumps the gap. The piston is still rising toward TDC; the chamber is full of unburned mixture." },
    { key: "kernel", title: "2. Later", at: -6, r: 0.08, words: "A small flame has formed at the plug. The piston is still rising." },
    { key: "half", title: "3. Later still", at: 11, r: 0.5, words: "The flame front is about halfway across: burned gas behind it, on the plug's side, unburned mixture ahead of it. The piston has passed TDC and is going down." },
    { key: "end", title: "4. Near the end of burning", at: 36, r: 0.92, words: "The flame front has reached the far wall of the chamber. The last of the mixture to burn is there, farthest from the plug. The piston is going down." },
  ];
  const F5P = [
    { key: "normal", title: "Normal burning", at: 36, r: 0.92, start: SPARK, words: "Normal burning: one flame front from the spark plug crosses the chamber and burns all of the mixture." },
    { key: "knock", title: "Knock", at: 22, r: 0.75, start: SPARK, self: { c: [-84, -6], r: 10 },
      words: "Knock: after a normal spark, with the flame front most of the way across, the last of the unburned mixture, at the far side, lights by itself before the flame arrives." },
    { key: "pre", title: "Preignition", at: -28, rHot: 42, start: -40, noSpark: true,
      words: "Preignition: a hot spot, here the overheated head of the exhaust valve, lights the mixture during compression, before the spark. The plug has not fired yet." },
  ];
  // The crank-angle strip under a panel: -50 to +50 crank degrees, TDC in the middle.
  const STRIP = { Y: 226, X0: 40, X1: 300 };
  const sx = th => (STRIP.X0 + STRIP.X1) / 2 + th * (STRIP.X1 - STRIP.X0) / 100;
  function chamberPanel(svg, pat, s) {
    const g = el("g", {}, svg), L = v => v.map(p => P2(...p)), cr = crown2(s.at);
    const cid = `${pat.id}-gas`;
    const cp = el("clipPath", { id: cid }, svg.querySelector("defs"));
    el("polygon", { points: pts(L(gasPoly(s.at))) }, cp);
    // the gas: unburned mixture everywhere, then the burned gas inside the flame front (clipped to the chamber)
    const ub = part(VP, "unburned", g);
    el("polygon", { points: pts(L(gasPoly(s.at))), fill: "var(--panel)", stroke: "none" }, ub);
    el("polygon", { points: pts(L(gasPoly(s.at))), fill: pat.mix, stroke: "none", "data-gas": pts(L(gasPoly(s.at))) }, ub);
    const D = farthest(s.at);
    const flame = (key, c, r, extra) => {
      const fg = part(VP, "burned", g), fc = P2(...c);
      fg.setAttribute("clip-path", `url(#${cid})`);
      el("circle", { cx: r2(fc[0]), cy: r2(fc[1]), r: r2(r * CH.k), fill: "var(--panel)", stroke: "none" }, fg);
      el("circle", { cx: r2(fc[0]), cy: r2(fc[1]), r: r2(r * CH.k), fill: pat.burned, stroke: "none" }, fg);
      const fr = part(VP, key, g);
      fr.setAttribute("clip-path", `url(#${cid})`);
      el("circle", Object.assign({ cx: r2(fc[0]), cy: r2(fc[1]), r: r2(r * CH.k), fill: "none", stroke: "var(--ink)", "stroke-width": 2.4 }, extra || {}), fr);
      fr.dataset.centre = `${r2(c[0])},${r2(c[1])}`; fr.dataset.r = String(r2(r));
      return fr;
    };
    const out = { D, cr };
    if (s.r) out.front = flame("front", PLUG2.G, s.r * D);
    if (s.self) {
      const sg = part(VP, "selfLit", g), c = P2(...s.self.c), n = 12, pp = [];
      for (let i = 0; i < 2 * n; i++) { const a = Math.PI * i / n, rr = (i % 2 ? 0.62 : 1) * s.self.r * CH.k; pp.push([c[0] + rr * Math.cos(a), c[1] + rr * Math.sin(a)]); }
      el("polygon", { points: pts(pp), fill: "var(--panel)", stroke: "none" }, sg);
      el("polygon", { points: pts(pp), fill: pat.burned, stroke: "var(--ink)", "stroke-width": 1.8, "stroke-linejoin": "round" }, sg);
      sg.dataset.centre = `${s.self.c[0]},${s.self.c[1]}`; sg.dataset.r = String(s.self.r);
      out.self = sg;
    }
    if (s.rHot) { out.front = flame("front", HOT, s.rHot); out.front.dataset.from = "hot"; }
    // walls and piston
    const wl = part(VP, "wall", g);
    [[-CH.BORE - CH.WALL, -CH.BORE], [CH.BORE, CH.BORE + CH.WALL]].forEach(([a, b]) => {
      const q = L([[a, 0], [b, 0], [b, CH.BOT], [a, CH.BOT]]);
      el("polygon", { points: pts(q), fill: "var(--panel)", stroke: "none" }, wl);
      el("polygon", { points: pts(q), fill: pat.metal, stroke: "var(--ink)", "stroke-width": 1.3 }, wl);
    });
    const pi = part(VP, "piston", g);
    const bot = Math.min(cr + CH.PH, CH.BOT);
    el("polygon", { points: pts(L([[-98, cr], [98, cr], [98, bot], [-98, bot]])), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, pi);
    [7, 13].forEach(d => el("line", { x1: r2(P2(-98, 0)[0]), x2: r2(P2(98, 0)[0]), y1: r2(P2(0, cr + d)[1]), y2: r2(P2(0, cr + d)[1]), stroke: "var(--ink)", "stroke-width": 0.9 }, pi));
    pi.dataset.crown = String(r2(P2(0, cr)[1])); pi.dataset.at = String(s.at);
    const rising = s.at < 0, ax = P2(0, cr + 38);
    const ar = hollowArrow(pi, ax[0], rising ? ax[1] + 8 : ax[1] - 10, ax[0], rising ? ax[1] - 10 : ax[1] + 8, 3.5);
    pi.dataset.dir = ar.dataset.dir;
    // the head: cut metal with the recess, the exhaust port and the plug's hole
    const hd = part(VP, "head", g);
    const box = L([[CH.HL, CH.HTOP], [CH.HR, CH.HTOP], [CH.HR, 0], [CH.BORE, 0], [CH.RX, CH.ROOF], [-CH.RX, CH.ROOF], [-CH.BORE, 0], [CH.HL, 0]]);
    el("polygon", { points: pts(box), fill: "var(--panel)", stroke: "none" }, hd);
    el("polygon", { points: pts(box), fill: pat.metal, stroke: "none" }, hd);
    const ex = CH.vs * THROAT, ed = CH.vs * SEAT_DECK, ey = CH.ROOF + CH.vs * VG.THROAT_Y, X = CH.EX;
    const port = [[X - ed, CH.ROOF], [X - ex, ey], [X - ex, -60], [-78, -78], [CH.HL, -78], [CH.HL, -100], [-60, -100], [X + ex, -70], [X + ex, ey], [X + ed, CH.ROOF]];
    el("polygon", { points: pts(L(port)), fill: "var(--panel)", stroke: "none" }, hd);
    el("polygon", { points: pts(L(strip(PLUG2, 4, 24, 7.5))), fill: "var(--panel)", stroke: "none" }, hd);
    el("polygon", { points: pts(L(strip(PLUG2, 24, 95, 12))), fill: "var(--panel)", stroke: "none" }, hd);
    const line = (poly, w) => el("polyline", { points: pts(L(poly)), fill: "none", stroke: "var(--ink)", "stroke-width": w || 1.5, "stroke-linejoin": "round" }, hd);
    const xTop = p => p[0] + (CH.HTOP - p[1]) * Math.tan(rad(PLUG2.ang));
    const roofAt = s0 => along(PLUG2, (PLUG2.G[1] - CH.ROOF) / Math.cos(rad(PLUG2.ang)), s0);
    line([[CH.HL, -100], [CH.HL, CH.HTOP], [xTop(along(PLUG2, 24, -12)), CH.HTOP]]);
    line([[xTop(along(PLUG2, 24, 12)), CH.HTOP], [CH.HR, CH.HTOP], [CH.HR, 0], [CH.BORE + CH.WALL, 0]]);
    line([[CH.HL, -78], [CH.HL, 0], [-CH.BORE - CH.WALL, 0]]);
    line([[-CH.BORE, 0], [-CH.RX, CH.ROOF], [X - ed, CH.ROOF]]);
    line([[X + ed, CH.ROOF], [roofAt(-7.5)[0], CH.ROOF]]);
    line([[roofAt(7.5)[0], CH.ROOF], [CH.RX, CH.ROOF], [CH.BORE, 0]]);
    line([[X - ed, CH.ROOF], [X - ex, ey], [X - ex, -60], [-78, -78], [CH.HL, -78]]);
    line([[X + ed, CH.ROOF], [X + ex, ey], [X + ex, -70], [-60, -100], [CH.HL, -100]]);
    line([roofAt(-7.5), along(PLUG2, 24, -7.5), along(PLUG2, 24, -12), [xTop(along(PLUG2, 24, -12)), CH.HTOP]]);
    line([roofAt(7.5), along(PLUG2, 24, 7.5), along(PLUG2, 24, 12), [xTop(along(PLUG2, 24, 12)), CH.HTOP]]);
    // the exhaust valve, closed (FIG-L07's geometry), and the plug
    out.xv = valveAt(g, "exhaustValve", VP, ...P2(CH.EX, CH.ROOF), CH.k * CH.vs, 0, -150);      // the stem cut short, just above the head
    const pl = part(VP, "plug", g);
    el("polygon", { points: pts(L(strip(PLUG2, 1.1, 5, 1.5))), fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 0.8 }, pl);
    el("polyline", { points: pts(L([along(PLUG2, 5, 5.5), along(PLUG2, -1.1, 5.5), along(PLUG2, -1.1, -1.5)])), fill: "none", stroke: "var(--ink)", "stroke-width": 1.8 }, pl);
    el("polygon", { points: pts(L(strip(PLUG2, 5, 24, 7))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, pl);
    el("polygon", { points: pts(L(strip(PLUG2, 24, 34, 10.5))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, pl);
    el("polygon", { points: pts(L(strip(PLUG2, 34, 100, 5.5))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, pl);
    el("polygon", { points: pts(L(strip(PLUG2, 100, 110, 2.8))), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.3 }, pl);
    pl.dataset.gap = `${PLUG2.G[0]},${PLUG2.G[1]}`;
    out.pl = pl;
    if (s.spark) {
      const sp = part(VP, "spark", g), c = P2(...PLUG2.G), n = 8, pp = [];
      for (let i = 0; i < 2 * n; i++) { const a = Math.PI * i / n, rr = i % 2 ? 3 : 8; pp.push([c[0] + rr * Math.cos(a), c[1] + rr * Math.sin(a)]); }
      el("polygon", { points: pts(pp), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }, sp);
      sp.dataset.centre = pl.dataset.gap;
      out.spark = sp;
    }
    if (s.rHot) {
      const hs = part(VP, "hotSpot", g), c = P2(...HOT);
      el("circle", { cx: r2(c[0]), cy: r2(c[1] + 1.5), r: 4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1 }, hs);
      hs.dataset.at = `${HOT[0]},${HOT[1]}`;
    }
    // the crank-angle strip
    const st = part(VP, "strip", g);
    el("line", { x1: STRIP.X0, x2: STRIP.X1, y1: STRIP.Y, y2: STRIP.Y, stroke: "var(--ink)", "stroke-width": 1.4 }, st);
    const tick = (key, th, word, below) => {
      const tg = part(VP, key, g), x = sx(th);
      el("line", { x1: r2(x), x2: r2(x), y1: STRIP.Y - 6, y2: STRIP.Y + 6, stroke: "var(--ink)", "stroke-width": 1.6 }, tg);
      if (word) T(tg, r2(x), below ? STRIP.Y + 21 : STRIP.Y - 10, word, 12, { "text-anchor": "middle" });
      tg.dataset.at = String(th);
      return tg;
    };
    tick("tdcMark", 0, "TDC", true);
    tick("sparkMark", SPARK, "spark", true);
    const nw = part(VP, "nowMark", g), nx = sx(s.at);
    el("polygon", { points: pts([[nx, STRIP.Y - 2], [nx - 6, STRIP.Y - 13], [nx + 6, STRIP.Y - 13]]), fill: "var(--ink)" }, nw);
    nw.dataset.at = String(s.at);
    T(nw, r2(nx), STRIP.Y - 17, "now", 12, { "text-anchor": "middle" });
    if (s.start != null) {
      const sm = part(VP, "startMark", g), x = sx(s.start), c = [x, STRIP.Y], n = 6, pp = [];
      for (let i = 0; i < 2 * n; i++) { const a = Math.PI * i / n - Math.PI / 2, rr = i % 2 ? 2.6 : 6.5; pp.push([c[0] + rr * Math.cos(a), c[1] + rr * Math.sin(a)]); }
      el("polygon", { points: pts(pp), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }, sm);
      sm.dataset.at = String(s.start);
    }
    T(g, STRIP.X0, STRIP.Y + 21, "before", 12, { "text-anchor": "start", "aria-hidden": "true" });
    T(g, STRIP.X1, STRIP.Y + 21, "after", 12, { "text-anchor": "end", "aria-hidden": "true" });
    return out;
  }
  function chamberLabels(svg, s, m, which) {
    const L = (x, y) => P2(x, y);
    lab(svg, "plug", L(...along(PLUG2, 66, 0)), 252, 22, ["Spark", "plug"], "start");
    if (which.chamber) lab(svg, "chamber", L(-20, -30), 4, 22, ["Combustion", "chamber"], "start");
    // a point of unburned mixture: on the far side, beyond any flame drawn
    const unb = s.rHot ? L(30, -20) : s.r >= 0.7 ? L(-97, m.cr - 4) : L(-60, -16);
    lab(svg, "unburned", unb, 72, 76, ["unburned", "mixture"], "end");
    if (m.front && !s.rHot) {
      const r = +m.front.dataset.r, a = rad(170);
      lab(svg, "front", L(PLUG2.G[0] + r * Math.cos(a), PLUG2.G[1] + r * Math.sin(a)), 258, 112, ["Flame", "front"], "start");
      if (r > 30) lab(svg, "burned", L(PLUG2.G[0] - Math.min(r - 12, 70), -8), 258, 150, ["burned", "gas"], "start");
    }
    if (s.rHot) {
      const r = +m.front.dataset.r;
      lab(svg, "front", L(HOT[0] + r * 0.82, HOT[1] + r * 0.57), 258, 112, ["Flame", "front"], "start");
      lab(svg, "burned", L(HOT[0] + 8, -22), 258, 150, ["burned", "gas"], "start");
      lab(svg, "exhaustValve", L(HOT[0], -75), 72, 130, ["Exhaust", "valve"], "end");
    }
    lab(svg, "piston", L(-70, m.cr + 30), 72, 172, "Piston", "end");
  }

  /* --------------------------------------------------------------------------------- F2 The spark lights a flame that travels */
  function flameTravels(host) {
    host.classList.add("fig", "fig-l9");
    host.innerHTML = `<div class="l9-panels" data-r="panels"></div>
      <p class="l9-note">Under each drawing, the strip shows the crank's position (the triangle) against TDC on the compression stroke and the spark. The piston's arrow shows which way it is moving. The flame's sizes are illustrative.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    legend(host, [["mix", "unburned mixture (fuel and air mixed)"], ["burned", "burned gas"], ["metal", "cut metal"]]);
    F2P.forEach((s, i) => {
      const pnl = h("div", { class: "l9-panel", "data-panel": s.key });
      pnl.innerHTML = `<h4></h4><div class="fig-engine" data-r="svg${i}"></div><p class="l9-pcap"></p>`;
      pnl.querySelector("h4").textContent = s.title; pnl.querySelector(".l9-pcap").textContent = s.words;
      R("panels").appendChild(pnl);
      const svg = el("svg", { viewBox: "0 0 330 255", role: "group", "aria-label": `${s.title}. A combustion chamber cut through, near TDC, with the spark plug on the right and the exhaust valve on the left. ${s.words}` }, pnl.querySelector(".fig-engine"));
      const pat = patterns(svg);
      const m = chamberPanel(svg, pat, s);
      chamberLabels(svg, s, m, { chamber: i === 0 });
      attachLabels(svg, pnl.querySelector(".fig-engine"), VP);
    });
    keyBox(host, VP, ["plug", "spark", "front", "burned", "unburned", "chamber", "exhaustValve", "head", "piston", "wall", "strip", "tdcMark", "sparkMark", "nowMark"]);
  }

  /* --------------------------------------------------------------------------------- F3 Less power: close the throttle, or cut the fuel */
  const F3S = {
    idle: { label: "Idle", thr: THROTTLE.idle, mix: "idle", spray: 16, press: "well below atmospheric", thrWords: "almost closed", fuel: "small" },
    part: { label: "Part load", thr: THROTTLE.part, mix: "part", spray: 30, press: "below atmospheric", thrWords: "partly open", fuel: "medium" },
    full: { label: "Full load", thr: THROTTLE.full, mix: "full", spray: 46, press: "near atmospheric", thrWords: "wide open", fuel: "large" },
  };
  const F3CRANK = 180, F3LIFT = 12;      // the end of the intake stroke: piston at BDC, intake valve still open
  function throttleOrFuel(host) {
    host.classList.add("fig", "fig-l9");
    host.innerHTML = `${seg("Load", "f3", Object.entries(F3S).map(([k, v]) => [k, v.label]))}
      <p class="l9-cap" aria-live="polite" data-r="cap"></p>
      <div class="l9-panels">
        <div class="l9-panel" data-panel="gasoline"><h4>Gasoline engine</h4><div class="fig-engine" data-r="gas"></div><p class="l9-read" data-r="gasRead"></p></div>
        <div class="l9-panel" data-panel="diesel"><h4>Diesel</h4><div class="fig-engine" data-r="die"></div><p class="l9-read" data-r="dieRead"></p></div></div>
      <p class="l9-note">Both cylinders at the end of the intake stroke, at the same speed. The diesel drawn has no turbocharger: at a given speed it takes in about the same air at every load. The closer the dots, the more mixture in the same space; the gasoline engine's mixture keeps about the same air-fuel ratio. The diesel's spray is dashed because it comes near the end of the compression stroke. General drawings; the densities and spray sizes are illustrative.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    legend(host, [["mix", "fuel and air mixed"], ["air", "air only"], ["metal", "cut metal"]]);
    const cap = R("cap");
    function render(state) {
      const s = F3S[state];
      setPressed(host, "f3", state);
      R("gas").textContent = ""; R("die").textContent = "";
      const gsvg = el("svg", { viewBox: "0 0 330 460", role: "group", "aria-label": `Gasoline engine at ${s.label.toLowerCase()}: the throttle plate ${s.thrWords}; after it the dots of fuel and air mixed are ${state === "full" ? "as close as above the throttle" : state === "part" ? "further apart than above the throttle" : "far apart"}, in the intake manifold and in the cylinder. Air-fuel ratio about 15:1.` }, R("gas"));
      const gp = patterns(gsvg);
      const gm = cylinder(gsvg, gp, { fuel: "carb", crank: F3CRANK, lift: F3LIFT, throttle: s.thr, density: s.mix });
      lab(gsvg, "carburetor", [PATH.TX1 + 10, 82], 104, 74, "Carburetor", "start");
      lab(gsvg, "throttle", [TCX + 10, PATH.THR + 2], 104, 142, "Throttle", "start");
      lab(gsvg, "manifold", [100, (PATH.MTOP + PATH.MBOT) / 2], 92, 262, ["Intake", "manifold"], "middle");
      lab(gsvg, "mixture", P1(-40, gm.crown - 60), 118, P1(0, gm.crown - 60)[1] + 4, ["fuel and", "air mixed"], "end");
      const afr = T(gsvg, 196, 112, "air-fuel ratio", 12); afr.setAttribute("data-r", "afr");
      el("tspan", { x: 196, dy: 14 }, afr).textContent = "about 15:1";
      attachLabels(gsvg, R("gas"), VP3);
      const dsvg = el("svg", { viewBox: "0 0 330 460", role: "group", "aria-label": `Diesel at ${s.label.toLowerCase()}: no throttle and no turbocharger; the cylinder holds air only, about the same at every load. The injector's spray, dashed because it comes near the end of the compression stroke, is ${s.fuel}.` }, R("die"));
      const dp = patterns(dsvg);
      cylinder(dsvg, dp, { fuel: "diesel", crank: F3CRANK, lift: F3LIFT, spray: s.spray });
      const nt = T(dsvg, 92, 142, "no throttle"); nt.setAttribute("data-part", "noThrottle"); nt.classList.add("fig-part");
      lab(dsvg, "manifold", [100, (PATH.MTOP + PATH.MBOT) / 2], 92, 262, ["Intake", "manifold"], "middle");
      lab(dsvg, "dieselInjector", P1(...along(PLUG, 70, 0)), 236, 120, "Injector", "start");
      lab(dsvg, "dieselSpray", P1(...along(PLUG, -4 - s.spray * 0.7, 0)), 314, 300, ["fuel", "per", "cycle"], "end");
      lab(dsvg, "air", P1(-40, gm.crown - 60), 118, P1(0, gm.crown - 60)[1] + 4, ["air", "only"], "end");
      attachLabels(dsvg, R("die"), VP3);
      R("gasRead").innerHTML = "<span></span><span></span>";
      R("gasRead").children[0].textContent = `Throttle: ${s.thrWords}`;
      R("gasRead").children[1].textContent = `After the throttle: ${s.press}`;
      R("dieRead").innerHTML = "<span></span><span></span>";
      R("dieRead").children[0].textContent = "Air: about the same at every load";
      R("dieRead").children[1].textContent = `Fuel per cycle: ${s.fuel}`;
      host.dataset.state = state;
      put(cap, {
        idle: "Idle. Gasoline: the throttle is almost closed and the pressure after it is well below atmospheric, so little mixture gets in, at about 15:1. Diesel: about the same air as at full load, and a small amount of fuel.",
        part: "Part load. Gasoline: the throttle is partly open, the pressure after it below atmospheric, a medium amount of mixture at about 15:1. Diesel: about the same air, a medium amount of fuel.",
        full: "Full load. Gasoline: the throttle is wide open, the pressure after it near atmospheric, the most mixture, still at about 15:1. Diesel: about the same air, the most fuel.",
      }[state]);
      keyBox(host, VP3, ["airIn", "carburetor", "fuelIn", "throttle", "noThrottle", "manifold", "port", "intakeValve", "cylinder", "piston", "exhaustValve", "exPort", "plug", "dieselInjector", "dieselSpray", "head", "wall", "mixture", "air"]);
    }
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-f3]"); if (b && host.contains(b)) render(b.dataset.f3); });
    render("idle");
  }

  /* --------------------------------------------------------------------------------- F4 The work of pulling against the throttle */
  // The ideal cycle's exhaust and intake strokes: steady pressures, W = (p_exhaust - p_intake) x V_swept, p in Pa and V in m^3.
  const F4 = { PEX: 1.05, VS: 0.5, X0: 78, X1: 290, Y0: 212, YTOP: 40, PMAX: 1.2 };
  const F4S = { part: { label: "Part throttle (0.40 bar)", p: 0.40 }, diesel: { label: "Unthrottled diesel (0.95 bar)", p: 0.95 } };
  const pumpJ = p => (F4.PEX - p) * 100000 * (F4.VS / 1000);
  const f4y = p => F4.Y0 - p * (F4.Y0 - F4.YTOP) / F4.PMAX;
  function pumpingWork(host) {
    host.classList.add("fig", "fig-l9");
    host.innerHTML = `${seg("Intake pressure", "f4", Object.entries(F4S).map(([k, v]) => [k, v.label]))}
      <p class="l9-cap" aria-live="polite" data-r="cap"></p>
      <div class="l9-panels"><div class="l9-panel"><h4>Pressure against cylinder volume, exhaust and intake strokes</h4><div class="fig-engine" data-r="svg"></div></div></div>
      <p class="l9-read" data-r="read"></p>
      <p class="l9-note">The ideal-cycle picture: each pressure steady through its stroke. All the numbers are illustrative, from the lesson's worked example: swept volume 0.5 L, exhaust at 1.05 bar absolute, and the two intake pressures.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    const cap = R("cap");
    function render(state) {
      const s = F4S[state];
      setPressed(host, "f4", state);
      R("svg").textContent = "";
      const svg = el("svg", { viewBox: "0 0 330 284", role: "group", "aria-label": `A chart of cylinder pressure against cylinder volume. The exhaust stroke is a line at 1.05 bar from the largest volume, at BDC, to the smallest, at TDC. The intake stroke is a line at ${s.p.toFixed(2)} bar from TDC back to BDC. The area between them, ${trim1(pumpJ(s.p))} joules in this example, is filled with lines across: the pumping work.` }, R("svg"));
      const pat = patterns(svg);
      const yE = f4y(F4.PEX), yI = f4y(s.p);
      // axes
      el("line", { x1: F4.X0 - 20, y1: F4.Y0, x2: F4.X1 + 18, y2: F4.Y0, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
      el("line", { x1: F4.X0 - 20, y1: F4.Y0, x2: F4.X0 - 20, y2: F4.YTOP - 18, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
      [0, 0.5, 1].forEach(p => { const y = f4y(p); el("line", { x1: F4.X0 - 25, x2: F4.X0 - 20, y1: r2(y), y2: r2(y), stroke: "var(--ink)" }, svg); T(svg, F4.X0 - 28, r2(y + 4), p === 0 ? "0" : p.toFixed(1), 12, { "text-anchor": "end" }); });
      T(svg, 4, 18, "pressure, bar absolute", 12);
      const ar = part(VP, "pumpArea", svg);
      el("rect", { x: F4.X0, y: r2(yE), width: F4.X1 - F4.X0, height: r2(yI - yE), fill: pat.burned, stroke: "none", "data-area": "1" }, ar);
      ar.dataset.box = [F4.X0, r2(yE), F4.X1, r2(yI)].join(",");
      const xl = part(VP, "exhaustLine", svg);
      el("line", { x1: F4.X0, x2: F4.X1, y1: r2(yE), y2: r2(yE), stroke: "var(--ink)", "stroke-width": 2.6, "data-p": String(F4.PEX) }, xl);
      arrow(xl, F4.X0 + 120, yE, F4.X0 + 80, yE, { width: 2.6, head: 10 }).setAttribute("data-dir", "smaller");
      T(xl, F4.X1, r2(yE - 8), "exhaust stroke, 1.05 bar", 12, { "text-anchor": "end" });
      const il = part(VP, "intakeLine", svg);
      el("line", { x1: F4.X0, x2: F4.X1, y1: r2(yI), y2: r2(yI), stroke: "var(--ink)", "stroke-width": 2.6, "data-p": String(s.p) }, il);
      arrow(il, F4.X0 + 80, yI, F4.X0 + 120, yI, { width: 2.6, head: 10 }).setAttribute("data-dir", "larger");
      T(il, F4.X1, r2(yI + 18), `intake stroke, ${s.p.toFixed(2)} bar`, 12, { "text-anchor": "end" });
      // the swept volume between TDC and BDC
      const sw = part(VP, "swept", svg);
      [F4.X0, F4.X1].forEach(x => el("line", { x1: x, x2: x, y1: F4.Y0 + 21, y2: F4.Y0 + 31, stroke: "var(--ink)", "stroke-width": 1 }, sw));
      T(sw, F4.X0, F4.Y0 + 16, "TDC", 12, { "text-anchor": "middle" }); T(sw, F4.X1, F4.Y0 + 16, "BDC", 12, { "text-anchor": "middle" });
      arrow(sw, (F4.X0 + F4.X1) / 2, F4.Y0 + 26, F4.X1 - 1, F4.Y0 + 26, { width: 1.2, head: 6 });
      arrow(sw, (F4.X0 + F4.X1) / 2, F4.Y0 + 26, F4.X0 + 1, F4.Y0 + 26, { width: 1.2, head: 6 });
      T(sw, (F4.X0 + F4.X1) / 2, F4.Y0 + 46, "swept volume 0.5 L", 12, { "text-anchor": "middle" });
      T(svg, (F4.X0 + F4.X1) / 2, F4.Y0 + 62, "cylinder volume", 12, { "text-anchor": "middle" });
      if (yI - yE > 40) {      // the words inside the area, on a plain patch so that the lines do not cross them
        const g = lab(svg, "pumpArea", [(F4.X0 + F4.X1) / 2 - 64, (yE + yI) / 2], (F4.X0 + F4.X1) / 2, r2((yE + yI) / 2 + 4), "pumping work", "middle");
        const wd = 12 * CHW + 10;
        g.insertBefore(el("rect", { x: r2((F4.X0 + F4.X1) / 2 - wd / 2), y: r2((yE + yI) / 2 - 10), width: r2(wd), height: 19, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 0.8 }), g.querySelector("text"));
      }
      else lab(svg, "pumpArea", [F4.X0 + 22, (yE + yI) / 2], F4.X0 + 12, r2(yI + 44), "pumping work", "start");
      attachLabels(svg, R("svg"), VP);
      const J = pumpJ(s.p);
      R("read").innerHTML = "<span></span><span></span>";
      R("read").children[0].textContent = `(1.05 − ${s.p.toFixed(2)}) bar × 0.5 L`;
      R("read").children[1].textContent = `Pumping work per cycle: ${trim1(J)} J`;
      R("read").dataset.j = String(J);
      host.dataset.state = state;
      put(cap, state === "part"
        ? "Part throttle: the piston pulls the charge in against 0.40 bar after the throttle and pushes the burned gas out against 1.05 bar. Pumping work = pressure difference × swept volume."
        : "Unthrottled diesel: the intake is a little below atmospheric, 0.95 bar, close to the exhaust's 1.05 bar, so the area between the lines, the pumping work, is small.");
      keyBox(host, VP, ["exhaustLine", "intakeLine", "pumpArea", "swept"]);
    }
    host.addEventListener("click", e => { const b = e.target.closest && e.target.closest("button[data-f4]"); if (b && host.contains(b)) render(b.dataset.f4); });
    render("part");
  }

  /* --------------------------------------------------------------------------------- F5 Normal burning, knock and preignition */
  // "Run the race" (one press, in the knock drawing): the same chamber, crank degree by crank degree from the spark, twice.
  // The flame front's radius is the share burned (burned(), F6, spark at SPARK) times the distance to the farthest point of the
  // gas, as in the panels. The meter is how near the last of the mixture is to lighting itself: Heywood p. 468, eq. 9.60, the
  // sum of dt / tau until it reaches 1, with tau = A p^-n exp(B / T) (eq. 9.61). p comes from F7's model (cycle) with the spark
  // at SPARK; T from squeezing the unburned mixture without heat loss from T0 at BDC (the core temperature, Heywood p. 469).
  // n, B and T0 are the drawing's choice, and A is set by RACE_K: how full the meter would be at the moment the flame arrives,
  // in each race. The flame arrives when its front reaches the circle of the star (the knock panel's self-lit point). The two
  // races differ only in RACE_K; the drawing does not say what makes the second quicker. Each race runs from the spark: the
  // first to the normal panel's moment, the second until the star has lit. The crank turns at the same rate in both.
  const RACE_K = { first: 0.7, second: 1.25 }, RACE_AI = { n: 1.7, B: 3800, T0: 350 }, RACE_LIT = 1.5;      // RACE_LIT: crank degrees for the star to grow
  const RACE_METER = { X0: 4, X1: 110, Y: 33, H: 9 };            // ends short of the exhaust valve's stem
  const RACE_REST = "A race: the flame front crosses the chamber, while the last of the mixture, squeezed and heated ahead of it, gets nearer to lighting by itself.";
  const RACE_SAID = [
    RACE_REST,
    "First race over: the flame got there first.",
    "Second race: the same flame, but this time the last of the mixture gets near to lighting by itself sooner.",
    "In the first race the flame reached the last of the mixture first and burned it normally. In the second, the last of the mixture lit by itself before the flame arrived: that was knock.",
  ];
  const RACE_BOX = `<div class="l9-said">${RACE_SAID.map(t => `<p class="l9-cap" aria-hidden="true">${t}</p>`).join("")}<p class="l9-cap" aria-live="polite" data-r="race-said"></p></div>
      <div class="fig-controls l9-btns"><button type="button" data-m="race">Run the race</button></div>`;
  let RACE = null;
  function raceModel() {
    if (RACE) return RACE;
    const self = F5P.find(q => q.self).self, N = -SPARK, c = cycle(N).curve, acc = [0];
    let I = 0;
    for (let i = 1; i < c.length; i++) {
      const p = (c[i - 1][1] + c[i][1]) / 2, T = RACE_AI.T0 * Math.pow(p, (M7.g - 1) / M7.g);
      I += Math.pow(p, RACE_AI.n) * Math.exp(-RACE_AI.B / T) * M7.step; acc.push(I);
    }
    const sum = th => { const u = (th + 180) / M7.step, i = Math.max(0, Math.min(acc.length - 2, Math.floor(u))); return acc[i] + (acc[i + 1] - acc[i]) * Math.max(0, Math.min(1, u - i)); };
    const reach = Math.hypot(PLUG2.G[0] - self.c[0], PLUG2.G[1] - self.c[1]) - self.r;
    let ta = SPARK; while (burned(ta, N) * farthest(ta) < reach) ta += M7.step;
    const meter = (k, th) => k * sum(th) / sum(ta);
    let ti = SPARK; while (meter(RACE_K.second, ti) < 1) ti += M7.step;
    const end1 = F5P[0].at, end2 = ti + RACE_LIT, hold = 16;
    RACE = { self, reach, ta, ti, meter, end1, end2, hold, U: (end1 - SPARK) + hold + (end2 - SPARK) };
    return RACE;
  }
  function knockRace(host, pnl, svg) {
    const said = pnl.querySelector('[data-r="race-said"]'), btn = pnl.querySelector('[data-m="race"]');
    said.textContent = RACE_REST;
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, svg);
    layer.style.display = "none";
    const pic = el("svg", { x: 0, y: 0, width: 330, height: 255, viewBox: "0 0 330 255", overflow: "visible" }, layer);
    const pat = patterns(pic);
    el("rect", { x: 0, y: 0, width: 330, height: 255, fill: "var(--panel)", stroke: "none" }, pic);
    const top = el("g", {}, pic);
    lab(top, "plug", P2(...along(PLUG2, 66, 0)), 252, 22, ["Spark", "plug"], "start");
    const mt = el("g", { "data-r": "meter" }, top);
    T(mt, RACE_METER.X0, 12, "the last of the mixture:", 12);
    T(mt, RACE_METER.X0, 27, "how near to lighting by itself", 12);
    const fill = el("rect", { x: RACE_METER.X0, y: RACE_METER.Y, width: 0, height: RACE_METER.H, fill: "var(--ink)", stroke: "none" }, mt);
    el("rect", { x: RACE_METER.X0, y: RACE_METER.Y, width: RACE_METER.X1 - RACE_METER.X0, height: RACE_METER.H, fill: "none", stroke: "var(--ink)", "stroke-width": 1.2 }, mt);
    el("line", { x1: RACE_METER.X1, x2: RACE_METER.X1, y1: RACE_METER.Y, y2: RACE_METER.Y + RACE_METER.H + 2, stroke: "var(--ink)", "stroke-width": 2.4 }, mt);
    let now = null, said1 = 0;
    const tell = k => { if (said1 !== k) { said1 = k; put(said, RACE_SAID[k]); } };
    function draw(race, th) {
      const M = raceModel(), N = -SPARK, s = { at: th, r: burned(th, N), start: SPARK, spark: th < SPARK + 6 };
      let m;
      if (race === 1) m = M.meter(RACE_K.first, Math.min(th, M.ta));          // once the flame has burned it, there is nothing left to light
      else {
        m = Math.min(1, M.meter(RACE_K.second, th));
        if (th >= M.ti) s.self = { c: M.self.c, r: Math.max(0.6, M.self.r * Math.min(1, (th - M.ti) / RACE_LIT)) };
      }
      if (now) { now.remove(); pic.querySelectorAll("clipPath").forEach(n => n.remove()); }
      chamberPanel(pic, pat, s);
      now = pic.lastElementChild; pic.insertBefore(now, top);
      fill.setAttribute("width", r2(Math.max(0, m) * (RACE_METER.X1 - RACE_METER.X0)));
      mt.dataset.m = String(m);
      layer.dataset.race = String(race); layer.dataset.at = String(th);
    }
    oneMove(host, btn, said, layer, {
      T: 7500,
      start: () => { closeTips(host); said1 = -1; tell(0); },
      frame: p => {
        const M = raceModel(), u = p * M.U, r1 = M.end1 - SPARK;
        if (u <= r1) { draw(1, SPARK + u); tell(0); }
        else if (u <= r1 + M.hold) { draw(1, M.end1); tell(1); }
        else { draw(2, Math.min(M.end2, SPARK + u - r1 - M.hold)); if (p < 1) tell(2); }
      },
      done: () => { said1 = 3; return RACE_SAID[3]; },
    });
  }
  function knockPreignition(host) {
    host.classList.add("fig", "fig-l9");
    host.innerHTML = `<div class="l9-panels" data-r="panels"></div>
      <p class="l9-note">The same chamber as in "The spark lights a flame that travels". Under each drawing, the strip shows the crank's position now (the triangle), the spark's mark and where burning started (the star). Drawings illustrative.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    legend(host, [["mix", "unburned mixture (fuel and air mixed)"], ["burned", "burned gas"], ["metal", "cut metal"]]);
    F5P.forEach((s, i) => {
      const pnl = h("div", { class: "l9-panel", "data-panel": s.key });
      pnl.innerHTML = `<h4></h4>${s.self ? RACE_BOX : ""}<div class="fig-engine" data-r="svg${i}"></div><p class="l9-pcap"></p>`;
      pnl.querySelector("h4").textContent = s.title; pnl.querySelector(".l9-pcap").textContent = s.words;
      R("panels").appendChild(pnl);
      const svg = el("svg", { viewBox: "0 0 330 255", role: "group", "aria-label": `${s.title}. The combustion chamber cut through, spark plug on the right, exhaust valve on the left. ${s.words}` }, pnl.querySelector(".fig-engine"));
      const pat = patterns(svg);
      const m = chamberPanel(svg, pat, s);
      chamberLabels(svg, s, m, {});
      if (s.self) lab(svg, "selfLit", P2(...s.self.c), 4, 14, ["unburned mixture lights", "by itself before the", "flame arrives"], "start");
      if (s.rHot) lab(svg, "hotSpot", P2(HOT[0], HOT[1] + 2), 4, 14, ["Hot spot: the exhaust", "valve head, overheated"], "start");
      attachLabels(svg, pnl.querySelector(".fig-engine"), VP);
      if (s.self) knockRace(host, pnl, svg);
    });
    keyBox(host, VP, ["plug", "spark", "front", "burned", "unburned", "selfLit", "hotSpot", "exhaustValve", "head", "piston", "wall", "strip", "tdcMark", "sparkMark", "nowMark", "startMark"]);
  }

  /* --------------------------------------------------------------------------------- F6 How much has burned, crank degree by crank degree */
  // Heywood p. 390: x = 1 - exp(-a ((theta - theta_s) / dtheta)^(m + 1)) after the spark, with a = 5, m = 2; dtheta = 60 crank
  // degrees, chosen for the drawing (inside Heywood's 30 to 90, p. 374). theta_s = -N, the spark N degrees before TDC.
  const BURN = { a: 5, m: 2, d: 60 };
  const burned = (th, N) => { const t = th + N; return t <= 0 ? 0 : 1 - Math.exp(-BURN.a * Math.pow(t / BURN.d, BURN.m + 1)); };
  const HALF = BURN.d * Math.pow(Math.LN2 / BURN.a, 1 / (BURN.m + 1));       // half burned this many degrees after the spark: 31.05
  const F6 = { X0: 52, X1: 312, Y0: 206, Y1: 52, TH0: -60, TH1: 80 };
  const f6x = th => F6.X0 + (th - F6.TH0) * (F6.X1 - F6.X0) / (F6.TH1 - F6.TH0);
  const f6y = x => F6.Y0 - x * (F6.Y0 - F6.Y1);
  const pct = x => (Math.round(1000 * x) / 10).toFixed(1);
  const halfText = N => { const v = Math.round(10 * (HALF - N)) / 10; return v === 0 ? "at TDC" : v > 0 ? `${v.toFixed(1)}° after TDC` : `${(-v).toFixed(1)}° before TDC`; };
  function burnFraction(host) {
    host.classList.add("fig", "fig-l9");
    const id = "l9bf-" + (++UID);
    host.innerHTML = `<div class="l9-slide"><label for="${id}">Spark at N° before TDC (0 to 40)</label>
        <input id="${id}" type="range" min="0" max="40" step="5" value="20" data-r="slider"></div>
      <p class="l9-read"><span data-r="spark"></span><span data-r="before"></span><span data-r="half"></span></p>
      <div class="l9-panels"><div class="l9-panel"><h4>Share of the mixture burned, against crank angle</h4><div class="fig-engine" data-r="svg"></div></div></div>
      <p class="l9-note">The S-shaped curve is a formula fitted to measured engines (the textbook, 1988); here the burn is drawn as 60 crankshaft degrees from the spark. In a real engine burning starts a little after the spark. Illustrative; the spark timing for any engine comes from its manual.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    const svg = el("svg", { viewBox: "0 0 330 262", role: "group", "aria-label": "A chart of the share of the mixture burned, from 0 to 100 percent, against crank angle, before and after TDC on the compression stroke. Left of TDC the piston is still rising; right of it the piston is going down. The curve stays at zero until the spark, rises slowly, then steeply, then levels off near 100 percent about 60 crank degrees after the spark. Moving the spark earlier moves the whole curve to the left." }, R("svg"));
    const pat = patterns(svg);
    const rb = part(VP, "risingBand", svg);
    el("rect", { x: F6.X0, y: F6.Y1 - 6, width: r2(f6x(0) - F6.X0), height: r2(F6.Y0 - F6.Y1 + 6), fill: pat.band, stroke: "none", opacity: 0.55, "data-band": "rising" }, rb);
    const two = (g, x, a, b) => { const t = T(g, x, 22, a, 12, { "text-anchor": "middle" }); el("tspan", { x, dy: 14 }, t).textContent = b; };
    two(rb, r2((F6.X0 + f6x(0)) / 2), "piston", "still rising");
    const db = part(VP, "downBand", svg);
    el("rect", { x: r2(f6x(0)), y: F6.Y1 - 6, width: r2(F6.X1 - f6x(0)), height: r2(F6.Y0 - F6.Y1 + 6), fill: "transparent", stroke: "none", "data-band": "down" }, db);
    two(db, r2((f6x(0) + F6.X1) / 2), "piston", "going down");
    el("line", { x1: F6.X0, x2: F6.X1, y1: F6.Y0, y2: F6.Y0, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
    el("line", { x1: F6.X0, x2: F6.X0, y1: F6.Y0, y2: F6.Y1 - 6, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
    [[0, "0 %"], [0.5, "50 %"], [1, "100 %"]].forEach(([v, s]) => { const y = f6y(v); el("line", { x1: F6.X0 - 5, x2: F6.X1, y1: r2(y), y2: r2(y), stroke: "var(--ink)", "stroke-width": v ? 0.5 : 0, "stroke-dasharray": "2 3" }, svg); T(svg, F6.X0 - 7, r2(y + 4), s, 12, { "text-anchor": "end" }); });
    [-60, -40, -20, 0, 20, 40, 60, 80].forEach(th => { const x = f6x(th); el("line", { x1: r2(x), x2: r2(x), y1: F6.Y0, y2: F6.Y0 + 5, stroke: "var(--ink)" }, svg); T(svg, r2(x), F6.Y0 + 19, th === 0 ? "TDC" : String(Math.abs(th)), 12, { "text-anchor": "middle" }); });
    T(svg, F6.X0, F6.Y0 + 38, "crank degrees before and after TDC", 12);
    el("line", { x1: r2(f6x(0)), x2: r2(f6x(0)), y1: F6.Y0, y2: F6.Y1 - 6, stroke: "var(--ink)", "stroke-width": 1.4 }, svg);
    const bc = part(VP, "burnCurve", svg);
    const curve = el("polyline", { fill: "none", stroke: "var(--ink)", "stroke-width": 2.6, "stroke-linejoin": "round", "data-curve": "burn" }, bc);
    const sl = part(VP, "sparkLine", svg);
    const sLine = el("line", { y1: F6.Y0, y2: F6.Y1 + 30, stroke: "var(--ink)", "stroke-width": 1.4, "stroke-dasharray": "5 3" }, sl);
    const sBw = 5 * CHW + 8, sBg = el("rect", { y: F6.Y1 + 12, width: r2(sBw), height: 16, fill: "var(--panel)", stroke: "none" }, sl);      // a plain patch under the word
    const sText = T(sl, 0, F6.Y1 + 24, "spark", 12, { "text-anchor": "middle" });
    const tp = part(VP, "atTdc", svg);
    const tDot = el("circle", { r: 4.2, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 2 }, tp);
    const hp = part(VP, "halfPt", svg);
    const hLine = el("line", { stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "2 2" }, hp);
    const hDot = el("rect", { width: 7, height: 7, fill: "var(--ink)" }, hp);
    attachLabels(svg, R("svg"), VP);
    const slider = R("slider");
    function render(N) {
      const ths = -N, p = [];
      for (let th = F6.TH0; th <= F6.TH1; th++) p.push([f6x(th), f6y(burned(th, N))]);
      curve.setAttribute("points", pts(p));
      const x = r2(f6x(ths));
      sLine.setAttribute("x1", x); sLine.setAttribute("x2", x); sText.setAttribute("x", x); sBg.setAttribute("x", r2(x - sBw / 2));
      const xt = burned(0, N);
      tDot.setAttribute("cx", r2(f6x(0))); tDot.setAttribute("cy", r2(f6y(xt)));
      const hth = HALF - N;
      hLine.setAttribute("x1", r2(F6.X0)); hLine.setAttribute("x2", r2(f6x(hth))); hLine.setAttribute("y1", r2(f6y(0.5))); hLine.setAttribute("y2", r2(f6y(0.5)));
      hDot.setAttribute("x", r2(f6x(hth) - 3.5)); hDot.setAttribute("y", r2(f6y(0.5) - 3.5));
      slider.value = String(N);
      R("spark").textContent = `Spark: ${N}° before TDC`;
      R("before").textContent = `Burned before TDC: ${pct(xt)} %`;
      R("half").textContent = `Half burned: ${halfText(N)}`;
      slider.setAttribute("aria-valuetext", `spark ${N} degrees before TDC; ${pct(xt)} percent burned before TDC; half burned ${halfText(N).replace("°", " degrees")}`);
      host.dataset.n = String(N); host.dataset.atTdc = String(xt); host.dataset.half = String(hth);
    }
    slider.addEventListener("input", () => render(+slider.value));
    render(20);
    keyBox(host, VP, ["burnCurve", "sparkLine", "atTdc", "halfPt", "risingBand", "downBand"]);
  }

  /* --------------------------------------------------------------------------------- F7 Spark too early, best, too late */
  // Illustrative curves from one simple model, built from this lesson's own rules: the burn of F6 (Heywood's formula, a = 5, m = 2,
  // 60 crank degrees), gamma = 1.3 (as in F8), a slider-crank (rod 3.5 crank radii) at compression ratio 10, and a loss of heat to
  // the walls in proportion to how far the gas's pressure times volume is above the compression-only curve's (factor 0.02 per
  // crank degree, set so that the best timing's pressure peaks about 16 degrees after TDC, Heywood's rule). Step 0.25 crank degrees
  // from BDC (-180) to BDC (+180); heat 40 units, pressure 1 at the start. Torque in proportion to the work per cycle.
  const M7 = { r: 10, R: 3.5, g: 1.3, Q: 40, h: 0.02, step: 0.25 };
  const vol = th => { const t = rad(th), vc = 1 / (M7.r - 1); return vc + 0.5 * (M7.R + 1 - Math.cos(t) - Math.sqrt(M7.R * M7.R - Math.sin(t) ** 2)); };
  const motoredP = th => Math.pow(vol(-180) / vol(th), M7.g);
  function cycle(N) {            // N: spark degrees before TDC, or null for no burning; returns [[theta, p]...] and the work
    let th = -180, p = 1, W = 0; const out = [[th, p]];
    const n = Math.round(360 / M7.step);
    for (let i = 0; i < n; i++) {
      const t0 = -180 + i * M7.step, t1 = -180 + (i + 1) * M7.step, v0 = vol(t0), v1 = vol(t1), vm = (v0 + v1) / 2;
      const dQ = N == null ? 0 : M7.Q * (burned(t1, N) - burned(t0, N));
      const loss = M7.h * (p * v0 - motoredP(t0) * v0) * M7.step;
      const p1 = p * Math.pow(v0 / v1, M7.g) + (M7.g - 1) * (dQ - loss) / vm;
      W += (p + p1) / 2 * (v1 - v0); p = p1; th = t1; out.push([th, p]);
    }
    return { curve: out, W };
  }
  const F7N = { early: 45, best: 22, late: 0 };        // spark advances (not shown as numbers); best = the model's most torque
  const F7 = { X0: 46, X1: 316, Y0: 206, Y1: 40, TH0: -60, TH1: 100 };
  const f7x = th => F7.X0 + (th - F7.TH0) * (F7.X1 - F7.X0) / (F7.TH1 - F7.TH0);
  const TQ = { X0: 46, X1: 300, Y0: 196, Y1: 62, N0: 0, N1: 50, LO: 0.7, BRK: 10 };      // BRK: where the axis is cut, above the corner
  const tqx = N => TQ.X0 + (N - TQ.N0) * (TQ.X1 - TQ.X0) / (TQ.N1 - TQ.N0);
  let M7CACHE = null;
  function model7() {
    if (M7CACHE) return M7CACHE;
    const mot = cycle(null), runs = {};
    for (const [k, N] of Object.entries(F7N)) runs[k] = cycle(N);
    const tq = [];
    for (let N = TQ.N0; N <= TQ.N1; N++) tq.push([N, cycle(N).W]);
    const wBest = Math.max(...tq.map(q => q[1]));
    M7CACHE = { mot, runs, tq, wBest, pmax: Math.max(...runs.early.curve.map(q => q[1])) };
    return M7CACHE;
  }
  // "Sweep the spark" (one press): the spark moves at a steady rate from the drawing's too-late spark to its too-early one. At
  // every moment the pressure curve is the model's (cycle) for that spark, the circle is the spark on the no-burning curve, and
  // the point on the torque chart is that cycle's work on the torque curve's own scale; the trail behind the point is the work
  // at every half degree passed so far, then the point's own. Nothing else of the figure changes.
  const SWEEP_STEP = 0.5;
  const SWEEP_REST = "From too late to too early: as the spark moves, the pressure curve moves with it, and a point draws the torque for each spark.";
  const SWEEP_SAID = "As the spark moved earlier, the pressure curve moved earlier with it and its peak rose. The torque climbed to its top at the best timing, then fell as the spark went on to too early.";
  const SWEEP_BOX = `<div class="l9-said">${[SWEEP_REST, SWEEP_SAID].map(t => `<p class="l9-cap" aria-hidden="true">${t}</p>`).join("")}<p class="l9-cap" aria-live="polite" data-r="sweep-said"></p></div>
      <div class="fig-controls l9-btns"><button type="button" data-m="sweep">Sweep the spark</button></div>`;
  let SWEEP = null;
  function sweepSpark(host, svg, tsvg, py, ty) {
    const said = host.querySelector('[data-r="sweep-said"]'), btn = host.querySelector('[data-m="sweep"]');
    said.textContent = SWEEP_REST;
    const mk = parent => { const g = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, parent); g.style.display = "none"; return g; };
    const layer = mk(svg), tlayer = mk(tsvg);
    // the torque chart's part of the move appears, fades and goes with the pressure chart's
    new MutationObserver(() => { tlayer.style.display = layer.style.display; tlayer.style.opacity = layer.style.opacity; }).observe(layer, { attributes: true, attributeFilter: ["style"] });
    const curve = el("polyline", { fill: "none", stroke: "var(--brass)", "stroke-width": 2.6, "stroke-linejoin": "round", "stroke-linecap": "round", "data-move": "sweep" }, layer);
    const spark = el("circle", { r: 4.5, fill: "var(--panel)", stroke: "var(--brass)", "stroke-width": 2.4 }, layer);
    const trail = el("polyline", { fill: "none", stroke: "var(--brass)", "stroke-width": 3.2, "stroke-linejoin": "round", "stroke-linecap": "round", "data-move": "trail" }, tlayer);
    const dot = el("circle", { r: 5.5, fill: "var(--brass)", stroke: "var(--ink)", "stroke-width": 1.2 }, tlayer);
    const within = c => c.filter(([th]) => th >= F7.TH0 - 1e-9 && th <= F7.TH1 + 1e-9);
    oneMove(host, btn, said, layer, {
      T: 6000,
      start: () => {
        closeTips(host);
        put(said, SWEEP_REST);
        if (!SWEEP) { SWEEP = []; for (let N = F7N.late; N <= F7N.early + 1e-9; N += SWEEP_STEP) SWEEP.push([N, cycle(N).W]); }
      },
      frame: p => {
        const N = F7N.late + (F7N.early - F7N.late) * p, c = cycle(N);
        curve.setAttribute("points", pts(within(c.curve).map(([th, q]) => [f7x(th), py(q)])));
        spark.setAttribute("cx", r2(f7x(-N))); spark.setAttribute("cy", r2(py(motoredP(-N))));
        const tr = SWEEP.filter(q => q[0] < N - 1e-9).concat([[N, c.W]]);
        trail.setAttribute("points", pts(tr.map(([n, W]) => [tqx(n), ty(W)])));
        dot.setAttribute("cx", r2(tqx(N))); dot.setAttribute("cy", r2(ty(c.W)));
        layer.dataset.n = String(N); dot.dataset.w = String(c.W);
      },
      done: SWEEP_SAID,
    });
  }
  function sparkBest(host) {
    host.classList.add("fig", "fig-l9");
    host.innerHTML = `${SWEEP_BOX}<div class="l9-panels">
        <div class="l9-panel" data-panel="pressure"><h4>Cylinder pressure against crank angle</h4><div class="fig-engine" data-r="p"></div></div>
        <div class="l9-panel" data-panel="torque"><h4>Torque against spark advance</h4><div class="fig-engine" data-r="t"></div></div></div>
      <p class="l9-note">Curve shapes illustrative, from a simple model that uses the burn of "How much has burned, crank degree by crank degree" and loses some heat to the walls; no scale, no engine's numbers. The engine's speed and load are the same for all three. The dashed line marked 16 on the crank-angle axis is where the best timing's pressure peaks, about 16° after TDC. The torque axis is cut (the break mark near its foot): it does not start at zero, so the falls on each side look larger than they are.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    legend(host, [["", "too early (dashed)", { line: true, dash: "7 4", width: 1.8 }], ["", "best (thick)", { line: true, width: 3 }], ["", "too late (dotted)", { line: true, dash: "1 4", width: 2.4 }], ["", "no burning (thin)", { line: true, width: 1 }]]);
    const M = model7(), py = p => F7.Y0 - p * (F7.Y0 - F7.Y1) / (M.pmax * 1.04);
    const svg = el("svg", { viewBox: "0 0 330 262", role: "group", "aria-label": "Cylinder pressure against crank angle, 60 degrees before TDC to 100 after, without a scale. A thin line shows the pressure with no burning: it rises to TDC and falls the same way after. Three curves follow it until their spark, marked with a circle, then rise above it. Spark too early, dashed: the pressure rises steeply before TDC and peaks highest, close to TDC. Best timing, thick: the pressure peaks about 16 degrees after TDC. Spark too late, dotted: the pressure peaks lower and later." }, R("p"));
    el("line", { x1: F7.X0, x2: F7.X1, y1: F7.Y0, y2: F7.Y0, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
    el("line", { x1: F7.X0, x2: F7.X0, y1: F7.Y0, y2: F7.Y1 - 12, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
    T(svg, F7.X0 - 4, F7.Y1 - 18, "pressure (no scale)", 12);
    [-60, -40, -20, 0, 20, 40, 60, 80, 100].forEach(th => { const x = f7x(th); el("line", { x1: r2(x), x2: r2(x), y1: F7.Y0, y2: F7.Y0 + 5, stroke: "var(--ink)" }, svg); if (th % 40 === 0 || th === -60 || th === 100) T(svg, r2(x), F7.Y0 + 19, th === 0 ? "TDC" : String(Math.abs(th)), 12, { "text-anchor": "middle" }); });
    T(svg, F7.X0, F7.Y0 + 38, "crank degrees before and after TDC", 12);
    el("line", { x1: r2(f7x(0)), x2: r2(f7x(0)), y1: F7.Y0, y2: F7.Y1 - 12, stroke: "var(--ink)", "stroke-width": 0.8, "stroke-dasharray": "2 3" }, svg);
    const within = c => c.filter(([th]) => th >= F7.TH0 - 1e-9 && th <= F7.TH1 + 1e-9);
    const draw = (key, c, style) => { const g = part(VP, key, svg); el("polyline", Object.assign({ points: pts(within(c).map(([th, p]) => [f7x(th), py(p)])), fill: "none", stroke: "var(--ink)", "stroke-linejoin": "round", "stroke-linecap": "round", "data-curve": key }, style), g); return g; };
    draw("motored", M.mot.curve, { "stroke-width": 1 });
    const styles = { early: { "stroke-width": 1.8, "stroke-dasharray": "7 4" }, best: { "stroke-width": 3 }, late: { "stroke-width": 2.4, "stroke-dasharray": "1 4" } };
    const peaks = {};
    for (const k of ["early", "best", "late"]) {
      const g = draw(k, M.runs[k].curve, styles[k]);
      const pk = M.runs[k].curve.reduce((a, b) => b[1] > a[1] ? b : a);
      peaks[k] = pk; g.dataset.peak = `${pk[0]},${r2(pk[1])}`; g.dataset.spark = String(-F7N[k]);
    }
    const sp = part(VP, "sparks", svg);
    for (const k of ["early", "best", "late"]) { const th = -F7N[k]; el("circle", { cx: r2(f7x(th)), cy: r2(py(motoredP(th))), r: 4, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.8, "data-for": k }, sp); }
    const pm = part(VP, "peakMark", svg);
    el("line", { x1: r2(f7x(16)), x2: r2(f7x(16)), y1: F7.Y0, y2: r2(py(peaks.best[1]) + 6), stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "3 2" }, pm);
    pm.dataset.at = "16";
    lab(svg, "early", [f7x(peaks.early[0]), py(peaks.early[1])], f7x(peaks.early[0]) + 22, py(peaks.early[1]) + 6, "too early", "start");
    lab(svg, "best", [f7x(peaks.best[0] + 8), py(M.runs.best.curve.find(q => q[0] >= peaks.best[0] + 8)[1])], f7x(40), py(peaks.best[1]) - 2, "best", "start");
    lab(svg, "late", [f7x(52), py(M.runs.late.curve.find(q => q[0] >= 52)[1])], f7x(64), py(M.runs.late.curve.find(q => q[0] >= 52)[1]) - 22, "too late", "start");
    lab(svg, "motored", [f7x(-38), py(motoredP(-38))], f7x(-58), py(motoredP(-38)) - 34, ["no", "burning"], "start");
    T(pm, r2(f7x(16)), F7.Y0 + 19, "16", 12, { "text-anchor": "middle" });      // on the crank-angle axis, under the dashed line
    attachLabels(svg, R("p"), VP);
    // torque
    const ty = W => TQ.Y0 - (W / M.wBest - TQ.LO) * (TQ.Y0 - TQ.Y1) / (1 - TQ.LO);
    const tsvg = el("svg", { viewBox: "0 0 330 250", role: "group", "aria-label": "Torque against spark advance, without a scale: later spark on the left, earlier on the right. The curve rises to a broad, flat top at the best timing and falls on both sides. The three timings of the pressure chart are marked on it: too late at the left, best at the top, too early at the right." }, R("t"));
    el("line", { x1: TQ.X0, x2: TQ.X1 + 10, y1: TQ.Y0, y2: TQ.Y0, stroke: "var(--ink)", "stroke-width": 1.2 }, tsvg);
    // the torque axis starts at TQ.LO of the best torque, not at zero: drawn cut, with a break mark
    el("line", { x1: TQ.X0, x2: TQ.X0, y1: TQ.Y0, y2: TQ.Y0 - TQ.BRK, stroke: "var(--ink)", "stroke-width": 1.2 }, tsvg);
    el("line", { x1: TQ.X0, x2: TQ.X0, y1: TQ.Y0 - TQ.BRK - 6, y2: TQ.Y1 - 14, stroke: "var(--ink)", "stroke-width": 1.2 }, tsvg);
    const brk = part(VP, "axisBreak", tsvg);
    brk.dataset.gap = `${TQ.Y0 - TQ.BRK - 6},${TQ.Y0 - TQ.BRK}`;
    [0, 6].forEach(d => el("line", { x1: TQ.X0 - 6, x2: TQ.X0 + 6, y1: TQ.Y0 - TQ.BRK - d + 3, y2: TQ.Y0 - TQ.BRK - d - 3, stroke: "var(--ink)", "stroke-width": 1.4 }, brk));
    T(tsvg, TQ.X0 - 4, 18, "torque (no scale)", 12);
    T(tsvg, TQ.X0, TQ.Y0 + 20, "later", 12); T(tsvg, TQ.X1 + 10, TQ.Y0 + 20, "earlier", 12, { "text-anchor": "end" });
    T(tsvg, (TQ.X0 + TQ.X1) / 2, TQ.Y0 + 40, "spark advance", 12, { "text-anchor": "middle" });
    const tg = part(VP, "torque", tsvg);
    el("polyline", { points: pts(M.tq.map(([N, W]) => [tqx(N), ty(W)])), fill: "none", stroke: "var(--ink)", "stroke-width": 2.6, "stroke-linejoin": "round", "data-curve": "torque" }, tg);
    const marks = el("g", { "data-r": "tmarks" }, tsvg);
    for (const k of ["early", "best", "late"]) { const N = F7N[k], W = M.tq.find(q => q[0] === N)[1]; el("circle", { cx: r2(tqx(N)), cy: r2(ty(W)), r: k === "best" ? 5 : 4, fill: k === "best" ? "var(--ink)" : "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.8, "data-for": k, "data-n": String(N) }, marks); }
    const bm = part(VP, "bestMark", tsvg);
    el("line", { x1: r2(tqx(F7N.best)), x2: r2(tqx(F7N.best)), y1: TQ.Y0, y2: r2(ty(M.wBest) + 6), stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "3 2" }, bm);
    lab(tsvg, "bestMark", [tqx(F7N.best), ty(M.wBest)], tqx(F7N.best) + 40, 44, "best timing", "start");
    lab(tsvg, "late", [tqx(F7N.late), ty(M.tq[0][1])], tqx(F7N.late) + 14, ty(M.tq[0][1]) + 34, "too late", "start");
    lab(tsvg, "early", [tqx(F7N.early), ty(M.tq.find(q => q[0] === F7N.early)[1])], tqx(F7N.early) + 10, ty(M.tq.find(q => q[0] === F7N.early)[1]) + 30, "too early", "end");
    attachLabels(tsvg, R("t"), VP);
    keyBox(host, VP, ["motored", "early", "best", "late", "sparks", "peakMark", "torque", "bestMark", "axisBreak"]);
    sweepSpark(host, svg, tsvg, py, ty);
  }

  /* --------------------------------------------------------------------------------- F8 Squeeze more, get more work */
  // Heywood's ideal cycle: efficiency = 1 - 1 / r^(gamma - 1), gamma = 1.3.
  const GAMMA = 1.3;
  const eff = r => 1 - 1 / Math.pow(r, GAMMA - 1);
  const F8 = { X0: 52, X1: 312, Y0: 206, Y1: 40, R0: 4, R1: 24, E1: 0.7, POINTS: [8, 10, 16] };
  const f8x = r => F8.X0 + (r - F8.R0) * (F8.X1 - F8.X0) / (F8.R1 - F8.R0);
  const f8y = e => F8.Y0 - e * (F8.Y0 - F8.Y1) / F8.E1;
  function compressionEfficiency(host) {
    host.classList.add("fig", "fig-l9");
    host.innerHTML = `<div class="l9-panels"><div class="l9-panel"><h4>Ideal-cycle efficiency against compression ratio</h4><div class="fig-engine" data-r="svg"></div></div></div>
      <p class="l9-note">Efficiency = 1 − 1 ÷ r^0.3 (gamma = 1.3, the textbook, 1988): the share of the fuel's heat that becomes work in the ideal cycle. The three points are those of the worked example "what a higher compression ratio buys". Real engines reach less.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    const svg = el("svg", { viewBox: "0 0 330 316", role: "group", "aria-label": "A chart of ideal-cycle efficiency, 0 to 0.7, against compression ratio, 4 to 24. The curve rises steeply at low ratios and flattens at high ones. Marked points: ratio 8, 0.464; ratio 10, 0.499; ratio 16, 0.565. Under the axis, bands show gasoline engines at about 8 to 12 and diesels at about 12 to 24. A note at 14: real engines gain little more above about 14." }, R("svg"));
    const pat = patterns(svg);
    el("line", { x1: F8.X0, x2: F8.X1, y1: F8.Y0, y2: F8.Y0, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
    el("line", { x1: F8.X0, x2: F8.X0, y1: F8.Y0, y2: F8.Y1 - 10, stroke: "var(--ink)", "stroke-width": 1.2 }, svg);
    for (let e = 0; e <= 0.7001; e += 0.1) { const y = f8y(e); el("line", { x1: F8.X0 - 5, x2: F8.X0, y1: r2(y), y2: r2(y), stroke: "var(--ink)" }, svg); T(svg, F8.X0 - 7, r2(y + 4), e < 0.05 ? "0" : e.toFixed(1), 12, { "text-anchor": "end" }); }
    [4, 8, 12, 16, 20, 24].forEach(r => { const x = f8x(r); el("line", { x1: r2(x), x2: r2(x), y1: F8.Y0, y2: F8.Y0 + 5, stroke: "var(--ink)" }, svg); T(svg, r2(x), F8.Y0 + 19, String(r), 12, { "text-anchor": "middle" }); });
    T(svg, F8.X1, F8.Y0 + 36, "compression ratio", 12, { "text-anchor": "end" });
    T(svg, 4, F8.Y1 - 18, "ideal efficiency", 12);
    const ec = part(VP, "effCurve", svg), cp = [];
    for (let i = 0; i <= 200; i++) { const r = F8.R0 + i * (F8.R1 - F8.R0) / 200; cp.push([f8x(r), f8y(eff(r))]); }
    el("polyline", { points: pts(cp), fill: "none", stroke: "var(--ink)", "stroke-width": 2.6, "stroke-linejoin": "round", "data-curve": "eff" }, ec);
    const where = { 8: [2, 22, "middle"], 10: [0, -12, "middle"], 16: [0, -16, "middle"] };      // 8 below its point, 10 and 16 above theirs
    F8.POINTS.forEach(r => {
      const g = part(VP, "pt" + r, svg), x = f8x(r), y = f8y(eff(r));
      el("circle", { cx: r2(x), cy: r2(y), r: 4.5, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1, "data-r": String(r) }, g);
      const [dx, dy, an] = where[r];
      T(g, r2(x + dx), r2(y + dy), eff(r).toFixed(3), 12, { "text-anchor": an, "data-value": String(r) });
    });
    // the two ranges, each a band under the axis, the gasoline engines' row first, with their words beside them
    const band = (key, a, b, y, words, tx, an, fill) => {
      const g = part(VP, key, svg);
      el("rect", { x: r2(f8x(a)), y, width: r2(f8x(b) - f8x(a)), height: 12, fill, stroke: "var(--ink)", "stroke-width": 1.2, "data-from": String(a), "data-to": String(b) }, g);
      const t = T(g, tx, y + 10, words[0], 12, { "text-anchor": an });
      el("tspan", { x: tx, dy: 14 }, t).textContent = words[1];
      return g;
    };
    band("gasBand", 8, 12, F8.Y0 + 48, ["gasoline engines,", "about 8 to 12"], f8x(12) + 6, "start", pat.burned);
    band("dieselBand", 12, 24, F8.Y0 + 78, ["diesels, about", "12 to 24"], f8x(12) - 6, "end", pat.band);
    const rn = part(VP, "realNote", svg);
    el("line", { x1: r2(f8x(14)), x2: r2(f8x(14)), y1: r2(f8y(eff(14)) - 12), y2: r2(f8y(eff(14)) + 12), stroke: "var(--ink)", "stroke-width": 1.6 }, rn);
    rn.dataset.at = "14";
    lab(svg, "realNote", [f8x(14), f8y(eff(14)) + 12], 172, 128, ["real engines: little", "further gain above", "about 14 (the", "textbook)"], "start");
    attachLabels(svg, R("svg"), VP);
    keyBox(host, VP, ["effCurve", "pt8", "pt10", "pt16", "realNote", "gasBand", "dieselBand"]);
  }

  K.register("fuel-meets-air", fuelMeetsAir);
  K.register("flame-travels", flameTravels);
  K.register("throttle-or-fuel", throttleOrFuel);
  K.register("pumping-work", pumpingWork);
  K.register("knock-preignition", knockPreignition);
  K.register("burn-fraction", burnFraction);
  K.register("spark-best", sparkBest);
  K.register("compression-efficiency", compressionEfficiency);

  window.L09Model = { valveGeom, headGeom, VG, G, SEAT_DECK, THROAT, CY, P1, crown1, drop, PATH, TCX, PLUG, along, PINJ, THROTTLE, throttlePlate,
    MIX, MIXED, F1CRANK, F1LIFT, F3S, F3CRANK, F3LIFT, CH, P2, PLUG2, crown2, gasPoly, farthest, HOT, SPARK, F2P, F5P, STRIP, sx,
    F4, F4S, pumpJ, f4y, BURN, burned, HALF, F6, f6x, f6y, pct, halfText, M7, vol, motoredP, cycle, F7N, F7, f7x, TQ, tqx, model7,
    GAMMA, eff, F8, f8x, f8y };
})();
