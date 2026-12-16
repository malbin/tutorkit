"""Worked examples on the lesson page (build_site revealWorked, WORKED_FRAME): one line above each saying what it is for, each
step shown by its lead with its reasoning closed, one control to open them all, and nothing closed for print, without scripts, in a
step without a lead, or in a practice task. The rules run in the browser; these tests run them on a small page in a headless
browser (skipped without one).
"""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_site
from test_practice import BROWSER

FIXTURE = """
<h2>Worked examples and practice</h2>
<p><strong>Worked example: a case.</strong> A thing happens. Which way does it go?</p>
<ol>
<li><em>Which two sides?</em> The left side and the right side.</li>
<li><em>Which side is higher?</em> The left, because it is fuller.</li>
<li>A plain step with no lead, shown as it is.</li>
</ol>
<p><em>Does it make sense?</em> Yes: full things push on empty ones.</p>
<p>The idea to keep: name the two sides first, then compare them.</p>
<p>The expert's choices were: name the sides, then compare them.</p>
<p><strong>Partly guided: a task.</strong> Do the same for another case.</p>
<ol>
<li><em>Which two sides?</em> Name them.</li>
<li><em>Which is higher?</em> Say why.</li>
</ol>
<p><strong>Worked example: told as prose.</strong> Here the case is told in one paragraph, with no steps.</p>
<p>The idea to keep: a case told as prose has nothing to open.</p>
<ol>
<li><strong>Worked example (in a list): a listed case.</strong> Two people disagree.
<ul>
<li><strong>Claim 1:</strong> the first claim, and why it fails.</li>
<li><strong>Claim 2:</strong> the second claim, and why it holds.</li>
<li>The idea to keep: test each claim on its own.</li>
</ul>
</li>
<li><strong>On your own.</strong> <em>Try one more?</em></li>
</ol>
"""
RUN = r"""<script>
const art = document.getElementById("lesson");
const t = n => n.textContent.replace(/\s+/g, " ").trim();
const shown = el => !!el && el.checkVisibility() && el.getBoundingClientRect().height > 0;
const out = {};
out.beforeScript = [...art.querySelectorAll("li, p")].every(shown);
tagBlocks(art, %s, %s, []);
out.found = revealWorked(art, %s, %s);
const steps = [...art.querySelectorAll(".wr-item")];
const bodies = s => s.querySelector(".wr-step").getAttribute("aria-controls").split(" ").map(i => document.getElementById(i));
out.frames = [...art.querySelectorAll(".wr-frame > span")].map(t);
out.closed = steps.map(s => ({ lead: t(s.querySelector(".wr-step")), leadShown: shown(s.querySelector(".wr-step")), bodyShown: bodies(s).some(shown),
  expanded: s.querySelector(".wr-step").getAttribute("aria-expanded"), inDom: bodies(s).map(t).join(" ") }));
const find = text => [...art.querySelectorAll("li, p")].find(x => t(x).includes(text));
out.plainStep = { item: find("A plain step").classList.contains("wr-item"), shown: shown(find("A plain step")) };
out.expert = shown(find("The expert's choices"));
out.practice = [...art.querySelectorAll("li")].filter(li => /Name them|Say why|Try one more/.test(t(li))).map(li => ({ item: li.classList.contains("wr-item"), button: !!li.querySelector("button") }));
out.takeaways = [...art.querySelectorAll("li, p")].filter(x => t(x).startsWith("The idea to keep")).map(x => ({ item: x.classList.contains("wr-item"),
  lead: x.querySelector(".wr-step") ? t(x.querySelector(".wr-step")) : null, shown: shown(x), restShown: x.classList.contains("wr-item") ? bodies(x).some(shown) : null,
  rest: x.classList.contains("wr-item") ? bodies(x).map(t).join(" ") : t(x),
  lastInAll: (() => { const a = x.closest("li") && x.closest("li").parentElement.closest("li") ? x.closest("li").parentElement.closest("li").querySelector(".wr-all") : art.querySelector(".wr-all");
    return x.classList.contains("wr-item") && !!a && a.getAttribute("aria-controls").split(" ").pop() === bodies(x).pop().id; })() }));
steps[0].querySelector(".wr-step").click();
out.oneOpen = [bodies(steps[0]).every(shown), steps[0].querySelector(".wr-step").getAttribute("aria-expanded"), bodies(steps[1]).some(shown)];
steps[0].querySelector(".wr-step").click();
const all = [...art.querySelectorAll(".wr-all")];
out.allLabels = all.map(t);
all[0].click();
const first = steps.filter(s => all[0].getAttribute("aria-controls").split(" ").includes(bodies(s)[0].id));
out.afterShowAll = { label: t(all[0]), open: first.length && first.every(s => bodies(s).every(shown)), othersClosed: steps.filter(s => !first.includes(s)).every(s => !bodies(s).some(shown)) };
out.takeawayInShowAll = first.some(s => t(s).startsWith("The idea to keep") && bodies(s).every(shown));
all[0].click();
out.afterHideAll = { label: t(all[0]), closed: first.every(s => !bodies(s).some(shown)) };
// print: the same rules with the print rule applied to the screen
const css = [...document.querySelectorAll("style")].map(s => s.textContent).join("\n");
const m = css.match(/@media print\s*\{[\s\S]*?\n\}/);
out.printRule = !!m;
if (m) { const st = document.createElement("style"); st.textContent = m[0].replace("@media print", "@media all"); document.head.appendChild(st); }
out.printOpen = steps.every(s => bodies(s).every(shown));
out.printTakeaways = steps.filter(s => t(s).startsWith("The idea to keep")).map(s => bodies(s).every(shown));
out.printNoControls = all.every(a => !shown(a));
const pre = document.createElement("pre"); pre.id = "dump"; pre.textContent = JSON.stringify(out);
document.body.appendChild(pre);
</script>"""


