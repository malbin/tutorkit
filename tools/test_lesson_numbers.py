"""Lesson numbers on the built pages: readers see "Lesson N" in study order, while ids stay in files, links and scripts.

The last class opens every built page in a headless browser, works its figures, and looks for lesson ids a reader could
see. It needs Edge, Chrome or Chromium (see test_practice.py); without one it is skipped. Nothing is fetched."""
import copy
import io
import json
import re
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import build_site
import study
from test_practice import BROWSER, prepared
from test_quality import BANK, COURSE, LESSON_MD, Box

ORDER = ("L01", "L02", "L04", "L03")


class ReaderNumbersTests(unittest.TestCase):
    def setUp(self):
        self.n = build_site.ReaderNumbers({"lessons": [{"id": i} for i in ORDER]})

    def same(self, pairs, here=None):
        for given, want in pairs.items():
            self.assertEqual(self.n.text(given, here), want)

    def test_numbers_follow_the_study_order(self):
        self.assertEqual([self.n.place(i) for i in ORDER], [f"Lesson {k} of 4" for k in (1, 2, 3, 4)])

    def test_mentions_in_prose(self):
        self.same({"# L04: Forces": "# Lesson 3: Forces", "From L04, the gas": "From Lesson 3, the gas", "(L01's risk).": "(Lesson 1's risk).",
                   "here (lesson L03).": "here (Lesson 4).", "Lessons L02 and L04 open": "Lesson 2 and Lesson 3 open", "See L03.": "See Lesson 4.",
                   "L01/L02 cover it": "Lesson 1/Lesson 2 cover it", "**Leads to:** L02 (x), M03 (y)": "**Leads to:** Lesson 2 (x), M03 (y)",
                   "[L03](L03.html) is next": "[Lesson 4](L03.html) is next", "<b id=\"L03\">L03</b>": "<b id=\"L03\">Lesson 4</b>"})

    def test_objectives(self):
        self.same({"(L04-O2, O3)": "(Lesson 3, objectives 2 and 3)", "L02-O1 says": "Lesson 2, objective 1 says"})
        self.same({"- **L04-O1.** Convert": "- **Objective 1 (O1).** Convert", "(L04-O2, O3): x": "(objectives 2 and 3): x", "(L04-O1–O3)": "(objectives 1–3)",
                   "(L04-O1, L04-O4)": "(objectives 1 and 4)", "It helps. L04-O1 is first": "It helps. Objective 1 is first", "(L03-O1, L03-O2)": "(Lesson 4, objectives 1 and 2)",
                   "(O1) needs O2 in the air": "(O1) needs O2 in the air"}, "L04")

    def test_ids_that_are_not_prose_stay(self):
        for s in ("L03", "FIG-L03", "claims L03-C27", "`claims/L03.json` and `L03`", "claims/L03.json", "L03.html", "https://example.org/a?x=L03", "#L03 .x", "[data-lesson=L03] a",
                  "XL03 L031 L05", "```\nstudy.py --lesson L03\n```", '<i data-lesson="L03" class="x L03">'):
            self.assertEqual(self.n.text(s), s)

    def test_data_keeps_keys_and_citations(self):
        given = {"id": "see L03", "L03": 1, "caption": "as in L03", "credit": {"title": "Plate L03 of 9"}, "items": [{"name": "L03 ring", "mark": ["a L03"]}]}
        self.assertEqual(self.n.data(given), {**given, "caption": "as in Lesson 4", "items": [{"name": "Lesson 4 ring", "mark": ["a L03"]}]})

    def test_scripts_change_only_in_the_text_they_draw(self):
        js = r'''// L03 can't
const L03 = {"L03": 1}, re = /["'] L03/g, half = L03 / 2; /* it's L03 */
say("liner (lesson L03)", 'it\'s L03 too', `see L03 ${on["L03"] + `and L04 ${L03}`} L02`);'''
        want = r'''// L03 can't
const L03 = {"L03": 1}, re = /["'] L03/g, half = L03 / 2; /* it's L03 */
say("liner (Lesson 4)", 'it\'s Lesson 4 too', `see Lesson 4 ${on["L03"] + `and Lesson 3 ${L03}`} Lesson 2`);'''
        self.assertEqual(self.n.script(js), want)


