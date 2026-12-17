"""The page design (build_site SHEET_CSS, LESSON_CSS, FIGURE_TOKENS, tagBlocks): every page declares its character set, figures
keep their own colours, the symbols are decoration beside words, "Caution" marks only the lines that say values come from
the manual, the builder's rules name no subject, pages load nothing new from outside, the index, About and practice pages use the
design system of the hand-laid lesson pages, and one light or dark choice holds on every page.

The tagging rules run in the browser; the fixture tests run them on small pages in a headless browser (skipped without one).
"""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_site
import study
from test_practice import BROWSER

# The figures' colours before the page took its own palette (light, dark). The drawings were made and checked against these.
FIGURE_COLOURS = {
    "light": {"--bg": "#eef0ee", "--panel": "#f8f9f7", "--ink": "#1c2326", "--muted": "#5b676b", "--line": "#c9cfcc", "--brass": "#a8752a",
              "--ok": "#2e7d4f", "--warn": "#a8752a", "--bad": "#b5532e", "--paper": "#fbfbf9", "--rule": "#dde1de", "--link": "#1d5872", "--brass-ink": "#7f5416"},
    "dark": {"--bg": "#161b1d", "--panel": "#1e2427", "--ink": "#e4e8e6", "--muted": "#9aa6aa", "--line": "#343d41", "--brass": "#d39a45",
             "--ok": "#5fbf86", "--warn": "#d39a45", "--bad": "#e2805a", "--paper": "#1a2022", "--rule": "#2a3235", "--link": "#8cc6de", "--brass-ink": "#e0ad62"},
}
SUBJECT_WORDS = ("engine", "diesel", "gasoline", "valve", "piston", "cylinder", "crank", "cam", "spark", "fuel")


def declarations(block):
    return dict(re.findall(r"(--[\w-]+):\s*([^;]+);", block))


class Static(unittest.TestCase):
    def test_figure_blocks_carry_the_original_colours_in_both_themes(self):
        css = build_site.FIGURE_TOKENS
        rules = re.findall(r"([^{}]+)\{([^{}]*--panel[^{}]*)\}", css)
        light = [d for sel, d in rules if "data-theme" not in sel]
        dark = [d for sel, d in rules if "data-theme" in sel]
        self.assertEqual(len(light), 1)
        self.assertEqual(len(dark), 2)                    # the media query and the explicit choice
        for theme, blocks in (("light", light), ("dark", dark)):
            for block in blocks:
                got = declarations(block)
                for name, value in FIGURE_COLOURS[theme].items():
                    self.assertEqual(got.get(name), value, (theme, name))
        for sel, _ in rules:
            self.assertIn(".fig-block", sel)
            self.assertIn(".fig-fold", sel)
        self.assertIn('--display: "Barlow Condensed"', css)          # the drawings' lettering face

    def test_symbols_are_drawn_and_labelled(self):
        self.assertEqual(set(build_site.SYMBOLS), {"key", "defs", "worked", "try", "caution", "shop", "figure", "stop"})
        for kind, (label, svg) in build_site.SYMBOLS.items():
            with self.subTest(kind=kind):
                self.assertTrue(label.strip())
                self.assertRegex(svg, r"^(<(path|circle|rect|g)\b[^<>]*/?>|</g>)+$")
                self.assertNotIn("<text", svg)
                self.assertEqual(len(re.findall(r'class="(?:s|t|t2)"', svg)), 1, "one solid or heavy part each")
        js = build_site.PAGE_JS
        self.assertIn('<svg class="vh-sym" aria-hidden="true" focusable="false" viewBox="0 0 24 24"', js)

    def test_the_rules_name_no_subject(self):
        rules = json.dumps(build_site.BLOCK_PHRASES).lower()
        tagger = build_site.PAGE_JS[build_site.PAGE_JS.index("function tagBlocks"):build_site.PAGE_JS.index("\n(() => {")].lower()
        for word in SUBJECT_WORDS:
            self.assertIsNone(re.search(rf"\b{word}", rules), word)
            self.assertIsNone(re.search(rf"\b{word}", tagger), word)

    def test_caution_matches_only_lines_that_send_you_to_the_manual(self):
        """Over every list item of every lesson: the caution pattern matches only in a shop connection section, and only a
        first sentence that names the manual."""
        caution = re.compile(build_site.BLOCK_PHRASES["caution"], re.I)
        found = []
        for d in study.domains():
            folder, course = study.load_course(d)
            for l in course["lessons"]:
                md = build_site.learner_markdown((folder / l["lesson_file"]).read_text(encoding="utf-8"))
                section = ""
                for line in md.split("\n"):
                    if line.startswith("## "):
                        section = line[3:]
                        continue
                    m = re.match(r"\s*(?:[-*+]|\d+[.)])\s+(.*)", line)
                    if not m:
                        continue
                    text = re.sub(r"[*_`]", "", m.group(1))
                    first = re.split(r"(?<=[.:?!])\s", text)[0]
                    if caution.search(first):
                        found.append((l["id"], section, first))
        # A course whose lessons are all laid out by hand may have no such line, so the pattern is also tried on examples.
        for line in ("Every value comes from the engine's manual.", "Every torque comes from the service manual.",
                     "Set this only by the manual's method."):
            self.assertTrue(caution.search(line), line)
        for line in ("Ask what the part is called.", "Look at the marks and write them down."):
            self.assertFalse(caution.search(line), line)
        for lesson, section, first in found:
            with self.subTest(lesson=lesson, line=first):
                self.assertTrue(any(section.lower().startswith(p.lower()) for p in build_site.BLOCK_PHRASES["shop_section"]), section)
                self.assertIn("manual", first.lower())


class BuiltPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.pages = {}
        for d in study.domains():
            build_site.build(d, Path(cls.tmp.name) / d)
            for p in sorted((Path(cls.tmp.name) / d).glob("*.html")):
                cls.pages[f"{d}/{p.name}"] = p.read_text(encoding="utf-8")

    def test_every_page_declares_its_character_set_first(self):
        self.assertTrue(self.pages)
        for name, page in self.pages.items():
            with self.subTest(page=name):
                head = page.split("</head>")[0]
                self.assertEqual(page.count('<meta charset="utf-8">'), 1)
                self.assertTrue(head.split("<head>\n", 1)[1].startswith('<meta charset="utf-8">'))

    def test_bare_fragments_declare_it_too(self):
        d = study.domains()[0]
        with tempfile.TemporaryDirectory() as t:
            build_site.build(d, t, bare=True)
            for p in Path(t).glob("*.html"):
                with self.subTest(page=p.name):
                    self.assertTrue(p.read_text(encoding="utf-8").startswith('<meta charset="utf-8">'))

    def test_lesson_pages_carry_the_figure_colours_and_the_symbols(self):
        for name, page in self.pages.items():
            if name.endswith(("index.html", "about.html")):
                self.assertNotIn(build_site.FIGURE_TOKENS, page)
                continue
            with self.subTest(page=name):
                if 'class="shell"' in page:                 # a hand-laid page: the figure styles as lesson_page.py scopes them, its own symbols
                    import lesson_page
                    self.assertIn(lesson_page.figure_css(study.load_course(name.split("/")[0])[0]), page)
                    continue
                self.assertIn(build_site.FIGURE_TOKENS, page)
                if not name.endswith("-practice.html"):
                    data = json.loads(page.split('id="lesson-data">')[1].split("</script>")[0])
                    self.assertEqual(data["blockPhrases"], build_site.BLOCK_PHRASES)
                    self.assertEqual({k: list(v) for k, v in build_site.SYMBOLS.items()}, data["symbols"])

    def test_pages_load_nothing_new_from_outside(self):
        """Self-contained as before: the only outside resources are the fonts and the Markdown reader; images are inlined."""
        allowed = set(re.findall(r'href="(https://fonts[^"]+)"', build_site.FONTS)) | {build_site.MARKED}
        for name, page in self.pages.items():
            with self.subTest(page=name):
                loads = re.findall(r'<(?:script|img|iframe|source|video|audio)\b[^>]*\bsrc="(https?:[^"]+)"', page)
                loads += re.findall(r'<link\b[^>]*\bhref="(https?:[^"]+)"', page)
                loads += re.findall(r'url\(["\']?(https?:[^)"\']+)', page)
                loads += re.findall(r'@import\s+["\']?(https?:[^"\';]+)', page)
                self.assertLessEqual(set(loads), allowed | {"https://fonts.googleapis.com", "https://fonts.gstatic.com"})