def run(folder):
    js = build_site.PAGE_JS[:build_site.PAGE_JS.index("\n(() => {")]
    P = json.dumps(build_site.BLOCK_PHRASES)
    page = (f'<!doctype html><html><head><meta charset="utf-8"><style>{build_site.PAGE_CSS}{build_site.FIGURE_TOKENS}{build_site.SHEET_CSS}{build_site.LESSON_CSS}</style></head>'
            f'<body><div class="layout"><article id="lesson">{FIXTURE}</article></div><script>{build_site.FIGURE_JS}{js}</script>'
            + RUN % (P, json.dumps(build_site.SYMBOLS), P, json.dumps(build_site.WORKED_FRAME)) + "</body></html>")
    path = Path(folder) / "worked.html"
    path.write_text(page, encoding="utf-8")
    dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--host-resolver-rules=MAP * ~NOTFOUND",
                          f"--user-data-dir={Path(folder) / 'profile'}", "--window-size=1280,900", "--virtual-time-budget=2000", "--dump-dom", path.as_uri()],
                         capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="dump">(.*?)</pre>', dom, re.S)
    if not m:
        raise AssertionError("the fixture did not finish: " + dom[-500:])
    return json.loads(build_site.html.unescape(m.group(1)))


class FrameWording(unittest.TestCase):
    def test_one_plain_line_with_no_subject_or_method_words(self):
        self.assertIsInstance(build_site.WORKED_FRAME, str)
        self.assertLess(len(build_site.WORKED_FRAME), 160)
        for w in ("scaffold", "metacogn", "worked example", "rubric", "tutor"):
            self.assertNotIn(w, build_site.WORKED_FRAME.lower())

    def test_the_lesson_page_passes_it_to_the_page_script(self):
        self.assertIn('"workedFrame": WORKED_FRAME', Path(build_site.__file__).read_text(encoding="utf-8"))
        self.assertIn("revealWorked(art, data.blockPhrases, data.workedFrame)", build_site.PAGE_JS)


