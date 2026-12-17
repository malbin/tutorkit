/* Figures for L07 (valves and valvetrains: the parts and how they are laid out). Uses FigureKit (figure-kit.js).
   valve-parts: an installed valve in a cut-away cylinder head, closed, and the same parts pulled apart along the stem's line;
     a switch for the seat (cut in the head, or a separate insert) and one for a rotator in place of the plain retainer. Names practice.
   lifter-types: four lifters seen along the camshaft, and an inset of a tapered lobe meeting a crowned lifter face off its center,
     with a button that lets the lobe pass and turns the lifter's mark a fixed step.
   three-spaces: the installed valve with its three spaces drawn in three patterns; one button at a time outlines the boundary a part
     makes. The worked example (a worn exhaust guide, clearance drawn too large) shows the exhaust stroke only.
   exhaust-heat: static: the paths of an exhaust valve's heat in a cut-away head, and a sodium-filled valve cut lengthwise.
   valvetrain-layouts: three layouts side by side: camshaft in the block, overhead camshaft through rocker arms, overhead camshaft
     acting directly.
   camshaft-drives: gear, chain and belt drives of a camshaft, turned together by one slider of crank angle (0 to 720 degrees). The
     camshaft's gear or sprocket has twice the teeth of the crankshaft's (20 and 40, as drawn), so its angle is half the crank angle.
     The links of the chain and the teeth of the belt move with the sprockets: the chain's length is a whole number of link pitches.
     One press ("Pull, then push", chain panel): a chain one link longer than the loop, so that its slack shows, turns two crankshaft
     turns with its tensioner backed away; the pulled side stays straight, the slack stays on the other side, and the tensioner comes
     in and takes it up (slackModel below; tools/test_fig_l07_moves.py checks it).
   end-pivot-ohc: an overhead camshaft working a valve through a rocker arm pivoting at one end; the names are hidden until asked.
   Live captions (aria-live) change only when the state they describe changes, never on every frame. Every number a figure shows
   comes from the arithmetic written in this file; tools/test_fig_l07.py recomputes it in Python.
   Parts are told apart by shape, outline and hatching, never by colour: the page draws figures inverted in the dark theme.
   Every drawing of a valve (valve-parts, three-spaces, exhaust-heat with its sodium-filled valve, valvetrain-layouts, end-pivot-ohc)
   is built from one valve-and-seat geometry (valveGeom, headGeom), and every drawn figure has a keyboard-reachable list of its parts. */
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
    if (document.getElementById("l07-figures-css")) return;
    const s = document.createElement("style");
    s.id = "l07-figures-css";
    s.textContent = `
.fig.fig-l7 { display: block; }
.l7-panels { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 18px; align-items: start; }
.l7-panel { min-width: 0; }
.l7-panel svg { width: 100%; height: auto; display: block; max-height: none; max-width: 440px; }
.l7-panel h4 { margin: 0 0 4px; font-family: var(--display); font-size: 17px; font-weight: 600; }
.l7-btns { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 0; align-items: center; }
.l7-btns button[aria-pressed="true"] { background: var(--ink); color: var(--panel); border-color: var(--ink); }
.l7-btns .l7-lab { font-size: 14px; color: var(--muted); margin-right: 2px; }
.l7-cap { margin: 8px 0 0; font-size: 14px; line-height: 1.4; min-height: 2.8em; border-left: 3px solid var(--brass); padding-left: 10px; }
.l7-note { margin: 4px 0 0; font-size: 13px; line-height: 1.45; color: var(--muted); }
.l7-read { font-family: var(--mono); font-size: 14px; line-height: 1.6; margin: 8px 0 0; }
.l7-slide { display: grid; gap: 4px; margin-top: 10px; font-family: var(--mono); font-size: 12px; color: var(--muted); }
.l7-slide input { width: 100%; accent-color: var(--brass); }
.l7-sticky { position: sticky; top: 0; z-index: 3; background: var(--panel); padding: 0 0 6px; border-bottom: 1px solid var(--line); }
.l7-keybox { margin-top: 10px; }
.l7-keybox summary { cursor: pointer; font-size: 14px; }
.l7-sw { display: inline-block; vertical-align: middle; margin-right: 6px; }
.l7-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; margin: 8px 0 0; padding: 0; list-style: none; font-size: 13px; }
.l7-legend li { display: flex; align-items: center; gap: 6px; }
.l7-legend svg { flex: none; width: 48px; height: 26px; }
.np-on .fig-l7 .l7-btns, .np-on .fig-l7 .l7-cap, .np-on .fig-l7 .l7-movebox { display: none !important; }
.l7-movebox { margin: 2px 0 6px; }
.l7-movebox .l7-btns { margin: 0 0 6px; }
.l7-saybox { display: grid; }
.l7-saybox > p { grid-area: 1 / 1; margin: 0; font-size: 14px; line-height: 1.4; border-left: 3px solid var(--brass); padding-left: 10px; }
.l7-saybox > p[aria-hidden="true"] { visibility: hidden; }
@media (min-width: 900px) { .fig-l7 .l7-panels.two { grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); } }
`;
    (document.head || document.documentElement).appendChild(s);
  })();

  const FS = 12.6;        // every drawn word is at least this many drawing units: about 11 px on a 375 px phone, where the drawings are 294 px wide
  const T = (parent, x, y, s, size, extra) => {
    const t = el("text", Object.assign({ x, y, "font-size": Math.max(size || FS, FS) }, MONO, extra || {}), parent);
    t.textContent = s; return t;
  };
  const halo = t => { t.style.paintOrder = "stroke"; t.style.stroke = "var(--panel)"; t.style.strokeWidth = "3px"; t.style.strokeLinejoin = "round"; return t; };
  const pts = a => a.map(p => p.join(",")).join(" ");
  const mirror = a => a.map(([x, y]) => [-x, y]);
  const fmt = (v, d) => { const s = (+v).toFixed(d == null ? 0 : d); return /^-0(\.0+)?$/.test(s) ? s.slice(1) : s; };
  const norm360 = d => ((d % 360) + 360) % 360;
  // a live caption is rewritten only when its words change, so a screen reader hears each state once
  const put = (box, text) => { if (box.textContent !== text) box.textContent = text; };
  const INK = { stroke: "var(--ink)" };

  // Hatching and other fills, drawn as lines and dots (never shades): one set per drawing, ids unique on the page.
  // A drawing that is redrawn in the same box keeps the same pattern ids, so that the page is the same after a redraw as before it
  // (and the ids stay unique: one box, one drawing at a time).
  const BOXIDS = new WeakMap();
  function patternId(svg) {
    const box = svg.parentNode;
    if (!box) return "l7p" + (++UID);                          // a swatch, not yet in the page: it is built once
    if (!BOXIDS.has(box)) BOXIDS.set(box, "l7p" + (++UID));
    return BOXIDS.get(box);
  }
  function patterns(svg) {
    const id = patternId(svg), defs = el("defs", {}, svg);
    const line = (p, x1, y1, x2, y2, w) => el("line", { x1, y1, x2, y2, stroke: "var(--ink)", "stroke-width": w || 1 }, p);
    const mk = (name, w, hgt, rot, draw) => { const p = el("pattern", { id: `${id}-${name}`, width: w, height: hgt, patternUnits: "userSpaceOnUse", patternTransform: `rotate(${rot})` }, defs); draw(p); };
    mk("metal", 6, 6, 45, p => line(p, 0, 0, 6, 0, 1));              // the cylinder head and the block, cut: lines at 45 degrees
    mk("guide", 5, 5, -45, p => line(p, 0, 0, 5, 0, 1));             // the valve guide, cut: lines the other way, closer
    mk("insert", 4, 4, 0, p => { line(p, 0, 0, 4, 0, 0.9); line(p, 0, 0, 0, 4, 0.9); });      // the seat insert, cut: a grid
    mk("dots", 6, 6, 0, p => el("circle", { cx: 3, cy: 3, r: 0.9, fill: "var(--ink)" }, p));  // the cylinder; sodium
    mk("hlines", 5, 5, 0, p => line(p, 0, 2.5, 5, 2.5, 0.9));       // the port
    mk("vlines", 7, 7, 0, p => line(p, 3.5, 0, 3.5, 7, 0.8));       // the space under the valve cover: upright lines, unlike the cylinder's dots
    mk("coolant", 10, 6, 0, p => el("path", { d: "M0 3 Q2.5 0 5 3 T10 3", fill: "none", stroke: "var(--ink)", "stroke-width": 0.9 }, p));
    const u = n => `url(#${id}-${n})`;
    return { metal: u("metal"), guide: u("guide"), insert: u("insert"), dots: u("dots"), hlines: u("hlines"), vlines: u("vlines"), coolant: u("coolant") };
  }
  // A small drawn swatch of a pattern for a legend, defined in the swatch's own svg so that it matches the drawing exactly.
  function swatch(kind) {
    const svg = el("svg", { viewBox: "0 0 48 26", "aria-hidden": "true", focusable: "false" });
    const p = patterns(svg);
    el("rect", { x: 1, y: 1, width: 46, height: 24, fill: p[kind], stroke: "var(--ink)", "stroke-width": 1 }, svg);
    return svg;
  }
  // An arrow from (x1, y1) to (x2, y2) with a filled head; dash for a dashed shaft.
  function arrow(parent, x1, y1, x2, y2, o) {
    o = o || {};
    const w = o.width || 1.6, len = Math.hypot(x2 - x1, y2 - y1), g = el("g", {}, parent);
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
  // A label with a dot on the part and a leader to the text. lines: one string or an array (two lines). It is hidden from
  // screen readers: the part itself is announced. anchor "start" puts the text to the right of (tx, ty), "end" to the left.
  function lab(svg, key, dot, tx, ty, lines, anchor) {
    anchor = anchor || "start";
    const arr = Array.isArray(lines) ? lines : [lines];
    const g = el("g", { "data-part": key, class: "fig-part l7-lab", "aria-hidden": "true" }, svg);
    const lx = anchor === "start" ? tx - 3 : anchor === "end" ? tx + 3 : tx, ly = anchor === "middle" ? (dot[1] < ty ? ty - 13 : ty + 7 + (arr.length - 1) * 14) : ty - 4;
    el("line", { x1: dot[0], y1: dot[1], x2: lx, y2: ly, stroke: "var(--ink)", "stroke-width": 0.9, "stroke-dasharray": "2 2" }, g);
    el("circle", { cx: dot[0], cy: dot[1], r: 2.4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1 }, g);
    const t = T(g, tx, ty, "", 12, { "text-anchor": anchor });
    arr.forEach((s, i) => { const sp = el("tspan", { x: tx, dy: i ? 14 : 0 }, t); sp.textContent = s; });
    return g;
  }

  // Places a column of labels: items {key, dot: [x, y], want (the y the text would like), text}. The text rows are stacked so that
  // no two overlap (each row takes 14 per line); the order is that of the dots from top to bottom, so the leaders do not cross.
  // Returns the lowest y used.
  function column(svg, items, x, anchor) {
    items.sort((a, b) => (a.ord != null && b.ord != null ? a.ord - b.ord : a.dot[1] - b.dot[1] || a.want - b.want));
    let next = 14, low = 0;
    items.forEach(it => {
      const lines = Array.isArray(it.text) ? it.text.length : 1;
      it.ly = Math.max(it.want, next);
      next = it.ly + (lines - 1) * 14 + 17;
      low = Math.max(low, it.ly + (lines - 1) * 14);
      lab(svg, it.key, it.dot, x, it.ly, it.text, anchor);
    });
    return low;
  }

  // A control row of buttons that each set one value (aria-pressed shows which is on).
  const seg = (label, items) => `<div class="l7-btns" role="group" aria-label="${label}"><span class="l7-lab">${label}:</span>${items.map(([k, v, text]) => `<button type="button" data-${k}="${v}" aria-pressed="false">${text}</button>`).join("")}</div>`;
  const setPressed = (root, attr, value) => root.querySelectorAll(`[data-${attr}]`).forEach(b => b.setAttribute("aria-pressed", String(b.dataset[attr] === String(value))));
  // The list of the parts drawn, under a figure, for keyboard and screen-reader users (and anyone): one entry for each part that is
  // in the figure's drawings as they are now (a shape or a label), in the order given. Rebuilt in place when a drawing changes.
  function keyBox(host, table, order) {
    const old = host.querySelector(":scope > .l7-keybox");
    if (old) old.remove();
    const box = h("details", { class: "l7-keybox" });
    box.appendChild(h("summary", {}, "List of the parts drawn, with what each does"));
    host.appendChild(box);
    const drawn = new Set([...host.querySelectorAll("svg [data-part]")].map(n => n.dataset.part)), keys = order.filter(k => drawn.has(k) && table[k]);
    box.dataset.parts = keys.join(" ");
    partsKey(box, table, keys);
    return box;
  }

  /* --------------------------------------------------------------------------------------- the valve in its head */
  // Local drawing units: the valve's axis is x = 0, y grows downward, the cylinder head's lower face (the fire deck) is y = 0 and
  // its top face y = -92. The cylinder is below (y > 0). A general example, not any engine's parts: the sizes are for the picture.
  const G = {
    HW: 60, TOP: -92, WALL: 48,                       // head half-width; head top face; the cylinder bore's radius
    GUIDE: { top: -106, bottom: -34, bore: 4.8, outer: 11 },
    PORT: -46,                                        // the port's roof over the guide's lower end
    STEM: 4, STEMTOP: -172,
    SPRING: { bottom: -92, top: -147, turns: 7 },
  };
  // ---- The valve and its seat: ONE geometry, used by every drawing of this file that shows a valve, so that they cannot disagree
  // (tools/test_fig_l07.py checks the drawn shapes against it, and the orientation from the numbers themselves).
  // A valve in the cylinder head: the stem goes up through the guide; the head is at the bottom, in the combustion chamber, and is
  // widest at its lower (cylinder-side) face, where a short straight edge (MARGIN) stands. Above that the face slopes inward going
  // up, toward the stem (45 degrees as drawn). The seat is the matching slope in the head's metal at the lower end of the port: it
  // starts R + MARGIN from the axis at the fire deck and narrows going up to the port's opening (the throat), which is narrower than
  // the valve head. So the valve can leave its seat only by moving down, into the cylinder; the spring pulls it up shut, and the
  // cylinder's pressure, pushing up on the head's lower face, presses the face harder onto the seat.
  const VG = { R: 34, MARGIN: 3, FACE: 9, BAND: 7, THROAT_Y: -14, NECK: 22 };
  const SEAT_DECK = VG.R + VG.MARGIN;                 // the seat's radius at the fire deck (the slope is x = SEAT_DECK + y)
  const THROAT = SEAT_DECK + VG.THROAT_Y;             // the port's opening at the top of the seat: 23, narrower than the head's 34
  // The valve's outline for a given stem radius, stem top and lift (lift > 0: moved down, into the cylinder, as a valve opens).
  // Right side from the bottom: the lower face's edge (R, 0), the margin up to the face's lower edge A, the face up and inward to its
  // upper edge B, then a curve (sampled, so the outline is a plain polygon) into the stem.
  function valveGeom(o) {
    o = Object.assign({ stem: G.STEM, stemTop: G.STEMTOP, lift: 0 }, o || {});
    const { R, MARGIN: M, FACE: F, BAND: W } = VG, s = o.stem, L = o.lift, r2 = v => Math.round(v * 100) / 100;
    const A = [R, -M], B = [R - F, -M - F], C = [s + 8, B[1] - 4], E = [s, B[1] - VG.NECK];
    const curve = [];
    for (let i = 1; i <= 10; i++) { const t = i / 10, u = 1 - t; curve.push([u * u * B[0] + 2 * t * u * C[0] + t * t * E[0], u * u * B[1] + 2 * t * u * C[1] + t * t * E[1]]); }
    const right = [[R, 0], A, B, ...curve];                                   // bottom to neck
    const mv = p => [r2(p[0]), r2(p[1] + L)];
    const head = [...right.slice().reverse(), ...mirror(right)].map(mv);      // the valve head, closed across the neck
    const outline = [[s, o.stemTop], ...right.slice().reverse(), ...mirror(right), [-s, o.stemTop]].map(mv);
    const face = [A, B, [B[0] - W, B[1]], [A[0] - W, A[1]]].map(mv);          // the face, a band W wide, right side
    return { head, outline, face, A: mv(A), B: mv(B), neck: r2(E[1] + L), stem: s, top: r2(o.stemTop + L), lift: L };
  }
  // The head's metal at the valve, as polygons (right half and left half) with the port cut out; the port leaves at the right edge.
  // insert: the seat is a separate ring, and the metal has the ring's recess cut out of it.
  function headGeom(insert) {
    const D = SEAT_DECK, TY = VG.THROAT_Y, T = THROAT, I = 44, IY = -17;      // the insert ring: out to x = 44, up to y = -17
    const floor = [[G.HW, -28], [52, -26], [45, -22], [31, IY]];               // the port's floor on the right, from the edge in
    const wall = [[-42, G.PORT], [-42, -25], [-31, IY]];                       // the port's wall on the left, from the roof down
    const up = [[-G.HW, G.TOP], [G.HW, G.TOP], [G.HW, -66], [30, -58], [11, G.PORT], ...wall,
      ...(insert ? [[-I, IY], [-I, 0]] : [[-T, TY], [-D, 0]]), [-G.HW, 0]];
    const low = [...floor, ...(insert ? [[I, IY], [I, 0]] : [[T, TY], [D, 0]]), [G.HW, 0]];
    const port = [[-T, TY], ...wall.slice().reverse(), [11, G.PORT], [30, -58], [G.HW, -66], ...floor, [T, TY]];
    const ring = [[D, 0], [T, TY], [31, IY], [I, IY], [I, 0]];                 // the insert's section, right side
    const band = [[D, 0], [T, TY], [T + 6, TY], [D + 6, 0]];                   // a seat cut in the head: the slope's band of metal
    return { up, low, port, ring, band, cone: [[D, 0], [T, TY]] };
  }
  const HEAD = headGeom(false), HEAD_INS = headGeom(true), PORT_VOID = HEAD.port;
  const SEAL = stem => [[stem, -124], [stem + 5, -124], [stem + 7, -112], [13, -104], [12, -100], [10, -101], [stem, -106]];   // inside the spring (its coils' inner edge is at 14.3)
  // The worked example's worn guide (bore 9, outer 12; the stem is the normal one, G.STEM, as in every other drawing): the seal's
  // inner edge is on the stem, it sits on the guide's top end, its skirt round the guide's outside (x 12 to 13, still inside the
  // spring), so that it neither cuts into the guide's wall nor reaches the coils.
  const WORN = { bore: 9, outer: 12 };
  const SEAL_WORN = [[G.STEM, -124], [G.STEM + 5, -124], [G.STEM + 7, -112], [13, -107], [13, -101], [WORN.outer, -101], [WORN.outer, -106], [G.STEM, -106]];

  const CUR = { t: null };       // the table of part names in use: the real one, or a plain one while names are hidden (end-pivot-ohc)
  const VP = {
    head: ["Cylinder head", "The casting on top of the cylinder. It carries the valve seats and guides and has the ports in it."],
    chamber: ["Combustion chamber", "The space above the piston and below the cylinder head and the closed valves, where the fuel burns."],
    port: ["Port", "The passage in the head that air goes in by, or exhaust gas goes out by. The valve head closes it off from the cylinder."],
    valveHead: ["Valve head", "The wide, round end of the valve. It closes the opening between the port and the cylinder."],
    valveFace: ["Valve face", "The angled band round the edge of the valve head. It is the part that touches the seat."],
    valveStem: ["Valve stem", "The long, thin rod of the valve. It slides in the valve guide. The valve moves along its stem to open and close."],
    valveSeat: ["Valve seat", "The ring in the cylinder head that the face closes against. Face and seat are ground at nearly the same angle; the engine's manual gives both."],
    seatInsert: ["Valve seat insert", "A seat made as a separate ring of a metal suited to the heat, pressed into the head. It has its own hatching in the drawing."],
    valveGuide: ["Valve guide", "The bore in the head that the stem slides in, a close fit. Here it is drawn as a tube pressed into the head; it can also be part of the head casting."],
    stemSeal: ["Valve stem seal", "A small seal over the stem at the top of the guide. It acts like an umbrella: most of the oil running down the stem is kept away from the guide."],
    valveSpring: ["Valve spring", "A coil spring round the stem. It keeps the valve closed until the cam opens it."],
    retainer: ["Valve spring retainer", "The cup at the top of the spring that holds the spring on the stem."],
    keepers: ["Valve keepers", "Two small wedge-shaped pieces that lock the retainer onto the stem."],
    spCyl: ["Cylinder", "The space below the closed valve, over the piston: high pressure and flame during compression and power."],
    spCover: ["Space under the valve cover", "The space at the top of the guide, above the cylinder head, closed in by the valve cover, with oil splashed about. TM 9-8000 counts it as part of the crankcase area."],
    gearsT: ["Timing gears", "Two gears that mesh directly: a small one on the crankshaft and one twice its size on the camshaft. The teeth are cut at a slant (helical)."],
    sprocket: ["Sprocket", "A toothed wheel on a shaft that a chain or toothed belt runs over. The camshaft's has twice the teeth of the crankshaft's, as drawn."],
    chainT: ["Timing chain", "A chain that links the crankshaft sprocket and the camshaft sprocket."],
    beltT: ["Timing belt", "A toothed belt reinforced against stretching that links the sprockets. Used on overhead camshaft engines (TM 9-8000)."],
    tensioner: ["Tensioner", "Presses on the loose side of the chain or belt to keep it tight. Drawn as a rubbing block for the chain and an idler wheel for the belt; the real part's design is not drawn."],
    pullSide: ["Pulling side", "The side of the chain or belt that carries the pull from the crankshaft sprocket to the camshaft sprocket."],
    looseSide: ["Loose side", "The side that is mostly loose. A chain or belt can only pull; the tensioner presses on this side."],
    crankshaft: ["Crankshaft", "Seen end-on. It turns twice for each turn of the camshaft."],
    thrustPlate: ["Thrust plate", "A plate bolted to the front of the block that keeps the camshaft from moving endwise (TM 9-8000)."],
    gearFace: ["Gear", "The camshaft's gear, bolted to the front of the camshaft. Its rear face rides against the thrust plate."],
    blockFront: ["Block", "The front of the cylinder block, cut. The camshaft turns in its bearings in the block."],
    pivotPost: ["Post the arm turns on", "A post under one end of the rocker arm. The arm rests on it and turns there. A general example: what this post is on a real engine is in that engine's manual."],
    rockerShaft: ["Rocker shaft", "The shaft a rocker arm turns on. Drawn in section, end-on, with hatching."],
    camshaft: ["Camshaft", "The shaft that carries the cam lobes. Seen end-on here, with the round part of the cam toward the lifter or rocker arm, so the valve is closed."],
    camLobe: ["Cam lobe", "The raised part of a cam that pushes on the lifter or rocker arm."],
    pushrod: ["Pushrod", "A rod that carries the push from the lifter up to the rocker arm."],
    lifter: ["Lifter", "The part that rides on the cam lobe."],
    rockerArm: ["Rocker arm", "A lever that turns on its shaft: the push on one end becomes a push on the other."],
    adjScrew: ["Adjusting screw", "A screw in the rocker arm, held by a locknut. Turning it sets the gap (lash). Where it sits on a particular engine is in that engine's manual."],
    lashGap: ["Gap (lash)", "The valve lash: a small gap left in the valve train while the valve is closed. Drawn far larger than a real one."],
    shim: ["Valve shim", "A thin disc whose thickness sets the gap (lash). TM 9-8000 shows it between the lobe and the lifter; where it sits on a particular engine is in that engine's manual."],
    blockPart: ["Block", "The cylinder block, below the dashed line."],
    sodiumValve: ["Sodium-filled valve", "A valve made hollow through the head and stem and partly filled with sodium, a metal that is liquid at running temperature (TM 9-8000). Drawn with a thicker stem than a real one so that the hollow shows."],
    sodium: ["Sodium", "The metal sealed inside the hollow valve, partly filling it. It is liquid at running temperature (TM 9-8000)."],
    gas: ["Burnt gas", "Hot burnt gas in the cylinder, below the closed valve. It heats the valve head on its cylinder side."],
    coolant: ["Coolant passage", "A passage cast in the head for liquid coolant to flow through, near the valve seat and guide on a liquid-cooled engine."],
    rotator: ["Valve rotator", "Used on the exhaust valves of many heavy-duty engines: it turns the valve a little as it works. Drawn here only as a two-piece retainer; its inside is not drawn."],
  };


  // ---- the pieces, each drawn where it sits in the head (the pulled-apart views move them along the stem's line)
  const solid = { fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1, "stroke-linejoin": "round" };
  const outline = (w) => ({ fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": w || 1.4, "stroke-linejoin": "round" });
  const both = (g, ptsList, attrs) => [1, -1].forEach(s => el("polygon", Object.assign({ points: pts(ptsList.map(([x, y]) => [s * x, y])) }, attrs), g));
  const PIECE = {
    keepers(g) { const p = part(CUR.t, "keepers", g); both(p, [[4, -166], [10.4, -166], [9.2, -152], [4, -152]], solid); return p; },
    retainer(g) { const p = part(CUR.t, "retainer", g); both(p, [[10.4, -166], [17, -166], [18, -155], [27, -153], [27, -147], [9.2, -147], [9.2, -152]], outline()); return p; },
    rotator(g) {
      const p = part(CUR.t, "rotator", g);
      both(p, [[9.2, -147], [27, -147], [27, -152], [9.2, -152]], outline());
      both(p, [[9.2, -153.5], [27, -153.5], [24, -158], [18, -158], [17, -166], [10.4, -166]], outline());
      return p;
    },
    spring(g) {
      const p = part(CUR.t, "valveSpring", g), S = G.SPRING, pitch = (S.bottom - S.top) / S.turns, wire = [];
      for (let i = 0; i < S.turns; i++) { const y = S.bottom - 4 - i * pitch; wire.push([17, y], [-17, y - pitch / 2]); }
      el("polyline", { points: pts(wire), fill: "none", stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }, p);
      wire.forEach(([x, y]) => el("circle", { cx: x, cy: y, r: 2.7, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, p));
      return p;
    },
    seal(g, stem, worn) { const p = part(CUR.t, "stemSeal", g); both(p, worn ? SEAL_WORN : SEAL(stem), solid); return p; },
    guide(g, pat, bore, outer) {
      const p = part(CUR.t, "valveGuide", g);
      [1, -1].forEach(s => {
        const a = { x: Math.min(s * bore, s * outer), y: G.GUIDE.top, width: outer - bore, height: G.GUIDE.bottom - G.GUIDE.top };
        el("rect", Object.assign({ fill: "var(--panel)", stroke: "none" }, a), p);
        el("rect", Object.assign({ fill: pat.guide, stroke: "var(--ink)", "stroke-width": 1.2 }, a), p);
      });
      return p;
    },
    valve(g, stem) {                                   // the valve, closed, from the one geometry (valveGeom)
      const V = valveGeom({ stem });
      const vh = part(CUR.t, "valveHead", g);
      el("polygon", { points: pts(V.head), "data-vg": "head", fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, vh);
      const vf = part(CUR.t, "valveFace", g);
      both(vf, V.face, { fill: "transparent", stroke: "transparent", "stroke-width": 5, "stroke-linejoin": "round" });   // a larger area to tap on a phone
      both(vf, V.face, Object.assign({ "data-vg": "face" }, solid));
      const vs = part(CUR.t, "valveStem", g);
      el("rect", { x: -stem, y: G.STEMTOP, width: 2 * stem, height: V.neck + 2 - G.STEMTOP, fill: "var(--panel)", stroke: "none" }, vs);
      [-stem, stem].forEach(x => el("line", { x1: x, y1: G.STEMTOP, x2: x, y2: V.neck + 2, stroke: "var(--ink)", "stroke-width": 1.6 }, vs));
      el("line", { x1: -stem, y1: G.STEMTOP, x2: stem, y2: G.STEMTOP, stroke: "var(--ink)", "stroke-width": 1.6 }, vs);
    },
    seat(g, insert, pat) {
      const H = headGeom(insert);
      if (insert) { const p = part(CUR.t, "seatInsert", g); both(p, H.ring, { fill: "var(--panel)", stroke: "none" }); both(p, H.ring, { "data-vg": "ring", fill: pat.insert, stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }); return p; }
      const p = part(CUR.t, "valveSeat", g);
      both(p, H.band, { fill: "transparent", stroke: "transparent", "stroke-width": 4, "stroke-linejoin": "round" });   // a larger area to tap on a phone
      both(p, H.band, { "data-vg": "seat", fill: "transparent", stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "2 1.5" });
      return p;
    },
    metal(g, pat, insert, lowOnly) {                   // the head's metal round the valve (lowOnly: the piece below the port, both sides)
      const H = headGeom(insert), p = part(CUR.t, "head", g);
      const polys = lowOnly ? [H.low, mirror(H.low)] : [H.up, H.low];
      polys.forEach(poly => el("polygon", { points: pts(poly), fill: "var(--panel)", stroke: "none" }, p));
      polys.forEach(poly => el("polygon", { points: pts(poly), "data-vg": "metal", fill: pat.metal, stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }, p));
      return p;
    },
  };

  CUR.t = VP;
  // Draws the installed valve in its cut-away head into g (parts named by VP). o: seat "cut" | "insert"; rotator; worn (a guide
  // bore drawn much too wide); spaces (three patterns, for the three spaces); coolant (passages, for the exhaust valve's heat).
  function section(svg, g, o) {
    const pat = patterns(svg), worn = !!o.worn;
    const bore = worn ? WORN.bore : G.GUIDE.bore, outer = worn ? WORN.outer : G.GUIDE.outer, stem = G.STEM;   // only the bore is worn
    if (o.spaces) {                                                        // the spaces first: they lie under the drawing's lines
      const sp = el("g", { class: "l7-spaces" }, g);
      el("rect", { x: -G.WALL, y: 0, width: 2 * G.WALL, height: 50, fill: pat.dots }, sp);
      el("polygon", { points: pts(PORT_VOID), fill: pat.hlines }, sp);
      el("rect", { x: -G.HW, y: o.coverTop, width: 2 * G.HW, height: -o.coverTop + G.TOP, fill: pat.vlines }, sp);
    }
    const cb = part(CUR.t, "chamber", g);                                   // the combustion chamber: an open space, tappable
    el("rect", { x: -G.WALL, y: 0, width: 2 * G.WALL, height: 50, fill: "transparent" }, cb);
    [-G.WALL, G.WALL].forEach(x => el("line", { x1: x, y1: 0, x2: x, y2: 50, stroke: "var(--ink)", "stroke-width": 1.2 }, cb));
    PIECE.metal(g, pat, o.seat === "insert");
    if (o.coolant) {
      const cg = part(CUR.t, "coolant", g);
      COOLANT.forEach(([x, y, w, hh]) => {
        el("rect", { x, y, width: w, height: hh, rx: 5, fill: "var(--panel)", stroke: "none" }, cg);
        el("rect", { x, y, width: w, height: hh, rx: 5, fill: pat.coolant, stroke: "var(--ink)", "stroke-width": 1.2 }, cg);
      });
    }
    const pg = part(CUR.t, "port", g);                                        // under the valve's parts, over the head's lines
    el("polygon", { points: pts(PORT_VOID), fill: "transparent" }, pg);
    PIECE.seat(g, o.seat === "insert", pat);
    PIECE.guide(g, pat, bore, outer);
    PIECE.valve(g, stem);
    PIECE.seal(g, stem, worn);
    PIECE.spring(g);
    el("line", { x1: -26, y1: G.TOP, x2: 26, y2: G.TOP, stroke: "var(--ink)", "stroke-width": 1.4 }, g);   // the spring's seat on the head's top face
    if (o.rotator) PIECE.rotator(g); else PIECE.retainer(g);
    PIECE.keepers(g);
    return pat;
  }
  const COOLANT = [[33, -84, 22, 12], [-56, -84, 26, 28], [46, -20, 10, 15]];

  /* ------------------------------------------------------------------------------------------------ F1 A valve and its parts */
  // Label slots, in the drawing's own units: [key, dot, label y, side]. Right labels start at RX, left labels end at LX.
  const F1 = { W: 330, H: 270, X0: 152, Y0: 232, RX: 226, LX: 78 };
  function valveParts(host) {
    host.classList.add("fig", "fig-l7");
    host.innerHTML = `<div class="l7-panels two">
      <div class="l7-panel"><h4>Installed, valve closed</h4><div class="fig-engine" data-r="inst"></div></div>
      <div class="l7-panel" data-r="apartBox"><h4>The same parts, pulled apart</h4><div class="fig-engine" data-r="apart"></div></div></div>
      ${seg("Seat", [["seat", "cut", "Cut in the head"], ["seat", "insert", "Separate insert"]])}
      ${seg("Pulled-apart view", [["apart", "on", "Shown"], ["apart", "off", "Hidden"]])}
      ${seg("Retainer", [["rot", "plain", "Plain retainer"], ["rot", "rotator", "Some heavy-duty exhaust valves"]])}
      <p class="l7-cap" aria-live="polite" data-r="cap"></p>
      <p class="l7-note">A general example, not any engine's parts. The sizes are drawn for the picture.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    const st = { seat: "cut", apart: "on", rot: "plain" };
    function names() {
      const seat = st.seat === "insert" ? "seatInsert" : "valveSeat", ret = st.rot === "rotator" ? "rotator" : "retainer";
      return ["valveHead", "valveFace", "valveStem", seat, "valveGuide", "stemSeal", "valveSpring", ret, "keepers", "port", "head", "chamber"];
    }
    const SI = 1.2;
    function installed() {
      const box = R("inst"); box.textContent = "";
      const svg = el("svg", { viewBox: `0 0 ${F1.W} ${F1.H}`, role: "group", "aria-label": "An installed valve in a cut-away cylinder head, valve closed, seen from the side: the valve head at the bottom, widest at its lower face, with its angled face resting on the seat at the lower end of the port; the guide round the stem; and the stem seal, spring, retainer and keepers at the top of the stem" }, box);
      const g = el("g", { transform: `translate(${F1.X0} ${F1.Y0}) scale(${SI})` }, svg);
      section(svg, g, { seat: st.seat, rotator: st.rot === "rotator" });
      const P = (x, y) => [F1.X0 + x * SI, F1.Y0 + y * SI], seatKey = st.seat === "insert" ? "seatInsert" : "valveSeat", retKey = st.rot === "rotator" ? "rotator" : "retainer";
      const item = (key, x, y, text, dy) => { const d = P(x, y); return { key, dot: d, want: d[1] + (dy || 0), text }; };
      const right = [
        item("valveStem", 0, -169, "Valve stem", -6), item("keepers", 7, -162, "Valve keepers"),
        item(retKey, 22, -150, st.rot === "rotator" ? "Valve rotator" : ["Valve spring", "retainer"]), item("valveSpring", 17, -121.5, "Valve spring"),
        item("stemSeal", 11, -103, ["Valve stem", "seal"]), item("head", 50, -78, ["Cylinder", "head"]), item("port", 44, -52, "Port"), item("valveGuide", 8, -40, "Valve guide"),
      ];
      const left = [
        st.seat === "insert" ? item(seatKey, -39, -8, ["Valve seat", "insert"], 2) : item(seatKey, -35, -4, "Valve seat", 4), item("valveFace", -26.5, -7.5, "Valve face", 18),
        item("valveHead", -10, -5, "Valve head", 28), item("chamber", -34, 30, ["Combustion", "chamber"], 20),
      ];
      left.forEach((it, i) => { it.ord = i; });
      const low = Math.max(column(svg, right, F1.RX, "start"), column(svg, left, F1.LX, "end"));
      svg.setAttribute("viewBox", `0 0 ${F1.W} ${Math.max(F1.Y0 + 52 * SI, low + 12)}`);
      attachLabels(svg, box, VP);
    }
    // pulled apart: each piece moved along the stem's line, in the order they go together (top to bottom): keepers, retainer,
    // spring, stem seal, guide, the head cut through the seat (and the insert, if there is one), the valve
    const SC = 0.7;
    const SHIFT = { keepers: 168, retainer: 196, spring: 211, seal: 254, guide: 272, head: 282, insert: 302, valve: 488 };
    function apart() {
      const box = R("apart"); box.textContent = "";
      const svg = el("svg", { viewBox: `0 0 ${F1.W} 372`, role: "group", "aria-label": "The same parts pulled apart along the stem's line, from the top: the keepers, the retainer, the spring, the stem seal, the guide, the head cut through the seat, and the valve" }, box);
      const pat = patterns(svg), ax = 100, ay = 4;
      const mv = dy => el("g", { transform: `translate(${ax} ${ay + dy * SC}) scale(${SC})` }, svg);
      PIECE.keepers(mv(SHIFT.keepers));
      if (st.rot === "rotator") PIECE.rotator(mv(SHIFT.retainer)); else PIECE.retainer(mv(SHIFT.retainer));
      PIECE.spring(mv(SHIFT.spring));
      PIECE.seal(mv(SHIFT.seal), G.STEM);
      PIECE.guide(mv(SHIFT.guide), pat, G.GUIDE.bore, G.GUIDE.outer);
      const hg = mv(SHIFT.head);
      PIECE.metal(hg, pat, st.seat === "insert", true);             // with an insert, the head piece has the ring's recess cut out
      if (st.seat !== "insert") PIECE.seat(hg, false, pat);          // with an insert, the ring is the seat: the head piece carries no seat of its own
      if (st.seat === "insert") PIECE.seat(mv(SHIFT.insert), true, pat);
      PIECE.valve(mv(SHIFT.valve), G.STEM);
      el("line", { x1: ax, y1: ay - 2, x2: ax, y2: ay + 490 * SC, stroke: "var(--ink)", "stroke-width": 0.8, "stroke-dasharray": "2 4" }, svg);   // the line the parts are pulled along
      const at = (x, y, k) => [ax + x * SC, ay + (y + SHIFT[k]) * SC], retKey = st.rot === "rotator" ? "rotator" : "retainer";
      const item = (key, d, text, dy) => ({ key, dot: d, want: d[1] + (dy || 0), text });
      const items = [
        item("keepers", at(7, -160, "keepers"), "Valve keepers"), item(retKey, at(22, -150, "retainer"), st.rot === "rotator" ? "Valve rotator" : ["Valve spring", "retainer"]),
        item("valveSpring", at(17, -120, "spring"), "Valve spring"), item("stemSeal", at(11, -103, "seal"), ["Valve stem", "seal"]),
        item("valveGuide", at(8, -70, "guide"), "Valve guide"), item("head", at(52, -14, "head"), ["Cylinder", "head"], -6),
        st.seat === "insert" ? item("seatInsert", at(38, -8, "insert"), ["Valve seat", "insert"], 8) : item("valveSeat", at(36, -4, "head"), "Valve seat", 8),
        item("valveStem", at(0, -100, "valve"), "Valve stem"), item("valveFace", at(26, -7.5, "valve"), "Valve face", -10), item("valveHead", at(12, -5, "valve"), "Valve head", 6),
      ];
      const low = column(svg, items, 190, "start");
      svg.setAttribute("viewBox", `0 0 ${F1.W} ${Math.max(ay + 490 * SC, low + 12)}`);
      attachLabels(svg, box, VP);
    }
    const key = () => keyBox(host, VP, names());
    function caption() {
      const a = st.seat === "insert" ? "The seat is a separate ring of its own metal, pressed into the head (drawn with its own hatching). Many seats are cut in the head itself." : "The seat is cut in the head itself, as many are.";
      const b = st.rot === "rotator" ? " The retainer is shown as a rotator, a two-piece retainer used on some heavy-duty exhaust valves; its inside is not drawn." : " The retainer is the plain cup that holds the spring.";
      const c = st.apart === "on" ? " The drawing \"The same parts, pulled apart\" shows them moved apart along the stem's line." : "";
      put(R("cap"), a + b + c);
    }
    function render(what) {
      if (what.inst) installed();
      if (what.apart) { R("apartBox").hidden = st.apart === "off"; if (st.apart === "on") apart(); else R("apart").textContent = ""; }
      key(); caption();
      setPressed(host, "seat", st.seat); setPressed(host, "apart", st.apart); setPressed(host, "rot", st.rot);
    }
    host.addEventListener("click", e => {
      const b = e.target.closest && e.target.closest("button[data-seat],button[data-apart],button[data-rot]");
      if (!b || !host.contains(b)) return;
      for (const k of ["seat", "apart", "rot"]) if (b.dataset[k] != null) st[k] = b.dataset[k];
      render({ inst: !!(b.dataset.seat || b.dataset.rot), apart: true });
    });
    render({ inst: true, apart: true });
  }

  /* ------------------------------------------------------------------------------------------------ F2 Lifter types */
  // Taper and crown, drawn much too large to be seen (the caption says so). The face is an arc of radius R whose lowest point is
  // at x = 0; the lobe's surface is a line tilted by THETA. The line touches the arc where the arc's slope equals the line's slope,
  // at x = -R sin(THETA): off the face's center, on the side the lobe's surface rises toward. lifterContact() is the one place
  // this is computed; the test repeats it.
  const LIFT = { R: 150, THETA: -6, STEP: 25, HALF: 42 };
  function lifterContact(R, thetaDeg) {
    const th = rad(thetaDeg), x = -R * Math.sin(th), y = -R + Math.sqrt(R * R - x * x);
    return { x, y, slope: Math.tan(th) };
  }
  const VL = {
    mech: ["Mechanical lifter", "A solid lifter: a plain barrel that rides on the cam lobe and pushes on a pushrod or the valve. It has no oil inside."],
    mushroom: ["Mushroom lifter", "A mechanical lifter whose foot is wider than its body, like a mushroom's cap. Seen in TM 9-8000's drawing of mechanical lifters."],
    roller: ["Roller lifter", "A lifter with a roller on an axle at its foot, where it meets the lobe."],
    hydraulic: ["Hydraulic lifter", "A lifter that has oil in it to take up the gap. Drawn here only in outline: its inside is in Lesson 8."],
    lobe: ["Cam lobe", "The raised part of the cam that pushes the lifter. Here it is cut across, with the round part of the cam toward the lifter, so the valve is closed."],
    taper: ["Slight taper on the lobe", "TM 9-8000 says the lobe is ground with a slight taper (across its width). Here the taper is drawn far larger than any real one, so that it can be seen."],
    crown: ["Crowned face", "TM 9-8000 says the lifter's face is slightly crowned: curved, not flat. Drawn here much more curved than a real one."],
    contact: ["Contact off center", "The place where the lobe meets the face: to one side of the face's center (TM 9-8000)."],
  };
  function lifterTypes(host) {
    host.classList.add("fig", "fig-l7");
    host.innerHTML = `<div class="l7-panels">
      <div class="l7-panel"><h4>Four kinds of lifter</h4><div class="fig-engine" data-r="four"></div></div>
      <div class="l7-panel"><h4>Why a flat-faced lifter turns</h4><div class="fig-engine" data-r="inset"></div>
        <div class="l7-btns"><button type="button" data-act="pass">Lobe passes</button><button type="button" data-act="reset">Back to start</button></div>
        <p class="l7-cap" aria-live="polite" data-r="cap"></p></div></div>
      <p class="l7-note">Taper, crown and the size of each turn are drawn much larger than they are on a real engine. Nothing else moves.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    let passes = 0;
    const turn = n => (n * LIFT.STEP) % 360;
    // the four, in a 2 x 2 grid: each lifter stands on a cut section of the camshaft, round part up
    (function four() {
      const svg = el("svg", { viewBox: "0 0 330 336", role: "group", "aria-label": "Four kinds of lifter, each standing on a cam lobe seen end-on: mechanical, mushroom, roller and hydraulic" }, R("four"));
      const cell = (cx, y0, kind) => {
        const g = el("g", {}, svg), foot = y0 + 78, cy = foot + 20;
        const cam = part(VL, "lobe", g), r = 20, d = 38, a = Math.acos(r / d);
        const tp = [[cx + r * Math.sin(a), cy + r * Math.cos(a)], [cx - r * Math.sin(a), cy + r * Math.cos(a)]];
        el("path", { d: `M${cx},${cy + d} L${tp[0][0]},${tp[0][1]} A${r},${r} 0 1 0 ${tp[1][0]},${tp[1][1]} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, cam);
        el("circle", { cx, cy, r: 2.2, fill: "var(--ink)" }, cam);
        const body = part(VL, kind, g);
        if (kind === "mech" || kind === "hydraulic") {
          el("rect", { x: cx - 13, y: y0 + 30, width: 26, height: 48, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, rx: 1, "stroke-dasharray": kind === "hydraulic" ? "4 3" : null }, body);
          if (kind === "mech") el("line", { x1: cx - 13, y1: y0 + 36, x2: cx + 13, y2: y0 + 36, stroke: "var(--ink)", "stroke-width": 1 }, body);
        } else if (kind === "mushroom") {
          el("path", { d: `M${cx - 8},${y0 + 30} L${cx + 8},${y0 + 30} L${cx + 8},${foot - 12} L${cx + 20},${foot - 6} L${cx + 20},${foot} L${cx - 20},${foot} L${cx - 20},${foot - 6} L${cx - 8},${foot - 12} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, body);
        } else {
          const rc = 10;
          el("path", { d: `M${cx - 13},${y0 + 30} L${cx + 13},${y0 + 30} L${cx + 13},${foot - rc - 6} L${cx + 15},${foot - rc - 6} L${cx + 15},${foot - rc + 6} L${cx - 15},${foot - rc + 6} L${cx - 15},${foot - rc - 6} L${cx - 13},${foot - rc - 6} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, body);
          el("circle", { cx, cy: foot - rc, r: rc, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, body);
          el("circle", { cx, cy: foot - rc, r: 2.6, fill: "var(--ink)" }, body);                  // the axle, seen end-on: it runs along the camshaft
        }
        return { g, foot, cy };
      };
      const cells = [[82, 0, "mech", "Mechanical lifter"], [248, 0, "mushroom", "Mushroom lifter"], [82, 172, "roller", "Roller lifter"], [248, 172, "hydraulic", "Hydraulic lifter"]];
      cells.forEach(([cx, y0, kind, name]) => {
        cell(cx, y0, kind);
        lab(svg, kind, [cx + 6, y0 + 38], cx, y0 + 12, name, "middle");
      });
      lab(svg, "lobe", [82 + 9, 0 + 78 + 20 + 30], 82, 150, "Cam lobe", "middle");
      T(svg, 248, 172 + 149, "inside: Lesson 8", 12, { "text-anchor": "middle" });
      // the section of lobe is drawn once as a labelled part for tooltips; the others are tappable as drawn
      attachLabels(svg, R("four"), VL);
    })();
    // the inset: side view of the lobe meeting the crowned face, and the face seen from below
    const insetSvg = el("svg", { viewBox: "0 0 330 330", role: "group", "aria-label": "A flat-faced lifter on a tapered cam lobe, side view, and the lifter's face from below with a mark that turns" }, R("inset"));
    const C = lifterContact(LIFT.R, LIFT.THETA), cx0 = 92, fy = 78;                 // the face's lowest point is at (cx0, fy)
    (function side() {
      const g = el("g", { transform: `translate(${cx0} ${fy})` }, insetSvg), HALF = LIFT.HALF;
      const sag = x => -LIFT.R + Math.sqrt(LIFT.R * LIFT.R - x * x);
      const lp = part(VL, "crown", g);
      el("path", { d: `M${-HALF},${-56} L${HALF},${-56} L${HALF},${sag(HALF)} A${LIFT.R},${LIFT.R} 0 0 1 ${-HALF},${sag(HALF)} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, lp);
      // the lobe: a strip tilted so that its surface is tangent to the face at (C.x, C.y)
      const lb = part(VL, "taper", g), th = LIFT.THETA;
      const strip = el("g", { transform: `translate(${C.x} ${C.y}) rotate(${th})` }, lb);
      el("rect", { x: -88, y: 0, width: 176, height: 30, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, strip);
      [-60, -30, 0, 30, 60].forEach(x => el("line", { x1: x, y1: 4, x2: x, y2: 12, stroke: "var(--ink)", "stroke-width": 1 }, strip));
      el("circle", { cx: C.x, cy: C.y, r: 3, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1.2 }, g);
    })();
    lab(insetSvg, "taper", [cx0 + C.x + 52, fy + C.y + 14 + 52 * Math.tan(rad(LIFT.THETA))], 214, fy + 60, ["Slight taper", "on the lobe"], "start");
    lab(insetSvg, "crown", [cx0 + 36, fy + (-LIFT.R + Math.sqrt(LIFT.R * LIFT.R - 36 * 36)) - 1], 214, fy - 28, ["Crowned face"], "start");
    lab(insetSvg, "contact", [cx0 + C.x, fy + C.y], 214, fy + 14, ["Contact off", "center"], "start");
    // the face from below: the contact stays where the lobe is; the lifter, with its mark, turns under it
    const bx = cx0, by = 238, br = LIFT.HALF;
    T(insetSvg, bx, by - br - 12, "The face from below", 12, { "text-anchor": "middle" });
    el("circle", { cx: bx, cy: by, r: br, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, insetSvg);
    el("line", { x1: bx - 5, y1: by, x2: bx + 5, y2: by, stroke: "var(--ink)", "stroke-width": 1 }, insetSvg);
    el("line", { x1: bx, y1: by - 5, x2: bx, y2: by + 5, stroke: "var(--ink)", "stroke-width": 1 }, insetSvg);
    el("circle", { cx: bx + C.x, cy: by, r: 3.4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1.2 }, insetSvg);
    const markG = el("g", { "data-mark": "0" }, insetSvg);
    el("line", { x1: bx, y1: by - br + 2, x2: bx, y2: by - br + 14, stroke: "var(--ink)", "stroke-width": 3, "stroke-linecap": "round" }, markG);
    el("path", { d: `M${bx - 50},${by - 18} A54,54 0 0 1 ${bx - 22},${by - 48}`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.5 }, insetSvg);
    el("polygon", { points: `${bx - 22},${by - 48} ${bx - 31},${by - 46} ${bx - 26},${by - 38}`, fill: "var(--ink)" }, insetSvg);
    el("line", { x1: bx - 60, y1: by + br + 18, x2: bx - 60, y2: by + br + 6, stroke: "var(--ink)", "stroke-width": 3, "stroke-linecap": "round" }, insetSvg);
    T(insetSvg, bx - 48, by + br + 17, "= mark on the lifter", 12);
    el("circle", { cx: bx - 60, cy: by + br + 31, r: 3.4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1.2 }, insetSvg);
    T(insetSvg, bx - 48, by + br + 35, "= where the lobe touches", 12);
    attachLabels(insetSvg, R("inset"), VL);
    keyBox(host, VL, ["mech", "mushroom", "roller", "hydraulic", "lobe", "taper", "crown", "contact"]);
    function caption() {
      put(R("cap"), passes === 0
        ? "Press \"Lobe passes\" to let the lobe go by once. The lobe meets the face off its center, and the lifter turns a small step each time."
        : `The lobe has passed ${passes} time${passes === 1 ? "" : "s"}. The mark has turned ${turn(passes)}° from where it started, as drawn.`);
    }
    function render() {
      markG.setAttribute("transform", `rotate(${turn(passes)} ${bx} ${by})`);
      markG.dataset.mark = String(turn(passes));
      caption();
    }
    host.addEventListener("click", e => {
      const b = e.target.closest && e.target.closest("button[data-act]");
      if (!b || !host.contains(b)) return;
      passes = b.dataset.act === "pass" ? passes + 1 : 0;
      render();
    });
    render();
  }

  /* ------------------------------------------------------------------------------------------------ F3 Three spaces at a valve */
  const F3 = { W: 330, X0: 150, Y0: 270, S: 1.35, RX: 238, LX: 66 };
  const F3STATES = {
    none: "Three spaces meet at every valve: the cylinder, the port and the space under the valve cover. Press a button to outline one boundary.",
    face: "Face on seat: separates the cylinder from the port.",
    guide: "Guide's close fit: separates the port from the space under the valve cover.",
    seal: "Stem seal: keeps most of the oil running down the stem away from the guide; it does not hold the cylinder's pressure.",
    worn: "Worked example, a worn exhaust guide (the clearance is drawn far too large): on the exhaust stroke, gas from the port goes up the guide, past the stem and its seal, to the space under the valve cover.",
  };
  function threeSpaces(host) {
    host.classList.add("fig", "fig-l7");
    host.innerHTML = `<div class="l7-panels two"><div class="l7-panel"><div class="fig-engine" data-r="svg"></div></div>
      <div class="l7-panel"><ul class="l7-legend" data-r="legend" aria-label="The three spaces and how each is drawn"></ul>
      <div class="l7-btns" role="group" aria-label="Boundary to outline"><button type="button" data-b="face" aria-pressed="false">Face on seat</button><button type="button" data-b="guide" aria-pressed="false">Guide's close fit</button><button type="button" data-b="seal" aria-pressed="false">Stem seal</button><button type="button" data-b="worn" aria-pressed="false">Worked example: worn exhaust guide</button></div>
      <p class="l7-cap" aria-live="polite" data-r="cap"></p></div></div>
      <p class="l7-note">A general example, not any engine's parts. The valve is closed in every view.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    [["dots", "Cylinder"], ["hlines", "Port"], ["vlines", "Space under the valve cover (the crankcase area)"]].forEach(([k, t]) => {
      const li = h("li"); li.appendChild(swatch(k)); li.appendChild(document.createTextNode(t)); R("legend").appendChild(li);
    });
    let st = "none", svg = null;
    function draw() {
      const box = R("svg"); box.textContent = "";
      const worn = st === "worn", S = F3.S;
      svg = el("svg", { viewBox: `0 0 ${F3.W} 340`, role: "group", "aria-label": "The valve in its head, closed, with three spaces drawn in three patterns: the cylinder below the valve head, the port beside it, and the space under the valve cover above the head" }, box);
      const g = el("g", { transform: `translate(${F3.X0} ${F3.Y0}) scale(${S})` }, svg);
      section(svg, g, { seat: "cut", spaces: true, worn, coverTop: -171 });   // the cover's pattern starts below its label
      // the boundary outlined: a heavy line over a light underlay so that it stands out on the hatching
      const ov = el("g", { "pointer-events": "none", "aria-hidden": "true" }, g);
      const heavy = (d, closed) => {
        el("path", { d, fill: "none", stroke: "var(--panel)", "stroke-width": 8, "stroke-linecap": "round", "stroke-linejoin": "round" }, ov);
        el("path", { d, fill: "none", stroke: "var(--ink)", "stroke-width": 4, "stroke-linecap": "round", "stroke-linejoin": "round" }, ov);
      };
      const V = valveGeom();
      if (st === "face") [1, -1].forEach(sg => heavy(`M${sg * V.A[0]},${V.A[1]} L${sg * V.B[0]},${V.B[1]}`));     // where the face touches the seat
      if (st === "guide") [1, -1].forEach(sg => heavy(`M${sg * G.GUIDE.bore},-104 L${sg * G.GUIDE.bore},-36`));
      if (st === "seal") [1, -1].forEach(sg => heavy("M" + SEAL(G.STEM).map(([x, y]) => `${sg * x},${y}`).join(" L") + " Z"));
      // the gas: up the clearance to just under the seal, and on past the seal into the space under the valve cover (the seal does
      // not hold the gas); each arrow on a light underlay so that it reads across the hatching and the spring's coils
      if (worn) [6.5, -6.5].forEach(x => [[-38, -103.5], [-125.5, -142]].forEach(([y1, y2]) => {   // midway between stem (4) and bore (9)
        el("line", { x1: x, y1, x2: x, y2, stroke: "var(--panel)", "stroke-width": 4.5 }, ov);
        arrow(ov, x, y1, x, y2, { width: 1.8, head: 6 });
      }));
      // labels for the three spaces (and, in the worked example, the stroke)
      const P = (x, y) => [F3.X0 + x * S, F3.Y0 + y * S];
      const right = [{ key: "port", dot: P(46, -38), want: P(46, -38)[1] + 4, text: "Port" }];
      halo(lab(svg, "spCover", P(34, -150), F3.W / 2, 14, ["Space under the valve cover", "(the crankcase area)"], "middle").querySelector("text"));
      const left = [{ key: "spCyl", dot: P(-30, 34), want: P(-30, 34)[1] + 4, text: "Cylinder" }];
      column(svg, right, F3.RX, "start"); column(svg, left, F3.LX, "end");
      if (worn) { const t = halo(T(svg, F3.LX, P(0, -125)[1], "", 12, { "text-anchor": "end" })); ["exhaust", "stroke"].forEach((w, i) => { const sp = el("tspan", { x: F3.LX, dy: i ? 14 : 0 }, t); sp.textContent = w; }); }
      attachLabels(svg, box, VP);
    }
    function render() {
      draw();
      put(R("cap"), F3STATES[st]);
      host.querySelectorAll("[data-b]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.b === st)));
      host.dataset.state = st;
    }
    host.addEventListener("click", e => {
      const b = e.target.closest && e.target.closest("button[data-b]");
      if (!b || !host.contains(b)) return;
      st = st === b.dataset.b ? "none" : b.dataset.b;
      render();
    });
    render();
    keyBox(host, VP, ["spCyl", "port", "spCover", "valveHead", "valveFace", "valveStem", "valveSeat", "valveGuide", "stemSeal", "valveSpring", "retainer", "keepers", "head", "chamber"]);   // the same parts in every state
  }

  /* ------------------------------------------------------------------------------------------------ F4 Where an exhaust valve's heat goes */
  const SODIUM_FILL = 0.5;     // the fraction of the hollow's height that the sodium fills, drawn once and never changed
  // the heat paths' descriptions say what each path is; they do not say when a path stops working (the lesson's Explore question)
  const HEAT = Object.assign({
    face: ["Heat through the face", "From the valve head through the face into the seat, and on into the head toward the coolant passages."],
    stem: ["Heat up the stem", "From the valve head up the stem, and across into the guide."],
  }, VP);
  function exhaustHeat(host) {
    host.classList.add("fig", "fig-l7");
    host.innerHTML = `<div class="l7-panels two"><div class="l7-panel"><h4>Exhaust valve, closed</h4><div class="fig-engine" data-r="a"></div></div>
      <div class="l7-panel"><h4>A sodium-filled valve, cut lengthwise</h4><div class="fig-engine" data-r="b"></div></div></div>
      <p class="l7-note">General examples, not any engine's parts. The sodium-filled valve is drawn with a thicker stem than a real one so that the hollow shows. Dashed arrows show where heat goes.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    // left: the head and valve of F1 (cut seat, no insert), coolant passages, burnt gas below, dashed heat arrows
    (function a() {
      const S = 1.15, X0 = 159, Y0 = 222, LX = 84, RX = 230;
      const svg = el("svg", { viewBox: "0 0 330 280", role: "group", "aria-label": "An exhaust valve closed in a cut-away head with coolant passages, hot burnt gas below the valve head, and dashed arrows for the heat: in from the gas, out through the face into the seat, and up the stem into the guide" }, R("a"));
      const g = el("g", { transform: `translate(${X0} ${Y0}) scale(${S})` }, svg);
      section(svg, g, { seat: "cut", coolant: true });
      const gas = part(CUR.t, "gas", g);
      [14, 26, 38].forEach((y, i) => el("path", { d: `M-42,${y} q5,-5 10,0 t10,0 t10,0 t10,0 t10,0 t10,0 t10,0 t10,0`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.3, transform: `translate(${i % 2 ? 4 : 0} 0)` }, gas));
      const dash = { dash: "5 3", width: 1.8, head: 7 };
      const ar = el("g", { "pointer-events": "none", "aria-hidden": "true" }, g);
      [[0, 15, 0, 3], [-46, 15, -46, 3]].forEach(([x1, y1, x2, y2]) => arrow(ar, x1, y1, x2, y2, dash));     // heat in from the gas
      arrow(ar, 22, -4, 45, -11, dash);                                                                       // out through the face into the seat and the head, toward the coolant
      arrow(ar, 0, -28, 0, -78, dash);                                                                        // up the stem
      arrow(ar, 3, -62, 10, -62, Object.assign({}, dash, { head: 5, dash: "3 2" }));                          // across to the guide
      const P = (x, y) => [X0 + x * S, Y0 + y * S];
      const right = [{ key: "face", dot: P(34, -7.5), want: P(34, -7.5)[1] + 14, text: ["heat through", "the face into", "the seat"] }];
      const left = [
        { key: "coolant", dot: P(-44, -72), want: P(-44, -72)[1] - 14, text: ["Coolant", "passages"] },
        { key: "stem", dot: P(0, -52), want: P(0, -52)[1] + 8, text: ["heat up the", "stem into", "the guide"] },
        { key: "gas", dot: P(-30, 26), want: P(-30, 26)[1] + 4, text: "burnt gas" },
      ];
      left.forEach((it, i) => { it.ord = i; });
      column(svg, right, RX, "start"); column(svg, left, LX, "end");
      attachLabels(svg, R("a"), HEAT);
    })();
    // right: the sodium-filled valve, drawn with its own proportions
    (function b() {
      const svg = el("svg", { viewBox: "0 0 330 250", role: "group", "aria-label": "A sodium-filled valve cut lengthwise: the head and stem are hollow, the lower part of the hollow holds sodium, and a two-headed arrow in the hollow joins head and stem" }, R("b"));
      const uid = patternId(svg) + "-cavity", pat = patterns(svg), g = el("g", { transform: "translate(90 214)" }, svg);
      // the same valve geometry as every other drawing here (head widest at its lower face, face sloping inward going up), with a
      // thicker stem so that the hollow shows; the hollow keeps a wall of at least 4 units all round
      const V = valveGeom({ stem: 9, stemTop: -190 });
      const cav = "M-5,-150 L5,-150 L5,-38 Q9,-18 21,-10 L24,-7 L24,-5 L-24,-5 L-24,-7 L-21,-10 Q-9,-18 -5,-38 Z";
      const v = part(CUR.t, "sodiumValve", g);
      el("polygon", { points: pts(V.outline), "data-vg": "outline", fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.8, "stroke-linejoin": "round" }, v);
      [1, -1].forEach(sg => el("line", { x1: sg * V.A[0], y1: V.A[1], x2: sg * V.B[0], y2: V.B[1], "data-vg": "faceline", stroke: "var(--ink)", "stroke-width": 3.4, "stroke-linecap": "round" }, v));   // the face
      const cl = el("clipPath", { id: uid }, svg); el("path", { d: cav }, cl);
      const top = -5 - SODIUM_FILL * (150 - 5);                              // the sodium fills the lower SODIUM_FILL of the hollow
      const na = part(CUR.t, "sodium", g);
      el("path", { d: cav, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.3 }, na);
      el("g", { "clip-path": `url(#${uid})` }, na).appendChild(h("rect", {}));
      const clipped = na.lastChild; clipped.textContent = "";
      el("rect", { x: -40, y: top, width: 80, height: 40 - top, fill: pat.dots }, clipped);
      el("line", { x1: -40, y1: top, x2: 40, y2: top, stroke: "var(--ink)", "stroke-width": 1.2 }, clipped);
      const ar = el("g", { "pointer-events": "none", "aria-hidden": "true" }, g);
      arrow(ar, 0, -24, 0, -128, { width: 1.6, head: 7, back: true });
      lab(svg, "sodium", [90 + 12, 214 - 9], 190, 214 - 16, "Sodium", "start");
      lab(svg, "sodiumValve", [90 + 7, 214 - 168], 190, 214 - 172, ["Sodium-filled", "valve"], "start");
      const say = T(svg, 190, 214 - 100, "", 12);
      ["sodium carries", "heat from head", "to stem"].forEach((w, i) => { const sp = el("tspan", { x: 190, dy: i ? 15 : 0 }, say); sp.textContent = w; });
      el("line", { x1: 190 - 4, y1: 214 - 100 - 4, x2: 91, y2: 214 - 76, stroke: "var(--ink)", "stroke-width": 0.9, "stroke-dasharray": "2 2" }, svg);
      el("circle", { cx: 90, cy: 214 - 76, r: 2.4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1 }, svg);
      attachLabels(svg, R("b"), VP);
    })();
    keyBox(host, HEAT, ["gas", "face", "stem", "coolant", "valveHead", "valveFace", "valveStem", "valveSeat", "valveGuide", "stemSeal", "valveSpring", "retainer", "keepers", "port", "head", "chamber", "sodiumValve", "sodium"]);
  }

  /* ------------------------------------------------------------------------------------------------ F5 Three ways from cam to valve */
  // How each layout opens the valve (tools/test_fig_l07.py works it out again from the drawn positions): the lobe pushes the part it
  // touches away from the camshaft's center when its nose comes round. Each cam is drawn with its nose pointing away from that part.
  //   1 camshaft in the block: cam under the lifter, so the lifter and pushrod go up; the rocker arm turns on its shaft, between the
  //     pushrod end and the valve end, so the valve end goes down.
  //   2 overhead camshaft through a rocker arm turning on a shaft in its middle (Heywood's Fig. 13-23 type III): the cam is UNDER
  //     the arm's far end and pushes it up, so the end over the valve, with its adjusting screw, goes down.
  //   3 overhead camshaft acting directly: cam over the shim and lifter, so they and the valve go straight down.
  //   (end-pivot-ohc: cam over the middle of an arm that turns on a post at its other end: the arm's middle goes down and its free
  //   end, over the valve, goes down further.)
  // Every drawn cam, rocker shaft, follower and valve carries its position (data-centre, data-nose, data-pivot, data-contact,
  // data-axis), written from the same numbers that draw it, so that the test reads the drawing, not a separate description.
  const L5 = { W: 330, VX: 176, PX: 98, DECK: 215, S: 0.8, RX: 230, LX: 80, PIV: 138 };
  const xy = (x, y) => `${+x.toFixed(2)},${+y.toFixed(2)}`;
  // one valve, spring and head section, the same in each panel; px is where the pushrod passage would be (panel 1 only)
  function valveSet(svg, ext, noLine) {
    const pat = patterns(svg), { VX, DECK, S, PX } = L5;
    const hatch = (x, y, w, hgt) => { el("rect", { x, y, width: w, height: hgt, fill: "var(--panel)", stroke: "none" }, svg); el("rect", { x, y, width: w, height: hgt, fill: pat.metal, stroke: "var(--ink)", "stroke-width": 1.4 }, svg); };
    if (ext === "post") hatch(PX - 14, DECK - 74, VX - 48 - (PX - 14), 74);
    if (ext === true) {                                      // the block and the head round the pushrod passage, cut
      hatch(PX - 14, DECK - 74, VX - 48 - (PX - 14), 74);
      hatch(PX - 14, DECK, VX - 38.4 - (PX - 14), 78);
      hatch(VX + 38.4, DECK, 9.6, 36);
    }
    if (!noLine) el("line", { x1: 6, y1: DECK, x2: L5.W - 8, y2: DECK, stroke: "var(--ink)", "stroke-width": 1.4, "stroke-dasharray": "7 4" }, svg);      // where the head meets the block
    const g = el("g", { transform: `translate(${VX} ${DECK}) scale(${S})`, "data-axis": String(VX) }, svg);
    PIECE.metal(g, pat, false);
    PIECE.seat(g, false, pat);
    PIECE.guide(g, pat, G.GUIDE.bore, G.GUIDE.outer);
    PIECE.valve(g, G.STEM);
    PIECE.spring(g);
    el("line", { x1: -26, y1: G.TOP, x2: 26, y2: G.TOP, stroke: "var(--ink)", "stroke-width": 1.4 }, g);
    PIECE.retainer(g); PIECE.keepers(g);
    return pat;
  }
  const L5Y = { barTop: 54, barBot: 66, stemTop: L5.DECK + G.STEMTOP * L5.S };    // the stem's top end on the screen: 77.4
  const CAM = { r: 16, d: 30 };                         // the round part's radius and the nose's distance from the center
  // the cam seen end-on, center (cx, cy); nose "up" or "down" (the round part faces the other way, toward the part it works)
  function camAt(parent, cx, cy, nose) {
    const { r, d } = CAM, a = Math.acos(r / d), sg = nose === "up" ? -1 : 1;
    const g = part(CUR.t, "camshaft", parent);
    g.setAttribute("data-centre", xy(cx, cy)); g.setAttribute("data-nose", xy(cx, cy + sg * d));
    const t1 = [cx + r * Math.sin(a), cy + sg * r * Math.cos(a)], t2 = [cx - r * Math.sin(a), cy + sg * r * Math.cos(a)];
    el("path", { d: `M${cx},${cy + sg * d} L${t1[0]},${t1[1]} A${r},${r} 0 1 ${sg < 0 ? 1 : 0} ${t2[0]},${t2[1]} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, g);
    el("circle", { cx, cy, r: 2.2, fill: "var(--ink)" }, g);
    return g;
  }
  // a bar on a shaft in its middle (at PIV), with an adjusting screw at x = o.screwX reaching down to o.tip, and an optional pad
  // under its right end (o.pad deep)
  function rocker(parent, o) {
    const { PIV } = L5, y0 = L5Y.barTop, y1 = L5Y.barBot, pad = o.pad || 0;
    const arm = part(CUR.t, "rockerArm", parent);
    el("path", { d: pad ? `M${o.x0},${y0} L${o.x1},${y0} L${o.x1},${y1 + pad} L${o.x1 - 16},${y1 + pad} L${o.x1 - 16},${y1} L${o.x0},${y1} Z` : `M${o.x0},${y0} L${o.x1},${y0} L${o.x1},${y1} L${o.x0},${y1} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, arm);
    if (o.contact) arm.setAttribute("data-contact", xy(o.contact[0], o.contact[1]));
    const pat = o.pat, sh = part(CUR.t, "rockerShaft", parent);
    sh.setAttribute("data-pivot", xy(PIV, (y0 + y1) / 2));
    el("circle", { cx: PIV, cy: (y0 + y1) / 2, r: 8, fill: "var(--panel)", stroke: "none" }, sh);
    el("circle", { cx: PIV, cy: (y0 + y1) / 2, r: 8, fill: pat.metal, stroke: "var(--ink)", "stroke-width": 1.6 }, sh);
    const sc = part(CUR.t, "adjScrew", parent), x = o.screwX;
    sc.setAttribute("data-x", String(x));
    el("rect", { x: x - 3, y: y0 - 4, width: 6, height: o.tip - (y0 - 4), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, sc);
    el("rect", { x: x - 7, y: y0 - 10, width: 14, height: 6, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, sc);
    return { y0, y1 };
  }
  const L5ORDER = ["camshaft", "camLobe", "lifter", "shim", "pushrod", "rockerArm", "rockerShaft", "adjScrew", "lashGap", "valveHead", "valveFace", "valveStem", "valveSeat", "valveGuide", "valveSpring", "retainer", "keepers", "head", "blockPart"];
  function valveTrainLayouts(host) {
    host.classList.add("fig", "fig-l7");
    host.innerHTML = `<div class="l7-panels">
      <div class="l7-panel"><h4>Camshaft in the block</h4><div class="fig-engine" data-r="p1"></div></div>
      <div class="l7-panel"><h4>Overhead camshaft, through rocker arms</h4><div class="fig-engine" data-r="p2"></div></div>
      <div class="l7-panel"><h4>Overhead camshaft, acting directly</h4><div class="fig-engine" data-r="p3"></div></div></div>
      <p class="l7-note">General examples, not any engine's parts. Valves closed; the round part of each cam is toward the part it works. When the lobe's nose comes round, each layout pushes the valve down, into the cylinder. The gaps (lash) are drawn larger than real ones. Not drawn: stem seals, valve covers, bearings, oil passages.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    const { VX, PX, DECK, RX, LX, PIV } = L5;
    const lloc = (svg, key, d, y, text) => lab(svg, key, d, LX, y, text, "end");
    const rloc = (svg, key, d, y, text) => lab(svg, key, d, RX, y, text, "start");
    const jointLabel = (svg, y) => { const t = T(svg, RX - 8, y, "", 12); ["cylinder head", "/ block"].forEach((w, i) => { const sp = el("tspan", { x: RX - 8, dy: i ? 14 : 0 }, t); sp.textContent = w; }); };
    const common = (svg, jointY) => {                          // the labels the three panels share
      rloc(svg, "valveSpring", [VX + 14, DECK - 100], DECK - 94, ["Valve spring"]);
      rloc(svg, "valveHead", [VX + 16, DECK - 7], DECK - 6, "Valve");
      rloc(svg, "head", [VX + 36, DECK - 64], DECK - 58, ["Cylinder", "head"]);
      jointLabel(svg, jointY || DECK + 15);
    };
    // 1: camshaft in the block
    (function p1() {
      const svg = el("svg", { viewBox: `0 0 ${L5.W} 362`, role: "group", "aria-label": "Camshaft in the block: the camshaft low in the block with a lifter on it, a pushrod up through the block and head, and a rocker arm on a rocker shaft above the head. When the lobe's nose comes round it pushes the lifter and pushrod up; the rocker arm turns on its shaft, and its other end pushes the valve down, open. The adjusting screw is at the pushrod end; the gap is at the valve end." }, R("p1"));
      const pat = valveSet(svg, true);
      // passage and pushrod
      el("rect", { x: PX - 5, y: DECK - 74, width: 10, height: 74 + 78 + 0, fill: "var(--panel)", stroke: "none" }, svg);
      el("rect", { x: PX - 12, y: DECK + 48, width: 24, height: 32, fill: "var(--panel)", stroke: "none" }, svg);
      const ly0 = DECK + 52, ly1 = DECK + 74;
      const pr = part(CUR.t, "pushrod", svg);
      el("rect", { x: PX - 3, y: L5Y.barBot + 4, width: 6, height: ly0 - (L5Y.barBot + 4), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, pr);
      const lf = part(CUR.t, "lifter", svg);
      lf.setAttribute("data-contact", xy(PX, ly1));
      el("rect", { x: PX - 10, y: ly0, width: 20, height: ly1 - ly0, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, lf);
      camAt(svg, PX, ly1 + CAM.r, "down");
      rocker(svg, { x0: PX - 12, x1: VX + 12, screwX: PX, pad: 6, pat, tip: L5Y.barBot + 4 });
      // labels
      lab(svg, "adjScrew", [PX - 3, L5Y.barTop - 8], LX + 6, 14, ["Adjusting", "screw: sets", "the lash"], "end");
      rloc(svg, "rockerShaft", [PIV, 60], 24, ["Rocker shaft"]);
      rloc(svg, "rockerArm", [VX + 6, L5Y.barTop + 2], 50, ["Rocker arm"]);
      rloc(svg, "lashGap", [VX + 7, 75], 78, "gap (lash)");
      lloc(svg, "pushrod", [PX, 150], 154, "Pushrod");
      lloc(svg, "head", [PX - 11, DECK - 38], DECK - 36, ["Cylinder", "head"]);
      lloc(svg, "blockPart", [PX - 11, DECK + 22], DECK + 26, "Block");
      lloc(svg, "lifter", [PX - 8, ly0 + 10], ly0 + 12, "Lifter");
      lloc(svg, "camshaft", [PX - 11, ly1 + 14], ly1 + 18, "Camshaft");
      lloc(svg, "camLobe", [PX + 2, ly1 + 38], ly1 + 46, ["Cam lobe"]);
      common(svg, DECK + 50);                                  // below the strip of block to the right of the cylinder
      attachLabels(svg, R("p1"), VP);
    })();
    // 2: overhead camshaft, through a rocker arm turning on a shaft in its middle: the cam under the arm's far end
    (function p2() {
      const svg = el("svg", { viewBox: `0 0 ${L5.W} 262`, role: "group", "aria-label": "Overhead camshaft through rocker arms: the camshaft in the cylinder head, under one end of a rocker arm that turns on a rocker shaft in its middle. When the lobe's nose comes round it pushes that end up; the arm turns on its shaft, and its other end, with the adjusting screw over the valve stem, pushes the valve down, open. The gap is under the screw." }, R("p2"));
      const pat = valveSet(svg, "post");                      // the head reaches out under the camshaft: the head carries it
      camAt(svg, PX, L5Y.barBot + CAM.r, "down");
      rocker(svg, { x0: PX - 14, x1: VX + 12, screwX: VX, pat, tip: L5Y.stemTop - 4, contact: [PX, L5Y.barBot] });
      lab(svg, "rockerShaft", [PIV, 57], PIV, 30, "Rocker shaft", "middle");
      lloc(svg, "camshaft", [PX - 12, L5Y.barBot + 14], L5Y.barBot + 18, "Camshaft");
      lloc(svg, "camLobe", [PX + 2, L5Y.barBot + CAM.r + 22], L5Y.barBot + 50, ["Cam lobe"]);
      rloc(svg, "adjScrew", [VX + 4, L5Y.barTop - 7], 14, ["Adjusting", "screw: sets", "the lash"]);
      rloc(svg, "rockerArm", [VX + 8, L5Y.barTop + 3], 62, "Rocker arm");
      rloc(svg, "lashGap", [VX + 6, L5Y.stemTop - 2], 82, "gap (lash)");
      common(svg);
      attachLabels(svg, R("p2"), VP);
    })();
    // 3: overhead camshaft, acting directly
    (function p3() {
      const svg = el("svg", { viewBox: `0 0 ${L5.W} 262`, role: "group", "aria-label": "Overhead camshaft acting directly: the camshaft right over the valve, a lifter over the valve stem and spring retainer, and a thin shim between the lobe and the lifter, with a gap above the shim. When the lobe's nose comes round it pushes the shim and lifter, and with them the valve, straight down, open." }, R("p3"));
      valveSet(svg, false);
      const top = 68, stem = L5Y.stemTop, gap = 4, lf = part(CUR.t, "lifter", svg);
      el("path", { d: `M${VX - 29},96 L${VX - 29},${top} L${VX + 29},${top} L${VX + 29},96 L${VX + 25},96 L${VX + 25},${stem} L${VX - 25},${stem} L${VX - 25},96 Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, lf);
      const sh = part(CUR.t, "shim", svg);
      sh.setAttribute("data-contact", xy(VX, top - 3.4));
      el("rect", { x: VX - 13, y: top - 3.4, width: 26, height: 3.4, fill: "var(--ink)", stroke: "var(--ink)", "stroke-width": 1 }, sh);
      const cy = top - 3.4 - gap - CAM.r;
      camAt(svg, VX, cy, "up");
      lloc(svg, "camLobe", [VX + 3, cy - 22], 14, "Cam lobe");
      lloc(svg, "camshaft", [VX - 12, cy + 2], 46, "Camshaft");
      lloc(svg, "lifter", [VX - 27, 84], 90, "Lifter");
      rloc(svg, "lashGap", [VX + 10, top - 3.4 - gap / 2], 26, "gap (lash)");
      rloc(svg, "shim", [VX + 13, top - 1.7], 64, ["Valve shim:", "sets the lash"]);
      common(svg);
      attachLabels(svg, R("p3"), VP);
    })();
    keyBox(host, VP, L5ORDER);
  }

  /* ------------------------------------------------------------------------------------------------ F7 Gears, chain and belt */
  // The arithmetic of the drive, in one place (tools/test_fig_l07.py repeats it): sprocket radii in the ratio 1 : 2 with 20 and 40
  // teeth (as drawn), so the camshaft turns at half the crankshaft's angle. A chain or belt of N pitches runs round both: its
  // length is exactly N pitches, and the centers' distance D is the one that makes the loop that long (found by bisection).
  const D7 = { R1: 40, R2: 80, T1: 20, T2: 40, N: 56 };
  function loopLength(D, r1, r2) { const b = Math.asin((r2 - r1) / D); return 2 * D * Math.cos(b) + r1 * (Math.PI - 2 * b) + r2 * (Math.PI + 2 * b); }
  function driveModel(o) {
    o = Object.assign({}, D7, o || {});
    const pitch = 2 * Math.PI * o.R1 / o.T1, want = o.N * pitch;
    let lo = o.R2 - o.R1 + 1e-6, hi = 1000;
    for (let i = 0; i < 200; i++) { const mid = (lo + hi) / 2; if (loopLength(mid, o.R1, o.R2) < want) lo = mid; else hi = mid; }
    const D = (lo + hi) / 2, beta = Math.asin((o.R2 - o.R1) / D), Lt = D * Math.cos(beta);
    const aC = o.R1 * (Math.PI - 2 * beta), aK = o.R2 * (Math.PI + 2 * beta);
    return { r1: o.R1, r2: o.R2, N: o.N, pitch, L: want, D, beta, Lt, aC, aK, sK: Lt + aC + Lt, gearD: o.R1 + o.R2 };
  }
  // The point and direction of travel at arc length s along the loop (traveling clockwise: down the right run, round the crank
  // sprocket at the bottom, up the left run, over the cam sprocket at the top). The crank sprocket is at (0, 0), the camshaft's at (0, -D).
  function loopAt(m, s) {
    const { r1, r2, D, beta, Lt, aC, aK } = m, L = m.L;
    s = ((s % L) + L) % L;
    if (s < Lt) {
      const x0 = r2 * Math.cos(beta), y0 = -D + r2 * Math.sin(beta), x1 = r1 * Math.cos(beta), y1 = r1 * Math.sin(beta), u = s / Lt;
      return { x: x0 + (x1 - x0) * u, y: y0 + (y1 - y0) * u, tx: (x1 - x0) / Lt, ty: (y1 - y0) / Lt };
    }
    if (s < Lt + aC) { const a = beta + (s - Lt) / r1; return { x: r1 * Math.cos(a), y: r1 * Math.sin(a), tx: -Math.sin(a), ty: Math.cos(a) }; }
    if (s < 2 * Lt + aC) {
      const x0 = -r1 * Math.cos(beta), y0 = r1 * Math.sin(beta), x1 = -r2 * Math.cos(beta), y1 = -D + r2 * Math.sin(beta), u = (s - Lt - aC) / Lt;
      return { x: x0 + (x1 - x0) * u, y: y0 + (y1 - y0) * u, tx: (x1 - x0) / Lt, ty: (y1 - y0) / Lt };
    }
    const a = Math.PI - beta + (s - 2 * Lt - aC) / r2;
    return { x: r2 * Math.cos(a), y: -D + r2 * Math.sin(a), tx: -Math.sin(a), ty: Math.cos(a) };
  }
  const MODEL = driveModel();
  const TENSION = { chain: 3.1, belt: 2.7 };     // how far each tensioner's face is from the run's line: the roller's radius, half the belt's width
  const STATION = 0.42;                          // where the tensioner presses: this share of the loose side's length up from the crankshaft sprocket
  /* "Pull, then push": the shape of a chain one link longer than the loop (N + 1 pitches), the extra link drawn so that the slack
     can be seen. The pulled side (the right run, from the camshaft sprocket down to the crankshaft sprocket) is always the straight
     tangent line: the pull holds it tight. The loose side is laid out round the tensioner's face, a straight piece of length 2 * half
     at offset mo from the loose side's straight line (outward positive) centered at STATION: from the crankshaft sprocket the chain
     leaves along the tangent through the face's lower end E1, runs along the face, and from its upper end E2 along the tangent onto
     the camshaft sprocket. Whatever the chain has beyond that path (the slack) is shared between the two free pieces, each drawn as a
     curve bowing outward whose length is its straight length plus its share. Every link stays on the path at a whole number of
     pitches from the first, so the links on each sprocket stay in its teeth: on the crankshaft sprocket at the same angles as the
     drawing's chain, on the camshaft sprocket one tooth further round (the extra link). */
  function slackModel(m) {
    const { r1, r2, D, beta, Lt } = m, p = m.pitch, Lc = (m.N + 1) * p, half = 17;
    const A2 = [r2 * Math.cos(beta), -D + r2 * Math.sin(beta)], A1 = [r1 * Math.cos(beta), r1 * Math.sin(beta)];
    const S1 = [-r1 * Math.cos(beta), r1 * Math.sin(beta)], S2 = [-r2 * Math.cos(beta), -D + r2 * Math.sin(beta)];
    const u = [(S2[0] - S1[0]) / Lt, (S2[1] - S1[1]) / Lt], nOut = [u[1], -u[0]];
    const TAU = 2 * Math.PI, dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
    // the angle (screen, clockwise from the right) where the chain leaves the crankshaft sprocket for point P, or reaches the camshaft's
    function tan1(P) { const d = Math.hypot(P[0], P[1]); if (d <= r1) return NaN; let f = Math.atan2(P[1], P[0]) - Math.acos(r1 / d); while (f < beta) f += TAU; while (f > beta + TAU) f -= TAU; return f; }
    function tan2(P) { const q = [P[0], P[1] + D], d = Math.hypot(q[0], q[1]); if (d <= r2) return NaN; let f = Math.atan2(q[1], q[0]) + Math.acos(r2 / d); f = ((f % TAU) + TAU) % TAU; return f; }
    const onRun = (t, mo) => [S1[0] + u[0] * Lt * t + nOut[0] * mo, S1[1] + u[1] * Lt * t + nOut[1] * mo];
    function frame(mo) {                        // the path with no slack through the face at offset mo
      const M = onRun(STATION, mo), E1 = [M[0] - u[0] * half, M[1] - u[1] * half], E2 = [M[0] + u[0] * half, M[1] + u[1] * half];
      const f1 = tan1(E1), f2 = tan2(E2), B1 = [r1 * Math.cos(f1), r1 * Math.sin(f1)], B2 = [r2 * Math.cos(f2), -D + r2 * Math.sin(f2)];
      const len = Lt + r1 * (f1 - beta) + dist(B1, E1) + 2 * half + dist(E2, B2) + r2 * (TAU + beta - f2);
      return { M, E1, E2, f1, f2, B1, B2, len: isNaN(len) ? Infinity : len };
    }
    // the offset between near (path shorter than want) and far (longer, or impossible) where the path is exactly want long
    const solve = (near, far, want) => { for (let i = 0; i < 80; i++) { const c = (near + far) / 2; if (frame(c).len < want) near = c; else far = c; } return (near + far) / 2; };
    const mTaut = solve(0, -40, Lc);            // inward: the tensioner pressing in, the chain tight all round
    const mFree = solve(0, 40, m.L + 0.5 * p);  // outward: the loose side hanging out, the face not yet touching
    // a straight piece, or a curve from P0 to P1 bowing outward by its share of slack (a quadratic curve, length found by tabulation)
    function piece(P0, P1, extra) {
      const L0 = dist(P0, P1), w = [(P1[0] - P0[0]) / L0, (P1[1] - P0[1]) / L0], no = [w[1], -w[0]];
      if (!(extra > 1e-6)) return { len: L0, at: s => { const t = Math.max(0, Math.min(1, s / L0)); return { x: P0[0] + (P1[0] - P0[0]) * t, y: P0[1] + (P1[1] - P0[1]) * t, tx: w[0], ty: w[1] }; } };
      const table = k => { const C = [(P0[0] + P1[0]) / 2 + no[0] * k, (P0[1] + P1[1]) / 2 + no[1] * k], acc = [0]; let prev = P0;
        const pt = t => [(1 - t) * (1 - t) * P0[0] + 2 * (1 - t) * t * C[0] + t * t * P1[0], (1 - t) * (1 - t) * P0[1] + 2 * (1 - t) * t * C[1] + t * t * P1[1]];
        for (let i = 1; i <= 64; i++) { const q = pt(i / 64); acc.push(acc[i - 1] + dist(prev, q)); prev = q; }
        return { C, pt, acc }; };
      let lo = 0, hi = 3 * L0, tb;
      for (let i = 0; i < 50; i++) { const k = (lo + hi) / 2; tb = table(k); if (tb.acc[64] < L0 + extra) lo = k; else hi = k; }
      tb = table((lo + hi) / 2);
      const len = tb.acc[64];
      return { len, at: s => {
        s = Math.max(0, Math.min(len, s));
        let i = 1; while (i < 64 && tb.acc[i] < s) i++;
        const t = (i - 1 + (s - tb.acc[i - 1]) / Math.max(1e-9, tb.acc[i] - tb.acc[i - 1])) / 64, q = tb.pt(t);
        const dx = 2 * (1 - t) * (tb.C[0] - P0[0]) + 2 * t * (P1[0] - tb.C[0]), dy = 2 * (1 - t) * (tb.C[1] - P0[1]) + 2 * t * (P1[1] - tb.C[1]), dl = Math.hypot(dx, dy) || 1;
        return { x: q[0], y: q[1], tx: dx / dl, ty: dy / dl };
      } };
    }
    function arc(cxy, r, a0, a1) { return { len: r * (a1 - a0), at: s => { const a = a0 + s / r; return { x: cxy[0] + r * Math.cos(a), y: cxy[1] + r * Math.sin(a), tx: -Math.sin(a), ty: Math.cos(a) }; } }; }
    // the whole loop for the face at offset mo: pieces in the order of travel, starting at the top of the pulled side (as loopAt)
    function shape(mo) {
      const F = frame(mo), slack = Math.max(0, Lc - F.len), l1 = dist(F.B1, F.E1), l2 = dist(F.E2, F.B2);
      const parts = [piece(A2, A1, 0), arc([0, 0], r1, beta, F.f1), piece(F.B1, F.E1, slack * l1 / (l1 + l2)), piece(F.E1, F.E2, 0),
        piece(F.E2, F.B2, slack * l2 / (l1 + l2)), arc([0, -D], r2, F.f2, TAU + beta)];
      const total = parts.reduce((a, q) => a + q.len, 0);
      return { F, slack, parts, total, at(s) {
        s = ((s % Lc) + Lc) % Lc;
        for (const q of parts) { if (s <= q.len) return q.at(s); s -= q.len; }
        return parts[parts.length - 1].at(parts[parts.length - 1].len);
      } };
    }
    return { Lc, half, u, nOut, onRun, frame, shape, mTaut, mFree, N1: m.N + 1 };
  }
  // a gear or sprocket outline: count teeth of pitch radius r, the first tooth centered at screen angle a0 (clockwise from the right)
  function toothPath(r, count, a0, depth) {
    const d = 2 * Math.PI / count, pts2 = [];
    for (let k = 0; k < count; k++) {
      const c = a0 + k * d;
      [[-0.29, r - depth], [-0.16, r + depth], [0.16, r + depth], [0.29, r - depth]].forEach(([f, rr]) => pts2.push([rr * Math.cos(c + f * d), rr * Math.sin(c + f * d)]));
    }
    return "M" + pts2.map(p => p[0].toFixed(2) + "," + p[1].toFixed(2)).join(" L") + " Z";
  }
  const DRIVE_W = 330, DRIVE_CX = 172;
  const PULL_REST = "A chain bends freely, so it can only pull. Start the crankshaft turning with the tensioner backed away, and watch both sides of the chain.";
  const PULL_DONE = "The crankshaft sprocket pulled the chain down on the right, so that side stayed tight and turned the camshaft. The left side carried no pull and stayed loose until the tensioner pressed on it and took up the slack.";
  function camshaftDrives(host) {
    host.classList.add("fig", "fig-l7");
    host.innerHTML = `<div class="l7-sticky"><div class="l7-slide"><label for="l7cd-${UID + 1}">Turn the crankshaft: <output data-r="deg">0</output>° (0° to 720° is two turns)</label>
        <input id="l7cd-${UID + 1}" type="range" min="0" max="720" step="5" value="0" data-r="slider"></div>
      <div class="l7-btns"><button type="button" data-act="back">Back 90°</button><button type="button" data-act="fwd">Forward 90°</button><button type="button" data-act="play" aria-pressed="false">Play</button></div>
      <p class="l7-read" data-r="read"></p></div>
      <p class="l7-cap" aria-live="polite" data-r="cap"></p>
      <div class="l7-panels">
        <div class="l7-panel"><h4>Gears</h4><div class="fig-engine" data-r="g"></div></div>
        <div class="l7-panel"><h4>Chain</h4>
          <div class="l7-movebox"><div class="l7-btns"><button type="button" data-m="pull">Start the crankshaft turning</button></div>
            <div class="l7-saybox"><p aria-hidden="true">${PULL_DONE}</p><p aria-live="polite" data-r="said">${PULL_REST}</p></div></div>
          <div class="fig-engine" data-r="c"></div></div>
        <div class="l7-panel"><h4>Belt (overhead camshaft engines)</h4><div class="fig-engine" data-r="b"></div></div>
        <div class="l7-panel"><h4>Holding the camshaft endwise (side view, front to the right)</h4><div class="fig-engine" data-r="t"></div></div></div>
      <ul class="l7-legend" aria-label="Key to the marks"><li><svg viewBox="0 0 36 20" aria-hidden="true"><line x1="18" y1="3" x2="18" y2="17" stroke="var(--ink)" stroke-width="4" stroke-linecap="round"/></svg>a timing mark, on each gear or sprocket</li></ul>
      <p class="l7-note">Tooth counts (20 and 40) are chosen for the drawing. Meshing gears turn opposite ways; sprockets linked by a chain or belt turn the same way. Turned with the slider or the buttons, the chain and belt are drawn without sag, and the tensioners are drawn as simple blocks and wheels. Play turns it slowly, not at engine speed.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    const m = MODEL, cx = DRIVE_CX, cyG = 238, cyL = Math.round(m.r2 + m.D + 10);
    const geo = {};            // elements to update
    const svgOf = (box, label, hgt) => el("svg", { viewBox: `0 0 ${DRIVE_W} ${hgt}`, role: "group", "aria-label": label }, R(box));
    const markBar = (g, r) => el("line", { x1: 0, y1: -r * 0.42, x2: 0, y2: -r * 0.74, stroke: "var(--ink)", "stroke-width": 4, "stroke-linecap": "round" }, g);
    const hub = (g, r) => { el("circle", { r: 5, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, g); };
    // gear marks start pointing at the other gear: the crank's up (screen angle -90), the camshaft's down (+90): rotate by the angle drawn
    const tr = (x, y, deg) => `translate(${x} ${y}) rotate(${deg})`;
    // ---- panel 1: gears
    (function gears() {
      const svg = svgOf("g", "A gear drive from the front: a small gear on the crankshaft meshing with a gear twice its size on the camshaft above it, each with a timing mark", 290);
      const cy = cyG, cyc = cy - m.gearD;
      const cam = el("g", { transform: tr(cx, cyc, 0) }, svg), crank = el("g", { transform: tr(cx, cy, 0) }, svg);
      const gg = part(CUR.t, "gearsT", svg);
      gg.appendChild(cam); gg.appendChild(crank);
      el("path", { d: toothPath(m.r2, D7.T2, Math.PI / 2 - Math.PI / D7.T2 / 2, 4.5), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, cam);
      el("path", { d: toothPath(m.r1, D7.T1, -Math.PI / 2, 4.5), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, crank);
      const mc = el("g", { transform: "rotate(180)" }, cam); markBar(mc, m.r2); hub(cam, m.r2);
      const mk = el("g", { transform: "rotate(0)" }, crank); markBar(mk, m.r1); hub(crank, m.r1);
      geo.gearCam = cam; geo.gearCrank = crank; geo.gearCyc = cyc;
      lab(svg, "camshaft", [cx - 6, cyc + 6], 80, cyc + 4, "Camshaft", "end");
      lab(svg, "crankshaft", [cx - 5, cy + 3], 80, cy + 6, "Crankshaft", "end");
      lab(svg, "gearsT", [cx + 2, cy - m.r1 - 5], 264, cy - m.r1 - 6, ["Timing", "gears"], "start");
      attachLabels(svg, R("g"), VP);
    })();
    // ---- panels 2 and 3: chain and belt
    function loopPanel(box, kind) {
      const svg = svgOf(box, kind === "chain" ? "A chain drive from the front: a small sprocket on the crankshaft and one twice its size on the camshaft, a chain round both, a rubbing block pressing on the loose side, and a timing mark on each sprocket"
        : "A belt drive from the front: a small sprocket on the crankshaft and one twice its size on the camshaft, a toothed belt round both, an idler wheel pressing on the loose side, and a timing mark on each sprocket", cyL + 50);
      const cy = cyL, g = el("g", { transform: `translate(${cx} ${cy})` }, svg);
      const d1 = m.beta - m.Lt / m.r1, d2 = Math.PI - m.beta - m.sK / m.r2;
      const ph1 = ((d1 % (2 * Math.PI / D7.T1)) + 2 * Math.PI / D7.T1) % (2 * Math.PI / D7.T1) + Math.PI / D7.T1;
      const ph2 = ((d2 % (2 * Math.PI / D7.T2)) + 2 * Math.PI / D7.T2) % (2 * Math.PI / D7.T2) + Math.PI / D7.T2;
      const loopD = `M${(m.r2 * Math.cos(m.beta)).toFixed(2)},${(-m.D + m.r2 * Math.sin(m.beta)).toFixed(2)} L${(m.r1 * Math.cos(m.beta)).toFixed(2)},${(m.r1 * Math.sin(m.beta)).toFixed(2)} A${m.r1},${m.r1} 0 0 1 ${(-m.r1 * Math.cos(m.beta)).toFixed(2)},${(m.r1 * Math.sin(m.beta)).toFixed(2)} L${(-m.r2 * Math.cos(m.beta)).toFixed(2)},${(-m.D + m.r2 * Math.sin(m.beta)).toFixed(2)} A${m.r2},${m.r2} 0 1 1 ${(m.r2 * Math.cos(m.beta)).toFixed(2)},${(-m.D + m.r2 * Math.sin(m.beta)).toFixed(2)} Z`;
      const cam = el("g", { transform: `translate(0 ${-m.D})` }, g), crank = el("g", {}, g);
      const sp = part(CUR.t, "sprocket", g); sp.appendChild(cam); sp.appendChild(crank);
      const camR = el("g", {}, cam), crR = el("g", {}, crank);
      el("path", { d: toothPath(m.r2, D7.T2, ph2, 3.5), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, camR);
      el("path", { d: toothPath(m.r1, D7.T1, ph1, 3.5), fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, crR);
      const mcam = el("g", { transform: "rotate(180)" }, camR); markBar(mcam, m.r2); hub(camR, m.r2);
      const mcr = el("g", {}, crR); markBar(mcr, m.r1); hub(crR, m.r1);
      const run = part(CUR.t, kind === "chain" ? "chainT" : "beltT", g);
      const links = [];
      if (kind === "chain") {
        el("path", { d: loopD, fill: "none", stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }, run);
        for (let i = 0; i < m.N; i++) links.push(el("circle", { r: 3.1, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, run));
      } else {
        el("path", { d: loopD, fill: "none", stroke: "var(--ink)", "stroke-width": 5.4, "stroke-linejoin": "round" }, run);
        for (let i = 0; i < m.N; i++) links.push(el("line", { x1: -2.7, y1: 0, x2: 2.7, y2: 0, stroke: "var(--panel)", "stroke-width": 1.8 }, run));
      }
      // the tensioner on the left (loose) run, pressing inward from outside
      const a = loopAt(m, m.Lt + m.aC + m.Lt * STATION), nx = -Math.cos(m.beta), ny = Math.sin(m.beta);
      const ten = part(CUR.t, "tensioner", g), ang = Math.atan2(a.ty, a.tx) * 180 / Math.PI;
      if (kind === "chain") {
        // a rubbing block on the outside of the run, its face against the rollers (radius 3.1, centered on the run's line)
        const off = TENSION.chain;
        el("rect", { x: 0, y: 0, width: 30, height: 12, rx: 2, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, transform: `translate(${a.x} ${a.y}) rotate(${ang}) translate(-15 ${-(off + 12)})` }, ten);
      } else {
        // an idler wheel on the outside of the run, touching the belt (5.4 wide, centered on the run's line)
        const rr = 11, off = rr + TENSION.belt;
        el("circle", { cx: a.x + nx * off, cy: a.y + ny * off, r: rr, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, ten);
        el("circle", { cx: a.x + nx * off, cy: a.y + ny * off, r: 2.4, fill: "var(--ink)" }, ten);
      }
      el("g", { "data-dir": "x" }, g);
      // labels
      const P = (x, y) => [cx + x, cy + y], right = loopAt(m, m.Lt * 0.5), left = loopAt(m, m.Lt + m.aC + m.Lt * 0.22);
      lab(svg, "camshaft", P(-6, -m.D + 6), 80, cy - m.D + 4, "Camshaft", "end");
      lab(svg, "crankshaft", P(-5, 3), 80, cy + 6, "Crankshaft", "end");
      lab(svg, "sprocket", P(m.r2 * 0.7, -m.D - m.r2 * 0.7), 264, cy - m.D - m.r2 * 0.7 - 8, "Sprocket", "start");
      lab(svg, kind === "chain" ? "chainT" : "beltT", P(right.x, right.y), 264, cy + right.y - 24, kind === "chain" ? ["Timing", "chain"] : ["Timing", "belt"], "start");
      lab(svg, "pullSide", P(loopAt(m, m.Lt * 0.8).x, loopAt(m, m.Lt * 0.8).y), 264, cy + loopAt(m, m.Lt * 0.8).y + 4, ["pulling", "side"], "start");
      lab(svg, "looseSide", P(left.x, left.y), 80, cy + left.y + 6, "loose side", "end");
      lab(svg, "tensioner", P(a.x + nx * (kind === "chain" ? 11 : 14), a.y + ny * (kind === "chain" ? 11 : 14)), 68, cy + a.y - 2, "Tensioner", "end");
      attachLabels(svg, R(box), VP);
      return { g, svg, run, ten, links, camR, crR, ph1, ph2, kind, ang };
    }
    geo.chain = loopPanel("c", "chain");
    geo.belt = loopPanel("b", "belt");
    // ---- panel 4: the camshaft held endwise (static)
    (function thrust() {
      const svg = el("svg", { viewBox: "0 0 330 190", role: "group", "aria-label": "Side view of the front end of a camshaft in the block: the thrust plate on the front of the block, and the camshaft gear against the plate" }, R("t"));
      const pat = patterns(svg);
      const bl = part(CUR.t, "blockFront", svg);
      [[18, 14, 52, 72], [18, 112, 52, 60]].forEach(([x, y, w, hh]) => { el("rect", { x, y, width: w, height: hh, fill: "var(--panel)", stroke: "none" }, bl); el("rect", { x, y, width: w, height: hh, fill: pat.metal, stroke: "var(--ink)", "stroke-width": 1.4 }, bl); });
      const tp = part(CUR.t, "thrustPlate", svg);
      [[70, 24, 10, 66], [70, 110, 10, 66]].forEach(([x, y, w, hh]) => { el("rect", { x, y, width: w, height: hh, fill: pat.guide, stroke: "var(--ink)", "stroke-width": 1.4 }, tp); });
      const gf = part(CUR.t, "gearFace", svg);
      el("rect", { x: 80, y: 20, width: 26, height: 150, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, gf);
      [[84, 30], [84, 160]].forEach(([x, y]) => el("line", { x1: x, y1: y, x2: x + 18, y2: y, stroke: "var(--ink)", "stroke-width": 1, "stroke-dasharray": "2 2" }, gf));
      const cs = part(CUR.t, "camshaft", svg);
      el("rect", { x: 18, y: 86, width: 100, height: 22, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, cs);
      el("rect", { x: 118, y: 90, width: 10, height: 14, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, cs);       // the bolt through the gear's front
      arrow(svg, 168, 40, 112, 40, { width: 1.8, head: 8 });
      const t = T(svg, 120, 56, "", 12);
      ["helical gears push the", "camshaft rearward;", "the plate takes the push"].forEach((w, i) => { const sp = el("tspan", { x: 120, dy: i ? 14 : 0 }, t); sp.textContent = w; });
      lab(svg, "thrustPlate", [75, 30], 92, 12, "Thrust plate", "start");
      lab(svg, "camshaft", [98, 102], 136, 130, "Camshaft", "start");
      lab(svg, "gearFace", [98, 146], 136, 156, "Gear", "start");
      lab(svg, "blockFront", [34, 150], 34, 186, "Block", "middle");
      attachLabels(svg, R("t"), VP);
    })();
    // ---- state
    const slider = R("slider"), out = R("deg"), read = R("read"), cap = R("cap"), playB = host.querySelector('[data-act="play"]');
    let theta = 0, raf = 0, last = "";
    const camAngle = th => th / 2;
    const lined = th => th % 720 === 0;
    function render(th) {
      theta = th;
      const tc = th, ta = camAngle(th);
      geo.gearCrank.setAttribute("transform", tr(cx, cyG, tc));
      geo.gearCam.setAttribute("transform", tr(cx, geo.gearCyc, -ta));
      [geo.chain, geo.belt].forEach(P => {
        P.crR.setAttribute("transform", `rotate(${tc})`); P.camR.setAttribute("transform", `rotate(${ta})`);
        const s0 = m.r1 * rad(tc);
        P.links.forEach((n, i) => {
          const q = loopAt(m, s0 + i * m.pitch);
          if (P.kind === "chain") { n.setAttribute("cx", q.x.toFixed(2)); n.setAttribute("cy", q.y.toFixed(2)); }
          else n.setAttribute("transform", `translate(${q.x.toFixed(2)} ${q.y.toFixed(2)}) rotate(${(Math.atan2(q.ty, q.tx) * 180 / Math.PI + 90).toFixed(2)})`);
          if (i === 0) P.g.dataset.l0 = q.x.toFixed(2) + "," + q.y.toFixed(2);
        });
      });
      out.textContent = String(th); slider.value = String(th);
      slider.setAttribute("aria-valuetext", `crankshaft ${th} degrees, camshaft ${fmt(ta, 1)} degrees`);
      read.textContent = `Crankshaft ${th}°. Camshaft ${fmt(ta, 1)}°. Timing marks: ${lined(th) ? "lined up" : "not lined up"}.`;
      host.dataset.crank = String(th); host.dataset.cam = String(ta); host.dataset.marks = lined(th) ? "lined" : "not";
      const words = lined(th)
        ? "The timing marks are lined up. The camshaft has made half the turns of the crankshaft, so they line up again only after two crankshaft turns."
        : "The timing marks are not lined up. The camshaft turns half as far as the crankshaft: its sprocket or gear has twice the teeth.";
      if (words !== last) { last = words; put(cap, words); }
    }
    slider.addEventListener("input", () => { stop(); render(+slider.value); });
    function stop() { if (raf) cancelAnimationFrame(raf); raf = 0; playB.setAttribute("aria-pressed", "false"); playB.textContent = "Play"; }
    function tick() { render((theta + 1.5) % 720); raf = requestAnimationFrame(tick); }
    host.addEventListener("click", e => {
      const b = e.target.closest && e.target.closest("button[data-act]");
      if (!b || !host.contains(b)) return;
      if (b.dataset.act === "play") { if (raf) stop(); else { playB.setAttribute("aria-pressed", "true"); playB.textContent = "Pause"; raf = requestAnimationFrame(tick); } return; }
      stop();
      const d = b.dataset.act === "fwd" ? 90 : -90;
      render((((theta + d) % 720) + 720) % 720);
    });
    // ---- "Pull, then push" (chain panel): one press, two crankshaft turns, the drawing's own sprockets turning at 2 : 1
    const SM = slackModel(m), CH = geo.chain, OFF = TENSION.chain, GAP = 22, TT = 9000;
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, CH.g);
    layer.style.display = "none";
    const mv = el("g", {}, layer);
    const mLine = el("path", { fill: "none", stroke: "var(--ink)", "stroke-width": 1.4, "stroke-linejoin": "round" }, mv);
    const mRollers = [];
    for (let i = 0; i < SM.N1; i++) mRollers.push(el("circle", { r: 3.1, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.4 }, mv));
    const mTen = el("rect", { x: 0, y: 0, width: 30, height: 12, rx: 2, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6 }, mv);
    // the pull: an arrow beside the pulled side, the way the chain moves; and the word "loose" beside the loose side
    const A2 = [m.r2 * Math.cos(m.beta), -m.D + m.r2 * Math.sin(m.beta)], A1 = [m.r1 * Math.cos(m.beta), m.r1 * Math.sin(m.beta)];
    const w = [(A1[0] - A2[0]) / m.Lt, (A1[1] - A2[1]) / m.Lt], nR = [w[1], -w[0]];
    const onPull = (t, o) => [A2[0] + w[0] * m.Lt * t + nR[0] * o, A2[1] + w[1] * m.Lt * t + nR[1] * o];
    const pullG = el("g", {}, mv), [p0, p1] = [onPull(0.3, 13), onPull(0.64, 13)];
    arrow(pullG, p0[0], p0[1], p1[0], p1[1], { width: 1.8, head: 8 });
    const pullT = T(pullG, onPull(0.47, 24)[0], onPull(0.47, 24)[1] - 4, "");
    ["pulled", "tight"].forEach((s, i) => { const sp = el("tspan", { x: pullT.getAttribute("x"), dy: i ? 14 : 0 }, pullT); sp.textContent = s; });
    const lp = SM.onRun(0.8, 34), looseT = T(mv, lp[0], lp[1] + 4, "loose", FS, { "text-anchor": "end" });
    const stillParts = () => [CH.run, CH.ten, ...CH.svg.querySelectorAll(".l7-lab")];
    const clamp = v => Math.max(0, Math.min(1, v)), ease = v => 0.5 - 0.5 * Math.cos(Math.PI * clamp(v));
    let th0 = 0, starting = false;
    const said = host.querySelector('[data-r="said"]');
    function pose(th, mo, tm) {                  // crank angle th; the loose side laid round a face at offset mo; the tensioner at tm
      CH.crR.setAttribute("transform", `rotate(${th.toFixed(3)})`); CH.camR.setAttribute("transform", `rotate(${camAngle(th).toFixed(3)})`);
      const sh = SM.shape(mo), s0 = m.r1 * rad(th), d = [];
      mRollers.forEach((c, i) => { const q = sh.at(s0 + i * m.pitch); c.setAttribute("cx", q.x.toFixed(2)); c.setAttribute("cy", q.y.toFixed(2)); });
      for (let s = 0; s <= SM.Lc; s += 2) { const q = sh.at(s); d.push(q.x.toFixed(2) + "," + q.y.toFixed(2)); }
      mLine.setAttribute("d", "M" + d.join(" L") + " Z");
      const P = SM.onRun(STATION, tm);
      mTen.setAttribute("transform", `translate(${P[0].toFixed(2)} ${P[1].toFixed(2)}) rotate(${CH.ang.toFixed(3)}) translate(-15 ${-(OFF + 12)})`);
      layer.dataset.crank = th.toFixed(3); layer.dataset.mo = mo.toFixed(3); layer.dataset.tm = tm.toFixed(3);
      // the readout follows the move (whole degrees, 0 to 720 as on the slider); the slider and theta stay put until the move clears
      const shown = ((Math.round(th) % 720) + 720) % 720;
      out.textContent = String(shown);
      read.textContent = `Crankshaft ${shown}°. Camshaft ${fmt(camAngle(shown), 1)}°. Timing marks: ${lined(shown) ? "lined up" : "not lined up"}.`;
    }
    // with reduced motion the shared helper shows only the end (frame(1)) and holds it; this figure holds it longer and shows the
    // loose state first, for the first half of the hold, then the end state with the closing sentence
    let still = false, t0 = 0;
    const STILL_HOLD = 4400;
    const opts = {
      T: TT,
      start: () => {
        still = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
        opts.hold = still ? STILL_HOLD : undefined; t0 = performance.now();
        // the reader has taken the figure over: a slide of its slider says so to the page (which then never starts Play by itself)
        // and stops Play; the move's own listener ignores this one
        starting = true; slider.dispatchEvent(new Event("input", { bubbles: true })); starting = false;
        said.textContent = PULL_REST; th0 = theta;                              // a second press starts again from the opening line
      },
      frame: p => {
        if (still && performance.now() - t0 < STILL_HOLD / 2) {                // the loose state: tensioner backed away, slack on the loose side
          pose(th0, SM.mFree, SM.mFree + GAP);
          mv.style.opacity = "1"; pullG.style.opacity = "1"; looseT.style.opacity = "1";
          stillParts().forEach(n => { n.style.opacity = "0"; });
          return;
        }
        if (still && said.textContent !== PULL_DONE) said.textContent = PULL_DONE;
        const fin = clamp(p / 0.05), q = clamp((p - 0.05) / 0.87);
        const th = th0 + 720 * (q - Math.sin(2 * Math.PI * q) / (2 * Math.PI));   // starts from rest and comes to rest, two turns on
        const push = ease((p - 0.5) / 0.26), mo = SM.mFree + (SM.mTaut - SM.mFree) * push;
        const tm = p < 0.5 ? SM.mFree + GAP * (1 - ease((p - 0.4) / 0.1)) : mo;
        pose(th, mo, tm);
        mv.style.opacity = fin.toFixed(3);
        pullG.style.opacity = clamp((p - 0.07) / 0.05).toFixed(3);
        looseT.style.opacity = Math.min(clamp((p - 0.07) / 0.05), 1 - clamp((p - 0.5) / 0.06)).toFixed(3);
        const lo = parseFloat(layer.style.opacity), o = isNaN(lo) ? 1 : lo;     // as the move fades out, the drawing fades back in
        stillParts().forEach(n => { n.style.opacity = (1 - fin * o).toFixed(3); });
      },
      clear: () => { stillParts().forEach(n => { n.style.opacity = ""; }); render(theta); },
      done: () => still ? PULL_REST : PULL_DONE,                              // with reduced motion the closing sentence comes with the end state
    };
    const move = oneMove(host, host.querySelector('[data-m="pull"]'), said, layer, opts);
    slider.addEventListener("input", () => { if (!starting) move.stop(); });
    host.querySelectorAll("button[data-act]").forEach(b => b.addEventListener("click", () => move.stop()));
    if (STILL) playB.hidden = true;
    render(0);
    keyBox(host, VP, ["gearsT", "sprocket", "chainT", "beltT", "tensioner", "pullSide", "looseSide", "camshaft", "crankshaft", "thrustPlate", "gearFace", "blockFront"]);
  }

  /* ------------------------------------------------------------------------------------------------ F8 An overhead camshaft with end-pivot rockers */
  // Names are not in the page (not in the drawing's labels, not in its parts' names, not in any list) until the learner asks.
  const GENERIC = {};
  const F8NAMES = ["camshaft", "camLobe", "rockerArm", "valveHead", "valveSpring", "pivotPost"];
  function endPivot(host) {
    host.classList.add("fig", "fig-l7");
    host.innerHTML = `<div class="l7-panels two"><div class="l7-panel"><div class="fig-engine" data-r="svg"></div></div>
      <div class="l7-panel"><div class="l7-btns"><button type="button" data-names="show" aria-pressed="false">Show the names</button></div>
      <p class="l7-cap" aria-live="polite" data-r="cap"></p><div data-r="keys"></div></div></div>
      <p class="l7-note" data-r="note">A general example, not any engine's parts. Nothing moves.</p>`;
    const R = k => host.querySelector(`[data-r="${k}"]`);
    let shown = false;
    const V = {};
    Object.keys(VP).forEach(k => { GENERIC[k] = ["A part of the drawing", ""]; V[k] = GENERIC[k]; });
    F8NAMES.forEach(k => { V[k] = VP[k]; });
    V.valveHead = ["Valve", "The valve: its head closes the port, and the rocker arm's far end pushes on the top of its stem."];
    function draw() {
      CUR.t = shown ? V : GENERIC;
      const box = R("svg"); box.textContent = "";
      const svg = el("svg", { viewBox: `0 0 ${L5.W} 250`, role: "group", "aria-label": shown ? "An overhead camshaft over a rocker arm that pivots at one end on a post, and its other end pushing the valve stem, valve closed" : "A side view of an arrangement of parts, with their names hidden until you ask for them" }, box);
      const { VX, PX, DECK, RX, LX } = L5;
      const pat = valveSet(svg, "post", true);
      // the post stands on the head, under the rocker's pivot end
      const post = part(CUR.t, "pivotPost", svg), py = 112;
      el("rect", { x: PX - 8, y: py, width: 16, height: DECK - 74 - py, fill: "var(--panel)", stroke: "none" }, post);
      el("rect", { x: PX - 8, y: py, width: 16, height: DECK - 74 - py, fill: pat.metal, stroke: "var(--ink)", "stroke-width": 1.5 }, post);
      // the rocker arm: from the post's top to the top of the valve stem, a slanted bar with a pad on its valve end
      const yc = x => py - 1 - (x - PX) / (VX - PX) * (py - 1 - 71), th = 10;
      const rk = part(CUR.t, "rockerArm", svg);
      el("path", { d: `M${PX - 10},${yc(PX - 10) - th / 2 - 2} L${VX + 8},${yc(VX + 8) - th / 2 - 2} L${VX + 8},${L5Y.stemTop} L${VX - 8},${L5Y.stemTop} L${VX - 8},${yc(VX - 8) + th / 2} L${PX - 10},${yc(PX - 10) + th / 2 + 1} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, rk);
      el("circle", { cx: PX, cy: py - 1, r: 2.6, fill: "var(--ink)", "data-pivot": xy(PX, py - 1) }, rk);
      // the camshaft above the middle of the arm, the round part of the cam down (its nose up): when the nose comes round it pushes
      // the arm's middle down, the arm turns at the post, and the far end, over the valve, goes down further
      const xm = (PX + VX) / 2 + 2, top = yc(xm) - th / 2 - 2;
      rk.setAttribute("data-contact", xy(xm, top));
      const cam = part(CUR.t, "camshaft", svg), { r, d } = CAM, a = Math.acos(r / d), cy = top - r;
      cam.setAttribute("data-centre", xy(xm, cy)); cam.setAttribute("data-nose", xy(xm, cy - d));
      el("path", { d: `M${xm},${cy - d} L${xm + r * Math.sin(a)},${cy - r * Math.cos(a)} A${r},${r} 0 1 1 ${xm - r * Math.sin(a)},${cy - r * Math.cos(a)} Z`, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.6, "stroke-linejoin": "round" }, cam);
      el("circle", { cx: xm, cy, r: 2.2, fill: "var(--ink)" }, cam);
      if (shown) {
        lab(svg, "camLobe", [xm + 3, cy - d + 8], LX, cy - d - 2, "Cam lobe", "end");
        lab(svg, "camshaft", [xm - 11, cy + 2], LX, cy + 20, "Camshaft", "end");
        lab(svg, "pivotPost", [PX - 5, py + 14], LX - 4, py + 12, ["post", "the arm", "turns on"], "end");
        lab(svg, "rockerArm", [VX - 20, yc(VX - 20) - 1], RX, 52, ["Rocker arm"], "start");
        lab(svg, "valveSpring", [VX + 14, DECK - 100], RX, DECK - 94, ["Valve spring"], "start");
        lab(svg, "valveHead", [VX + 16, DECK - 7], RX, DECK - 6, "Valve", "start");
        attachLabels(svg, box, V);
      }
      CUR.t = VP;
    }
    function render() {
      draw();
      const b = host.querySelector("[data-names]");
      b.textContent = shown ? "Hide the names" : "Show the names"; b.setAttribute("aria-pressed", String(shown));
      const keys = R("keys"); keys.textContent = "";
      if (shown) partsKey(keys, V, F8NAMES);
      put(R("cap"), shown ? "The names are shown. The arm turns at the post, the lobe pushes down on its middle, and its far end pushes the valve open." : "");
      R("note").textContent = shown ? "A general example, not any engine's parts. The valve is closed." : "A general example, not any engine's parts. Nothing moves.";
      host.dataset.names = shown ? "shown" : "hidden";
    }
    host.addEventListener("click", e => {
      const b = e.target.closest && e.target.closest("[data-names]");
      if (!b || !host.contains(b)) return;
      shown = !shown; render();
    });
    render();
  }

  K.register("valve-parts", valveParts);
  K.register("lifter-types", lifterTypes);
  K.register("three-spaces", threeSpaces);
  K.register("exhaust-heat", exhaustHeat);
  K.register("valvetrain-layouts", valveTrainLayouts);
  K.register("camshaft-drives", camshaftDrives);
  K.register("end-pivot-ohc", endPivot);
  // exposed for tests/test_fig_l07.py only
  window.L07Model = { driveModel, loopAt, lifterContact, LIFT, D7, loopLength, valveGeom, headGeom, VG, SEAL, CAM, TENSION };
})();