# Small pages for the tagging rules: what each kind of block looks like once the Markdown is rendered.
FIXTURE = """
<h2>Core definitions</h2>
<p><strong>The big picture.</strong> One idea first.</p>
<ul><li><strong>Alpha:</strong> the first thing.</li><li><strong>Beta:</strong> the second thing.</li></ul>
<h2>Core mechanism</h2>
<p><strong>A lead that is much longer than any name could ever be.</strong> It stays in the text.</p>
<p>The figure "A drawn thing" shows it.</p>
<section class="fig-block"><header><span class="fig-title">A drawn thing</span><span class="fig-caption"></span></header></section>
<h2>Worked examples and practice</h2>
<p><strong>Worked example: a short one.</strong> Steps follow.</p>
<p><strong>Partly guided: a task with a title well over forty characters.</strong> Try it.</p>
<p><strong>On your own.</strong> Another task.</p>
<ul><li><strong>You know:</strong> a given value.</li><li><strong>Find:</strong> the other value.</li></ul>
<h2>Shop connection</h2>
<ul>
<li>Ask the mechanic, or look in the manual, which kind it has.</li>
<li>Every value comes from the manual: sizes, checks and settings.</li>
<li>Set it only by the manual's method and values.</li>
<li>When the manual lists the order, compare it with this page; follow the manual.</li>
<li>Name each part aloud.</li>
</ul>
<section class="stop-box"><span class="kicker">End of part 1</span><strong>Stop here</strong></section>
"""
DUMP = r"""<script>
tagBlocks(document.getElementById("lesson"), %s, %s, []);
const t = n => n.textContent.replace(/\s+/g, " ").trim();
const out = [...document.querySelectorAll(".vh-mark")].map(m => {
  const svg = m.querySelector("svg"), block = m.closest("li, p, .kicker");
  return { kind: [...m.classList].find(c => c.startsWith("vh-k-")).slice(5), hidden: svg.getAttribute("aria-hidden"), label: t(m), block: t(block) };
});
const names = [...document.querySelectorAll(".vf-name")].map(t);
const pre = document.createElement("pre"); pre.id = "dump"; pre.textContent = JSON.stringify({ marks: out, names, caution: [...document.querySelectorAll(".vf-caution")].map(t) });
document.body.appendChild(pre);
</script>"""


def tagged(folder):
    js = build_site.PAGE_JS[:build_site.PAGE_JS.index("\n(() => {")]
    page = (f'<!doctype html><html><head><meta charset="utf-8"></head><body><article id="lesson">{FIXTURE}</article><script>{js}</script>'
            + DUMP % (json.dumps(build_site.BLOCK_PHRASES), json.dumps(build_site.SYMBOLS)) + "</body></html>")
    path = Path(folder) / "fixture.html"
    path.write_text(page, encoding="utf-8")
    dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--host-resolver-rules=MAP * ~NOTFOUND",
                          f"--user-data-dir={Path(folder) / 'profile'}", "--virtual-time-budget=1000", "--dump-dom", path.as_uri()],
                         capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="dump">(.*?)</pre>', dom, re.S)
    if not m:
        raise AssertionError("the fixture did not finish: " + dom[-500:])
    return json.loads(build_site.html.unescape(m.group(1)))