class StudyOrderIdTests(unittest.TestCase):
    """engine-mechanics ids were renumbered to the study order on 2026-12-14, so on its pages ReaderNumbers changes only
    the wording ("L03" reads "Lesson 3"). The out-of-order course above keeps the mechanism tested for other courses."""

    def test_engine_mechanics_ids_follow_the_study_order(self):
        course = study.load_course("engine-mechanics")[1]
        ids, modules = [l["id"] for l in course["lessons"]], [m["id"] for m in course["modules"]]
        self.assertEqual(ids, [f"L{k:02d}" for k in range(1, len(ids) + 1)])
        self.assertEqual(modules, [f"M{k:02d}" for k in range(1, len(modules) + 1)])
        self.assertEqual([i for m in course["modules"] for i in m["lesson_ids"]], ids)
        self.assertEqual(course["module_order_decision"]["order"], modules)
        n = build_site.ReaderNumbers(course)
        for k, i in enumerate(ids, 1):
            self.assertEqual((n.name(i), n.text(f"See {i}-O1."), study.lesson_label(course, i)),
                             (f"Lesson {k}", f"See Lesson {k}, objective 1.", f"{i} (Lesson {k})"))


class BuiltPageTests(Box):
    """A course whose second lesson in study order is called L0, so that an id and its number cannot be mixed up."""

    def setUp(self):
        super().setUp()
        course, bank = copy.deepcopy(COURSE), copy.deepcopy(BANK)
        course["lessons"].append(dict(copy.deepcopy(course["lessons"][0]), id="L0", title="after L1", objectives=[], prerequisite_lesson_ids=["L1"],
                                      lesson_file="lessons/L0.md", assessment_file="assessments/L0.json"))
        course["modules"][0]["lesson_ids"] = ["L1", "L0"]
        self.write(course=course, bank=bank)
        (self.folder / "lessons" / "L0.md").write_text(LESSON_MD.replace("## Orientation\nx", "## Orientation\nBuilds on L1."), encoding="utf-8")
        (self.folder / "assessments" / "L0.json").write_text(json.dumps({"lesson_id": "L0", "questions": []}), encoding="utf-8")

    def test_page_and_index(self):
        out = Path(self.tmp.name) / "site"
        self.assertEqual([p.name for p in build_site.build("d2", out)], ["L1.html", "L0.html"])
        page, index = ((out / f).read_text(encoding="utf-8") for f in ("L0.html", "index.html"))
        self.assertIn("<title>Lesson 2: after Lesson 1</title>", page)
        self.assertIn("· Lesson 2 of 2</div>", page)
        self.assertNotIn("lesson id <code>", page)          # no maintainers' line with the ids
        self.assertNotIn("For maintainers", index)
        data = json.loads(page.split('id="lesson-data">')[1].split("</script>")[0])
        self.assertEqual((data["lessonId"], data["lessonName"]), ("L0", "Lesson 2"))
        self.assertIn("Builds on Lesson 1.", data["markdown"])
        self.assertIn('<span class="sr">Lesson </span>2</span><h4 class="lesson-title"><a href="L0.html">after Lesson 1</a></h4>', index)
        self.assertLess(index.index('<span class="sr">Lesson </span>1<'), index.index('<span class="sr">Lesson </span>2<'))

    def test_index_shows_material_not_written_yet(self):
        """Every module stands on the index in the decided order. A lesson without a page, each planned topic and a module with
        nothing under it get a plain "Not written yet" entry: no link, no number, no id, no status."""
        course = json.loads((self.folder / "curriculum.json").read_text(encoding="utf-8"))
        course["lessons"].append(dict(copy.deepcopy(course["lessons"][0]), id="L7", title="planned after L0", status="draft", objectives=[],
                                      prerequisite_lesson_ids=["L0"], lesson_file="lessons/L7.md", assessment_file="assessments/L7.json"))
        course["modules"][0]["lesson_ids"].append("L7")
        course["modules"][0]["planned_topics"] = [{"topic": "Bearings and the flywheel", "sources": ["x"]}]
        course["modules"][1]["planned_topics"] = [{"topic": "Governors (scope to confirm)", "sources": ["x"]}, "Fuel supply"]
        course["modules"].append({"id": "M3", "title": "Lubrication", "status": "draft", "lesson_ids": []})
        course["module_order_decision"] = {"order": ["M1", "M3", "M2"]}
        (self.folder / "curriculum.json").write_text(json.dumps(course), encoding="utf-8")
        out = Path(self.tmp.name) / "site"
        build_site.build("d2", out)
        index = (out / "index.html").read_text(encoding="utf-8")
        lessons = index.split('<section class="lessons"')[1].split("</section>")[0]
        groups = {m: body for m, body in re.findall(r'<h3 class="module">([^<]*)</h3>(.*?)(?=<h3 class="module">|$)', lessons, re.S)}
        self.assertEqual(list(groups), ["m", "Lubrication", "m2"])
        planned = lambda body: re.findall(r"<li>(.*?)</li>", body.split('<ul class="planned">')[1].split("</ul>")[0])
        label = '<span class="label">Not written yet</span>'
        # a module with written lessons, a lesson record with no page, and a planned topic
        self.assertIn('<a href="L1.html">', groups["m"])
        self.assertIn('<a href="L0.html">', groups["m"])
        self.assertEqual(planned(groups["m"]), [f'<span class="what">planned after Lesson 2</span> {label}',
                                                f'<span class="what">Bearings and the flywheel</span> {label}'])
        self.assertEqual(planned(groups["Lubrication"]), [label])
        self.assertEqual(planned(groups["m2"]), [f'<span class="what">Governors</span> {label}', f'<span class="what">Fuel supply</span> {label}'])
        for body in groups.values():
            listed = body.split('<ul class="planned">')[1]
            self.assertNotIn("<a ", listed)
            self.assertNotRegex(listed, r"L\d|M\d|draft|class=\"num\"|\d{4}-\d\d")
        self.assertFalse((out / "L7.html").exists())
        self.assertNotIn("L7.html", index)

    def test_study_prints_the_number_beside_the_id(self):
        study.set_position("d2", "L0", "Orientation")
        for command in (study.status, study.show_position):
            with redirect_stdout(io.StringIO()) as out:
                command("d2")
            self.assertIn("L0 (Lesson 2)", out.getvalue())
        with redirect_stdout(io.StringIO()) as out:
            study.next_steps("d2")
        self.assertIn("L1 (Lesson 1), l: concepts below", out.getvalue())


