// The lesson page's own behaviour. Before it, lesson_page.py puts FIGURE_JS, markTerms and autoplayFigures from build_site.py, and build_site's
// wording of the tutor messages (chunkPrompts, tiePrompts, HINT), which read the object `data`. FIGS and TERMS are the figures and
// glossary words of this page. Nothing is stored except the reader's light or dark choice.
(() => {
  const art = document.getElementById("lesson");
  markTerms(art, TERMS);
  mountFigures(art, FIGS);
  // steps: open all, and everything opens for print
  document.querySelectorAll(".ex").forEach(ex => {
    const runs = ex.querySelectorAll(".steps"), d = [...ex.querySelectorAll(".steps details")], b = document.createElement("button");
    if (!runs.length) return;
    const sync = () => { b.textContent = d.every(x => x.open) ? "Hide all steps" : "Show all steps"; };
    b.type = "button"; b.className = "all"; runs[0].before(b); sync();
    b.addEventListener("click", () => { const on = !d.every(x => x.open); d.forEach(x => { x.open = on; }); });
    d.forEach(x => x.addEventListener("toggle", sync));
  });
  // a link to a place inside a closed box (a fold of figures, a step) opens the box first
  const reveal = id => { const t = id && document.getElementById(decodeURIComponent(id)); for (let d = t && t.closest("details:not([open])"); d; d = d.parentElement.closest("details:not([open])")) d.open = true; };
  document.addEventListener("click", e => { const a = e.target.closest('a[href^="#"]'); if (a) reveal(a.hash.slice(1)); });
  addEventListener("hashchange", () => { reveal(location.hash.slice(1)); const t = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) t.scrollIntoView(); });
  reveal(location.hash.slice(1));
  // a table wider than its box: reachable by keyboard, with an edge fade until its end
  document.querySelectorAll(".table").forEach(t => {
    const sync = () => { const more = t.scrollWidth > t.clientWidth + 1; t.classList.toggle("more", more); t.classList.toggle("end", t.scrollLeft + t.clientWidth >= t.scrollWidth - 1);
      if (more) { t.tabIndex = 0; t.setAttribute("role", "region"); t.setAttribute("aria-label", "Table, scrolls sideways"); } else { t.removeAttribute("tabindex"); t.removeAttribute("role"); t.removeAttribute("aria-label"); } };
    t.addEventListener("scroll", sync, { passive: true }); addEventListener("resize", sync); sync();
  });
  addEventListener("beforeprint", () => document.querySelectorAll(".ex details").forEach(d => { d.open = true; }));
  // a source number shows its note on hover, focus or tap; Escape or a tap elsewhere closes it. The link still leads to the
  // notes list for a mouse click or the keyboard.
  const tip = document.createElement("div"); tip.className = "gl-tip"; tip.setAttribute("role", "tooltip"); tip.hidden = true; document.body.append(tip);
  let pinned = null, touch = false;
  const show = a => { tip.textContent = a.dataset.note; tip.hidden = false; const r = a.getBoundingClientRect();
    tip.style.left = Math.max(12, Math.min(innerWidth - tip.offsetWidth - 12, r.left)) + scrollX + "px"; tip.style.top = r.bottom + scrollY + 8 + "px"; };
  const hide = () => { tip.hidden = true; pinned = null; };
  document.querySelectorAll(".fn a").forEach(a => {
    a.addEventListener("pointerdown", e => { touch = e.pointerType !== "mouse"; });
    a.addEventListener("mouseenter", () => { if (!touch) show(a); });
    a.addEventListener("mouseleave", () => { if (pinned !== a) tip.hidden = true; });
    a.addEventListener("focus", () => show(a));
    a.addEventListener("blur", () => { if (pinned !== a) tip.hidden = true; });
    a.addEventListener("click", e => {
      if (!touch) return;
      e.preventDefault(); e.stopPropagation(); touch = false;
      if (pinned === a) hide(); else { pinned = a; show(a); }
    });
  });
  document.addEventListener("click", () => { if (pinned) hide(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !tip.hidden) hide(); });
  // light or dark: starts as the system has it; the reader's choice is kept in this browser only
  const root = document.documentElement, tb = document.querySelector(".theme"), sys = matchMedia("(prefers-color-scheme: dark)");
  const dark = () => root.dataset.theme ? root.dataset.theme === "dark" : sys.matches;
  const name = () => { tb.querySelector(".theme-t").textContent = dark() ? "Light mode" : "Dark mode"; };
  tb.addEventListener("click", () => { root.dataset.theme = dark() ? "light" : "dark"; name(); try { localStorage.setItem("lesson-theme", root.dataset.theme); } catch (e) {} });
  sys.addEventListener("change", name); new MutationObserver(name).observe(root, { attributes: true, attributeFilter: ["data-theme"] }); name();
  // contents: the open rail beside the text, or a closed box above it on a narrow screen
  const toc = document.querySelector(".toc"), narrow = matchMedia("(max-width: 1180px)"), fit = () => { toc.open = !narrow.matches; };
  fit(); narrow.addEventListener("change", fit); toc.addEventListener("click", e => { if (narrow.matches && e.target.closest("a")) toc.open = false; });
  const links = [...document.querySelectorAll(".rail a")], to = links.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1))));
  const rail = document.querySelector(".rail"), parts = [...document.querySelectorAll(".rail .toc > ol > li")];
  const here = () => { let k = -1; to.forEach((t, i) => { if (t && t.getBoundingClientRect().top < innerHeight * .35) k = i; }); links.forEach((a, i) => a.classList.toggle("here", i === k));
    const cur = k < 0 ? parts[0] : links[k].closest(".toc > ol > li"); parts.forEach(li => li.classList.toggle("cur", li === cur)); };
  // when the whole list does not fit the window, the idea headings show only under the part being read
  const compact = () => { rail.classList.remove("compact"); rail.classList.toggle("compact", !narrow.matches && rail.scrollHeight > rail.clientHeight + 1); };
  addEventListener("scroll", here, { passive: true }); addEventListener("resize", compact); narrow.addEventListener("change", compact); here(); compact();
  // the message for a tutor: build_site's wording; the end box also asks about the last part, since it ends that part too
  const dlg = document.getElementById("tutor"), ta = dlg.querySelector("textarea"), kinds = [...dlg.querySelectorAll("input[name=tutor-kind]")];
  let texts = null, opener = null;
  const fill = () => { const k = kinds.find(x => x.checked).value; ta.value = texts[k]; ta.rows = Math.min(12, texts[k].split("\n").length + Math.ceil(texts[k].length / 90));
    dlg.querySelector(".dlg-hint").textContent = HINT[k]; dlg.querySelector("[data-a=status]").textContent = ""; };
  kinds.forEach(k => k.addEventListener("change", fill));
  document.querySelectorAll("button[data-stop]").forEach(b => b.addEventListener("click", () => {
    const secs = b.dataset.secs.split("|");
    if (b.dataset.stop === "ask") {
      const t = `I'm answering the practice question ${quote(secs)} in ${data.lessonName}`, then = "Ask me for my answer and my reasoning, then tell me what is right and what is missing.";
      texts = { code: `${t} ${where}. ${then}`, chat: chatApp(`${t}. ${then}`) };
    } else if (b.dataset.stop === "end") {
      const t = tiePrompts(), ask = `Ask me about the last part, ${quote(secs)}, first. Then start the end-of-lesson session`;
      texts = { code: t.code.replace("Start the end-of-lesson session", ask), chat: t.chat.replace("Start the end-of-lesson session", ask) };
    } else texts = chunkPrompts(b.dataset.stop, secs);
    opener = b; fill(); dlg.hidden = false; dlg.querySelector("[data-a=copy]").focus();
  }));
  const close = () => { dlg.hidden = true; if (opener) opener.focus(); };
  dlg.querySelector("[data-a=close]").addEventListener("click", close); dlg.addEventListener("keydown", e => { if (e.key === "Escape") close(); });
  dlg.querySelector("[data-a=copy]").addEventListener("click", () => { const st = dlg.querySelector("[data-a=status]");
    const manual = () => { ta.select(); st.textContent = "Select-all is on; copy with Ctrl+C or the share menu."; };
    try { navigator.clipboard.writeText(ta.value).then(() => { st.textContent = "Copied. Paste it into your tutor."; }, manual); } catch (e) { manual(); } });
  // figures start by themselves when they come into view, under the rules written at autoplayFigures
  window.vfAutoplay = autoplayFigures(art, data.blockPhrases);
})();
