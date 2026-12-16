/* Shared helpers for lesson figure modules (plain browser JS, no dependencies).
   A module registers its figures with FigureKit.register(name, fn); the lesson page calls FigureKit.mountAll(root),
   which runs fn(node) for each <div data-figure="name">. Labels: hover, tap or keyboard focus on a [data-part] element
   shows its name and description from the module's parts table. */
(function () {
  "use strict";
  if (window.FigureKit) return;
  const NS = "http://www.w3.org/2000/svg";
  const STYLED = { fill: "fill", stroke: "stroke", "font-family": "fontFamily" };
  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) {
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
  function part(parts, name, parent) {
    return el("g", { "data-part": name, role: "img", "aria-label": parts[name][0], class: "fig-part" }, parent);
  }
  // Tooltip for [data-part] elements in svg: hover (mouse) or tap shows; a tap pins until the next tap elsewhere.
  function attachLabels(svg, host, parts) {
    const tip = h("div", { class: "fig-tip", role: "status", "aria-live": "polite" });
    tip.hidden = true;
    host.appendChild(tip);
    let pinned = null;
    function show(name, evt) {
      const [title, text] = parts[name];
      tip.innerHTML = "<strong></strong><span></span>";
      tip.firstChild.textContent = title; tip.lastChild.textContent = text;
      tip.hidden = false;
      const hr = host.getBoundingClientRect();
      const r = evt && evt.clientX != null ? { x: evt.clientX, y: evt.clientY } :
        (() => { const b = evt.target.getBoundingClientRect(); return { x: b.left + b.width / 2, y: b.top }; })();
      const w = Math.min(260, hr.width - 16);
      tip.style.width = w + "px";
      tip.style.left = Math.max(8, Math.min(hr.width - w - 8, r.x - hr.left + 14)) + "px";
      tip.style.top = Math.max(8, r.y - hr.top + 14) + "px";
      svg.querySelectorAll("[data-part]").forEach(n => n.classList.toggle("fig-hot", n.dataset.part === name));
    }
    function hide() {
      if (pinned) { show(pinned, { target: svg.querySelector(`[data-part="${pinned}"]`) }); return; }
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
  }
  // A small parts list under a drawing: one tab stop, arrow keys move, focus or tap shows the description.
  function partsKey(host, parts, names) {
    const list = h("ul", { class: "fig-key", "aria-label": "Parts in the drawing" });
    const desc = h("p", { class: "fig-key-desc" });
    names.forEach((name, i) => {
      const li = h("li");
      const b = h("button", { type: "button", tabindex: i ? -1 : 0 });
      b.textContent = parts[name][0];
      const say = () => { desc.innerHTML = "<strong></strong> "; desc.firstChild.textContent = parts[name][0] + "."; desc.appendChild(document.createTextNode(parts[name][1])); };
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
  // Slider-crank geometry. theta in degrees from TDC; a = crank radius; R = rod length / crank radius.
  // Returns piston-pin height above the crank axis, the crankpin position, and the rod angle.
  function sliderCrank(theta, a, R) {
    const t = theta * Math.PI / 180, l = R * a;
    const s = a * Math.cos(t) + Math.sqrt(l * l - a * a * Math.sin(t) ** 2);
    return { s, cx: a * Math.sin(t), cy: a * Math.cos(t), l };
  }
  /* A move that proves a point, on one press: it plays through (o.frame(p), p from 0 to 1 over o.T ms), stays long enough
     to compare, fades out, and the button comes back. No undo. The ending sentence o.done (a string, or a function called
     when the move is complete) goes into the figure's live line and stays there. With reduced motion the end state shows
     at once, holds (o.hold ms, or 2.2 s), then clears. The button keeps its place and the keyboard focus while out of sight. The drawn copies
     live in `layer`, which is cleared afterwards; a names practice on the figure, or stop() from the figure, ends the
     move cleanly at once. First written for Lesson 2's figures, which use it unchanged. */
  const HOLD = 2200, FADE = 700;
  function oneMove(host, btn, state, layer, o) {
    let run = null;
    const show = v => { btn.style.opacity = v ? "" : "0"; btn.style.pointerEvents = v ? "" : "none"; btn.setAttribute("aria-disabled", String(!v)); };
    const stop = () => {
      if (!run) return;
      run = null;
      layer.style.display = "none"; layer.style.opacity = "";
      if (o.clear) o.clear();
      show(true);
    };
    btn.addEventListener("click", () => {
      if (run) return;
      const me = run = {};
      show(false);
      const still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const t0 = performance.now(), T = still ? 0 : o.T, F = still ? 0 : FADE;
      let said = false;
      if (o.start) o.start();
      o.frame(still ? 1 : 0);
      layer.style.opacity = "1"; layer.style.display = "";
      const step = now => {
        if (run !== me) return;
        const dt = Math.max(0, now - t0), p = T ? Math.min(1, dt / T) : 1;
        o.frame(p);
        if (p === 1 && !said) { said = true; state.textContent = typeof o.done === "function" ? o.done() : o.done; }
        const out = dt - T - (o.hold || HOLD);
        if (out < F) { if (out > 0) layer.style.opacity = (1 - out / F).toFixed(3); requestAnimationFrame(step); return; }
        stop();
      };
      requestAnimationFrame(step);
    });
    host.addEventListener("np-start", stop);
    return { stop };
  }
  const registry = {};
  window.FigureKit = {
    el, h, part, attachLabels, partsKey, sliderCrank, oneMove,
    register(name, fn) { registry[name] = fn; },
    mountAll(root) {
      (root || document).querySelectorAll("[data-figure]").forEach(n => {
        const f = registry[n.dataset.figure];
        if (f && !n.dataset.mounted) { n.dataset.mounted = "1"; f(n); }
      });
    },
  };
})();