# A Markdown reader that keeps every line of the lesson (the one in test_practice.py only needs the headings) and marks code.
MARKED = r"""<script>
window.marked = { parse: md => md.split("\n").filter(l => l.trim()).map(l => {
  const h = l.match(/^(#{1,6}) (.*)/), e = document.createElement(h ? "h" + h[1].length : "p");
  e.textContent = h ? h[2] : l.replace(/^\s*(?:[-*]|\d+\.)\s+/, "").replace(/^\*+(?=\w)/, "");
  e.innerHTML = e.innerHTML.replace(/`([^`]+)`/g, "<code>$1</code>"); return e.outerHTML; }).join("") };
</script>"""
# Works everything on the page that can be worked, and keeps each visible text and spoken label that names a lesson id.
# File names shown as code and the maintainers' line in the footer are meant to show ids; the tutor prompt needs them too.
CRAWL = r"""<script>
(async () => {
  const ids = new RegExp("(" + %s.join("|") + ")(?![0-9])"), found = new Set(), seen = { texts: 0, worked: 0 };
  const look = root => {
    const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const n = walk.currentNode, p = n.parentElement;
      if (p.closest("script, style, textarea, #crawl")) continue;
      seen.texts++;
      if (ids.test(n.textContent) && !(p.closest("code") && (p.closest("footer") || n.textContent.includes("/")))) found.add(n.textContent.trim().slice(0, 200));
    }
    for (const e of root.querySelectorAll("*")) for (const a of ["aria-label", "title", "alt", "placeholder", "data-term", "data-def"])
      if (ids.test(e.getAttribute(a) || "")) found.add(a + ": " + e.getAttribute(a).slice(0, 200));
    if (ids.test(document.title)) found.add("title: " + document.title);
  };
  look(document.body);
  const all = q => [...document.querySelectorAll(q)];
  // one piece of each part per figure: a drawn part can have hundreds
  const parts = new Map(all("[data-part]").map(e => [e.closest("[data-figure]").dataset.figure + " " + e.dataset.part, e]));
  for (const e of [...parts.values(), ...all(".gl"), ...all("article input"), ...all("article button:not([data-np-figure])"), ...all("[data-np-figure]")]) {
    if (!e.checkVisibility()) continue;                 // replaced by a redraw, or put away during a names practice
    seen.worked++;
    const near = e.closest(".fig-block") || document.querySelector(".gl-tip");        // where its effect shows
    const b = e.getBoundingClientRect(), at = { bubbles: true, clientX: b.x + b.width / 2, clientY: b.y + b.height / 2 };
    e.dispatchEvent(new PointerEvent("pointermove", at)); e.dispatchEvent(new MouseEvent("mouseenter", at)); look(near);
    if (e.type === "range") for (const v of [e.min, (+e.min + +e.max) / 2, e.max]) { e.value = v; e.dispatchEvent(new Event("input", { bubbles: true })); look(near); }
    else { e.dispatchEvent(new MouseEvent("click", at)); look(near); }
  }
  look(document.body);
  const pre = document.createElement("pre");
  pre.id = "crawl"; pre.textContent = JSON.stringify({ found: [...found], errors: window.PRACTICE_ERRORS, ...seen, figures: all(".fig-block [data-figure]").filter(f => f.children.length).length });
  document.body.appendChild(pre);
})();
</script>"""