@unittest.skipUnless(BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class TaggingRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            cls.r = tagged(t)

    def kinds(self, kind):
        return [m for m in self.r["marks"] if m["kind"] == kind]

    def test_every_symbol_is_hidden_and_beside_words(self):
        self.assertTrue(self.r["marks"])
        for m in self.r["marks"]:
            with self.subTest(mark=m):
                self.assertEqual(m["hidden"], "true")
                self.assertTrue(m["label"] or m["block"])

    def test_caution_only_on_the_lines_that_send_you_to_the_manual(self):
        self.assertEqual([c.removeprefix("Caution") for c in self.r["caution"]],
                         ["Every value comes from the manual: sizes, checks and settings.", "Set it only by the manual's method and values."])
        self.assertEqual(len(self.kinds("caution")), 2)

    def test_each_kind_is_found(self):
        self.assertEqual(len(self.kinds("key")), 1)
        self.assertEqual(len(self.kinds("worked")), 1)
        self.assertEqual(len(self.kinds("try")), 2)
        self.assertEqual(len(self.kinds("figure")), 1)
        self.assertEqual(len(self.kinds("stop")), 1)
        self.assertEqual([m["block"] for m in self.kinds("shop")], ["In the shopAsk the mechanic, or look in the manual, which kind it has."])

    def test_definitions_only_where_they_are_definitions(self):
        """A list of given values in a worked example is not marked as definitions."""
        defs = self.kinds("defs")
        self.assertEqual(len(defs), 1)
        self.assertIn("Alpha:", defs[0]["block"])

    def test_names_are_names_not_sentences(self):
        for n in self.r["names"]:
            self.assertLessEqual(len(re.sub(r"^(Try it yourself|Worked example|Key idea|Definitions|Look at the figure|Caution|In the shop)", "", n)), 40, n)
        self.assertFalse([n for n in self.r["names"] if "longer than any name" in n])


# A lesson page in small: a long key idea, a drawing with its names lettered on it, the list of the same names under it, a legend
# that only repeats those names and one that is a key, and two playable figures, one followed by a practice task.
FIGURES_FIXTURE = """
<h2>Core definitions</h2>
<p><strong>The big picture.</strong> Short and first.</p>
<p><strong>The big picture.</strong> %s</p>
<section class="fig-block" id="named"><header><span class="fig-title">Named parts</span></header><div data-figure="named">
  <svg viewBox="0 0 200 100" width="400" height="200"><text x="10" y="20">Top part</text><text x="10" y="60">Bottom</text><text x="10" y="80">part</text></svg>
  <ul class="legend-a x-legend"><li>Top part</li><li>Bottom part</li></ul>
  <ul class="legend-b x-legend"><li>Top part</li><li>Hatched: cut metal</li></ul>
  <p class="fig-hint">Hover a part.</p>
  <ul class="fig-key"><li><button type="button">Top part</button></li><li><button type="button">Bottom part</button></li></ul>
  <p class="fig-key-desc"></p>
</div></section>
<div style="height: 3000px"></div>
<section class="fig-block"><header><span class="fig-title">Plays</span></header><div data-figure="plays" style="height: 300px">
  <button type="button" data-a="play">Play</button><label>Speed <input type="range" min="10" max="240" value="60"></label></div></section>
<div style="height: 3000px"></div>
<section class="fig-block"><header><span class="fig-title">Plays before a task</span></header><div data-figure="task" style="height: 300px">
  <button type="button" data-a="play">Play</button></div></section>
<h2>Worked examples and practice</h2>
<p><strong>Partly guided: a task that uses the figure above.</strong> Work it out.</p>
<div style="height: 3000px"></div>
"""
FIGURES_RUN = r"""<script>
// stand-ins for figure code: a play button that only toggles its words, as the figures' own buttons do
document.querySelectorAll('[data-a="play"]').forEach(b => b.addEventListener("click", () => { b.textContent = b.textContent === "Play" ? "Pause" : "Play"; }));
const art = document.getElementById("lesson");
tagBlocks(art, %s, %s, []);
foldNameLists(art);
const decisions = autoplayFigures(art, %s);
const t = n => n.textContent.replace(/\s+/g, " ").trim();
const shown = el => !!el && el.checkVisibility() && el.getBoundingClientRect().height > 0;
const play = id => document.querySelector(`[data-figure="${id}"] [data-a="play"]`);
const state = () => ["plays", "task"].map(id => t(play(id))).join(" ");
const out = { decisions, keys: [...art.querySelectorAll(".vf-key")].map(p => ({ long: p.classList.contains("vf-key-long"), size: getComputedStyle(p.querySelector(".vf-text") || p).fontSize })) };
const box = document.querySelector("#named details.vf-names");
out.names = { box: !!box, open: box && box.open, summary: box && t(box.querySelector("summary")), keyShown: shown(document.querySelector("#named .fig-key")),
  descShown: shown(document.querySelector("#named .fig-key-desc")), restates: shown(document.querySelector(".legend-a")), key: shown(document.querySelector(".legend-b")) };
if (box) box.open = true;
out.names.keyShownOpen = shown(document.querySelector("#named .fig-key"));
const wait = ms => new Promise(r => setTimeout(r, ms));
// scroll events come with drawn frames, which a headless run without a screen does not draw: send the event the scroll would
const go = async (y, label) => { scrollTo(0, y); dispatchEvent(new Event("scroll")); await wait(300); out.steps.push([label, state()]); };
out.steps = [];
(async () => {
  const at = id => document.querySelector(`[data-figure="${id}"]`).getBoundingClientRect().top + scrollY - 100;
  await go(0, "top");
  await go(at("plays"), "plays in view");
  out.slowSpeed = document.querySelector('[data-figure="plays"] input').value;
  await go(0, "back at top");
  out.speedBack = document.querySelector('[data-figure="plays"] input').value;
  await go(at("task"), "task figure in view");
  await go(at("plays"), "plays in view again");
  play("plays").click();                                  // the reader presses Pause
  await go(at("plays") + 1, "after the reader's pause");
  await go(0, "top again");
  await go(at("plays"), "plays in view after the reader's pause");
  const pre = document.createElement("pre"); pre.id = "dump"; pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
})();
</script>"""


def figures_run(folder, reduced=False):
    js = build_site.PAGE_JS[:build_site.PAGE_JS.index("\n(() => {")]
    long = "A sentence that keeps going. " * 12
    page = (f'<!doctype html><html><head><meta charset="utf-8"><style>{build_site.PAGE_CSS}{build_site.FIGURE_TOKENS}{build_site.SHEET_CSS}{build_site.LESSON_CSS}</style></head>'
            f'<body><article id="lesson">{FIGURES_FIXTURE % long}</article><script>{build_site.FIGURE_JS}{js}</script>'
            + FIGURES_RUN % (json.dumps(build_site.BLOCK_PHRASES), json.dumps(build_site.SYMBOLS), json.dumps(build_site.BLOCK_PHRASES)) + "</body></html>")
    path = Path(folder) / ("reduced.html" if reduced else "figures.html")
    path.write_text(page, encoding="utf-8")
    extra = ["--force-prefers-reduced-motion"] if reduced else []
    dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--host-resolver-rules=MAP * ~NOTFOUND",
                          f"--user-data-dir={Path(folder) / ('profile-r' if reduced else 'profile-f')}", "--window-size=1280,900", *extra,
                          "--virtual-time-budget=20000", "--dump-dom", path.as_uri()],
                         capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="dump">(.*?)</pre>', dom, re.S)
    if not m:
        raise AssertionError("the fixture did not finish: " + dom[-500:])
    return json.loads(build_site.html.unescape(m.group(1)))


