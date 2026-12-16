"""Practice pages (build_site.practice_page): a lesson's names practice sets on a page of their own.

The first class uses a small made-up course; the second reads the pages built from the real courses; the last plays
every set on those pages in a headless browser with the same driver as test_practice.py (skipped without a browser).
"""
import copy
import html
import json
import re
import tempfile
import unittest
from pathlib import Path

import build_site
import study
import test_practice
from test_quality import BANK, COURSE, FIG_SET, LESSON_MD, Box

SET = {"groups": [["one"]], "items": [{"name": "One", "mark": ["one"], "group": 0, "line": "x"}], "where": {"one": "x"}}


def data_of(page, sid="lesson-data"):
    return json.loads(page.split(f'id="{sid}">')[1].split("</script>")[0])


def ids(page):
    """Every id in the page as it is sent; scripts are left out, they only hold text that mentions ids."""
    return re.findall(r'\sid="([^"]*)"', re.sub(r"(<script\b[^>]*>).*?</script>", r"\1", page, flags=re.S))


def links(page):
    return [html.unescape(h) for h in re.findall(r'<a [^>]*href="([^"]*)"', page)]


def outline(page):
    """[(section heading, [id of each set box under it])] as the practice page shows them."""
    out = []
    body = page.split('<article id="practice">')[1].split("</article>")[0]
    for m in re.finditer(r'<h2\b[^>]*>([^<]*)<|<details\b[^>]*data-set-figure="([^"]*)"', body):
        if m.group(2) is None:
            out.append((html.unescape(m.group(1)).strip(), []))
        else:
            out[-1][1].append(m.group(2))
    return out


def visible(page):
    """The text a reader sees: no scripts, styles or tags."""
    return html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.S)))


def resolves(test, folder, page_name, href):
    """A link on a built page leads to a file that was built, and to an id in it if it names one."""
    if re.match(r"\w+:", href):
        return
    name, _, anchor = href.partition("#")
    target = folder / (name or page_name)
    test.assertTrue(target.is_file(), f"{page_name}: {href} leads to no page")
    if anchor:
        text = target.read_text(encoding="utf-8")
        if 'id="practice"' in text:              # lesson pages make their section ids in the browser
            test.assertIn(anchor, ids(text), f"{page_name}: {href} leads to no place on the page")


