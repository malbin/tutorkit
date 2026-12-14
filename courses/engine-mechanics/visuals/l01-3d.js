/* Isometric figures for L01 (engine-mechanics), drawn like the L02 exploded view: a hand-built isometric projection,
   parts as extruded faces, labels with dots and leader lines on a top layer. Uses the helpers that engine-figures.js
   exports (window.EngineFigures.kit) and adds its parts to the same parts table.
   valve-train: pushrod valve train with the camshaft in the block and the cylinder head on, cut away through the
     intake valve. Turn the camshaft: lift h at the lifter; the rocker arm (equal arms, illustrative) turns by asin(h/arm);
     the valve moves only once the rocker has taken up the lash gap. Only the intake valve's parts move.
   timing-gears-place: where the timing gears sit (one layout, static): gear train on the front of the block, crankshaft,
     camshaft and injection pump shafts running back. The block is drawn see-through. */
(function () {
  "use strict";
  const EF = window.EngineFigures;
  if (!EF || !EF.kit) return;
  const { el, h, part, attachLabels } = EF.kit;
  const PARTS = EF.parts;
  const deg = x => x * Math.PI / 180;
  if (!document.getElementById("l01-3d-style")) {
    const st = document.createElement("style");
    st.id = "l01-3d-style";
    st.textContent = `.fig.fig-vt3d, .fig.fig-place { grid-template-columns: minmax(0, 1fr); }
.fig-vt3d .fig-engine svg, .fig-place .fig-engine svg { max-height: 780px; }
.fig-vt3d .fig-side { max-width: 680px; }`;
    document.head.appendChild(st);
  }

  // ---------------------------------------------------------------- shared drawing helpers
  const pts = a => a.map(p => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
  function hull(ps) {
    ps = ps.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = [];
    for (const p of ps) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of ps.slice().reverse()) { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  }
  const poly = (g, a, fill, extra) => el("polygon", Object.assign({ points: pts(a), fill, stroke: "var(--x-edge)", "stroke-width": 0.6, "stroke-linejoin": "round" }, extra || {}), g);
  const circ = (r, n = 24, a0 = 0, a1 = 360) => Array.from({ length: n + 1 }, (_, i) => { const t = deg(a0 + (a1 - a0) * i / n); return [r * Math.cos(t), r * Math.sin(t)]; });
  const clear = g => { while (g.firstChild) g.removeChild(g.firstChild); return g; };
  // A flat shape in the (y, z) plane, extruded along x from xBack to xFront (P maps world x, y, z to the screen).
  function extrudeX(P, g, face, xBack, xFront, tone, convex) {
    const back = face.map(([y, z]) => P(xBack, y, z)), fr = face.map(([y, z]) => P(xFront, y, z));
    if (convex) poly(g, hull(back.concat(fr)), `var(--x-${tone}-side)`);
    else face.forEach((_, i) => { const j = (i + 1) % face.length; poly(g, [back[i], back[j], fr[j], fr[i]], `var(--x-${tone}-side)`, { stroke: `var(--x-${tone}-side)`, "stroke-width": 0.5 }); });
    poly(g, fr, `var(--x-${tone})`);
    return fr;
  }
  // A parts list under a drawing: one tab stop, arrow keys move along it; focus, hover or tap shows the description.
  function partsKey(host, names) {
    const list = h("ul", { class: "fig-key", "aria-label": "Parts in the drawing" }), desc = h("p", { class: "fig-key-desc" });
    names.forEach((name, i) => {
      const li = h("li"), b = h("button", { type: "button", tabindex: i ? -1 : 0 });
      b.textContent = PARTS[name][0];
      const say = () => { desc.textContent = ""; const st = document.createElement("strong"); st.textContent = PARTS[name][0] + ". "; desc.appendChild(st); desc.appendChild(document.createTextNode(PARTS[name][1])); };
      b.addEventListener("focus", say); b.addEventListener("click", say); b.addEventListener("mouseenter", say);
      li.appendChild(b); list.appendChild(li);
    });
    list.addEventListener("keydown", e => {
      const bs = [...list.querySelectorAll("button")], i = bs.indexOf(document.activeElement);
      const j = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: bs.length - 1 }[e.key];
      if (j == null || i < 0) return;
      e.preventDefault();
      const k = Math.max(0, Math.min(bs.length - 1, j));
      bs.forEach((b, x) => b.tabIndex = x === k ? 0 : -1);
      bs[k].focus();
    });
    host.appendChild(list); host.appendChild(desc);
  }
  // Trim the viewBox to the drawing's height (the width stays 680).
  function fitHeight(svg) {
    try { const b = svg.getBBox(); if (b.height > 0) svg.setAttribute("viewBox", `0 ${Math.floor(b.y - 10)} 680 ${Math.ceil(b.height + 20)}`); } catch (e) { /* not rendered: keep the default */ }
  }
  // Labels: a column on each side, each label with a dot on its part and a leader; drawn last, on top. Label groups
  // keep data-part (hover and tap work on them) but are hidden from screen readers (the part itself is announced).
  // The label heights are fixed from the starting anchors and leaders follow moving anchors, except that a label with
  // `follow: [min, max]` moves up and down with its anchor (kept between min and max), so its leader stays short.
  function labelColumns(svg, items, o) {
    const gap = o.gap || 22, out = [];
    for (const side of ["L", "R"]) {
      let last = -1e9;
      items.filter(it => it.side === side).sort((a, b) => (a.y != null ? a.y : a.at()[1]) - (b.y != null ? b.y : b.at()[1])).forEach(it => {
        const y = it.y != null ? it.y : Math.max(it.at()[1] + (it.dy || 0), last + gap);
        last = y;
        const lg = el("g", { "data-part": it.name, class: "fig-part", "aria-hidden": "true" }, svg);
        const dot = el("circle", { r: 2.2, fill: "var(--ink)" }, lg);
        const sx = side === "L" ? o.LX + 5 : o.RX - 5;
        const line = el("line", { x1: sx, y1: y - 4, stroke: "var(--muted)", "stroke-width": 0.8, class: "fig-leader" }, lg);
        const t = el("text", { x: side === "L" ? o.LX : o.RX, y, "text-anchor": side === "L" ? "end" : "start", "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)", class: "fig-lab" }, lg);
        t.textContent = it.text;
        out.push({ it, dot, line, t });
      });
    }
    return () => out.forEach(({ it, dot, line, t }) => {
      const [ax, ay] = it.at();
      if (it.follow) {
        const y = Math.max(it.follow[0], Math.min(it.follow[1], ay + 4));
        t.setAttribute("y", y.toFixed(1)); line.setAttribute("y1", (y - 4).toFixed(1));
      }
      dot.setAttribute("cx", ax.toFixed(1)); dot.setAttribute("cy", ay.toFixed(1));
      line.setAttribute("x2", ax.toFixed(1)); line.setAttribute("y2", ay.toFixed(1));
    });
  }

  // ---------------------------------------------------------------- figure: pushrod valve train, head on
  Object.assign(PARTS, {
    lobe: ["Cam lobe", "The raised part of the cam. As it comes round under the lifter, it pushes the lifter up."],
    baseCircle: ["Base circle", "The round part of the cam away from the lobe (dashed). While the lifter rides on it, the valve stays closed and the lash gap is open."],
    lifter: ["Lifter (valve tappet)", "Rides on the cam lobe and passes its motion up to the pushrod."],
    pushrod: ["Pushrod", "Carries the lifter's motion up to the rocker arm."],
    rockerArm: ["Rocker arm", "A lever on a pivot. The pushrod pushes one end up, so the other end pushes the valve down, open."],
    rockerShaft: ["Rocker shaft", "The shaft the rocker arms pivot on. Larger, slower engines almost always pivot their rocker arms on a shared shaft like this; on many other engines each rocker arm pivots on its own stud and ball. Its support is drawn simplified."],
    valveSpring: ["Valve spring", "Closes the valve again once the lobe has passed."],
    valveHead: ["Valve head", "The wide, round end of the valve. It closes the opening between the port and the cylinder. The valve opens by moving straight down into the cylinder, so the valve head leaves the valve seat."],
    valveStem: ["Valve stem", "The long, thin rod part of the valve. It runs up through the cylinder head, and the rocker arm pushes on its top end."],
    valveSeat: ["Valve seat", "The ring-shaped surface in the cylinder head that the valve head rests on when the valve is closed. Cut through here, so it shows as two small pieces, one on each side of the valve."],
    lashGap: ["Valve lash (gap)", "A small, set gap between the rocker arm and the valve stem while the valve is closed, so that parts can expand with heat and the valve still closes fully. The lobe has to take up this gap before the valve starts to open. Drawn much larger than real."],
    camshaft3: ["Camshaft", "Here in the cylinder block, along one side of the engine. It has a lobe for each valve and turns once for every two crankshaft turns. Only the end of it is drawn."],
    head3: ["Cylinder head", "Bolted on top of the cylinder block. It closes the top of the cylinder and carries the valves and their ports (and, on a diesel, the injectors, not drawn). Cut away here to show the parts inside."],
    block3: ["Cylinder block", "The main casting of the engine. Here it holds the cylinder and the camshaft. Cut away here to show the parts inside."],
    cylinder3: ["Cylinder", "The bore the piston moves in (the piston is not drawn). The valves open into the top of it."],
  });
  function valveTrain3d(host) {
    host.classList.add("fig", "fig-vt3d");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    let beta = 200;
    const svg = el("svg", { viewBox: "0 0 680 650", role: "group", "aria-label": "Pushrod valve train with the camshaft in the cylinder block and the cylinder head on, cut away through the intake valve" }, box);
    const IX = [0.866, 0.5], IY = [-0.866, 0.5], O = [345, 468];
    const P = (x, y, z) => [O[0] + x * IX[0] + y * IY[0], O[1] + x * IX[1] + y * IY[1] - z];
    // World: x along the camshaft, y across the engine, z up (drawing units). Cut plane x = XI through the intake valve.
    const XI = 90, XE = -40, XB = -80, XS = 18;                             // intake and exhaust valve planes; back of the drawn housing
    const YC = 115, ZC = 60, R0 = 26, LIFT = 20, HALF = 75;  // camshaft centre; base circle radius; lobe lift; lobe half-width (cam deg)
    const LASH = 8, ARM = 50, PY = 50, PZ = 366;              // lash gap; rocker arm length each side; pivot
    const DECK = 200, HTOP = 290, S0 = PZ - 7 - LASH;         // block top; head top; valve stem top when closed
    const lobeR = a => Math.abs(a) < HALF ? R0 + LIFT * 0.5 * (1 + Math.cos(Math.PI * a / HALF)) : R0;
    const wrapA = a => ((a % 360) + 540) % 360 - 180;
    const G = name => part(name, svg);
    const ROCKER = [[-58, -7], [54, -7], [60, -2], [60, 4], [54, 8], [12, 9], [7, 13], [-7, 13], [-12, 9], [-54, 8], [-60, 3], [-60, -3]];
    const rot = (pts_, phi) => pts_.map(([dy, dz]) => [PY + dy * Math.cos(phi) - dz * Math.sin(phi), PZ + dy * Math.sin(phi) + dz * Math.cos(phi)]);
    function cylZ(g, x, y, z0, z1, r, fill, side) {
      const ring = z => circ(r, 24).map(([a, b]) => P(x + a, y + b, z));
      poly(g, hull(ring(z0).concat(ring(z1))), side || fill);
      poly(g, ring(z1), fill);
    }
    function spring(g, x, z0, z1, front) {           // coil spring round the stem at (x, 0); back or front half of the coils
      const n = 6 * 24, d = [];
      let pen = false;
      for (let i = 0; i <= n; i++) {
        const a = 2 * Math.PI * i / 24, z = z0 + (z1 - z0) * i / n, isFront = Math.cos(a) + Math.sin(a) > 0;
        const p = P(x + 11 * Math.cos(a), 11 * Math.sin(a), z);
        if (isFront === front) { d.push((pen ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)); pen = true; } else pen = false;
      }
      el("path", { d: d.join(""), fill: "none", stroke: "var(--metal-dark)", "stroke-width": 2.2 }, g);
    }
    function valveAbove(gStem, g, x, v, ...fill) {    // stem top, retainer above the head (valve lowered by v)
      cylZ(gStem, x, 0, HTOP, S0 - v, 4, ...fill);
      cylZ(g, x, 0, 330 - v, 335 - v, 13, "var(--x-steel)", "var(--x-steel-side)");
    }

    // --- housing: outer faces, then the cut faces at x = XI with their cavities
    const defs = el("defs", {}, svg);
    const block = G("block3"), head = G("head3"), cyl = G("cylinder3");
    poly(block, [P(XB, 175, 0), P(XI, 175, 0), P(XI, 175, DECK), P(XB, 175, DECK)], "var(--x-iron-side)");
    poly(block, [P(XB, 150, DECK), P(XI, 150, DECK), P(XI, 175, DECK), P(XB, 175, DECK)], "var(--x-iron)");
    poly(head, [P(XB, 150, DECK), P(XI, 150, DECK), P(XI, 150, HTOP), P(XB, 150, HTOP)], "var(--x-al-side)");
    poly(head, [P(XB, -80, HTOP), P(XI, -80, HTOP), P(XI, 150, HTOP), P(XB, 150, HTOP)], "var(--x-al)");
    const holeTop = (x, y, r) => poly(head, circ(r, 18).map(([a, b]) => P(x + a, y + b, HTOP)), "var(--x-hole)");
    holeTop(XE, 0, 6); holeTop(XE, 103.5, 9);
    const F = (y, z) => P(XI, y, z);                  // a point on the cut plane
    const cutB = poly(block, [F(-80, 0), F(175, 0), F(175, DECK), F(-80, DECK)], "var(--x-iron)");
    const cutH = poly(head, [F(-80, DECK), F(150, DECK), F(150, HTOP), F(-80, HTOP)], "var(--x-al)");
    // section hatching (cut surfaces)
    const hid = "vt3h" + Math.random().toString(36).slice(2, 7);
    const pat = el("pattern", { id: hid, width: 7, height: 7, patternUnits: "userSpaceOnUse", patternTransform: "rotate(-30)" }, defs);
    el("line", { x1: 0, y1: 0, x2: 0, y2: 7, stroke: "var(--x-edge)", "stroke-width": 0.7, opacity: 0.35 }, pat);
    for (const c of [cutB, cutH]) el("polygon", { points: c.getAttribute("points"), fill: `url(#${hid})`, "pointer-events": "none" }, c.parentNode);
    const cav = (g, ps) => poly(g, ps, "var(--x-hole)");
    // the cylinder bore, seen through the cut
    const hole = [F(-58, 0), F(38, 0), F(38, DECK), F(-58, DECK)];
    poly(cyl, hole, "color-mix(in srgb, var(--x-iron-side) 35%, var(--bg))");
    // shading across the opening suggests the curved far wall of the bore
    const gid = "vt3g" + Math.random().toString(36).slice(2, 7), grad = el("linearGradient", { id: gid, x1: 0, y1: 0, x2: 1, y2: 0 }, defs);
    [[0, 0.5], [0.45, 0], [1, 0.35]].forEach(([o, k]) => el("stop", { offset: o, "stop-color": "var(--x-edge)", "stop-opacity": k }, grad));
    poly(cyl, hole, `url(#${gid})`, { stroke: "none", "pointer-events": "none" });
    cav(block, circ(50, 36).map(([a, b]) => F(YC + a, ZC + b)));                       // camshaft bore
    cav(block, [F(100, ZC + 40), F(130, ZC + 40), F(130, DECK), F(100, DECK)]);     // lifter bore
    cav(head, [F(95, DECK), F(125, DECK), F(125, HTOP), F(95, HTOP)]);              // pushrod passage
    cav(head, [F(-5, 250), F(5, 250), F(5, HTOP), F(-5, HTOP)]);                    // valve guide
    const port = G("intakePort");
    poly(port, [[-20, DECK], [20, DECK], [22, 226], [14, 246], [-4, 262], [-80, 262], [-80, 228], [-30, 226], [-22, 214]].map(([y, z]) => F(y, z)), "var(--x-hole)");
    const seat = G("valveSeat");                      // the ring round the port's opening, cut through: one piece on each side
    for (const s of [-1, 1]) poly(seat, [[19, DECK], [27, DECK], [27, DECK + 10], [13, DECK + 10], [13, DECK + 5.5]].map(([y, z]) => F(s * y, z)), "var(--x-steel)");

    // --- exhaust valve's parts above the head (behind the cut, held still in this drawing)
    const exS = G("valveSpring"), exV = G("exhaustValve"), exP = G("pushrod");
    spring(exS, XE, HTOP, 330, false);
    valveAbove(part("valveStem", exV), exV, XE, 0, "var(--x-steel)", "var(--x-steel-side)");
    spring(exS, XE, HTOP, 330, true);
    el("line", Object.assign((() => { const a = P(XE, 103.5, HTOP), b = P(XE, 100, PZ - 7); return { x1: a[0], y1: a[1], x2: b[0], y2: b[1] }; })(), { stroke: "var(--x-rod)", "stroke-width": 6, "stroke-linecap": "round" }), exP);
    const shaft = G("rockerShaft");
    const shaftSeg = (g, x0, x1) => extrudeX(P, g, circ(7, 20).slice(0, -1).map(([a, b]) => [PY + a, PZ + b]), x0, x1, "steel", true);
    shaftSeg(shaft, XB, XE - 7);
    extrudeX(P, G("rockerArm"), rot(ROCKER, 0), XE - 7, XE + 7, "rod", false);
    shaftSeg(shaft, XE + 7, XS);
    extrudeX(P, shaft, [[40, HTOP], [60, HTOP], [60, PZ]].concat(circ(11, 10, 0, 180).map(([a, b]) => [PY + a, PZ + b])), XS, XS + 14, "steel", true);
    shaftSeg(shaft, XS + 14, XI - 7);

    // --- intake valve's parts (in front of the cut, moving)
    // The cam is the round body, which belongs to the camshaft, and the raised lobe on it.
    const gBodyB = G("camshaft3"), gLobeB = G("lobe"), gBodyF = G("camshaft3"), gLobe = G("lobe"), gEdge = el("g", { "pointer-events": "none" }, svg);
    const gBase = G("baseCircle"), gCam = G("camshaft3"), gLift = G("lifter"), gPush = G("pushrod");
    const gValve = G("intakeValve"), gVHead = part("valveHead", gValve), gVStem = part("valveStem", gValve), gVTop = el("g", {}, gValve), gSpring = G("valveSpring"), gLash = G("lashGap"), gRock = G("rockerArm"), gShaftF = G("rockerShaft");
    shaftSeg(gShaftF, XI + 7, XI + 16);
    let st = {};
    function draw(beta) {
      // cam turned by beta (degrees, lobe tip from straight up toward +y); lift at the lifter
      const hh = lobeR(wrapA(-beta)) - R0;
      const phi = Math.asin(hh / ARM);
      const tipZ = PZ - ARM * Math.sin(phi) - 7 * Math.cos(phi);       // underside of the rocker at the valve end
      const v = Math.max(0, S0 - tipZ), gap = Math.max(0, tipZ - S0);
      const rim = (r, a0, a1) => Array.from({ length: Math.abs(a1 - a0) / 5 + 1 }, (_, i) => { const a = a0 + Math.sign(a1 - a0) * 5 * i, b = deg(a + beta); return [YC + r(a) * Math.sin(b), ZC + r(a) * Math.cos(b)]; });
      const on = (x, f) => f.map(([y, z]) => P(x, y, z)), body = rim(() => R0, -180, 175), bump = rim(lobeR, -HALF, HALF), cam = rim(lobeR, -180, 175), none = { stroke: "none" };
      poly(clear(gBodyB), hull(on(XI - 8, body).concat(on(XI + 8, body))), "var(--x-steel-side)", none);
      poly(clear(gLobeB), hull(on(XI - 8, bump).concat(on(XI + 8, bump))), "var(--x-steel-side)", none);
      poly(clear(gBodyF), on(XI + 8, body), "var(--x-steel)", none);
      poly(clear(gLobe), on(XI + 8, bump.concat(rim(() => R0, HALF, -HALF))), "var(--x-steel)", none);
      poly(clear(gEdge), hull(on(XI - 8, cam).concat(on(XI + 8, cam))), "none");
      poly(gEdge, on(XI + 8, cam), "none");
      el("polygon", { points: pts(circ(R0, 40).map(([a, b]) => P(XI + 8, YC + a, ZC + b))), fill: "none", stroke: "var(--brass)", "stroke-width": 1.6, "stroke-dasharray": "4 3" }, clear(gBase));
      extrudeX(P, clear(gCam), circ(12, 20).slice(0, -1).map(([a, b]) => [YC + a, ZC + b]), XI + 8, XI + 34, "steel", true);
      const zb = ZC + R0 + hh;
      cylZ(clear(gLift), XI, YC, zb, zb + 36, 13, "var(--x-steel)", "var(--x-steel-side)");
      const top = rot([[ARM, -7]], phi)[0], pa = P(XI, YC, zb + 32), pb = P(XI, top[0], top[1]);
      el("line", { x1: pa[0], y1: pa[1], x2: pb[0], y2: pb[1], stroke: "var(--x-rod-side)", "stroke-width": 7, "stroke-linecap": "round" }, clear(gPush));
      el("line", { x1: pa[0] - 1, y1: pa[1], x2: pb[0] - 1, y2: pb[1], stroke: "var(--x-rod)", "stroke-width": 3.5, "stroke-linecap": "round" }, gPush);
      clear(gVHead); clear(gVStem); clear(gVTop); clear(gSpring);
      const ring = (r, z) => circ(r, 24).map(([a, b]) => P(XI + a, b, z));
      poly(gVHead, hull(ring(18, DECK - v).concat(ring(5, DECK + 12 - v))), "var(--intake)");
      poly(gVHead, ring(18, DECK + 1.5 - v), "none", { stroke: "var(--x-edge)", "stroke-width": 0.8 });
      cylZ(gVStem, XI, 0, DECK + 10 - v, HTOP, 4, "var(--intake)", "var(--intake)");
      spring(gSpring, XI, HTOP, 330 - v, false);
      valveAbove(gVStem, gVTop, XI, v, "var(--intake)", "var(--intake)");      // one rod, so one color all the way up
      spring(gSpring, XI, HTOP, 330 - v, true);
      clear(gLash);
      if (gap > 0.3) {
        const lz0 = S0, lz1 = tipZ;
        extrudeX(P, gLash, [[-8, lz0], [8, lz0], [8, lz1], [-8, lz1]], XI - 8, XI + 8, "brg", true);
        gLash.setAttribute("opacity", 0.9);
      }
      extrudeX(P, clear(gRock), rot(ROCKER, phi), XI - 7, XI + 7, "rod", false);
      const pv = P(XI + 7, PY, PZ);
      el("circle", { cx: pv[0], cy: pv[1], r: 4, fill: "var(--x-steel-side)", stroke: "var(--x-edge)", "stroke-width": 0.6 }, gRock);
      const tipB = deg(beta);
      st = { hh, v, gap, tipZ, zb, phi, tip: [YC + (R0 + LIFT) * Math.sin(tipB), ZC + (R0 + LIFT) * Math.cos(tipB)] };
      return st;
    }
    draw(200);
    // labels: camshaft side on the left, valve side on the right
    const L = [
      { name: "camshaft3", text: "camshaft", side: "R", at: () => P(XI + 34, YC - 6, ZC - 10) },
      { name: "lobe", text: "cam lobe", side: "L", y: 0, follow: [0, 0], at: () => lobeAnchor() },
      { name: "baseCircle", text: "base circle", side: "R", at: () => baseAt },
      { name: "lifter", text: "lifter", side: "L", at: () => P(XI, YC + 13, st.zb + 18) },
      { name: "pushrod", text: "pushrod", side: "L", at: () => { const z = 175, f = (z - st.zb - 32) / (rot([[ARM, -7]], st.phi)[0][1] - st.zb - 32); return P(XI, YC + (rot([[ARM, -7]], st.phi)[0][0] - YC) * f, z); } },
      { name: "block3", text: "cylinder block", side: "L", at: () => P(XB + 40, 175, 120) },
      { name: "rockerShaft", text: "rocker shaft", side: "R", at: () => P(XI + 14, PY, PZ + 5) },
      { name: "rockerArm", text: "rocker arm", side: "R", at: () => { const p = rot([[-30, 8]], st.phi)[0]; return P(XI + 7, p[0], p[1]); } },
      { name: "exhaustValve", text: "exhaust valve", side: "R", at: () => P(XE, -4, 342) },
      { name: "valveSpring", text: "valve spring", side: "R", at: () => P(XI, -11, 306 - st.v / 2) },
      { name: "lashGap", text: "valve lash (gap)", side: "R", at: () => P(XI + 8, -8, (S0 + st.tipZ) / 2) },
      { name: "head3", text: "cylinder head", side: "R", at: () => F(-62, 213) },
      { name: "intakePort", text: "intake port", side: "R", at: () => F(-55, 245) },
      { name: "intakeValve", text: "intake valve", side: "R", at: () => P(XI, -2, 343 - st.v) },
      { name: "valveStem", text: "valve stem", side: "R", at: () => P(XI, -2, 234) },
      { name: "valveSeat", text: "valve seat", side: "R", at: () => F(-22, DECK + 5) },
      { name: "valveHead", text: "valve head", side: "R", at: () => P(XI, -11, DECK + 1 - st.v) },
      { name: "cylinder3", text: "cylinder", side: "R", at: () => F(-20, 110) },
    ];
    // The cam lobe's dot sits on the lobe's tip, or a little round the lobe from it while the tip passes the base
    // circle's leader, so the two leaders never meet.
    const baseAt = P(XI + 8, YC - R0 * 0.87, ZC + R0 * 0.5);
    function lobeAnchor() {
      for (const d of [0, 12, -12, 24, -24, 36, -36, 48, -48]) {
        const r = lobeR(d) - 1, b = deg(beta + d), q = P(XI + 8, YC + r * Math.sin(b), ZC + r * Math.cos(b));
        if (q[0] < baseAt[0] + 2 || Math.abs(q[1] - baseAt[1]) > 9) return q;
      }
      return P(XI + 8, st.tip[0], st.tip[1]);
    }
    // the cam lobe's label rides up and down beside the cam, below the lifter's label, as the lobe turns
    const camC = P(XI + 8, YC, ZC), lobeL = L.find(l => l.name === "lobe");
    lobeL.y = camC[1] + 30;
    lobeL.follow = [P(XI, YC, ZC + R0 + 18)[1] + 26, camC[1] + 62];
    const place = labelColumns(svg, L, { LX: 118, RX: 522, gap: 24 });
    place();
    fitHeight(svg);
    attachLabels(svg, box);
    partsKey(box, L.map(l => l.name));
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <div class="fig-controls"><button type="button" class="primary" data-a="play">Play</button></div>
      <label class="fig-speed">Turn the camshaft <input type="range" min="0" max="359" value="200" data-a="cam"></label>
      <p class="fig-hint">Hover or tap a part or its label, or use the list under the drawing, to see what it is. Only the intake valve's parts move in this drawing.</p>`;
    const state = side.querySelector('[data-r="state"]'), slider = side.querySelector('[data-a="cam"]'), play = side.querySelector('[data-a="play"]');
    let timer = null;
    function update() {
      const r = draw(beta);
      place();
      // turning forward, the lobe is still coming up to the lifter while its tip is in the half turn before straight up
      const lobeAhead = ((beta % 360) + 360) % 360 > 180;
      state.textContent = r.hh < 0.3 ? "The lifter is on the base circle. The valve is closed and the lash gap is open."
        : r.v <= 0 ? (lobeAhead ? "The lobe is lifting the lifter, but so far it is only closing the lash gap. The valve has not moved yet."
                                : "The lobe is passing: the valve has closed on its seat, the lifter is coming down and the lash gap is opening again.")
        : (lobeAhead ? "The lash gap is taken up, so the rocker arm now pushes the valve open against its spring."
                     : "The lobe is passing its peak: the valve spring is closing the valve as the lifter comes down.");
      slider.value = Math.round(beta);
    }
    slider.addEventListener("input", () => { beta = +slider.value; update(); });
    const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    play.addEventListener("click", () => {
      if (timer) { clearInterval(timer); timer = null; play.textContent = "Play"; state.setAttribute("aria-live", "polite"); return; }
      play.textContent = "Pause"; state.setAttribute("aria-live", "off");
      timer = setInterval(() => { beta = (beta + (reduce ? 10 : 2)) % 360; update(); }, reduce ? 400 : 40);
    });
    // A names practice on this figure needs it to stand still; it goes on afterwards if it was playing.
    let wasPlaying = false;
    host.addEventListener("np-start", () => { wasPlaying = !!timer; if (timer) play.click(); });
    host.addEventListener("np-stop", () => { if (wasPlaying) play.click(); wasPlaying = false; });
    update();
  }

  // ---------------------------------------------------------------- figure: where the timing gears are (one layout)
  Object.assign(PARTS, {
    crankGear3: ["Crankshaft gear", "On the front end of the crankshaft. It drives the rest of the gear train."],
    idlerGear3: ["Idler gear", "Sits between the crankshaft gear and the gears it drives, so they turn the same way as the crankshaft. It does not change their speed."],
    camGear3: ["Camshaft gear", "On the front end of the camshaft. Twice as many teeth as the crankshaft gear, so the camshaft turns once for every two crankshaft turns."],
    pumpGear3: ["Injection pump gear", "On the injection pump's drive shaft. It turns the pump at camshaft speed."],
    gearMark3: ["Timing marks", "Marks on meshing timing gears (one pair drawn per mesh). At assembly each pair is lined up so the camshaft and the pump are timed to the crankshaft."],
    pump3: ["Injection pump", "Raises fuel to injection pressure and sends it to each injector at the right moment. In this layout it is bolted to the side of the block and driven from the timing gears."],
    crankshaft3: ["Crankshaft", "Runs along the bottom of the block. Drawn as a plain shaft here: its crank throws are not shown."],
    camshaft3b: ["Camshaft", "Runs along one side of the block, with a lobe for each valve (lobes not drawn here)."],
    block3b: ["Cylinder block", "Drawn see-through so the shafts inside show."],
  });
  function gearFace(n, m, r0) {
    const rp = n * m / 2, ro = rp + m, rr = rp - 1.25 * m, p = 2 * Math.PI / n, out = [];
    for (let k = 0; k < n; k++) for (const [f, r] of [[-0.5, rr], [-0.28, rr], [-0.16, ro], [0.16, ro], [0.28, rr]]) {
      const a = k * p + f * p + deg(r0);
      out.push([r * Math.cos(a), r * Math.sin(a)]);
    }
    return out;
  }
  function timingGearsPlace(host) {
    host.classList.add("fig", "fig-place");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 680 520", role: "group", "aria-label": "Where the timing gears sit: on the front of the cylinder block, with the crankshaft, camshaft and injection pump shafts running back" }, box);
    // World: x from the front of the block toward the back, y to the engine's right seen from the front, z up.
    const O = [232, 300], K = 0.9;
    const P = (x, y, z) => [O[0] + K * 0.866 * (x + y), O[1] + K * (0.5 * (y - x) - z)];
    const G = name => part(name, svg);
    const M = 2.4, GX0 = -10;                         // gear module (drawing units); gears from x = -10 to the block face
    const gear = { crank: { n: 24, y: 0, z: -70, part: "crankGear3", text: "crankshaft gear", tone: "steel" } };
    const polar = (g, r, a) => ({ y: g.y + r * Math.cos(deg(a)), z: g.z + r * Math.sin(deg(a)) });
    gear.idler = Object.assign({ n: 30, part: "idlerGear3", text: "idler gear", tone: "al" }, polar(gear.crank, (24 + 30) * M / 2, 70));
    gear.cam = Object.assign({ n: 48, part: "camGear3", text: "camshaft gear", tone: "steel" }, polar(gear.idler, (30 + 48) * M / 2, 150));
    gear.pump = Object.assign({ n: 48, part: "pumpGear3", text: "injection pump gear", tone: "brg" }, polar(gear.idler, (30 + 48) * M / 2, 35));
    const ang = (a, b) => Math.atan2(b.z - a.z, b.y - a.y) * 180 / Math.PI;
    const pitch = g => 360 / g.n;
    gear.crank.r0 = ang(gear.crank, gear.idler);
    const frac = (g, psi) => ((((psi - g.r0) / pitch(g)) % 1) + 1) % 1;
    const mesh = (a, b) => { const be = ang(a, b); b.r0 = be + 180 - pitch(b) * (0.5 - frac(a, be)); };
    mesh(gear.crank, gear.idler); mesh(gear.idler, gear.cam); mesh(gear.idler, gear.pump);
    const BX = 260, BY0 = -125, BY1 = 70, BZ0 = -105, BZ1 = 110;
    const shaftX = (g, y, z, r, x0, x1, tone) => extrudeX((x, yy, zz) => P(-x, yy, zz), g, circ(r, 20).slice(0, -1).map(([a, b]) => [y + a, z + b]), -x1, -x0, tone, true);
    // shafts inside the block (drawn first, so the see-through block lies over them)
    const crankG = G("crankshaft3");
    shaftX(crankG, gear.crank.y, gear.crank.z, 13, 0, BX + 20, "steel");
    shaftX(G("camshaft3b"), gear.cam.y, gear.cam.z, 9, 0, BX + 10, "steel");
    // the block, see-through: hidden edges dashed, visible faces lightly filled
    const blk = G("block3b");
    const far = [BX, BY0, BZ0];
    for (const e of [[0, BY0, BZ0], [BX, BY1, BZ0], [BX, BY0, BZ1]]) {
      const a = P(...far), b = P(...e);
      el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: "var(--x-edge)", "stroke-width": 0.8, "stroke-dasharray": "4 3", opacity: 0.6 }, blk);
    }
    const face = (ps, extra) => poly(blk, ps.map(p => P(...p)), "var(--x-iron)", Object.assign({ "fill-opacity": 0.22, "stroke-width": 1 }, extra || {}));
    face([[BX, BY0, BZ1], [BX, BY1, BZ1], [0, BY1, BZ1], [0, BY0, BZ1]]);
    face([[0, BY1, BZ0], [BX, BY1, BZ0], [BX, BY1, BZ1], [0, BY1, BZ1]]);
    face([[0, BY0, BZ0], [0, BY1, BZ0], [0, BY1, BZ1], [0, BY0, BZ1]]);
    // injection pump on the right side of the block, its drive shaft and gear at the front
    const pump = G("pump3"), pc = gear.pump;
    const PX0 = 18, PX1 = 120, PY0 = pc.y - 25, PY1 = pc.y + 25, PZ0 = pc.z - 25, PZ1 = pc.z + 25;
    poly(pump, [[PX0, PY0, PZ1], [PX1, PY0, PZ1], [PX1, PY1, PZ1], [PX0, PY1, PZ1]].map(p => P(...p)), "var(--x-al)");
    poly(pump, [[PX0, PY1, PZ0], [PX1, PY1, PZ0], [PX1, PY1, PZ1], [PX0, PY1, PZ1]].map(p => P(...p)), "var(--x-al-side)");
    poly(pump, [[PX0, PY0, PZ0], [PX0, PY1, PZ0], [PX0, PY1, PZ1], [PX0, PY0, PZ1]].map(p => P(...p)), "var(--x-al)");
    shaftX(pump, pc.y, pc.z, 7, 0, PX0, "steel");
    // gears: back face, then front face; a hub on each
    for (const g of [gear.cam, gear.crank, gear.idler, gear.pump]) {
      g.grp = G(g.part);
      const f = gearFace(g.n, M, g.r0).map(([a, b]) => [g.y + a, g.z + b]);
      poly(g.grp, f.map(([y, z]) => P(0, y, z)), `var(--x-${g.tone}-side)`);
      poly(g.grp, f.map(([y, z]) => P(GX0, y, z)), `var(--x-${g.tone})`);
      poly(g.grp, circ(8, 20).map(([a, b]) => P(GX0, g.y + a, g.z + b)), "var(--x-hole)");
    }
    // the crankshaft's front end, through its gear
    const crankFront = G("crankshaft3");
    shaftX(crankFront, gear.crank.y, gear.crank.z, 9, GX0 - 16, GX0, "steel");
    // timing marks: a pair at each mesh, lined up
    const marks = G("gearMark3");
    const markAt = {};
    for (const [a, b] of [["crank", "idler"], ["idler", "cam"], ["idler", "pump"]]) {
      const ga = gear[a], gb = gear[b], be = ang(ga, gb);
      for (const [g, dir] of [[ga, be], [gb, be + 180]]) {
        const p = polar(g, g.n * M / 2 - 5, dir), q = P(GX0, p.y, p.z);
        el("circle", { cx: q[0], cy: q[1], r: 3.2, fill: "var(--brass)", stroke: "var(--ink)", "stroke-width": 0.7 }, marks);
        if (a === "crank" && g === ga) markAt.crank = q;
      }
    }
    const rim = (g, a) => { const p = polar(g, g.n * M / 2 - 10, a); return P(GX0, p.y, p.z); };
    const items = [
      { name: "camGear3", text: "camshaft gear", side: "L", at: () => rim(gear.cam, 200) },
      { name: "camshaft3b", text: "camshaft", side: "L", at: () => P(120, gear.cam.y - 9, gear.cam.z) },
      { name: "gearMark3", text: "timing marks", side: "L", at: () => markAt.crank },
      { name: "crankGear3", text: "crankshaft gear", side: "L", at: () => rim(gear.crank, 230) },
      { name: "idlerGear3", text: "idler gear", side: "R", at: () => rim(gear.idler, 20) },
      { name: "block3b", text: "cylinder block", side: "R", at: () => P(130, -40, BZ1) },
      { name: "pumpGear3", text: "injection pump gear", side: "R", at: () => rim(gear.pump, -60) },
      { name: "pump3", text: "injection pump", side: "R", at: () => P(100, PY1, pc.z) },
      { name: "crankshaft3", text: "crankshaft", side: "L", at: () => P(GX0 - 14, gear.crank.y - 8, gear.crank.z - 4) },
    ];
    labelColumns(svg, items, { LX: 120, RX: 505, gap: 24 })();
    fitHeight(svg);
    attachLabels(svg, box);
    partsKey(box, items.map(l => l.name));
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `<p class="fig-hint">Hover or tap a part or its label, or use the list under the drawing, to see what it is. The figure further down shows the same four gears face on.</p>`;
  }

  EF.register("valve-train", valveTrain3d);
  EF.register("timing-gears-place", timingGearsPlace);
})();
