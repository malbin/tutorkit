/* Figures for L04 (liners, rings and sealing). Uses FigureKit (figure-kit.js).
   cylinder-seals: one cylinder drawn in isometric projection with the near quarter cut away (head, head gasket, block,
     water jacket, liner, piston with two compression rings and one oil control ring, crankcase), three ways: wet liner
     (flange on a ledge at the top, liner seals near the bottom; TM 9-8000 Fig. 3-3, DOE ME-01 Fig. 5), dry liner, and a
     cylinder bored directly in the block. A second view pulls the parts apart along the cylinder axis, in the order they
     go together. Every part has an on-drawing label with a leader (top layer); the small parts are shown again,
     enlarged, in two flat close-ups (A: rings, grooves and lands; B: the bottom of the cylinder wall and, on a wet liner,
     the liner seals). Not to scale; no engine-specific dimensions.
   ring-gaps: an isometric piston with its rings; with the gaps lined up or offset, the leak path through them.
   side-thrust: the rod's push on the piston pin split into a part along the bore and a sideways part (predict first).
   oil-control: an animated close-up of the rings on the wall: the oil control ring scrapes oil off on the way down and
     it drains back through slots; the compression rings ride over the oil film on the way up, the oil ring's rails do not.
   ring-sealing: a close-up of the top compression ring in its groove. Cylinder pressure on top of the ring holds it on
     the lower side of the groove and pressure behind it adds to ring tension in pushing it out against the wall
     (Heywood pp. 14, 362, 730; TM Fig. 3-21). A side view at the gap shows the leak through the ring gap; at a given
     speed and load blowby grows in proportion to the smallest compression-ring gap area (Heywood p. 363, Fig. 8-30).
     Relative sizes only, no numbers.
   crank-slowly: "Crank it slowly", a one-press move beside worked example 1. Two identical worn cylinders compress the same
     air, at 2000 rpm and at 200 rpm (illustrative). The worked example's model: the same share of the air leaks away every
     millisecond, so the share lost is rate x time (not compounded). A compression stroke takes 15 ms and 150 ms; at an
     illustrative 1% per running stroke the bars end at 1% and 10%. Both shown 30 times slower (claim FIG-L04-C22). */