class MadeUpCourse(Box):
    """Two lessons, L1 then L0. L1 has practice sets spread over two sections, written in another order than they stand
    on the page; L0 has a figure but no practice."""

    def setUp(self):
        super().setUp()
        course = copy.deepcopy(COURSE)
        course["lessons"].append(dict(copy.deepcopy(course["lessons"][0]), id="L0", title="after L1", objectives=[], prerequisite_lesson_ids=["L1"],
                                      lesson_file="lessons/L0.md", assessment_file="assessments/L0.json"))
        course["modules"][0]["lesson_ids"] = ["L1", "L0"]
        md = LESSON_MD.replace("## Core definitions\nx", "## Core definitions\nfirst alpha\n\nthen *beta*, see L0\n\n```\n## Core mechanism\n```")
        self.write(course=course, bank=copy.deepcopy(BANK), md=md)
        (self.folder / "lessons" / "L0.md").write_text(LESSON_MD, encoding="utf-8")
        (self.folder / "assessments" / "L0.json").write_text(json.dumps({"lesson_id": "L0", "questions": []}), encoding="utf-8")
        fig = lambda i, heading, practice=1, **more: dict({"id": i, "after_heading": heading, "title": f"Picture {i} (L0)"},
                                                          **({"practice": [dict(SET, **({"button": f"Names {n + 1}"} if practice > 1 else {})) for n in range(practice)]} if practice else {}), **more)
        reg = copy.deepcopy(FIG_SET)
        reg["sets"][0]["files"].append("visuals/names-practice.js")
        reg["sets"][0]["figures"] = [fig("a", "Core mechanism"), fig("b", "Core definitions"), fig("c", "Core definitions", 2, after_text="Beta, see"),
                                     fig("d", "Core definitions", position="start"), fig("e", "Core definitions", 0, after_text="alpha"),
                                     fig("f", "Core definitions", after_text="alpha"), fig("g", "Advancement criteria"), fig("h", "No such heading")]
        reg["sets"].append({"id": "FIG-L0", "lesson": "L0", "files": ["visuals/f.js"], "figures": [fig("z", "Core mechanism", 0)]})
        (self.folder / "visuals").mkdir(exist_ok=True)
        for name, text in (("f.js", "/* figure */"), ("names-practice.js", "/* engine */"), ("figures.json", json.dumps(reg))):
            (self.folder / "visuals" / name).write_text(text, encoding="utf-8")
        self.out = Path(self.tmp.name) / "site"

    def build(self, **how):
        written = []
        build_site.build("d2", self.out, written=written, **how)
        return [p.name for p in written]

    def read(self, name):
        return (self.out / name).read_text(encoding="utf-8")

    def test_only_a_lesson_with_practice_gets_a_page(self):
        self.assertEqual(self.build(), ["L1.html", "L1-practice.html", "L0.html", "index.html", "about.html"])
        self.assertFalse((self.out / "L0-practice.html").exists())
        self.assertEqual(data_of(self.read("L1.html"))["practiceUrl"], "L1-practice.html")     # the closing box links to it
        for page in ("L0.html", "index.html"):
            self.assertNotIn("L0-practice", self.read(page))
        for page in ("L1.html", "L1-practice.html", "index.html"):
            for href in links(self.read(page)):
                resolves(self, self.out, page, href)

    def test_sets_stand_in_lesson_order_under_their_section(self):
        self.build()
        page = self.read("L1-practice.html")
        # d opens its section, f and c follow their paragraphs, b closes it; e has no practice; g and h are not on the lesson page
        self.assertEqual(outline(page), [("Core definitions", ["d", "f", "c", "b"]), ("Core mechanism", ["a"])])
        self.assertEqual([f["id"] for f in data_of(page)["figures"]], ["d", "f", "c", "b", "a"])
        self.assertIn('href="L1.html#core-definitions"', page)
        self.assertIn("Sets 3 to 4 of 6", visible(page))

    def test_every_set_has_its_own_anchor_and_a_link_at_the_top(self):
        self.build()
        page = self.read("L1-practice.html")
        self.assertEqual(len(ids(page)), len(set(ids(page))))
        sets = data_of(page)["sets"]
        self.assertEqual([(s["anchor"], s["figure"], s["start"]) for s in sets],
                         [("d", "d", "d"), ("f", "f", "f"), ("c", "c", "c"), ("c-2", "c", "c#1"), ("b", "b", "b"), ("a", "a", "a")])
        jump = page.split('<nav class="jump"')[1].split("</nav>")[0]
        self.assertEqual(links(jump), ["#" + s["anchor"] for s in sets])
        self.assertTrue(set(s["anchor"] for s in sets) <= set(ids(page)))
        self.assertIn("Picture c (Lesson 2) (Names 2)", visible(jump))
        index = self.read("index.html")
        self.assertEqual([h for h in links(index) if "practice" in h], ["L1-practice.html"])      # one link per lesson; the page lists its sets

    def test_an_anchor_never_repeats_another_id_on_the_page(self):
        reg = json.loads((self.folder / "visuals" / "figures.json").read_text(encoding="utf-8"))
        reg["sets"][0]["figures"][0]["id"] = "practice"
        reg["sets"][0]["figures"][1]["id"] = "section-core-mechanism"
        (self.folder / "visuals" / "figures.json").write_text(json.dumps(reg), encoding="utf-8")
        self.build()
        page = self.read("L1-practice.html")
        self.assertEqual(len(ids(page)), len(set(ids(page))))
        self.assertEqual(links(page.split('<nav class="jump"')[1].split("</nav>")[0]), ["#" + s["anchor"] for s in data_of(page)["sets"]])

    def test_one_line_says_nothing_is_saved(self):
        """The practice panel itself says nothing is saved; the page around it does not say it again."""
        self.build()
        page = self.read("L1-practice.html")
        shown = visible(page)
        self.assertNotRegex(shown, r"(?i)nothing (is|you do here is) (saved|stored)")
        self.assertIn('<a href="about.html">About this course</a>', page)
        self.assertNotIn("For maintainers", page)

    def test_lesson_page_offers_the_practice_page_in_its_closing_box(self):
        self.build()
        self.assertEqual(data_of(self.read("L1.html"))["practiceUrl"], "L1-practice.html")
        self.assertIsNone(data_of(self.read("L0.html"))["practiceUrl"])
        self.assertIn("practice the names on their own page", build_site.PAGE_JS)

    def test_readers_see_lesson_numbers(self):
        self.build()
        page, lesson = self.read("L1-practice.html"), self.read("L1.html")
        self.assertIn("<title>Lesson 1: Practice the names</title>", page)
        self.assertIn('<p class="rail-lesson">Lesson 1 of 2</p>', page)
        self.assertIn('<a href="L1.html">Lesson 1: l</a>', page)
        self.assertIn('<a href="index.html">', page)
        text = visible(page.split("<footer>")[0])
        self.assertNotRegex(text, r"\bL[01]\b")
        self.assertIn("Picture d (Lesson 2)", text)
        self.assertNotRegex(visible(lesson.split('<div class="layout">')[0]), r"\bL[01]\b")

    def test_same_figures_and_practice_as_the_lesson_page(self):
        self.build()
        page, lesson = self.read("L1-practice.html"), self.read("L1.html")
        on_lesson = {f["id"]: f for f in data_of(lesson)["figures"]}
        for f in data_of(page)["figures"]:
            self.assertEqual(f, on_lesson[f["id"]])
        for text in (page, lesson):                         # no validation line under the figures
            self.assertNotIn("figureStatus", text)
            self.assertNotIn("fig-status", text)
        for script in ("/* figure */", "/* engine */", "function figBlock(", "function mountFigures("):
            self.assertIn(script, page)
            self.assertIn(script, lesson)
        self.assertNotIn("SECRET", page)

    def test_one_lesson_and_bare(self):
        self.assertEqual(self.build(only="L1", bare=True), ["L1.html", "L1-practice.html"])
        self.assertTrue(self.read("L1-practice.html").startswith("<meta charset=\"utf-8\">\n<title>"))
        self.assertNotIn("<html", self.read("L1-practice.html"))
        self.assertEqual(self.build(only="L0"), ["L0.html"])
        self.assertTrue(self.read("L1-practice.html").startswith("<meta charset=\"utf-8\">\n<title>"))                 # another lesson's page is left alone
        self.build(only="L1")
        self.assertTrue(self.read("L1-practice.html").startswith("<!doctype html>"))

    def test_a_practice_page_goes_when_its_lesson_has_no_practice_left(self):
        self.build()
        reg = json.loads((self.folder / "visuals" / "figures.json").read_text(encoding="utf-8"))
        for f in reg["sets"][0]["figures"]:
            f.pop("practice", None)
        (self.folder / "visuals" / "figures.json").write_text(json.dumps(reg), encoding="utf-8")
        self.assertEqual(self.build(), ["L1.html", "L0.html", "index.html", "about.html"])
        self.assertFalse((self.out / "L1-practice.html").exists())
        self.assertNotIn("practice.html", self.read("L1.html") + self.read("index.html"))
        self.assertIsNone(data_of(self.read("L1.html"))["practiceUrl"])

    def test_photo_figures_come_with_their_image(self):
        import pdf_figure
        reg = json.loads((self.folder / "visuals" / "figures.json").read_text(encoding="utf-8"))
        photo = {"file": "pics/a.png", "labels": [{"part": "one", "name": "One", "text": "t", "at": [1, 1]}], "credit": {"title": "A", "license": "CC BY-SA 4.0", "source": "Commons"}}
        reg["sets"][0]["figures"][0]["photo"] = photo                   # a: has a practice
        reg["sets"][0]["figures"][4]["photo"] = photo                   # e: has none, so its image is not on the practice page
        (self.folder / "visuals" / "figures.json").write_text(json.dumps(reg), encoding="utf-8")
        self.build()
        self.assertIn(build_site.PHOTO_MISSING, data_of(self.read("L1-practice.html"), "photo-data")["a"]["missing"])
        src = Path(self.tmp.name) / "elsewhere"
        (src / "pics").mkdir(parents=True)
        (src / "pics" / "a.png").write_bytes(pdf_figure.png(2, 2, [b"\x00\x00", b"\x00\x00"]))
        self.build(sources=src)
        photos = data_of(self.read("L1-practice.html"), "photo-data")
        self.assertEqual(list(photos), ["a"])
        self.assertEqual(photos["a"], data_of(self.read("L1.html"), "photo-data")["a"])
        self.assertTrue(photos["a"]["src"].startswith("data:image/png;base64,"))
        self.assertNotIn("photo", data_of(self.read("L1-practice.html"))["figures"][-1])
        self.assertFalse(list(self.folder.rglob("*.png")))


