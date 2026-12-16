/* Engine figures for lesson pages (engine-mechanics). Plain browser JS, no dependencies.
   Mount points: <div data-figure="cycle720"></div>, <div data-figure="which-tdc"></div>.
   Geometry: piston position from the slider-crank relation (Heywood 1988 eq. 2.5), rod/crank ratio R = 3.5.
   Valve events: representative values inside Heywood p. 206 typical ranges. Start of injection ~20 deg BTDC (p. 27).
   Lift shape, spray and glow durations and the cam outline are illustrative; the cam outline is drawn so that
   its lift along the valve stem's centre line equals the valve lift. Part descriptions follow the lessons' definitions (L01, L02). */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const R = 3.5, A = 50, L = A * R;          // crank radius and rod length in drawing units (stroke = 100)
  const CX = 210, CY = 488;                   // main journal (crank axis)
  const HEAD = 227;                           // underside of the head; TDC crown at y 233: CR = (100 + 6)/6, about 17.7
  const PIN_OFF = 30;                         // wrist pin below the crown
  const LIFT = 14, BASE = 14, CAM_Y = 104;
  const SOI = 340;                            // start of injection, crank degrees (TDC on the compression stroke = 360)
  const VALVES = {
    intake: { open: -15, close: 235, x: 180 },
    exhaust: { open: 490, close: 740, x: 240 },
  };
  const PARTS = {
    intakeValve: ["Intake valve", "Opens to let air into the cylinder (air only, in a diesel). Its cam pushes it open; a spring closes it."],
    exhaustValve: ["Exhaust valve", "Opens to let burned gas out of the cylinder. Its cam pushes it open; a spring closes it."],
    intakeCam: ["Intake cam", "A lobe on the camshaft. Once per cam turn it pushes the intake valve open. The camshaft turns at half crank speed. Drawn here acting straight on the valve for simplicity; many engines have the camshaft in the block and work the valve through a lifter, pushrod and rocker, with the same timing."],
    exhaustCam: ["Exhaust cam", "A lobe on the camshaft that opens the exhaust valve once per cam turn, i.e. once every two crank turns. Drawn acting straight on the valve for simplicity."],
    camshaft: ["Camshaft (seen end-on)", "The shaft the cams are on, a long bar with a lobe for each valve it works. It turns once for every two crank turns. An engine may have one camshaft for all its valves (and, on some diesels, its injectors) or separate camshafts, for example one for the intake valves and one for the exhaust valves, as drawn here."],
    cover: ["Cover", "Hides the cams in this practice, so you have to decide from the valves."],
    spray: ["Fuel spray", "Fuel from the injector, sprayed into the hot, compressed air near the top of the compression stroke. How long it shows here is illustrative."],
    markPath: ["Path of the timing mark", "The circle the timing mark travels round, once per crank turn. It is not a part, just the path."],
    injector: ["Injector", "Sprays fuel into the hot, compressed air near the top of the compression stroke."],
    head: ["Cylinder head", "Closes the top of the cylinder and carries the valves, their ports and the injector."],
    intakePort: ["Intake port", "The passage in the head that brings air to the intake valve."],
    exhaustPort: ["Exhaust port", "The passage in the head that carries burned gas away from the exhaust valve."],
    wall: ["Cylinder wall", "The bore the piston slides in. Some diesels use a replaceable liner here (lesson L04)."],
    chamber: ["Gas above the piston", "Air, then burning and burned gas. At the top of the compression stroke the air is squeezed into a very small space, which is why compression heats it so much."],
    piston: ["Piston", "Takes the push of the gas pressure and passes it to the connecting rod."],
    rings: ["Piston rings", "Springy rings that seal the gap between the piston and the cylinder wall."],
    wristPin: ["Wrist (gudgeon) pin", "Joins the piston to the upper end of the connecting rod."],
    rod: ["Connecting rod", "Links the piston to the crankpin and carries force along its own length."],
    crankpin: ["Crankpin (rod journal)", "The offset pin the rod's big end turns on, carried round in a circle by the side pieces of the crank throw."],
    web: ["Crank throw and counterweight", "One side piece of the crank throw: the arm joining the main journal to the crankpin. The crank throw is the offset part of the crank that carries the crankpin (the crankpin and its two side pieces). The heavy lobe on the opposite side is a counterweight that helps balance the crank."],
    mainJournal: ["Main journal", "The crankshaft's own axis. It turns in the main bearings in the block."],
    mark: ["Timing mark", "A mark on a part that turns with the crankshaft; it lines up with the timing pointer at TDC. It comes round once every crank turn (360 degrees), but the cycle repeats only every 720."],
    pointer: ["Timing pointer", "A fixed mark or pointer on the engine that the timing mark is lined up with."],
  };
  const wrap = d => ((d % 720) + 720) % 720;
  const STYLED = { fill: "fill", stroke: "stroke", "font-family": "fontFamily" };
  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) {
      if (STYLED[k] && String(attrs[k]).includes("var(")) e.style[STYLED[k]] = attrs[k];
      else e.setAttribute(k, attrs[k]);
    }
    if (parent) parent.appendChild(e);
    return e;
  }
  function h(tag, attrs, html) {
    const e = document.createElement(tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (html != null) e.innerHTML = html;
    return e;
  }
  function pistonS(th) { const t = th * Math.PI / 180; return A * Math.cos(t) + Math.sqrt(L * L - A * A * Math.sin(t) ** 2); }
  function liftOf(v, th) {
    const dur = v.close - v.open, centre = (v.open + v.close) / 2;
    const d = wrap(th - centre + 360) - 360;
    return Math.abs(d) >= dur / 2 ? 0 : 0.5 * (1 + Math.cos(2 * Math.PI * d / dur));
  }
  function camProfile(v, alpha) {
    const half = (v.close - v.open) / 4;    // cam degrees from the lobe axis to the edge of the lobe
    return Math.abs(alpha) < half ? BASE + LIFT * 0.5 * (1 + Math.cos(Math.PI * alpha / half)) : BASE;
  }
  function strokeName(w) { return ["Intake", "Compression", "Power", "Exhaust"][Math.floor(w / 180) % 4]; }

  // ---------------------------------------------------------------- labels (hover, tap, keyboard)
  function attachLabels(svg, host) {
    const tip = h("div", { class: "fig-tip", role: "status", "aria-live": "polite" });
    tip.hidden = true;
    host.appendChild(tip);
    let pinned = null;
    function show(part, evt) {
      const [name, text] = PARTS[part];
      tip.innerHTML = `<strong>${name}</strong><span>${text}</span>`;
      tip.hidden = false;
      const hr = host.getBoundingClientRect();
      let x, y;
      if (evt && evt.clientX != null) { x = evt.clientX - hr.left; y = evt.clientY - hr.top; }
      else { const r = evt.target.getBoundingClientRect(); x = r.left + r.width / 2 - hr.left; y = r.top - hr.top; }
      const w = Math.min(260, hr.width - 16);
      tip.style.width = w + "px";
      tip.style.left = Math.max(8, Math.min(hr.width - w - 8, x + 14)) + "px";
      tip.style.top = Math.max(8, y + 14) + "px";
      svg.querySelectorAll("[data-part]").forEach(n => n.classList.toggle("fig-hot", n.dataset.part === part));
    }
    function hide() { if (pinned) return; tip.hidden = true; svg.querySelectorAll(".fig-hot").forEach(n => n.classList.remove("fig-hot")); }
    svg.addEventListener("pointermove", e => {
      const p = e.target.closest && e.target.closest("[data-part]");
      if (e.pointerType === "mouse") { if (p) show(p.dataset.part, e); else hide(); }
    });
    svg.addEventListener("pointerleave", () => { if (!pinned) hide(); });
    svg.addEventListener("click", e => {
      const p = e.target.closest && e.target.closest("[data-part]");
      if (p) { pinned = p.dataset.part; show(pinned, e); } else { pinned = null; hide(); }
    });
    host.addEventListener("focusout", e => { if (!host.contains(e.relatedTarget)) { pinned = null; hide(); } });
    // Keyboard and key-list access: show a part's label anchored on the part itself.
    const at = name => ({ target: svg.querySelector(`[data-part="${name}"]`) });
    return {
      show: name => show(name, at(name)),
      pin: name => { pinned = pinned === name ? null : name; if (pinned) show(name, at(name)); else hide(); },
      hide: () => { pinned = null; hide(); },
      release: () => hide(),                 // hide unless a click pinned the label
    };
  }
  // Parts are not tab stops themselves: the numbered key under the drawing is the keyboard path (one tab stop).
  function part(name, parent) {
    return el("g", { "data-part": name, role: "img", "aria-label": PARTS[name][0], class: "fig-part" }, parent);
  }

  // ---------------------------------------------------------------- engine drawing
  function makeEngine(svg, bench) {
    bench = !!bench;
    const g = {};
    const defs = el("defs", {}, svg);
    const pid = "hatch" + Math.random().toString(36).slice(2, 7);
    const hatch = el("pattern", { id: pid, width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
    el("rect", { width: 6, height: 6, fill: "var(--panel)" }, hatch);
    el("line", { x1: 0, y1: 0, x2: 0, y2: 6, stroke: "var(--line)", "stroke-width": 2 }, hatch);
    const H = `url(#${pid})`;
    const wall = part("wall", svg);
    el("rect", { x: 128, y: HEAD, width: 22, height: 220, fill: H, stroke: "var(--metal)" }, wall);
    el("rect", { x: 270, y: HEAD, width: 22, height: 220, fill: H, stroke: "var(--metal)" }, wall);
    const head = part("head", svg);
    el("path", { d: `M128 ${HEAD} V150 H292 V${HEAD} H262 V206 H218 V${HEAD} H202 V206 H158 V${HEAD} Z`, fill: H, stroke: "var(--metal)" }, head);
    const ip = part("intakePort", svg);
    el("rect", { x: 159, y: 207, width: 42, height: HEAD - 207, fill: "var(--bg)" }, ip);
    el("text", { x: 96, y: 186, "font-family": "var(--mono)", "font-size": 11, fill: "var(--intake)" }, ip).textContent = "air in";
    const ep = part("exhaustPort", svg);
    el("rect", { x: 219, y: 207, width: 42, height: HEAD - 207, fill: "var(--bg)" }, ep);
    el("text", { x: 296, y: 186, "font-family": "var(--mono)", "font-size": 11, fill: "var(--exhaust)" }, ep).textContent = "out";
    const ch = part("chamber", svg);
    g.gas = el("rect", { x: 150, y: HEAD, width: 120, height: 10, fill: "var(--gas-air)" }, ch);
    g.spray = el("path", { d: `M210 ${HEAD} L196 ${HEAD + 18} M210 ${HEAD} L210 ${HEAD + 20} M210 ${HEAD} L224 ${HEAD + 18}`, stroke: "var(--fuel)", "stroke-width": 3, "stroke-linecap": "round" }, part("spray", svg));
    g.spray.style.display = "none";   // display, not opacity: a hidden part must not take hover
    const inj = part("injector", svg);
    el("rect", { x: 205, y: 130, width: 10, height: HEAD - 128, fill: "var(--metal-dark)" }, inj);
    for (const k of ["intake", "exhaust"]) {
      const v = VALVES[k], c = `var(--${k})`;
      const vg = part(k + "Valve", svg);
      g[k + "Stem"] = el("rect", { x: v.x - 2.5, y: CAM_Y + BASE, width: 5, height: HEAD - CAM_Y - BASE, fill: c }, vg);
      g[k + "Head"] = el("path", { d: "", fill: c }, vg);
      const cg = part(k + "Cam", svg);
      g[k + "Cam"] = el("path", { d: "", fill: "var(--metal-dark)", stroke: "var(--ink)", "stroke-width": 0.8 }, cg);
      g[k + "CamG"] = cg;
    }
    g.camshaft = part("camshaft", svg);
    for (const k of ["intake", "exhaust"]) el("circle", { cx: VALVES[k].x, cy: CAM_Y, r: 4, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 0.8 }, g.camshaft);
    g.cover = part("cover", svg);
    g.cover.style.display = "none";
    el("rect", { x: 150, y: 70, width: 120, height: 66, rx: 4, fill: "var(--metal)" }, g.cover);
    el("text", { x: 210, y: 108, "text-anchor": "middle", "font-family": "var(--mono)", "font-size": 11, fill: "var(--panel)" }, g.cover).textContent = "cover on";
    g.rodG = part("rod", svg);
    g.rod = el("line", { stroke: "var(--metal-dark)", "stroke-width": 12, "stroke-linecap": "round" }, g.rodG);
    g.piston = el("g", {}, svg);
    const pb = part("piston", g.piston);
    el("rect", { x: 152, y: 0, width: 116, height: 70, rx: 3, fill: "var(--metal)", stroke: "var(--metal-dark)" }, pb);
    const rg = part("rings", g.piston);
    el("rect", { x: 152, y: 5, width: 116, height: 20, fill: "transparent" }, rg);
    for (const y of [8, 15, 22]) el("line", { x1: 152, x2: 268, y1: y, y2: y, stroke: "var(--metal-dark)", "stroke-width": 2 }, rg);
    const wp = part("wristPin", g.piston);
    el("circle", { cx: 210, cy: PIN_OFF, r: 7, fill: "var(--panel)", stroke: "var(--metal-dark)", "stroke-width": 2 }, wp);
    const web = part("web", svg);
    g.web = el("g", {}, web);
    // counterweight: the fan below the axis, 180 degrees from the throw (TM 9-8000 para 3-9 d(1), p. 3-19)
    el("path", { d: "M-46 10 A62 62 0 0 0 46 10 L20 -8 L-20 -8 Z", fill: "var(--metal)" }, g.web);
    el("rect", { x: -14, y: -A - 12, width: 28, height: A + 12, rx: 10, fill: "var(--metal)" }, g.web);
    const mj = part("mainJournal", svg);
    el("circle", { cx: CX, cy: CY, r: 9, fill: "var(--panel)", stroke: "var(--metal-dark)", "stroke-width": 2 }, mj);
    const cp = part("crankpin", svg);
    g.pin = el("circle", { r: 8, fill: "var(--panel)", stroke: "var(--metal-dark)", "stroke-width": 2 }, cp);
    const path = part("markPath", svg);
    el("circle", { cx: CX, cy: CY, r: 76, fill: "none", stroke: "transparent", "stroke-width": 8 }, path);   // easier to hover
    el("circle", { cx: CX, cy: CY, r: 76, fill: "none", stroke: "var(--line)", "stroke-dasharray": "3 4" }, path);
    const pt = part("pointer", svg);
    el("path", { d: `M${CX} ${CY - 84} l-6 -10 h12 z`, fill: "var(--brass)" }, pt);
    const mk = part("mark", svg);
    g.mark = el("line", { stroke: "var(--brass)", "stroke-width": 4 }, mk);

    // Labels. Main parts get a text label in the left or right margin with a leader line to the part; small parts get
    // a numbered badge instead (numbered down the left margin, then the right). The parts that turn with the crank
    // (crankpin, timing mark, crank throw) and the main journal carry their number badge on the part itself, so no
    // leader has to cross the turning crank. The bench has the cams under a cover and no combustion, so it shows the
    // cover instead of the cams, camshaft and spray. Anchors take the moving parts' positions from draw(); the rod's
    // anchor sits near its upper end so its leader stays clear of the crank. Checked in a browser at every crank degree:
    // no leader crosses another leader, a label or a badge.
    const TEXT = { intakeCam: "intake cam", exhaustCam: "exhaust cam", intakeValve: "intake valve", exhaustValve: "exhaust valve",
      injector: "injector", head: "cylinder head", wall: "cylinder wall", piston: "piston", rod: "connecting rod" };
    const CALLOUTS = [
      ["camshaft", "L", 74, () => [176, CAM_Y + 2], !bench],
      ["intakeCam", "L", 104, () => [164, CAM_Y], !bench],
      ["intakePort", "L", 206, () => [170, 216]],
      ["intakeValve", "L", 242, s => [162, HEAD + s.lf.intake - 3]],
      ["rings", "L", 280, s => [157, s.top + 15]],
      ["piston", "L", 316, s => [160, s.top + 52]],
      ["wall", "L", 380, () => [139, 400]],
      ["markPath", "L", 548, () => [CX - 54, CY + 54]],
      ["cover", "R", 104, () => [268, 100], bench],
      ["exhaustCam", "R", 104, () => [256, CAM_Y], !bench],
      ["injector", "R", 140, () => [215, 150]],
      ["head", "R", 166, () => [282, 172]],
      ["exhaustPort", "R", 206, () => [250, 216]],
      ["exhaustValve", "R", 242, s => [258, HEAD + s.lf.exhaust - 3]],
      ["chamber", "R", 270, s => [262, HEAD + Math.max(2, (s.top - HEAD) / 2)]],
      ["spray", "R", 300, () => [221, HEAD + 15], !bench],
      ["wristPin", "R", 334, s => [217, s.top + PIN_OFF]],
      ["rod", "R", 366, s => [CX + 0.1 * (s.cpx - CX) + 5, s.pinY + 0.1 * (s.cpy - s.pinY) + 8]],
      ["pointer", "R", 410, () => [216, CY - 92]],
    ].filter(c => c[4] !== false);
    // Badges on the parts themselves: [part, position]. The timing mark's badge sits just inside the mark, to one side.
    const ONPART = [
      ["mainJournal", () => [CX, CY]],
      ["crankpin", s => [s.cpx, s.cpy]],
      ["web", s => [CX - 38 * Math.sin(s.t), CY + 38 * Math.cos(s.t)]],
      ["mark", s => [CX + 58 * Math.sin(s.t) - 22 * Math.cos(s.t), CY - 58 * Math.cos(s.t) - 22 * Math.sin(s.t)]],
    ];
    const LX = 114, RX = 306;
    const order = [...CALLOUTS.filter(c => c[1] === "L"), ...CALLOUTS.filter(c => c[1] === "R")];
    const layer = el("g", { class: "fig-callouts" }, svg);
    let count = 0;
    const badge = (name, parent, x, y, num) => {
      const b = el("g", { "data-part": name, class: "fig-part fig-badge fig-lab", "aria-hidden": "true" }, parent);
      el("circle", { cx: x, cy: y, r: 8, fill: "var(--bg)", stroke: "var(--muted)" }, b);
      el("text", { x, y: y + 3.8, "text-anchor": "middle", "font-family": "var(--mono)", "font-size": 11, "font-weight": 600, fill: "var(--ink)" }, b).textContent = num;
      return b;
    };
    const items = order.map(([name, side, y]) => {
      const lg = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, layer);
      const line = el("line", { stroke: "var(--muted)", "stroke-width": 0.8, class: "fig-leader" }, lg);
      let num = null, b = null;
      if (TEXT[name]) {
        line.setAttribute("x1", side === "L" ? LX + 4 : RX - 4); line.setAttribute("y1", y - 4);
        el("text", { x: side === "L" ? LX : RX, y, "text-anchor": side === "L" ? "end" : "start", "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)", class: "fig-lab" }, lg).textContent = TEXT[name];
      } else {
        num = ++count;
        const bx = side === "L" ? LX - 8 : RX + 8;
        line.setAttribute("x1", side === "L" ? bx + 8 : bx - 8); line.setAttribute("y1", y);
        b = badge(name, lg, bx, y, num);
      }
      const dot = el("circle", { r: 1.8, fill: "var(--muted)" }, lg);
      return { name, line, dot, b, num };
    });
    const onPart = ONPART.map(([name, at]) => { const num = ++count; return { name, at, num, b: badge(name, layer, 0, 0, num) }; });
    g.key = items.concat(onPart).map(({ name, num }) => ({ n: num, part: name }));
    function placeCallouts(s) {
      order.forEach((c, i) => {
        const [x, y] = c[3](s), it = items[i];
        it.line.setAttribute("x2", x.toFixed(1)); it.line.setAttribute("y2", y.toFixed(1));
        it.dot.setAttribute("cx", x.toFixed(1)); it.dot.setAttribute("cy", y.toFixed(1));
        // The spray exists only briefly: its leader and dot show only then, and its badge is dimmed the rest of the time.
        if (c[0] === "spray") { it.line.style.display = it.dot.style.display = s.spray ? "" : "none"; it.b.style.opacity = s.spray ? 1 : 0.4; }
      });
      onPart.forEach(({ at, b }) => {
        const [x, y] = at(s), [c, t] = b.children;
        c.setAttribute("cx", x.toFixed(1)); c.setAttribute("cy", y.toFixed(1));
        t.setAttribute("x", x.toFixed(1)); t.setAttribute("y", (y + 3.8).toFixed(1));
      });
    }

    function draw(th, opts) {
      opts = opts || {};
      const t = th * Math.PI / 180, w = wrap(th);
      const pinY = CY - pistonS(th), top = pinY - PIN_OFF;
      const cpx = CX + A * Math.sin(t), cpy = CY - A * Math.cos(t);
      g.piston.setAttribute("transform", `translate(0 ${top})`);
      g.rod.setAttribute("x1", CX); g.rod.setAttribute("y1", pinY); g.rod.setAttribute("x2", cpx); g.rod.setAttribute("y2", cpy);
      g.pin.setAttribute("cx", cpx); g.pin.setAttribute("cy", cpy);
      g.web.setAttribute("transform", `translate(${CX} ${CY}) rotate(${th % 360})`);
      g.mark.setAttribute("x1", CX + 64 * Math.sin(t)); g.mark.setAttribute("y1", CY - 64 * Math.cos(t));
      g.mark.setAttribute("x2", CX + 78 * Math.sin(t)); g.mark.setAttribute("y2", CY - 78 * Math.cos(t));
      g.gas.setAttribute("height", Math.max(0, top - HEAD));
      let gas = "var(--gas-air)";
      if (opts.neutral) gas = "var(--panel)";        // engine turned by hand: no combustion colours to give away which stroke it is
      else if (w >= 180 && w < 345) gas = `color-mix(in srgb, var(--gas-hot) ${Math.round((w - 180) / 165 * 85)}%, var(--gas-air))`;
      else if (w >= 345 && w < 470) gas = "var(--gas-hot)";
      else if (w >= 470 || w < 15) gas = "var(--gas-burnt)";
      g.gas.style.fill = gas;
      const spraying = !opts.neutral && w >= SOI && w < SOI + 28;
      g.spray.style.display = spraying ? "" : "none";
      for (const k of ["intake", "exhaust"]) {
        const v = VALVES[k], lf = liftOf(v, th) * LIFT, y = HEAD + lf;
        g[k + "Stem"].setAttribute("y", CAM_Y + BASE + lf);
        g[k + "Head"].setAttribute("d", `M${v.x - 18} ${y} L${v.x + 18} ${y} L${v.x + 4} ${y - 9} L${v.x - 4} ${y - 9} Z`);
        const centre = (v.open + v.close) / 2, lobe = -(wrap(th - centre + 360) - 360) / 2;
        const pts = [];
        for (let a = -180; a <= 180; a += 4) {
          const r = camProfile(v, a), b = (a + lobe) * Math.PI / 180;
          pts.push(`${(v.x + r * Math.sin(b)).toFixed(1)},${(CAM_Y + r * Math.cos(b)).toFixed(1)}`);
        }
        g[k + "Cam"].setAttribute("d", "M" + pts.join("L") + "Z");
        g[k + "CamG"].style.display = opts.hideCams ? "none" : "";
      }
      g.camshaft.style.display = opts.hideCams ? "none" : "";
      g.cover.style.display = opts.hideCams ? "" : "none";
      placeCallouts({ top, pinY, cpx, cpy, t, spray: spraying, lf: { intake: liftOf(VALVES.intake, th) * LIFT, exhaust: liftOf(VALVES.exhaust, th) * LIFT } });
    }
    return { draw, key: g.key };
  }

  function engineFigure(host, label, bench) {
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    // The text labels need the drawing wider than the side panel: give it a little more than half the figure.
    if (!document.getElementById("engine-fig-style")) {
      const st = document.createElement("style");
      st.id = "engine-fig-style";
      st.textContent = ".fig.fig-cycle, .fig.fig-tdc { grid-template-columns: minmax(0, 11fr) minmax(0, 9fr); }"
        + " @media (max-width: 760px) { .fig.fig-cycle, .fig.fig-tdc { grid-template-columns: 1fr; } }"
        + " .fig-key .n.blank { visibility: hidden; }";
      document.head.appendChild(st);
    }
    const svg = el("svg", { viewBox: "0 62 420 512", role: "group", "aria-label": label }, box);
    const eng = makeEngine(svg, bench);
    const labels = attachLabels(svg, box);
    // Key: every part by name, numbered parts first. One tab stop; arrow keys move along it; hover, focus or tap shows the label.
    const key = h("ol", { class: "fig-key", "aria-label": "Parts in the drawing" });
    // The tooltip sits by the part, which may be scrolled away from the key, so the key repeats the description below it.
    const desc = h("p", { class: "fig-key-desc" });
    const say = part => { desc.innerHTML = `<strong>${PARTS[part][0]}.</strong> ${PARTS[part][1]}`; };
    const keyItems = eng.key.filter(k => k.n).sort((a, b) => a.n - b.n).concat(eng.key.filter(k => !k.n));
    keyItems.forEach(({ n, part }, i) => {
      const li = h("li");
      const b = h("button", { type: "button", "data-part": part, tabindex: i ? -1 : 0 }, (n ? `<span class="n">${n}</span>` : `<span class="n blank">0</span>`) + PARTS[part][0]);
      b.addEventListener("mouseenter", () => { labels.show(part); say(part); });
      b.addEventListener("mouseleave", () => labels.release());
      b.addEventListener("focus", () => { labels.show(part); say(part); });
      b.addEventListener("click", () => { labels.pin(part); say(part); });
      li.appendChild(b);
      key.appendChild(li);
    });
    key.addEventListener("keydown", e => {
      const bs = [...key.querySelectorAll("button")], i = bs.indexOf(document.activeElement);
      const j = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: bs.length - 1 }[e.key];
      if (j == null || i < 0) return;
      e.preventDefault();
      const k = Math.max(0, Math.min(bs.length - 1, j));
      bs.forEach((b, x) => b.tabIndex = x === k ? 0 : -1);
      bs[k].focus();
    });
    box.appendChild(h("p", { class: "fig-hint" }, "Hover or tap a part, its label or its number to see what it is, or use the key (arrow keys move along it)."));
    box.appendChild(key);
    box.appendChild(desc);
    return eng;
  }

  // ---------------------------------------------------------------- figure: 720-degree cycle
  function cycle720(host) {
    host.classList.add("fig", "fig-cycle");
    const eng = engineFigure(host, "One cylinder of a four-stroke diesel: cams, valves, injector, piston, rod and crank");
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <dl class="fig-readout">
        <div><dt>Crank angle</dt><dd data-r="crank"></dd></div>
        <div><dt>Cam angle (half speed)</dt><dd data-r="cam"></dd></div>
        <div><dt>Stroke</dt><dd class="small" data-r="stroke"></dd></div>
        <div><dt>Piston</dt><dd class="small" data-r="piston"></dd></div>
        <div><dt>Intake valve</dt><dd class="small" data-r="in"></dd></div>
        <div><dt>Exhaust valve</dt><dd class="small" data-r="ex"></dd></div>
      </dl>
      <p class="fig-state" aria-live="polite" data-r="state"></p>
      <div class="fig-controls">
        <button type="button" class="primary" data-a="play">Play</button>
        <button type="button" data-a="back">−10°</button>
        <button type="button" data-a="fwd">+10°</button>
        <button type="button" data-a="ctdc">TDC, compression stroke</button>
        <button type="button" data-a="otdc">TDC, exhaust stroke</button>
      </div>
      <label class="fig-speed">Speed <input type="range" min="10" max="240" value="60" data-a="speed"></label>`;
    const stripBox = h("div", { class: "fig-strip" });
    side.appendChild(stripBox);
    const strip = el("svg", { viewBox: "0 0 720 212", role: "img", "aria-label": "Timing strip, 0 to 720 crank degrees: strokes, valve open periods and start of injection" }, stripBox);
    stripBox.appendChild(h("div", { class: "fig-legend" },
      '<span style="--c: var(--intake)">Intake valve open</span><span style="--c: var(--exhaust)">Exhaust valve open</span><span style="--c: var(--fuel)">Start of injection</span>'));
    const sx = d => 10 + 700 * d / 720;
    ["Intake", "Compression", "Power", "Exhaust"].forEach((n, i) => {
      el("rect", { x: sx(i * 180), y: 6, width: sx(180) - sx(0), height: 40, fill: i % 2 ? "var(--panel)" : "var(--bg)", stroke: "var(--line)" }, strip);
      el("text", { x: sx(i * 180 + 90), y: 36, "text-anchor": "middle", "font-family": "var(--display)", "font-size": 30, "font-weight": 600, fill: "var(--ink)" }, strip).textContent = n;
    });
    const bar = (a, b, y, c) => el("rect", { x: sx(a), y, width: sx(b) - sx(a), height: 14, rx: 2, fill: c }, strip);
    bar(705, 720, 56, "var(--intake)"); bar(0, 235, 56, "var(--intake)");
    bar(490, 720, 76, "var(--exhaust)"); bar(0, 20, 76, "var(--exhaust)");
    el("path", { d: `M${sx(SOI)} 96 l-8 16 h16 z`, fill: "var(--fuel)" }, strip);
    const rows = [[], [], []];   // label rows: TDC/BDC, degrees, notes
    [[0, "TDC"], [180, "BDC"], [360, "TDC"], [540, "BDC"], [720, "TDC"]].forEach(([d, t]) => {
      const anchor = d === 0 ? "start" : d === 720 ? "end" : "middle";
      el("line", { x1: sx(d), x2: sx(d), y1: 6, y2: 116, stroke: "var(--muted)", "stroke-dasharray": "2 3" }, strip);
      rows[0].push(el("text", { x: sx(d), y: 142, "text-anchor": anchor, "font-family": "var(--mono)", "font-size": 22, fill: "var(--muted)", class: "lab" }, strip));
      rows[0][rows[0].length - 1].textContent = t;
      rows[1].push(el("text", { x: sx(d), y: 172, "text-anchor": anchor, "font-family": "var(--mono)", "font-size": 20, fill: "var(--muted)", class: "deg" }, strip));
      rows[1][rows[1].length - 1].textContent = `${d}°`;
    });
    rows[2].push(el("text", { x: sx(0), y: 204, "font-family": "var(--mono)", "font-size": 18, fill: "var(--muted)", class: "note" }, strip));
    rows[2].push(el("text", { x: sx(360), y: 204, "text-anchor": "middle", "font-family": "var(--mono)", "font-size": 18, fill: "var(--muted)", class: "note" }, strip));
    rows[2][0].textContent = "overlap"; rows[2][1].textContent = "firing";
    // Label legibility follows the strip's own rendered width, not the viewport. Each row gets a minimum on-screen
    // size (13 px TDC/BDC, 12 px degrees and notes) and is stacked under the row above it, measured from the text
    // boxes; the viewBox grows to fit. Without ResizeObserver the fixed sizes and positions above are kept.
    const ROW_PX = [[22, 13], [20, 12], [18, 12]];   // [smallest size in viewBox units, minimum on-screen px]
    function layoutLabels(w) {
      const su = 720 / w;
      let y = 120;
      rows.forEach((row, i) => {
        const fs = Math.min(40, Math.max(ROW_PX[i][0], ROW_PX[i][1] * su));
        row.forEach(t => { t.setAttribute("font-size", fs.toFixed(1)); t.setAttribute("y", 0); });
        const top = Math.min(...row.map(t => t.getBBox().y)), bottom = Math.max(...row.map(t => { const b = t.getBBox(); return b.y + b.height; }));
        if (!(bottom > top)) return;
        row.forEach(t => t.setAttribute("y", (y - top).toFixed(1)));
        y += bottom - top + 2;
      });
      strip.setAttribute("viewBox", `0 0 720 ${Math.max(212, Math.ceil(y + 2))}`);
    }
    if (window.ResizeObserver) new ResizeObserver(es => {
      const w = es[0].contentRect.width;
      if (w > 0) layoutLabels(w);
    }).observe(stripBox);
    const cursor = el("line", { y1: 2, y2: 120, stroke: "var(--brass)", "stroke-width": 4 }, strip);
    const R_ = k => side.querySelector(`[data-r="${k}"]`);
    function describe(w) {
      if (w >= 705 || w < 20) return "Overlap: the exhaust valve is still closing while the intake has begun to open. Both are briefly open.";
      if (w < 180) return "Intake: the piston moves down and draws in air only. No fuel enters with the air in a diesel.";
      if (w < 235) return "The piston has started back up, but the intake valve is still closing; here it shuts 55° after BDC.";
      if (w < SOI) return "Compression: both valves are shut. The trapped air is squeezed into a small space and gets very hot.";
      if (w < 360) return "Fuel is injected into the hot air near the top of compression and ignites by itself after a short delay.";
      if (w < 490) return "Power: both valves are shut. Burning gas at high pressure pushes the piston down.";
      if (w < 540) return "The exhaust valve opens before BDC, so pressure starts to escape before the piston turns back up.";
      return "Exhaust: the piston moves up and pushes the burned gas out through the open exhaust valve. The intake will start to open about 15° before TDC.";
    }
    let theta = 350, playing = false, last = 0;
    function update() {
      const w = wrap(theta);
      eng.draw(w);
      cursor.setAttribute("x1", sx(w)); cursor.setAttribute("x2", sx(w));
      R_("crank").textContent = `${Math.round(w)}°`;
      R_("cam").textContent = `${Math.round(w / 2)}°`;
      R_("stroke").textContent = strokeName(w);
      const v = pistonS(w + 0.5) - pistonS(w - 0.5);
      R_("piston").textContent = Math.abs(v) < 0.02 ? (pistonS(w) > L ? "At top" : "At bottom") : v > 0 ? "Moving up" : "Moving down";
      R_("in").textContent = liftOf(VALVES.intake, w) > 0 ? "Open" : "Closed";
      R_("ex").textContent = liftOf(VALVES.exhaust, w) > 0 ? "Open" : "Closed";
      R_("state").textContent = describe(w);
    }
    const btn = a => side.querySelector(`[data-a="${a}"]`);
    function tick(ts) {
      if (!playing) return;
      const dt = last ? Math.min(0.1, (ts - last) / 1000) : 0; last = ts;
      theta = wrap(theta + dt * +btn("speed").value); update();
      requestAnimationFrame(tick);
    }
    btn("play").addEventListener("click", () => {
      playing = !playing; btn("play").textContent = playing ? "Pause" : "Play"; last = 0;
      R_("state").setAttribute("aria-live", playing ? "off" : "polite");   // don't flood screen readers while animating
      if (playing) requestAnimationFrame(tick);
    });
    btn("back").addEventListener("click", () => { theta = wrap(theta - 10); update(); });
    btn("fwd").addEventListener("click", () => { theta = wrap(theta + 10); update(); });
    btn("ctdc").addEventListener("click", () => { theta = 360; update(); });
    btn("otdc").addEventListener("click", () => { theta = 0; update(); });
    let drag = false;
    const fromPointer = e => { const r = strip.getBoundingClientRect(); theta = wrap(((e.clientX - r.left) / r.width * 720 - 10) / 700 * 720); update(); };
    strip.addEventListener("pointerdown", e => { drag = true; strip.setPointerCapture(e.pointerId); fromPointer(e); });
    strip.addEventListener("pointermove", e => { if (drag) fromPointer(e); });
    strip.addEventListener("pointerup", () => { drag = false; });
    update();
  }

  // ---------------------------------------------------------------- figure: which TDC is coming? (worked example 3)
  // The engine is turned by hand with the head on: no combustion colours, cams under a cover. The learner starts with the
  // piston rising from near BDC and turns forward, stopping 20 degrees short of the top, so the decision rests on the
  // example-3 evidence (did the intake close on this upstroke, or is the exhaust open?), not on the valves at the mark.
  const START = 150, STOP = 20;            // degrees before the coming TDC
  function whichTdc(host) {
    host.classList.add("fig", "fig-tdc");
    const eng = engineFigure(host, "Practice: one cylinder turned by hand, cam cover on", true);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <p>The piston is low in the cylinder and starting to rise. Turn the crank forward and watch the valves; you must decide before the piston reaches the top. Practice only: nothing is recorded.</p>
      <dl class="fig-readout" aria-live="polite">
        <div><dt>Crank</dt><dd class="small" data-r="crank"></dd></div>
        <div><dt>Piston</dt><dd class="small" data-r="piston"></dd></div>
        <div><dt>Intake valve</dt><dd class="small" data-r="in"></dd></div>
        <div><dt>Exhaust valve</dt><dd class="small" data-r="ex"></dd></div>
      </dl>
      <div class="fig-controls">
        <button type="button" class="primary" data-a="new">New engine</button>
        <button type="button" data-a="back">Back 15°</button>
        <button type="button" data-a="fwd">Forward 15°</button>
      </div>
      <p class="fig-q">Which TDC is the piston coming up to? (Turn forward to the stop first.)</p>
      <div class="fig-controls">
        <button type="button" data-a="comp" disabled>TDC, compression stroke</button>
        <button type="button" data-a="over" disabled>TDC, exhaust stroke</button>
      </div>
      <p class="fig-feedback" aria-live="polite" data-r="fb"></p>`;
    const R_ = k => side.querySelector(`[data-r="${k}"]`), btn = a => side.querySelector(`[data-a="${a}"]`);
    let pz;
    function valveText(v, at) {
      const now = liftOf(v, at);
      if (now <= 0) return "Closed";
      return liftOf(v, at + 1) < now ? "Open, closing" : "Open, opening";
    }
    function render() {
      const at = wrap(pz.tdc - pz.before);
      eng.draw(at, { hideCams: true, neutral: true });
      R_("crank").textContent = pz.before === STOP ? `${STOP}° before the top (stop here)` : `${pz.before}° before the top`;
      R_("piston").textContent = "Moving up";
      R_("in").textContent = valveText(VALVES.intake, at);
      R_("ex").textContent = valveText(VALVES.exhaust, at);
      const ready = pz.before === STOP;
      btn("comp").disabled = !ready; btn("over").disabled = !ready;
    }
    function fresh() {
      pz = { tdc: Math.random() < 0.5 ? 0 : 360, before: START };
      R_("fb").className = "fig-feedback"; R_("fb").textContent = "Turn forward to the stop, watching both valves, then choose.";
      render();
    }
    const turn = d => { pz.before = Math.max(STOP, Math.min(START, pz.before - d)); render(); };
    function answer(isComp) {
      const right = (pz.tdc === 360) === isComp, fb = R_("fb");
      fb.className = "fig-feedback " + (right ? "good" : "bad");
      fb.textContent = pz.tdc === 360
        ? (right ? "Right: the piston is coming up to TDC on the compression stroke. " : "Not this time: the piston is coming up to TDC on the compression stroke. ") + "On this upstroke the intake valve closes (here about 125° before the top) and then both valves stay shut, so the cylinder is sealed and the air is being compressed."
        : (right ? "Right: the piston is coming up to TDC on the exhaust stroke. " : "Not this time: the piston is coming up to TDC on the exhaust stroke. ") + "The exhaust valve stays open all the way up: the piston is pushing gas out of the cylinder, so this is the end of the exhaust stroke. One more crankshaft turn brings TDC on the compression stroke.";
    }
    btn("new").addEventListener("click", fresh);
    btn("back").addEventListener("click", () => turn(-15));
    btn("fwd").addEventListener("click", () => turn(15));
    btn("comp").addEventListener("click", () => answer(true));
    btn("over").addEventListener("click", () => answer(false));
    fresh();
  }

  // ---------------------------------------------------------------- figure: the four strokes at a glance (schematic)
  // Replaces the lesson's former text chart. Valve events are drawn exactly at the dead centres (schematic, as the
  // lesson says); the cycle720 figure shows representative real timing. Each panel: ghost piston at the start of the
  // stroke, solid piston at its end, arrow for the direction.
  Object.assign(PARTS, {
    gasAir: ["Air in the cylinder", "Air only, in a diesel: it is drawn in on the intake stroke."],
    gasHot: ["Compressed air", "Squeezed into a small space at the top of the compression stroke, which makes it very hot."],
    gasBurning: ["Burning gas", "Fuel injected near the top of the compression stroke ignites in the hot air; the rising pressure pushes the piston down."],
    gasBurnt: ["Burned gas", "Pushed out through the open exhaust valve on the exhaust stroke."],
    fuelSpray: ["Fuel spray", "Fuel is injected near the top of the compression stroke and ignites on its own after a short delay."],
    pistonStart: ["Piston at the start of the stroke", "Outline only: where the piston was when this stroke began."],
  });
  const STROKES = [
    { name: "Intake", deg: "0–180°", from: "TDC", to: "BDC", down: true, inOpen: true, exOpen: false, gas: "gasAir",
      fill: "var(--gas-air)", text: "Piston moves down. Intake valve open: air is drawn in." },
    { name: "Compression", deg: "180–360°", from: "BDC", to: "TDC", down: false, inOpen: false, exOpen: false, gas: "gasHot",
      fill: "var(--gas-hot)", spray: true, text: "Piston moves up. Both valves closed: the air is squeezed and gets hot. Fuel is injected near the top." },
    { name: "Power", deg: "360–540°", from: "TDC", to: "BDC", down: true, inOpen: false, exOpen: false, gas: "gasBurning",
      fill: "color-mix(in srgb, var(--gas-hot) 70%, var(--fuel))", text: "Piston pushed down by the burning gas. Both valves closed." },
    { name: "Exhaust", deg: "540–720°", from: "BDC", to: "TDC", down: false, inOpen: false, exOpen: true, gas: "gasBurnt",
      fill: "var(--gas-burnt)", text: "Piston moves up. Exhaust valve open: burned gas is pushed out." },
  ];
  function strokes(host) {
    host.classList.add("fig", "fig-strokes");
    const grid = h("div", { class: "fig-strokes-grid" });
    host.appendChild(grid);
    const TOPY = 62, BOTY = 150;                 // piston top at TDC and at BDC
    STROKES.forEach((st, i) => {
      const cell = h("div", { class: "fig-stroke" });
      grid.appendChild(cell);
      // the band above the cylinder holds the first panel's labels (kept in every panel so the four line up)
      const svg = el("svg", { viewBox: "0 -46 170 282", role: "group", "aria-label": `${st.name} stroke: ${st.text}` }, cell);
      const endY = st.down ? BOTY : TOPY, startY = st.down ? TOPY : BOTY;
      const gas = part(st.gas, svg);
      el("rect", { x: 30, y: 48, width: 100, height: endY - 48, fill: st.fill }, gas);
      const wall = part("wall", svg);
      el("rect", { x: 18, y: 48, width: 12, height: 172, fill: "var(--metal)" }, wall);
      el("rect", { x: 130, y: 48, width: 12, height: 172, fill: "var(--metal)" }, wall);
      const head = part("head", svg);
      el("path", { d: "M18 48 V14 H142 V48 H112 V30 H96 V48 H64 V30 H48 V48 Z", fill: "var(--metal)", stroke: "var(--metal-dark)", "stroke-width": 0.8 }, head);
      for (const [k, x, open] of [["intake", 56, st.inOpen], ["exhaust", 104, st.exOpen]]) {
        const v = part(k + "Valve", svg), dy = open ? 10 : 0, c = `var(--${k})`;
        el("rect", { x: x - 2, y: 2 + dy, width: 4, height: 42, fill: c }, v);
        el("path", { d: `M${x - 13} ${48 + dy} L${x + 13} ${48 + dy} L${x + 4} ${41 + dy} L${x - 4} ${41 + dy} Z`, fill: c }, v);
      }
      const inj = part("injector", svg);
      el("rect", { x: 77, y: 0, width: 6, height: 48, fill: "var(--metal-dark)" }, inj);
      if (st.spray) {
        const sp = part("fuelSpray", svg);
        el("path", { d: "M80 48 L70 62 M80 48 L80 64 M80 48 L90 62", stroke: "var(--fuel)", "stroke-width": 3, "stroke-linecap": "round" }, sp);
      }
      const ghost = part("pistonStart", svg);
      el("rect", { x: 32, y: startY, width: 96, height: 40, rx: 3, fill: "none", stroke: "var(--muted)", "stroke-dasharray": "4 3" }, ghost);
      const pis = part("piston", svg);
      el("rect", { x: 32, y: endY, width: 96, height: 40, rx: 3, fill: "var(--metal)", stroke: "var(--metal-dark)" }, pis);
      for (const y of [endY + 6, endY + 12]) el("line", { x1: 32, x2: 128, y1: y, y2: y, stroke: "var(--metal-dark)", "stroke-width": 1.5 }, pis);
      if (i === 0) {
        // first panel: the main parts named on the drawing (the other panels show the same parts)
        el("text", { x: 80, y: endY + 32, "text-anchor": "middle", "font-family": "var(--mono)", "font-size": 12, fill: "var(--ink)", class: "fig-lab" }, pis).textContent = "piston";
        const lab = (name, lines, x, anchor, from, to) => {
          const lg = el("g", { "data-part": name, class: "fig-part", "aria-hidden": "true" }, svg);
          el("line", { x1: from[0], y1: from[1], x2: to[0], y2: to[1], stroke: "var(--muted)", "stroke-width": 0.8, class: "fig-leader" }, lg);
          el("circle", { cx: to[0], cy: to[1], r: 1.6, fill: "var(--ink)" }, lg);
          lines.forEach(([t, y]) => { el("text", { x, y, "text-anchor": anchor, "font-family": "var(--mono)", "font-size": 12, fill: "var(--ink)", class: "fig-lab" }, lg).textContent = t; });
        };
        const dIn = st.inOpen ? 10 : 0, dEx = st.exOpen ? 10 : 0;
        lab("injector", [["injector", -32]], 80, "middle", [80, -28], [80, -1]);
        lab("intakeValve", [["intake", -17], ["valve", -4]], 3, "start", [44, -8], [56, 6 + dIn]);
        lab("exhaustValve", [["exhaust", -17], ["valve", -4]], 167, "end", [118, -8], [104, 6 + dEx]);
      }
      // direction arrow beside the cylinder
      const a1 = st.down ? 70 : 190, a2 = st.down ? 190 : 70;
      el("line", { x1: 157, x2: 157, y1: a1, y2: a2 + (st.down ? -8 : 8), stroke: "var(--ink)", "stroke-width": 2.5 }, svg);
      el("path", { d: st.down ? `M150 ${a2 - 10} L157 ${a2} L164 ${a2 - 10} Z` : `M150 ${a2 + 10} L157 ${a2} L164 ${a2 + 10} Z`, fill: "var(--ink)" }, svg);
      cell.appendChild(h("p", { class: "fig-stroke-cap" },
        `<strong>${i + 1}. ${st.name}</strong> <span class="deg">${st.deg} · ${st.from} to ${st.to}</span><span>${st.text}</span>`));
      attachLabels(svg, cell);
    });
    host.appendChild(h("p", { class: "fig-hint" },
      "Two crankshaft turns (720°) per cycle. Dashed outline: where the piston started the stroke. Hover or tap a part to see what it is."));
  }

  // ---------------------------------------------------------------- figure: timing gears and their marks
  // Illustrative tooth counts: crankshaft 24, idler 30, camshaft 48, injection pump 48 (the camshaft gear has twice the
  // crankshaft gear's teeth; the pump turns at camshaft speed). Each meshing pair has a mark; all are lined up at the
  // start. With these counts the crankshaft-idler marks line up again every 5 crankshaft turns and the idler-camshaft and
  // idler-pump marks every 10, while the crankshaft and camshaft themselves return to their start every 2 turns.
  Object.assign(PARTS, {
    crankGear: ["Crankshaft gear", "Turns with the crankshaft. 24 teeth here (illustrative)."],
    idlerGear: ["Idler gear", "Sits between the crankshaft gear and the gears it drives, so they turn the same way as the crankshaft. It does not change their speed. 30 teeth here (illustrative)."],
    camGear: ["Camshaft gear", "Twice as many teeth as the crankshaft gear (48 here), so the camshaft turns once for every two crankshaft turns."],
    pumpGear: ["Injection pump gear", "Drives the injection pump at camshaft speed (48 teeth here). On an engine like this, its timing is set separately from the camshaft's."],
    gearMark: ["Timing marks", "Marks on meshing timing gears. At assembly each pair is lined up so the camshaft and the pump are timed to the crankshaft."],
    camMarkDue: ["Where the camshaft gear's mark should be", "Shown only while the camshaft gear is one tooth off: where its mark would be if the gear had gone in on its mark. It stays one tooth away from the real mark however far the crankshaft turns."],
  });
  function gearPath(n, m) {
    const rp = n * m / 2, ro = rp + m, rr = rp - 1.25 * m, p = 2 * Math.PI / n, pts = [];
    for (let k = 0; k < n; k++) {
      const c = k * p;
      for (const [f, r] of [[-0.5, rr], [-0.28, rr], [-0.16, ro], [0.16, ro], [0.28, rr]]) {
        const a = c + f * p;
        pts.push(`${(r * Math.cos(a)).toFixed(2)},${(r * Math.sin(a)).toFixed(2)}`);
      }
    }
    return "M" + pts.join("L") + "Z";
  }
  function timingGears(host) {
    host.classList.add("fig", "fig-gears");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const svg = el("svg", { viewBox: "0 0 520 385", role: "group", "aria-label": "Timing gear train: crankshaft gear, idler gear, camshaft gear and injection pump gear with timing marks" }, box);
    const M = 4;
    const G = {
      crank: { n: 24, x: 260, y: 300, part: "crankGear", label: "crankshaft gear", fill: "var(--metal)" },
      idler: { n: 30, x: 260, y: 192, part: "idlerGear", label: "idler gear", fill: "var(--panel)" },
    };
    const toward = (a, deg, dist) => ({ x: a.x + dist * Math.cos(deg * Math.PI / 180), y: a.y + dist * Math.sin(deg * Math.PI / 180) });
    G.cam = Object.assign({ n: 48, part: "camGear", label: "camshaft gear", fill: "var(--metal)" }, toward(G.idler, 200, (30 + 48) * M / 2));
    G.pump = Object.assign({ n: 48, part: "pumpGear", label: "injection pump gear", fill: "color-mix(in srgb, var(--fuel) 35%, var(--panel))" }, toward(G.idler, -20, (30 + 48) * M / 2));
    // speeds relative to the crankshaft (sign: direction) and mesh offsets so teeth interleave with marks aligned at 0
    G.crank.ratio = 1; G.idler.ratio = -24 / 30; G.cam.ratio = 24 / 48; G.pump.ratio = 24 / 48;
    const pitch = g => 360 / g.n;
    const angTo = (a, b) => Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI;
    G.crank.r0 = angTo(G.crank, G.idler);                      // a crank tooth (marked) points at the idler
    const frac = (g, psi) => ((((psi - g.r0) / pitch(g)) % 1) + 1) % 1;
    const mesh = (a, b) => { const beta = angTo(a, b); b.r0 = beta + 180 - pitch(b) * (0.5 - frac(a, beta)); };
    mesh(G.crank, G.idler); mesh(G.idler, G.cam); mesh(G.idler, G.pump);
    // mark pairs: [gear with the tooth mark, gear with the gap mark]
    const PAIRS = [["crank", "idler", "crankshaft–idler"], ["idler", "cam", "idler–camshaft"], ["idler", "pump", "idler–pump"]];
    for (const [k, g] of Object.entries(G)) {
      g.grp = part(g.part, svg);
      g.rot = el("g", {}, g.grp);
      el("path", { d: gearPath(g.n, M), fill: g.fill, stroke: "var(--metal-dark)", "stroke-width": 1 }, g.rot);
      el("circle", { r: g.n * M / 2 - 14, fill: "none", stroke: "var(--metal-dark)", "stroke-width": 0.8, opacity: 0.6 }, g.rot);
      el("circle", { r: 9, fill: "var(--panel)", stroke: "var(--ink)", "stroke-width": 1 }, g.rot);
      el("line", { x1: 0, y1: 0, x2: g.n * M / 2 - 16, y2: 0, stroke: "var(--ink)", "stroke-width": 1.2, opacity: 0.35 }, g.rot);   // spoke shows rotation
    }
    // marks live in their gear's rotating group, at the mesh direction at angle 0
    for (const [a, b] of PAIRS) {
      const ga = G[a], gb = G[b], beta = angTo(ga, gb);
      const la = beta - ga.r0, lb = beta + 180 - gb.r0;          // local angles (no rotation applied yet)
      const ra = ga.n * M / 2 - 6, rb = gb.n * M / 2 - 6;
      const pa = { x: ra * Math.cos(la * Math.PI / 180), y: ra * Math.sin(la * Math.PI / 180) };
      const pb = { x: rb * Math.cos(lb * Math.PI / 180), y: rb * Math.sin(lb * Math.PI / 180) };
      const ma = part("gearMark", ga.rot), mb = part("gearMark", gb.rot);
      el("circle", { cx: pa.x, cy: pa.y, r: 4.5, fill: "var(--brass)", stroke: "var(--ink)", "stroke-width": 0.8 }, ma);
      el("circle", { cx: pb.x, cy: pb.y, r: 4.5, fill: "var(--brass)", stroke: "var(--ink)", "stroke-width": 0.8 }, mb);
    }
    // gear names
    for (const g of Object.values(G)) {
      const t = el("text", { x: g.x, y: g.y + g.n * M / 2 + 22, "text-anchor": "middle", "font-family": "var(--mono)", "font-size": 13, fill: "var(--ink)", "data-part": g.part, class: "fig-part" }, svg);
      t.textContent = g.label;
      if (g === G.cam || g === G.pump) t.setAttribute("y", g.y - g.n * M / 2 - 10);
      if (g === G.idler) t.setAttribute("y", g.y - g.n * M / 2 - 12);
    }
    // Where the camshaft gear's mark should be: drawn only while the gear is one tooth off. It turns with the camshaft as
    // if the gear were on its mark, so the gap between it and the real mark is the error, the same at every crank angle.
    const camMark = (() => { const beta = angTo(G.idler, G.cam), lb = beta + 180 - G.cam.r0, rb = G.cam.n * M / 2 - 6;
      return { x: rb * Math.cos(lb * Math.PI / 180), y: rb * Math.sin(lb * Math.PI / 180) }; })();
    const due = el("g", {}, svg);
    const dueMark = part("camMarkDue", due);
    el("circle", { cx: camMark.x, cy: camMark.y, r: 5.5, fill: "none", stroke: "var(--brass)", "stroke-width": 1.6, "stroke-dasharray": "2.5 2" }, dueMark);
    due.style.display = "none";
    attachLabels(svg, box);
    const side = h("div", { class: "fig-side" });
    host.appendChild(side);
    side.innerHTML = `
      <dl class="fig-readout">
        <div><dt>Crankshaft turns</dt><dd data-r="crank"></dd></div>
        <div><dt>Camshaft and pump turns</dt><dd data-r="cam"></dd></div>
      </dl>
      <ul class="fig-marks" aria-live="polite" data-r="marks"></ul>
      <div class="fig-controls">
        <button type="button" class="primary" data-a="half">+½ crankshaft turn</button>
        <button type="button" data-a="one">+1 crankshaft turn</button>
        <button type="button" data-a="reset">Back to the start</button>
      </div>
      <label class="fig-speed">Turn the crankshaft <input type="range" min="0" max="3600" step="15" value="0" data-a="th"></label>
      <div class="fig-controls"><button type="button" data-a="tooth">Put the camshaft gear on one tooth off</button></div>
      <p class="fig-state" aria-live="polite" data-r="tooth"></p>`;
    const R_ = k => side.querySelector(`[data-r="${k}"]`), slider = side.querySelector('[data-a="th"]');
    const toothBtn = side.querySelector('[data-a="tooth"]');
    // One tooth of the camshaft gear, in camshaft degrees, and what it is in crankshaft degrees: from this drawing's counts.
    const CAM_TOOTH = 360 / G.cam.n, CRANK_PER_TOOTH = CAM_TOOTH / G.cam.ratio;
    let th = 0, teeth = 0, off = 0, slide = 0, busy = false;      // teeth: 0 on its mark, 1 one tooth ahead; off and slide animate the change
    const fmt = x => (Math.round(x * 100) / 100).toString();
    const deg = x => `${fmt(x)}°`;

    // Strip, under the gears (on a phone, between the gears and the controls), so gears and bars are seen together:
    // one cycle (720 crank degrees) counted from where the marks start lined up, which this drawing takes as TDC at the
    // start of the intake stroke. For each valve, a dashed outline where the camshaft gear's mark puts its open period
    // and a solid bar where it is now. Valve events are the cycle figure's (VALVES).
    const stripBox = h("div", { class: "fig-strip fig-tooth-strip" });
    box.appendChild(stripBox);
    const strip = el("svg", { viewBox: "0 0 720 150", role: "img" }, stripBox);
    stripBox.appendChild(h("div", { class: "fig-legend" },
      '<span class="fig-due" style="--c: transparent">Dashed outline: open with the camshaft gear on its mark</span>'));
    if (!document.getElementById("tooth-fig-style")) {
      const st = document.createElement("style");
      st.id = "tooth-fig-style";
      st.textContent = ".fig-tooth-strip { margin-top: 10px; } .fig-tooth-strip svg { cursor: default; touch-action: auto; }"
        + " .fig-legend .fig-due::before { border: 1.5px dashed var(--muted); box-sizing: border-box; }";
      document.head.appendChild(st);
    }
    const sx = d => 10 + 700 * d / 720;
    const spans = (a, b) => { a = wrap(a); b = wrap(b); return a < b ? [[a, b]] : [[a, 720], [0, b]]; };
    const dcLines = [], dcText = [], rowsDue = {}, rowsNow = {};
    [[0, "TDC"], [180, "BDC"], [360, "TDC"], [540, "BDC"], [720, "TDC"]].forEach(([d, t]) => {
      dcLines.push(el("line", { x1: sx(d), x2: sx(d), y1: 2, stroke: "var(--muted)", "stroke-dasharray": "2 3" }, strip));
      const tx = el("text", { x: sx(d), "text-anchor": d === 0 ? "start" : d === 720 ? "end" : "middle", "font-family": "var(--mono)", fill: "var(--muted)" }, strip);
      tx.textContent = t; dcText.push(tx);
    });
    const names = {};
    for (const k of ["intake", "exhaust"]) {
      rowsNow[k] = [0, 1].map(() => el("rect", { rx: 2, fill: `var(--${k})` }, strip));
      rowsDue[k] = [0, 1].map(() => el("rect", { rx: 2, fill: "none", stroke: `var(--${k})`, "stroke-width": 2.5, "stroke-dasharray": "7 5" }, strip));
      // the name at the bar, in the gap the bar leaves in its own row (after the intake's opening, before the exhaust's)
      names[k] = el("text", { x: k === "intake" ? sx(VALVES.intake.close + 15) : sx(VALVES.exhaust.open - 30), "text-anchor": k === "intake" ? "start" : "end",
        "font-family": "var(--mono)", "font-weight": 600, fill: `var(--${k})` }, strip);
      names[k].textContent = k === "intake" ? "Intake" : "Exhaust";
    }
    const cursor = el("line", { y1: 0, stroke: "var(--brass)", "stroke-width": 4 }, strip);
    let BAR = 16, ROW = 0, TOP = 4;
    // Labels keep at least 12 px on screen, whatever the strip's rendered width; the bars grow with them.
    function layout(w) {
      const fs = Math.min(40, Math.max(18, 12 * 720 / (w || 360)));
      BAR = Math.round(fs * 1.1); ROW = 2 * BAR + Math.round(fs * 0.6);
      ["intake", "exhaust"].forEach((k, i) => { names[k].setAttribute("font-size", (fs * 1.1).toFixed(1)); names[k].setAttribute("y", (TOP + i * ROW + BAR + fs * 0.4).toFixed(1)); });
      const bottom = TOP + ROW + 2 * BAR;
      dcLines.forEach(l => { l.setAttribute("y2", bottom + 4); });
      dcText.forEach(t => { t.setAttribute("font-size", fs.toFixed(1)); t.setAttribute("y", (bottom + 6 + fs).toFixed(1)); });
      cursor.setAttribute("y2", bottom + 4);
      strip.setAttribute("viewBox", `0 0 720 ${Math.ceil(bottom + 12 + fs)}`);
      bars();
    }
    function bars() {
      ["intake", "exhaust"].forEach((k, i) => {
        const v = VALVES[k], y = TOP + i * ROW, shift = -off / CAM_TOOTH * CRANK_PER_TOOTH;   // moves with the gear as it turns
        const place = (rs, a, b, yy) => { const s = spans(a, b); rs.forEach((r, j) => {
          r.style.display = s[j] ? "" : "none";
          if (s[j]) { r.setAttribute("x", sx(s[j][0])); r.setAttribute("width", sx(s[j][1]) - sx(s[j][0])); r.setAttribute("y", yy); r.setAttribute("height", BAR); }
        }); };
        place(rowsNow[k], v.open + shift, v.close + shift, y + BAR);
        place(rowsDue[k], v.open, v.close, y);
      });
    }
    // Words for a valve event at crank angle a (0-720, TDC at 0, 360 and 720): degrees before or after the nearest dead centre.
    function at(a) {
      a = wrap(a);
      const c = Math.round(a / 180) * 180, d = a - c, name = c % 360 ? "BDC" : "TDC";
      return Math.abs(d) < 1e-9 ? `at ${name}` : `${deg(Math.abs(d))} ${d < 0 ? "before" : "after"} ${name}`;
    }
    function toothText() {
      if (!teeth) return "The camshaft gear is on its mark: each bar fills its dashed outline.";
      return `One tooth of ${G.cam.n} is ${deg(CAM_TOOTH)} of camshaft, which is ${deg(CRANK_PER_TOOTH)} of crankshaft. `
        + `Every valve now opens and closes ${deg(CRANK_PER_TOOTH)} early, and it stays ${deg(CRANK_PER_TOOTH)} early however far you turn. `
        + "The pistons still follow the crankshaft as before.";
    }
    // The strip's text for a screen reader: the eight angles the bars show.
    function stripLabel() {
      const shift = -teeth * CRANK_PER_TOOTH, ev = (k, e) => at(VALVES[k][e] + shift), was = (k, e) => at(VALVES[k][e]);
      const one = (k, e) => teeth ? `${ev(k, e)} (should be ${was(k, e)})` : was(k, e);
      return `One cycle, 720 crankshaft degrees from TDC, with the camshaft gear ${teeth ? "one tooth off" : "on its mark"}: `
        + `the intake valve opens ${one("intake", "open")} and closes ${one("intake", "close")}; `
        + `the exhaust valve opens ${one("exhaust", "open")} and closes ${one("exhaust", "close")}.`;
    }
    const home = x => { const d = ((x % 360) + 360) % 360; return Math.min(d, 360 - d) < 1e-6; };
    function update() {
      for (const g of Object.values(G)) {
        let x = g.x, y = g.y, r = g.r0 + g.ratio * th;
        if (g === G.cam) {
          const b = angTo(G.idler, G.cam) * Math.PI / 180;
          x += slide * Math.cos(b); y += slide * Math.sin(b); r += off;
        }
        g.rot.setAttribute("transform", `translate(${x.toFixed(3)} ${y.toFixed(3)}) rotate(${r.toFixed(3)})`);
      }
      due.setAttribute("transform", `translate(${G.cam.x} ${G.cam.y}) rotate(${(G.cam.r0 + G.cam.ratio * th).toFixed(3)})`);
      due.style.display = teeth || off || slide ? "" : "none";
      R_("crank").textContent = fmt(th / 360);
      R_("cam").textContent = fmt(th / 720);
      // a gear's own angle from its starting place; the camshaft gear's includes the tooth it was put off by
      const ang = k => G[k].ratio * th + (k === "cam" ? teeth * CAM_TOOTH : 0);
      const aligned = ([a, b]) => home(ang(a)) && home(ang(b));
      const both = home(th) && home(th / 2);                     // crankshaft and camshaft both back where they started
      // with the gear one tooth off, the idler-camshaft marks come round together one tooth apart instead of lined up
      const apart = ([a, b]) => teeth && b === "cam" && home(ang(a)) && home(G.cam.ratio * th);
      const pairText = p => aligned(p) ? "lined up" : apart(p) ? "one tooth apart" : "not lined up";
      let note = "";
      if (!teeth && both && !PAIRS.every(aligned)) note = "Still correctly timed: the gears never slipped. The idler's marks simply have not come round to their start yet; they only matter at assembly.";
      if (teeth && both && !PAIRS.some(apart)) note = "Crankshaft and camshaft are back where they started, and the camshaft gear is still one tooth ahead of its mark.";
      R_("marks").innerHTML = `<li class="${both ? "on" : ""}">crankshaft and camshaft both back ${teeth ? "where they started" : "at the start"}: ${both ? "yes" : "no"}</li>`
        + PAIRS.map(p => `<li class="${aligned(p) ? "on" : ""}">${p[2]} marks: ${pairText(p)}</li>`).join("")
        + (note ? `<li class="note">${note}</li>` : "");
      const w = wrap(th);
      cursor.setAttribute("x1", sx(w)); cursor.setAttribute("x2", sx(w));
      slider.value = th;
    }
    function setTooth() {
      bars();
      strip.setAttribute("aria-label", stripLabel());
      R_("tooth").textContent = toothText();
      toothBtn.textContent = teeth ? "Put the camshaft gear back on its mark" : "Put the camshaft gear on one tooth off";
    }
    // The move at fraction t (0 to 1) of its time, towards `to` teeth: out of mesh (first 15%), turned one tooth with the
    // valve bars moving with it (to 85%), back into mesh. pose() is also how the tests look at frames in between.
    const MOVE_MS = 1600, OUT = 4 * M;
    const ease = x => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, x)));
    function pose(t, to) {
      const from = (1 - to) * CAM_TOOTH, goal = to * CAM_TOOTH;
      slide = t >= 1 ? 0 : OUT * (t < 0.15 ? ease(t / 0.15) : t < 0.85 ? 1 : 1 - ease((t - 0.85) / 0.15));
      off = from + (goal - from) * ease((t - 0.15) / 0.7);
      update(); bars();
    }
    host.toothPose = (t, to) => { pose(t, to); return { slide, off }; };
    // At assembly, with the marks lined up: the camshaft gear is moved out of mesh, turned one tooth and put back.
    // The setting stays until it is changed back, so the crankshaft can be turned with the error in place.
    toothBtn.addEventListener("click", () => {
      if (busy) return;
      busy = true;
      th = 0;
      const to = teeth ? 0 : 1, goal = to * CAM_TOOTH;
      const still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const T = still ? 0 : MOVE_MS, t0 = performance.now();
      // The frames only draw the move; a timer ends it, so the setting is made even where frames are not drawn (a hidden tab).
      let done = false;
      const finish = () => { if (done) return; done = true; pose(1, to); teeth = to; busy = false; update(); setTooth(); };
      const step = now => {
        if (done) return;
        const t = T ? Math.min(1, (now - t0) / T) : 1;
        if (t >= 1) { finish(); return; }
        pose(t, to);
        requestAnimationFrame(step);
      };
      R_("tooth").textContent = to ? "The crankshaft is turned back to where the marks line up; the camshaft gear is moved out of mesh, turned one tooth and put back."
        : "The crankshaft is turned back to where the marks line up; the camshaft gear is moved out of mesh, turned back one tooth onto its mark and put back.";
      update();
      if (T) { requestAnimationFrame(step); setTimeout(finish, T + 100); } else finish();
    });
    slider.addEventListener("input", () => { if (busy) { slider.value = th; return; } th = +slider.value; update(); });
    side.querySelector('[data-a="half"]').addEventListener("click", () => { if (!busy) { th = Math.min(3600, th + 180); update(); } });
    side.querySelector('[data-a="one"]').addEventListener("click", () => { if (!busy) { th = Math.min(3600, th + 360); update(); } });
    side.querySelector('[data-a="reset"]').addEventListener("click", () => { if (!busy) { th = 0; update(); } });
    if (window.ResizeObserver) new ResizeObserver(es => { const w = es[0].contentRect.width; if (w > 0) layout(w); }).observe(stripBox);
    layout(360);
    update(); setTooth();
  }

  const FIGURES = { cycle720, "which-tdc": whichTdc, strokes, "timing-gears": timingGears };
  window.EngineFigures = {
    parts: PARTS,
    // for the isometric figures in l01-3d.js: shared drawing and label helpers, and figure registration
    kit: { el, h, part, attachLabels },
    register(name, fn) { FIGURES[name] = fn; },
    mount(root) {
      (root || document).querySelectorAll("[data-figure]").forEach(n => {
        const f = FIGURES[n.dataset.figure];
        if (f && !n.dataset.mounted) { n.dataset.mounted = "1"; f(n); }
      });
    },
  };
})();
