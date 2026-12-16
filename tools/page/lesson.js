// The lesson page's own behaviour. Before it, lesson_page.py puts FIGURE_JS and markTerms from build_site.py, and build_site's
// wording of the tutor messages (chunkPrompts, tiePrompts, HINT), which read the object `data`. FIGS and TERMS are the figures and
// glossary words of this page. Nothing is stored except the reader's light or dark choice.
(() => {
  const art = document.getElementById("lesson");
  markTerms(art, TERMS);
  mountFigures(art, FIGS);
  // steps: open all, and everything opens for print
  document.querySelectorAll(".ex .steps").forEach(s => {
    const d = [...s.querySelectorAll("details")], b = document.createElement("button");
    const sync = () => { b.textContent = d.every(x => x.open) ? "Hide all steps" : "Show all steps"; };
    b.type = "button"; b.className = "all"; s.before(b); sync();
    b.addEventListener("click", () => { const on = !d.every(x => x.open); d.forEach(x => { x.open = on; }); });
    d.forEach(x => x.addEventListener("toggle", sync));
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
  const here = () => { let k = -1; to.forEach((t, i) => { if (t && t.getBoundingClientRect().top < innerHeight * .35) k = i; }); links.forEach((a, i) => a.classList.toggle("here", i === k)); };
  addEventListener("scroll", here, { passive: true }); here();
  // the message for a tutor: build_site's wording; the end box also asks about the last part, since it ends that part too
  const dlg = document.getElementById("tutor"), ta = dlg.querySelector("textarea"), kinds = [...dlg.querySelectorAll("input[name=tutor-kind]")];
  let texts = null, opener = null;
  const fill = () => { const k = kinds.find(x => x.checked).value; ta.value = texts[k]; ta.rows = Math.min(12, texts[k].split("\n").length + Math.ceil(texts[k].length / 90));
    dlg.querySelector(".dlg-hint").textContent = HINT[k]; dlg.querySelector("[data-a=status]").textContent = ""; };
  kinds.forEach(k => k.addEventListener("change", fill));
  document.querySelectorAll(".stop button").forEach(b => b.addEventListener("click", () => {
    const secs = b.dataset.secs.split("|");
    if (b.dataset.part === "end") {
      const t = tiePrompts(), ask = `Ask me about the last part, ${quote(secs)}, first. Then start the end-of-lesson session`;
      texts = { code: t.code.replace("Start the end-of-lesson session", ask), chat: t.chat.replace("Start the end-of-lesson session", ask) };
    } else texts = chunkPrompts(b.dataset.part, secs);
    opener = b; fill(); dlg.hidden = false; dlg.querySelector("[data-a=copy]").focus();
  }));
  const close = () => { dlg.hidden = true; if (opener) opener.focus(); };
  dlg.querySelector("[data-a=close]").addEventListener("click", close); dlg.addEventListener("keydown", e => { if (e.key === "Escape") close(); });
  dlg.querySelector("[data-a=copy]").addEventListener("click", () => { const st = dlg.querySelector("[data-a=status]");
    const manual = () => { ta.select(); st.textContent = "Select-all is on; copy with Ctrl+C or the share menu."; };
    try { navigator.clipboard.writeText(ta.value).then(() => { st.textContent = "Copied. Paste it into your tutor."; }, manual); } catch (e) { manual(); } });
})();
