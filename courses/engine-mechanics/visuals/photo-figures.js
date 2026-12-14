/* Photo figures: a real photo or a scanned manual drawing with our labels drawn over it (plain browser JS, no
   dependencies). The page builder (tools/build_site.py) reads each figures.json entry's "photo" object, inlines the
   image from the local course sources as a data URI and puts it in <script id="photo-data">; this module draws it.
   Label points and the crop are in the source image's pixels. Each label: a dot on the part, a leader to a label
   column beside the image, and a description on hover, tap or keyboard focus (also in the parts list under it).
   Under the image: who made it, its license, where it comes from and what we changed. If the image is not on this
   computer, a placeholder says so and the parts list and credit still show. */
(function () {
  "use strict";
  if (window.PhotoFigures) return;
  const NS = "http://www.w3.org/2000/svg";
  const W = 680, FONT = 13, CH = 7.8, ROW = 22, GAP = 14, MAXH = 560;
  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) {
      if ((k === "fill" || k === "stroke" || k === "font-family") && String(attrs[k]).includes("var(")) e.style[k === "font-family" ? "fontFamily" : k] = attrs[k];
      else e.setAttribute(k, attrs[k]);
    }
    if (parent) parent.appendChild(e);
    return e;
  }
  function h(tag, attrs, text) {
    const e = document.createElement(tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }
  let styled = false;
  function addStyle() {
    if (styled) return;
    styled = true;
    const s = document.createElement("style");
    s.textContent = `
.fig.fig-photo { grid-template-columns: 1fr; }
.fig-photo .fig-engine svg { max-height: none; }
.pf-frame { fill: none; stroke: var(--line); stroke-width: 1; }
.pf-lab text { paint-order: stroke; }
.fig-photo .fig-part.fig-hot { filter: none; }
.fig-photo .fig-hot .pf-dot { r: 6.5; }
.fig-photo .fig-hot text { font-weight: 600; }
.fig-photo .fig-hot .pf-leader { stroke: var(--brass); stroke-width: 1.8; }
.pf-missing { border: 2px dashed var(--line); border-radius: 8px; padding: 28px 18px; color: var(--muted); text-align: center; font-size: 15px; }
.pf-credit { font-size: 12.5px; color: var(--muted); margin: 8px 0 0; line-height: 1.5; }
.pf-credit a { color: inherit; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .pf-drawing { filter: invert(0.9) hue-rotate(180deg); } }
:root[data-theme="dark"] .pf-drawing { filter: invert(0.9) hue-rotate(180deg); }`;
    document.head.appendChild(s);
  }
  // Tooltip for [data-part] elements: hover (mouse) or tap shows; a tap pins it until the next tap elsewhere.
  function attachTips(svg, host, parts) {
    const tip = h("div", { class: "fig-tip", role: "status", "aria-live": "polite" });
    tip.hidden = true;
    host.appendChild(tip);
    let pinned = null;
    function show(name, evt) {
      const p = parts[name];
      tip.innerHTML = "<strong></strong><span></span>";
      tip.firstChild.textContent = p.name; tip.lastChild.textContent = p.text;
      tip.hidden = false;
      const hr = host.getBoundingClientRect();
      const r = evt && evt.clientX != null ? { x: evt.clientX, y: evt.clientY } :
        (() => { const b = svg.querySelector(`[data-part="${name}"]`).getBoundingClientRect(); return { x: b.left + b.width / 2, y: b.top }; })();
      const w = Math.min(280, hr.width - 16);
      tip.style.width = w + "px";
      tip.style.left = Math.max(8, Math.min(hr.width - w - 8, r.x - hr.left + 14)) + "px";
      tip.style.top = Math.max(8, r.y - hr.top + 14) + "px";
      svg.querySelectorAll("[data-part]").forEach(n => n.classList.toggle("fig-hot", n.dataset.part === name));
    }
    function hide() {
      if (pinned) { show(pinned); return; }
      tip.hidden = true;
      svg.querySelectorAll(".fig-hot").forEach(n => n.classList.remove("fig-hot"));
    }
    svg.addEventListener("pointermove", e => {
      if (e.pointerType !== "mouse") return;
      const p = e.target.closest && e.target.closest("[data-part]");
      if (p) show(p.dataset.part, e); else hide();
    });
    svg.addEventListener("pointerleave", hide);
    svg.addEventListener("click", e => {
      const p = e.target.closest && e.target.closest("[data-part]");
      if (p) { pinned = p.dataset.part; show(pinned, e); } else { pinned = null; hide(); }
    });
    svg.addEventListener("focusin", e => { const p = e.target.closest && e.target.closest("[data-part]"); if (p) show(p.dataset.part); });
    svg.addEventListener("focusout", () => { if (!pinned) hide(); });
    return name => { pinned = name; if (name) show(name); else hide(); };
  }
  // Parts list under the drawing: one tab stop, arrow keys move, focus or tap shows the description and lights the label.
  function partsKey(host, labels, light) {
    const list = h("ul", { class: "fig-key", "aria-label": "Labelled parts" });
    const desc = h("p", { class: "fig-key-desc" });
    labels.forEach((l, i) => {
      const li = h("li");
      const b = h("button", { type: "button", tabindex: i ? -1 : 0 }, l.name);
      const say = () => { desc.innerHTML = "<strong></strong> "; desc.firstChild.textContent = l.name + "."; desc.appendChild(document.createTextNode(l.text)); if (light) light(l.part); };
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
  function credit(c) {
    const p = h("p", { class: "pf-credit" });
    const link = (text, href) => { if (!href) return document.createTextNode(text); const a = h("a", { href, target: "_blank", rel: "noopener" }, text); return a; };
    const add = x => p.appendChild(typeof x === "string" ? document.createTextNode(x) : x);
    add((c.kind === "drawing" ? "Drawing: " : "Photo: ") + c.title + (c.author ? ", by " + c.author : "") + ". ");
    add("License: "); add(link(c.license, c.license_url)); add(". ");
    add("Source: "); add(link(c.source, c.source_url)); add(". ");
    if (c.changes) add(c.changes + " ");
    if (c.share_alike) add(`This labelled version is shared under the same license (${c.license}).`);
    return p;
  }
  // Labels go in a column on the right (or the left, for "side": "left"), in the order of their points from top to
  // bottom, at least ROW apart; a label stays level with its point where it can.
  function columnYs(items, top, bottom) {
    items.sort((a, b) => (a.order ?? a.y) - (b.order ?? b.y));
    let last = -1e9;
    items.forEach(it => { it.ly = Math.max(it.y + (it.dy || 0), last + ROW, top); last = it.ly; });
    let next = 1e9;
    for (let i = items.length - 1; i >= 0; i--) { items[i].ly = Math.min(items[i].ly, next - ROW, bottom); next = items[i].ly; }
  }
  function draw(host, id, spec) {
    addStyle();
    host.classList.add("fig", "fig-photo");
    const box = h("div", { class: "fig-engine" });
    host.appendChild(box);
    const labels = spec.labels || [];
    const parts = {};
    labels.forEach(l => { parts[l.part] = l; });
    if (!spec.src) {
      box.appendChild(h("div", { class: "pf-missing", role: "note" }, spec.missing || "Photo not available on this machine."));
      partsKey(box, labels);
      if (spec.credit) box.appendChild(credit(spec.credit));
      return;
    }
    const [cx, cy, cw, ch] = spec.crop || spec.box;
    const width = l => CH * l.name.length;
    const left = labels.filter(l => l.side === "left"), right = labels.filter(l => l.side !== "left");
    const lw = left.length ? Math.max(...left.map(width)) + GAP : 0, rw = right.length ? Math.max(...right.map(width)) + GAP : 0;
    let iw = Math.min(spec.image_width || 1e9, W - lw - rw - 2 * GAP - 8);
    let ih = iw * ch / cw;
    if (ih > MAXH) { ih = MAXH; iw = ih * cw / ch; }
    const used = lw + rw + iw + (lw ? GAP : 0) + (rw ? GAP : 0);
    const ix = (W - used) / 2 + lw + (lw ? GAP : 0), iy = 10, s = iw / cw;
    const H = Math.ceil(iy + ih + 12);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "group", "aria-label": spec.alt || "Labelled photo" }, box);
    const clip = el("clipPath", { id: `pf-clip-${id}` }, el("defs", {}, svg));
    el("rect", { x: ix, y: iy, width: iw, height: ih }, clip);
    const [bx, by, bw, bh] = spec.box;
    el("image", { href: spec.src, x: ix + (bx - cx) * s, y: iy + (by - cy) * s, width: bw * s, height: bh * s,
      preserveAspectRatio: "none", "clip-path": `url(#pf-clip-${id})`, class: spec.kind === "drawing" ? "pf-drawing" : "" }, svg);
    el("rect", { x: ix, y: iy, width: iw, height: ih, class: "pf-frame" }, svg);
    const P = l => [ix + (l.at[0] - cx) * s, iy + (l.at[1] - cy) * s];
    // hit areas on the parts themselves (announced to screen readers)
    labels.forEach(l => {
      const [x, y] = P(l);
      const g = el("g", { "data-part": l.part, role: "img", "aria-label": `${l.name}: ${l.text}`, class: "fig-part", tabindex: 0 }, svg);
      el("circle", { cx: x, cy: y, r: 13, fill: "transparent" }, g);
    });
    // labels on the top layer, hidden from screen readers (the hit areas are announced)
    const place = (items, side) => {
      const its = items.map(l => { const [x, y] = P(l); return { l, x, y, dy: l.dy, order: l.order }; });
      columnYs(its, iy + 8, iy + ih - 4);
      its.forEach(it => {
        const lx = side === "left" ? ix - GAP : ix + iw + GAP;
        const g = el("g", { "data-part": it.l.part, class: "fig-part pf-lab", "aria-hidden": "true" }, svg);
        el("line", { x1: it.x, y1: it.y, x2: side === "left" ? lx + 4 : lx - 4, y2: it.ly, stroke: "var(--panel)", "stroke-width": 3.2, "stroke-linecap": "round", opacity: 0.85 }, g);
        el("line", { x1: it.x, y1: it.y, x2: side === "left" ? lx + 4 : lx - 4, y2: it.ly, stroke: "var(--ink)", "stroke-width": 1.2, class: "pf-leader" }, g);
        el("circle", { cx: it.x, cy: it.y, r: 4.5, fill: "var(--brass)", stroke: "var(--panel)", "stroke-width": 1.8, class: "pf-dot" }, g);
        const t = el("text", { x: lx, y: it.ly + 4.5, "font-family": "var(--mono)", "font-size": FONT, fill: "var(--ink)", "text-anchor": side === "left" ? "end" : "start" }, g);
        t.textContent = it.l.name;
      });
    };
    place(right, "right");
    place(left, "left");
    const light = attachTips(svg, box, parts);
    partsKey(box, labels, light);
    if (spec.credit) box.appendChild(credit(spec.credit));
  }
  let data = null;
  window.PhotoFigures = {
    mount(root) {
      if (!data) {
        const s = document.getElementById("photo-data");
        data = s ? JSON.parse(s.textContent) : {};
      }
      (root || document).querySelectorAll("[data-figure]").forEach(n => {
        const spec = data[n.dataset.figure];
        if (spec && !n.dataset.mounted) { n.dataset.mounted = "1"; draw(n, n.dataset.figure, spec); }
      });
    },
  };
})();