@unittest.skipUnless(BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class FiguresOnThePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            cls.r = figures_run(t)
            cls.reduced = figures_run(t, reduced=True)

    def test_no_names_list_under_a_drawing_shows_by_default(self):
        n = self.r["names"]
        self.assertTrue(n["box"])
        self.assertFalse(n["open"])
        self.assertEqual(n["summary"], "What each part does")
        self.assertFalse(n["keyShown"])
        self.assertFalse(n["descShown"])
        self.assertTrue(n["keyShownOpen"])                 # still there, one press away

    def test_a_legend_that_only_repeats_the_labels_is_hidden_and_a_key_stays(self):
        self.assertFalse(self.r["names"]["restates"])
        self.assertTrue(self.r["names"]["key"])

    def test_lead_size_only_for_a_short_key_idea(self):
        short, long = self.r["keys"]
        self.assertFalse(short["long"])
        self.assertTrue(long["long"])
        self.assertNotEqual(short["size"], long["size"])
        self.assertEqual(long["size"], "18px")             # the body size

    def test_a_figure_followed_by_a_practice_task_stays_manual(self):
        d = {x["id"]: x for x in self.r["decisions"]}
        self.assertTrue(d["plays"]["autoplay"])
        self.assertFalse(d["task"]["autoplay"])
        self.assertIn("practice task", d["task"]["why"])

    def test_autoplay_starts_in_view_pauses_out_of_view_and_yields_to_the_reader(self):
        steps = dict(self.r["steps"])
        self.assertEqual(steps["top"], "Play Play")
        self.assertEqual(steps["plays in view"], "Pause Play")
        self.assertEqual(self.r["slowSpeed"], "30")         # half its own starting speed
        self.assertEqual(steps["back at top"], "Play Play")
        self.assertEqual(self.r["speedBack"], "60")
        self.assertEqual(steps["task figure in view"], "Play Play")
        self.assertEqual(steps["plays in view again"], "Pause Play")
        self.assertEqual(steps["after the reader's pause"], "Play Play")
        self.assertEqual(steps["plays in view after the reader's pause"], "Play Play")

    def test_never_with_reduced_motion(self):
        before = self.reduced["steps"][:self.reduced["steps"].index(["plays in view again", "Play Play"]) + 1]   # up to the reader's own press
        self.assertEqual({s for _, s in before}, {"Play Play"}, self.reduced["steps"])


class SitePages(unittest.TestCase):
    """The index, About and practice pages in the design system of the hand-laid lesson pages (tools/page/lesson.css and
    site.css), and one light or dark choice for every page (tools/page/theme.js)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.pages = {}
        for d in study.domains():
            build_site.build(d, Path(cls.tmp.name) / d)
            for p in sorted((Path(cls.tmp.name) / d).rglob("*.html")):
                cls.pages[f"{d}/{p.relative_to(Path(cls.tmp.name) / d).as_posix()}"] = p.read_text(encoding="utf-8")

    def site(self):
        return {n: p for n, p in self.pages.items() if n.endswith(("/index.html", "/about.html", "-practice.html"))}

    def test_every_page_reads_the_choice_before_it_is_drawn(self):
        """theme.js is in the head of every page, once, before any style, so no page shows the other theme first."""
        script = build_site.theme_script()
        self.assertIn('"lesson-theme"', script)
        for name, page in self.pages.items():
            with self.subTest(page=name):
                head = page.split("</head>")[0]
                self.assertEqual(page.count(script), 1)
                self.assertIn(script, head)
                self.assertLess(head.index(script), head.index("<style"))

    def test_the_choice_is_kept_by_one_piece_of_code(self):
        kit = build_site.PAGE_KIT
        for f in ("shell.html", "lesson.js", "site.css", "lesson.css"):
            self.assertNotIn("localStorage", (kit / f).read_text(encoding="utf-8"), f)
        self.assertNotIn("localStorage", build_site.PAGE_JS + build_site.FIGURE_JS)

    def test_a_forced_theme_has_colours_wherever_the_system_setting_has_them(self):
        """Old-layout lesson pages and their figures as well: each dark rule for the system setting yields to a light choice,
        and a dark choice has rules of its own."""
        for name, page in self.pages.items():
            css = "\n".join(re.findall(r"<style\b[^>]*>(.*?)</style>", page, re.S)) + "\n".join(re.findall(r"<script>(.*?)</script>", page, re.S))
            with self.subTest(page=name):
                media = list(re.finditer(r"@media \(prefers-color-scheme: dark\)\s*\{\s*([^{]*)\{", css))
                self.assertTrue(media)
                for m in media:
                    self.assertTrue(all(':not([data-theme="light"])' in s for s in re.split(r",(?![^()]*\))", m.group(1))), m.group(1))
                self.assertGreaterEqual(css.count('[data-theme="dark"]'), len(media))

    def test_site_pages_use_the_design_system_and_its_button(self):
        site_css = (build_site.PAGE_KIT / "site.css").read_text(encoding="utf-8")
        for name, page in self.site().items():
            with self.subTest(page=name):
                index = name.endswith("/index.html")        # the index has a design of its own (tools/page/index.css)
                self.assertIn((build_site.PAGE_KIT / "index.css").read_text(encoding="utf-8") if index else site_css, page)
                self.assertIn((build_site.PAGE_KIT / "lesson.css").read_text(encoding="utf-8"), page)
                self.assertIn(build_site.THEME_BUTTON, page)
                self.assertRegex(page, r'<div class="page index">' if index else r'<div class="page shell site (?:about|practice)">')
                for old in ('class="crumbs"', 'class="duration"', 'class="index-grid"'):          # the old frame is gone
                    self.assertFalse(old in page, old)

    def test_index_shows_the_course_drawing_in_both_themes(self):
        """The index opens with one of the course's own drawings, when the course has one: decoration, so hidden from screen
        readers, and every colour it uses is set for light and for dark."""
        for d in study.domains():
            page = self.pages[f"{d}/index.html"]
            has = (study.ROOT / "courses" / d / "visuals" / "cover.svg").exists()
            with self.subTest(domain=d):
                self.assertEqual(page.count('<div class="cover">'), int(has))
                self.assertLess(page.index('id="lessons-h"'), page.index('id="start-h"'))
                if has:
                    svg = page.split('<div class="cover">')[1].split("</svg>")[0]
                    self.assertRegex(svg[:400], r'aria-hidden="true"')
                    for text in ("<text", "data-part", "<script", "http"):
                        self.assertNotIn(text, svg.replace("http://www.w3.org/2000/svg", ""))
                    for name in set(re.findall(r"var\((--(?:x-[\w-]+|brass))\)", svg)):
                        self.assertGreaterEqual(len(re.findall(rf"{name}: #", page)), 3, name)

    def test_site_css_holds_no_raw_values(self):
        """As below the tokens of lesson.css (lesson_page.sheet): colours, sizes, spaces and radii come from the tokens."""
        for n, line in enumerate((build_site.PAGE_KIT / "site.css").read_text(encoding="utf-8").split("\n"), 1):
            body = re.sub(r"var\([^)]*\)", "", line.split("{", 1)[-1] if "{" in line else line)
            if body.lstrip().startswith(("/*", "*")) or "{" not in line and not body.strip().endswith(("}", ";")):
                continue
            bad = re.findall(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\(|(?<![\w-])(?:white|black)(?![\w-])", body)
            bad += re.findall(r"(?<![\w-])(?:font-size|line-height|font):\s*[^;]*?\b\d+(?:\.\d+)?(?:px|rem|em|pt)\b", body)
            bad += re.findall(r"(?<![\w-])(?:margin|padding|gap|row-gap|column-gap|top|left|right|bottom|inset|scroll-margin)[\w-]*:\s*[^;]*?(?<![\w.(-])[1-9]\d*(?:\.\d+)?(?:px|rem|em)\b", body)
            bad += re.findall(r"border-radius:\s*[^;]*?\b[1-9]\d*(?:px|rem|em)\b", body)
            self.assertFalse(bad, f"site.css line {n}: {line.strip()[:100]}")


# Run in the head of a built page before theme.js: sets up the case, then after load presses the button and reports.
THEME_RUN = r"""<script>
const CASE = %s;
if (CASE.storage === "blocked") Object.defineProperty(window, "localStorage", { get() { throw new DOMException("blocked", "SecurityError"); } });
else if (CASE.storage === null) localStorage.removeItem("lesson-theme"); else localStorage.setItem("lesson-theme", CASE.storage);
addEventListener("load", () => {
  const r = document.documentElement, b = document.querySelector(".theme"), bg = () => getComputedStyle(document.body).backgroundColor;
  const out = { first: r.dataset.theme || null, firstBg: bg() };
  if (b) { out.label = b.querySelector(".theme-t").textContent; b.click(); }
  setTimeout(() => {
    out.after = r.dataset.theme || null; out.afterBg = bg(); out.afterLabel = b ? b.querySelector(".theme-t").textContent : null;
    try { out.stored = localStorage.getItem("lesson-theme"); } catch (e) { out.stored = "unavailable"; }
    const pre = document.createElement("pre"); pre.id = "theme-run"; pre.textContent = JSON.stringify(out); document.body.append(pre);
  }, 50);
});
</script>"""
LIGHT_GROUND, DARK_GROUND = "rgb(238, 240, 238)", "rgb(22, 27, 29)"


def theme_run(folder, page, case, dark_system):
    page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
    page = page.replace("<head>\n", "<head>\n" + THEME_RUN % json.dumps(case), 1)
    path = Path(folder) / "theme.html"
    path.write_text(page, encoding="utf-8")
    dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--host-resolver-rules=MAP * ~NOTFOUND",
                          f"--blink-settings=preferredColorScheme={0 if dark_system else 1}", f"--user-data-dir={Path(folder) / 'profile-theme'}",
                          "--virtual-time-budget=2000", "--dump-dom", path.as_uri()], capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="theme-run">(.*?)</pre>', dom, re.S)
    if not m:
        raise AssertionError("the page did not finish: " + dom[-300:])
    return json.loads(build_site.html.unescape(m.group(1)))


@unittest.skipUnless(BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class ThemeInABrowser(unittest.TestCase):
    """One page of each kind: a stored choice wins over the system setting, nothing stored follows the system, the button
    stores its choice, and without localStorage the button still works on the page."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.addClassCleanup(cls.tmp.cleanup)
        d = study.domains()[0]
        out = Path(cls.tmp.name) / "site"
        build_site.build(d, out)
        hand = [p for p in sorted(out.glob("L*.html")) if 'class="shell"' in p.read_text(encoding="utf-8") and "practice" not in p.name]
        old = [p for p in sorted(out.glob("L*.html")) if 'class="layout"' in p.read_text(encoding="utf-8")]
        cls.pages = {p.name: p.read_text(encoding="utf-8") for p in [out / "index.html", out / "about.html", *sorted(out.glob("*-practice.html"))[:1], *hand[:1], *old[:1]]}

    def test_cases(self):
        for name, page in self.pages.items():
            button = 'class="theme"' in page
            with self.subTest(page=name, case="stored light, dark system"):
                r = theme_run(self.tmp.name, page, {"storage": "light"}, True)
                self.assertEqual((r["first"], r["firstBg"]), ("light", LIGHT_GROUND))
                if button:
                    self.assertEqual(r["label"], "Dark mode")
                    self.assertEqual((r["after"], r["afterBg"], r["afterLabel"], r["stored"]), ("dark", DARK_GROUND, "Light mode", "dark"))
            with self.subTest(page=name, case="nothing stored, dark system"):
                r = theme_run(self.tmp.name, page, {"storage": None}, True)
                self.assertEqual((r["first"], r["firstBg"]), (None, DARK_GROUND))
                if button:
                    self.assertEqual((r["label"], r["after"], r["afterBg"], r["stored"]), ("Light mode", "light", LIGHT_GROUND, "light"))
            with self.subTest(page=name, case="stored dark, light system"):
                r = theme_run(self.tmp.name, page, {"storage": "dark"}, False)
                self.assertEqual((r["first"], r["firstBg"]), ("dark", DARK_GROUND))
            with self.subTest(page=name, case="no localStorage"):
                r = theme_run(self.tmp.name, page, {"storage": "blocked"}, False)
                self.assertEqual((r["first"], r["firstBg"], r["stored"]), (None, LIGHT_GROUND, "unavailable"))
                if button:
                    self.assertEqual((r["after"], r["afterBg"], r["afterLabel"]), ("dark", DARK_GROUND, "Light mode"))


def tip_colours(folder, css, theme):
    """The colours a part's pop-up in a figure really gets: [background, heading, text]."""
    page = (f'<!doctype html><html data-theme="{theme}"><head><meta charset="utf-8"><style>{css}</style></head><body><article id="lesson"><section>'
            '<div class="fig-block"><div class="fig-tip"><strong>rocker arm</strong><span>What it does.</span></div></div></section></article><pre id="dump"></pre>'
            '<script>const c = (s, p) => getComputedStyle(document.querySelector(s))[p];'
            'document.getElementById("dump").textContent = JSON.stringify([c(".fig-tip", "backgroundColor"), c(".fig-tip strong", "color"), c(".fig-tip span", "color")]);</script></body></html>')
    path = Path(folder) / f"tip-{theme}.html"
    path.write_text(page, encoding="utf-8")
    dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--host-resolver-rules=MAP * ~NOTFOUND",
                          f"--user-data-dir={Path(folder) / 'profile-t'}", "--dump-dom", path.as_uri()],
                         capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    return json.loads(build_site.html.unescape(re.search(r'<pre id="dump">(.*?)</pre>', dom, re.S).group(1)))


@unittest.skipUnless(BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class FigurePopUps(unittest.TestCase):
    def check(self, css):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            for theme in ("light", "dark"):
                back, heading, text = tip_colours(t, css, theme)
                self.assertNotEqual(heading, back, f"{theme}: the heading has the colour of its background")
                self.assertEqual(heading, text, theme)

    def test_heading_can_be_read(self):
        self.check(build_site.PAGE_CSS + build_site.FIGURE_TOKENS + build_site.SHEET_CSS + build_site.LESSON_CSS)


if __name__ == "__main__":
    unittest.main()
