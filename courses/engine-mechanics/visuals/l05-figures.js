/* Figures for L05 (many cylinders: layouts, power strokes and firing order). Uses FigureKit (figure-kit.js).
   cylinder-layouts: three end views (looking along the crankshaft): in-line, V-type (rods of two cylinders on one
     crankpin, banks 90 degrees apart as TM 9-8000 usually describes) and horizontally opposed (one cylinder pair, rods ending
     at the crankshaft's outline: TM 9-8000's "common crankshaft journal" does not settle whether they share a crankpin). Static.
     Piston heights come from the slider-crank geometry (FigureKit.sliderCrank), rod length 3.5 x the crank radius.
   six-crankshaft: an in-line six crankshaft from the side and from the end. Throws point in three directions, 120 degrees
     apart, two throws in each (1 and 6, 2 and 5, 3 and 4 as TM 9-8000 Fig. 3-35 numbers them). A throw's piston is at TDC
     when the throw points straight up, so a pair is level at every crank angle. Shows no strokes, valves or firing order.
   power-ring: one ring for the 720 degree cycle; each cylinder's useful push (145 degrees, TM 9-8000's example) as an arc on its
     own track, starting every 720/n degrees, for 1, 4, 6 or 8 cylinders. Gaps and power overlap follow from the
     arithmetic: spacing 720/n against a push of 145. Arcs are labelled by order of firing, never by cylinder number.
   stroke-chart: TM 9-8000's six (firing order 1-5-3-6-2-4): six 720 degree bars of four 180 degree strokes, each shifted 120
     degrees per place in the firing order. The scale counts crank angle from now (cylinder 1 at TDC on the compression
     stroke, in the middle), 360 degrees before to 360 after; a mark in every bar shows the pointer. Three rows start
     covered. After all are uncovered: a pointer control and the 145 degree push on each row, and the one-press move
     "Line them up": each bar slides left by its firing delay after cylinder 1 (120 degrees per place in the firing order) until
     every bar is cylinder 1's; the window stays 720 degrees wide, so a stroke leaving the left end comes back in at the right.
   fold-turns: the six firings of TM 9-8000's six (1-5-3-6-2-4) as numbered marks on a straight 720 degree strip, at 0, 120,
     ..., 600 degrees counted from cylinder 1's TDC on the compression stroke. One press ("Fold the second turn onto the
     first") moves the second turn (360 to 720) down and then 360 degrees to the left, so it lies under the first turn: the
     marks land in three columns, 1 over 6, 5 over 2, 3 over 4, outlined as the pairs of the six-cylinder crankshaft. */
