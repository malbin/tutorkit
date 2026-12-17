/* Figures for L02 (piston, rod and crank). Uses FigureKit (figure-kit.js).
   lever-arm: how the rod's push becomes torque; the lever arm is the perpendicular distance from the main-journal axis
     to the rod's line, d = s * a * sin(theta) / l (s = piston-pin height above the axis). Zero at TDC and BDC; its
     largest value equals the crank radius, where the rod is square to the crank.
   cylinder-volumes: bore, stroke, swept and clearance volume, and the compression ratio (labelled diagram, no inputs).
   exploded-view: the piston-to-crankshaft parts pulled apart along their assembly paths (isometric, labelled); "Follow the
     push" steps through the parts from the piston to the main journals, one sentence each.
   crank-end-on: the crankshaft seen from its end: center lines as points, crank radius r, the crankpin's circle, top to bottom 2r.
   swept-floor: swept volume as floor x height: a square floor made 1%, 5% or 10% wider (two strips and a corner square), then a circle in its square.
   equal-displacement: same displacement, longer stroke: the smaller piston area cancels the longer crank radius (cut-away
     view of two cylinders, labelled; one control lays one force x lever arm rectangle on the other). */
(function () {
  "use strict";
  const K = window.FigureKit;
  if (!K) return;
  const { el, h, part, attachLabels, partsKey, sliderCrank } = K;
  const PARTS = {
    piston: ["Piston", "Gas pressure pushes it down; it passes the push to the connecting rod through the piston pin."],
    pin: ["Piston pin (wrist pin)", "Joins the piston to the upper end of the connecting rod. It moves straight up and down."],
    rod: ["Connecting rod", "Carries the push from the piston pin to the crankpin, along its own length."],
    crankpin: ["Crankpin", "The offset journal the rod's lower end turns on. It travels round a circle whose radius is the crank radius."],
    crank: ["Crank (crank throw)", "The offset part of the crankshaft that carries the crankpin. Its length from the axis to the crankpin is the crank radius."],
    journal: ["Main journal (crankshaft axis)", "The crankshaft turns about this axis, in the main bearings."],
    travel: ["Line of piston travel", "Not a part: the straight line the piston pin moves up and down on. It passes through the crankshaft axis."],
    rodLine: ["Line of the rod's push", "The rod pushes along this line. How far it passes from the crankshaft axis decides the torque."],
    arm: ["Lever arm", "The perpendicular distance from the crankshaft axis to the line of the rod's push. Torque = rod force × lever arm."],
    wall: ["Cylinder wall", "The bore the piston slides in."],
  };
  const deg = x => x * Math.PI / 180;
  const ease = p => 0.5 - 0.5 * Math.cos(Math.PI * p);

  // A move that proves a point, on one press: the shared helper in figure-kit.js (one press plays it through, it holds,
  // fades out and the button comes back; no undo; reduced motion shows the end state, then clears).
  const oneMove = K.oneMove;

  function leverArm(host) {
    host.classList.add("fig", "fig-lever");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 300 440", role: "group", "aria-label": "Piston, connecting rod and crank, with the lever arm from the crankshaft axis to the rod's line" }, box);
    const O = { x: 150, y: 330 }, A = 55;
    const g = {};
    const wall = part(PARTS, "wall", svg);
    el("rect", { x: 98, y: 12, width: 12, height: 240, fill: "var(--metal)" }, wall);
    el("rect", { x: 190, y: 12, width: 12, height: 240, fill: "var(--metal)" }, wall);
    const tr = part(PARTS, "travel", svg);
    el("line", { x1: O.x, x2: O.x, y1: 8, y2: O.y + A + 30, stroke: "var(--muted)", "stroke-dasharray": "2 4" }, tr);
    el("circle", { cx: O.x, cy: O.y, r: A, fill: "none", stroke: "var(--line)", "stroke-dasharray": "3 4" }, svg);
    g.rodLineG = part(PARTS, "rodLine", svg);
    g.rodLine = el("line", { stroke: "var(--intake)", "stroke-width": 1.5, "stroke-dasharray": "6 4" }, g.rodLineG);
    g.crankG = part(PARTS, "crank", svg);
    g.crank = el("line", { x1: O.x, y1: O.y, stroke: "var(--metal)", "stroke-width": 16, "stroke-linecap": "round" }, g.crankG);
    g.rodG = part(PARTS, "rod", svg);
    g.rod = el("line", { stroke: "var(--metal-dark)", "stroke-width": 10, "stroke-linecap": "round" }, g.rodG);
    g.piston = part(PARTS, "piston", svg);
    g.pistonRect = el("rect", { x: 112, width: 76, height: 50, rx: 3, fill: "var(--metal)", stroke: "var(--metal-dark)" }, g.piston);
    g.pinG = part(PARTS, "pin", svg);
    g.pin = el("circle", { r: 6, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, g.pinG);
    g.cpG = part(PARTS, "crankpin", svg);
    g.cp = el("circle", { r: 7, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, g.cpG);
    const jg = part(PARTS, "journal", svg);
    el("circle", { cx: O.x, cy: O.y, r: 9, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, jg);
    g.armG = part(PARTS, "arm", svg);
    g.arm = el("line", { x1: O.x, y1: O.y, stroke: "var(--brass)", "stroke-width": 4, "stroke-linecap": "round" }, g.armG);
    g.square = el("path", { fill: "none", stroke: "var(--brass)", "stroke-width": 1.5 }, g.armG);
    // Labels on the drawing. They follow their parts as the crank turns; drawn last, and hidden from screen readers
    // (the parts themselves are announced). A label with a leader gets a dot on its part.
    const lab = (name, lines, leader, anchor) => {
      const lg = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg), o = { lg };
      if (leader) {
        o.line = el("line", { stroke: "var(--muted)", "stroke-width": 0.8, "stroke-dasharray": "2 3" }, lg);
        o.dot = el("circle", { r: 2.2, fill: "var(--ink)" }, lg);
      }
      o.text = el("text", { "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)", "text-anchor": anchor || "start" }, lg);
      o.spans = lines.map((s, i) => { const t = el("tspan", { dy: i ? 14 : 0 }, o.text); t.textContent = s; return t; });
      return o;
    };
    const put = (o, tx, ty, a, b) => {                  // text at (tx, ty: first baseline); leader from part point a to label point b
      o.text.setAttribute("y", ty); o.spans.forEach(t => t.setAttribute("x", tx));
      if (!o.line) return;
      o.dot.setAttribute("cx", a.x); o.dot.setAttribute("cy", a.y);
      o.line.setAttribute("x1", a.x); o.line.setAttribute("y1", a.y); o.line.setAttribute("x2", b.x); o.line.setAttribute("y2", b.y);
    };
    const L = {
      wall: lab("wall", ["Cylinder", "wall"], true, "end"), pin: lab("pin", ["Piston pin"], true), piston: lab("piston", ["Piston"], false, "middle"),
      rod: lab("rod", ["Connecting", "rod"], true), journal: lab("journal", ["Main", "journal"], true, "end"),
      crankpin: lab("crankpin", ["Crankpin"], true), crank: lab("crank", ["Crank throw"], true), arm: lab("arm", ["lever arm"], false),
    };
    put(L.wall, 90, 246, { x: 104, y: 242 }, { x: 93, y: 242 });
    put(L.journal, 86, 326, { x: O.x - 9, y: O.y }, { x: 90, y: O.y });
    attachLabels(svg, box, PARTS);
    partsKey(box, PARTS, ["piston", "pin", "rod", "crankpin", "crank", "journal", "travel", "rodLine", "arm"]);

    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <dl class="fig-readout">
        <div><dt>Crank angle after TDC</dt><dd data-r="th"></dd></div>
        <div><dt>Lever arm</dt><dd class="small" data-r="arm"></dd></div>
      </dl>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <div class="fig-controls">
        <button type="button" data-a="tdc">TDC</button>
        <button type="button" data-a="peak">Largest arm</button>
        <button type="button" data-a="ninety">90°</button>
        <button type="button" data-a="bdc">BDC</button>
      </div>
      <label class="fig-speed">Turn the crank <input type="range" min="0" max="180" value="30" data-a="th"></label>
      <div class="fig-controls" role="group" aria-label="Rod length">
        <span class="fig-hint" style="margin:0">Rod length:</span>
        <button type="button" data-r3="3">3 × crank radius</button>
        <button type="button" data-r3="3.5" class="primary">3.5 ×</button>
        <button type="button" data-r3="4">4 ×</button>
      </div>`;
    const chartBox = h("div", { class: "fig-chart" });                  // a plain chart: page scrolling works on it
    side.appendChild(chartBox);
    const chart = el("svg", { style: "width:100%;height:auto;display:block", viewBox: "0 0 360 175", role: "img", "aria-label": "Lever arm as a fraction of the crank radius, from TDC to BDC" }, chartBox);
    const X = t => 44 + 300 * t / 180, Y = v => 140 - 110 * v;
    el("line", { x1: X(0), x2: X(180), y1: Y(0), y2: Y(0), stroke: "var(--line)" }, chart);
    for (const v of [0.5, 1]) {
      el("line", { x1: X(0), x2: X(180), y1: Y(v), y2: Y(v), stroke: "var(--line)", "stroke-dasharray": "2 4" }, chart);
      el("text", { x: X(0) - 6, y: Y(v) + 4, "text-anchor": "end", "font-family": "var(--mono)", "font-size": 12, fill: "var(--muted)" }, chart).textContent = v;
    }
    for (const [t, lab] of [[0, "TDC"], [90, "90°"], [180, "BDC"]]) {
      el("text", { x: X(t), y: 162, "text-anchor": t === 0 ? "start" : t === 180 ? "end" : "middle", "font-family": "var(--mono)", "font-size": 12, fill: "var(--muted)" }, chart).textContent = lab;
    }
    el("text", { x: X(0), y: 14, "font-family": "var(--mono)", "font-size": 12, fill: "var(--muted)" }, chart).textContent = "lever arm (× crank radius)";
    const curve = el("polyline", { fill: "none", stroke: "var(--brass)", "stroke-width": 2.5 }, chart);
    const peakLine = el("line", { y1: Y(0), y2: Y(1.05), stroke: "var(--muted)", "stroke-dasharray": "3 3" }, chart);
    const peakText = el("text", { y: Y(0.12), "text-anchor": "start", "font-family": "var(--mono)", "font-size": 12, fill: "var(--ink)" }, chart);
    const dot = el("circle", { r: 5, fill: "var(--brass)", stroke: "var(--ink)" }, chart);

    const R_ = k => side.querySelector(`[data-r="${k}"]`), slider = side.querySelector('[data-a="th"]');
    let th = 30, R = 3.5, peak = 0;
    const armOf = t => { const k = sliderCrank(t, 1, R); return k.s * Math.sin(deg(t)) / k.l; };   // as a fraction of the crank radius
    function recurve() {
      const pts = [];
      let best = 0;
      for (let t = 0; t <= 180; t += 1) {
        const v = armOf(t);
        if (v > armOf(best)) best = t;
        pts.push(`${X(t).toFixed(1)},${Y(v).toFixed(1)}`);
      }
      // refine the peak to 0.1 degree
      for (let t = best - 1; t <= best + 1; t += 0.1) if (armOf(t) > armOf(best)) best = t;
      peak = Math.round(best);
      curve.setAttribute("points", pts.join(" "));
      peakLine.setAttribute("x1", X(best)); peakLine.setAttribute("x2", X(best));
      peakText.setAttribute("x", X(best) + 5); peakText.textContent = `largest at about ${peak}°`;
      side.querySelectorAll("[data-r3]").forEach(b => b.classList.toggle("primary", +b.dataset.r3 === R));
    }
    // Labels that follow the crank: the crankpin's, the crank throw's and the lever arm's. The crankpin's label takes a slot
    // on the right (two under the rod's label, one just below it); the crank throw's takes the other lower right slot or one
    // on the left, below or above the main journal's label; the lever arm's sits beside the foot of the arm, level with it
    // or a line lower. The crankpin's dot is at its center or just inside its edge; the crank throw's sits on the crank's
    // edge, a little way along it. A layout is used only if every leader keeps clear of the lever arm and its right-angle
    // mark, the line of the rod's push, the other leaders and the label boxes, and every label box keeps a gap from the
    // others. The layout in use is kept while it still clears, so labels do not jump back and forth as the crank turns;
    // when it stops clearing, the next one is the clear layout that lasts longest in the direction the crank is turning.
    // Distances are in drawing units; a leader is checked only outside the crankpin's circle, where it leaves its part.
    const SLOT = { r1: { x: 210, y: 404 }, r2: { x: 210, y: 426 }, ru: { x: 210, y: 294 }, ll: { x: 98, y: 426 }, lu: { x: 98, y: 296 } };
    const PAIRS = [["r1", "r2"], ["ru", "lu"], ["r1", "ll"], ["r2", "ll"], ["ru", "r1"], ["r2", "r1"], ["r1", "lu"], ["r2", "lu"], ["ru", "r2"], ["ru", "ll"]];
    const ARM_AT = [{ x: 16, y: 4 }, { x: 16, y: 22 }];  // the lever arm's label from the foot of the arm: level, or a line lower
    const CLEAR = 3, BOXGAP = 4, CHAR = 7.8;             // CHAR: width of one 13-unit monospace character
    const textBox = (x, y, n, end) => end ? [x - n * CHAR, y - 12, x, y + 4] : [x, y - 12, x + n * CHAR, y + 4];   // a text line's box from its baseline
    const segDist = (p, a, b) => {
      const dx = b.x - a.x, dy = b.y - a.y, q = dx * dx + dy * dy;
      const t = q ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / q)) : 0;
      return Math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy);
    };
    const turn = (a, b, c) => Math.sign((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x));
    const crosses = (a, b, c, d) => turn(a, b, c) * turn(a, b, d) < 0 && turn(c, d, a) * turn(c, d, b) < 0;
    const gap = (a, b, c, d) => crosses(a, b, c, d) ? 0 : Math.min(segDist(a, c, d), segDist(b, c, d), segDist(c, a, b), segDist(d, a, b));
    const corners = ([x0, y0, x1, y1]) => [{ x: x0, y: y0 }, { x: x1, y: y0 }, { x: x1, y: y1 }, { x: x0, y: y1 }];
    const boxGap = (a, b, bx) => {                       // from the segment a-b to a box
      if (a.x >= bx[0] && a.x <= bx[2] && a.y >= bx[1] && a.y <= bx[3]) return 0;
      const c = corners(bx);
      return Math.min(...c.map((p, i) => gap(a, b, p, c[(i + 1) % 4])));
    };
    const boxBox = (a, b) => {                           // between two boxes
      const dx = Math.max(a[0] - b[2], b[0] - a[2], 0), dy = Math.max(a[1] - b[3], b[1] - a[3], 0);
      return dx && dy ? Math.hypot(dx, dy) : Math.max(dx, dy);
    };
    const pinBox = s => textBox(SLOT[s].x + 4, SLOT[s].y + 4, 8);                     // "Crankpin"
    const crankBox = s => textBox(SLOT[s].x < O.x ? 8 : SLOT[s].x + 4, SLOT[s].y + 4, 11);   // "Crank throw"
    function scene(t) {                                  // the drawing at crank angle t: the lines and boxes the labels must clear
      const k = sliderCrank(t, A, R), P = { x: O.x, y: O.y - k.s }, C = { x: O.x + k.cx, y: O.y - k.cy };
      const dx = C.x - P.x, dy = C.y - P.y, l = k.l;
      const tf = -((P.x - O.x) * dx + (P.y - O.y) * dy) / (l * l), t1 = Math.max(1.1, tf + 0.15);
      const F = { x: P.x + tf * dx, y: P.y + tf * dy }, len = Math.hypot(F.x - O.x, F.y - O.y);
      const segs = [[{ x: P.x - 0.15 * dx, y: P.y - 0.15 * dy }, { x: P.x + t1 * dx, y: P.y + t1 * dy }, 0.75],   // the rod's line
        [{ x: O.x - 9, y: O.y }, { x: 90, y: O.y }, 0.4],                     // the main journal's leader
        [{ x: P.x + 5, y: 260 }, { x: 210, y: 260 }, 0.4],                    // the rod's leader (from the rod's edge)
        [{ x: P.x - 6, y: P.y }, { x: 90, y: P.y }, 0.4]];                    // the piston pin's leader
      const boxes = [textBox(86, 326, 7, true).map((v, i) => i === 3 ? v + 14 : v), textBox(214, 264, 10).map((v, i) => i === 3 ? v + 14 : v),
        textBox(8, P.y + 4, 10), textBox(90, 246, 8, true).map((v, i) => i === 3 ? v + 14 : v)];   // the main journal's, rod's, piston pin's and wall's labels
      if (len > 6) {
        segs.push([O, F, 2]);
        const ux = (O.x - F.x) / len, uy = (O.y - F.y) / len, rx = dx / l, ry = dy / l, q = 7;     // the right-angle mark
        const a = { x: F.x + ux * q, y: F.y + uy * q }, b = { x: a.x + rx * q, y: a.y + ry * q }, c = { x: F.x + rx * q, y: F.y + ry * q };
        segs.push([a, b, 0.75], [b, c, 0.75]);
      }
      return { P, C, F, len, segs, boxes, armShown: len > 20 };
    }
    function where(sc, lay) {                            // the dots, slots and boxes of a layout in a scene
      const { C } = sc, ux = (C.x - O.x) / A, uy = (C.y - O.y) / A;
      const pinDot = lay.dot < 0 ? C : { x: C.x + 5 * Math.cos(deg(45 * lay.dot)), y: C.y + 5 * Math.sin(deg(45 * lay.dot)) };
      const crankDot = { x: O.x + lay.f * (C.x - O.x) - 6.5 * lay.sn * uy, y: O.y + lay.f * (C.y - O.y) + 6.5 * lay.sn * ux };
      const armAt = { x: sc.F.x + ARM_AT[lay.arm].x, y: sc.F.y + ARM_AT[lay.arm].y };
      return { pinDot, crankDot, pinSlot: SLOT[lay.pin], crankSlot: SLOT[lay.crank], armAt, armBox: sc.armShown ? textBox(armAt.x, armAt.y, 9) : null };
    }
    function room(sc, lay) {                             // the least room in a layout (CLEAR or more: it clears)
      if (lay.arm && !sc.armShown) return -99;
      const w = where(sc, lay), { C, segs } = sc, boxes = sc.boxes.concat(w.armBox ? [w.armBox] : []);
      const clearOf = (a, b) => Math.min(...segs.map(([p, q, s]) => gap(a, b, p, q) - s), ...boxes.map(x => boxGap(a, b, x)), segDist(O, a, b) - 9);
      const a = w.pinDot, b = w.pinSlot;                 // where the crankpin's leader leaves the crankpin's circle (radius 7)
      const L = Math.hypot(b.x - a.x, b.y - a.y), ux = (b.x - a.x) / L, uy = (b.y - a.y) / L, fx = a.x - C.x, fy = a.y - C.y;
      const k = fx * ux + fy * uy, c = fx * fx + fy * fy - 49, s = c < 0 ? -k + Math.sqrt(k * k - c) : 0;
      const e = { x: a.x + ux * s, y: a.y + uy * s };
      const pb = pinBox(lay.pin), cb = crankBox(lay.crank);
      return Math.min(
        crosses(e, b, O, C) ? -9 : clearOf(e, b),        // never across the crank's own center line
        clearOf(w.crankDot, w.crankSlot),
        gap(a, b, w.crankDot, w.crankSlot), boxGap(e, b, cb), boxGap(w.crankDot, w.crankSlot, pb),
        w.armBox ? Math.min(...segs.map(([p, q, s2]) => boxGap(p, q, w.armBox) - s2)) : 99,
        ...[pb, cb].concat(w.armBox ? [w.armBox] : []).flatMap((x, i, all) =>
          sc.boxes.map(y => boxBox(x, y)).concat(all.slice(i + 1).map(y => boxBox(x, y)))).map(d => d - BOXGAP + CLEAR));
    }
    function firstClear(sc, arm, [pin, crank]) {         // the first clear layout for these slots, the preferred dots first
      const { C } = sc, ux = (C.x - O.x) / A, uy = (C.y - O.y) / A, cs = SLOT[crank];
      const s0 = (cs.x - O.x) * -uy + (cs.y - O.y) * ux > 0 ? 1 : -1;     // the crank's edge facing the label first
      for (const dot of [-1, 0, 1, 2, 3, 4, 5, 6, 7]) for (const f of [0.45, 0.3, 0.6, 0.75]) for (const sn of [s0, -s0]) {
        const lay = { arm, pin, crank, dot, f, sn };
        if (room(sc, lay) >= CLEAR) return lay;
      }
      return null;
    }
    let lay = null, layTh = null;
    function placeLabels(t) {
      const sc = scene(t), dir = layTh === null || t === layTh ? 0 : Math.sign(t - layTh);
      layTh = t;
      if (!lay || room(sc, lay) < CLEAR) {
        let best = null;
        for (const arm of [0, 1]) for (const pr of PAIRS) {
          const c = firstClear(sc, arm, pr);
          if (!c) continue;
          let run = 0;                                   // how far it stays clear in the direction of turning
          for (let u = t + dir; dir && u >= 0 && u <= 180 && run < 90 && room(scene(u), c) >= CLEAR; u += dir) run++;
          if (!best || run > best.run) best = { run, c };
          if (!dir) break;
        }
        if (best) lay = best.c;
        else if (!lay) lay = { arm: 0, pin: "r1", crank: "r2", dot: -1, f: 0.45, sn: 1 };   // nothing clears: keep the last layout
      }
      return Object.assign(where(sc, lay), { lay });
    }
    function update() {
      const k = sliderCrank(th, A, R);
      const P = { x: O.x, y: O.y - k.s }, C = { x: O.x + k.cx, y: O.y - k.cy };
      g.pistonRect.setAttribute("y", P.y - 30);
      g.pin.setAttribute("cx", P.x); g.pin.setAttribute("cy", P.y);
      g.rod.setAttribute("x1", P.x); g.rod.setAttribute("y1", P.y); g.rod.setAttribute("x2", C.x); g.rod.setAttribute("y2", C.y);
      g.crank.setAttribute("x2", C.x); g.crank.setAttribute("y2", C.y);
      g.cp.setAttribute("cx", C.x); g.cp.setAttribute("cy", C.y);
      const dx = C.x - P.x, dy = C.y - P.y;
      g.rodLine.setAttribute("x1", P.x - 0.15 * dx); g.rodLine.setAttribute("y1", P.y - 0.15 * dy);
      const t = -((P.x - O.x) * dx + (P.y - O.y) * dy) / (dx * dx + dy * dy);     // foot of the perpendicular from O
      const t1 = Math.max(1.1, t + 0.15);                // the rod's line runs a little past the crankpin and the foot
      g.rodLine.setAttribute("x2", P.x + t1 * dx); g.rodLine.setAttribute("y2", P.y + t1 * dy);
      const F = { x: P.x + t * dx, y: P.y + t * dy };
      g.arm.setAttribute("x2", F.x); g.arm.setAttribute("y2", F.y);
      const len = Math.hypot(F.x - O.x, F.y - O.y);
      if (len > 6) {                                    // the right-angle mark; the text only once the arm is long enough to clear the labels
        const ux = (O.x - F.x) / len, uy = (O.y - F.y) / len, rx = dx / k.l, ry = dy / k.l, q = 7;
        g.square.setAttribute("d", `M${F.x + ux * q} ${F.y + uy * q} L${F.x + ux * q + rx * q} ${F.y + uy * q + ry * q} L${F.x + rx * q} ${F.y + ry * q}`);
        L.arm.lg.style.display = len > 20 ? "" : "none";
      } else { g.square.setAttribute("d", ""); L.arm.lg.style.display = "none"; }
      put(L.piston, P.x, P.y - 13);
      put(L.pin, 8, P.y + 4, { x: P.x - 6, y: P.y }, { x: 90, y: P.y });
      const yr = 260, fr = (yr - P.y) / dy;              // the rod's leader leaves it just below the cylinder
      put(L.rod, 214, yr + 4, { x: P.x + fr * dx, y: yr }, { x: 210, y: yr });
      // Crankpin, crank throw and lever arm labels, as in rod-load (l03-figures.js): a few allowed dots and slots each,
      // and a layout kept while it clears (placeLabels, above). The lever arm's label is past the rod's line, away from the axis.
      const w = placeLabels(th);
      put(L.arm, w.armAt.x, w.armAt.y);
      put(L.crankpin, w.pinSlot.x + 4, w.pinSlot.y + 4, w.pinDot, w.pinSlot);
      put(L.crank, w.crankSlot.x < O.x ? 8 : w.crankSlot.x + 4, w.crankSlot.y + 4, w.crankDot, w.crankSlot);
      const v = armOf(th);
      R_("th").textContent = `${Math.round(th)}°`;
      R_("arm").textContent = `${v.toFixed(2)} × crank radius`;
      R_("state").textContent = th < 1 || th > 179
        ? "The rod points straight through the crankshaft axis: no lever arm, so no torque, however hard the gas pushes."
        : Math.abs(th - peak) <= 1
          ? `The rod is square to the crank here (about ${peak}°), so the lever arm is at its largest: equal to the crank radius.`
          : "Torque = rod force × lever arm, the perpendicular distance from the crankshaft axis to the rod's line.";
      dot.setAttribute("cx", X(th)); dot.setAttribute("cy", Y(v));
      slider.value = Math.round(th);
    }
    slider.addEventListener("input", () => { th = +slider.value; update(); });
    side.querySelector('[data-a="tdc"]').addEventListener("click", () => { th = 0; update(); });
    side.querySelector('[data-a="peak"]').addEventListener("click", () => { th = peak; update(); });
    side.querySelector('[data-a="ninety"]').addEventListener("click", () => { th = 90; update(); });
    side.querySelector('[data-a="bdc"]').addEventListener("click", () => { th = 180; update(); });
    side.querySelectorAll("[data-r3]").forEach(b => b.addEventListener("click", () => { R = +b.dataset.r3; recurve(); update(); }));
    recurve(); update();
  }

  const VPARTS = {
    head: ["Cylinder head", "Closes the top of the cylinder."],
    wall: ["Cylinder wall", "The bore the piston slides in."],
    tdcPiston: ["Piston at TDC (outline)", "Where the piston's top is at top dead center."],
    bdcPiston: ["Piston at BDC", "Where the piston's top is at bottom dead center."],
    vc: ["Clearance volume", "The space left above the piston at TDC, including any space in the head and the piston bowl. Drawn much larger than real."],
    vs: ["Swept volume", "The volume the piston sweeps between TDC and BDC: (π/4) × bore² × stroke."],
    bore: ["Bore, B", "The cylinder's diameter."],
    stroke: ["Stroke, S", "The distance the piston moves from TDC to BDC: twice the crank radius."],
  };
  function cylinderVolumes(host) {
    host.classList.add("fig", "fig-volumes");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 360 330", role: "group", "aria-label": "Cylinder with bore, stroke, clearance volume and swept volume" }, box);
    const L = 92, Rt = 232, HEADY = 34, TDC = 74, BDC = 234;   // head to BDC is exactly 5 × head to TDC: compression ratio 5:1
    const vc = part(VPARTS, "vc", svg);
    el("rect", { x: L, y: HEADY, width: Rt - L, height: TDC - HEADY, fill: "var(--gas-hot)" }, vc);
    const vs = part(VPARTS, "vs", svg);
    el("rect", { x: L, y: TDC, width: Rt - L, height: BDC - TDC, fill: "var(--gas-air)" }, vs);
    const head = part(VPARTS, "head", svg);
    el("rect", { x: 70, y: 10, width: 184, height: HEADY - 10, fill: "var(--metal)", stroke: "var(--metal-dark)" }, head);
    const wall = part(VPARTS, "wall", svg);
    el("rect", { x: 80, y: HEADY, width: 12, height: 260, fill: "var(--metal)" }, wall);
    el("rect", { x: Rt, y: HEADY, width: 12, height: 260, fill: "var(--metal)" }, wall);
    const tp = part(VPARTS, "tdcPiston", svg);
    el("rect", { x: L + 2, y: TDC, width: Rt - L - 4, height: 46, rx: 3, fill: "none", stroke: "var(--muted)", "stroke-dasharray": "5 4" }, tp);
    const bp = part(VPARTS, "bdcPiston", svg);
    el("rect", { x: L + 2, y: BDC, width: Rt - L - 4, height: 46, rx: 3, fill: "var(--metal)", stroke: "var(--metal-dark)" }, bp);
    const T = (x, y, s, a) => { const t = el("text", { x, y, "text-anchor": a || "middle", "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)", "pointer-events": "none" }, svg); t.textContent = s; return t; };
    // Each label is its own group with its part's key, hidden from screen readers (the part itself is announced).
    const label = (name, x, y, s, a) => { const g = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg); el("text", { x, y, "text-anchor": a || "middle", "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)" }, g).textContent = s; };
    label("vc", (L + Rt) / 2, (HEADY + TDC) / 2 + 5, "clearance V_c");
    label("vs", (L + Rt) / 2, (TDC + BDC) / 2 - 10, "swept volume V_s");
    svg.querySelectorAll("text").forEach(t => {            // V_c and V_s with the letter set below the line
      const m = /^(.*)_(\w)$/.exec(t.textContent);
      if (!m) return;
      t.textContent = m[1];
      el("tspan", { dy: 4, "font-size": 10 }, t).textContent = m[2];
    });
    const bo = part(VPARTS, "bore", svg);
    const by = (TDC + BDC) / 2 + 22;
    el("line", { x1: L + 4, x2: Rt - 4, y1: by, y2: by, stroke: "var(--ink)", "stroke-width": 1.5 }, bo);
    el("path", { d: `M${L + 4} ${by} l9 -5 v10 z M${Rt - 4} ${by} l-9 -5 v10 z`, fill: "var(--ink)" }, bo);
    label("bore", (L + Rt) / 2, by + 18, "bore B");
    const st = part(VPARTS, "stroke", svg);
    const sx = Rt + 34;
    el("line", { x1: Rt + 14, x2: sx + 8, y1: TDC, y2: TDC, stroke: "var(--muted)", "stroke-dasharray": "2 3" }, st);
    el("line", { x1: Rt + 14, x2: sx + 8, y1: BDC, y2: BDC, stroke: "var(--muted)", "stroke-dasharray": "2 3" }, st);
    el("line", { x1: sx, x2: sx, y1: TDC + 4, y2: BDC - 4, stroke: "var(--ink)", "stroke-width": 1.5 }, st);
    el("path", { d: `M${sx} ${TDC + 2} l-5 9 h10 z M${sx} ${BDC - 2} l-5 -9 h10 z`, fill: "var(--ink)" }, st);
    label("stroke", sx + 10, (TDC + BDC) / 2 + 4, "stroke S", "start");
    T(L - 16, TDC + 4, "TDC", "end"); T(L - 16, BDC + 4, "BDC", "end");
    attachLabels(svg, box, VPARTS);
    partsKey(box, VPARTS, ["bore", "stroke", "vc", "vs", "tdcPiston", "bdcPiston"]);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <p class="fig-state" aria-live="polite" data-r="state">The space in the cylinder is largest with the piston at BDC (V<sub>s</sub> + V<sub>c</sub>) and smallest at TDC (V<sub>c</sub> alone).</p>
      <dl class="fig-readout">
        <div><dt>Swept volume</dt><dd class="small">V<sub>s</sub> = (π/4) × B² × S</dd></div>
        <div><dt>Engine displacement</dt><dd class="small">V<sub>s</sub> × number of cylinders</dd></div>
        <div><dt>Compression ratio</dt><dd class="small">(V<sub>s</sub> + V<sub>c</sub>) ÷ V<sub>c</sub></dd></div>
      </dl>
      <div class="fig-controls"><button type="button" data-a="count">Count the compression ratio</button></div>
      <p class="fig-hint">Hover or tap a region or dimension, or use the list under the drawing.</p>`;
    // Count the compression ratio: the clearance volume (copy 1) is copied down the cylinder, one copy after another,
    // until the space from the head to the piston's BDC position is full. Each copy is numbered as it lands, just outside the
    // left wall (clear of the labels inside the cylinder and of TDC and BDC).
    const VC = TDC - HEADY, N = Math.round((BDC - HEADY) / VC), FIRST = 400, EACH = 700, SLIDE = 550;
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, svg);
    layer.style.display = "none";
    const copies = Array.from({ length: N }, (_, k) => {
      const g = el("g", {}, layer);
      el("rect", { x: L, y: 0, width: Rt - L, height: VC, fill: "var(--brass)", "fill-opacity": 0.35, stroke: "var(--brass)", "stroke-width": 2, "stroke-dasharray": "5 3" }, g);
      const n = el("text", { x: 72, y: VC / 2 + 5, "text-anchor": "end", "font-family": "var(--mono)", "font-size": 15, "font-weight": 600, fill: "var(--ink)" }, g);
      n.textContent = k + 1;
      return { g, n };
    });
    oneMove(host, side.querySelector('[data-a="count"]'), side.querySelector('[data-r="state"]'), layer, {
      T: FIRST + (N - 1) * EACH,
      frame: p => {
        const t = p * (FIRST + (N - 1) * EACH);
        copies.forEach(({ g, n }, k) => {
          const s = k ? Math.min(1, (t - FIRST - (k - 1) * EACH) / SLIDE) : 1;   // copy k slides down off copy k - 1
          g.style.display = s > 0 ? "" : "none";
          n.style.display = s >= 1 ? "" : "none";
          g.setAttribute("transform", `translate(0 ${(HEADY + VC * (k ? k - 1 + ease(Math.max(0, s)) : 0)).toFixed(2)})`);
        });
      },
      done: "The clearance volume fits five times into the whole space, so this drawing's compression ratio is 5:1. A real diesel's is usually between 12 and 24.",
    });
  }

  /* exploded-view: the piston-to-crankshaft parts pulled apart along their assembly paths, drawn in isometric
     projection (world X = crankshaft axis, Z = up). Shapes are simplified and not to any engine's scale. */
  const XPARTS = {
    piston: ["Piston", "Takes the gas push on its top. The piston rings fit in the grooves near the top."],
    pin: ["Piston pin (wrist pin)", "Slides through the piston and the upper end of the connecting rod, joining them."],
    rodUpper: ["Upper end of the connecting rod", "Fits on the piston pin. It only rocks a little, so its bearing hole is small."],
    rod: ["Connecting rod", "Carries the push from the piston pin down to the crankpin."],
    bigEnd: ["Big end (top half)", "The lower end of the rod. Its bearing hole is split so the rod can be clamped round the crankpin."],
    rodShellU: ["Rod bearing shell (upper half)", "A precision insert that sits in the big end. Oil reaches it through a drilled passage in the crankshaft."],
    crankpin: ["Crankpin (rod journal)", "The offset journal the big end turns on. Its center is one crank radius from the crankshaft's center line."],
    throw: ["Crank throw", "The offset part of the crankshaft: the crankpin and the two side pieces that hold it out from the main journals."],
    mainJ: ["Main journal", "The parts of the crankshaft on its center line. They turn in the main bearings."],
    rodShellL: ["Rod bearing shell (lower half)", "The other half of the rod bearing. It sits in the rod cap."],
    rodCap: ["Rod cap", "The lower, removable part of the big end. It bolts on, clamping the bearing shells round the crankpin."],
    mainShell: ["Main bearing shell (lower half)", "A precision insert. The upper half sits in the engine block above the main journal (not drawn); this lower half sits in the main bearing cap."],
    mainCap: ["Main bearing cap", "Fits under the main journal and holds the crankshaft in place. The lower half of the main bearing sits in it."],
    centerLine: ["Crankshaft center line", "Not a part: the line the crankshaft turns about, through the middle of the main journals."],
    radius: ["Crank radius", "From the crankshaft center line to the crankpin center. The stroke is twice this."],
  };
  const XSHORT = { pin: "Piston pin", rodUpper: "Upper end of the rod", bigEnd: "Big end, top half", rodShellU: "Rod bearing shell, upper",
    crankpin: "Crankpin", rodShellL: "Rod bearing shell, lower", mainShell: "Main bearing shell, lower" };
  function explodedView(host) {
    host.classList.add("fig", "fig-exploded");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 680 700", role: "group", "aria-label": "Exploded view of the piston, connecting rod and crankshaft, pulled apart along the paths they fit together on" }, box);
    const IX = [0.866, 0.5], IY = [-0.866, 0.5];
    const P = (o, x, y, z) => [o[0] + x * IX[0] + y * IY[0], o[1] + x * IX[1] + y * IY[1] - z];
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
      const back = face.map(([y, z]) => P(o, s, y, z)), fr = face.map(([y, z]) => P(o, s + t, y, z));
      if (convex) poly(g, hull(back.concat(fr)), `var(--x-${tone}-side)`);
      else face.forEach((_, i) => { const j = (i + 1) % face.length; poly(g, [back[i], back[j], fr[j], fr[i]], `var(--x-${tone}-side)`, { stroke: `var(--x-${tone}-side)`, "stroke-width": 0.5 }); });
      poly(g, fr, `var(--x-${tone})`);
    }
    const M = [145, 470], c = 70;                     // left end of the crankshaft center line (room on the left for two labels), and the crank radius (drawing units)
    const cyl = (g, s0, s1, r, cz, tone) => slab(g, circ(r, cz).slice(0, -1), M, s0, s1 - s0, tone, true);
    const throwFace = hull(circ(38, 0).concat(circ(30, c)));
    const sR = 85, tR = 16, bz = c + 82, sz = bz + 150, LS = c - 150, LC = c - 178;
    const anchors = {};
    const G = name => part(XPARTS, name, svg);

    let g = G("mainCap");                             // main bearing cap and its shell, pulled down from the far main journal
    slab(g, [[-44, -60]].concat(circ(30, -60, 180, 360, 10), [[44, -60], [44, -94], [-44, -94]]), M, 3, 34, "iron");
    anchors.mainCap = P(M, 37, 30, -80);                // on the cap's front face, left of the shell
    g = G("mainShell"); slab(g, ring(26, 22, 180, 360, -34), M, 6, 28, "brg"); anchors.mainShell = P(M, 18, 0, -60);   // lowest edge of the shell, clear of the crank web
    g = G("mainJ"); cyl(g, 0, 40, 22, 0, "steel");
    g = G("throw"); slab(g, throwFace, M, 40, 18, "steel", true);
    g = G("crankpin"); cyl(g, 58, 128, 20, c, "steel"); anchors.crankpin = P(M, 90, 0, c + 12);   // on the exposed pin, between the webs
    g = G("rodShellU"); slab(g, ring(24, 21, 0, 180, c + 38), M, sR + 1, tR - 2, "brg"); anchors.rodShellU = P(M, sR + tR, -22, c + 50);
    const rodFace = circ(34, bz, 0, 70, 5).concat([[9, sz - 14]], circ(18, sz, -60, 240, 14), [[-9, sz - 14]], circ(34, bz, 110, 180, 5), circ(22, bz, 0, 180, 12).reverse());
    g = G("rod"); slab(g, rodFace, M, sR, tR, "rod"); anchors.rod = P(M, sR + tR, 9, (bz + sz) / 2);
    g = G("rodUpper");
    const eye = P(M, sR + tR, 0, sz);
    el("circle", { cx: eye[0], cy: eye[1], r: 20, fill: "transparent" }, g);
    el("ellipse", { cx: eye[0], cy: eye[1], rx: 6.3, ry: 11, transform: `rotate(30 ${eye[0]} ${eye[1]})`, fill: "var(--x-hole)", stroke: "var(--x-edge)", "stroke-width": 0.6 }, g);
    anchors.rodUpper = P(M, sR + tR, -14, sz);
    g = G("bigEnd");                                  // the big end's face, drawn again over the rod so it can be marked by itself
    const beFace = ring(34, 22, 0, 180, bz).map(([y, z]) => P(M, sR + tR, y, z)), beN = beFace.length / 2;   // outer arc, then inner arc back
    el("polygon", { points: pts(beFace), fill: "var(--x-rod)" }, g);
    // its edges are the rod face's own: the outer arc where it is not joined to the shank (0 to 70 and 110 to 180 degrees), the split ends, the bore
    const beArc = (a0, a1) => circ(34, bz, a0, a1, 5).map(([y, z]) => P(M, sR + tR, y, z));
    el("path", { d: [beArc(0, 70), beArc(110, 180), [beFace[beN - 1], beFace[beN]], beFace.slice(beN), [beFace[2 * beN - 1], beFace[0]]]
      .map(a => "M" + pts(a).replace(/ /g, " L")).join(" "), fill: "none", stroke: "var(--x-edge)", "stroke-width": 0.6, "stroke-linejoin": "round" }, g);
    anchors.bigEnd = P(M, sR + tR, -30, bz + 16);
    g = G("throw"); slab(g, throwFace, M, 128, 18, "steel", true); anchors.throw = P(M, 146, -30, 40);
    g.setAttribute("aria-hidden", "true"); g.removeAttribute("role");   // the second side piece: announced once, with the first
    g = G("mainJ"); cyl(g, 146, 186, 22, 0, "steel"); anchors.mainJ = P(M, 186, -15, 10);
    g.setAttribute("aria-hidden", "true"); g.removeAttribute("role");   // the second main journal: announced once, with the first
    g = G("radius");
    const ra = P(M, 146, 0, 0), rb = P(M, 146, 0, c);
    el("line", { x1: ra[0], y1: ra[1], x2: rb[0], y2: rb[1], stroke: "var(--brass)", "stroke-width": 3, "stroke-linecap": "round" }, g);
    el("circle", { cx: ra[0], cy: ra[1], r: 3, fill: "var(--brass)" }, g);
    el("circle", { cx: rb[0], cy: rb[1], r: 3, fill: "var(--brass)" }, g);
    anchors.radius = P(M, 146, 0, c * 0.55);
    g = G("rodShellL"); slab(g, ring(24, 21, 180, 360, LS), M, sR + 1, tR - 2, "brg"); anchors.rodShellL = P(M, sR + 7, -3, LS - 21);   // on the visible inner face of the shell
    g = G("rodCap"); slab(g, ring(34, 22, 180, 360, LC), M, sR, tR, "rod"); anchors.rodCap = P(M, sR + tR, 20, LC - 20);   // on the cap's face (r 28, between 22 and 34)
    // The piston (axis vertical) and its pin, pulled out along the pin's own axis.
    const pc = P(M, 93, 0, sz + 72), PR = 52, PH = 92;
    const at = (z, a0 = 0, a1 = 360, step = 15) => { const o = []; for (let a = a0; a <= a1; a += step) o.push(P(pc, PR * Math.cos(deg(a)), PR * Math.sin(deg(a)), z)); return o; };
    g = G("piston");
    poly(g, hull(at(0).concat(at(PH))), "var(--x-al-side)");
    for (const z of [PH - 12, PH - 22, PH - 32]) el("polyline", { points: pts(at(z, -30, 150, 6)), fill: "none", stroke: "var(--x-edge)", "stroke-width": 1.4 }, g);
    poly(g, at(PH), "var(--x-al)");
    const hole = P(pc, PR - 2, 0, 32);
    el("ellipse", { cx: hole[0], cy: hole[1], rx: 6.3, ry: 11, transform: `rotate(30 ${hole[0]} ${hole[1]})`, fill: "var(--x-hole)", stroke: "var(--x-edge)", "stroke-width": 0.6 }, g);
    anchors.piston = P(pc, PR, 0, PH - 20);
    const po = P(pc, PR + 40, 0, 32);
    g = G("pin"); slab(g, circ(11, 0).slice(0, -1), po, 0, 96, "steel", true); anchors.pin = P(po, 60, 0, 11);
    // Assembly paths and the center line.
    const dash = (a, b) => el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: "var(--muted)", "stroke-width": 1, "stroke-dasharray": "3 4", "pointer-events": "none" }, svg);
    dash(P(pc, PR, 0, 32), po);
    dash(P(M, 93, 0, sz + 18), P(M, 93, 0, sz + 70));
    dash(P(M, 93, 0, c - 20), P(M, 93, 0, LS - 2));
    dash(P(M, 20, 0, -22), P(M, 20, 0, -36));
    g = G("centerLine");
    const c0 = P(M, -30, 0, 0), c1 = P(M, 230, 0, 0);
    el("line", { x1: c0[0], y1: c0[1], x2: c1[0], y2: c1[1], stroke: "var(--muted)", "stroke-width": 1.2, "stroke-dasharray": "10 4 2 4" }, g);
    anchors.centerLine = P(M, 222, 0, 0);
    // Labels in a column on the right, each with a leader to its part; the main bearing shell and cap, under the
    // crankshaft's left end, are labelled on the left so their leaders do not cross the crankshaft.
    const LEFT = { mainShell: ["Main bearing", "shell, lower"], mainCap: ["Main bearing", "cap"] };
    const order = Object.keys(XPARTS).filter(n => !LEFT[n]).sort((a, b) => anchors[a][1] - anchors[b][1]);
    let last = -99;
    const label = (name, ax, ay, lx, y, tx, lines) => {
      // drawn last, so no part covers a label's dot or leader; hidden from screen readers (the part itself is announced)
      const lg = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg);
      el("circle", { cx: ax, cy: ay, r: 2.2, fill: "var(--ink)" }, lg);
      el("line", { x1: ax, y1: ay, x2: lx, y2: y, stroke: "var(--muted)", "stroke-width": 0.7, "stroke-dasharray": "2 3" }, lg);
      const t = el("text", { x: tx, y: y + 4, "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)", "text-anchor": tx < lx ? "end" : "start" }, lg);
      lines.forEach((s, i) => { const sp = el("tspan", { x: tx, dy: i ? 14 : 0 }, t); sp.textContent = s; });
    };
    for (const name of order) {
      const [ax, ay] = anchors[name];
      const y = Math.max(ay, last + 25, name === "rodUpper" ? anchors.pin[1] + 42 : 0);
      last = y;
      label(name, ax, ay, 452, y, 458, [XSHORT[name] || XPARTS[name][0]]);
    }
    for (const name in LEFT) label(name, anchors[name][0], anchors[name][1], 108, anchors[name][1], 104, LEFT[name]);
    // The crank throw is the crankpin and its two side pieces: highlight the crankpin with it (after the kit's own handlers).
    const pinHot = () => { if (svg.querySelector('[data-part="throw"].fig-hot')) svg.querySelectorAll('[data-part="crankpin"][role="img"]').forEach(n => n.classList.add("fig-hot")); };
    svg.setAttribute("viewBox", `0 0 680 ${Math.ceil(Math.max(last, 690) + 24)}`);
    attachLabels(svg, box, XPARTS);
    for (const ev of ["pointermove", "pointerleave", "click"]) svg.addEventListener(ev, pinHot);
    // Follow the push: the parts one at a time from the piston to the main journals, each marked the way a hovered part
    // is, with one sentence. Only a press starts it. Hovering or tapping a part during the steps marks that part alone;
    // when nothing is hovered or tapped, the step's mark comes back. Names practice ends it and hides it (np-start).
    const STEPS = [
      [["piston"], "Piston", "Gas pressure pushes down on its top."],
      [["pin"], "Piston pin", "It passes through the piston and the upper end of the rod, so the push goes into the rod."],
      [["rod", "rodUpper", "bigEnd"], "Connecting rod", "It carries the push down along its length."],
      [["bigEnd", "rodShellU", "rodCap"], "Big end, rod bearing and rod cap", "The top half of the big end pushes on the crankpin through the upper bearing shell; the cap holds the big end together round the pin."],
      [["crankpin", "radius", "centerLine"], "Crankpin", "It takes the push, one crank radius away from the crankshaft's center line."],
      [["throw"], "Crank throw", "Its two side pieces hold the crankpin out from the main journals and carry the push to them."],
      [["mainJ", "mainShell", "mainCap", "centerLine"], "Main journals", "They sit on the line the crankshaft turns about and press on the main bearings, held by the main bearing caps and the block (not drawn)."],
    ];
    const push = h("div", { class: "fig-push" });
    const line = h("div", { class: "fig-push-line" });
    const said = (p, k) => { p.innerHTML = '<span class="fig-push-n"></span><strong></strong> '; p.firstChild.textContent = `${k + 1} of ${STEPS.length}`; p.children[1].textContent = STEPS[k][1] + "."; p.appendChild(document.createTextNode(STEPS[k][2])); };
    STEPS.forEach((_, k) => { const p = h("p", { class: "fig-state", "aria-hidden": "true" }); said(p, k); line.appendChild(p); });   // every step's line, unseen, so the line keeps the height of the longest
    const live = h("p", { class: "fig-state", "aria-live": "polite", "data-r": "push" });
    line.appendChild(live);
    const ctl = h("div", { class: "fig-controls" });
    const btn = (key, text) => { const b = h("button", { type: "button", "data-push": key }); b.textContent = text; ctl.appendChild(b); return b; };
    const go = btn("go", "Follow the push"), back = btn("back", "Back"), next = btn("next", "Next"), done = btn("done", "Done");
    push.append(line, ctl);
    box.appendChild(push);
    const seen = (n, on) => { n.style.display = on ? "" : "none"; };
    let step = -1, run = 0;
    const markStep = () => {
      svg.querySelectorAll("[data-part]").forEach(n => n.classList.toggle("fig-hot", step >= 0 && STEPS[step][0].includes(n.dataset.part)));
      pinHot();
      svg.classList.toggle("push-on", step >= 0);         // the parts that are not marked fade back while a step is on
    };
    const unpin = () => svg.dispatchEvent(new MouseEvent("click"));      // a tap on no part: the kit forgets a tapped part and clears its mark
    for (const ev of ["pointermove", "pointerleave", "click"]) svg.addEventListener(ev, () => { if (step >= 0 && !svg.querySelector(".fig-hot")) markStep(); });
    function show(k, first) {
      step = k;
      unpin(); markStep();
      back.disabled = k === 0;
      if (back.disabled && document.activeElement === back) next.focus();
      const me = ++run;
      if (first) { live.textContent = ""; setTimeout(() => { if (me === run && step >= 0) said(live, k); }, 60); }   // the line is in place before it speaks
      else said(live, k);
    }
    function start() {
      seen(go, false); [line, back, next, done].forEach(n => seen(n, true));
      show(0, true);
      next.focus();
    }
    function stop(refocus) {
      if (step < 0) return;
      step = -1; run++;
      live.textContent = "";
      unpin(); svg.classList.remove("push-on");
      [line, back, next, done].forEach(n => seen(n, false)); seen(go, true);
      if (refocus) go.focus();
    }
    [line, back, next, done].forEach(n => seen(n, false));
    go.addEventListener("click", start);
    back.addEventListener("click", () => { if (step > 0) show(step - 1); });
    next.addEventListener("click", () => { if (step < STEPS.length - 1) show(step + 1); else stop(true); });
    done.addEventListener("click", () => stop(true));
    push.addEventListener("keydown", e => { if (e.key === "Escape" && step >= 0) { e.preventDefault(); stop(true); } });
    host.addEventListener("np-start", () => { stop(false); seen(push, false); });
    host.addEventListener("np-stop", () => seen(push, true));
    partsKey(box, XPARTS, ["piston", "pin", "rodUpper", "rod", "bigEnd", "rodShellU", "crankpin", "throw", "mainJ", "rodShellL", "rodCap", "mainShell", "mainCap", "radius", "centerLine"]);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <p class="fig-state">Put together, the piston pin passes through the piston and the rod's upper end. The big end and the rod cap clamp the two rod bearing shells round the crankpin. Each main journal sits between a bearing shell in the block above it (not drawn) and one in its main bearing cap below. The crank is drawn at TDC, with the crankpin straight above the center line.</p>
      <p class="fig-hint">Hover or tap a part, or use the list under the drawing. Dashed lines show where each pulled-out part goes.</p>`;
  }

  /* equal-displacement: two cylinders with the same displacement, one long-stroke with a small bore and one short-stroke
     with a large bore, each drawn where its rod is square to its crank (so the lever arm equals the crank radius).
     Oblique cut-away view: the front plane (across the crankshaft axis) is drawn true to shape, so the lever arm and the
     right angle look as they are; depth (along the crankshaft axis) runs up and away from the crank side at a reduced
     scale. The short-stroke cylinder is the mirror image, so each crank faces outward.
     Proportions: crank radius 67.5 and 45 units (ratio 1.5), bores 98 and 120 units (area ratio 1.4994), so
     bore^2 x stroke is equal within 0.05%. Rods are 3.5 x their crank radius in both. Gas force arrows are scaled to
     bore^2 (the piston area), so gas force x crank radius is the same for both: the two rectangles under the drawing
     are the same rectangle turned a quarter turn. Illustrative sizes, not any engine. */
  const DPARTS = {
    head: ["Cylinder head", "Closes the top of the cylinder. Cut away at the front, like the cylinder, so you can see inside."],
    wall: ["Cylinder wall", "The bore the piston slides in, cut in half here. The bore is its diameter."],
    gas: ["Gas pressure", "The same pressure in both cylinders. It pushes on every part of the piston top equally."],
    piston: ["Piston", "Its top's area is set by the bore. The wider piston has the bigger area, so the same pressure gives it a bigger push."],
    force: ["Gas force", "Gas pressure × piston area. Drawn longer for the larger piston: same pressure, more area, more force."],
    rod: ["Connecting rod", "Carries the push to the crankpin. Both rods are the same multiple of their crank radius, so both lean at the same angle here."],
    crankpin: ["Crankpin", "The offset journal the rod's lower end turns on."],
    throw: ["Crank throw", "The offset part of the crankshaft that carries the crankpin (the side piece in front is left off so the rod shows)."],
    journal: ["Main journal", "The crankshaft turns about the center of its main journals."],
    path: ["Crankpin's circle", "The circle the crankpin travels round. Its diameter is the stroke: twice the crank radius."],
    arm: ["Lever arm = crank radius", "The rod is square to the crank here, so the lever arm (the perpendicular distance from the crankshaft's center to the rod's line) equals the crank radius. The long stroke has the longer one."],
    area: ["Gas force × lever arm", "Height: gas force. Width: lever arm. The two rectangles have the same area: in the position drawn, at the same gas pressure and before friction, the gas turns both cranks equally hard."],
  };
  function equalDisplacement(host) {
    host.classList.add("fig", "fig-equal-disp");
    host.style.display = "block";                       // full width: the drawing on top, its notes below
    const box = h("div", { class: "fig-engine", style: "max-width:760px" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 680 640", role: "group", "aria-label": "Two cylinders with the same displacement: a long stroke with a small bore and a short stroke with a large bore, each with its gas force and lever arm" }, box);
    // Depth (x, toward you) runs down and toward the crank side; o = [screen x, screen y, mirror].
    const DX = -0.35, DY = 0.35;
    const P = (o, x, y, z) => [o[0] + o[2] * (y + DX * x), o[1] + DY * x - z];
    const pts = a => a.map(p => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
    const circ = (r, cy, cz, n = 28) => Array.from({ length: n }, (_, i) => { const t = 2 * Math.PI * i / n; return [cy + r * Math.cos(t), cz + r * Math.sin(t)]; });
    function hull(ps) {
      ps = ps.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
      const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
      const lo = [], up = [];
      for (const p of ps) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
      for (const p of ps.slice().reverse()) { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
      return lo.slice(0, -1).concat(up.slice(0, -1));
    }
    const poly = (g, a, fill, extra) => el("polygon", Object.assign({ points: pts(a), fill, stroke: "var(--x-edge)", "stroke-width": 0.6, "stroke-linejoin": "round" }, extra || {}), g);
    // A convex shape in the front plane (sideways y, up z), given depth from x0 to x1 along the crankshaft axis.
    const slab = (g, o, face, x0, x1, tone) => {
      poly(g, hull(face.map(([y, z]) => P(o, x0, y, z)).concat(face.map(([y, z]) => P(o, x1, y, z)))), `var(--x-${tone}-side)`);
      poly(g, face.map(([y, z]) => P(o, x1, y, z)), `var(--x-${tone})`);
    };
    const arrow = (g, a, b, color, wd) => {                       // a line from a to b with a head at b
      const ux = (b[0] - a[0]), uy = (b[1] - a[1]), L = Math.hypot(ux, uy), hx = ux / L, hy = uy / L, hl = 4 + 2.2 * wd;
      el("line", { x1: a[0], y1: a[1], x2: b[0] - hx * hl * 0.8, y2: b[1] - hy * hl * 0.8, stroke: color, "stroke-width": wd }, g);
      el("path", { d: `M${b[0]} ${b[1]} L${b[0] - hx * hl - hy * hl * 0.55} ${b[1] - hy * hl + hx * hl * 0.55} L${b[0] - hx * hl + hy * hl * 0.55} ${b[1] - hy * hl - hx * hl * 0.55} Z`, fill: color }, g);
    };
    const RR = 3.5, TH = Math.atan(RR);                  // rod / crank radius; crank angle where the rod is square to the crank
    const OY = 430, TOP = OY + 104;                      // crankshaft axis height on screen; top of the rectangles below
    const KF = 45 / (98 * 98);                           // gas force scale: force drawn proportional to bore squared
    const engines = [
      { a: 67.5, B: 98, ox: 214, m: 1, title: "Long stroke, small bore" },
      { a: 45, B: 120, ox: 488, m: -1, title: "Short stroke, large bore" },
    ];
    const anchors = [[], []];                            // per engine: [part, x, y]
    const G = name => part(DPARTS, name, svg);
    engines.forEach((e, k) => {
      const o = [e.ox, OY, e.m], a = e.a, l = RR * a, R = e.B / 2, w = 9, Rp = R - 1.5;
      const th = -TH, cy = a * Math.sin(th), cz = a * Math.cos(th);   // the crankpin on the side away from the depth
      const s = a * Math.cos(TH) + Math.sqrt(l * l - a * a * Math.sin(TH) ** 2);   // piston-pin height above the axis
      const h1 = 36, ph = 66, crown = s + h1, zt = l + a + h1 + 6, zb = l - a + h1 - ph + 10, hh = 24;
      e.F = KF * e.B * e.B;
      const at = (r, z, a0 = 0, a1 = 360, n = 36) => Array.from({ length: n + 1 }, (_, i) => {
        const t = (a0 + (a1 - a0) * i / n) * Math.PI / 180; return P(o, r * Math.cos(t), r * Math.sin(t), z); });
      const backArc = z => at(R, z, 90, 270).reverse();  // the far half of the bore at height z, from y = -R to y = +R
      const A = (name, p) => anchors[k].push([name, p[0], p[1]]);
      el("text", { x: e.ox, y: 22, "text-anchor": "middle", "font-family": "var(--mono)", "font-size": 14, "font-weight": 600, fill: "var(--ink)" }, svg).textContent = e.title;
      // The crankpin's circle, in the front plane.
      let g = G("path");
      el("polygon", { points: pts(circ(a, 0, 0, 72).map(([y, z]) => P(o, 13, y, z))), fill: "none", stroke: "var(--muted)", "stroke-width": 1, "stroke-dasharray": "3 4" }, g);
      A("path", P(o, 13, a * Math.sin(deg(35)), -a * Math.cos(deg(35))));   // lower part, on the side away from the crankpin
      g = G("journal"); slab(g, o, circ(20, 0, 0), -60, -24, "steel"); A("journal", P(o, -50, 14, 14));
      g = G("throw"); slab(g, o, hull(circ(28, 0, 0).concat(circ(22, cy, cz))), -24, -8, "steel"); A("throw", P(o, -8, 0, -24));
      // The cylinder, cut in half through the front plane: the far half of the bore, the gas above the piston, the cut wall and head.
      g = G("wall");
      poly(g, backArc(zt).concat(backArc(zb).reverse()), "var(--x-iron-side)");
      g = G("gas");
      poly(g, backArc(zt).concat(backArc(crown).reverse()), "var(--gas-hot)", { "fill-opacity": 0.8 });
      A("gas", P(o, -R * 0.7, R * 0.5, (crown + zt) / 2 + 6));
      g = G("wall");
      for (const sy of [-1, 1]) poly(g, [P(o, 0, sy * R, zb), P(o, 0, sy * (R + w), zb), P(o, 0, sy * (R + w), zt), P(o, 0, sy * R, zt)], "var(--x-iron)");
      A("wall", P(o, 0, -(R + w / 2), zb + 30));
      g = G("head");
      const W = R + w;
      poly(g, [P(o, 0, W, zt), P(o, -W, W, zt), P(o, -W, W, zt + hh), P(o, 0, W, zt + hh)], "var(--x-iron-side)");
      poly(g, [P(o, 0, -W, zt + hh), P(o, 0, W, zt + hh), P(o, -W, W, zt + hh), P(o, -W, -W, zt + hh)], "var(--x-iron)");
      poly(g, [P(o, 0, -W, zt), P(o, 0, W, zt), P(o, 0, W, zt + hh), P(o, 0, -W, zt + hh)], "var(--x-iron)");
      A("head", P(o, 0, -(W - 8), zt + hh / 2));
      // Rod, then the front end of the crankpin, then the piston (which hides the rod's upper end).
      g = G("rod"); slab(g, o, hull(circ(12, 0, s).concat(circ(24, cy, cz))), -7, 7, "rod");
      A("rod", P(o, 7, cy * 0.45, cz + (s - cz) * 0.45));
      g = G("crankpin"); slab(g, o, circ(15, cy, cz), 7, 13, "steel"); A("crankpin", P(o, 13, cy - 8, cz - 4));
      g = G("piston");
      poly(g, hull(at(Rp, crown).concat(at(Rp, crown - ph))), "var(--x-al-side)");
      for (const dz of [8, 14, 20]) el("polyline", { points: pts(at(Rp, crown - dz, -90, 90, 18)), fill: "none", stroke: "var(--x-edge)", "stroke-width": 1.2 }, g);
      poly(g, at(Rp, crown), "var(--x-al)");
      const pin = P(o, Rp, 0, s);
      el("circle", { cx: pin[0], cy: pin[1], r: 8, fill: "var(--x-steel)", stroke: "var(--x-edge)", "stroke-width": 0.6 }, g);
      A("piston", P(o, Rp * 0.7, -Rp * 0.7, crown - 36));
      // Gas force on the piston top (drawn at half the scale of the rectangles below), and the lever arm.
      g = G("force");
      const f0 = P(o, 0, 0, crown + e.F * 0.5 + 2), f1 = P(o, 0, 0, crown + 1);
      arrow(g, f0, f1, "var(--exhaust)", 4);
      A("force", P(o, 0, 0, crown + e.F * 0.5 - 1));
      g = G("arm");
      const c0 = P(o, 13, 0, 0), c1 = P(o, 13, cy, cz);
      el("line", { x1: c0[0], y1: c0[1], x2: c1[0], y2: c1[1], stroke: "var(--brass)", "stroke-width": 4, "stroke-linecap": "round" }, g);
      el("circle", { cx: c0[0], cy: c0[1], r: 3.5, fill: "var(--brass)" }, g);
      const ua = [-cy / a, -cz / a], ur = [-cy, s - cz], ul = Math.hypot(...ur), q = 8;   // along the crank toward the axis; along the rod upward
      const sq = [[cy + ua[0] * q, cz + ua[1] * q], [cy + ua[0] * q + ur[0] / ul * q, cz + ua[1] * q + ur[1] / ul * q], [cy + ur[0] / ul * q, cz + ur[1] / ul * q]];
      el("polyline", { points: pts(sq.map(([y, z]) => P(o, 13, y, z))), fill: "none", stroke: "var(--brass)", "stroke-width": 1.5 }, g);
      A("arm", P(o, 13, cy * 0.3, cz * 0.3));                     // clear of the rod's lower end
      // Gas force x lever arm, as a rectangle: width = lever arm (true scale), height = gas force.
      g = G("area");
      const x0 = e.ox - a / 2, y0 = TOP;
      el("rect", { x: x0, y: y0, width: a, height: e.F, fill: "var(--gas-hot)", "fill-opacity": 0.55, stroke: "var(--ink)", "stroke-width": 0.8 }, g);
      el("line", { x1: x0, y1: y0, x2: x0 + a, y2: y0, stroke: "var(--brass)", "stroke-width": 4, "stroke-linecap": "round" }, g);
      arrow(g, [x0, y0], [x0, y0 + e.F], "var(--exhaust)", 3);
      A("area", [x0 + a * 0.75, y0 + e.F * 0.5]);
      e.rect = [x0, y0, a, e.F];
    });
    // Labels: the long-stroke cylinder's in a column on the left, the short-stroke cylinder's on the right.
    // The middle column names the long-stroke main journal, which shows on that side. A lever-arm label sits well below
    // its dot, so its leader passes under the rod's lower end.
    const COLS = [{ k: 0, names: ["head", "gas", "force", "piston", "wall", "rod", "crankpin", "arm", "throw", "path", "area"], tx: 8 },
      { k: 0, names: ["journal"], tx: 300 },
      { k: 1, names: ["force", "piston", "arm", "area"], tx: 590 }];
    const DROP = { arm: 60 };
    const SHORT = { arm: "Lever arm", area: "Force × arm", path: "Crankpin's circle" };
    COLS.forEach(col => {
      const list = col.names.map(n => anchors[col.k].find(([m]) => m === n));     // top to bottom, in the order given
      let last = 30;
      for (const [name, ax, ay] of list) {
        const y = Math.max(ay + (DROP[name] || 0), last + 26);
        last = y;
        const lg = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg);
        el("circle", { cx: ax, cy: ay, r: 2.4, fill: "var(--ink)" }, lg);
        const label = SHORT[name] || DPARTS[name][0];
        const lx = col.tx < ax ? col.tx + 7.8 * label.length + 5 : col.tx - 4;   // the leader runs from the label's near end (13-unit monospace)
        el("line", { x1: ax, y1: ay, x2: lx, y2: y, stroke: "var(--muted)", "stroke-width": 0.8, "stroke-dasharray": "2 3" }, lg);
        el("text", { x: col.tx, y: y + 4, "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)" }, lg).textContent = label;
      }
    });
    // Lay the long-stroke rectangle on the short-stroke one, turned a quarter turn.
    const [L0, S0] = engines.map(e => e.rect);
    const ghost = el("rect", { class: "fig-move", x: 0, y: 0, width: L0[2], height: L0[3], fill: "var(--brass)", "fill-opacity": 0.35, stroke: "var(--brass)", "stroke-width": 2, "stroke-dasharray": "5 3", "pointer-events": "none" }, svg);
    ghost.style.display = "none";
    const place = t => {                                 // t = 0: on the long-stroke rectangle; t = 1: turned and on the short-stroke one
      const cx = L0[0] + L0[2] / 2 + t * (S0[0] + S0[2] / 2 - L0[0] - L0[2] / 2), cyy = L0[1] + L0[3] / 2 + t * (S0[1] + S0[3] / 2 - L0[1] - L0[3] / 2);
      ghost.setAttribute("x", -L0[2] / 2); ghost.setAttribute("y", -L0[3] / 2);
      ghost.setAttribute("transform", `translate(${cx.toFixed(2)} ${cyy.toFixed(2)}) rotate(${(90 * t).toFixed(2)})`);
    };
    attachLabels(svg, box, DPARTS);
    partsKey(box, DPARTS, ["head", "wall", "gas", "piston", "force", "rod", "crankpin", "throw", "journal", "path", "arm", "area"]);
    const side = h("div", { class: "fig-side", style: "margin-top:12px;max-width:75ch" });
    host.appendChild(side);
    side.innerHTML = `
      <p class="fig-state" aria-live="polite" data-r="state">Same displacement, same gas pressure. The small piston gets a smaller push, on a longer lever arm; the large piston gets a bigger push, on a shorter one. In the position drawn, gas force × lever arm comes out the same: at the same gas pressure and before friction, the gas turns both cranks equally hard here.</p>
      <div class="fig-controls"><button type="button" data-a="lay">Lay one rectangle on the other</button></div>
      <p class="fig-hint">Hover or tap a part, or use the list under the drawing.</p>`;
    // One press: the rectangle moves over, turning, and covers the other (oneMove holds it, fades it and brings the button back).
    oneMove(host, side.querySelector('[data-a="lay"]'), side.querySelector('[data-r="state"]'), ghost, {
      T: 1200, frame: p => place(p < 1 ? ease(p) : 1),
      done: "Turned a quarter turn, the long-stroke rectangle covers the short-stroke one exactly: the same area, so the same gas force × lever arm.",
    });
  }

  /* crank-end-on: the crankshaft seen from its end. Each center line is a point; the crankpin's center goes round a circle
     of radius r about the main-journal center; top to bottom of that circle is 2r. Crank angle 0 to 180 degrees after TDC
     (the crankpin on the right). Journal sizes are drawn arbitrarily: r is measured center to center. */
  const EPARTS = {
    journal: ["Main journal (seen end-on)", "A short cylinder on the crankshaft's center line, seen from its end as a circle. The crankshaft turns about its center."],
    axis: ["Main-journal center", "The crankshaft's center line seen end-on is a point. All the main journals share this one line."],
    pin: ["Crankpin (seen end-on)", "A short cylinder parallel to the main journals but off to one side, seen as a circle. Its center is r from the main-journal center."],
    throw: ["Side piece of the crank throw", "Holds the crankpin out to one side of the main journals."],
    radius: ["Crank radius, r", "The straight-across distance from the main-journal center to the crankpin center."],
    path: ["Circle of the crankpin's center", "The path the crankpin's center follows as the crankshaft turns. Its radius is r. The dashed circles mark the top and the bottom of the circle."],
    stroke: ["Top to bottom: 2r", "The distance between the crankpin's center at the top and at the bottom of its circle: twice r, which is the stroke."],
  };
  function crankEndOn(host) {
    host.classList.add("fig", "fig-endon");
    host.style.display = "block";                       // full width: the drawing on top, its notes below
    const box = h("div", { class: "fig-engine", style: "max-width:560px" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 368 232", role: "group", "aria-label": "The crankshaft seen from its end: the main journal, the crankpin, the crank radius and the circle the crankpin's center goes round" }, box);
    const O = { x: 176, y: 124 }, R = 62, JR = 30, PR = 20;
    const path = part(EPARTS, "path", svg);
    el("circle", { cx: O.x, cy: O.y, r: R, fill: "none", stroke: "var(--muted)", "stroke-dasharray": "3 4" }, path);
    for (const y of [O.y - R, O.y + R]) el("circle", { cx: O.x, cy: y, r: PR, fill: "none", stroke: "var(--muted)", "stroke-dasharray": "3 3", "stroke-width": 1 }, path);
    const sg = part(EPARTS, "stroke", svg);
    el("line", { x1: 356, x2: 356, y1: O.y - R + 3, y2: O.y + R - 3, stroke: "var(--ink)", "stroke-width": 1.5 }, sg);
    el("path", { d: `M356 ${O.y - R} l-4 9 h8 z M356 ${O.y + R} l-4 -9 h8 z`, fill: "var(--ink)" }, sg);
    for (const y of [O.y - R, O.y + R]) el("line", { x1: O.x + PR + 4, x2: 362, y1: y, y2: y, stroke: "var(--muted)", "stroke-width": 0.8, "stroke-dasharray": "2 3" }, sg);   // extension lines from the top and bottom of the crankpin-center circle
    const tg = part(EPARTS, "throw", svg);
    const throwLine = el("line", { x1: O.x, y1: O.y, stroke: "var(--metal)", "stroke-width": 38, "stroke-linecap": "round" }, tg);
    const jg = part(EPARTS, "journal", svg);
    el("circle", { cx: O.x, cy: O.y, r: JR, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, jg);
    const pg = part(EPARTS, "pin", svg);
    const pinC = el("circle", { r: PR, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, pg);
    const rg = part(EPARTS, "radius", svg);
    const rLine = el("line", { x1: O.x, y1: O.y, stroke: "var(--brass)", "stroke-width": 3.5, "stroke-linecap": "round" }, rg);
    const ag = part(EPARTS, "axis", svg);
    el("circle", { cx: O.x, cy: O.y, r: 3.5, fill: "var(--brass)" }, ag);
    const pinDot = el("circle", { r: 3.5, fill: "var(--brass)" }, rg);
    // Labels, drawn last and hidden from screen readers (the parts are announced). The crankpin's and r's follow the crank.
    const lab = (name, anchor, size) => el("text", { "font-family": "var(--mono)", "font-size": size || 13, fill: "var(--ink)", "text-anchor": anchor || "start", "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg);
    const two = (t, name, x, y, anchor, lines) => { t.setAttribute("x", x); t.setAttribute("y", y); lines.forEach((s, i) => { const sp = el("tspan", { x, dy: i ? 14 : 0 }, t); sp.textContent = s; }); };
    const jl = lab("axis", "end"); two(jl, "axis", 108, O.y - 3, "end", ["Main-journal", "center"]);
    el("line", { x1: O.x - 6, y1: O.y, x2: 112, y2: O.y, stroke: "var(--muted)", "stroke-width": 0.8, "stroke-dasharray": "2 3" }, svg);
    const tdc = lab("path", "end", 12); tdc.setAttribute("x", 150); tdc.setAttribute("y", O.y - R + 4); tdc.textContent = "TDC";
    const bdc = lab("path", "end", 12); bdc.setAttribute("x", 150); bdc.setAttribute("y", O.y + R + 4); bdc.textContent = "BDC";
    const sl = lab("stroke", "middle", 13); sl.setAttribute("x", 346); sl.setAttribute("y", O.y); sl.setAttribute("transform", `rotate(-90 346 ${O.y})`); sl.textContent = "2r = stroke";
    const pl = lab("pin", "start"); pl.textContent = "Crankpin";
    const rl = lab("radius", "middle"); rl.textContent = "r";
    attachLabels(svg, box, EPARTS);
    partsKey(box, EPARTS, ["journal", "axis", "pin", "throw", "radius", "path", "stroke"]);
    const side = h("div", { class: "fig-side", style: "margin-top:12px;max-width:75ch" });
    host.appendChild(side);
    side.innerHTML = `
      <dl class="fig-readout">
        <div><dt>Crank angle after TDC</dt><dd data-r="th" aria-live="polite"></dd></div>
        <div><dt>Crankpin center, top to bottom</dt><dd class="small">2r (the stroke)</dd></div>
      </dl>
      <p class="fig-state" aria-live="polite" data-r="state">Seen end-on, the main-journal center line and the crankpin's center line are two points, r apart. As the crankshaft turns, the crankpin's center goes round a circle of radius r.</p>
      <div class="fig-controls">
        <button type="button" data-a="0">TDC</button>
        <button type="button" data-a="90">90°</button>
        <button type="button" data-a="180">BDC</button>
      </div>
      <label class="fig-speed">Turn the crank <input type="range" min="0" max="180" value="60" data-a="th"></label>
      <div class="fig-controls"><button type="button" data-m="lay">Lay the radius on the stroke</button></div>
      <p class="fig-hint">The journals' sizes are drawn arbitrarily. r is measured from center to center, so the journals' diameters do not change it.</p>`;
    const slider = side.querySelector('[data-a="th"]'), thOut = side.querySelector('[data-r="th"]');
    let cur = 60;
    function update(th) {
      cur = th;
      const t = deg(th), u = { x: Math.sin(t), y: -Math.cos(t) }, C = { x: O.x + R * u.x, y: O.y + R * u.y };
      throwLine.setAttribute("x2", C.x); throwLine.setAttribute("y2", C.y);
      pinC.setAttribute("cx", C.x); pinC.setAttribute("cy", C.y);
      pinDot.setAttribute("cx", C.x); pinDot.setAttribute("cy", C.y);
      rLine.setAttribute("x2", C.x); rLine.setAttribute("y2", C.y);
      pl.setAttribute("x", C.x + PR + 8); pl.setAttribute("y", Math.max(O.y - R + 18, Math.min(O.y + R - 8, C.y + 4)));   // beside the pin, kept clear of the extension lines
      rl.setAttribute("x", O.x + 0.5 * R * u.x + 28 * -u.y); rl.setAttribute("y", O.y + 0.5 * R * u.y + 28 * u.x + 5);
      thOut.textContent = `${Math.round(th)}°`;
      slider.value = Math.round(th);
    }
    // Lay the radius on the stroke: a copy of r leaves the crank, turns upright and covers the lower half of the 2r
    // dimension; a second copy covers the upper half. The copies start from wherever the crank is when the button is
    // pressed; turning the crank during the move ends it cleanly.
    const SX = 356, ONE = 1000, NEXT = 1200;
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" }, svg);
    layer.style.display = "none";
    const copies = [O.y + R / 2, O.y - R / 2].map(ty => {   // lower half first, then upper half
      const g = el("g", {}, layer);
      return { ty, line: el("line", { stroke: "var(--brass)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-opacity": 0.85 }, g),
        ends: [0, 1].map(() => el("circle", { r: 2.5, fill: "var(--brass)" }, g)) };
    });
    let from = null;
    const move = oneMove(host, side.querySelector('[data-m="lay"]'), side.querySelector('[data-r="state"]'), layer, {
      T: NEXT + ONE,
      start: () => {                                     // the crank's own r: its middle and its direction, in degrees
        const t = deg(cur), u = { x: Math.sin(t), y: -Math.cos(t) }, a = Math.atan2(u.y, u.x) * 180 / Math.PI;
        from = { x: O.x + u.x * R / 2, y: O.y + u.y * R / 2, a, up: 90 + 180 * Math.round((a - 90) / 180) };   // the nearer way to upright
      },
      frame: p => {
        const t = p * (NEXT + ONE);
        copies.forEach((c, k) => {
          const s = ease(Math.max(0, Math.min(1, (t - k * NEXT) / ONE)));
          const cx = from.x + s * (SX - from.x), cy = from.y + s * (c.ty - from.y), a = deg(from.a + s * (from.up - from.a));
          const dx = Math.cos(a) * R / 2, dy = Math.sin(a) * R / 2, e = [[cx - dx, cy - dy], [cx + dx, cy + dy]];
          const f = v => v.toFixed(2);
          c.line.setAttribute("x1", f(e[0][0])); c.line.setAttribute("y1", f(e[0][1])); c.line.setAttribute("x2", f(e[1][0])); c.line.setAttribute("y2", f(e[1][1]));
          c.ends.forEach((d, i) => { d.setAttribute("cx", f(e[i][0])); d.setAttribute("cy", f(e[i][1])); });
        });
      },
      done: "The crank radius fits exactly twice between the top and the bottom: stroke = 2r.",
    });
    slider.addEventListener("input", () => { move.stop(); update(+slider.value); });
    side.querySelectorAll("button[data-a]").forEach(b => b.addEventListener("click", () => { move.stop(); update(+b.dataset.a); }));
    update(60);
  }

  /* swept-floor: a square floor 100 by 100 units made wider by 1%, 5% or 10%: two edge strips and a corner square, each
     drawn and labelled with its area. Then a circle in a square: the circle is the fixed share pi/4 of its square, so it
     grows by the same factor. Illustrative; the bore's floor is a circle, the square is a stand-in with side = bore. */
  const FPARTS = {
    floor: ["The original floor", "Drawn as a square 100 by 100 units, which stands for 100% of the area. The bore's real floor is a circle; the square is a stand-in."],
    strips: ["Edge strips", "Making the floor wider adds a strip along one edge and another along the next edge. Each strip is the added width times 100."],
    corner: ["Corner square", "The two strips leave a small square in the corner: the growth times the growth. It is easy to forget."],
    circle: ["Circle in its square", "The circle just fits inside its square. Its area is π/4, about 79%, of the square's, at any size."],
  };
  function sweptFloor(host) {
    host.classList.add("fig", "fig-floor");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 380 312", role: "group", "aria-label": "A square floor made wider: the original plus two edge strips and a corner square, each with its area" }, box);
    const S = 1.8, X0 = 16, Y1 = 276, Y0 = Y1 - 100 * S;         // original square: left, bottom, top
    const fl = part(FPARTS, "floor", svg);
    el("rect", { x: X0, y: Y0, width: 100 * S, height: 100 * S, fill: "var(--gas-air)", stroke: "var(--ink)", "stroke-width": 1 }, fl);
    const sg = part(FPARTS, "strips", svg);
    const right = el("rect", { fill: "var(--brass)", "fill-opacity": 0.6, stroke: "var(--ink)", "stroke-width": 0.8 }, sg);
    const top = el("rect", { fill: "var(--brass)", "fill-opacity": 0.6, stroke: "var(--ink)", "stroke-width": 0.8 }, sg);
    const cg = part(FPARTS, "corner", svg);
    const corner = el("rect", { fill: "var(--exhaust)", "fill-opacity": 0.85, stroke: "var(--ink)", "stroke-width": 0.8 }, cg);
    const T = (x, y, anchor, lines, name) => {
      const lg = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg);
      const t = el("text", { "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)", "text-anchor": anchor }, lg);
      lines.forEach((s, i) => { const sp = el("tspan", { x, dy: i ? 14 : 0 }, t); sp.textContent = s; });
      t.setAttribute("y", y);
      return lg;
    };
    const lead = () => el("line", { stroke: "var(--muted)", "stroke-width": 0.8, "stroke-dasharray": "2 3" }, svg);
    const orig = T(X0 + 50 * S, Y0 + 50 * S - 14, "middle", ["Original floor", "100 × 100 = 10000", "100%"], "floor");
    const wide = el("text", { x: 8, y: 291, "font-family": "var(--mono)", "font-size": 12, fill: "var(--muted)" }, svg);
    ["At 1% the strips are drawn wider than", "scale; the numbers are true."].forEach((t, i) => { const sp = el("tspan", { x: 8, dy: i ? 12 : 0 }, wide); sp.textContent = t; });
    const lTop = lead(), lRight = lead(), lCorner = lead();
    const tTop = T(X0 + 50 * S, 24, "middle", [], "strips"), tRight = T(226, Y0 + 50 * S - 8, "start", [], "strips"), tCorner = T(226, 58, "start", [], "corner");
    const setLines = (lg, x, lines) => { const t = lg.firstChild; while (t.firstChild) t.removeChild(t.firstChild); lines.forEach((s, i) => { const sp = el("tspan", { x, dy: i ? 14 : 0 }, t); sp.textContent = s; }); };
    // Panel 2: a circle in a square, before and after.
    const note = h("div", { class: "fig-chart", style: "position:relative" });
    const svg2 = el("svg", { style: "width:100%;height:auto;display:block", viewBox: "0 0 380 160", role: "group", "aria-label": "A circle drawn inside a square, before and after the square is made wider; the circle fills the same share of its square both times" }, note);
    const cgp = part(FPARTS, "circle", svg2);
    const sq1 = el("rect", { fill: "none", stroke: "var(--ink)", "stroke-width": 1 }, cgp), ci1 = el("circle", { fill: "var(--gas-air)", stroke: "var(--ink)", "stroke-width": 1 }, cgp);
    const sq2 = el("rect", { fill: "none", stroke: "var(--ink)", "stroke-width": 1 }, cgp), ci2 = el("circle", { fill: "var(--gas-air)", stroke: "var(--ink)", "stroke-width": 1 }, cgp);
    const txt = (x, y, s, size, anchor) => { const t = el("text", { x, y, "font-family": "var(--mono)", "font-size": size || 13, fill: "var(--ink)", "text-anchor": anchor || "middle", "pointer-events": "none" }, svg2); t.textContent = s; return t; };
    txt(70, 150, "Before", 13); const after = txt(250, 150, "", 13);
    txt(70, 124 - 45 + 6, "79%", 18); const p2 = txt(250, 76, "79%", 18);
    attachLabels(svg, box, FPARTS);
    attachLabels(svg2, note, FPARTS);
    partsKey(box, FPARTS, ["floor", "strips", "corner", "circle"]);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <div class="fig-controls" role="group" aria-label="How much wider">
        <span class="fig-hint" style="margin:0">Make the floor wider by:</span>
        <button type="button" data-g="1">1%</button>
        <button type="button" data-g="5">5%</button>
        <button type="button" data-g="10" class="primary">10%</button>
      </div>
      <dl class="fig-readout">
        <div><dt>Two strips</dt><dd class="small" data-r="strips"></dd></div>
        <div><dt>Corner square</dt><dd class="small" data-r="corner"></dd></div>
        <div><dt>Total</dt><dd class="small" data-r="total"></dd></div>
      </dl>`;
    side.appendChild(note);
    const state = h("p", { class: "fig-state", "aria-live": "polite" });
    side.appendChild(state);
    side.appendChild(h("p", { class: "fig-hint" }, "Hover or tap a piece, or use the list under the drawing. Not to scale for a real engine."));
    const fmt = x => String(+x.toFixed(2));
    function update(g) {
      const gp = Math.max(g * S, 6), tot = 2 * g + g * g / 100;
      wide.style.display = g === 1 ? "" : "none";
      right.setAttribute("x", X0 + 100 * S); right.setAttribute("y", Y0); right.setAttribute("width", gp); right.setAttribute("height", 100 * S);
      top.setAttribute("x", X0); top.setAttribute("y", Y0 - gp); top.setAttribute("width", 100 * S); top.setAttribute("height", gp);
      corner.setAttribute("x", X0 + 100 * S); corner.setAttribute("y", Y0 - gp); corner.setAttribute("width", gp); corner.setAttribute("height", gp);
      setLines(tTop, X0 + 50 * S, [`Top strip: 100 × ${g} = ${100 * g}`, `${g}% of the floor`]);
      setLines(tRight, 226, ["Right strip", `${g} × 100 = ${100 * g}`, `${g}% of the floor`]);
      setLines(tCorner, 226, ["Corner", `${g} × ${g} = ${g * g}`, `${fmt(g * g / 100)}% of the floor`]);
      const set = (l, x1, y1, x2, y2) => { l.setAttribute("x1", x1); l.setAttribute("y1", y1); l.setAttribute("x2", x2); l.setAttribute("y2", y2); };
      set(lTop, X0 + 50 * S, Y0 - gp / 2, X0 + 50 * S, 48);
      set(lRight, X0 + 100 * S + gp / 2, Y0 + 50 * S, 222, Y0 + 50 * S - 4);
      set(lCorner, X0 + 100 * S + gp / 2, Y0 - gp / 2, 222, 62);
      side.querySelector('[data-r="strips"]').textContent = `${g}% + ${g}%`;
      side.querySelector('[data-r="corner"]').textContent = `${fmt(g * g / 100)}%`;
      side.querySelector('[data-r="total"]').textContent = `${g} + ${g} + ${fmt(g * g / 100)} = ${fmt(tot)}% more`;
      // panel 2: before (side 90) and after (side 90 × (1 + g/100)), both sitting on one baseline
      const a = 90, b = a * (1 + g / 100), base = 124;
      sq1.setAttribute("x", 70 - a / 2); sq1.setAttribute("y", base - a); sq1.setAttribute("width", a); sq1.setAttribute("height", a);
      ci1.setAttribute("cx", 70); ci1.setAttribute("cy", base - a / 2); ci1.setAttribute("r", a / 2);
      sq2.setAttribute("x", 250 - b / 2); sq2.setAttribute("y", base - b); sq2.setAttribute("width", b); sq2.setAttribute("height", b);
      ci2.setAttribute("cx", 250); ci2.setAttribute("cy", base - b / 2); ci2.setAttribute("r", b / 2);
      after.textContent = `After (${g}% wider)`;
      p2.setAttribute("y", base - b / 2 + 6);
      state.textContent = `The circle fills the same share of its square every time: π/4, about 79%. So when the square's area grows ${fmt(tot)}%, the circle's area grows ${fmt(tot)}% as well. π/4 is that share. It is not the corner piece.`;
      side.querySelectorAll("[data-g]").forEach(x => x.classList.toggle("primary", +x.dataset.g === g));
    }
    side.querySelectorAll("[data-g]").forEach(b => b.addEventListener("click", () => update(+b.dataset.g)));
    update(10);
  }

  K.register("crank-end-on", crankEndOn);
  K.register("swept-floor", sweptFloor);
  K.register("lever-arm", leverArm);
  K.register("cylinder-volumes", cylinderVolumes);
  K.register("exploded-view", explodedView);
  K.register("equal-displacement", equalDisplacement);
})();