(function () {
  "use strict";
  const K = window.FigureKit;
  if (!K) return;
  const { el, h, part, attachLabels, partsKey, sliderCrank, oneMove } = K;
  const W = 360;
  const mx = (x, w) => W - x - w;                  // mirror a rect's x about the cylinder axis
  const pair = (g, x, y, w, ht, attrs) => {        // the same rect on both sides of the cylinder
    el("rect", Object.assign({ x, y, width: w, height: ht }, attrs), g);
    el("rect", Object.assign({ x: mx(x, w), y, width: w, height: ht }, attrs), g);
  };
  const MONO = { "font-family": "var(--mono)", fill: "var(--ink)" };
  // Labels with leaders, drawn last (top layer) so no part covers them. items: [name, [ax, ay], text, labelY?]; the labels
  // stack in a column at x = colX (side "right": text starts there; "left": text ends there), at least `gap` apart, unless
  // an item gives its own label height. The label groups are hidden from screen readers: the part itself is announced.
  function labelColumn(svg, parts, items, colX, side, gap, size, minY) {
    let last = (minY || 0) - gap;
    items.slice().sort((a, b) => a[1][1] - b[1][1]).forEach(([name, [ax, ay], text, ly]) => {
      const y = ly != null ? ly : Math.max(ay, last + gap);
      last = y;
      const lg = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg);
      el("circle", { cx: ax, cy: ay, r: 2.4, fill: "var(--ink)", stroke: "var(--panel)", "stroke-width": 1 }, lg);
      const lx = side === "right" ? colX - 4 : colX + 4;
      el("line", { x1: ax, y1: ay, x2: lx, y2: y, stroke: "var(--ink)", "stroke-width": 0.8, "stroke-dasharray": "2 2" }, lg);
      el("text", Object.assign({ x: colX, y: y + size * 0.35, "font-size": size, "text-anchor": side === "right" ? "start" : "end" }, MONO), lg).textContent = text;
    });
    return last;
  }
  // Hovering, focusing or tapping an entry of a parts key highlights that part in the given drawings.
  function linkKey(keyBox, names, svgs) {
    const mark = name => svgs.forEach(s => s.querySelectorAll("[data-part]").forEach(n => n.classList.toggle("fig-hot", n.dataset.part === name)));
    keyBox.querySelectorAll(".fig-key button").forEach((b, i) => {
      const on = () => mark(names[i]), off = () => mark(null);
      b.addEventListener("mouseenter", on); b.addEventListener("focus", on); b.addEventListener("click", on);
      b.addEventListener("mouseleave", off); b.addEventListener("blur", off);
    });
  }
  // A parts list folded away under its drawing (the parts are labelled on the drawing); its entries light up their part.
  function foldedKey(host, parts, names, svgs) {
    const d = h("details", { class: "fig-keybox", style: "margin-top:10px" });
    d.appendChild(h("summary", { style: "cursor:pointer;font-size:14px" }, `List of the ${names.length} parts, with what each does`));
    host.appendChild(d);
    partsKey(d, parts, names);
    linkKey(d, names, svgs);
    return d;
  }
  // Highlight for the isometric drawings: a part's faces turn one colour (a glow on every small face would smear).
  if (!document.getElementById("l04-iso-style")) {
    const st = document.createElement("style");
    st.id = "l04-iso-style";
    st.textContent = ".fig-iso polygon.fig-hot, .fig-iso path.fig-hot { filter: none; fill: var(--fuel) !important; stroke: var(--fuel) !important; }" +
      ".fig-iso path.fig-edge.fig-hot { fill: none !important; stroke: var(--ink) !important; }" +
      ".fig.fig-crank-slowly { grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); }" +   // the drawing larger beside its text
      "@media (max-width: 760px) { .fig.fig-crank-slowly { grid-template-columns: 1fr; } }";
    document.head.appendChild(st);
  }

  // ---- Isometric drawing of bodies of revolution about a vertical axis (world z up; the viewer looks down along
  // (1, 1, 1), so a point's depth toward the viewer is x + y + z). A body is built from annular sectors
  // {p: part, tone, r0, r1, z0, z1, a0, a1 (degrees round the axis)}. Each visible face is split into small facets,
  // and the facets are painted far to near. Bottom faces are never visible from above and are skipped.
  const RAD = Math.PI / 180;
  const darker = (c, pc) => `color-mix(in srgb, ${c} ${pc}%, #000)`;
  const TONES = { coolant: ["var(--gas-air)", darker("var(--gas-air)", 82), 0], gasket: ["var(--brass)", darker("var(--brass)", 75), 0],
    seal: ["var(--x-edge)", "var(--x-edge)", 0], ring: ["var(--ink)", darker("var(--ink)", 72), 0], oil: ["var(--fuel)", darker("var(--fuel)", 80), 0] };
  const toneOf = t => TONES[t] || [`var(--x-${t})`, `var(--x-${t}-side)`, 0];
  function isoFacets(elems) {
    const out = [];
    const W = (r, a, z) => [r * Math.cos(a * RAD), r * Math.sin(a * RAD), z];
    const steps = (lo, hi, max) => { const n = Math.max(1, Math.ceil((hi - lo) / max - 1e-9)); return Array.from({ length: n }, (_, i) => [lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n, i === 0, i === n - 1]); };
    for (const e of elems) {
      const a0 = e.a0 == null ? 90 : e.a0, a1 = e.a1 == null ? 360 : e.a1, full = a1 - a0 >= 360, hide = e.hide || "";
      const [lit, dark, shade] = toneOf(e.tone);
      // sides: index i is the edge from pts[i] to pts[i + 1]
      const add = (pts, fill, sh, edges) => out.push({ pts, fill, sh, edges, p: e.p, d: pts.reduce((s, q) => s + q[0] + q[1] + q[2], 0) / pts.length });
      // angle steps fall on whole multiples of 7.5 degrees, so neighbouring bodies share facet edges (no saw-tooth seams)
      const cuts = [a0]; for (let a = Math.floor(a0 / 7.5 + 1e-9) * 7.5 + 7.5; a < a1 - 1e-9; a += 7.5) cuts.push(a); cuts.push(a1);
      const A = cuts.slice(1).map((b, i) => [cuts[i], b, i === 0, i === cuts.length - 2]), Z = steps(e.z0, e.z1, 10), R = steps(e.r0, e.r1, e.rs || 10);
      if (!hide.includes("T")) for (const [aa, ab, af, al] of A) for (const [ra, rb, rf, rl] of R) {
        const ed = [];
        if (af && !full) ed.push(0); if (rl && !hide.includes("o")) ed.push(1); if (al && !full) ed.push(2); if (rf && e.r0 > 0 && !hide.includes("i")) ed.push(3);
        add([W(ra, aa, e.z1), W(rb, aa, e.z1), W(rb, ab, e.z1), W(ra, ab, e.z1)], lit, 0, ed);
      }
      for (const [r, sgn] of [[e.r1, 1], [e.r0, -1]]) {
        if (r <= 0) continue;
        const vis = a => sgn * (Math.cos(a * RAD) + Math.sin(a * RAD)) > 1e-9;
        A.forEach(([aa, ab, af, al], i) => {
          if (!vis((aa + ab) / 2)) return;
          const nb = j => (full || (j >= 0 && j < A.length)) && vis((A[(j + A.length) % A.length][0] + A[(j + A.length) % A.length][1]) / 2);
          const prevVis = nb(i - 1), nextVis = nb(i + 1);
          for (const [za, zb, zf, zl] of Z) {
            const ed = [];
            if (zf && !hide.includes("b")) ed.push(0); if (!nextVis) ed.push(1); if (zl && !hide.includes("t")) ed.push(2); if (!prevVis) ed.push(3);
            add([W(r, aa, za), W(r, ab, za), W(r, ab, zb), W(r, aa, zb)], dark, shade, ed);
          }
        });
      }
      if (!full) for (const [a, vis] of [[a0, Math.sin(a0 * RAD) - Math.cos(a0 * RAD)], [a1, Math.cos(a1 * RAD) - Math.sin(a1 * RAD)]]) {
        if (vis <= 1e-9) continue;
        for (const [ra, rb, rf, rl] of R) for (const [za, zb, zf, zl] of Z) {
          const ed = [];
          if (zf && !hide.includes("b")) ed.push(0); if (rl && !hide.includes("o")) ed.push(1); if (zl && !hide.includes("t")) ed.push(2); if (rf && !hide.includes("i")) ed.push(3);
          add([W(ra, a, za), W(rb, a, za), W(rb, a, zb), W(ra, a, zb)], e.cut || lit, 0, ed);
        }
      }
    }
    return out.sort((u, v) => u.d - v.d);
  }
  // Paints facets into g with projection P(x, y, z) -> [sx, sy]; each face carries data-part for hover and the parts key.
  function isoPaint(g, facets, P) {
    for (const f of facets) {
      const q = f.pts.map(w => P(w[0], w[1], w[2]));
      const pts = q.map(p => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
      el("polygon", { points: pts, fill: f.fill, stroke: f.fill, "stroke-width": 0.9, "stroke-linejoin": "round", "data-part": f.p, class: "fig-part" }, g);
      if (f.sh) el("polygon", { points: pts, fill: "#000", "fill-opacity": f.sh, "pointer-events": "none" }, g);
      if (f.edges.length) el("path", { d: f.edges.map(i => { const a = q[i], b = q[(i + 1) % q.length]; return `M${a[0].toFixed(1)} ${a[1].toFixed(1)}L${b[0].toFixed(1)} ${b[1].toFixed(1)}`; }).join(""),
        fill: "none", stroke: "var(--x-edge)", "stroke-width": 0.7, "stroke-linecap": "round", "data-part": f.p, class: "fig-part fig-edge" }, g);
    }
  }
  const isoProj = (ox, oy, k) => (x, y, z) => [ox + (x - y) * 0.866 * k, oy + ((x + y) * 0.5 - z) * k];

  const CPARTS = {
    head: ["Cylinder head", "Closes the top of the cylinder. Bolted down, it clamps the head gasket against the block (and, on a flanged liner, the liner's flange)."],
    headJacket: ["Water jacket in the head", "Coolant passages in the cylinder head. They join the block's water jacket through holes in the head gasket."],
    gasket: ["Head gasket", "Seals the head to the block. The ring around the cylinder opening holds in the combustion gas; its other holes seal the coolant (and oil) passages between block and head."],
    gas: ["Combustion gas", "Tens of bar at the end of compression and around a hundred bar or more once the fuel burns: then far above the coolant and crankcase pressures, so it pushes outward through any opening."],
    block: ["Cylinder block", "The main casting: it holds the cylinders, the coolant and oil passages, and the crankshaft bearings."],
    jacketWet: ["Water jacket (coolant)", "The coolant flows right against the outside of the wet liner, which forms the jacket's inner wall."],
    jacketDry: ["Water jacket (coolant)", "Coolant passages in the block. Block metal lies between the coolant and the cylinder."],
    wetLiner: ["Wet liner", "Forms the inner wall of the water jacket, so coolant touches it directly. Supported only near its top and bottom, so it is thicker than a dry liner."],
    flange: ["Liner flange", "Sits on a ledge in the block and is clamped by the head through the head gasket. How far its top stands above the block is a specification: the value and method come from the manual."],
    ledge: ["Ledge in the block", "A step round the top of the block's bore. The liner flange sits on it; the head, bolted down, clamps the flange onto it through the head gasket."],
    seals: ["Liner seals", "Seal rings near the bottom of a wet liner, between the liner and the block. They keep the coolant in the water jacket, so it cannot run down into the crankcase. Here they are drawn in grooves in the liner; where they sit on a given engine, how many there are, their type and how they are fitted come from its manual."],
    dryLiner: ["Dry liner", "Pressed into a full cylinder in the block and supported along its whole length. The coolant never touches it, so it can be thin; heat must cross from the liner into the block."],
    boredWall: ["Cylinder wall (bored in the block)", "No liner: the cylinder is machined straight into the block, and the block itself is the surface the rings wear against."],
    oilFilm: ["Oil film on the cylinder wall", "A thin film the rings and skirt ride on. Oil that gets above the rings into the combustion chamber burns there."],
    piston: ["Piston", "Gas pressure pushes on its top; the rings in its grooves seal the gap between piston and wall."],
    groove: ["Ring grooves", "Grooves cut around the piston. Each ring floats loosely in its groove, with a little room above, below and behind it."],
    lands: ["Ring lands", "The bands of piston metal between the ring grooves (and above the top ring)."],
    topRing: ["Top compression ring", "Seals the combustion gas. Gas pressure on its top and back holds it down in its groove and out against the wall."],
    secondRing: ["Second compression ring", "Holds back the gas that gets past the top ring, mostly through its gap."],
    oilRing: ["Oil control ring", "Scrapes extra oil off the wall on the way down; the oil drains through slots in the ring and groove back to the crankcase."],
    skirt: ["Piston skirt", "The part of the piston below the rings. It keeps the piston from rocking and carries the sideways push (side thrust) against the wall."],
    crankcase: ["Crankcase", "The space around the crankshaft, with the oil collected in the pan at the bottom. On a four-stroke engine it is vented, so it stays near atmospheric pressure. Blowby gas ends up here."],
    calloutA: ["Close-up A", "The rings, ring grooves and ring lands at this wall, enlarged in close-up A."],
    calloutB: ["Close-up B", "The bottom of the cylinder wall, enlarged in close-up B."],
  };
  const TYPES = {
    wet: { label: "Wet liner", liner: "wetLiner", jacket: "jacketWet", state: "Wet liner: the coolant flows against the liner's outside. The liner is held at the top by its flange, which the head clamps through the head gasket, and sealed near the bottom by the liner seals, which keep the coolant out of the crankcase." },
    dry: { label: "Dry liner", liner: "dryLiner", jacket: "jacketDry", state: "Dry liner: the block supports the liner along its whole length, and block metal separates it from the coolant. No liner seals are needed, but heat must cross from the liner into the block, so the fit must be tight." },
    bored: { label: "Bored in block", liner: "boredWall", jacket: "jacketDry", state: "Cylinder bored directly in the block: no liner and no liner joints. The block itself is the surface the rings wear against." },
  };
  const SHORT = { head: "cylinder head", headJacket: "water jacket (head)", gasket: "head gasket", gas: "combustion gas", block: "cylinder block",
    jacketWet: "water jacket (coolant)", jacketDry: "water jacket (coolant)", wetLiner: "wet liner", dryLiner: "dry liner", boredWall: "cylinder wall",
    flange: "liner flange", ledge: "ledge in the block", seals: "liner seals", oilFilm: "oil film", piston: "piston", skirt: "piston skirt",
    crankcase: "crankcase", calloutA: "A: rings (enlarged)", calloutB: "B: wall bottom (enlarged)", groove: "ring groove", lands: "ring land",
    topRing: "top compression ring", secondRing: "second compression ring", oilRing: "oil control ring" };

  // One cylinder as bodies of revolution (drawing units; z = 0 at the top of the block, the deck). Radii: bore 62, wet
  // liner 62-74 with its flange out to 86, water jacket out to 108, block outside 122. One coolant hole (r 92-100, at
  // 335-360 degrees) runs up through the deck, the head gasket and the bottom of the head, and the cut passes through it.
  // pulled: the parts are lifted along the axis in the order they go together; the piston is left out.
  function cylinderModel(type, pulled) {
    const E = [], wet = type === "wet", dry = type === "dry";
    const add = (p, tone, r0, r1, z0, z1, o) => E.push(Object.assign({ p, tone, r0, r1, z0, z1 }, o || {}));
    const jk = TYPES[type].jacket, ln = TYPES[type].liner;
    const L = pulled ? (wet ? 267 : dry ? 262 : 0) : 0, G = pulled ? L + 30 : 0, H = pulled ? G + 35 : 0;
    // a flat ring split round the coolant hole; the hole is coolant when assembled and open when pulled apart
    const holed = (p, tone, rIn, rOut, z0, z1, holePart) => {
      add(p, tone, rIn, 92, z0, z1, { hide: "o" }); add(p, tone, 92, 100, z0, z1, { a1: 335, hide: "io" }); add(p, tone, 100, rOut, z0, z1, { hide: "i" });
      if (!pulled) add(holePart, "coolant", 92, 100, z0, z1, { a0: 335 });
    };
    // cylinder block
    add("block", "iron", 108, 122, -270, 0);                                   // outer wall, down into the crankcase
    holed("block", "iron", wet ? 86 : dry ? 68 : 66, 108, -20, 0, jk);          // deck
    if (wet) add("ledge", "iron", 74, 86, -20, -14);                            // ledge under the liner flange
    else add("block", "iron", dry ? 68 : 66, 86, -240, -20);                    // block metal round the cylinder
    if (type === "bored") add("boredWall", "iron", 62, 66, -240, 0, { cut: "var(--x-iron-side)" });
    const jIn = wet ? 74 : 86;
    if (pulled && wet) {                                                       // the liner is out, so the jacket is open
      add(jk, "coolant", 105, 108, -200, -20, { hide: "T" });
      add(jk, "coolant", jIn, 105, -201, -200);
      add("block", "iron", jIn, 108, -240, -201);
    } else {
      add(jk, "coolant", jIn, 108, -200, -20);
      add("block", "iron", jIn, 108, -240, -200);                              // lower bore: takes the bottom of the liner
    }
    // liner
    if (wet) {
      add(ln, "rod", 62, 70, -245 + L, -14 + L, { hide: "o" });
      for (const [z0, z1] of [[-245, -232], [-224, -219], [-211, -14]]) add(ln, "rod", 70, 74, z0 + L, z1 + L, { hide: "i" });
      add("flange", "rod", 62, 86, -14 + L, L);
      for (const [z0, z1] of [[-231, -225], [-218, -212]]) add("seals", "seal", 70.5, 74, z0 + L, z1 + L);
    } else if (dry) add(ln, "rod", 62, 68, -240 + L, L);
    // head gasket: a steel ring round the cylinder opening, the rest of the gasket outside it
    add("gasket", "steel", 62, 70, G, G + 5);
    holed("gasket", "gasket", 70, 122, G, G + 5, jk);
    // cylinder head, with its own water jacket
    holed("head", "iron", 0, 122, H + 5, H + 20, "headJacket");
    add("head", "iron", 0, 80, H + 20, H + 50); add("headJacket", "coolant", 80, 108, H + 20, H + 50); add("head", "iron", 108, 122, H + 20, H + 50);
    add("head", "iron", 0, 122, H + 50, H + 65);
    // piston, two compression rings and an oil control ring (two rails), in the assembled view only
    if (!pulled) {
      add("piston", "al", 0, 53, -64, -40, { hide: "o" });
      add("piston", "al", 45, 53, -88, -64, { hide: "o" });
      for (const [z0, z1] of [[-50, -40], [-64, -56], [-78, -70]]) add("lands", "al", 53, 61, z0, z1, { hide: "i" });
      add("skirt", "al", 53, 61, -150, -88);
      const rg = { rs: 1 };                                               // facet edge at r 61, the lands' face
      add("topRing", "ring", 55, 62, -55.5, -50.5, rg); add("secondRing", "ring", 55, 62, -69.5, -64.5, rg);
      add("oilRing", "ring", 55, 62, -87.5, -85, rg); add("oilRing", "ring", 55, 58, -85, -81, rg); add("oilRing", "ring", 55, 62, -81, -78.5, rg);
    }
    return { E, L, G, H };
  }
  const STEPS = {
    wet: ["the liner seals go into their grooves on the liner", "the liner goes down into the block until its flange sits on the ledge", "the head gasket goes on the block", "the cylinder head goes on and is bolted down, clamping the flange through the gasket"],
    dry: ["the liner is pressed into the cylinder in the block", "the head gasket goes on the block", "the cylinder head goes on and is bolted down"],
    bored: ["the head gasket goes on the block", "the cylinder head goes on and is bolted down"],
  };

  function cylinderSeals(host) {
    host.classList.add("fig", "fig-seals");
    host.style.display = "block";                       // full width: the drawing and its close-ups sit side by side
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <div class="fig-controls" role="group" aria-label="Cylinder type">
        ${Object.keys(TYPES).map(k => `<button type="button" data-t="${k}">${TYPES[k].label}</button>`).join("")}
      </div>
      <div class="fig-controls" role="group" aria-label="View">
        <button type="button" data-v="0">Put together, cut open</button>
        <button type="button" data-v="1">Pulled apart</button>
      </div>
      <p class="fig-state" aria-live="polite" data-r="state"></p>`;
    const row = h("div", { style: "display:flex;flex-wrap:wrap;gap:12px 20px;align-items:flex-start;margin-top:12px" });
    host.appendChild(row);
    const box = h("div", { class: "fig-engine", style: "flex:1 1 430px;max-width:640px" });
    const box2 = h("div", { class: "fig-engine", style: "flex:1 1 430px;max-width:470px" });
    row.appendChild(box); row.appendChild(box2);
    const keyBox = h("div");
    host.appendChild(keyBox);
    const hint = h("p", { class: "fig-hint" }, "Hover or tap any part or label, or use the list above; a list entry lights up its part. Two compression rings and one oil control ring are drawn; diesels usually have 2 to 5 rings.");
    host.appendChild(hint);
    let type = "wet", pulled = false;

    function drawMain(t) {
      const wet = type === "wet";
      const svg = el("svg", { viewBox: "0 0 680 600", class: "fig-iso", role: "group", "aria-label": `One cylinder, ${t.label.toLowerCase()}, ${pulled ? "pulled apart along its axis in the order the parts go together" : "with the near quarter cut away"}, with labels` }, box);
      const M = cylinderModel(type, pulled), facets = isoFacets(M.E);
      // fit the drawing into x 16-366 (at most 1.2 x full size); the drawing's height sets the viewBox height
      let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      const P1 = isoProj(0, 0, 1);
      facets.forEach(f => f.pts.forEach(w => { const [x, y] = P1(...w); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }));
      const k = Math.min(1.2, 350 / (x1 - x0), 600 / (y1 - y0));
      const P = isoProj(16 + (350 - (x1 - x0) * k) / 2 - x0 * k, 24 - y0 * k, k);
      isoPaint(el("g", {}, svg), facets, P);
      const top = el("g", { "pointer-events": "none" }, svg);
      const items = [["head", [116, 0, 57 + M.H]], ["headJacket", [96, 0, 35 + M.H]], ["gasket", [114, 0, 2.5 + M.G]],
        [t.jacket, [wet ? 90 : 97, 0, -110]], ["block", [115, 0, -140]], ["crankcase", [30, 0, -262]]];
      if (type === "bored") items.push(["boredWall", [64, 0, -150]]);
      else items.push([t.liner, [wet ? 68 : 65, 0, -150 + M.L]]);
      if (wet) items.push(["flange", [pulled ? 80 : 67, 0, -7 + M.L]], ["ledge", [pulled ? 80 : 84, 0, pulled ? -17 : -18.5]], ["seals", [72, 0, -228 + M.L]]);
      if (!pulled) {
        items.push(["piston", [25, 0, -52]]);
        // close-up frames, drawn on the cut face: A round the rings at the wall, B round the bottom of the wall
        for (const [name, r0, r1, z0, z1] of [["calloutA", 44, 72, -94, -34], ["calloutB", 54, 114, -252, -190]]) {
          const g = part(CPARTS, name, svg);
          el("polygon", { points: [[r0, z0], [r1, z0], [r1, z1], [r0, z1]].map(([r, z]) => P(r, 0, z).map(v => v.toFixed(1)).join(",")).join(" "),
            fill: "transparent", stroke: "var(--brass)", "stroke-width": 1.5, "stroke-dasharray": "4 2" }, g);
          items.push([name, [r1, 0, name === "calloutA" ? (z0 + z1) / 2 : z1]]);
        }
      } else {
        // the cylinder axis the parts move along, and the order they go on in (numbers match the list beside the drawing)
        const a = P(0, 0, -240), b = P(0, 0, M.H + 80);
        el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: "var(--muted)", "stroke-width": 1, "stroke-dasharray": "10 4 2 4" }, top);
        const at = { wet: [[74, -228 + M.L], [74, -120 + M.L], [122, 2.5 + M.G], [122, 35 + M.H]], dry: [[68, -120 + M.L], [122, 2.5 + M.G], [122, 35 + M.H]],
          bored: [[122, 2.5 + M.G], [122, 35 + M.H]] }[type];
        at.forEach(([r, z], i) => {
          const q = P(-0.707 * r, 0.707 * r, z), x = q[0] - 18;
          el("circle", { cx: x, cy: q[1], r: 10, fill: "var(--panel)", stroke: "var(--brass)", "stroke-width": 1.5, "aria-hidden": "true" }, top);
          el("text", Object.assign({ x, y: q[1] + 4.5, "font-size": 13, "text-anchor": "middle", "aria-hidden": "true" }, MONO), top).textContent = i + 1;
        });
      }
      const lastY = labelColumn(svg, CPARTS, items.map(([n, w]) => [n, P(...w), SHORT[n]]), 396, "right", 23, 16, 18);
      svg.setAttribute("viewBox", `0 0 680 ${Math.ceil(Math.max((y1 - y0) * k + 48, lastY + 16))}`);
      attachLabels(svg, box, CPARTS);
      return svg;
    }

    function drawCloseups(t) {
      const svg = el("svg", { viewBox: "0 0 400 520", role: "group", "aria-label": "Close-ups: A, the rings, grooves and lands; B, the bottom of the cylinder wall" }, box2);
      const wet = type === "wet";
      const frame = (y, ht, title) => {
        el("rect", { x: 1, y, width: 398, height: ht, rx: 6, fill: "none", stroke: "var(--brass)", "stroke-width": 1.2, "stroke-dasharray": "5 3" }, svg);
        el("text", Object.assign({ x: 12, y: y + 20, "font-size": 14, "font-weight": 600 }, MONO), svg).textContent = title;
      };
      // A: rings at the right-hand wall, about five times larger
      frame(4, 252, "A. Rings, grooves and lands");
      const gas = part(CPARTS, "gas", svg);
      el("rect", { x: 200, y: 34, width: 96, height: 34, fill: "var(--gas-hot)" }, gas);
      const wallName = t.liner;
      const wall = part(CPARTS, wallName, svg);
      el("rect", { x: 300, y: 34, width: 36, height: 214, fill: wet || type === "dry" ? "var(--metal-dark)" : "var(--metal)" }, wall);
      const of = part(CPARTS, "oilFilm", svg);
      el("rect", { x: 296, y: 68, width: 4, height: 180, fill: "var(--fuel)" }, of);
      const pg = part(CPARTS, "piston", svg);
      el("path", { d: "M296 68 H210 L200 100 L210 140 L200 180 L210 220 L204 248 H296 Z", fill: "var(--metal)", stroke: "var(--metal-dark)" }, pg);
      const ld = part(CPARTS, "lands", svg);
      for (const [y, ht] of [[68, 22], [118, 22], [168, 18]]) el("rect", { x: 244, y, width: 52, height: ht, fill: "var(--metal)", stroke: "var(--metal-dark)", "stroke-width": 0.8 }, ld);
      const gr = part(CPARTS, "groove", svg);
      for (const [y, ht] of [[90, 28], [140, 28], [186, 40]]) el("rect", { x: 244, y, width: 52, height: ht, fill: "var(--bg)", stroke: "var(--metal-dark)", "stroke-width": 0.8 }, gr);
      el("rect", { x: 226, y: 203, width: 18, height: 6, fill: "var(--bg)" }, gr);           // drain hole behind the oil ring
      el("rect", { x: 248, y: 96, width: 52, height: 22, rx: 2, fill: "var(--ink)" }, part(CPARTS, "topRing", svg));
      el("rect", { x: 250, y: 146, width: 50, height: 22, rx: 2, fill: "var(--ink)" }, part(CPARTS, "secondRing", svg));
      const orr = part(CPARTS, "oilRing", svg);
      el("rect", { x: 250, y: 190, width: 50, height: 10, rx: 2, fill: "var(--ink)" }, orr);
      el("rect", { x: 250, y: 212, width: 50, height: 10, rx: 2, fill: "var(--ink)" }, orr);
      el("rect", { x: 262, y: 200, width: 26, height: 12, fill: "var(--bg)", stroke: "var(--ink)", "stroke-width": 1 }, orr);   // slot between the rails
      const sk = part(CPARTS, "skirt", svg);
      el("rect", { x: 208, y: 226, width: 88, height: 22, fill: "var(--metal)", stroke: "var(--metal-dark)", "stroke-width": 0.8 }, sk);
      labelColumn(svg, CPARTS, [["gas", [230, 50]], ["lands", [252, 129]], ["topRing", [262, 107]], ["groove", [272, 93]],
        ["secondRing", [262, 157]], ["oilRing", [262, 195]], [wallName, [318, 38]], ["oilFilm", [298, 80]], ["skirt", [230, 238]]]
        .map(([n, a]) => [n, a, SHORT[n]]), 186, "left", 21, 13, 40);
      // B: bottom of the right-hand wall
      frame(266, 250, wet ? "B. Liner seals" : "B. Bottom of the wall (no liner seals)");
      const B = 290;
      const jk = part(CPARTS, t.jacket, svg);
      el("rect", { x: wet ? 282 : 312, y: B, width: wet ? 70 : 40, height: wet ? 70 : 110, fill: "var(--gas-air)" }, jk);
      const blk = part(CPARTS, "block", svg);
      if (wet) {
        el("rect", { x: 282, y: B + 70, width: 70, height: 150, fill: "var(--metal)", stroke: "var(--metal-dark)" }, blk);
        el("rect", { x: 352, y: B, width: 40, height: 220, fill: "var(--metal)", stroke: "var(--metal-dark)" }, blk);
        el("rect", { x: 254, y: B, width: 28, height: 196, fill: "var(--metal-dark)" }, part(CPARTS, "wetLiner", svg));
        const sl = part(CPARTS, "seals", svg);
        for (const y of [B + 100, B + 140]) {
          el("rect", { x: 270, y: y - 9, width: 12, height: 18, fill: "var(--bg)" }, sl);           // groove in the liner
          el("circle", { cx: 280, cy: y, r: 9, fill: "var(--ink)" }, sl);
        }
      } else {
        el("rect", { x: type === "dry" ? 266 : 254, y: B, width: type === "dry" ? 46 : 58, height: 220, fill: "var(--metal)", stroke: "var(--metal-dark)" }, blk);
        el("rect", { x: 352, y: B, width: 40, height: 220, fill: "var(--metal)", stroke: "var(--metal-dark)" }, blk);
        el("rect", { x: 312, y: B + 110, width: 40, height: 110, fill: "var(--metal)", stroke: "var(--metal-dark)" }, blk);
        if (type === "dry") el("rect", { x: 254, y: B, width: 12, height: 196, fill: "var(--metal-dark)" }, part(CPARTS, "dryLiner", svg));
        else el("rect", { x: 250, y: B, width: 4, height: 220, fill: "var(--metal)", stroke: "var(--ink)", "stroke-width": 1 }, part(CPARTS, "boredWall", svg));
      }
      const cc = part(CPARTS, "crankcase", svg);
      el("rect", { x: 200, y: B + 196, width: wet ? 54 : 50, height: 24, fill: "var(--panel)", stroke: "var(--line)", "stroke-dasharray": "4 3" }, cc);
      const bItems = [[t.jacket, [wet ? 320 : 332, B + 30]], [t.liner, [type === "bored" ? 252 : 260, B + 60]], ["block", [370, B + 170]], ["crankcase", [226, B + 210]]];
      if (wet) bItems.push(["seals", [280, B + 100]]);
      labelColumn(svg, CPARTS, bItems.map(([n, a]) => [n, a, SHORT[n]]), 186, "left", 26, 13, B + 24);
      attachLabels(svg, box2, CPARTS);
      return svg;
    }

    function draw() {
      box.innerHTML = ""; box2.innerHTML = ""; keyBox.innerHTML = "";
      const t = TYPES[type], wet = type === "wet";
      const s1 = drawMain(t), s2 = drawCloseups(t);
      const names = ["head", "headJacket", "gasket", "gas", "block", t.jacket, t.liner].concat(wet ? ["ledge", "flange", "seals"] : [])
        .concat(["oilFilm", "piston", "lands", "groove", "topRing", "secondRing", "oilRing", "skirt", "crankcase"]);
      partsKey(keyBox, CPARTS, names);
      linkKey(keyBox, names, [s1, s2]);
      side.querySelector('[data-r="state"]').textContent = pulled
        ? "Pulled apart along the cylinder axis, in the order the parts go together: " + STEPS[type].map((s, i) => `(${i + 1}) ${s}`).join("; ") +
          ". The piston is left out, and so is when the pistons and rods go in. This engine's steps" + (wet ? ", what the seals are fitted with" : "") + " and the checks to make before the head goes on come from its manual."
        : t.state;
      side.querySelectorAll("[data-t]").forEach(b => { b.classList.toggle("primary", b.dataset.t === type); b.setAttribute("aria-pressed", b.dataset.t === type); });
      side.querySelectorAll("[data-v]").forEach(b => { b.classList.toggle("primary", +b.dataset.v === +pulled); b.setAttribute("aria-pressed", +b.dataset.v === +pulled); });
    }
    side.querySelectorAll("[data-t]").forEach(b => b.addEventListener("click", () => { type = b.dataset.t; draw(); }));
    side.querySelectorAll("[data-v]").forEach(b => b.addEventListener("click", () => { pulled = b.dataset.v === "1"; draw(); }));
    draw();
  }

  const RPARTS = {
    wall: ["Cylinder wall (liner)", "The surface the ring presses against, with a thin oil film on it."],
    gas: ["Combustion gas", "Its pressure reaches the top of the ring and, through the small clearances, the space behind it."],
    piston: ["Piston", "Cut away: only the edge near the wall is drawn."],
    land: ["Ring lands", "Piston metal above and between the ring grooves. The clearance between land and wall is drawn far wider than real."],
    groove: ["Top ring groove", "The ring floats in it, with room above and behind. As cylinder pressure rises, the space behind the ring fills with gas at nearly cylinder pressure."],
    ring: ["Top compression ring", "Held down on the lower side of its groove by the gas on top, and out against the wall by ring tension plus the gas behind it."],
    push: ["Gas push", "Gas on top pushes the ring down onto the groove; gas behind it pushes it out against the wall. Both grow with cylinder pressure (arrow thickness is relative)."],
    tension: ["Ring tension", "The ring's own springiness. It holds the ring lightly against the wall even with no gas pressure, and stays the same as pressure rises."],
    interRing: ["Space between the rings", "Gas that got past the top ring, much lower in pressure than the cylinder."],
    secondRing: ["Second compression ring", "Holds back what gets past the top ring."],
    gapView: ["Top ring seen from the side, at its gap", "The same top ring, looked at from inside the cylinder where its ends meet. With the ring sealed on its groove and on the wall, this gap is the main way through for the gas."],
    leak: ["Blowby through the gap", "Gas leaking through the ring gap toward the crankcase. At a given speed and load, blowby grows in proportion to the smallest compression-ring gap area."],
  };
  const RSHORT = { ring: "top compression ring", groove: "ring groove", land: "ring lands", push: "gas push", tension: "ring tension",
    interRing: "space between the rings", secondRing: "second compression ring", wall: "cylinder wall, oil film", piston: "piston (cut away)", gas: "combustion gas",
    gapView: "ring gap", leak: "blowby through the gap" };

  function ringSealing(host) {
    host.classList.add("fig", "fig-ring");
    host.style.display = "block";                       // full width: the drawing on top, its controls below
    const box = h("div", { class: "fig-engine", style: "max-width:680px" });
    host.appendChild(box);
    // Layout: labels for the parts at the wall on the left (x <= 208), the cross-section in the middle (shifted right by
    // CS), labels for the piston side on the right (x >= 454), and the side view at the gap below the cross-section.
    const CS = 216, SV = [11, 340];
    const svg = el("svg", { viewBox: "0 0 624 510", role: "group", "aria-label": "Close-up of the top compression ring in its groove, with the gas pushes and ring tension on it, and a side view of the same ring at its gap" }, box);
    const cs = el("g", { transform: `translate(${CS} 0)` }, svg);
    const gasG = part(RPARTS, "gas", cs);
    el("rect", { x: 30, y: 6, width: 196, height: 106, fill: "var(--gas-hot)" }, gasG);
    el("rect", { x: 30, y: 112, width: 10, height: 38, fill: "var(--gas-hot)" }, gasG);    // clearance beside the top land
    const wall = part(RPARTS, "wall", cs);
    el("rect", { x: 4, y: 6, width: 24, height: 318, fill: "var(--metal-dark)" }, wall);
    el("rect", { x: 28, y: 6, width: 2, height: 318, fill: "var(--fuel)" }, wall);
    const pg = part(RPARTS, "piston", cs);
    el("path", { d: "M40 112 H226 L214 150 L226 190 L214 230 L226 270 L214 324 H40 Z", fill: "var(--metal)", stroke: "var(--metal-dark)" }, pg);
    const inter = part(RPARTS, "interRing", cs);
    el("rect", { x: 30, y: 196, width: 10, height: 50, fill: "var(--gas-hot)", "fill-opacity": 0.35 }, inter);
    el("rect", { x: 40, y: 240, width: 70, height: 36, fill: "var(--gas-hot)", "fill-opacity": 0.35 }, inter);
    const land = part(RPARTS, "land", cs);
    el("rect", { x: 40, y: 112, width: 120, height: 38, fill: "var(--metal)" }, land);
    el("rect", { x: 40, y: 196, width: 120, height: 44, fill: "var(--metal)" }, land);
    const gr = part(RPARTS, "groove", cs);
    el("rect", { x: 40, y: 150, width: 82, height: 46, fill: "var(--bg)" }, gr);
    const grGas = el("rect", { x: 40, y: 150, width: 82, height: 46, fill: "var(--gas-hot)" }, gr);
    const r2 = part(RPARTS, "secondRing", cs);
    el("rect", { x: 30, y: 246, width: 64, height: 30, rx: 2, fill: "var(--ink)" }, r2);
    const ringG = part(RPARTS, "ring", cs);
    const ring = el("rect", { x: 30, width: 70, height: 34, rx: 2, fill: "var(--ink)" }, ringG);
    const pushG = part(RPARTS, "push", cs);
    const tenG = part(RPARTS, "tension", cs);
    const ten = el("path", { fill: "var(--brass)", stroke: "var(--brass)", "stroke-width": 3 }, tenG);
    // side view of the same ring at its gap, below the cross-section
    const sv = el("g", { transform: `translate(${SV[0]} ${SV[1]})` }, svg);
    el("text", Object.assign({ x: 320, y: 15, "font-size": 15, "text-anchor": "middle" }, MONO), sv).textContent = "Side view of the same top ring,";
    el("text", Object.assign({ x: 320, y: 34, "font-size": 15, "text-anchor": "middle" }, MONO), sv).textContent = "at its gap";
    const gv = part(RPARTS, "gapView", sv);
    el("rect", { x: 250, y: 40, width: 140, height: 50, fill: "var(--gas-hot)" }, gv);
    const gvL = el("rect", { y: 90, height: 26, fill: "var(--ink)" }, gv);
    const gvR = el("rect", { y: 90, height: 26, fill: "var(--ink)" }, gv);
    el("rect", { x: 250, y: 116, width: 140, height: 40, fill: "var(--gas-hot)", "fill-opacity": 0.35 }, gv);
    el("rect", { x: 250, y: 40, width: 140, height: 116, fill: "none", stroke: "var(--line)" }, gv);
    const leakG = part(RPARTS, "leak", sv);
    const leak = el("path", { fill: "var(--exhaust)", stroke: "var(--ink)", "stroke-width": 0.8 }, leakG);
    let labelsG = null;
    attachLabels(svg, box, RPARTS);
    const keyNames = ["gas", "ring", "groove", "push", "tension", "land", "interRing", "secondRing", "wall", "piston", "gapView", "leak"];

    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <label class="fig-speed">Cylinder pressure, from the start of compression to its peak just after TDC <input type="range" min="0" max="100" value="80" data-a="p"></label>
      <div class="fig-controls" role="group" aria-label="Ring gaps">
        <span class="fig-hint" style="margin:0">Ring gaps:</span>
        <button type="button" data-g="1">As new</button>
        <button type="button" data-g="2">Worn rings (each gap 2 × the area)</button>
      </div>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <p class="fig-hint">Arrow thickness is relative, not to scale. Only the high-pressure part of the cycle is shown.</p>`;
    foldedKey(host, RPARTS, keyNames, [svg]);
    const slider = side.querySelector('[data-a="p"]');
    let p = 0.8, gap = 1;
    const arrow = (x1, y1, x2, y2, w) => {            // a filled arrow from (x1,y1) to (x2,y2)
      const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, hl = Math.min(8, L * 0.6), hw = w + 3;
      const bx = x2 - ux * hl, by = y2 - uy * hl, nx = -uy, ny = ux;
      return `M${x1 + nx * w / 2} ${y1 + ny * w / 2} L${bx + nx * w / 2} ${by + ny * w / 2} L${bx + nx * hw} ${by + ny * hw} L${x2} ${y2} ` +
        `L${bx - nx * hw} ${by - ny * hw} L${bx - nx * w / 2} ${by - ny * w / 2} L${x1 - nx * w / 2} ${y1 - ny * w / 2} Z`;
    };
    function update() {
      const loaded = p >= 0.15;
      const top = loaded ? 162 : 156;                 // ring sits on the groove's lower side once the gas loads it
      ring.setAttribute("y", top);
      grGas.setAttribute("fill-opacity", (0.15 + 0.85 * p).toFixed(2));   // gas above and behind the ring fades with pressure
      pushG.innerHTML = "";
      if (loaded) {                                   // arrows stay inside the gas-filled clearances; their width shows the push
        const w = 1.2 + 3.3 * p;
        const pa = { fill: "var(--exhaust)", stroke: "var(--ink)", "stroke-width": 0.8 };   // ink outline: contrast with the gas fill
        for (const x of [48, 66, 84]) el("path", Object.assign({ d: arrow(x, 151, x, top - 0.5, w) }, pa), pushG);
        for (const y of [top + 9, top + 25]) el("path", Object.assign({ d: arrow(121, y, 100.5, y, w) }, pa), pushG);
      }
      ten.setAttribute("d", arrow(70, top + 17, 46, top + 17, 2));
      // side view: gap width x2 for worn rings; leak arrow width proportional to gap x pressure (exactly x2)
      const gw = 6 * gap, cx = 320;
      gvL.setAttribute("x", 250); gvL.setAttribute("width", cx - gw / 2 - 250);
      gvR.setAttribute("x", cx + gw / 2); gvR.setAttribute("width", 390 - cx - gw / 2);
      const lw = 5 * gap * p;
      leak.setAttribute("d", p > 0.03 ? arrow(cx, 68, cx, 150, lw) : "");
      // labels (top layer), redrawn because the ring moves
      if (labelsG) labelsG.remove();
      labelsG = el("g", {}, svg);
      // anchors in cross-section units, shifted by CS; the wall side is labelled on the left, the piston side on the right,
      // and each column keeps its labels in the same order as their anchors, so no leaders cross
      const at = (n, x, y) => [n, [x + CS, y], RSHORT[n]];
      labelColumn(labelsG, RPARTS, [at("ring", 36, top + 8), at("tension", 54, top + 17), at("interRing", 35, 222),
        at("secondRing", 56, 262), at("wall", 16, 300)], 210, "left", 21, 15, 0);
      labelColumn(labelsG, RPARTS, [at("gas", 164, 60), at("land", 134, 131), at("groove", 112, 155)]
        .concat(loaded ? [at("push", 110, top + 25)] : []).concat([at("piston", 178, 290)]), 454, "right", 21, 15, 0);
      const g0 = SV[0] + cx, gy = SV[1];
      labelColumn(labelsG, RPARTS, [["gapView", [g0 + gw / 2 + 1, gy + 92], RSHORT.gapView, gy + 70],
        ["leak", [g0, gy + 150], RSHORT.leak, gy + 150]], 418, "right", 16, 15, 0);
      side.querySelectorAll("[data-g]").forEach(b => { b.classList.toggle("primary", +b.dataset.g === gap); b.setAttribute("aria-pressed", +b.dataset.g === gap); });
      side.querySelector('[data-r="state"]').textContent = !loaded
        ? "Low pressure: ring tension holds the ring lightly against the wall. Where it sits in its groove is then set by other forces (friction and the piston's motion), not shown here."
        : "Gas on top holds the ring down on the lower side of its groove; gas behind it adds to ring tension in pushing it out against the wall. Both pushes grow with pressure, so the seal tightens as pressure rises. The way left for the gas is the ring gap. At a given speed and load, blowby grows in proportion to the smallest compression-ring gap area: "
          + (gap === 1 ? "with new rings, a small leak." : "with every compression ring's gap twice the area, about twice the leak at the same speed and load.");
      slider.value = Math.round(p * 100);
    }
    slider.addEventListener("input", () => { p = +slider.value / 100; update(); });
    side.querySelectorAll("[data-g]").forEach(b => b.addEventListener("click", () => { gap = +b.dataset.g; update(); }));
    update();
  }

  // ---- ring-gaps: a whole piston (not cut) with its rings, drawn in the same isometric projection, and one ring off the
  // piston. Units: piston radius 90, height 150. Gap positions are illustrative: the manual gives this engine's.
  const GPARTS = {
    piston: ["Piston", "Gas pressure pushes on its top; its rings seal the narrow space between the piston and the cylinder wall (the wall is left out here)."],
    topRing: ["Top compression ring", "Seals the combustion gas. Its gap is the main way past it for the gas."],
    secondRing: ["Second compression ring", "Holds back the gas that gets past the top ring, most of it through the top ring's gap."],
    oilRing: ["Oil control ring", "Two scraping rails with slots between them; it scrapes oil off the wall, and the oil drains back through the slots."],
    groove: ["Ring groove", "The groove each ring sits in. Where the ring is split, you see into the groove."],
    land: ["Ring land", "A band of piston metal between two ring grooves. Gas that gets through the top ring's gap fills the narrow space between the wall and the land just below the top ring, the one this label points to."],
    skirt: ["Piston skirt", "The part of the piston below the rings. It keeps the piston from rocking and carries the sideways push against the wall."],
    pin: ["Piston pin", "Joins the piston to the connecting rod; it fits through the hole in the side of the piston."],
    freeRing: ["A compression ring off the piston", "A ring is split at one place. The split lets it be fitted over the piston and leaves room for it to grow when hot."],
    gap: ["Ring gap", "The split in the ring. It goes right through the ring, so it is always open: gas gets through whenever the pressures on its two sides differ."],
    path: ["Leak path through the gaps (blowby)", "Gas that gets through the top ring's gap fills the narrow space between the rings, then leaves through the second ring's gap. With the gaps offset it has to travel round the piston first."],
  };
  const GSHORT = { piston: "piston", topRing: "top compression ring", secondRing: "second compression ring", oilRing: "oil control ring",
    groove: "ring groove", land: "ring land", skirt: "piston skirt", pin: "piston pin", freeRing: "a ring off the piston", gap: "ring gap", path: "blowby path" };
  // a ring with its gap centred at angle g (degrees), as one annular sector
  const ringAt = (p, r0, r1, z0, z1, g, half) => ({ p, tone: "ring", r0, r1, z0, z1, a0: g + half, a1: g + 360 - half, rs: 3 });
  // a filled arrow along a polyline of screen points, head at the end
  function arrowPath(pts, w) {
    const n = pts.length, [x1, y1] = pts[n - 2], [x2, y2] = pts[n - 1], L = Math.hypot(x2 - x1, y2 - y1) || 1, ux = (x2 - x1) / L, uy = (y2 - y1) / L;
    const hl = 9, hw = w + 3.5, bx = x2 - ux * hl, by = y2 - uy * hl;
    const line = pts.slice(0, -1).concat([[bx, by]]).map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join("");
    return { line, head: `M${x2.toFixed(1)} ${y2.toFixed(1)}L${(bx - uy * hw).toFixed(1)} ${(by + ux * hw).toFixed(1)}L${(bx + uy * hw).toFixed(1)} ${(by - ux * hw).toFixed(1)}Z` };
  }

  function ringGaps(host) {
    host.classList.add("fig", "fig-gaps");
    host.style.display = "block";
    const box = h("div", { class: "fig-engine", style: "max-width:680px" });
    host.appendChild(box);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <div class="fig-controls" role="group" aria-label="Ring gaps">
        <button type="button" data-g="0">Gaps lined up</button>
        <button type="button" data-g="1">Gaps offset</button>
      </div>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <p class="fig-hint">Hover or tap a part or label, or use the list below. The cylinder wall is left out so the rings can be seen; the gas moves in the narrow space between the piston and the wall.</p>`;
    const keyNames = ["piston", "topRing", "secondRing", "oilRing", "groove", "land", "skirt", "pin", "freeRing", "gap", "path"];
    let offset = true;
    const svg = el("svg", { viewBox: "0 0 680 430", class: "fig-iso", role: "group" }, box);
    attachLabels(svg, box, GPARTS);
    const G1 = 0, HALF = 4;                                       // top ring gap angle; half the gap's angular width
    function draw() {
      svg.querySelectorAll(":scope > g").forEach(n => n.remove());
      svg.setAttribute("aria-label", `A piston with its rings, ring gaps ${offset ? "offset" : "lined up"}, and the gas path through the gaps`);
      const g2 = offset ? 100 : G1;
      const E = [];
      const add = (p, tone, r0, r1, z0, z1, o) => E.push(Object.assign({ p, tone, r0, r1, z0, z1, a0: 0, a1: 360 }, o || {}));
      add("piston", "al", 0, 82, 0, 150, { hide: "o" });
      add("piston", "al", 82, 90, 138, 150, { hide: "i" });                    // the land above the top ring
      add("land", "al", 82, 90, 116, 130, { hide: "i" });
      add("land", "al", 82, 90, 94, 108, { hide: "i" });
      add("skirt", "al", 82, 90, 0, 82, { hide: "i" });
      E.push(ringAt("topRing", 84, 93, 130.5, 137.5, G1, HALF), ringAt("secondRing", 84, 93, 108.5, 115.5, g2, HALF));
      // oil control ring: two rails with slotted metal between them; its gap is round the back (230 degrees)
      E.push(ringAt("oilRing", 84, 93, 91.5, 93.5, 230, HALF), ringAt("oilRing", 84, 93, 82.5, 84.5, 230, HALF));
      for (let a = 234; a < 226 + 360; a += 18) E.push({ p: "oilRing", tone: "ring", r0: 84, r1: 89, z0: 84.5, z1: 91.5, a0: a, a1: Math.min(a + 11, 226 + 360), rs: 3 });
      const P = isoProj(290, 330, 1);
      isoPaint(el("g", {}, svg), isoFacets(E), P);
      // grooves show where a ring is split: mark the groove part on the groove bottom inside each gap
      const W = (r, a, z) => P(r * Math.cos(a * RAD), r * Math.sin(a * RAD), z);
      const grooveG = part(GPARTS, "groove", svg);
      for (const [g, z0, z1] of [[G1, 130, 138], [g2, 108, 116]]) {
        const q = [W(82.2, g - HALF, z0), W(82.2, g + HALF, z0), W(82.2, g + HALF, z1), W(82.2, g - HALF, z1)];
        el("polygon", { points: q.map(p => p.map(v => v.toFixed(1)).join(",")).join(" "), fill: "var(--x-hole)", stroke: "var(--x-edge)", "stroke-width": 0.6 }, grooveG);
      }
      // piston pin end in its hole in the side of the piston (pin axis across the piston, along y)
      const circleY = (r, y, z0) => Array.from({ length: 25 }, (_, i) => P(r * Math.cos(i * 15 * RAD), y, z0 + r * Math.sin(i * 15 * RAD)));
      const pinG = part(GPARTS, "pin", svg);
      el("polygon", { points: circleY(15, 91, 42).map(p => p.map(v => v.toFixed(1)).join(",")).join(" "), fill: "var(--x-hole)", stroke: "var(--x-edge)", "stroke-width": 0.7 }, pinG);
      el("polygon", { points: circleY(11, 91, 42).map(p => p.map(v => v.toFixed(1)).join(",")).join(" "), fill: "var(--x-steel)", stroke: "var(--x-edge)", "stroke-width": 0.7 }, pinG);
      // the gas path, just outside the rings, in the narrow space between the piston and the wall
      const pathG = part(GPARTS, "path", svg);
      const rg = 97, zMid = 123, pts = [W(rg, G1, 168), W(rg, G1, zMid)];
      if (offset) for (let a = G1 + 6; a < g2; a += 6) pts.push(W(rg, a, zMid));
      pts.push(W(rg, g2, zMid), W(rg, g2, 100));
      const ap = arrowPath(pts, 3);
      el("path", { d: ap.line, fill: "none", stroke: "var(--exhaust)", "stroke-width": 3.2, "stroke-linejoin": "round" }, pathG);
      el("path", { d: ap.head, fill: "var(--exhaust)", stroke: "var(--ink)", "stroke-width": 0.6 }, pathG);
      // one ring off the piston, smaller, at the top right: the gap goes right through it
      const Pf = isoProj(588, 58, 0.62);
      isoPaint(el("g", {}, svg), isoFacets([ringAt("freeRing", 84, 93, 0, 7, 45, 5)]), Pf);
      const gapG = part(GPARTS, "gap", svg);
      const Wf = (r, a, z) => Pf(r * Math.cos(a * RAD), r * Math.sin(a * RAD), z);
      el("polygon", { points: [Wf(83, 40, 0), Wf(93, 40, 0), Wf(93, 50, 0), Wf(83, 50, 0)].map(p => p.map(v => v.toFixed(1)).join(",")).join(" "), fill: "transparent" }, gapG);
      // labels: piston parts on the right (anchors on the right-hand side of the piston); the groove, pin and path on the left
      const right = [["topRing", W(93, -25, 136)], ["secondRing", W(93, -25, 110)], ["land", W(90, -25, 123)], ["oilRing", W(93, -25, 88)], ["skirt", W(90, -25, 40)]];
      // the ring off the piston: its two labels sit to its left
      labelColumn(svg, GPARTS, [["freeRing", Wf(93, 150, 3.5), GSHORT.freeRing], ["gap", Wf(93, 45, 3.5), GSHORT.gap]], 505, "left", 22, 16, 0);
      const left = [["groove", W(82.5, g2, 112)], ["path", offset ? W(rg, 60, zMid) : W(rg, G1, 150)], ["pin", P(0, 91, 42)], ["piston", W(45, 200, 150)]];
      labelColumn(svg, GPARTS, right.map(([n, a]) => [n, a, GSHORT[n]]), 452, "right", 22, 16, 16);
      labelColumn(svg, GPARTS, left.map(([n, a]) => [n, a, GSHORT[n]]), 150, "left", 22, 16, 16);
      side.querySelectorAll("[data-g]").forEach(b => { b.classList.toggle("primary", +b.dataset.g === +offset); b.setAttribute("aria-pressed", +b.dataset.g === +offset); });
      side.querySelector('[data-r="state"]').textContent = offset
        ? "Gaps offset: gas that gets through the top ring's gap fills the narrow space between the rings, and has to travel round the piston to reach the second ring's gap before it can leak on toward the crankcase. That is why the gaps are not lined up. Where each gap goes comes from the manual."
        : "Gaps lined up: gas that gets through the top ring's gap goes almost straight on through the second ring's gap, on toward the crankcase.";
    }
    foldedKey(host, GPARTS, keyNames, [svg]);
    side.querySelectorAll("[data-g]").forEach(b => b.addEventListener("click", () => { offset = b.dataset.g === "1"; draw(); }));
    draw();
  }

  // ---- side-thrust: front view of piston, rod and crank. The rod pushes on the piston pin along its own line; that push
  // splits into a part along the bore and a sideways part, and the skirt passes the sideways part to the wall (side
  // thrust). Geometry from FigureKit.sliderCrank with an illustrative rod length of 3.5 crank radii. The learner says which
  // wall first; the arrows show only after that, and hide again when the crankpin crosses to the other side.
  const TPARTS = {
    piston: ["Piston", "Drawn as a plain block. Gas pressure on its top pushes it down onto the rod."],
    skirt: ["Piston skirt", "The part of the piston below the rings. It carries the sideways push against the wall."],
    pin: ["Piston pin", "The rod pushes on the piston through this pin, along the rod's own line."],
    rod: ["Connecting rod", "Leans to one side or the other except at TDC and BDC, so its push on the pin is not straight along the bore."],
    crankpin: ["Crankpin", "The offset journal the rod's lower end turns on. Here it goes round clockwise."],
    crank: ["Crank (crank throw)", "Turns about the crankshaft center line; clockwise as drawn, viewed from the front."],
    wallL: ["Cylinder wall (liner), left side", "The piston slides against it. It pushes back on the piston as hard as the piston presses on it."],
    wallR: ["Cylinder wall (liner), right side", "The piston slides against it. It pushes back on the piston as hard as the piston presses on it."],
    turn: ["Direction the crank turns", "Clockwise, viewed from the front of the engine."],
    push: ["Rod's push on the piston pin", "Along the rod's line, from the crankpin toward the pin, while the rod is pushing (as when gas pressure pushes the piston down)."],
    along: ["Part along the bore", "The part of the rod's push that acts straight along the cylinder, against the gas pressure on the piston."],
    sideways: ["Sideways part", "The part of the rod's push across the bore. It grows with the rod's lean and with the push itself; it is zero at TDC and BDC."],
    thrust: ["Side thrust", "The skirt passes the sideways part to the wall: the piston presses on that side of the cylinder."],
  };
  const TSHORT = { piston: "piston", skirt: "piston skirt", pin: "piston pin", rod: "connecting rod", crankpin: "crankpin", crank: "crank throw",
    wallL: "cylinder wall (left)", wallR: "cylinder wall (right)", turn: "crank turns clockwise", push: "rod's push on the pin",
    along: "part along the bore", sideways: "sideways part", thrust: "side thrust" };

  function sideThrust(host) {
    host.classList.add("fig", "fig-thrust");
    host.style.display = "block";
    const box = h("div", { class: "fig-engine", style: "max-width:680px" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 680 560", role: "group", "aria-label": "Front view of a piston, connecting rod and crank, with the rod's push on the piston pin split into a part along the bore and a sideways part" }, box);
    attachLabels(svg, box, TPARTS);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <label class="fig-speed">Turn the crank (clockwise, viewed from the front) <input type="range" min="0" max="359" value="50" data-a="th"></label>
      <p class="fig-state" aria-live="polite" data-r="ask"></p>
      <div class="fig-controls" role="group" aria-label="Your prediction">
        <button type="button" data-p="L">Left wall</button>
        <button type="button" data-p="R">Right wall</button>
      </div>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <p class="fig-hint">Friction and the piston's own inertia are left out, and the rod is drawn pushing. Where the rod pulls instead, every arrow reverses.</p>`;
    const keyBox = h("div");
    host.appendChild(keyBox);
    const keyNames = ["piston", "skirt", "pin", "rod", "crankpin", "crank", "wallL", "wallR", "turn", "push", "along", "sideways", "thrust"];
    partsKey(keyBox, TPARTS, keyNames);
    linkKey(keyBox, keyNames, [svg]);
    const O = { x: 300, y: 450 }, A = 56, R = 3.5, BL = 230, BR = 370;        // crank center, crank radius, rod ratio, bore faces
    const slider = side.querySelector('[data-a="th"]');
    let th = 50, revealed = false, sideNow = 0, guess = null;
    const arrowD = (x1, y1, x2, y2, w) => arrowPath([[x1, y1], [x2, y2]], w);
    function draw() {
      svg.querySelectorAll(":scope > g").forEach(n => n.remove());
      const k = sliderCrank(th, A, R);
      const pin = { x: O.x, y: O.y - k.s }, cp = { x: O.x + k.cx, y: O.y - k.cy };
      const pTop = pin.y - 52, pBot = pin.y + 58;
      // walls
      for (const [n, x] of [["wallL", BL - 18], ["wallR", BR]]) el("rect", { x, y: 30, width: 18, height: 360, fill: "var(--metal-dark)" }, part(TPARTS, n, svg));
      // crank circle, crank throw, rotation arrow
      el("circle", { cx: O.x, cy: O.y, r: A, fill: "none", stroke: "var(--line)", "stroke-dasharray": "3 4" }, svg);
      const turn = part(TPARTS, "turn", svg);
      const arc = [];
      for (let a = 120; a <= 190; a += 5) arc.push([O.x + (A + 28) * Math.sin(a * RAD), O.y - (A + 28) * Math.cos(a * RAD)]);
      const ta = arrowPath(arc, 2);
      el("path", { d: ta.line, fill: "none", stroke: "var(--muted)", "stroke-width": 2 }, turn);
      el("path", { d: ta.head, fill: "var(--muted)" }, turn);
      el("line", { x1: O.x, y1: O.y, x2: cp.x, y2: cp.y, stroke: "var(--metal)", "stroke-width": 18, "stroke-linecap": "round" }, part(TPARTS, "crank", svg));
      el("circle", { cx: O.x, cy: O.y, r: 6, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, svg);
      // piston (crown and ring belt) and skirt, rod, pin, crankpin
      const pg = part(TPARTS, "piston", svg);
      el("rect", { x: BL + 2, y: pTop, width: BR - BL - 4, height: 50, fill: "var(--metal)", stroke: "var(--metal-dark)" }, pg);
      for (const dy of [12, 24, 36]) el("line", { x1: BL + 2, x2: BL + 16, y1: pTop + dy, y2: pTop + dy, stroke: "var(--metal-dark)", "stroke-width": 3 }, pg), el("line", { x1: BR - 16, x2: BR - 2, y1: pTop + dy, y2: pTop + dy, stroke: "var(--metal-dark)", "stroke-width": 3 }, pg);
      el("rect", { x: BL + 2, y: pTop + 50, width: BR - BL - 4, height: pBot - pTop - 50, fill: "var(--metal)", stroke: "var(--metal-dark)" }, part(TPARTS, "skirt", svg));
      el("line", { x1: pin.x, y1: pin.y, x2: cp.x, y2: cp.y, stroke: "var(--metal-dark)", "stroke-width": 14, "stroke-linecap": "round" }, part(TPARTS, "rod", svg));
      el("circle", { cx: pin.x, cy: pin.y, r: 8, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, part(TPARTS, "pin", svg));
      el("circle", { cx: cp.x, cy: cp.y, r: 9, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1.5 }, part(TPARTS, "crankpin", svg));
      // forces, once a prediction has been made: rod push F along the rod (crankpin -> pin), split into its two parts
      const lean = cp.x - pin.x, items = [];
      if (revealed && Math.abs(lean) > 0.5) {
        const F = 150, ux = (pin.x - cp.x) / k.l, uy = (pin.y - cp.y) / k.l;   // unit vector from crankpin toward pin
        const tip = { x: pin.x + F * ux, y: pin.y + F * uy };
        const draw1 = (n, x1, y1, x2, y2, fill) => { const g = part(TPARTS, n, svg), a = arrowD(x1, y1, x2, y2, 3); el("path", { d: a.line, stroke: fill, "stroke-width": 4, fill: "none" }, g); el("path", { d: a.head, fill, stroke: "var(--ink)", "stroke-width": 0.6 }, g); };
        draw1("push", pin.x, pin.y, tip.x, tip.y, "var(--exhaust)");
        draw1("along", pin.x, pin.y, pin.x, tip.y, "var(--intake)");
        draw1("sideways", pin.x, tip.y, tip.x, tip.y, "var(--intake)");
        const wx = tip.x < pin.x ? BL + 2 : BR - 2, cy = pin.y + 40, sx = tip.x - pin.x;
        draw1("thrust", wx - sx, cy, wx, cy, "var(--brass)");
        items.push(["push", [pin.x + 0.75 * (tip.x - pin.x), pin.y + 0.75 * (tip.y - pin.y)]], ["along", [pin.x, pin.y + 0.35 * (tip.y - pin.y)]], ["sideways", [(pin.x + tip.x) / 2, tip.y]], ["thrust", [wx - sx / 2, cy]]);
      }
      // labels: parts on the left of the bore labelled on the left, the rest on the right
      const cu = { x: (cp.x - O.x) / A, y: (cp.y - O.y) / A }, off = cu.x >= 0 ? 6 : -6;   // a point on the crank throw, just off its center line
      items.push(["wallL", [BL - 9, 34]], ["wallR", [BR + 9, 34]], ["piston", [BR - 30, pTop + 8]], ["skirt", [BR - 30, pBot - 8]], ["pin", [pin.x + 6, pin.y + 6]],
        ["rod", [pin.x + 0.3 * (cp.x - pin.x), pin.y + 0.3 * (cp.y - pin.y)]], ["crankpin", [cp.x, cp.y]], ["crank", [O.x + 0.4 * (cp.x - O.x) - off * cu.y, O.y + 0.4 * (cp.y - O.y) + off * cu.x]], ["turn", arc[arc.length - 3]]);
      // the crankpin is labelled on its own side and the crank throw on the other, so neither leader runs along the throw
      const leftNames = ["wallL", cp.x < O.x - 0.5 ? "crankpin" : "crank"].concat(lean > 0 ? ["thrust", "sideways"] : []);
      labelColumn(svg, TPARTS, items.filter(i => leftNames.includes(i[0])).map(([n, a]) => [n, a, TSHORT[n]]), 200, "left", 22, 16, 16);
      labelColumn(svg, TPARTS, items.filter(i => !leftNames.includes(i[0])).map(([n, a]) => [n, a, TSHORT[n]]), 402, "right", 22, 16, 16);
      const ask = side.querySelector('[data-r="ask"]'), st = side.querySelector('[data-r="state"]');
      const dead = Math.abs(lean) <= 0.5;
      side.querySelectorAll("[data-p]").forEach(b => { b.disabled = dead || revealed; b.classList.toggle("primary", revealed && b.dataset.p === guess); });
      if (dead) { ask.textContent = "The crankpin is straight below the pin: the rod is in line with the bore."; st.textContent = "No lean, so no sideways part: the rod's push is all along the bore. Turn the crank a little either way."; return; }
      const ans = lean > 0 ? "L" : "R";
      ask.textContent = `The crankpin is to the ${lean > 0 ? "right" : "left"} of the cylinder's center line. With the rod pushing on the pin, which wall does the piston press against?`;
      st.textContent = !revealed ? "Choose a wall to see the forces." :
        (guess === ans ? "Yes. " : "Not this time. ") + `The rod pushes along its own line, from the crankpin up toward the pin, so its push leans ${ans === "L" ? "left" : "right"}: away from the crankpin's side. The skirt presses the piston against the ${ans === "L" ? "left" : "right"} wall (side thrust), and the wall pushes back.`;
    }
    slider.addEventListener("input", () => {
      th = +slider.value;
      const k = sliderCrank(th, A, R), s = Math.abs(k.cx) <= 0.5 ? 0 : Math.sign(k.cx);
      if (s !== sideNow) { revealed = false; guess = null; sideNow = s; }
      draw();
    });
    side.querySelectorAll("[data-p]").forEach(b => b.addEventListener("click", () => { guess = b.dataset.p; revealed = true; draw(); }));
    sideNow = Math.sign(sliderCrank(th, A, R).cx);
    draw();
  }

  // ---- oil-control: a large close-up of the piston's edge at the cylinder wall, moving up and down. The oil film on the
  // wall is kept as a thickness per unit of height. Moving down, each ring's lower edge scrapes the film down to what it
  // leaves behind (the oil control ring's rails to a thin film, the compression rings to a thinner one); what the oil
  // control ring scrapes off gathers between its rails, drains through the slots in the ring and the hole in the bottom of
  // its groove into the piston, and falls back to the crankcase. The oil a compression ring wipes off shows as a bead
  // under its lower edge. Moving up, the compression rings ride over the film and the oil ring's rails rest on it: nothing
  // gathers and nothing drains. Below the skirt,
  // oil from the crankcase wets the wall again, and the wall below each oil ring rail keeps a little more oil than that
  // rail leaves, so the rails always have some extra oil to scrape going down (a drawing choice: the amounts of oil are
  // simplified). All thicknesses and amounts are illustrative (the film is drawn far
  // thicker than real); only part of the stroke is drawn. Units: drawing units, y down; p = top of the piston crown.
  const OPARTS = {
    wall: ["Cylinder wall (liner)", "The surface the rings slide on. It needs a thin oil film to carry the rings and the skirt."],
    oilFilm: ["Oil film", "Oil on the wall, drawn far thicker than real. Oil thrown up from the crankcase wets the wall below the piston; the rings leave only a thin film above them."],
    piston: ["Piston (cut away)", "Only the edge near the wall is drawn. Its inside is hollow and open to the crankcase below."],
    topRing: ["Top compression ring", "Its lower edge touches the wall. On the way down it wipes off oil that got past the oil control ring; on the way up it rides over the film."],
    secondRing: ["Second compression ring", "Also wipes with its lower edge on the way down and rides over the film on the way up."],
    oilRing: ["Oil control ring", "Two thin rails pressed hard against the wall, going down and going up. On the way down they scrape the extra oil off and leave only a thin film."],
    slots: ["Slots (drain path)", "Slots through the oil control ring and a hole in the bottom of its groove. The scraped oil drains through them into the piston and falls back to the crankcase."],
    drops: ["Oil draining back", "Scraped oil falling from the drain hole, through the inside of the piston, back to the crankcase."],
    crankcase: ["Crankcase (below)", "Where the oil collects. Oil thrown up from here keeps the wall below the piston wet."],
  };
  const OSHORT = { wall: "cylinder wall", oilFilm: "oil film", piston: "piston (cut away)", topRing: "top compression ring", secondRing: "second compression ring",
    oilRing: "oil control ring", slots: "slots (drain path)", drops: "oil draining back", crankcase: "crankcase (below)" };
  function oilControl(host) {
    host.classList.add("fig", "fig-oil");
    host.style.display = "block";
    // the drawing and its controls side by side on a wide screen, so the drawing stays in view while the slider moves
    const row = h("div", { style: "display:flex;flex-wrap:wrap;gap:12px 24px;align-items:flex-start" });
    host.appendChild(row);
    const box = h("div", { class: "fig-engine", style: "flex:1 1 470px;max-width:560px" });
    const side = h("div", { class: "fig-side", style: "flex:1 1 200px" });
    row.appendChild(box); row.appendChild(side);
    const VBH = 556;
    const svg = el("svg", { viewBox: `0 0 500 ${VBH}`, role: "group", "aria-label": "Close-up of the piston's edge at the cylinder wall, with the rings, the oil film and the drain path, moving up and down" }, box);
    attachLabels(svg, box, OPARTS);
    side.innerHTML = `
      <div class="fig-controls"><button type="button" data-a="play">Play</button></div>
      <label class="fig-speed">Move the piston (part of one stroke) <input type="range" min="0" max="100" value="0" data-a="pos"></label>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <p class="fig-hint">Normal running. The oil film is drawn far thicker than real, and only part of the stroke is shown. Hover or tap a part or label to see what it does.</p>`;
    const keyNames = ["wall", "oilFilm", "piston", "topRing", "secondRing", "oilRing", "slots", "drops", "crankcase"];
    foldedKey(host, OPARTS, keyNames, [svg]);
    // wall face, piston travel (top of the crown), film thicknesses, faces of the lands and skirt, groove bottom, inside of the piston
    const WALL = 470, TOP = 46, BOT = 226, T_SPLASH = 20, T_LOWER = 13, T_EXTRA = 2, T_OIL = 7, T_COMP = 4, LAND = WALL - 14, SKIRT_FACE = WALL - 10, GB = 400, INNER = 372;
    const SKIRT = 250, HOLE = [150, 162], DROP_X = 360;
    // ring lower edges below the crown top: [offset, film left behind, where the scraped oil goes]. The lower rail takes
    // part of the oil and pushes it ahead of it down the wall; the upper rail takes the rest down to a thin film, and that
    // oil collects between the rails and drains through the slots (TM 9-8000 Fig. 3-27: the oil is collected in the ring
    // and passes through the drain slot). How the oil divides between the two rails is not in the sources: plain choice.
    const SCRAPE = [[178, T_LOWER, "ahead"], [142, T_OIL, "drain"], [107, T_COMP, "wipe"], [57, T_COMP, "wipe"]];
    const film = new Float32Array(VBH + 1);
    let py = TOP, drops = [], acc = 0, gather = 0, flow = 0, wipe = 0, ahead = 0, dir = 0, playing = false, phase = 0, raf = 0;
    for (let y = 0; y <= VBH; y++) film[y] = y < py + 107 ? T_COMP : y < py + 142 ? T_OIL : y <= py + 178 ? T_LOWER : y <= py + SKIRT ? T_LOWER + T_EXTRA : T_SPLASH;
    const RAMP = 12, tipT = [null, null];
    const slider = side.querySelector('[data-a="pos"]'), playB = side.querySelector('[data-a="play"]');
    function moveTo(ny) {
      const dy = ny - py;
      // turning to go up, the oil the lower rail pushed ahead of it stays on the wall where it is
      // turning to go up: where each ring stopped, the film steps from what it left to what lies below; that step is
      // drawn as a short slope, so a rail riding up over it moves smoothly instead of jumping
      if (dy < 0 && dir > 0) for (const [o, t] of SCRAPE) {
        const s = Math.floor(py + o), b = film[Math.min(VBH, s + RAMP + 1)];
        if (b > t) for (let y = s + 1; y <= s + RAMP && y <= VBH; y++) film[y] = Math.min(film[y], t + (b - t) * (y - s) / (RAMP + 1));
      }
      if (dy < 0 && ahead > 0.3) {
        const y0 = py + 178, h = 2 + 2 * ahead;
        for (let y = Math.ceil(y0); y <= y0 + h && y <= VBH; y++) film[y] = Math.max(film[y], T_LOWER + ahead * (1 - (y - y0) / h));
        ahead = 0;
      }
      if (dy > 0) for (const [o, t, goes] of SCRAPE) for (let y = Math.floor(py + o) + 1; y <= Math.floor(ny + o) && y <= VBH; y++) {
        const extra = Math.max(0, film[y] - t);
        film[y] = Math.min(film[y], t);
        if (goes === "drain") { acc += extra; gather = Math.min(10, gather + extra * 0.08); flow = Math.min(1, flow + extra * 0.02); }
        else if (goes === "ahead") ahead = Math.min(7, ahead + extra * 0.1);
        else wipe = Math.min(7, wipe + extra * 0.12);
      }
      const wet = Math.min(1, 0.03 * Math.abs(dy));
      for (let y = Math.ceil(ny + SKIRT) + 1; y <= 500; y++) film[y] += (T_SPLASH - film[y]) * wet;
      // going up, the wall below each rail keeps a little more oil than that rail leaves (a drawing choice), so going down
      // both rails always have some extra oil to scrape
      if (dy < 0) for (let y = Math.ceil(ny + 142) + 1; y <= ny + SKIRT && y <= VBH; y++)
        if (y < ny + 170 || y > ny + 178) film[y] = Math.max(film[y], (y > ny + 178 ? T_LOWER : T_OIL) + T_EXTRA);
      dir = Math.sign(dy) || dir;
      py = ny;
      for (let i = 0; acc >= 90 && drops.length < 40; i++) { acc -= 90; drops.push({ y: py + HOLE[1] + 4 + 9 * i, v: 0.4 * Math.max(0, dy) }); }
      if (acc >= 90) acc = 0;
      // a drop is inside the piston: when the piston moves down faster than the drop falls, it carries the drop down with
      // it, so no drop is ever drawn above the drain hole (inside the solid crown)
      for (const d of drops) if (d.y < py + HOLE[1] + 4) { d.y = py + HOLE[1] + 4; d.v = Math.max(d.v, dy); }
    }
    const fx = v => v.toFixed(1);
    function draw() {
      svg.querySelectorAll(":scope > g").forEach(n => n.remove());
      const p = py;
      // crankcase below, wall, film (the piston is drawn over the film, so the film shows only in the clearances)
      el("rect", { x: 250, y: 508, width: 246, height: 36, fill: "var(--panel)", stroke: "var(--line)", "stroke-dasharray": "4 3" }, part(OPARTS, "crankcase", svg));
      el("rect", { x: WALL, y: 8, width: 26, height: 492, fill: "var(--metal-dark)" }, part(OPARTS, "wall", svg));
      const fg = part(OPARTS, "oilFilm", svg), fl = [];
      for (let y = 8; y <= 500; y += 2) fl.push([WALL - film[y], y]);
      el("path", { d: `M${WALL} 8` + fl.map(([x, y]) => `L${fx(x)} ${y}`).join("") + `L${WALL} 500Z`, fill: "var(--fuel)" }, fg);
      // piston edge: crown, three grooves cut back to the groove bottom, skirt; hollow inside below the crown
      el("path", { d: `M250 ${p}H${LAND}V${p + 34}H${GB}V${p + 58}H${LAND}V${p + 84}H${GB}V${p + 108}H${LAND}V${p + 132}H${GB}V${p + 180}H${SKIRT_FACE}V${p + SKIRT}H${INNER}V${p + 64}H250L244 ${p + 52}L256 ${p + 40}L244 ${p + 26}L256 ${p + 12}Z`,
        fill: "var(--metal)", stroke: "var(--metal-dark)", "stroke-width": 1.2 }, part(OPARTS, "piston", svg));
      // the oil a compression ring wipes off on the way down: a bead under the second ring's lower edge
      if (wipe > 0.3) el("path", { d: `M${WALL} ${p + 107}L${fx(WALL - T_COMP - wipe)} ${p + 107}L${WALL - T_OIL} ${fx(p + 109 + 2 * wipe)}L${WALL} ${fx(p + 109 + 2 * wipe)}Z`, fill: "var(--fuel)" }, fg);
      // compression rings: the face slopes away from the wall, so the lower edge is the one that touches. Moving up, each
      // ring rides on the oil film: the film runs in under its sloped face and the ring sits on it (lift illustrative)
      const up = dir < 0, LIFT = up ? 3 : 0;
      for (const [n, y] of [["topRing", p + 37], ["secondRing", p + 87]]) {
        if (up) el("path", { d: `M${WALL - 9 - LIFT} ${y}L${WALL - T_COMP - LIFT} ${y + 20}H${WALL}V${y}Z`, fill: "var(--fuel)" }, fg);
        el("path", { d: `M${GB + 4} ${y}H${WALL - 9 - LIFT}L${WALL - T_COMP - LIFT} ${y + 20}H${GB + 4}Z`, fill: "var(--ink)" }, part(OPARTS, n, svg));
      }
      // drain path: the hole through the bottom of the oil ring's groove, and the slot through the ring between its rails
      const sl = part(OPARTS, "slots", svg);
      el("rect", { x: INNER, y: p + HOLE[0], width: GB - INNER, height: HOLE[1] - HOLE[0], fill: "var(--panel)", stroke: "var(--metal-dark)", "stroke-width": 1 }, sl);
      // oil control ring: two rails pressed against the wall in both directions (no lift on the way up), joined behind by a
      // slotted back piece
      const orr = part(OPARTS, "oilRing", svg);
      // each rail's tip rests on the film at its own height: it reaches the thinnest film along its face, so no gap shows
      // between the rail and the oil, going up or down
      // where the film under it thickens, a rail's tip draws back at most 1 unit a frame (it may press into the oil
      // for a moment, but never stands clear of it); where it thins, the tip follows at once
      [p + 134, p + 170].forEach((y, i) => {
        let t = T_SPLASH;
        for (let yy = Math.ceil(y); yy <= Math.floor(y + 8); yy++) t = Math.min(t, film[yy]);
        t = tipT[i] = tipT[i] === null || t < tipT[i] ? t : Math.min(t, tipT[i] + 1);
        el("rect", { x: GB + 4, y, width: WALL - t - GB - 4, height: 8, fill: "var(--ink)" }, orr);
      });
      // the oil the lower rail pushes ahead of it on the way down: a bead under its lower edge
      if (ahead > 0.3) el("path", { d: `M${WALL} ${p + 178}L${fx(WALL - T_LOWER - ahead)} ${p + 178}L${WALL - T_SPLASH} ${fx(p + 180 + 2 * ahead)}L${WALL} ${fx(p + 180 + 2 * ahead)}Z`, fill: "var(--fuel)" }, fg);
      for (const [y0, y1] of [[142, HOLE[0]], [HOLE[1], 170]]) el("rect", { x: GB + 4, y: p + y0, width: 12, height: y1 - y0, fill: "var(--ink)" }, orr);
      // scraped oil gathered between the rails, and oil running through the slot and the hole
      if (gather > 0.3) el("path", { d: `M${WALL} ${p + 142}L${fx(WALL - T_LOWER - gather * 3)} ${p + 142}L${fx(WALL - T_LOWER - gather * 3)} ${p + 170}L${WALL} ${p + 170}Z`, fill: "var(--fuel)" }, sl);
      if (flow > 0.05) el("rect", { x: INNER, y: p + HOLE[0] + 2, width: WALL - T_LOWER - INNER - gather * 3 + 1, height: HOLE[1] - HOLE[0] - 4, fill: "var(--fuel)", "fill-opacity": Math.min(1, flow).toFixed(2) }, sl);
      // oil falling back through the inside of the piston
      const dg = part(OPARTS, "drops", svg);
      drops.forEach(d => el("circle", { cx: DROP_X, cy: fx(d.y), r: 5, fill: "var(--fuel)", stroke: "var(--ink)", "stroke-width": 0.6 }, dg));
      // labels, all in one column on the left; the wall is labelled above the piston and the film below it
      const items = [["wall", [483, 22]], ["piston", [300, p + 30]], ["topRing", [430, p + 47]], ["secondRing", [430, p + 97]], ["oilRing", [430, p + 138]],
        ["slots", [386, p + (HOLE[0] + HOLE[1]) / 2]], ["oilFilm", [WALL - film[490] / 2, 490]], ["crankcase", [300, 526]]];
      const low = drops.filter(d => d.y > py + SKIRT + 12 && d.y < 486).sort((a, b) => a.y - b.y)[0];
      if (low) items.push(["drops", [DROP_X, low.y]]);                   // label one drop once it is below the piston
      labelColumn(svg, OPARTS, items.map(([n, a]) => [n, a, OSHORT[n]]), 236, "left", 24, 17, 14);
      side.querySelector('[data-r="state"]').textContent = dir > 0
        ? "Moving down: the rails of the oil control ring scrape the extra oil off the wall. It collects between the rails and drains through the slots and the hole behind them into the piston, and falls back to the crankcase. The compression rings' lower edges wipe off oil that got past it."
        : dir < 0 ? "Moving up: the compression rings ride over the oil film; the oil control ring's rails rest on the thin film. Oil from the crankcase wets the wall below the piston again."
          : "Press Play or move the slider. Moving down, the rings scrape; moving up, the compression rings ride over the film.";
      slider.value = Math.round((py - TOP) / (BOT - TOP) * 100);
    }
    function tick() {
      raf = 0;
      if (playing) { phase += 0.02; moveTo((TOP + BOT) / 2 - (BOT - TOP) / 2 * Math.cos(phase)); }
      drops.forEach(d => { d.v += 0.35; d.y += d.v; });
      drops = drops.filter(d => d.y < 514);
      const k = dir < 0 ? 0.9 : 0.97;                       // no new oil reaches the slots on the way up
      gather *= k; flow *= k; wipe *= 0.96; ahead *= 0.96;
      draw();
      if ((playing || drops.length || gather > 0.3 || flow > 0.05 || wipe > 0.3 || ahead > 0.3) && host.isConnected) raf = requestAnimationFrame(tick);
    }
    const kick = () => { if (!raf) raf = requestAnimationFrame(tick); };
    slider.addEventListener("input", () => { playing = false; playB.textContent = "Play"; moveTo(TOP + (BOT - TOP) * slider.value / 100); phase = Math.acos(Math.max(-1, Math.min(1, ((TOP + BOT) / 2 - py) / ((BOT - TOP) / 2)))); draw(); kick(); });
    playB.addEventListener("click", () => { playing = !playing; playB.textContent = playing ? "Pause" : "Play"; kick(); });
    draw();
  }

  // ---------------------------------------------------------------- crank it slowly: the same leak, ten times the time
  const SPARTS = {
    cylinder: ["Worn cylinder", "The two cylinders are the same, with the same worn rings, so the same gap lets air out of each."],
    air: ["Trapped air", "The air being squeezed above the piston. Both cylinders start with the same amount."],
    piston: ["Piston and rings", "It rises from BDC to TDC during the compression stroke. Air leaks down past the worn rings while it rises."],
    bar: ["Share of the air lost", "How much of the trapped air has leaked past the rings so far, as a share of what was there. Both bars use the same scale."],
  };
  const SLOW = 30, LOSS = 1;                               // shown 30 times slower; 1% lost over one stroke at the higher speed
  const strokeMs = rpm => 60000 / rpm / 2;                 // one compression stroke is half a revolution
  function crankSlowly(host) {
    host.classList.add("fig", "fig-crank-slowly");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 360 290", role: "group", "aria-label": "Two identical worn cylinders with their pistons at the bottom, one marked 2000 rpm and one 200 rpm, each with an empty bar for the share of its air lost past the rings" }, box);
    const T = (x, y, s, a, extra, parent) => { const t = el("text", Object.assign({ x, y, "text-anchor": a || "middle", "font-size": 12 }, MONO, extra || {}), parent || svg); t.textContent = s; return t; };
    const HEAD = 52, TDC = 62, BDC = 182, BW = 60, PH = 44, BT = 56, BB = 236, PER = (BB - BT) / 12, RR = 3.5, r = (BDC - TDC) / 2;
    const RATE = LOSS / strokeMs(2000);                    // share lost per millisecond, the same in both (% per ms)
    const cyl = [{ k: "run", x: 66, rpm: 2000, name: "2000 rpm, running", bar: 128 }, { k: "crank", x: 234, rpm: 200, name: "200 rpm, cranking", bar: 300 }];
    const layer = el("g", { class: "fig-move", "aria-hidden": "true", "pointer-events": "none" });
    layer.style.display = "none";
    cyl.forEach(c => {
      c.ms = strokeMs(c.rpm);
      T(c.x, 16, c.name);
      const wall = part(SPARTS, "cylinder", svg);
      el("rect", { x: c.x - BW / 2 - 6, y: HEAD - 8, width: BW + 12, height: 8, fill: "var(--metal-dark)" }, wall);
      for (const x of [c.x - BW / 2 - 6, c.x + BW / 2]) el("rect", { x, y: HEAD, width: 6, height: BB + 2 - HEAD, fill: "var(--metal)" }, wall);
      // the drawing at rest: air and piston at BDC. The move draws its own moving copies in the layer and fades them out
      // with the bars while these fade back in, so the pistons return to BDC without a jump.
      c.still = el("g", { class: "cs-still" }, svg);
      const airAt = (parent, crown) => el("rect", { x: c.x - BW / 2, y: HEAD, width: BW, height: crown - HEAD, fill: "var(--gas-air)" }, parent);
      const pistonAt = (parent, crown) => {
        const g = el("g", { transform: `translate(0 ${crown})` }, parent);
        el("rect", { x: c.x - BW / 2, y: 0, width: BW, height: PH, rx: 2, fill: "var(--metal)", stroke: "var(--metal-dark)" }, g);
        for (const y of [7, 13, 21]) el("line", { x1: c.x - BW / 2, x2: c.x + BW / 2, y1: y, y2: y, stroke: "var(--metal-dark)", "stroke-width": 2 }, g);
        return g;
      };
      airAt(part(SPARTS, "air", c.still), BDC);
      pistonAt(part(SPARTS, "piston", c.still), BDC);
      c.air = airAt(layer, BDC);
      c.piston = pistonAt(layer, BDC);
      c.piston.setAttribute("class", "cs-piston");
      T(c.x, 256, `one stroke: ${c.ms} ms`);
      const bg = part(SPARTS, "bar", svg);
      T(c.bar + 9, 40, "air lost", "middle", {}, bg);
      el("rect", { x: c.bar, y: BT, width: 18, height: BB - BT, fill: "none", stroke: "var(--ink)", "stroke-width": 1 }, bg);
      for (const v of [0, 5, 10]) {
        el("line", { x1: c.bar, x2: c.bar + 18, y1: BB - v * PER, y2: BB - v * PER, stroke: "var(--ink)", "stroke-width": 0.8 }, bg);
        T(c.bar + 22, BB - v * PER + 4, v + "%", "start", { fill: "var(--muted)" }, bg);
      }
      c.fill = el("rect", { x: c.bar + 2, width: 14, fill: "var(--intake)", "data-k": c.k }, layer);
      c.val = T(c.bar - 3, 0, "", "end", { "font-weight": 700, "data-k": c.k }, layer);
    });
    T(180, 280, `both shown ${SLOW} times slower`, "middle", { fill: "var(--muted)" });
    svg.appendChild(layer);
    function pose(c, ms) {                                 // engine time ms since BDC (capped at the end of the stroke)
      const t = Math.min(ms, c.ms), crown = BDC - (sliderCrank(180 + 180 * t / c.ms, r, RR).s - sliderCrank(180, r, RR).s);
      c.piston.setAttribute("transform", `translate(0 ${crown.toFixed(2)})`);
      c.air.setAttribute("height", (crown - HEAD).toFixed(2));
      const lost = RATE * t, ht = lost * PER;
      c.fill.setAttribute("y", (BB - ht).toFixed(2)); c.fill.setAttribute("height", ht.toFixed(2));
      c.val.setAttribute("y", (BB - ht + 4).toFixed(2));         // beside the top of its bar, between bar and wall
      c.val.textContent = t >= c.ms ? `${+lost.toFixed(1)}%` : "";
    }
    attachLabels(svg, box, SPARTS);
    partsKey(box, SPARTS, ["cylinder", "air", "piston", "bar"]);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <p class="fig-state" aria-live="polite" data-r="state">Two identical worn cylinders with the same air and the same rings. Left: running at 2000 rpm. Right: cranking at 200 rpm.</p>
      <div class="fig-controls"><button type="button" data-m="crank">Crank it slowly</button></div>`;
    const state = side.querySelector('[data-r="state"]'), REST = state.textContent;
    const longest = Math.max(...cyl.map(c => c.ms));
    const still = v => cyl.forEach(c => { c.still.style.opacity = v; });
    oneMove(host, side.querySelector('[data-m="crank"]'), state, layer, {
      T: longest * SLOW,
      start: () => { state.textContent = REST; still("0"); },    // a second press starts again from the opening line
      frame: p => {
        cyl.forEach(c => pose(c, longest * p));
        const o = parseFloat(layer.style.opacity);               // while the layer fades out, the pistons at BDC fade in
        still(isNaN(o) ? "0" : (1 - o).toFixed(3));
      },
      clear: () => { cyl.forEach(c => pose(c, 0)); still(""); },
      done: "In this model both lose air at the same rate every millisecond. At 2000 rpm the stroke was over in 15 ms and about 1% had leaked; at 200 rpm it took 150 ms, ten times as long, so about 10% leaked. A rough estimate, not a measurement.",
    });
    cyl.forEach(c => pose(c, 0));
  }

  K.register("cylinder-seals", cylinderSeals);
  K.register("ring-sealing", ringSealing);
  K.register("ring-gaps", ringGaps);
  K.register("side-thrust", sideThrust);
  K.register("oil-control", oilControl);
  K.register("crank-slowly", crankSlowly);
})();
