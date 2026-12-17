"""The L05 figure set (FIG-L05): what it is meant to hold, that its claims are on file, that none of it gives away a bank
answer, and (with a browser on this machine) that the drawn figures show the numbers the lesson works out.

The browser part builds the lesson page into a temporary folder, drives the power ring, the six-cylinder crankshaft and the
stroke chart the way a learner would, and compares every readout with arithmetic done here, independently of the figure code.
Without Edge, Chrome or Chromium the browser tests are skipped."""
import html
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_site
import quality
import study
import test_practice

DOMAIN = "engine-mechanics"
COURSE = Path(study.__file__).resolve().parent.parent / "courses" / DOMAIN
IDS = ["crank-angle-tm", "cylinder-layouts", "six-crankshaft", "crank-throws-tm", "power-ring", "power-strokes-tm", "fold-turns", "stroke-chart"]
STATUSES = {"verified", "reasoning", "defers-to-manual"}


def load(name):
    return json.loads((COURSE / name).read_text(encoding="utf-8"))


def fig_set():
    return next(s for s in load("visuals/figures.json")["sets"] if s["id"] == "FIG-L05")


def plain(text):
    return re.sub(r"\s+", " ", text.replace("*", "")).strip().lower()


class FigureSet(unittest.TestCase):
    def test_the_set_holds_the_planned_figures_in_order_of_the_lesson(self):
        s = fig_set()
        self.assertEqual(s["lesson"], "L05")
        self.assertEqual([f["id"] for f in s["figures"]], IDS)
        for f in s["files"]:
            self.assertTrue((COURSE / f).is_file(), f)

    def test_titles_and_anchors_are_in_the_lesson(self):
        lesson = plain((COURSE / "lessons" / "L05.md").read_text(encoding="utf-8"))
        for f in fig_set()["figures"]:
            self.assertIn(plain(f["title"]), lesson, f["id"])
            self.assertIn(plain(f["after_heading"]), lesson, f["id"])
            if f.get("after_text"):
                self.assertIn(plain(f["after_text"]), lesson, f["id"])

    def test_figures_check_out_in_the_course_validator(self):
        sets = quality.validate_figures(COURSE, load("curriculum.json"))
        self.assertIn("FIG-L05", sets)

    def test_the_photo_figures_come_from_the_manual_only(self):
        photos = {f["id"]: f for f in fig_set()["figures"] if f.get("photo")}
        self.assertEqual(sorted(photos), ["crank-angle-tm", "crank-throws-tm", "power-strokes-tm"])
        for f in photos.values():
            self.assertIn("tm-9-8000", f["photo"]["pdf"]["file"].lower().replace("_", "-").replace(" ", "-") or "tm-9-8000")
            self.assertTrue((COURSE / "visuals" / "photos" / f"fig-l05-{f['id']}.png").is_file(), f["id"])

    def test_only_the_in_line_drawings_of_the_throws_figure_are_shown(self):
        f = next(f for f in fig_set()["figures"] if f["id"] == "crank-throws-tm")
        self.assertEqual(f["photo"]["crop"], [0, 0, 2112, 900])
        shown = {k: v for k, v in f.items() if k != "after_text"}       # the anchor text is only where the lesson puts it
        text = json.dumps(shown).lower()
        for word in ("v-type", "twelve", "v-8", "eight", "1r"):
            self.assertNotIn(word, text)

    def test_claims_are_on_file_with_a_status(self):
        claims = load("claims/FIG-L05.json")
        self.assertEqual(claims["artifact_id"], "FIG-L05")
        self.assertFalse(claims["reviewed"])
        ids = [c["id"] for c in claims["claims"]]
        self.assertEqual(ids, [f"FIG-L05-C{i:02d}" for i in range(1, len(ids) + 1)])
        for c in claims["claims"]:
            self.assertIn(c["status"], STATUSES, c["id"])
            self.assertTrue(c["citations"], c["id"])
            self.assertTrue(c["note"].strip(), c["id"])

    def test_nothing_gives_away_a_bank_answer(self):
        """The assessed questions ask for a spacing the figures must not show (3 and 12 cylinders, 130 and 150 degree pushes),
        a firing order of a six that the manual does not print, and the dead-cylinder case."""
        js = (COURSE / "visuals" / "l05-figures.js").read_text(encoding="utf-8")
        figs = json.dumps(fig_set()["figures"]).lower()
        for text in (js.lower(), figs):
            for banned in ("1-4-2-6-3-5", "130°", "150°", "12 cylinders", "3 cylinders", "dead cylinder", "misfir",
                           "5 and 8", "8 and 5"):
                self.assertNotIn(banned, text)
        self.assertEqual(re.findall(r'data-n="(\d+)"', js), ["1", "4", "6", "8"])
        self.assertNotIn('type="number"', js)

    def test_the_opposed_panel_draws_no_shared_crankpin(self):
        """TM 9-8000 says only that opposing cylinders share 'a common crankshaft journal'; the drawing must not settle it."""
        js = (COURSE / "visuals" / "l05-figures.js").read_text(encoding="utf-8")
        self.assertRegex(js, r'key: "opposed"[^\n]*pin: null')

    def test_figure_text_does_not_describe_the_manual_drawings_by_shade(self):
        """The manual's drawings are shown inverted in dark theme, so 'dark' or 'black' parts would be wrong there."""
        text = json.dumps([f for f in fig_set()["figures"] if f.get("photo")]).lower()
        for word in ("dark block", "black arc", "black ", "dark "):
            self.assertNotIn(word, text)

    def test_no_lesson_id_in_what_a_learner_sees(self):
        js = (COURSE / "visuals" / "l05-figures.js").read_text(encoding="utf-8")
        self.assertFalse(re.findall(r"['\"`>][^'\"`<]*\bL0\d\b[^'\"`<]*['\"`<]", js))