(function () {
  "use strict";
  const K = window.FigureKit;
  if (!K) return;
  const { el, h, part, attachLabels, partsKey, sliderCrank, oneMove } = K;
  const ease = p => 0.5 - 0.5 * Math.cos(Math.PI * p);
  const rad = d => d * Math.PI / 180;
  const MONO = { "font-family": "var(--mono)", fill: "var(--ink)" };
  // the four stroke colors of the lesson's first figure of the four strokes, and the useful push
  const STROKE = {
    intake: ["Intake", "var(--gas-air)"], compression: ["Compression", "var(--gas-hot)"],
    power: ["Power", "color-mix(in srgb, var(--gas-hot) 70%, var(--fuel))"], exhaust: ["Exhaust", "var(--gas-burnt)"],
  };
  const PUSH = 145;                                   // TM 9-8000's example length of the useful push, in degrees
  // the three pairs are told apart by the style of their outline (solid, dashed, dotted), never by color: on this page the
  // colors mean strokes, and one of each pair is on a different stroke from the other
  const PAIR_DASH = ["none", "6 4", "0.1 5.5"], PAIR_CAP = ["round", "butt", "round"];   // butt caps keep the dashes' gaps open
  const pairMark = (c, i, w) => { c.style.stroke = "var(--ink)"; c.style.strokeWidth = String(i == null ? 1.5 : w); c.style.strokeDasharray = i == null ? "" : PAIR_DASH[i]; c.style.strokeLinecap = i == null ? "" : PAIR_CAP[i]; };
  const pairKey = (i, label) => `<span><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="${PAIR_CAP[i]}" stroke-dasharray="${PAIR_DASH[i]}"/></svg>${label}</span>`;
  (function addStyle() {
    if (document.getElementById("l05-figures-css")) return;
    const s = document.createElement("style");
    s.id = "l05-figures-css";
    s.textContent = `
.fig.fig-layouts { display: block; }
.l5-panels { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 16px; }
.l5-panel { min-width: 0; }
.l5-panel svg { width: 100%; height: auto; display: block; }
.l5-note { margin: 4px 0 0; font-size: 14px; line-height: 1.45; }
.fig.fig-sixcrank { display: block; }
.fig-sixcrank .l5-top { min-width: 0; max-width: 820px; }
.fig-sixcrank .l5-top svg, .fig-sixcrank .l5-end svg { width: 100%; height: auto; display: block; }
.l5-row2 { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); gap: 20px; align-items: start; margin-top: 14px; }
.l5-end { min-width: 0; max-width: 340px; width: 100%; justify-self: center; }
@media (max-width: 760px) { .l5-row2 { grid-template-columns: 1fr; } }
.l5-check { display: flex; gap: 8px; align-items: center; font-size: 15px; }
.l5-check input { width: 18px; height: 18px; accent-color: var(--brass); }
.l5-swatches { display: none; flex-wrap: wrap; gap: 6px 14px; font-size: 14px; }
.l5-swatches.on { display: flex; }
.l5-swatches span { display: inline-flex; align-items: center; gap: 6px; }
.fig.fig-ring { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
.fig-ring .fig-engine svg { max-height: none; }
@media (max-width: 760px) { .fig.fig-ring { grid-template-columns: 1fr; } }
.l5-counts { display: flex; flex-wrap: wrap; gap: 8px; }
.l5-counts button[aria-pressed="true"] { background: var(--ink); color: var(--panel); border-color: var(--ink); }
.l5-strip svg { width: 100%; height: auto; display: block; }
.l5-swatchline { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 13px; color: var(--muted); }
.l5-swatchline span::before { content: ""; display: inline-block; width: 12px; height: 10px; margin-right: 6px; border-radius: 2px; background: var(--c); border: 1px solid var(--ink); vertical-align: -1px; }
.fig.fig-chart5 { display: block; }
.l5-axis { position: relative; height: 2.8em; margin-bottom: 4px; font-size: 12px; line-height: 1.25; color: var(--muted); }
.l5-axis > div { position: absolute; top: 0; width: 22%; }
.l5-axis b { display: block; color: var(--ink); font-family: var(--mono); font-size: 13px; font-weight: 600; }
.l5-rows { position: relative; padding-bottom: 22px; }
.l5-tick { position: absolute; top: 0; bottom: 0; width: 0; border-left: 1px dotted var(--ink); opacity: .45; z-index: 1; pointer-events: none; }
.l5-mark { position: absolute; top: 0; bottom: 0; width: 0; border-left: 3px solid var(--brass); margin-left: -1.5px; z-index: 3; pointer-events: none; }
.l5-nowlab { position: absolute; bottom: 0; font: 600 12px var(--mono); color: var(--brass); white-space: nowrap; pointer-events: none; }
.l5-row { margin: 0 0 10px; }
.l5-head strong, .l5-order, .l5-read span { position: relative; z-index: 4; background: var(--panel); box-decoration-break: clone; -webkit-box-decoration-break: clone; }
.l5-head { display: flex; flex-wrap: wrap; gap: 2px 12px; align-items: baseline; margin-bottom: 3px; }
.l5-head strong { font-size: 15px; }
.l5-order { font-size: 13px; color: var(--muted); }
.l5-head button { margin-left: auto; padding: 3px 10px; font-size: 13px; }
.l5-read { flex-basis: 100%; font-size: 14px; min-height: 1.4em; }
.l5-bar { position: relative; height: 30px; border: 1px solid var(--ink); border-radius: 3px; overflow: hidden; background: var(--panel); }
.l5-seg { position: absolute; top: 0; bottom: 0; border-right: 1px solid var(--ink); display: flex; align-items: center; justify-content: center; font-size: 12px; color: var(--ink); overflow: hidden; white-space: nowrap; }
.l5-seg:last-child { border-right: 0; }
.l5-push { position: absolute; bottom: 0; height: 8px; background: var(--brass); border-top: 1px solid var(--ink); z-index: 2; }
.l5-bar.is-covered { height: auto; min-height: 30px; }
.l5-covered { position: relative; box-sizing: border-box; min-height: 30px; display: flex; align-items: center; padding: 4px 10px; font-size: 13px; line-height: 1.3; color: var(--muted);
  background: repeating-linear-gradient(135deg, var(--panel) 0 8px, var(--bg) 8px 16px); }
.l5-covered span { position: relative; z-index: 4; background: var(--panel); padding: 0 4px; }
.l5-slide { margin-top: 12px; }
.l5-note-push { font-size: 13px; color: var(--muted); margin: 6px 0 0; }
.l5-line { margin: 0 0 10px; }
.l5-line[hidden] { display: none; }
.l5-rows > .fig-move { position: absolute; inset: 0; z-index: 6; pointer-events: none; }
.l5-ov { position: absolute; }
.l5-ov .l5-bar { height: 100%; box-sizing: border-box; }
.l5-ovread { position: absolute; font-size: 14px; color: var(--ink); white-space: nowrap; background: var(--panel); }
.fig.fig-fold5 { display: block; }
.fig-fold5 .fig-engine svg { width: 100%; height: auto; max-width: 560px; display: block; }
`;
    (document.head || document.documentElement).appendChild(s);
  })();

  const T = (parent, x, y, s, size, extra) => {
    const t = el("text", Object.assign({ x, y, "font-size": size || 13 }, MONO, extra || {}), parent);
    t.textContent = s; return t;
  };
  const halo = t => { t.style.paintOrder = "stroke"; t.style.stroke = "var(--panel)"; t.style.strokeWidth = "3px"; t.style.strokeLinejoin = "round"; return t; };

  /* ------------------------------------------------------------------------------------------------ layouts */
  const LP = {
    inline: ["In-line engine", "All the cylinders are in a single row. Each cylinder has its own crank throw."],
    vtype: ["V-type engine", "Two rows of cylinders set at an angle to each other, in the shape of a V, working one crankshaft. Two connecting rods, one from each bank, work on one crankpin."],
    opposed: ["Horizontally opposed engine", "The cylinders lie flat, 180° apart, on opposite sides of the crankshaft. Only one pair of cylinders is drawn here, and not how their rods join the crankshaft."],
    bank: ["Bank", "One row of cylinders. A V-type engine has two banks, one on each side of the V."],
    angle: ["Angle between the banks", "90° in this drawing, the angle the army manual usually gives for a V-type engine. Some engines use a smaller angle."],
    cylinder: ["Cylinder", "The round bore the piston moves up and down in. Seen end-on from the crankshaft, it looks like a tube."],
    piston: ["Piston", "Slides in the cylinder. Gas pressure pushes on it, and it passes the push to the connecting rod."],
    rod: ["Connecting rod", "Joins the piston to the crankshaft. In the V-type drawing, two rods share one crankpin."],
    crankpin: ["Crankpin", "The offset pin on the crankshaft that the lower end of a connecting rod turns on."],
    shaft: ["Crankshaft", "Seen from its end: the center is the line it turns about. The crankpin goes round it in a circle."],
  };
  function layouts(host) {
    host.classList.add("fig", "fig-layouts");
    const wrap = h("div", { class: "l5-panels" });
    host.appendChild(wrap);
    const A = 22, L = 3.5 * A;
    const defs = [
      { key: "inline", title: "In-line engine", cx: 118, cy: 200, axes: [0], pin: 48, note: "all cylinders in one row; each has its own crank throw" },
      { key: "vtype", title: "V-type engine", cx: 150, cy: 200, axes: [-45, 45], pin: 22, note: "two cylinders, one in each bank, share one crankpin, so it carries two connecting rods" },
      { key: "opposed", title: "Horizontally opposed engine", cx: 150, cy: 132, axes: [-90, 90], pin: null, note: "cylinders lie flat, on opposite sides of the crankshaft; one pair drawn. How the rods join the crankshaft is not drawn: the army manual says only that opposing cylinders share \u201ca common crankshaft journal\u201d" },
    ];
    for (const d of defs) {
      const cell = h("div", { class: "l5-panel" });
      wrap.appendChild(cell);
      const box = h("div", { class: "fig-engine" });
      cell.appendChild(box);
      const svg = el("svg", { viewBox: "0 0 300 276", role: "group", "aria-label": `${d.title}, seen along the crankshaft from one end` }, box);
      const C = { x: d.cx, y: d.cy };
      // crankpin direction, clockwise from straight up; the opposed panel has none (its rods stop at the crankshaft's outline)
      const pinA = d.pin == null ? null : rad(d.pin);
      const pin = pinA == null ? null : { x: C.x + A * Math.sin(pinA), y: C.y - A * Math.cos(pinA) };
      const tp = part(LP, d.key, svg);
      T(tp, 150, 18, d.title, 15, { "text-anchor": "middle", "font-weight": 700 });
      // cylinders, each drawn in its own axis (up = toward the head), then rotated into place
      const cyls = d.axes.map(ax => {
        const th = d.pin == null ? 90 : d.pin - ax;              // crank angle measured from this cylinder's axis (opposed: mid-stroke)
        const k = sliderCrank(th, A, L / A);
        const u = { x: Math.sin(rad(ax)), y: -Math.cos(rad(ax)) };
        const P = { x: C.x + u.x * k.s, y: C.y + u.y * k.s };   // piston pin
        const E = pin || { x: C.x + u.x * (A + 4), y: C.y + u.y * (A + 4) };   // where the rod is drawn to end
        return { ax, k, u, P, E };
      });
      cyls.forEach(c => {
        const cg = part(LP, "cylinder", svg);
        const g = el("g", { transform: `translate(${C.x} ${C.y}) rotate(${c.ax})` }, cg);
        el("rect", { x: -30, y: -130, width: 7, height: 82, fill: "var(--metal)" }, g);
        el("rect", { x: 23, y: -130, width: 7, height: 82, fill: "var(--metal)" }, g);
        el("rect", { x: -30, y: -139, width: 60, height: 10, fill: "var(--metal-dark)" }, g);
      });
      const rg = part(LP, "rod", svg);
      cyls.forEach((c, i) => el("line", { x1: c.P.x, y1: c.P.y, x2: c.E.x, y2: c.E.y, stroke: "var(--metal-dark)", "stroke-width": 7 - (d.axes.length > 1 && pin ? i : 0) * 2, "stroke-linecap": pin ? "round" : "butt" }, rg));
      const pg = part(LP, "piston", svg);
      cyls.forEach(c => {
        const g = el("g", { transform: `translate(${c.P.x} ${c.P.y}) rotate(${c.ax})` }, pg);
        el("rect", { x: -23, y: -16, width: 46, height: 36, rx: 3, fill: "var(--metal)", stroke: "var(--metal-dark)" }, g);
        el("circle", { cx: 0, cy: 0, r: 4, fill: "var(--panel)", stroke: "var(--ink)" }, g);
      });
      const sg = part(LP, "shaft", svg);
      if (pin) {
        el("circle", { cx: C.x, cy: C.y, r: A, fill: "none", stroke: "var(--line)", "stroke-dasharray": "3 4" }, sg);
        el("line", { x1: C.x, y1: C.y, x2: pin.x, y2: pin.y, stroke: "var(--metal)", "stroke-width": 12, "stroke-linecap": "round" }, sg);
      } else {
        // the crankshaft as a plain round outline: nothing is drawn inside it, because the sources do not say how the rods join it
        el("circle", { cx: C.x, cy: C.y, r: A + 4, fill: "var(--metal)", stroke: "var(--metal-dark)", "stroke-width": 1.5 }, sg);
      }
      el("circle", { cx: C.x, cy: C.y, r: 10, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, sg);
      if (pin) {
        const cg = part(LP, "crankpin", svg);
        el("circle", { cx: pin.x, cy: pin.y, r: 7, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, cg);
      }
      const lab = (name, a, lx, ly, text, anchor) => {
        const g = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg);
        el("circle", { cx: a[0], cy: a[1], r: 2.6, fill: "var(--ink)", stroke: "var(--panel)" }, g);
        el("line", { x1: a[0], y1: a[1], x2: lx, y2: ly, stroke: "var(--ink)", "stroke-width": 0.9, "stroke-dasharray": "2 2" }, g);
        halo(T(g, lx + (anchor === "end" ? -4 : 4), ly + 4, text, 13, { "text-anchor": anchor }));
      };
      if (d.key === "inline") {
        const c = cyls[0];
        lab("cylinder", [C.x + 27, C.y - c.k.s - 6], 176, 66, "Cylinder", "start");
        lab("piston", [C.x + 22, c.P.y + 4], 176, 108, "Piston", "start");
        lab("rod", [(c.P.x + pin.x) / 2, (c.P.y + pin.y) / 2], 176, 152, "Connecting rod", "start");
        lab("crankpin", [pin.x + 6, pin.y - 2], 176, 196, "Crankpin", "start");
        lab("shaft", [C.x - 10, C.y + 6], 100, 256, "Crankshaft", "end");
      } else if (d.key === "vtype") {
        // bank labels beside the two heads, then the angle between the axes
        for (const [i, side] of [[0, -1], [1, 1]]) {
          const c = cyls[i];
          const hx = C.x + c.u.x * (c.k.s + 38), hy = C.y + c.u.y * (c.k.s + 38);
          lab("bank", [hx + side * 8, hy], side < 0 ? 8 : 292, hy - 34, "Bank", side < 0 ? "start" : "end");
        }
        const r = 62, a0 = rad(-45), a1 = rad(45);
        const ag = part(LP, "angle", svg);
        el("path", { d: `M${C.x + r * Math.sin(a0)} ${C.y - r * Math.cos(a0)} A${r} ${r} 0 0 1 ${C.x + r * Math.sin(a1)} ${C.y - r * Math.cos(a1)}`, fill: "none", stroke: "var(--ink)", "stroke-width": 1.4, "stroke-dasharray": "5 3" }, ag);
        halo(T(ag, C.x, C.y - r - 14, "90°", 16, { "text-anchor": "middle", "font-weight": 700 }));
        halo(T(ag, C.x, C.y - r - 48, "the army manual's", 12, { "text-anchor": "middle", fill: "var(--muted)" }));
        halo(T(ag, C.x, C.y - r - 34, "usual angle", 12, { "text-anchor": "middle", fill: "var(--muted)" }));
        lab("rod", [(cyls[0].P.x + pin.x) / 2, (cyls[0].P.y + pin.y) / 2], 8, 246, "Connecting rods", "start");
        lab("crankpin", [pin.x + 4, pin.y + 4], 292, 246, "Crankpin", "end");
      } else {
        halo(T(svg, 150, 236, "cylinders 180° apart", 14, { "text-anchor": "middle" }));
        lab("rod", [(cyls[1].P.x + cyls[1].E.x) / 2, (cyls[1].P.y + cyls[1].E.y) / 2 + 3], 292, 196, "Connecting rod", "end");
        lab("shaft", [C.x, C.y - A - 2], 178, 46, "Crankshaft", "start");
        lab("cylinder", [C.x - 118, C.y - 30], 8, 70, "Cylinder", "start");
        lab("piston", [cyls[1].P.x + 4, cyls[1].P.y - 20], 292, 86, "Piston", "end");
      }
      attachLabels(svg, box, LP);
      cell.appendChild(h("p", { class: "l5-note" })).textContent = d.note.charAt(0).toUpperCase() + d.note.slice(1) + ".";
    }
    partsKey(host, LP, ["inline", "vtype", "opposed", "bank", "angle", "cylinder", "piston", "rod", "crankpin", "shaft"]);
  }

  /* ------------------------------------------------------------------------------------------ six crankshaft */
  const SP = {
    shaft: ["Crankshaft", "The six throws and the main journals between them, all turning about one center line."],
    throw: ["Crank throw", "The offset part of the crankshaft that carries a crankpin: the crankpin and the two side pieces that hold it out from the main journals."],
    crankpin: ["Crankpin", "The offset pin each connecting rod's lower end turns on. It goes round a circle as the crankshaft turns."],
    journal: ["Main journal", "A smooth surface on the crankshaft's own center line. It does not move up and down."],
    cylinder: ["Cylinder", "The bore each piston slides in. The cylinders are numbered 1 to 6 from the left, as the army manual numbers them in its example."],
    piston: ["Piston", "Rises and falls as its throw goes round."],
    rod: ["Connecting rod", "Joins each piston to its crankpin. Seen from the side, the rod swings toward and away from you, so it looks straight."],
    tdc: ["TDC", "The highest point of the piston's travel."],
    bdc: ["BDC", "The lowest point of the piston's travel."],
    hands: ["Hands in the end view", "Looking along the crankshaft from one end, each throw is a hand pointing out from the center. There are only three directions, with two throws in each."],
    angle: ["120°", "The angle between two neighbouring hands, measured round the crankshaft's center line."],
    angleRead: ["Crank angle", "How far the crankshaft has turned, in degrees. Two turns, 720°, are one cycle of a four-stroke engine."],
  };
  // each pair's direction in the end view at crank angle 0, clockwise from straight up: 1 and 6 up, 3 and 4 at 4 o'clock, 2 and 5 at 8 o'clock
  // (TM 9-8000's end view, Fig. 3-35). Turning clockwise by 120 degrees brings 2 and 5 to the top.
  const PAIRS = [{ name: "1 and 6", base: 0 }, { name: "2 and 5", base: 240 }, { name: "3 and 4", base: 120 }];
  const PAIR_OF = [0, 1, 2, 2, 1, 0];                          // index in PAIRS for cylinders 1..6
  function sixCrankshaft(host) {
    host.classList.add("fig", "fig-sixcrank");
    const top = h("div", { class: "fig-engine l5-top" });
    host.appendChild(top);
    const AX = 215, A = 24, RR = 3.5, PITCH = 80, X0 = 150;
    const W = 640, H = 292;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "group", "aria-label": "An in-line six crankshaft seen from the side, with a piston and connecting rod above each of its six throws" }, top);
    const cx = i => X0 + PITCH * i;
    const k0 = sliderCrank(0, A, RR), k180 = sliderCrank(180, A, RR);
    const TDCY = AX - k0.s - 14, BDCY = AX - k180.s - 14;            // piston crown at TDC and at BDC
    // cylinders (behind everything)
    for (let i = 0; i < 6; i++) {
      const g = part(SP, "cylinder", svg);
      el("rect", { x: cx(i) - 27, y: TDCY - 18, width: 7, height: BDCY - TDCY + 58, fill: "var(--metal)", opacity: 0.55 }, g);
      el("rect", { x: cx(i) + 20, y: TDCY - 18, width: 7, height: BDCY - TDCY + 58, fill: "var(--metal)", opacity: 0.55 }, g);
      el("rect", { x: cx(i) - 27, y: TDCY - 28, width: 54, height: 11, fill: "var(--metal-dark)", opacity: 0.8 }, g);
    }
    // TDC and BDC lines for the piston's top
    for (const [y, name, key] of [[TDCY, "TDC", "tdc"], [BDCY, "BDC", "bdc"]]) {
      const g = part(SP, key, svg);
      el("line", { x1: 116, x2: cx(5) + 44, y1: y, y2: y, stroke: "var(--muted)", "stroke-dasharray": "3 4" }, g);
      T(g, cx(5) + 50, y + 5, name, 16, { "text-anchor": "start", fill: "var(--muted)" });
    }
    // numbers above the cylinders
    const badges = [];
    for (let i = 0; i < 6; i++) {
      const g = el("g", { "aria-hidden": "true" }, svg);
      badges.push(el("circle", { cx: cx(i), cy: TDCY - 52, r: 15, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, g));
      T(g, cx(i), TDCY - 46, String(i + 1), 19, { "text-anchor": "middle", "font-weight": 700 });
    }
    // crankshaft: main journals, then per throw: webs, crankpin, rod, piston
    const shaft = part(SP, "shaft", svg);
    const jg = part(SP, "journal", shaft);
    const jr = [];
    for (let i = -1; i < 6; i++) {
      const x1 = i < 0 ? 112 : cx(i) + 22, x2 = i === 5 ? cx(5) + 62 : cx(i + 1) - 22;
      jr.push(el("rect", { x: x1, y: AX - 8, width: x2 - x1, height: 16, fill: "var(--metal)", stroke: "var(--metal-dark)" }, jg));
    }
    const th = [];
    for (let i = 0; i < 6; i++) {
      const g = part(SP, "throw", svg);
      const web1 = el("rect", { x: cx(i) - 23, width: 11, rx: 5, fill: "var(--metal)", stroke: "var(--metal-dark)" }, g);
      const web2 = el("rect", { x: cx(i) + 12, width: 11, rx: 5, fill: "var(--metal)", stroke: "var(--metal-dark)" }, g);
      const cpg = part(SP, "crankpin", g);
      const pin = el("rect", { x: cx(i) - 17, width: 34, height: 13, fill: "var(--metal)", stroke: "var(--metal-dark)" }, cpg);
      th.push({ web1, web2, pin });
    }
    const rg = part(SP, "rod", svg), pg = part(SP, "piston", svg);
    const rods = [], pis = [];
    for (let i = 0; i < 6; i++) {
      rods.push(el("line", { x1: cx(i), x2: cx(i), stroke: "var(--metal-dark)", "stroke-width": 8, "stroke-linecap": "round" }, rg));
      const g = el("g", {}, pg);
      const body = el("rect", { x: cx(i) - 20, width: 40, height: 38, rx: 3, fill: "var(--metal)", stroke: "var(--metal-dark)", "stroke-width": 1.2 }, g);
      el("circle", { cx: cx(i), r: 4, fill: "var(--panel)", stroke: "var(--ink)" }, g);
      pis.push({ g, body, pinc: g.lastChild });
    }
    // labels (shown when the drawing is wide enough to read them; the key under the drawing is always there)
    const labs = el("g", { "aria-hidden": "true", class: "l5-labs" }, svg);
    const items = [["piston", "Piston"], ["rod", "Connecting rod"], ["crankpin", "Crankpin"], ["throw", "Crank throw"], ["shaft", "Crankshaft"]];
    const labEl = {};
    items.forEach(([key, text], i) => {
      const g = el("g", { "data-part": key, class: "fig-part" }, labs);
      const line = el("line", { stroke: "var(--ink)", "stroke-width": 0.9, "stroke-dasharray": "2 2" }, g);
      const dot = el("circle", { r: 2.6, fill: "var(--ink)", stroke: "var(--panel)" }, g);
      const t = halo(T(g, 4, 0, text, 13, {}));
      labEl[key] = { line, dot, t, g };
    });
    const jlab = el("g", { "data-part": "journal", class: "fig-part l5-labs", "aria-hidden": "true" }, svg);
    el("line", { x1: cx(2) + 40, y1: AX + 4, x2: cx(2) + 40, y2: AX + 54, stroke: "var(--ink)", "stroke-width": 0.9, "stroke-dasharray": "2 2" }, jlab);
    el("circle", { cx: cx(2) + 40, cy: AX + 4, r: 2.6, fill: "var(--ink)", stroke: "var(--panel)" }, jlab);
    halo(T(jlab, cx(2) + 40, AX + 70, "Main journal", 13, { "text-anchor": "middle" }));
    attachLabels(svg, top, SP);
    partsKey(top, SP, ["cylinder", "shaft", "throw", "crankpin", "journal", "piston", "rod", "tdc", "bdc", "hands", "angle", "angleRead"]);

    // second row: end view and controls
    const row2 = h("div", { class: "l5-row2" });
    host.appendChild(row2);
    const endBox = h("div", { class: "l5-end fig-engine" });
    row2.appendChild(endBox);
    const ev = el("svg", { viewBox: "-40 0 340 270", role: "group", "aria-label": "The crankshaft seen from one end: three hands 120 degrees apart, labelled 1 and 6, 3 and 4, 2 and 5" }, endBox);
    const O = { x: 130, y: 136 }, RH = 72;
    const hg = part(SP, "hands", ev);
    el("circle", { cx: O.x, cy: O.y, r: RH, fill: "none", stroke: "var(--line)", "stroke-dasharray": "3 4" }, hg);
    const hand = PAIRS.map((p, i) => {
      const g = el("g", {}, hg);
      const ln = el("line", { x1: O.x, y1: O.y, stroke: "var(--metal)", "stroke-width": 7, "stroke-linecap": "round" }, g);
      const dot = el("circle", { r: 9, fill: "var(--metal)", stroke: "var(--ink)", "stroke-width": 1.4 }, g);
      const lab = halo(T(ev, 0, 0, p.name, 15, { "text-anchor": "middle", "font-weight": 700 }));
      return { ln, dot, lab };
    });
    el("circle", { cx: O.x, cy: O.y, r: 7, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, ev);
    const ag = part(SP, "angle", ev);
    const arc = el("path", { fill: "none", stroke: "var(--ink)", "stroke-width": 1.5 }, ag);
    const arcT = halo(T(ag, 0, 0, "120°", 14, { "text-anchor": "middle", "font-weight": 700 }));
    const tdcT = halo(T(ev, O.x, 16, "TDC", 14, { "text-anchor": "middle", fill: "var(--muted)" }));
    el("line", { x1: O.x, x2: O.x, y1: 22, y2: O.y - RH - 8, stroke: "var(--muted)", "stroke-dasharray": "2 3" }, ev);
    halo(T(ev, O.x, 264, "BDC", 14, { "text-anchor": "middle", fill: "var(--muted)" }));
    el("line", { x1: O.x, x2: O.x, y1: O.y + RH + 8, y2: 250, stroke: "var(--muted)", "stroke-dasharray": "2 3" }, ev);
    attachLabels(ev, endBox, SP);
    const side = h("div", { class: "fig-side" });
    row2.appendChild(side);
    side.innerHTML = `
      <dl class="fig-readout">
        <div><dt>Crank angle</dt><dd data-r="ang"></dd></div>
        <div><dt>At the top (TDC)</dt><dd class="small" data-r="top"></dd></div>
      </dl>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <label class="fig-speed">Turn the crankshaft <input type="range" min="0" max="720" step="1" value="0" data-a="turn" aria-label="Turn the crankshaft, crank angle in degrees from 0 to 720"></label>
      <label class="l5-check"><input type="checkbox" data-a="pairs"> Show pairs</label>
      <div class="l5-swatches" data-r="sw">${pairKey(0, "1 and 6")}${pairKey(1, "2 and 5")}${pairKey(2, "3 and 4")}</div>
      <p class="fig-hint">The crankshaft turns clockwise as you look at the end view in this drawing. Which way a real engine turns, and how its cylinders are numbered, come from its manual.</p>`;
    const R_ = k => side.querySelector(`[data-r="${k}"]`), slider = side.querySelector('[data-a="turn"]'), chk = side.querySelector('[data-a="pairs"]');
    let phi = 0, pairs = false, svgW = 640;
    function paint() {
      const col = () => "var(--metal)";
      for (let i = 0; i < 6; i++) {
        const base = PAIRS[PAIR_OF[i]].base, al = base + phi;
        const k = sliderCrank(al, A, RR);
        const pinY = AX - k.cy, P = AX - k.s;
        const y1 = Math.min(AX, pinY) - 7, y2 = Math.max(AX, pinY) + 7;
        for (const w of [th[i].web1, th[i].web2]) { w.setAttribute("y", y1); w.setAttribute("height", y2 - y1); w.style.fill = col(i); }
        th[i].pin.setAttribute("y", pinY - 6.5); th[i].pin.style.fill = col(i);
        rods[i].setAttribute("y1", P); rods[i].setAttribute("y2", pinY);
        pis[i].body.setAttribute("y", P - 14); pis[i].pinc.setAttribute("cy", P);
        pis[i].body.style.fill = col(i);
        pairMark(badges[i], pairs ? PAIR_OF[i] : null, 3.5);
      }
      // end view
      const pts = PAIRS.map(p => { const a = rad(p.base + phi); return { x: O.x + RH * Math.sin(a), y: O.y - RH * Math.cos(a), a }; });
      PAIRS.forEach((p, i) => {
        const c = "var(--metal)", q = pts[i];
        hand[i].ln.setAttribute("x2", q.x); hand[i].ln.setAttribute("y2", q.y); hand[i].ln.style.stroke = c; hand[i].ln.style.strokeDasharray = pairs ? ["none", "12 8", "0.1 12"][i] : ""; hand[i].ln.style.strokeLinecap = pairs && i === 1 ? "butt" : "";
        hand[i].dot.setAttribute("cx", q.x); hand[i].dot.setAttribute("cy", q.y); hand[i].dot.style.fill = c;
        // labels beyond the end dot: hands pointing sideways get a label anchored away from the dot, so it never runs into it
        const sx = Math.sin(q.a), side = Math.abs(sx) > 0.7;
        const LR = side ? RH + 18 : RH + 27;
        hand[i].lab.setAttribute("x", O.x + LR * sx); hand[i].lab.setAttribute("y", O.y - LR * Math.cos(q.a) + 5);
        hand[i].lab.setAttribute("text-anchor", side ? (sx > 0 ? "start" : "end") : "middle");
        hand[i].lab.style.fill = "var(--ink)";
      });
      // 120 degrees between the hand "1 and 6" and the next one clockwise ("3 and 4")
      const a0 = rad(phi), a1 = a0 + rad(120), r = 34;
      arc.setAttribute("d", `M${O.x + r * Math.sin(a0)} ${O.y - r * Math.cos(a0)} A${r} ${r} 0 0 1 ${O.x + r * Math.sin(a1)} ${O.y - r * Math.cos(a1)}`);
      const am = (a0 + a1) / 2;
      arcT.setAttribute("x", O.x + 55 * Math.sin(am)); arcT.setAttribute("y", O.y - 55 * Math.cos(am) + 5);
      // readout
      const norm = d => ((d % 360) + 360) % 360;
      const at = x => PAIRS.filter(p => norm(p.base + phi) === x).map(p => p.name);
      R_("ang").textContent = `${phi}°`;
      const t = at(0);
      R_("top").textContent = t.length ? t[0] : "none exactly";
      const b = at(180);
      R_("state").textContent = `Crank angle ${phi}° (${phi < 360 ? "first turn" : phi === 360 ? "one turn done" : "second turn"}). ` +
        (t.length ? `Pistons ${t[0]} are at TDC. ` : "No piston is exactly at TDC. ") + (b.length ? `Pistons ${b[0]} are at BDC.` : "No piston is exactly at BDC.");
      slider.setAttribute("aria-valuetext", `${phi} degrees` + (t.length ? `, pistons ${t[0]} at TDC` : ""));
      layoutLabels();
    }
    slider.addEventListener("input", () => { phi = +slider.value; paint(); });
    chk.addEventListener("change", () => { pairs = chk.checked; R_("sw").classList.toggle("on", pairs); paint(); });
    function layoutLabels() {
      const show = svgW >= 520;
      labs.style.display = show ? "" : "none"; jlab.style.display = show ? "" : "none";
      if (!show) return;
      // slots on the left margin, in order of the anchors' heights; anchors are on throw 1's parts
      const i = 0, base = PAIRS[PAIR_OF[i]].base + phi, k = sliderCrank(base, A, RR);
      const pinY = AX - k.cy, P = AX - k.s;
      const webMid = (Math.min(AX, pinY) + Math.max(AX, pinY)) / 2;
      const anchors = {
        piston: [cx(i) - 20, P + 6], rod: [cx(i), (P + 14 + pinY) / 2], crankpin: [cx(i) - 6, pinY],
        throw: [cx(i) - 18, webMid], shaft: [cx(0) - 38, AX],
      };
      const order = Object.keys(anchors).sort((a, b) => anchors[a][1] - anchors[b][1]);
      const slotY = [AX - 130, AX - 92, AX - 54, AX - 16, AX + 22];
      order.forEach((key, n) => {
        const L_ = labEl[key], a = anchors[key], y = slotY[n];
        L_.dot.setAttribute("cx", a[0]); L_.dot.setAttribute("cy", a[1]);
        L_.line.setAttribute("x1", a[0]); L_.line.setAttribute("y1", a[1]); L_.line.setAttribute("x2", 8 + 104); L_.line.setAttribute("y2", y);
        L_.t.setAttribute("x", 4); L_.t.setAttribute("y", y + 5);
      });
    }
    if (window.ResizeObserver) new ResizeObserver(es => { const w = es[0].contentRect.width; if (w > 0) { svgW = w; layoutLabels(); } }).observe(svg);
    paint();
  }

  /* ------------------------------------------------------------------------------------------------ ring */
  const RP = {
    push: ["A cylinder's useful push", "The part of a power stroke that pushes usefully: about 145° of crank rotation in the army manual's example. The exhaust valve opens before BDC, so the stroke's last part gives little."],
    overlap: ["Power overlap", "Where one cylinder's push starts before the previous one has ended, so two cylinders push at once."],
    nopush: ["No push", "Where no cylinder is pushing. The flywheel alone carries the crankshaft and its load through it."],
    ring: ["The 720° ring", "The ring stands for the whole 720° cycle, two turns of the crankshaft, with 0° at the top. One crank degree is half a degree round the ring."],
  };
  function powerRing(host) {
    host.classList.add("fig", "fig-ring");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const W = 550, Hh = 520, C = { x: 272, y: 246 };
    const svg = el("svg", { viewBox: `0 0 ${W} ${Hh}`, role: "group", "aria-label": "A ring standing for the 720 degree cycle, with each cylinder's useful push drawn as an arc" }, box);
    const pt = (r, deg) => [C.x + r * Math.sin(rad(deg / 2)), C.y - r * Math.cos(rad(deg / 2))];       // deg: crank degrees, 0 at the top
    const sector = (r0, r1, d0, d1) => {
      const [a, b] = [pt(r1, d0), pt(r1, d1)], [c, d] = [pt(r0, d1), pt(r0, d0)], big = (d1 - d0) / 2 > 180 ? 1 : 0;
      return `M${a[0]} ${a[1]} A${r1} ${r1} 0 ${big} 1 ${b[0]} ${b[1]} L${c[0]} ${c[1]} A${r0} ${r0} 0 ${big} 0 ${d[0]} ${d[1]} Z`;
    };
    const base = part(RP, "ring", svg);
    el("circle", { cx: C.x, cy: C.y, r: 199, fill: "none", stroke: "var(--line)" }, base);
    el("circle", { cx: C.x, cy: C.y, r: 183, fill: "none", stroke: "var(--line)" }, base);
    const sumG = el("g", {}, svg), trackG = el("g", {}, svg), labG = el("g", { "aria-hidden": "true" }, svg), calls = el("g", { "aria-hidden": "true" }, svg);
    for (const d of [0, 180, 360, 540]) {
      const [a, b] = [pt(180, d), pt(210, d)];
      el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: "var(--muted)" }, svg);
      const [tx, ty] = pt(220, d);
      T(svg, d === 0 ? tx - 8 : tx, ty + 5, d === 0 ? "0° and 720°" : `${d}°`, 15, { "text-anchor": d === 0 ? "end" : "middle", fill: "var(--muted)" });
    }
    halo(T(svg, C.x, C.y - 4, "720°", 22, { "text-anchor": "middle", "font-weight": 700 }));
    halo(T(svg, C.x, C.y + 16, "cycle", 12, { "text-anchor": "middle", fill: "var(--muted)" }));
    T(svg, C.x, 510, "one cycle: 720° of crank rotation, two turns", 16, { "text-anchor": "middle" });
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <div class="l5-counts" role="group" aria-label="Number of cylinders">
        <button type="button" data-n="1">1 cylinder</button><button type="button" data-n="4">4 cylinders</button>
        <button type="button" data-n="6">6 cylinders</button><button type="button" data-n="8">8 cylinders</button>
      </div>
      <dl class="fig-readout">
        <div><dt>A power stroke starts every</dt><dd data-r="every"></dd></div>
        <div><dt>Each push lasts about</dt><dd data-r="push"></dd></div>
        <div><dt data-r="gapname"></dt><dd data-r="gap"></dd></div>
        <div><dt>Cylinders pushing at once</dt><dd class="small" data-r="at"></dd></div>
      </dl>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <div class="l5-strip"></div>
      <div class="l5-swatchline"><span style="--c: ${STROKE.power[1]}">a cylinder's push</span><span style="--c: var(--brass)">power overlap (two push)</span><span style="--c: var(--panel)">no push</span></div>`;
    const strip = el("svg", { viewBox: "0 0 440 126", role: "img", "aria-label": "How many cylinders push at each crank angle from 0 to 720 degrees" }, side.querySelector(".l5-strip"));
    const R_ = k => side.querySelector(`[data-r="${k}"]`);
    attachLabels(svg, box, RP);
    partsKey(box, RP, ["ring", "push", "overlap", "nopush"]);
    const ORD = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"];
    function draw(n) {
      sumG.innerHTML = ""; trackG.innerHTML = ""; labG.innerHTML = ""; calls.innerHTML = ""; strip.innerHTML = "";
      side.querySelectorAll("[data-n]").forEach(b => b.setAttribute("aria-pressed", String(+b.dataset.n === n)));
      const gap = 720 / n;
      // how many pushes cover each crank degree
      const count = [];
      for (let d = 0; d < 720; d++) { let c = 0; for (let k = 0; k < n; k++) { const s = k * gap, off = (((d + 0.5 - s) % 720) + 720) % 720; if (off < PUSH) c++; } count.push(c); }
      const runs = []; for (let d = 0; d < 720; d++) { const l = runs[runs.length - 1]; if (l && l.c === count[d]) l.e = d + 1; else runs.push({ s: d, e: d + 1, c: count[d] }); }
      // summary ring: no push / one / two
      const sg = el("g", {}, sumG);
      runs.forEach(r => {
        const kind = r.c === 0 ? "nopush" : r.c > 1 ? "overlap" : "push";
        const g = part(RP, kind, sg);
        el("path", { d: sector(184.5, 198.5, r.s, r.e), fill: r.c === 0 ? "var(--panel)" : r.c > 1 ? "var(--brass)" : STROKE.power[1], stroke: "var(--ink)", "stroke-width": r.c === 0 ? 0.6 : 1 }, g);
        if (r.c === 0) el("path", { d: sector(185.5, 197.5, r.s, r.e), fill: "none", stroke: "var(--muted)", "stroke-dasharray": "2 3" }, g);
      });
      // tracks: one arc per cylinder, inside the summary ring
      for (let k = 0; k < n; k++) {
        const r1 = 176 - 15.5 * k, r0 = r1 - 14, s = k * gap;
        const g = part(RP, "push", trackG);
        el("path", { d: sector(r0, r1, 0, 719.99), fill: "none", stroke: "var(--line)", "stroke-width": 0.6 }, trackG);
        el("path", { d: sector(r0, r1, s, s + PUSH), fill: STROKE.power[1], stroke: "var(--ink)", "stroke-width": 1.2 }, g);
        const [x, y] = pt((r0 + r1) / 2, s + PUSH / 2);
        T(labG, x, y + 4, ORD[k], 12, { "text-anchor": "middle", "font-weight": 600 });
      }
      // call-outs at the first gap or overlap
      const kindRuns = runs.filter(r => n > 4 ? r.c > 1 : r.c === 0);             // the gaps, or the overlaps, of this count
      const near = n > 4 ? 20 : 150, first = kindRuns.slice().sort((a, b) => Math.abs((a.s + a.e) / 2 - near) - Math.abs((b.s + b.e) / 2 - near))[0];
      if (first) {
        const mid = (first.s + first.e) / 2, [a, b] = [pt(199, mid), pt(212, mid)];
        el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: "var(--ink)", "stroke-width": 1.2 }, calls);
        const [tx, ty] = pt(215, mid), right = tx >= C.x;
        halo(T(calls, tx + (right ? 2 : -2), ty + 4, n > 4 ? "power overlap" : "no push", 15, { "text-anchor": right ? "start" : "end", "font-weight": 700 }));
      }
      // readout
      const every = gap, lack = every - PUSH;
      R_("every").textContent = `${every}°`;
      R_("push").textContent = `${PUSH}°`;
      R_("gapname").textContent = lack > 0 ? "Gap, with no push" : "Power overlap";
      R_("gap").textContent = `${Math.abs(lack)}°`;
      const maxc = Math.max(...count), minc = Math.min(...count);
      R_("at").textContent = minc === maxc ? String(maxc) : `${minc} to ${maxc}`;
      R_("state").textContent = n === 1
        ? `One cylinder: a power stroke every ${every}°, a push of ${PUSH}°. That leaves ${lack}° with no push, once per cycle: the flywheel carries the crankshaft through all of it.`
        : lack > 0
          ? `${n} cylinders: a power stroke every ${every}°, a push of ${PUSH}°. After each push there is a gap of ${every} − ${PUSH} = ${lack}° with no push, ${n} times per cycle.`
          : `${n} cylinders: a power stroke every ${every}°, a push of ${PUSH}°. Each push starts ${PUSH} − ${every} = ${-lack}° before the last one ends: that is power overlap. There is no moment with no push.`;
      // strip: pushes counted at each crank angle
      const X = d => 24 + 410 * d / 720, Y0 = 80, UNIT = 28;
      el("line", { x1: X(0), x2: X(720), y1: Y0, y2: Y0, stroke: "var(--ink)" }, strip);
      runs.forEach(r => { if (r.c) el("rect", { x: X(r.s), y: Y0 - r.c * UNIT, width: X(r.e) - X(r.s), height: r.c * UNIT, fill: r.c > 1 ? "var(--brass)" : STROKE.power[1], stroke: "var(--ink)", "stroke-width": 0.8 }, strip); });
      for (const d of [0, 180, 360, 540, 720]) {
        el("line", { x1: X(d), x2: X(d), y1: Y0, y2: Y0 + 6, stroke: "var(--ink)" }, strip);
        T(strip, X(d), Y0 + 22, `${d}°`, 13, { "text-anchor": d === 0 ? "start" : d === 720 ? "end" : "middle", fill: "var(--muted)" });
      }
      T(strip, 12, Y0 + 4, "0", 13, { fill: "var(--muted)", "text-anchor": "end" });
      T(strip, 12, Y0 - UNIT / 2 + 4, "1", 13, { fill: "var(--muted)", "text-anchor": "end" });
      T(strip, 12, Y0 - UNIT * 1.5 + 4, "2", 13, { fill: "var(--muted)", "text-anchor": "end" });
      T(strip, 0, 12, "cylinders pushing at each crank angle", 14, {});
      T(strip, X(360), 120, "crank angle (degrees)", 13, { "text-anchor": "middle", fill: "var(--muted)" });
    }
    side.querySelectorAll("[data-n]").forEach(b => b.addEventListener("click", () => draw(+b.dataset.n)));
    draw(4);
  }

  /* ------------------------------------------------------------------------------------------- stroke chart */
  const ORDER = [1, 5, 3, 6, 2, 4];                           // TM 9-8000's six: firing order 1-5-3-6-2-4
  const SHIFT = 720 / 6;
  const START_OPEN = [0, 1, 3];                               // rows that start filled in: cylinders 1, 5 and 6 (places 1, 2 and 4 in the firing order)
  const STROKES = ["intake", "compression", "power", "exhaust"];
  const mod = (x, m) => ((x % m) + m) % m;
  // where cylinder at firing position k is in its own cycle when cylinder 1 is at x degrees in its cycle
  const own = (k, x) => mod(x - SHIFT * k, 720);
  function describe(a) {
    // a: degrees into the cylinder's own cycle (0 = TDC at the end of the exhaust stroke, 360 = TDC on the compression stroke)
    const r = Math.round(a * 100) / 100;
    if (r === 360) return "TDC on the compression stroke";
    if (r === 0) return "TDC on the exhaust stroke";
    if (r === 180) return "BDC, between the intake and compression strokes";
    if (r === 540) return "BDC, between the power and exhaust strokes";
    const s = STROKES[Math.floor(r / 180)], d = r - 360;
    const dd = Math.round(Math.abs(d) * 10) / 10;
    return `${STROKE[s][0]} stroke, ${dd}° ${d < 0 ? "before" : "after"} its TDC on the compression stroke`;
  }
  function strokeChart(host) {
    host.classList.add("fig", "fig-chart5");
    const root = h("div", { class: "l5-chart" });
    host.appendChild(root);
    root.innerHTML = `
      <p class="fig-hint" style="margin:0 0 8px">Firing order 1-5-3-6-2-4, top to bottom. Every bar is one cylinder's 720° cycle. The scale is crank angle counted from now, the moment cylinder 1 is at TDC on the compression stroke: 360° before now at the left, 360° after now at the right.</p>
      <div class="fig-controls l5-line" hidden><button type="button" data-m="line">Line them up</button></div>
      <div class="l5-axis" aria-hidden="true"></div>
      <div class="l5-rows"></div>
      <div class="l5-swatchline" style="margin-top:6px"></div>
      <div class="l5-slide" hidden><label class="fig-speed">Move the pointer <input type="range" min="0" max="720" step="1" value="360" aria-label="Move the pointer: crank angle from 360 degrees before now to 360 degrees after now"></label>
        <p class="l5-note-push" data-r="push"></p></div>
      <p class="fig-state" aria-live="polite" data-r="state"></p>`;
    const axis = root.querySelector(".l5-axis"), rowsBox = root.querySelector(".l5-rows");
    // the scale counts from now (cylinder 1 at TDC on the compression stroke), so no stroke name sits above all six bars
    // (the 180° marks carry no words: on a phone there is no room, and their side of "now" says before or after)
    [[0, "360°", "before now", "left", 20], [180, "180°", "", "center", 12], [360, "now", "", "center", 12], [540, "180°", "", "center", 12], [720, "360°", "after now", "right", 20]].forEach(([d, b, t, al, wd]) => {
      const e = h("div", {}, `<b>${b}</b>${t}`);
      e.style.width = `${wd}%`;
      e.style.left = al === "left" ? "0" : al === "right" ? "auto" : `calc(${d / 7.2}% - ${wd / 2}%)`;
      if (al === "right") e.style.right = "0";
      e.style.textAlign = al;
      axis.appendChild(e);
    });
    root.querySelector(".l5-swatchline").innerHTML = STROKES.map(s => `<span style="--c: ${STROKE[s][1]}">${STROKE[s][0]}</span>`).join("") + `<span style="--c: var(--brass)" hidden data-r="pushkey">useful push, about ${PUSH}°</span>`;
    const state = { x: 360, open: new Set(START_OPEN) };
    const rows = [];
    ORDER.forEach((cyl, k) => {
      const row = h("div", { class: "l5-row" });
      row.innerHTML = `<div class="l5-head"><strong>Cylinder ${cyl}</strong><span class="l5-order">${["first", "second", "third", "fourth", "fifth", "sixth"][k]} in the firing order</span></div>
        <div class="l5-read" aria-live="polite"></div><div class="l5-bar"></div>`;
      rowsBox.appendChild(row);
      const btn = h("button", { type: "button", "aria-label": `Uncover cylinder ${cyl}` }, `Uncover cylinder ${cyl}`);
      btn.addEventListener("click", () => { state.open.add(k); redraw(); const r = row.querySelector(".l5-read"); r.setAttribute("tabindex", "-1"); r.focus(); });
      rows.push({ k, cyl, row, btn, read: row.querySelector(".l5-read"), bar: row.querySelector(".l5-bar"), head: row.querySelector(".l5-head") });
    });
    // the pointer: a mark inside every bar (so it never crosses a heading or a reading), and its name under the last bar
    const nowLab = h("div", { class: "l5-nowlab", "aria-hidden": "true" }, "now");
    rowsBox.appendChild(nowLab);
    const fromNow = x => x === 360 ? "now" : `${Math.abs(x - 360)}° ${x < 360 ? "before" : "after"} now`;
    const slide = root.querySelector(".l5-slide"), slider = slide.querySelector("input");
    const stateP = root.querySelector('[data-r="state"]');
    const lineBox = root.querySelector(".l5-line");
    const bounds = k => [...new Set([0, 720, ...[0, 180, 360, 540].map(b => mod(b + SHIFT * k, 720))])].sort((a, b) => a - b);
    function redraw() {
      const all = state.open.size === 6;
      slide.hidden = !all;
      lineBox.hidden = !all;
      root.querySelector('[data-r="pushkey"]').hidden = !all;
      nowLab.textContent = fromNow(state.x);
      nowLab.style.left = `${state.x / 7.2}%`;
      nowLab.style.transform = state.x < 60 ? "none" : state.x > 660 ? "translateX(-100%)" : "translateX(-50%)";
      slider.setAttribute("aria-valuetext", fromNow(state.x));
      const marks = bar => {
        [180, 360, 540].forEach(d => { const t = h("div", { class: "l5-tick" }); t.style.left = `${d / 7.2}%`; bar.appendChild(t); });
        const m = h("div", { class: "l5-mark" }); m.style.left = `${state.x / 7.2}%`; bar.appendChild(m);
      };
      rows.forEach(r => {
        const open = state.open.has(r.k);
        r.bar.innerHTML = ""; r.head.querySelector("button")?.remove();
        r.bar.classList.toggle("is-covered", !open);
        if (!open) {
          r.bar.appendChild(h("div", { class: "l5-covered" }, `<span>Covered. Say which stroke cylinder ${r.cyl} is on, then uncover.</span>`));
          marks(r.bar);
          r.read.replaceChildren();
          r.head.appendChild(r.btn);
          return;
        }
        const bs = bounds(r.k);
        for (let i = 0; i < bs.length - 1; i++) {
          const s = bs[i], e = bs[i + 1], mid = (s + e) / 2, st = STROKES[Math.floor(own(r.k, mid) / 180)];
          const seg = h("div", { class: "l5-seg" }, STROKE[st][0]);
          seg.style.left = `${s / 7.2}%`; seg.style.width = `${(e - s) / 7.2}%`; seg.style.background = STROKE[st][1];
          seg.dataset.deg = String(e - s);
          r.bar.appendChild(seg);
        }
        if (all) {
          // the useful push: 145 degrees from the start of the power stroke (own 360), possibly wrapping past 720
          const s = mod(360 + SHIFT * r.k, 720), e = s + PUSH;
          const pieces = e > 720 ? [[s, 720], [0, e - 720]] : [[s, e]];
          pieces.forEach(([a, b]) => { const p = h("div", { class: "l5-push", title: `useful push, about ${PUSH}°` }); p.style.left = `${a / 7.2}%`; p.style.width = `${(b - a) / 7.2}%`; r.bar.appendChild(p); });
        }
        marks(r.bar);
        r.read.replaceChildren(h("span", {}, describe(own(r.k, state.x))));
      });
      fitLabels();
      const names = [...state.open].sort((a, b) => a - b).map(k => ORDER[k]);
      stateP.textContent = all ? "All six rows are uncovered. Move the pointer to see each cylinder's stroke; the strip along the bottom of each bar shows where its push lasts."
        : `Cylinders ${names.slice(0, -1).join(", ")} and ${names[names.length - 1]} are filled in. Uncover the others one at a time.`;
    }
    function fitLabels() {
      root.querySelectorAll(".l5-seg").forEach(s => { s.style.visibility = ""; if (s.scrollWidth > s.clientWidth + 1) s.style.color = "transparent"; else s.style.color = ""; });
    }
    if (window.ResizeObserver) new ResizeObserver(fitLabels).observe(rowsBox);

    /* Line them up (one press, only once every row is uncovered): a copy of each bar slides to the left by its firing
       delay after cylinder 1, k x 120 degrees for place k in the firing order, until all six bars are cylinder 1's. A copy
       always shows the same 720 degree window: at a slide of s degrees, the point d of the window shows the cylinder's own
       cycle at d + s, so a stroke that leaves the left end comes back in at the right, with its own name. Each row's reading
       line says how far its bar has moved; the readings come back when the copies fade. */
    const layer = h("div", { class: "fig-move", "aria-hidden": "true" });
    layer.style.display = "none";
    rowsBox.appendChild(layer);
    let ov = [];
    const slid = (k, p) => SHIFT * k * ease(p);
    function paintCopy(o, s) {
      o.bar.replaceChildren();
      const cuts = [...new Set([0, 720, ...[0, 180, 360, 540].map(b => mod(b + SHIFT * o.k - s, 720))].map(v => Math.round(v * 1000) / 1000))].sort((a, b) => a - b);
      for (let i = 0; i < cuts.length - 1; i++) {
        const a = cuts[i], b = cuts[i + 1];
        if (b - a < 1e-6) continue;
        const st = STROKES[Math.floor(own(o.k, (a + b) / 2 + s) / 180)];
        const seg = h("div", { class: "l5-seg" }, STROKE[st][0]);
        seg.style.left = `${a / 7.2}%`; seg.style.width = `${(b - a) / 7.2}%`; seg.style.background = STROKE[st][1];
        Object.assign(seg.dataset, { s: String(a), e: String(b), stroke: st });
        o.bar.appendChild(seg);
      }
      const ps = mod(360 + SHIFT * o.k - s, 720), pe = ps + PUSH;
      (pe > 720 ? [[ps, 720], [0, pe - 720]] : [[ps, pe]]).forEach(([a, b]) => {
        const q = h("div", { class: "l5-push" }); q.style.left = `${a / 7.2}%`; q.style.width = `${(b - a) / 7.2}%`;
        Object.assign(q.dataset, { s: String(a), e: String(b) }); o.bar.appendChild(q);
      });
      [180, 360, 540].forEach(d => { const tk = h("div", { class: "l5-tick" }); tk.style.left = `${d / 7.2}%`; o.bar.appendChild(tk); });
      const m = h("div", { class: "l5-mark" }); m.style.left = `${state.x / 7.2}%`; o.bar.appendChild(m);
      o.bar.querySelectorAll(".l5-seg").forEach(g => { g.style.color = g.scrollWidth > g.clientWidth + 1 ? "transparent" : ""; });
      const n = Math.round(s);
      o.read.textContent = o.k ? `moved ${n}° to the left` : "not moved";
      o.bar.dataset.slid = String(s);
    }
    const lineMove = oneMove(host, lineBox.querySelector("button"), stateP, layer, {
      T: 2600, hold: 2500,
      start: () => {
        layer.replaceChildren();
        const top = rowsBox.getBoundingClientRect();
        ov = rows.map(r => {
          const b = r.bar.getBoundingClientRect(), q = r.read.getBoundingClientRect();
          const box = h("div", { class: "l5-ov" });
          Object.assign(box.style, { left: `${b.left - top.left}px`, top: `${b.top - top.top}px`, width: `${b.width}px`, height: `${b.height}px` });
          const bar = h("div", { class: "l5-bar" });
          bar.dataset.k = String(r.k);
          box.appendChild(bar);
          const read = h("div", { class: "l5-ovread" });
          Object.assign(read.style, { left: `${q.left - top.left}px`, top: `${q.top - top.top}px` });
          read.dataset.k = String(r.k);
          layer.append(box, read);
          r.read.style.visibility = "hidden";
          return { k: r.k, bar, read };
        });
      },
      frame: p => ov.forEach(o => paintCopy(o, slid(o.k, p))),
      clear: () => { rows.forEach(r => { r.read.style.visibility = ""; }); layer.replaceChildren(); ov = []; },
      done: "Each bar moved left by its firing delay, 120° for each place after cylinder 1, until it matched cylinder 1's: every cylinder runs the same cycle, only later. A bar that had to move X degrees had its own TDC on the compression stroke X degrees after now, so at now that cylinder was X degrees before it. 600° before is the same as 120° after, because a whole cycle is 720°.",
    });
    slider.addEventListener("input", () => { lineMove.stop(); state.x = +slider.value; redraw(); });
    redraw();
  }

  /* ------------------------------------------------------------------------------------------- fold the turns */
  const FOLD_W = 360, FX = d => 24 + 312 * d / 720, FY = 74, FDY = 132, FR = 13;
  function foldTurns(host) {
    host.classList.add("fig", "fig-fold5");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    box.appendChild(h("p", { class: "fig-hint", style: "margin:0 0 8px" }, "The army manual's six, firing order 1-5-3-6-2-4. Degrees count from cylinder 1's TDC on its compression stroke."));
    const svg = el("svg", { viewBox: `0 0 ${FOLD_W} 270`, role: "img", "aria-label": "A strip for the 720 degree cycle with the six cylinders' compression TDCs marked every 120 degrees: 1 at 0, 5 at 120, 3 at 240, 6 at 360, 2 at 480, 4 at 600" }, box);
    const PAIR_OF = { 1: 0, 6: 0, 2: 1, 5: 1, 3: 2, 4: 2 };       // as the six-crankshaft figure: 1 and 6, 2 and 5, 3 and 4
    const half = (g, from, dy) => {
      el("rect", { x: FX(from), y: FY + dy, width: FX(from + 360) - FX(from), height: 12, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1 }, g);
      [0, 120, 240].forEach(d => {
        const k = (from + d) / 120, cyl = ORDER[k], x = FX(from + d);
        const m = el("g", { "data-cyl": String(cyl), "data-deg": String(from + d) }, g);
        el("line", { x1: x, x2: x, y1: FY + dy - 32 + FR, y2: FY + dy, stroke: "var(--ink)", "stroke-width": 1.5 }, m);
        el("circle", { cx: x, cy: FY + dy - 32, r: FR, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, m);
        T(m, x, FY + dy - 32 + 6, String(cyl), 16, { "text-anchor": "middle", "font-weight": 700 });
        T(m, x, FY + dy - 52, `${from + d}°`, 13, { "text-anchor": "middle", fill: "var(--muted)" });
      });
      const c = (FX(from) + FX(from + 360)) / 2;
      T(g, c, FY + dy + 32, from ? "second turn" : "first turn", 15, { "text-anchor": "middle" });
      T(g, c, FY + dy + 50, from ? "360° to 720°" : "0° to 360°", 14, { "text-anchor": "middle", fill: "var(--muted)" });
    };
    // where the second turn lands: a faint dashed outline, with no numbers or pair colors, so the space under the strip is
    // plainly waiting for something and gives nothing away
    el("rect", { x: FX(0) - FR - 6, y: FY + FDY - 74, width: FX(360) - FX(0) + 2 * FR + 12, height: 134, rx: 8, fill: "none",
      stroke: "var(--muted)", "stroke-width": 1, "stroke-dasharray": "4 4", opacity: 0.6, "data-k": "landing" }, svg);
    const first = el("g", { "data-half": "first" }, svg), second = el("g", { "data-half": "second" }, svg);
    half(first, 0, 0); half(second, 360, 0);
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, svg);
    layer.style.display = "none";
    const copy = el("g", { "data-half": "copy" }, layer);
    half(copy, 360, 0);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `<div class="fig-controls"><button type="button" data-m="fold">Fold the second turn onto the first</button></div>
      <p class="fig-state" aria-live="polite" data-r="state">Six firings, 120° apart, fill the two turns of one cycle.</p>`;
    const color = on => [first, copy].forEach(g => g.querySelectorAll("[data-cyl] circle").forEach(c => {
      pairMark(c, on ? PAIR_OF[c.parentNode.dataset.cyl] : null, 3.5);        // the outline styles of the six-crankshaft figure's pairs
    }));
    oneMove(host, side.querySelector('[data-m="fold"]'), side.querySelector('[data-r="state"]'), layer, {
      T: 2600, hold: 2500,
      start: () => { second.style.visibility = "hidden"; color(false); },
      frame: p => {
        // first down (0 to 0.4), then left by one turn, 360 degrees (0.4 to 1); the pairs are colored when it has landed
        const down = ease(Math.min(1, p / 0.4)), left = ease(Math.max(0, (p - 0.4) / 0.6));
        copy.setAttribute("transform", `translate(${(-(FX(360) - FX(0)) * left).toFixed(3)} ${(FDY * down).toFixed(3)})`);
        copy.dataset.dx = String(-(FX(360) - FX(0)) * left); copy.dataset.dy = String(FDY * down);
        color(p >= 1);
      },
      clear: () => { second.style.visibility = ""; color(false); copy.removeAttribute("transform"); },
      done: "The second turn slid under the first, and 1 and 6, 5 and 2, 3 and 4 landed together: each pair reaches TDC at the same crankshaft position, one turn (360°) apart. So when one of a pair is at TDC on its compression stroke, the other is at TDC on its exhaust stroke, and an in-line six needs its throws to point only three ways, two throws each way.",
    });
  }

  K.register("cylinder-layouts", layouts);
  K.register("six-crankshaft", sixCrankshaft);
  K.register("power-ring", powerRing);
  K.register("stroke-chart", strokeChart);
  K.register("fold-turns", foldTurns);
})();
