/* Names practice: learn the names of the parts in a drawing or photo, in small groups (plain browser JS, no
   dependencies). It runs in place on a figure that is already on the page and adds nothing to the figure's own code:
   a new practice is only data. The page calls NamesPractice.mount(root, figures) after the figures are drawn; a
   figures.json entry with a "practice" list gets one "Practice the names" button per set. METHOD.md section 14 says how to
   write a set and how the tutor uses it.

   What the figure must have (figure-kit and photo-figures drawings do): parts marked data-part="key", and for each
   part a label group with the same data-part, aria-hidden="true", and a <text>; a <circle> (dot on the part) and a
   <line> (leader) in it are used if present. A figure that moves by itself has to stop while the practice runs: its
   mount element gets the events "np-start" and "np-stop".

   Rounds, per group: Find ("Tap the X", checked here) -> Name (a part is marked; say its name, show it, "I had it" /
   "Not yet"). Then, after the last group, all of them once more. Meet (names shown, one line each) comes before Find
   only if the learner asks for it at the start, and can be opened during Find. "Name all N from memory", for later days,
   asks Name first (cold), then Find and Name again only for what was missed.
   Nothing is stored or scored, and nothing here is evidence: the tutor asks separately. */
(function () {
  "use strict";
  if (window.NamesPractice) return;
  const NS = "http://www.w3.org/2000/svg";
  const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs || {}) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
  const h = (tag, attrs, text) => { const e = document.createElement(tag); for (const k in attrs || {}) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; };
  const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const low = s => s.charAt(0).toLowerCase() + s.slice(1);
  const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];
  const count = n => WORDS[n] || String(n);
  const CSS = `
.np-launch { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; }
.np-panel { position: sticky; top: 0; z-index: 4; background: var(--panel); border-bottom: 1px solid var(--line); padding: 8px 0 10px; margin-bottom: 10px; display: grid; gap: 8px; align-content: start; min-height: 148px; }
@media (max-width: 760px) { .np-panel { min-height: 204px; } }
.np-panel[hidden], .np-below[hidden], .np-launch[hidden] { display: none; }
.np-panel [role="status"] { display: grid; gap: 4px; }
.np-prompt { margin: 0; font-size: 18px; font-weight: 600; line-height: 1.35; outline: none; }
.np-note { margin: 0; font-size: 15px; line-height: 1.45; min-height: 1.45em; }
.np-left { margin: 0; font-size: 15px; line-height: 1.45; }
.np-first { flex-basis: 100%; display: flex; align-items: center; gap: 10px; min-height: 44px; font-size: 15px; cursor: pointer; }
.np-first input { width: 20px; height: 20px; margin: 0; accent-color: var(--brass); }
.np-btns { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.np-btns button, .np-launch button { min-height: 44px; }
.np-btns .np-exit { margin-left: auto; background: none; border-color: transparent; color: var(--muted); text-decoration: underline; font-weight: 400; }
@media (min-width: 1000px) { .np-foot { display: none; } }
.np-foot:empty { display: none; }
.np-foot { margin-top: 10px; }
.np-nums { display: flex; flex-wrap: wrap; gap: 6px; list-style: none; margin: 8px 0 0; padding: 0; }
.np-nums button { min-width: 44px; min-height: 44px; font-family: var(--mono); font-size: 16px; padding: 0 6px; }
.np-meet { list-style: none; margin: 10px 0 0; padding: 0; display: grid; gap: 4px; max-width: 75ch; }
.np-meet button { display: block; width: 100%; text-align: left; background: none; border: 1px solid transparent; border-left: 3px solid var(--line); border-radius: 0; padding: 6px 10px; font: inherit; font-size: 15px; font-weight: 400; line-height: 1.45; color: var(--ink); min-height: 44px; }
.np-meet button:hover, .np-meet button:focus-visible, .np-meet button.on { border-left-color: var(--brass); background: var(--bg); }
.np-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
@media (max-width: 999px) { .np-on.np-meeting { display: flex; flex-direction: column; } .np-meeting > * { order: 2; } .np-meeting > .np-panel { order: 0; position: static; min-height: 0; margin-bottom: 0; } .np-meeting > .np-below { order: 1; margin-bottom: 8px; } .np-meeting > .np-foot { order: 3; } .np-meeting .np-meet button { padding: 3px 10px; font-size: 14px; line-height: 1.35; } }
@media (min-width: 1000px) { .np-on.np-meeting { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); column-gap: 20px; align-items: start; } .np-meeting > .np-panel { grid-column: 1 / -1; } }
.np-on > header, .np-on .fig-side, .np-on .fig-key, .np-on .fig-key-desc, .np-on .fig-keybox, .np-on .fig-tip, .np-on .fig-hint { display: none !important; }
.np-on .fig { grid-template-columns: 1fr; }
.np-on .fig-engine svg { max-height: min(68vh, 640px); }
.np-on svg text:not(.np-t), .np-on svg .np-lab, .np-on .np-off { display: none; }
.np-on svg .np-lab.np-show, .np-on svg .np-lab.np-show text { display: inline; }
.np-on .fig-part { cursor: default; }
.np-on.np-find svg { cursor: pointer; } .np-on.np-find .fig-part { cursor: pointer; }
.np-on .fig-part.fig-hot { filter: drop-shadow(0 0 2px var(--brass)) drop-shadow(0 0 4px var(--brass)); }
.np-on .fig-iso .fig-part.fig-hot { filter: none; }
.np-badge circle { fill: var(--panel); stroke: var(--ink); }
.np-badge.np-mark circle { fill: var(--brass); }
.np-t { font-family: var(--mono); font-weight: 600; fill: var(--ink); text-anchor: middle; }
.np-badge.np-mark .np-t { fill: var(--panel); }
.np-under { stroke: var(--panel); stroke-opacity: .85; } .np-lead { stroke: var(--ink); } .np-mark .np-lead, .np-mark .np-ring { stroke: var(--brass); }
.np-leads line { pointer-events: none; }
.np-glow { pointer-events: none; }
.np-ring { fill: none; }`;
  const DOT = "fill:#fff;stroke:#111";         // light with a dark edge, so that it shows on bright and on dark metal in both themes

  function Practice(block, host, fig) {
    const sets = fig.practice;
    const launch = h("div", { class: "np-launch" }), panel = h("div", { class: "np-panel", role: "group", "aria-label": "Names practice" }), below = h("div", { class: "np-below" }), foot = h("div", { class: "np-foot np-btns" });
    const live = h("div", { role: "status", "aria-live": "polite" });
    const prompt = h("p", { class: "np-prompt", tabindex: "-1" }), note = h("p", { class: "np-note" }), left = h("p", { class: "np-left" }), btns = h("div", { class: "np-btns" });
    live.append(note, prompt, left);
    panel.append(live, btns);
    panel.hidden = below.hidden = true;
    host.before(launch, panel);
    host.after(below, foot);
    let ringed = [], set = null, svgs = [], labels = [], onTap = null, shown = null, met = null, namesFirst = false;
    sets.forEach((s, i) => { const b = h("button", { type: "button", "data-np-figure": fig.id + (i ? "#" + i : "") }, s.button || "Practice the names"); b.addEventListener("click", () => enter(s)); launch.appendChild(b); });

    // ---- the drawing
    function readLabels() {
      svgs = [...host.querySelectorAll("svg")].map(svg => {
        const vb = svg.getAttribute("viewBox").split(/\s+/).map(Number);
        return { svg, vb, role: svg.getAttribute("role"), tabs: [...svg.querySelectorAll("[tabindex]")], layer: null };
      });
      labels = [];
      svgs.forEach(S => S.svg.querySelectorAll('g[data-part][aria-hidden="true"]').forEach(g => {
        const text = g.querySelector("text");
        if (!text) return;
        g.classList.add("np-lab");
        const dot = g.querySelector("circle"), line = g.querySelector("line"), t = text.getBBox();
        const a = { S, g, part: g.dataset.part };
        if (dot && line) {
          a.x = +dot.getAttribute("cx"); a.y = +dot.getAttribute("cy"); [a.col, a.ly] = [1, 2].map(i => ["x" + i, "y" + i].map(k => +line.getAttribute(k))).sort((p, q) => Math.hypot(q[0] - a.x, q[1] - a.y) - Math.hypot(p[0] - a.x, p[1] - a.y))[0];       // the leader's end away from the dot
          a.side = a.col < a.x ? -1 : 1;
        } else { a.x = t.x + t.width / 2; a.y = t.y + t.height / 2; a.side = 0; }
        labels.push(a);
      }));
      // extra points on a photo (more places where the same kind of part shows), in the photo's own pixels
      const spec = JSON.parse((document.getElementById("photo-data") || { textContent: "{}" }).textContent)[fig.id];
      const img = host.querySelector("svg image");
      if (set.points && spec && img) {
        const n = k => +img.getAttribute(k), [bx, by, bw] = spec.box, s = n("width") / bw, S = svgs[0], cols = labels.filter(l => l.side > 0);
        for (const k in set.points) { const [px, py] = set.points[k].at, x = n("x") + (px - bx) * s, y = n("y") + (py - by) * s; labels.push({ S, g: null, part: k, x, y, ly: y, col: cols[0].col, side: 1, extra: true }); }
      }
      svgs.forEach(S => { S.photo = !!S.svg.querySelector("image"); });
      const used = new Set(set.items.flatMap(i => i.mark));
      svgs.forEach(S => [S.svg, S.svg.parentNode].forEach(n => n.classList.toggle("np-off", !labels.some(l => l.S === S && used.has(l.part)))));
    }
    const photo = () => svgs.some(S => S.photo), pic = () => photo() ? "photo" : "drawing";
    const hot = parts => { svgs.forEach(S => S.svg.querySelectorAll("[data-part]").forEach(n => n.classList.toggle("fig-hot", parts.includes(n.dataset.part)))); };
    function clearLayers() { rings([]); svgs.forEach(S => { if (S.layer) S.layer.remove(); S.layer = null; }); }
    // Meet: a ring round the dot of each lit part. A part on a photo, or an open space, has no drawn shape that could light up.
    function rings(parts) {
      ringed = parts;
      svgs.forEach(S => {
        S.svg.querySelectorAll(".np-glow").forEach(n => n.remove());
        const ls = S.svg.classList.contains("np-off") ? [] : labels.filter(l => l.S === S && l.side && parts.includes(l.part)), m = ls.length && S.svg.getScreenCTM();
        if (!m) return;
        const g = el("g", { class: "np-glow" }, S.svg), px = 1 / Math.hypot(m.c, m.d);       // one screen pixel in the drawing's own units
        ls.forEach(l => [["np-under", 6], ["np-ring", 3]].forEach(([c, w]) => { el("circle", { class: c, cx: l.x, cy: l.y, r: 9 * px, "stroke-width": w * px }, g).style.cssText = "fill:none" + (c === "np-ring" ? ";stroke:var(--brass)" : ""); }));
      });
    }
    function showNames(parts) {        // Meet: the figure's own labels, for these parts only, in the figure's own frame
      shown = null; met = parts; clearLayers();
      svgs.forEach(S => S.svg.setAttribute("viewBox", S.vb.join(" ")));
      labels.forEach(l => { if (l.g) l.g.classList.toggle("np-show", parts.includes(l.part)); });
      svgs.forEach(S => {               // where the figure's own labels come out too small to read, as on a phone, write them larger
        const mine = labels.filter(l => l.S === S && l.g && l.side && parts.includes(l.part));
        const size = mine.length ? parseFloat(getComputedStyle(mine[0].g.querySelector("text")).fontSize) * Math.min(S.svg.getBoundingClientRect().width / S.vb[2], S.svg.getBoundingClientRect().height / S.vb[3]) : 99;
        if (size < 11) drawNames(S, mine);
      });
    }
    // The part of the frame that the drawing itself fills, without its labels.
    function extent(S) {
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      [...S.svg.children].forEach(c => {
        if (c.tagName === "defs" || c.tagName === "image" || c.classList.contains("np-lab") || c.tagName === "text") return;
        const r = c.getBBox(); if (!r.width && !r.height) return;
        x0 = Math.min(x0, r.x); y0 = Math.min(y0, r.y); x1 = Math.max(x1, r.x + r.width); y1 = Math.max(y1, r.y + r.height);
      });
      return [Math.max(x0, S.vb[0]), Math.max(y0, S.vb[1]), Math.min(x1, S.vb[0] + S.vb[2]), Math.min(y1, S.vb[1] + S.vb[3])];
    }
    function drawNames(S, mine) {
      const wrap = (s, n) => s.split(/\s+/).reduce((a, w) => { const last = a[a.length - 1]; if (last != null && (last + " " + w).length <= n) a[a.length - 1] = last + " " + w; else a.push(w); return a; }, []);
      mine.forEach(l => { const t = [...l.g.querySelectorAll("text")].flatMap(x => { const spans = [...x.querySelectorAll("tspan")]; return spans.length ? spans : [x]; }); l.text = t.map(x => x.textContent.trim()).join(" "); l.g.classList.remove("np-show"); });
      const [x0, y0, x1, y1] = extent(S), width = S.svg.parentNode.clientWidth, maxH = parseFloat(getComputedStyle(S.svg).maxHeight) || 640;
      // Letters are 12 px (7.25 px wide each); u is one screen pixel in the drawing's own units.
      const CH = 7.25, GAP = 10, side = d => mine.filter(l => l.side === d), both = side(-1).length && side(1).length;
      const room = (d, n) => { const c = Math.max(0, ...side(d).flatMap(l => wrap(l.text, n).map(s => s.length))); return c ? c * CH + GAP : 2; };
      const n = both && width - room(-1, 13) - room(1, 13) < 200 ? 8 : 13, L = room(-1, n), R = room(1, n);       // shorter lines when names on both sides squeeze the picture
      let u = (x1 - x0) / Math.max(120, width - L - R), top, bottom;
      const tall = l => (l.lines.length * 14 + 5) * u;
      mine.forEach(l => { l.lines = wrap(l.text, n); });
      for (let k = 0; k < 4; k++) {            // the frame must fit the height too, so a tall drawing gets a larger u
        top = y0; bottom = y1;
        [-1, 1].forEach(d => {
          const col = side(d).sort((a, b) => a.ly - b.ly);
          let end = -1e9;
          col.forEach(l => { l.ty = Math.max(l.ly - tall(l) / 2, end); end = l.ty + tall(l); });
          const shift = col.reduce((a, l) => a + l.ly - l.ty - tall(l) / 2, 0) / (col.length || 1);       // spread what was pushed down evenly
          col.forEach(l => { l.ty += shift; top = Math.min(top, l.ty); bottom = Math.max(bottom, l.ty + tall(l)); });
        });
        const need = (bottom - top) / (maxH - 4);
        if (need <= u) break;
        u = need;
      }
      S.layer = el("g", { class: "np-layer" }, S.svg);
      mine.forEach(l => {
        const x = l.side < 0 ? x0 - (GAP - 2) * u : x1 + (GAP - 2) * u, cy = l.ty + tall(l) / 2;
        el("line", { class: "np-under", x1: l.x, y1: l.y, x2: x, y2: cy, "stroke-width": 3 * u }, S.layer);
        el("line", { class: "np-lead", x1: l.x, y1: l.y, x2: x, y2: cy, "stroke-width": u }, S.layer);
        el("circle", { class: "np-dot", cx: l.x, cy: l.y, r: 3.6 * u, "stroke-width": 1.8 * u }, S.layer).style.cssText = DOT;
        l.lines.forEach((s, i) => { const t = el("text", { class: "np-t", x: x + l.side * 2 * u, y: l.ty + (i * 14 + 13) * u, "font-size": 12 * u }, S.layer); t.textContent = s; t.style.textAnchor = l.side < 0 ? "end" : "start"; });
      });
      S.svg.setAttribute("viewBox", [x0 - L * u, top - 2 * u, x1 - x0 + (L + R) * u, bottom - top + 4 * u].map(v => v.toFixed(1)).join(" "));
    }
    // Find and Name: number or "?" badges at the ends of the leaders, with the drawing enlarged into the room the names took
    function showBadges(list) {        // list: [{part, text, mark}]
      shown = list; clearLayers();
      labels.forEach(l => { if (l.g) l.g.classList.remove("np-show"); });
      svgs.forEach(S => { if (!S.svg.classList.contains("np-off")) drawBadges(S, list); });
    }
    function drawBadges(S, list) {
      const mine = list.map(b => labels.filter(l => l.S === S && l.part === b.part).map(l => ({ b, l }))).flat();
      const every = labels.filter(l => l.S === S && numbered(set.items).includes(l.part));       // the frame is the same for every question
      let [x0, y0, x1, y1] = extent(S);
      const grow = (ax, ay, bx, by) => { x0 = Math.min(x0, ax); y0 = Math.min(y0, ay); x1 = Math.max(x1, bx); y1 = Math.max(y1, by); };
      const base = [x0, y0, x1, y1], box = S.svg.getBoundingClientRect();
      const maxH = parseFloat(getComputedStyle(S.svg).maxHeight) || 640, width = S.svg.parentNode.clientWidth || box.width;
      let r = 12;
      for (let i = 0; i < 3; i++) {
        [x0, y0, x1, y1] = base;
        every.forEach(l => { const cx = l.side ? l.col + l.side * r : l.x; grow(cx - r, (l.side ? l.y : l.y - r), cx + r, (l.side ? l.y : l.y + r)); });
        const k = Math.min(width / (x1 - x0 + 8), maxH / (y1 - y0 + 8));
        r = Math.max(10, Math.min(12.5 / k, 22));
      }
      const m = 4;
      // one column per side: level with the part where there is room, never overlapping
      const ys = new Map();
      [-1, 1].forEach(side => {
        const col = every.filter(l => l.side === side).sort((a, b) => a.ly - b.ly), gap = 2 * r + 3;
        let last = -1e9;
        col.forEach(l => { last = Math.max(l.ly, last + gap, y0 + r); ys.set(l, last); });
        let next = Math.max(y1 - r, y0 + r + gap * (col.length - 1)) + gap;
        col.slice().reverse().forEach(l => { const y = Math.min(ys.get(l), next - gap); ys.set(l, y); next = y; });
        if (col.length) { y0 = Math.min(y0, ys.get(col[0]) - r); y1 = Math.max(y1, ys.get(col[col.length - 1]) + r); }
      });
      S.svg.setAttribute("viewBox", [x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m].map(v => v.toFixed(1)).join(" "));
      S.layer = el("g", { class: "np-layer" }, S.svg);
      const u = r / 12, leads = el("g", { class: "np-leads" }, S.layer);      // all leaders lie under all dots, so none crosses out a dot
      mine.forEach(({ b, l }) => {
        const g = el("g", { class: "np-badge" + (b.mark ? " np-mark" : ""), "data-np": b.part }, S.layer);
        const cx = l.side ? l.col + l.side * r : l.x, cy = l.side ? ys.get(l) : l.y;
        if (l.side) {
          const line = { x1: l.x, y1: l.y, x2: cx - l.side * r, y2: cy };
          const lg = el("g", { class: b.mark ? "np-mark" : "" }, leads);
          el("line", Object.assign({ class: "np-under", "stroke-width": 3.6 * u }, line), lg);
          el("line", Object.assign({ class: "np-lead", "stroke-width": (b.mark ? 2 : 1.1) * u }, line), lg);
          el("circle", { class: "np-dot", cx: l.x, cy: l.y, r: 3.8 * u, "stroke-width": 1.8 * u }, g).style.cssText = DOT;
          if (S.photo && b.mark) el("circle", { class: "np-ring", cx: l.x, cy: l.y, r: 11 * u, "stroke-width": 2.4 * u }, g).style.fill = "none";
          // a point on a photo, or an open space that has no drawn shape, needs something to tap
          const bare = ![...S.svg.querySelectorAll(`[data-part="${l.part}"]`)].some(n => !n.closest(".np-lab"));
          if (S.photo || bare) el("circle", { cx: l.x, cy: l.y, r: (bare ? 24 : 15) * u, style: "fill:transparent;stroke:none" }, g);
        }
        const num = el("g", { class: "np-num" }, g);
        el("circle", { cx, cy, r, "stroke-width": 1.4 * u }, num);
        el("text", { class: "np-t", x: cx, y: cy + 5 * u, "font-size": 14 * u }, num).textContent = b.text;
      });
    }
    // Which parts a tap could mean: what is under it, then what is just beside it (thin parts are hard to hit). Only
    // the front part counts at each point, never one hidden behind it. A number, or the dot on a part, is taken exactly.
    function partsAt(e) {
      const ignore = set.ignore || [], reach = e.pointerType === "mouse" ? 2 : 6;
      const front = (x, y) => {
        for (const n of document.elementsFromPoint(x, y)) {
          const p = n.closest && (n.closest("[data-np]") || n.closest("[data-part]"));
          if (!p || !host.contains(p)) continue;
          const key = p.dataset.np || p.dataset.part;
          if (!ignore.includes(key)) return { key, exact: !!p.dataset.np };
        }
        return null;
      };
      const c = front(e.clientX, e.clientY);
      if (c && c.exact) return { top: c.key, near: [c.key] };
      const near = new Set(c ? [c.key] : []);
      for (let a = 0; a < 8; a++) { const f = front(e.clientX + reach * Math.cos(a * Math.PI / 4), e.clientY + reach * Math.sin(a * Math.PI / 4)); if (f && !f.exact) near.add(f.key); }
      return { top: c ? c.key : [...near][0] || null, near: [...near] };
    }
    // While practicing, the figure's own hover and tap labels are off.
    ["pointermove", "pointerleave", "focusin", "focusout", "click"].forEach(t => host.addEventListener(t, e => {
      if (!set || !(e.target.closest && e.target.closest("svg"))) return;
      e.stopPropagation();
      if (t === "click" && onTap) { const p = partsAt(e); if (p.top) onTap(p.top, p.near); else if (block.classList.contains("np-find")) { note.hidden = false; note.textContent = onTap.fix || (photo() ? "Only the dots are checked. Tap one of them, or its number." : "That is not one of the numbered parts. Tap one of them, or its number."); } }
    }, true));
    window.addEventListener("resize", () => { if (!set) return; if (shown) showBadges(shown); else if (met) { const lit = ringed; showNames(met); rings(lit); } });

    // ---- items
    const accepts = it => it.accept || it.mark;
    const numbered = items => [...new Set(items.flatMap(i => i.mark.concat(accepts(i).filter(p => set.points && set.points[p]))))];
    const inGroups = gs => gs.flatMap(g => set.items.filter(i => i.group === g));
    const full = it => it.name + (it.also ? ` (also called ${it.also.join(" or ")})` : "");
    const art = q => (q.it.article || "the") + " " + low(q.word);
    const says = (text, it) => [it.name].concat(it.also || []).some(w => new RegExp("(?<![\\w-])" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?:e?s)?(?![\\w-])", "i").test(text));      // whether the text contains one of its names, also as a plural
    const the = it => (it.article || "the") + " " + low(it.name);

    // ---- the panel
    function say(q, n, hiddenText) {
      note.textContent = n || ""; note.hidden = !n;
      prompt.textContent = q;
      if (hiddenText) prompt.appendChild(h("span", { class: "np-sr" }, " " + hiddenText));
    }
    function buttons(list) {
      btns.textContent = "";
      list.forEach(([text, fn, cls]) => { const b = h("button", { type: "button" }, text); if (cls) b.className = cls; b.addEventListener("click", fn); btns.appendChild(b); });
      const x = h("button", { type: "button", class: "np-exit" }, "Leave practice"); x.addEventListener("click", leave); btns.appendChild(x);
    }
    const focus = n => (n || prompt).focus({ preventScroll: true });
    const firstButton = () => btns.querySelector("button");
    const mode = m => { block.classList.toggle("np-find", m === "find"); block.classList.toggle("np-meeting", m === "meet"); foot.textContent = ""; onTap = null; };
    const top = () => {              // the drawing starts right under the panel, which stays at the top of the window
      const listFirst = block.classList.contains("np-meeting") && getComputedStyle(block).display === "flex";      // Meet on a narrow screen
      const y = (listFirst ? below : host).getBoundingClientRect().top - panel.getBoundingClientRect().height - 10;
      if (y < -4 || y > window.innerHeight * 0.35) window.scrollBy(0, y);
    };

    function enter(s) {
      if (set) leave();                  // start from the figure as it was
      const fold = block.closest("details"); if (fold) fold.open = true;
      (s.setup || []).forEach(sel => { const b = host.querySelector(sel); if (b) b.click(); });
      document.dispatchEvent(new CustomEvent("np-enter", { detail: leave }));       // one practice at a time on a page
      host.dispatchEvent(new CustomEvent("np-start"));
      set = s; namesFirst = false;
      readLabels();
      block.classList.add("np-on");
      launch.hidden = true; panel.hidden = below.hidden = false;
      svgs.forEach(S => { S.svg.setAttribute("aria-hidden", "true"); S.tabs.forEach(n => { n.dataset.npTab = n.getAttribute("tabindex"); n.setAttribute("tabindex", "-1"); }); });
      start();
      top();
    }
    function leave() {
      if (!set) return;
      mode(null); hot([]); clearLayers(); shown = null;
      svgs.forEach(S => {
        S.svg.setAttribute("viewBox", S.vb.join(" ")); S.svg.removeAttribute("aria-hidden"); S.svg.classList.remove("np-off"); S.svg.parentNode.classList.remove("np-off");
        S.tabs.forEach(n => { n.setAttribute("tabindex", n.dataset.npTab); delete n.dataset.npTab; });
      });
      labels.forEach(l => { if (l.g) l.g.classList.remove("np-lab", "np-show"); });
      block.classList.remove("np-on");
      below.textContent = "";
      set = null;
      panel.hidden = below.hidden = true; launch.hidden = false;
      host.dispatchEvent(new CustomEvent("np-stop"));
      focus(firstLaunch());
    }
    const firstLaunch = () => launch.querySelector("button");
    document.addEventListener("np-enter", e => { if (set && e.detail !== leave) { const keep = document.activeElement; leave(); if (keep && keep.focus) keep.focus({ preventScroll: true }); } });

    function start() {
      mode(null); hot([]); below.textContent = "";
      showBadges([]);
      const n = set.items.length, g = set.groups.length;
      say(`${n} names${g > 1 ? `, in ${count(g)} small groups` : ""}.`, "");
      left.textContent = "First you are asked to tap a part, or its number. Then a part is marked: say its name, press “Show the name”, and answer “I had it” or “Not yet”. Nothing is scored or saved.";
      buttons(set.groups.map((t, i) => [g > 1 ? `${i + 1}. ${t}` : "Start", () => begin(i), i ? "" : "primary"]).concat([[FROM_MEMORY(), fromMemory]]));
      const first = h("label", { class: "np-first" }), tick = h("input", { type: "checkbox" });
      tick.checked = namesFirst; tick.addEventListener("change", () => { namesFirst = tick.checked; });
      first.append(tick, "Show me the names first"); btns.prepend(first);
      focus(firstButton());
    }
    const FROM_MEMORY = () => `Name all ${set.items.length} from memory`;
    function begin(gi) {
      const items = inGroups([gi]), title = set.groups.length > 1 ? `${gi + 1}. ${set.groups[gi]}` : set.groups[gi];
      const go = () => find(items, inGroups([...Array(gi + 1).keys()]), title, b => name(gi, b));
      if (namesFirst) meet(items, title, go); else go();
    }
    // ---- Meet: the names shown, before Find if the learner asked for that, or during it. back: what comes after
    function meet(items, title, back) {
      mode("meet"); hot([]);
      showNames([...new Set(items.flatMap(i => i.mark))]);
      say(title, "");
      left.textContent = `Read each name and find it on the ${pic()}. Tap a name to light it up. When you are ready, hide the names.`;
      below.textContent = "";
      const ul = h("ul", { class: "np-meet", "aria-label": "The names in this group" });
      const light = (b, it) => { ul.querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); hot(it.mark); rings(it.mark); };
      const reveal = (b, it) => {       // bring the lit part into view, as far as the tapped name can stay on screen
        const ns = svgs.filter(S => !S.svg.classList.contains("np-off")).map(S => [...S.svg.querySelectorAll("[data-part], .np-ring")].filter(x => x.matches(".np-ring") || (it.mark.includes(x.dataset.part) && !x.closest(".np-lab")))).find(a => a.length) || [];
        const over = Math.max(0, ...ns.map(n => n.getBoundingClientRect().bottom)) + 12 - window.innerHeight;
        if (over > 0) window.scrollBy(0, Math.min(over, b.getBoundingClientRect().top - 8));
      };
      const rows = items.map(it => {
        const li = h("li"), b = h("button", { type: "button" });
        b.append(h("strong", {}, full(it) + ". "), document.createTextNode(it.line), h("span", { class: "np-sr" }, " Where: " + it.mark.map(p => set.where[p]).join("; ")));
        ["click", "focus", "mouseenter"].forEach(t => b.addEventListener(t, () => { light(b, it); if (t === "click") reveal(b, it); }));
        li.appendChild(b); ul.appendChild(li); return b;
      });
      below.appendChild(ul);
      onTap = (p, near) => { const i = items.findIndex(it => it.mark.includes(p)); if (i >= 0) light(rows[i], items[i]); };
      buttons([["Hide the names and try", back, "primary"]]);
      const again = h("button", { type: "button", class: "primary" }, "Hide the names and try"); again.addEventListener("click", back); foot.appendChild(again);      // within reach after scrolling down on a phone
      top(); focus();
    }
    // ---- Find: name -> part
    function find(ask, met, title, next) {
      const parts = shuffle(numbered(met)), no = new Map(parts.map((p, i) => [p, i + 1]));
      const badges = parts.map(p => ({ part: p, text: String(no.get(p)) }));
      const queue = shuffle(ask.map(it => ({ it, word: it.name })));
      queue.push(...shuffle(ask.filter(it => it.ask_also).map(it => ({ it, word: it.also[0], alias: true }))));
      const ul = h("ul", { class: "np-nums", "aria-label": "The numbered parts" });
      parts.forEach((p, i) => {
        const li = h("li"), b = h("button", { type: "button", tabindex: i ? "-1" : "0" }, String(i + 1));
        b.addEventListener("click", () => onTap && onTap(p, [p]));
        li.appendChild(b); ul.appendChild(li);
      });
      ul.addEventListener("keydown", e => {
        const bs = [...ul.querySelectorAll("button")], i = bs.indexOf(document.activeElement);
        const j = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: bs.length - 1 }[e.key];
        if (j == null || i < 0) return;
        e.preventDefault();
        const k = Math.max(0, Math.min(bs.length - 1, j));
        bs.forEach((b, x) => { b.tabIndex = x === k ? 0 : -1; }); bs[k].focus();
      });
      const tell = p => {                       // what was tapped, if the learner has met it
        const owner = met.filter(it => it.mark.includes(p) || (set.points && set.points[p] && accepts(it).includes(p))).sort((a, b) => a.mark.length - b.mark.length)[0]
          || met.filter(it => accepts(it).includes(p)).sort((a, b) => accepts(a).length - accepts(b).length)[0];
        if (owner) return `You tapped ${owner.mark.length < 2 ? "" : owner.whole ? "part of " : "one of "}${the(owner)}.`;
        return set.items.some(it => it.mark.includes(p)) ? "You tapped a part from a later group." : "You tapped something that is not in this practice.";
      };
      let before = "", last = null;
      function ask1() {
        if (!queue.length) { next({ note: before, it: last }); return; }
        const q = queue[0], goal = accepts(q.it);
        hot([]); showBadges(badges);
        ul.querySelectorAll("button").forEach((b, i) => b.setAttribute("aria-label", `Part ${i + 1}: ${set.where[parts[i]]}`));
        say(`Tap ${art(q)}.`, before);
        left.textContent = `Tap ${photo() ? "its dot on the photo" : "it on the drawing"}, or its number. ${queue.length} left in this round.`;
        onTap = (p, near) => {
          if (near.some(x => goal.includes(x))) {
            before = `Yes: ${low(full(q.it))}. ${it1(q.it)}`;
            last = q.it; queue.shift(); ask1(); return;
          }
          queue.push(queue.shift());
          const mark = q.it.any ? goal.filter(x => no.has(x)) : q.it.mark;      // "any": several of one kind; otherwise the pieces of one part
          hot(mark); showBadges(badges.map(b => Object.assign({}, b, { mark: mark.includes(b.part) })));
          say(`${mark.length === 1 ? "The marked one is" : q.it.any ? "Each marked one is" : "The marked ones, together, are"} ${art(q)}${q.alias ? `, another name for ${the(q.it)}` : ""}. Tap ${mark.length > 1 ? "one of them" : "it"} to go on.`, tell(p));
          left.textContent = (q.it.also && !q.alias ? `Also called ${q.it.also.join(" or ")}. ` : "") + q.it.line;      // the learner may never have seen this name explained
          before = "";
          const here = [...ul.querySelectorAll("button")];
          if (here.includes(document.activeElement)) { const b = here[no.get(mark[0]) - 1]; here.forEach(x => { x.tabIndex = x === b ? 0 : -1; }); b.setAttribute("aria-label", `Part ${no.get(mark[0])}, marked: ${set.where[mark[0]]}`); b.focus({ preventScroll: true }); }
          const fix = mark.length > 1 ? "Tap a marked one, or its number." : "Tap the marked one, or its number.";
          onTap = (p2, near2) => { if (near2.some(x => goal.includes(x))) ask1(); else { note.hidden = false; note.textContent = fix; } };
          onTap.fix = fix;
        };
      }
      function open() {                // also after a look at the names: same numbers, and what is left to find
        mode("find"); below.textContent = ""; below.appendChild(ul); before = "";
        buttons([["Show me the names", () => meet(ask, title, open)]]);
        ask1();
        top(); focus();
      }
      open();
    }
    const it1 = it => it.line;
    // ---- Name: part -> name. queue: [{it, need}] (need = how many times right before it leaves)
    function names(queue, o) {
      mode(null); below.textContent = "";
      const pool = shuffle(o.pool || [...new Set(queue.map(x => x.it))]), asked = [];
      let before = "";
      if (o.first) {                   // what Find just confirmed stays on screen, so its name must not be the first one asked
        const other = it => it !== o.first.it, safe = it => other(it) && !says(o.first.note, it), ok = pool.some(safe) ? safe : other;
        before = ok === safe ? o.first.note : "Yes, that was right.";
        const i = queue.findIndex(x => ok(x.it));
        if (i > 0) queue.unshift(queue.splice(i, 1)[0]);
        else if (i < 0) queue.unshift({ it: pool.find(ok), need: 1, full: 1, extra: true });
      }
      if (o.intro) before = o.intro;
      // A name comes back only after two others; when fewer are left, names already done fill in.
      function back(q, at) {
        const others = pool.filter(it => it !== q.it && !queue.some(x => x.it === it)).sort((a, b) => asked.lastIndexOf(b) - asked.lastIndexOf(a));   // longest ago last
        while (queue.length < 2 && others.length) queue.push({ it: others.pop(), need: 1, full: 1, extra: true });
        queue.splice(Math.max(Math.min(2, queue.length), Math.min(at, queue.length)), 0, q);
      }
      function ask1() {
        while (queue.length && queue.every(x => x.extra)) queue.shift();
        if (!queue.length) { o.done(); return; }
        asked.push(queue[0].it);
        const q = queue[0], mark = q.it.any ? shuffle(accepts(q.it)).slice(0, 1) : q.it.mark;
        hot(mark); showBadges(mark.map(p => ({ part: p, text: "?", mark: true })));
        say(mark.length > 1 ? "What are these, taken together, called?" : "What is this called?", before, "Marked: " + mark.map(p => set.where[p]).join("; ") + ".");
        left.textContent = `Say the name, then press “Show the name”. ${queue.filter(x => !x.extra).length} left in this round.`;
        buttons([["Show the name", () => {
          say(full(q.it) + ".", "");
          left.textContent = q.it.line;
          buttons([["I had it", () => {
            queue.shift(); q.need--; before = "";
            if (q.need > 0) back(q, queue.length);
            ask1();
          }, "primary"], ["Not yet", () => {
            queue.shift(); q.extra = false;
            if (o.missed) o.missed.push(q.it);
            else { q.need = q.full; back(q, o.ordered ? queue.length : 2); }
            before = o.missed || o.ordered ? "That one comes back at the end." : "That one comes round again shortly.";
            ask1();
          }]]);
          focus(firstButton());
        }, "primary"]]);
        focus(firstButton());
      }
      ask1();
      top();
    }
    const Q = (items, need) => items.map(it => ({ it, need, full: need }));
    function name(gi, first) {
      const earlier = gi ? shuffle(inGroups([gi - 1])) : [];
      names(Q(earlier, 1).concat(Q(shuffle(inGroups([gi])), 2)), { first, done: () => groupDone(gi) });
    }
    function end(q, n, small, list) {
      mode(null); hot([]); showBadges([]); below.textContent = "";
      say(q, n); left.textContent = small; buttons(list); top(); focus(firstButton());
    }
    const LATER = () => `Coming back in a day or two, and again about a week later, helps the names stay. “${FROM_MEMORY()}” is made for that.`;
    const stop = done => end("Good place to stop.", "", `Tell your tutor what you finished: ${done}. ${LATER()}`, []);
    function groupDone(gi) {
      const last = gi === set.groups.length - 1, title = set.groups[gi];
      if (!last) end("That group is done.", "", "Go on, or stop here. Both are fine.", [[`Next group: ${low(set.groups[gi + 1])}`, () => begin(gi + 1)], ["Stop here for today", () => stop(`group ${gi + 1}, ${low(title)}`)]]);
      else if (set.groups.length > 1) end("That was the last group.", "", `One more pass takes all ${set.items.length}${set.order ? " in order, " + set.order : " together"}.`, [[`All ${set.items.length}${set.order ? ", in order" : ""}`, inOrder], ["Stop here for today", () => stop("all the groups")]]);
      else allDone();
    }
    function inOrder() { names(Q(set.items, 1), { ordered: true, done: allDone }); }
    function fromMemory() {
      const missed = [];
      names(Q(shuffle(set.items), 1), { missed, intro: "No names are shown first. Any you miss come back at the end.", done: () => {
        if (!missed.length) { allDone(); return; }
        find(missed, set.items, "The names you missed", first => names(Q(shuffle(missed), 1), { first, pool: set.items, done: allDone }));
      } });
    }
    function allDone() {
      const list = (set.next || []).map(x => [x.text, () => { const go = document.querySelector(`[data-np-figure="${x.figure}"]`); leave(); if (go) go.click(); }]);
      end("You have named all of them.", set.closing || "", LATER() + " Tell your tutor you have finished.", list.concat([["Start again", start]]));
    }
  }

  window.NamesPractice = {
    mount(root, figures) {
      const todo = figures.filter(f => f.practice);
      if (!todo.length) return;
      document.head.appendChild(h("style", {}, CSS));
      todo.forEach(f => {
        const host = root.querySelector(`[data-figure="${f.id}"]`);
        if (host && host.dataset.mounted && !host.dataset.practice && !host.querySelector(".pf-missing")) { host.dataset.practice = "1"; Practice(host.closest(".fig-block"), host, f); }
      });
    },
  };
})();