# ---------------------------------------------------------------------------------------------- browser

COLLECT = r"""<script>
addEventListener("load", () => setTimeout(() => {
  const out = { errors: PRACTICE_ERRORS, ring: {}, six: {}, chart: {} };
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const set = (input, v) => { input.value = v; input.dispatchEvent(new Event("input", { bubbles: true })); };
  const ring = fig("power-ring");
  for (const n of [1, 4, 6, 8]) {
    ring.querySelector(`[data-n="${n}"]`).click();
    const g = k => ring.querySelector(`[data-r="${k}"]`).textContent.trim();
    out.ring[n] = { every: g("every"), push: g("push"), gapname: g("gapname"), gap: g("gap"), at: g("at") };
  }
  const six = fig("six-crankshaft"), sl = six.querySelector('[data-a="turn"]');
  for (let a = 0; a <= 720; a += 30) { set(sl, a); out.six[a] = six.querySelector('[data-r="top"]').textContent.trim(); }
  const chart = fig("stroke-chart");
  chart.querySelectorAll(".l5-head button").forEach(b => b.click());
  out.axis = chart.querySelector(".l5-axis").textContent;
  const cs = chart.querySelector('input[type="range"]');
  set(cs, 300); out.nowlab300 = chart.querySelector(".l5-nowlab").textContent.trim();
  out.marks = chart.querySelectorAll(".l5-bar .l5-mark").length;
  for (let x = 0; x <= 720; x += 10) {
    set(cs, x);
    out.chart[x] = [...chart.querySelectorAll(".l5-row")].map(r => [r.querySelector("strong").textContent.trim(), r.querySelector(".l5-read").textContent.trim()]);
  }
  const pre = document.createElement("pre"); pre.id = "l5result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""

ORDER = [1, 5, 3, 6, 2, 4]
STROKES = ["Intake", "Compression", "Power", "Exhaust"]


def expected_ring(n):
    gap = 720 / n - 145
    return {"every": f"{720 // n}°", "push": "145°", "gapname": "Gap, with no push" if gap > 0 else "Power overlap",
            "gap": f"{abs(round(gap))}°", "at": "0 to 1" if gap > 0 else "1 to 2"}


def expected_six(a):
    for name, base in (("1 and 6", 0), ("2 and 5", 240), ("3 and 4", 120)):
        if (a + base) % 360 == 0:
            return name
    return "none exactly"


def expected_row(x, k):
    own = (x - 120 * k) % 720
    if own == 360:
        return "TDC on the compression stroke"
    if own == 0:
        return "TDC on the exhaust stroke"
    if own == 180:
        return "BDC, between the intake and compression strokes"
    if own == 540:
        return "BDC, between the power and exhaust strokes"
    d = own - 360
    return f"{STROKES[own // 180]} stroke, {abs(d)}° {'before' if d < 0 else 'after'} its TDC on the compression stroke"


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class DrawnFigures(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t) if p.stem == "L05")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                                      "--virtual-time-budget=20000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=180, encoding="utf-8")
        found = re.search(r'<pre id="l5result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))

    def test_no_errors_while_driving_the_figures(self):
        self.assertEqual(self.out["errors"], [])

    def test_ring_readouts_match_the_spacing_arithmetic(self):
        for n in (1, 4, 6, 8):
            self.assertEqual(self.out["ring"][str(n)], expected_ring(n), n)

    def test_the_end_view_names_the_pair_at_the_top(self):
        for a in range(0, 721, 30):
            self.assertEqual(self.out["six"][str(a)], expected_six(a), a)

    def test_stroke_chart_scale_counts_from_now(self):
        axis = self.out["axis"]
        for words in ("before now", "after now", "now"):
            self.assertIn(words, axis)
        self.assertNotIn("stroke", axis)                  # no one cylinder's stroke names above all six bars
        self.assertEqual(self.out["nowlab300"], "60° before now")
        self.assertEqual(self.out["marks"], 6)            # the pointer is a mark in every bar

    def test_stroke_chart_readouts_follow_the_firing_order(self):
        for x in range(0, 721, 10):
            rows = self.out["chart"][str(x)]
            self.assertEqual([r[0] for r in rows], [f"Cylinder {c}" for c in ORDER], x)
            for k, (_, text) in enumerate(rows):
                self.assertEqual(text, expected_row(x, k), (x, ORDER[k]))


if __name__ == "__main__":
    unittest.main()
