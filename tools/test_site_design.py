"""The page design (build_site SHEET_CSS, LESSON_CSS, FIGURE_TOKENS, tagBlocks): every page declares its character set, figures
keep their own colours, the symbols are decoration beside words, "Caution" marks only the lines that say values come from
the manual, the builder's rules name no subject, and pages load nothing new from outside.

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
        self.assertTrue(found)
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


if __name__ == "__main__":
    unittest.main()