class RealCourses(unittest.TestCase):
    """The pages built from the courses in this repository."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.courses = []
        for d in study.domains():
            build_site.build(d, Path(cls.tmp.name) / d)
            cls.courses.append((d, Path(cls.tmp.name) / d, *study.load_course(d)))

    def lessons(self):
        for domain, out, folder, course in self.courses:
            for l in course["lessons"]:
                if (out / f"{l['id']}.html").exists():
                    yield domain, out, folder, course, l

    def test_a_page_for_every_lesson_with_a_practice_and_for_no_other(self):
        for domain, out, folder, course, l in self.lessons():
            sets = [(f["id"], i) for s in build_site.quality.load_figure_sets(folder).values() if s["lesson"] == l["id"]
                    for f in s["figures"] for i, _ in enumerate(f.get("practice") or [])]
            page = out / build_site.practice_file(l["id"])
            with self.subTest(domain=domain, lesson=l["id"]):
                self.assertEqual(page.exists(), bool(sets))
                lesson, index = (out / f"{l['id']}.html").read_text(encoding="utf-8"), (out / "index.html").read_text(encoding="utf-8")
                self.assertEqual(data_of(lesson)["practiceUrl"], page.name if sets else None)
                self.assertEqual(f'href="{page.name}"' in index, bool(sets))
                if sets:
                    text = page.read_text(encoding="utf-8")
                    self.assertEqual(sorted((f, i) for f, i, _ in test_practice.practice_sets(text)), sorted(sets), "every practice set of the lesson is on the page")
                    self.assertEqual(len(data_of(text)["sets"]), len(sets))

    def test_sections_order_anchors_and_links(self):
        for domain, out, folder, course, l in self.lessons():
            name = build_site.practice_file(l["id"])
            if not (out / name).exists():
                continue
            page = (out / name).read_text(encoding="utf-8")
            numbers = build_site.ReaderNumbers(course)
            with self.subTest(domain=domain, lesson=l["id"]):
                want = build_site.practice_sections(folder, course, l)
                self.assertEqual(outline(page), [(numbers.text(h, l["id"]), [f["id"] for f in figs]) for h, figs in want])
                lesson_md = (folder / l["lesson_file"]).read_text(encoding="utf-8")
                heads = [m.group(1).strip() for m in re.finditer(r"^## +(.*)$", lesson_md, re.M)]
                self.assertEqual([h for h in heads if h in [w[0] for w in want]], [w[0] for w in want], "sections are in the lesson's order")
                self.assertEqual(len(ids(page)), len(set(ids(page))), "an id is used twice")
                self.assertIn(f"<title>{html.escape(numbers.name(l['id']))}: Practice the names</title>", page)
                for href in links(page):
                    resolves(self, out, name, href)
                slugs = {build_site.heading_slug(numbers.text(h, l["id"])) for h in heads}
                for href in links(page):
                    if href.startswith(f"{l['id']}.html#"):
                        self.assertIn(href.split("#")[1], slugs)
                on_lesson = {f["id"]: f for f in data_of((out / f"{l['id']}.html").read_text(encoding="utf-8"))["figures"]}
                for f in data_of(page)["figures"]:
                    self.assertEqual(f, on_lesson[f["id"]], "the practice page shows another figure or practice than the lesson page")
                lesson_photos = data_of((out / f"{l['id']}.html").read_text(encoding="utf-8"), "photo-data") if 'id="photo-data"' in page else {}
                for fid, photo in (data_of(page, "photo-data") if 'id="photo-data"' in page else {}).items():
                    self.assertEqual(photo.get("src"), lesson_photos[fid].get("src"), f"{fid}: not the image that the lesson page shows")

    def test_index_links_lead_to_sets(self):
        for domain, out, folder, course in self.courses:
            index = (out / "index.html").read_text(encoding="utf-8")
            for href in links(index):
                resolves(self, out, "index.html", href)

    def test_no_lesson_ids_for_the_reader(self):
        for domain, out, folder, course, l in self.lessons():
            page = out / build_site.practice_file(l["id"])
            if page.exists():
                text = visible(page.read_text(encoding="utf-8").split("<footer>")[0])
                for other in course["lessons"]:
                    self.assertNotRegex(text, rf"(?<![\w-]){re.escape(other['id'])}(?![\w-])")


# Runs before the driver: what the page looks like when it opens. Then it leaves the practice that the page started, since
# the driver begins each set from the figure as it stands outside a practice, as a learner on the lesson page does.
AT_FIRST = r"""
(() => {
  const seen = sel => [...document.querySelectorAll(sel)].filter(e => e.checkVisibility());
  const open = [...document.querySelectorAll("details.set")].filter(d => d.open), on = seen(".np-on"), first = document.querySelector("details.set");
  if (open.length !== 1 || open[0] !== first) PRACTICE_ERRORS.push("at first, the first set's box should be the only open one; open: " + open.map(d => d.id));
  if (on.length !== 1 || !first.contains(on[0])) PRACTICE_ERRORS.push("at first, the first set should be started, and only that one");
  if (!seen(".np-panel").length || seen(".np-launch").length) PRACTICE_ERRORS.push("at first, the practice should be on screen, with no button to press for it");
  const names = seen("#practice svg text:not(.np-t)").map(t => t.textContent);
  if (names.length) PRACTICE_ERRORS.push("at first, names can be read on the picture: " + names.slice(0, 5));
  if (seen(".fig-caption").length) PRACTICE_ERRORS.push("at first, a caption can be read");
  if (scrollY) PRACTICE_ERRORS.push("the page does not open at its top");
  if (document.documentElement.scrollWidth > innerWidth) PRACTICE_ERRORS.push("the page is wider than the window");
  seen(".np-btns button").filter(b => b.textContent === "Leave practice").forEach(b => b.click());
  if (seen(".np-on").length) PRACTICE_ERRORS.push("the practice cannot be left");
})();
"""


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class PlayedInABrowser(unittest.TestCase):
    """Every set on every practice page, played through at phone and desktop width, as on the lesson pages."""

    @classmethod
    def setUpClass(cls):
        cls.pages = {}
        with tempfile.TemporaryDirectory() as t:
            for d in study.domains():
                written = []
                build_site.build(d, Path(t) / d, written=written)
                cls.pages.update({(d, p.stem): p.read_text(encoding="utf-8") for p in written if p.name.endswith("-practice.html")})
        if not cls.pages:
            raise unittest.SkipTest("no lesson has a names practice")
        cls.reports = test_practice.play({k: p.replace("</body>", f"<script>{AT_FIRST}</script>\n</body>", 1) for k, p in cls.pages.items()})

    def test_every_set_was_played(self):
        for key, r in self.reports.items():
            self.assertEqual([(s["figure"], s["set"]) for s in r["sets"]], [(f, i) for f, i, _ in test_practice.practice_sets(self.pages[key[:2]])], key)
            self.assertEqual(r["width"], test_practice.SIZES[key[2]][0])
            for s in r["sets"]:
                for what in ("labels", "taps", "misses", "looks", "names", "runs", "leaves"):
                    self.assertTrue(s["counts"].get(what), f"{key} {s['figure']}: nothing was checked under {what}")

    def test_nothing_goes_wrong(self):
        found = [f"{' '.join(key)}, {s['figure']} set {s['set']}: {p['check']}: {p['text']}" for key, r in self.reports.items() for s in r["sets"] for p in s["problems"]]
        found += [f"{' '.join(k)}: {e}" for k, r in self.reports.items() for e in r["errors"]]
        self.assertFalse(found, "\n" + "\n".join(found))


if __name__ == "__main__":
    unittest.main()