@unittest.skipUnless(BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class WorkedStepsOnThePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            cls.r = run(t)

    def test_without_the_script_every_step_is_open(self):
        self.assertTrue(self.r["beforeScript"])

    def test_the_framing_line_once_per_worked_example(self):
        self.assertEqual([f["example"] for f in self.r["found"]],
                         ["Worked example: a case.", "Worked example: told as prose.", "Worked example (in a list): a listed case."])
        first = build_site.WORKED_FRAME.split(". ")[0] + "."
        self.assertEqual(self.r["frames"], [build_site.WORKED_FRAME, first, build_site.WORKED_FRAME])

    def test_an_example_with_no_steps_gets_only_the_first_sentence(self):
        # the prose example has nothing closed, so the sentence about closed steps would not fit it
        no_steps = [i for i, f in enumerate(self.r["found"]) if f["steps"] == 0]
        self.assertEqual(no_steps, [1])
        frame = self.r["frames"][1]
        self.assertTrue(build_site.WORKED_FRAME.startswith(frame))
        self.assertTrue(frame.endswith("."))
        self.assertNotIn("closed", frame)
        self.assertNotIn("open it", frame)
        for i, f in enumerate(self.r["found"]):
            if f["steps"]:
                self.assertEqual(self.r["frames"][i], build_site.WORKED_FRAME)

    def test_steps_closed_by_default_with_their_leads_visible_and_reasoning_in_the_page(self):
        self.assertEqual([s["lead"] for s in self.r["closed"]],
                         ["Which two sides?", "Which side is higher?", "Does it make sense?", "The idea to keep", "Claim 1:", "Claim 2:", "The idea to keep"])
        for s in self.r["closed"]:
            with self.subTest(step=s["lead"]):
                self.assertTrue(s["leadShown"])
                self.assertFalse(s["bodyShown"])
                self.assertEqual(s["expanded"], "false")
                self.assertTrue(s["inDom"])
        self.assertIn("because it is fuller", self.r["closed"][1]["inDom"])

    def test_the_takeaway_is_the_last_closed_step_where_there_are_steps(self):
        self.assertEqual([f["steps"] for f in self.r["found"]], [4, 0, 3])
        with_steps = [x for x in self.r["takeaways"] if x["item"]]
        self.assertEqual(len(with_steps), 2)
        for x in with_steps:
            with self.subTest(rest=x["rest"]):
                self.assertEqual(x["lead"], "The idea to keep")
                self.assertFalse(x["restShown"])
                self.assertTrue(x["lastInAll"])
                self.assertTrue(x["rest"].startswith(":"))
        self.assertIn("compare them", with_steps[0]["rest"])
        self.assertIn("each claim on its own", with_steps[1]["rest"])

    def test_the_takeaway_stays_plain_text_where_there_are_no_steps(self):
        plain = [x for x in self.r["takeaways"] if not x["item"]]
        self.assertEqual(len(plain), 1)
        self.assertIsNone(plain[0]["lead"])
        self.assertTrue(plain[0]["shown"])
        self.assertEqual(plain[0]["rest"], "The idea to keep: a case told as prose has nothing to open.")

    def test_show_all_and_print_open_the_takeaway(self):
        self.assertTrue(self.r["takeawayInShowAll"])
        self.assertEqual(self.r["printTakeaways"], [True, True])

    def test_one_step_opens_alone(self):
        self.assertEqual(self.r["oneOpen"], [True, "true", False])

    def test_show_all_opens_every_step_of_its_example_and_hide_all_closes_them(self):
        self.assertEqual(self.r["allLabels"], ["Show all steps", "Show all steps"])     # the prose example has no control
        self.assertEqual(self.r["afterShowAll"], {"label": "Hide all steps", "open": True, "othersClosed": True})
        self.assertEqual(self.r["afterHideAll"], {"label": "Show all steps", "closed": True})

    def test_a_step_without_a_lead_and_the_text_after_the_steps_stay_open(self):
        self.assertEqual(self.r["plainStep"], {"item": False, "shown": True})
        self.assertTrue(self.r["expert"])

    def test_practice_tasks_are_untouched(self):
        self.assertEqual(len(self.r["practice"]), 3)
        self.assertFalse([p for p in self.r["practice"] if p["item"] or p["button"]])

    def test_printed_every_step_is_open(self):
        self.assertTrue(self.r["printRule"])
        self.assertTrue(self.r["printOpen"])
        self.assertTrue(self.r["printNoControls"])


if __name__ == "__main__":
    unittest.main()