def crawl(page, ids, folder):
    """What CRAWL saw on a built page in a headless browser."""
    path = Path(folder) / "page.html"
    path.write_text(prepared(page, {"seed": 7}).replace("</head>", MARKED + "</head>", 1).rsplit("<script>", 1)[0] + CRAWL % json.dumps(ids) + "</body></html>", encoding="utf-8")
    dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--disable-sync", "--disable-background-networking",
                          "--host-resolver-rules=MAP * ~NOTFOUND", "--window-size=1280,900", f"--user-data-dir={Path(folder) / 'profile'}", "--virtual-time-budget=1000",
                          "--dump-dom", path.as_uri()], capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="crawl">(.*?)</pre>', dom, re.S)
    if not m:
        raise AssertionError("the page did not finish: " + dom[-500:])
    return json.loads(build_site.html.unescape(m.group(1)))


@unittest.skipUnless(BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class VisibleTextTests(unittest.TestCase):
    def test_no_lesson_id_is_left_for_a_reader_to_see(self):
        for domain in study.domains():
            ids = [l["id"] for l in study.load_course(domain)[1]["lessons"]]
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
                paths = build_site.build(domain, t)
                for p in [*paths, paths[0].with_name("index.html")]:
                    page = p.read_text(encoding="utf-8")
                    r = crawl(page, ids, t)
                    with self.subTest(page=f"{domain}/{p.name}"):
                        self.assertEqual(r["found"], [])
                        self.assertEqual(r["errors"], [])
                        self.assertGreater(r["texts"], 5)
                        if p in paths:
                            self.assertEqual(r["figures"], len(json.loads(page.split('id="lesson-data">')[1].split("</script>")[0])["figures"]))

    def test_the_check_notices_an_id(self):
        page = build_site.document('<title>x</title><div class="page"><p>see L9</p><code>a/L9.json</code></div>')
        page = page.replace("</body>", "<script></script></body>")
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            self.assertEqual(crawl(page, ["L9"], t)["found"], ["see L9"])


if __name__ == "__main__":
    unittest.main()
