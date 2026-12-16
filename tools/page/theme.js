// Light or dark, the same on every page of the site. Inlined in the head of each page, before anything is drawn, so that no page
// shows the other theme first. A page starts as the reader's system is set; a choice made with a .theme button on any page is
// kept in this browser only (localStorage "lesson-theme") and put on the root element as data-theme, which the style sheets follow.
// Without localStorage the button still works on the page it is pressed on.
(() => {
  const KEY = "lesson-theme", root = document.documentElement, sys = matchMedia("(prefers-color-scheme: dark)");
  const stored = () => { try { const t = localStorage.getItem(KEY); return t === "light" || t === "dark" ? t : null; } catch (e) { return null; } };
  const apply = t => { if (t) root.dataset.theme = t; else delete root.dataset.theme; };
  apply(stored());
  const dark = () => root.dataset.theme ? root.dataset.theme === "dark" : sys.matches;
  const name = () => document.querySelectorAll(".theme .theme-t").forEach(s => { s.textContent = dark() ? "Light mode" : "Dark mode"; });
  const wire = () => {
    document.querySelectorAll(".theme").forEach(b => b.addEventListener("click", () => {
      root.dataset.theme = dark() ? "light" : "dark";
      try { localStorage.setItem(KEY, root.dataset.theme); } catch (e) {}
    }));
    name();
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", wire); else wire();
  sys.addEventListener("change", name);
  new MutationObserver(name).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  // a choice made on a page in another tab, or on a later page before this one comes back from the back button
  addEventListener("storage", e => { if (e.key === KEY) apply(stored()); });
  addEventListener("pageshow", e => { if (e.persisted) { const t = stored(); if (t) apply(t); } });
})();
