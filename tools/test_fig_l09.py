"""The L09 figure set (FIG-L09): what it is meant to hold, that its claims are on file, that none of it gives away a bank answer
or a practice answer, and (with a browser on this machine) that the drawn figures say and show what the rules in this file say,
in every state of every control, at a desktop width and at a 390 px phone width.

The physical facts each drawing must obey are written below as tests on the drawing's own coordinates (read from the page, not
from the figure code's model): the carburetor adds its fuel before the throttle and the port injector after it, near the intake
valve; the diesel has no throttle and fills with air only; the plug's gap and the diesel injector's tip are inside the combustion
chamber; the valves open downward and are FIG-L07's shape; the flame front is centred on the plug's gap and grows, with the last
unburned mixture farthest from the plug; the self-lit pocket of knock is in the unburned mixture ahead of the flame; preignition
starts at the exhaust valve's head before the spark; the piston's height follows the slider-crank and its arrow the crank angle;
the throttle plate tilts on its shaft through the angle the state names; the pumping-work rectangle is the pressure difference
times the swept volume. The charts are checked point by point against their formulas, recomputed here: Heywood's burn formula
(F6), the illustrative pressure model (F7, every point and the torque curve), and the ideal-cycle efficiency (F8), each through
the chart's own axis ticks. Without Edge, Chrome or Chromium the browser tests are skipped."""
import html
import json
import math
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
IDS = ["fuel-meets-air", "intake-strokes-tm", "flame-travels", "throttle-or-fuel", "power-control-tm", "pumping-work",
       "knock-preignition", "normal-combustion-tm", "detonation-tm", "preignition-tm", "spark-timing-tm", "burn-fraction",
       "spark-best", "compression-efficiency"]
DRAWN = ["fuel-meets-air", "flame-travels", "throttle-or-fuel", "pumping-work", "knock-preignition", "burn-fraction", "spark-best",
         "compression-efficiency"]
# figure: (PDF page, image on the page, the manual's figure number, the labels' names)
TM_PHOTOS = {
    "intake-strokes-tm": (43, 1, "Figure 2-17", ["Spark plug", "Injector"]),
    "power-control-tm": (43, 2, "Figure 2-18", ["Throttle", "Injector"]),
    "normal-combustion-tm": (163, 1, "Figure 4-76", ["Spark plug"]),
    "detonation-tm": (164, 1, "Figure 4-77", ["Spark plug", "Lights by itself"]),
    "preignition-tm": (165, 1, "Figure 4-78", ["Spark plug", "Flame from a hot spot"]),
    "spark-timing-tm": (64, 1, "Figure 2-51", ["Piston", "Connecting rod"]),
}
TM_SHA256 = "5ac3c4b054414f015a0733e450eff00b2a4f93dbc2b7b5ce256805b597794044"    # TM 9-8000 with Change 1, as catalogued
STATUSES = {"verified", "reasoning", "defers-to-manual"}
JS = COURSE / "visuals" / "l09-figures.js"
JS7 = COURSE / "visuals" / "l07-figures.js"
SUMMARY = "List of the parts drawn, with what each does"
PHONE_WIDTH = 390

# Words the plan says never to write on a figure, and the bank's and practice answers (plans/L09-figures.md, "Never show").
FORBIDDEN = [r"end gas", r"\bMBT\b", r"stoichiometric", r"equivalence ratio", r"flame speed", r"wiebe", r"explosi", r"rapping",
             r"hammering", r"direct port", r"direct injection", r"heat range", r"dieseling", r"your engine", r"octane", r"\bretard",
             r"\bping", r"noise", r"too lean", r"\bfloat\b", r"\bjets?\b", r"venturi", r"overlap", r"two plugs", r"central plug",
             r"radiator", r"coolant", r"cooling", r"clearance volume", r"machined", r"more power", r"to cure", r"\bfuel.saving",
             r"\bper ?cent saving", r"millisecond", r"\brpm\b", r"r/min"]
FORBIDDEN_NUMBERS = ["18", "750", "3000", "45", "39", "1.03", "0.38", "0.83", "17.5", "0.70", "4000", "44", "480", "48", "38", "5000"]
FORBIDDEN_PHRASES = [r"\b0\.6 ?L\b", r"\b12 ?J\b", r"\b1\.0 ?ms\b", r"\b4\.0 ?ms\b", r"\b45:1", r"\b0\.7 ?bar"]
# Words a figure must not carry, figure by figure (the plan's "Never show" for each)
NOT_IN = {
    "throttle-or-fuel": r"timing|knock|advance",
    "knock-preignition": r"advance|retard|timing|cause",
    "burn-fraction": r"throttle|knock|pressure|speed",
    "spark-best": r"knock|throttle|speed of",
    "compression-efficiency": r"knock|octane|clearance",
    "flame-travels": r"by itself|knock",
}
SHADES = r"\b(red|blue|green|gr[ae]y|black|white|dark|darker|shade|shaded|shading|colou?r|colou?red|orange|yellow|brown|pink|silver)\b"
ALLOWED_UNITS = {"1.05 bar", "0.40 bar", "0.95 bar", "0.5 L", "32.5 J", "5 J"}


def load(name):
    return json.loads((COURSE / name).read_text(encoding="utf-8"))


def fig_set():
    return next(s for s in load("visuals/figures.json")["sets"] if s["id"] == "FIG-L09")


def plain(text):
    return re.sub(r"\s+", " ", text.replace("*", "").replace(" ", " ")).strip().lower()


def drawn_strings(js):
    code = re.sub(r"/\*.*?\*/|//[^\n]*", "", js, flags=re.S)
    strings = re.findall(r'"([^"\n]{3,})"|`([^`]{3,})`', code)
    return [a or b for a, b in strings if re.search(r"[A-Za-z]{4,} [A-Za-z]{3,}", a or b) and "var(--" not in (a or b)]


def code_of(js, start, end_pattern):
    """The source of one definition, from its first line to the line matching end_pattern, without comments or spacing."""
    i = js.index(start)
    m = re.compile(end_pattern, re.M).search(js, i)
    text = js[i:m.end()]
    return re.sub(r"\s+", "", re.sub(r"//[^\n]*", "", text))


def has_number(text, n):
    return re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d]|\.\d)", text) is not None


def section(js, start, end):
    i = js.index(start)
    return js[i:js.index(end, i)]


class FigureSet(unittest.TestCase):
    def test_the_set_holds_the_planned_figures_in_order_of_the_lesson(self):
        s = fig_set()
        self.assertEqual(s["lesson"], "L09")
        self.assertEqual([f["id"] for f in s["figures"]], IDS)
        for f in s["files"]:
            self.assertTrue((COURSE / f).is_file(), f)
        self.assertIn("visuals/l09-figures.js", s["files"])

    def test_titles_and_anchors_are_in_the_lesson(self):
        lesson = plain((COURSE / "lessons" / "L09.md").read_text(encoding="utf-8"))
        for f in fig_set()["figures"]:
            self.assertIn(plain(f["after_heading"]), lesson, f["id"])
            self.assertIn(plain(f["after_text"]), lesson, f["id"])
            # the page names each drawn figure by its title, and each manual drawing by its folded box's title
            self.assertIn(plain(f.get("fold") or f["title"]), lesson, f["id"])

    def test_figures_check_out_in_the_course_validator(self):
        sets = quality.validate_figures(COURSE, load("curriculum.json"))
        self.assertIn("FIG-L09", sets)

    def test_the_manual_drawings_come_from_the_manual_pages_the_plan_names(self):
        by = {f["id"]: f for f in fig_set()["figures"]}
        for fid, (page, image, number, names) in TM_PHOTOS.items():
            p = by[fid]["photo"]
            self.assertIn("tm-9-8000", p["pdf"]["file"].lower().replace("_", "-"), fid)
            self.assertEqual((p["pdf"]["page"], p["pdf"]["image"]), (page, image), fid)
            self.assertEqual(p["sha256"], TM_SHA256, fid)
            self.assertEqual(p["kind"], "drawing", fid)
            self.assertTrue((COURSE / "visuals" / "photos" / f"fig-l09-{fid}.png").is_file(), fid)
            self.assertEqual([l["name"] for l in p["labels"]], names, fid)
            c = p["credit"]
            self.assertEqual(c["license"], "Public domain (US government work)", fid)
            self.assertIn(number, c["title"], fid)
            self.assertEqual(c["source"], f"TM 9-8000 with Change 1, PDF page {page}", fid)
            self.assertFalse(c["share_alike"], fid)
            self.assertTrue(by[fid].get("fold"), fid)                      # folded: the drawn figure is the main one
            self.assertTrue(p["alt"].strip(), fid)
        # the three burning drawings share one folded box, next to each other, after the drawn knock figure
        folds = [f.get("fold") for f in fig_set()["figures"]]
        i = IDS.index("normal-combustion-tm")
        self.assertEqual(len(set(folds[i:i + 3])), 1)
        self.assertEqual(IDS[i - 1], "knock-preignition")
        # TM's Fig. 2-52 is not used: it says "explosion" and puts the peak pressure at TDC (plan, F7b)
        self.assertFalse(any(f.get("photo", {}).get("pdf", {}).get("page") == 64 and f["photo"]["pdf"]["image"] != 1 for f in fig_set()["figures"]))

    def test_the_manual_drawings_are_in_photos_json_with_their_credit(self):
        photos = load("visuals/photos/photos.json")
        mine = [p for p in photos["images"] if p.get("figure_set") == "FIG-L09"]
        self.assertEqual(sorted(p["figure"] for p in mine), sorted(TM_PHOTOS))
        credits = (COURSE / "visuals" / "photos" / "CREDITS.md").read_text(encoding="utf-8")
        for fid in TM_PHOTOS:
            self.assertIn(f"## fig-l09-{fid}.png", credits)

    def test_claims_are_on_file_with_a_status(self):
        claims = load("claims/FIG-L09.json")
        self.assertEqual(claims["artifact_id"], "FIG-L09")
        self.assertFalse(claims["reviewed"])
        ids = [c["id"] for c in claims["claims"]]
        self.assertEqual(ids, [f"FIG-L09-C{i:02d}" for i in range(1, len(ids) + 1)])
        for c in claims["claims"]:
            self.assertIn(c["status"], STATUSES, c["id"])
            self.assertTrue(c["citations"], c["id"])
            self.assertTrue(c["note"].strip(), c["id"])
        self.assertTrue(any(c["status"] == "defers-to-manual" for c in claims["claims"]))
        text = json.dumps(claims["claims"])
        for fid in IDS:
            self.assertIn(fid, text, fid)

    def test_forbidden_words_are_not_in_the_figure_code_or_set(self):
        js = JS.read_text(encoding="utf-8")
        figs = json.dumps(fig_set()["figures"], ensure_ascii=False)
        for name, texts in (("l09-figures.js", drawn_strings(js)), ("figures.json", [figs])):
            for text in texts:
                for pattern in FORBIDDEN:
                    m = re.search(pattern, text, re.I)
                    self.assertIsNone(m, (name, pattern, m and text[max(0, m.start() - 40):m.end() + 40]))

    def test_no_answer_numbers_in_the_figure_code_or_captions(self):
        js = re.sub(r"/\*.*?\*/|//[^\n]*", "", JS.read_text(encoding="utf-8"), flags=re.S)
        blobs = drawn_strings(js) + [json.dumps({k: v for k, v in f.items() if k != "photo"}, ensure_ascii=False) for f in fig_set()["figures"]]
        blobs += [" ".join([f["photo"]["alt"]] + [l["name"] + " " + l["text"] for l in f["photo"]["labels"]]) for f in fig_set()["figures"] if f.get("photo")]
        for text in blobs:
            for n in FORBIDDEN_NUMBERS:
                self.assertFalse(has_number(text, n), (n, text[:160]))
            for p in FORBIDDEN_PHRASES:
                self.assertIsNone(re.search(p, text), (p, text[:160]))

    def test_each_figure_leaves_out_what_its_plan_says_never_to_show(self):
        js = JS.read_text(encoding="utf-8")
        parts = {
            "throttle-or-fuel": section(js, "F3 Less power", "F4 The work"),
            "knock-preignition": section(js, "F5 Normal burning", "F6 How much"),
            "burn-fraction": section(js, "F6 How much", "F7 Spark too early"),
            "spark-best": section(js, "F7 Spark too early", "F8 Squeeze more"),
        }
        caps = {f["id"]: f["caption"] for f in fig_set()["figures"]}
        for fid, code in parts.items():
            for text in drawn_strings(code) + [caps[fid]]:
                m = re.search(NOT_IN[fid], text, re.I)
                self.assertIsNone(m, (fid, text[:160]))
        # F4 has only the 0.40 and 0.95 bar states (not the 0.70 bar of partly guided 3)
        self.assertRegex(js, r'const F4S = \{ part: \{ label: "Part throttle \(0\.40 bar\)", p: 0\.40 \}, diesel: \{ label: "Unthrottled diesel \(0\.95 bar\)", p: 0\.95 \} \};')
        # F8 marks the ratios 8, 10 and 16 only
        self.assertIn("POINTS: [8, 10, 16]", js)

    def test_no_shade_or_colour_words_in_the_drawn_figures(self):
        js = JS.read_text(encoding="utf-8")
        for text in drawn_strings(js):
            self.assertIsNone(re.search(SHADES, text, re.I), text[:100])
        for f in fig_set()["figures"]:
            if f.get("photo"):
                continue
            self.assertIsNone(re.search(SHADES, json.dumps(f, ensure_ascii=False), re.I), f["id"])
        self.assertNotRegex(js, r'fill:\s*"(?:#|rgb|hsl)')

    def test_no_lesson_id_in_what_a_learner_sees(self):
        js = re.sub(r"/\*.*?\*/|//[^\n]*", "", JS.read_text(encoding="utf-8"), flags=re.S)
        self.assertFalse(re.findall(r"['\"`>][^'\"`<]*\bL\d\d\b[^'\"`<]*['\"`<]", js))
        for f in fig_set()["figures"]:
            self.assertIsNone(re.search(r"\bL\d\d\b", f["caption"]), f["id"])

    def test_the_only_measured_quantities_are_the_lessons_worked_example(self):
        js = re.sub(r"/\*.*?\*/|//[^\n]*", "", JS.read_text(encoding="utf-8"), flags=re.S)
        figs = json.dumps(fig_set()["figures"], ensure_ascii=False)
        for text in (js, figs):
            for m in re.finditer(r"\b(\d[\d,.]*)\s*(mm|inch|psi|bar\b|kPa|L\b|J\b|rpm|r/min|kN|Nm|mph|°[CF]|cm)", text):
                self.assertIn(m.group(0), ALLOWED_UNITS, m.group(0))
        self.assertNotRegex(figs + js, r"\b\d[\d.]*\s*(seconds?|ms|milliseconds?)\b|\brpm\b")    # no real-speed time units

    def test_the_valve_geometry_is_l07s_copied_without_change(self):
        a, b = JS7.read_text(encoding="utf-8"), JS.read_text(encoding="utf-8")
        for start, end in (("const G = {", r"^  \};"), ("const VG = {", r"\};"), ("const SEAT_DECK", r";"), ("const THROAT =", r";"),
                           ("function valveGeom(o)", r"^  \}"), ("function headGeom(insert)", r"^  \}"), ("const mirror =", r";")):
            self.assertEqual(code_of(a, start, end), code_of(b, start, end), start)

    def test_less_power_says_its_pistons_are_at_bdc_not_that_an_arrow_shows_their_movement(self):
        # "Less power" draws both pistons at BDC with no arrow (F3CRANK 180), so its parts list and tooltips use their own words
        js = JS.read_text(encoding="utf-8")
        f3 = section(js, "F3 Less power", "F4 The work")
        self.assertIn("const F3CRANK = 180", f3)
        vp3 = re.search(r'const VP3 = Object\.assign\(\{\}, VP, \{ piston: \["Piston", "([^"]+)"\] \}\);', js)
        self.assertIsNotNone(vp3)
        self.assertNotIn("arrow", vp3.group(1).lower())
        self.assertIn("BDC", vp3.group(1))
        self.assertNotRegex(f3, r'attachLabels\(\w+, R\("\w+"\), VP\)|keyBox\(host, VP,')
        self.assertEqual(len(re.findall(r'attachLabels\(\w+, R\("\w+"\), VP3\)', f3)), 2)

    def test_the_pumping_work_note_says_all_its_numbers_are_illustrative(self):
        f4 = section(JS.read_text(encoding="utf-8"), "F4 The work", "F5 Normal burning")
        self.assertIn("All the numbers are illustrative", f4)
        cap = next(f for f in fig_set()["figures"] if f["id"] == "pumping-work")["caption"]
        self.assertIn("All its numbers are illustrative", cap)

    def test_the_manuals_diesel_intake_drawing_says_when_a_real_diesel_injects(self):
        cap = next(f for f in fig_set()["figures"] if f["id"] == "intake-strokes-tm")["caption"]
        self.assertIn("injection comes near the end of the compression stroke", cap)

    def test_the_spark_slider_steps_past_the_banks_timing(self):
        # Q51 uses 18 degrees before TDC: the slider moves in 5 degree steps from 0 to 40 and never shows it
        js = JS.read_text(encoding="utf-8")
        self.assertIn('type="range" min="0" max="40" step="5" value="20"', js)


# ---------------------------------------------------------------------------------------------- browser

COMMON = r"""<script>
window.L9T = (() => {
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const R = (f, k) => f.querySelector(`[data-r="${k}"]`);
  const slide = (f, v) => { const s = R(f, "slider"); s.value = v; s.dispatchEvent(new Event("input", { bubbles: true })); };
  const click = (f, sel) => f.querySelector(sel).click();
  const range = (a, b, st) => { const o = []; for (let v = a; v <= b + 1e-9; v += st || 1) o.push(+v.toFixed(3)); return o; };
  const none = [["static", () => {}]];
  // every state of every drawn figure, as [label, action]
  const states = () => ({
    "fuel-meets-air": ["carb", "port", "diesel"].map(v => [v, f => click(f, `button[data-f1="${v}"]`)]),
    "flame-travels": none,
    "throttle-or-fuel": ["idle", "part", "full"].map(v => [v, f => click(f, `button[data-f3="${v}"]`)]),
    "pumping-work": ["part", "diesel"].map(v => [v, f => click(f, `button[data-f4="${v}"]`)]),
    "knock-preignition": none,
    "burn-fraction": range(0, 40, 5).map(v => [`spark ${v}`, f => slide(f, v)]),
    "spark-best": none,
    "compression-efficiency": none,
  });
  const hit = (a, b, m) => a.left < b.right - m && b.left < a.right - m && a.top < b.bottom - m && b.top < a.bottom - m;
  const segHits = (p, q, r) => {           // does the segment p-q pass through the rectangle r?
    const inR = s => s.x > r.left && s.x < r.right && s.y > r.top && s.y < r.bottom;
    if (inR(p) || inR(q)) return true;
    const cross = (a, b, c, d) => { const o = (u, v, w) => Math.sign((v.x - u.x) * (w.y - u.y) - (v.y - u.y) * (w.x - u.x)); return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0; };
    const c = [{ x: r.left, y: r.top }, { x: r.right, y: r.top }, { x: r.right, y: r.bottom }, { x: r.left, y: r.bottom }];
    return c.some((u, i) => cross(p, q, u, c[(i + 1) % 4]));
  };
  // What a reader at this width would see wrong: words under 11 px, words outside their drawing, words on words, a label's dot
  // or leader on another label's words, small tap targets, a figure wider than the page.
  const smallest = {};
  function measure(f) {
    const out = [], id = f.dataset.figure;
    f.querySelectorAll(".l9-panel svg").forEach(svg => {
      const ctm = svg.getScreenCTM(), sr = svg.getBoundingClientRect();
      if (!ctm || !sr.width || svg.closest(".fig-move")) return;      // a one-press move, hidden until pressed: tools/test_fig_l09_moves.py
      const scale = Math.hypot(ctm.a, ctm.b);
      const texts = [...svg.querySelectorAll("text")].filter(t => t.textContent.trim() && !t.closest(".fig-move")).map(t => ({ t, r: t.getBoundingClientRect(), g: t.closest(".l9-lab"), s: t.textContent.trim() }));
      texts.forEach(({ t, r, s }) => {
        const fs = parseFloat(t.getAttribute("font-size")) * scale;
        smallest[id] = Math.min(smallest[id] || 99, fs);
        if (!(fs >= 10.95)) out.push(`"${s}" is ${fs.toFixed(2)} px`);
        if (r.left < sr.left - 0.5 || r.right > sr.right + 0.5 || r.top < sr.top - 0.5 || r.bottom > sr.bottom + 0.5) out.push(`"${s}" spills out of its drawing`);
      });
      for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++)
        if (hit(texts[i].r, texts[j].r, 0.5)) out.push(`"${texts[i].s}" overlaps "${texts[j].s}"`);
      const P = (x, y) => ({ x: ctm.a * x + ctm.c * y + ctm.e, y: ctm.b * x + ctm.d * y + ctm.f });
      svg.querySelectorAll("g.l9-lab").forEach(g => {
        const dot = g.querySelector(".l9-dot").getBoundingClientRect(), ln = g.querySelector(".l9-leader");
        const a = P(+ln.getAttribute("x1"), +ln.getAttribute("y1")), b = P(+ln.getAttribute("x2"), +ln.getAttribute("y2"));
        const own = g.querySelector("text").textContent.trim();
        texts.forEach(({ r, g: owner, s }) => {
          if (owner === g) return;
          const sh = { left: r.left + 1, right: r.right - 1, top: r.top + 1, bottom: r.bottom - 1 };
          if (hit(dot, r, 0.5)) out.push(`the dot of "${own}" is on "${s}"`);
          if (segHits(a, b, sh)) out.push(`the leader of "${own}" crosses "${s}"`);
        });
      });
    });
    f.querySelectorAll("*").forEach(e => {
      if (e.closest("svg") || !e.checkVisibility()) return;
      if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return;
      const fs = parseFloat(getComputedStyle(e).fontSize);
      if (!(fs >= 10.95)) out.push(`"${e.textContent.trim().slice(0, 30)}" is ${fs} px`);
    });
    f.querySelectorAll("button, input, summary").forEach(e => {
      if (!e.checkVisibility()) return;
      const r = e.getBoundingClientRect();
      if (r.height < 24 || r.width < 24) out.push(`tap target "${(e.textContent || e.type).trim().slice(0, 30)}" is ${r.width.toFixed(0)} x ${r.height.toFixed(0)}`);
    });
    if (f.scrollWidth > f.clientWidth + 1) out.push(`wider than its column (${f.scrollWidth} > ${f.clientWidth})`);
    return out;
  }
  function measureAll() {
    const found = {}, counted = {};
    const st = states();
    for (const id of Object.keys(st)) {
      const f = fig(id);
      counted[id] = 0;
      for (const [label, act] of st[id]) {
        act(f); f.querySelectorAll("details.l9-keybox").forEach(d => d.open = true);
        counted[id]++;
        for (const p of measure(f)) { const k = `${id}: ${p}`; found[k] = found[k] || { n: 0, first: label }; found[k].n++; }
      }
    }
    // one line per problem, with how many states show it and the first one that does
    return { problems: Object.entries(found).map(([k, v]) => `${k} (${v.n} states, first: ${v.first})`), counted, smallest };
  }
  return { fig, R, slide, click, range, states, measure, measureAll };
})();
</script>"""

COLLECT = r"""<script>
addEventListener("load", () => setTimeout(() => {
  const { fig, R, slide, click, range, states, measureAll } = L9T;
  const out = { errors: PRACTICE_ERRORS, texts: {}, keys: {}, vg: [] };
  const P = s => s.trim().split(/\s+/).map(q => q.split(",").map(Number));
  const num = s => s.split(",").map(Number);
  const attrs = (e, names) => Object.fromEntries(names.map(n => [n, +e.getAttribute(n)]));
  const seen = {};
  // everything a reader can see or hear in a figure, by figure
  const snap = f => {
    const id = f.dataset.figure, c = f.cloneNode(true);
    c.querySelectorAll("style").forEach(e => e.remove());
    (seen[id] = seen[id] || new Set()).add(c.textContent.replace(/\s+/g, " "));
    f.querySelectorAll("[aria-label],[title],[aria-valuetext]").forEach(e => { for (const a of ["aria-label", "title", "aria-valuetext"]) if (e.getAttribute(a)) seen[id].add(e.getAttribute(a)); });
  };
  const keys = (f, label) => {
    const boxes = f.querySelectorAll(":scope > details.l9-keybox");
    const box = boxes[0];
    const marked = new Set([...f.querySelectorAll("svg g.l9-lab[data-part]")].map(g => g.dataset.part));
    const shapes = new Set([...f.querySelectorAll("svg [data-part]")].filter(g => !g.classList.contains("l9-lab") && g.querySelector("polygon, polyline, line, circle, rect, path, text, tspan") || g.tagName === "text").map(g => g.dataset.part));
    out.keys[label] = { count: boxes.length, summary: box && box.querySelector("summary").textContent, parts: box ? box.dataset.parts.split(" ").filter(Boolean) : [],
      names: box ? [...box.querySelectorAll(".fig-key button")].map(b => b.textContent) : [], shapes: [...shapes], marked: [...marked],
      tabStops: box ? [...box.querySelectorAll(".fig-key button")].filter(b => b.tabIndex === 0).length : 0 };
  };
  const valves = svg => [...svg.querySelectorAll("[data-axis]")].map(v => ({ part: v.dataset.part, axis: num(v.dataset.axis), scale: +v.dataset.scale, lift: +v.dataset.lift, stemTop: +v.dataset.stemTop,
    head: P(v.querySelector('[data-vg="head"]').getAttribute("points")), outline: P(v.querySelector('[data-vg="outline"]').getAttribute("points")) }));
  const vgCheck = svg => valves(svg).forEach(v => {
    const want = L07Model.valveGeom({ lift: v.lift, stemTop: v.stemTop });
    out.vg.push({ part: v.part, same: JSON.stringify(v.head) === JSON.stringify(want.head) && JSON.stringify(v.outline) === JSON.stringify(want.outline) });
  });
  const cylinderOf = svg => {
    const q = s => svg.querySelector(s);
    const th = q('[data-part="throttle"][data-angle]'), pj = q('[data-part="portInjector"][data-tip]'), dj = q('[data-part="dieselInjector"][data-tip]');
    const pl = q('[data-part="plug"][data-gap]'), fo = q("[data-outlet]"), sp = q('[data-part="spray"] polygon'), ds = q('[data-part="dieselSpray"][data-len]');
    const pi = q('[data-part="piston"][data-crown]');
    return {
      regions: [...svg.querySelectorAll("[data-region]")].map(p => ({ name: p.dataset.region, fill: p.dataset.fill, density: p.dataset.density, s: +p.dataset.s, poly: P(p.dataset.poly) })),
      throttle: th ? { angle: +th.dataset.angle, shaft: num(th.dataset.shaft), plate: P(th.dataset.plate) } : null,
      fuelOutlet: fo ? num(fo.dataset.outlet) : null,
      pjTip: pj ? P(pj.dataset.tip)[0] : null, spray: sp ? P(sp.getAttribute("points")) : null,
      djTip: dj ? P(dj.dataset.tip)[0] : null, dieselSpray: ds ? +ds.dataset.len : 0,
      plugGap: pl ? P(pl.dataset.gap)[0] : null,
      valves: valves(svg), crown: +pi.dataset.crown, crank: +pi.dataset.crank,
      arrow: (a => a ? a.dataset.dir : null)(svg.querySelector('[data-part="piston"] polygon[data-dir]')),
      noThrottle: !!q('[data-part="noThrottle"]'),
      parts: [...new Set([...svg.querySelectorAll("[data-part]")].map(e => e.dataset.part))],
      afr: (t => t ? t.textContent : null)(q('[data-r="afr"]')),
    };
  };
  // ---- F1
  out.f1 = {};
  { const f = fig("fuel-meets-air");
    for (const st of ["carb", "port", "diesel"]) {
      click(f, `button[data-f1="${st}"]`);
      const svg = R(f, "svg").querySelector("svg");
      out.f1[st] = Object.assign(cylinderOf(svg), { pressed: [...f.querySelectorAll('button[aria-pressed="true"]')].map(b => b.dataset.f1), cap: R(f, "cap").textContent, state: f.dataset.state });
      vgCheck(svg); keys(f, `fuel-meets-air ${st}`); snap(f);
    }
    click(f, 'button[data-f1="carb"]');
  }
  // ---- F2 and F5: the chamber panels
  const panels = f => [...f.querySelectorAll(".l9-panel")].map(p => {
    const svg = p.querySelector("svg"), q = s => svg.querySelector(s);
    const fr = q('[data-part="front"][data-centre]'), fc = fr && fr.querySelector("circle");
    const pi = q('[data-part="piston"][data-at]'), self = q('[data-part="selfLit"][data-centre]'), hot = q('[data-part="hotSpot"]');
    const mark = k => (e => e ? +e.dataset.at : null)(q(`[data-part="${k}"][data-at]`));
    const unb = q('g.l9-lab[data-part="unburned"]');
    const ex = valves(svg).find(v => v.part === "exhaustValve");
    vgCheck(svg);
    return { key: p.dataset.panel, title: p.querySelector("h4").textContent, words: p.querySelector(".l9-pcap").textContent,
      at: +pi.dataset.at, crown: +pi.dataset.crown, dir: pi.dataset.dir,
      front: fr ? { centre: num(fr.dataset.centre), r: +fr.dataset.r, from: fr.dataset.from || "", c: attrs(fc, ["cx", "cy", "r"]) } : null,
      gas: P(q("[data-gas]").dataset.gas), gap: num(q('[data-part="plug"][data-gap]').dataset.gap),
      spark: (s => s ? P(s.getAttribute("points")) : null)(q('[data-part="spark"] polygon')),
      self: self ? { centre: num(self.dataset.centre), r: +self.dataset.r } : null,
      hot: hot ? { at: num(hot.dataset.at), c: attrs(hot.querySelector("circle"), ["cx", "cy"]) } : null,
      marks: { now: mark("nowMark"), spark: mark("sparkMark"), tdc: mark("tdcMark"), start: mark("startMark") },
      unburnedDot: unb ? num(unb.dataset.dot) : null, exhaust: ex,
      parts: [...new Set([...svg.querySelectorAll("[data-part]")].map(e => e.dataset.part))] };
  });
  { const f = fig("flame-travels"); out.f2 = panels(f); keys(f, "flame-travels"); snap(f); }
  { const f = fig("knock-preignition"); out.f5 = panels(f); keys(f, "knock-preignition"); snap(f); }
  // ---- F3
  out.f3 = {};
  { const f = fig("throttle-or-fuel");
    for (const st of ["idle", "part", "full"]) {
      click(f, `button[data-f3="${st}"]`);
      const g = R(f, "gas").querySelector("svg"), d = R(f, "die").querySelector("svg");
      out.f3[st] = { gas: cylinderOf(g), die: cylinderOf(d), gasRead: [...R(f, "gasRead").children].map(e => e.textContent), dieRead: [...R(f, "dieRead").children].map(e => e.textContent),
        cap: R(f, "cap").textContent, pressed: [...f.querySelectorAll('button[aria-pressed="true"]')].map(b => b.dataset.f3),
        columns: [...f.querySelectorAll(".l9-panel")].map(p => [p.dataset.panel, Math.round(p.getBoundingClientRect().left)]) };
      vgCheck(g); vgCheck(d); keys(f, `throttle-or-fuel ${st}`); snap(f);
    }
  }
  // ---- F4
  out.f4 = {};
  { const f = fig("pumping-work");
    for (const st of ["part", "diesel"]) {
      click(f, `button[data-f4="${st}"]`);
      const svg = R(f, "svg").querySelector("svg"), q = s => svg.querySelector(s);
      const ticks = [...svg.querySelectorAll("text")].filter(t => /^(0|0\.5|1\.0)$/.test(t.textContent)).map(t => [t.textContent, +t.getAttribute("y")]);
      const arrowOf = k => (g => ({ from: num(g.dataset.from), to: num(g.dataset.to), dir: g.dataset.dir }))(q(`[data-part="${k}"] g[data-dir]`));
      out.f4[st] = { ex: { p: +q('[data-part="exhaustLine"] line').dataset.p, y: +q('[data-part="exhaustLine"] line').getAttribute("y1") },
        in: { p: +q('[data-part="intakeLine"] line').dataset.p, y: +q('[data-part="intakeLine"] line').getAttribute("y1") },
        box: num(q('[data-part="pumpArea"]').dataset.box), ticks, exArrow: arrowOf("exhaustLine"), inArrow: arrowOf("intakeLine"),
        read: [...R(f, "read").children].map(e => e.textContent), j: +R(f, "read").dataset.j, cap: R(f, "cap").textContent };
      keys(f, `pumping-work ${st}`); snap(f);
    }
  }
  // ---- F6
  out.f6 = { rows: [] };
  { const f = fig("burn-fraction"), s = R(f, "slider"), svg = f.querySelector(".l9-panel svg");
    out.f6.slider = { min: +s.min, max: +s.max, step: +s.step, value: +s.value };
    const lines = [...svg.querySelectorAll("line:not(.l9-leader)")].map(l => attrs(l, ["x1", "x2", "y1", "y2"]));
    out.f6.xticks = lines.filter(l => l.x1 === l.x2 && l.y2 - l.y1 === 5).map(l => l.x1).sort((a, b) => a - b);
    out.f6.grid = [...svg.querySelectorAll('line[stroke-dasharray="2 3"]')].map(l => +l.getAttribute("y1")).sort((a, b) => a - b);
    for (const N of range(0, 40, 5)) {
      slide(f, N);
      const q = k => svg.querySelector(k);
      out.f6.rows.push({ N, spark: R(f, "spark").textContent, before: R(f, "before").textContent, half: R(f, "half").textContent,
        valuetext: s.getAttribute("aria-valuetext"), curve: P(q('[data-curve="burn"]').getAttribute("points")),
        sparkX: +q('[data-part="sparkLine"] line').getAttribute("x1"), tdc: attrs(q('[data-part="atTdc"] circle'), ["cx", "cy"]),
        halfDot: attrs(q('[data-part="halfPt"] rect'), ["x", "y"]) });
      snap(f);
    }
    keys(f, "burn-fraction");
  }
  // ---- F7
  { const f = fig("spark-best"), p = R(f, "p").querySelector("svg"), t = R(f, "t").querySelector("svg");
    const lines = [...p.querySelectorAll("line:not(.l9-leader)")].map(l => attrs(l, ["x1", "x2", "y1", "y2"]));
    out.f7 = { xticks: lines.filter(l => l.x1 === l.x2 && l.y2 - l.y1 === 5).map(l => l.x1).sort((a, b) => a - b),
      axisY: Math.max(...lines.filter(l => l.y1 === l.y2).map(l => l.y1)),
      curves: Object.fromEntries([...p.querySelectorAll("[data-curve]")].map(c => [c.dataset.curve, P(c.getAttribute("points"))])),
      peaks: Object.fromEntries(["early", "best", "late"].map(k => [k, num(p.querySelector(`g[data-part="${k}"][data-peak]`).dataset.peak)])),
      sparks: Object.fromEntries(["early", "best", "late"].map(k => [k, +p.querySelector(`g[data-part="${k}"][data-spark]`).dataset.spark])),
      sparkDots: Object.fromEntries([...p.querySelectorAll('[data-part="sparks"] circle')].map(c => [c.dataset.for, attrs(c, ["cx", "cy"])])),
      peakMark: +p.querySelector('[data-part="peakMark"]').dataset.at,
      torque: P(t.querySelector('[data-curve="torque"]').getAttribute("points")),
      tmarks: [...t.querySelectorAll('[data-r="tmarks"] circle')].map(c => ({ for: c.dataset.for, n: +c.dataset.n, cx: +c.getAttribute("cx"), cy: +c.getAttribute("cy") })),
      bestLine: +t.querySelector('[data-part="bestMark"] line').getAttribute("x1"),
      axisBreak: (g => g ? num(g.dataset.gap) : null)(t.querySelector('[data-part="axisBreak"][data-gap]')),
      yAxis: [...t.querySelectorAll("line")].filter(l => !l.closest("[data-part]") && l.getAttribute("x1") === l.getAttribute("x2")).map(l => attrs(l, ["x1", "y1", "y2"])),
      columns: [...f.querySelectorAll(".l9-panel")].map(q => q.dataset.panel) };
    keys(f, "spark-best"); snap(f);
  }
  // ---- F8
  { const f = fig("compression-efficiency"), svg = f.querySelector(".l9-panel svg");
    const lines = [...svg.querySelectorAll("line:not(.l9-leader)")].map(l => attrs(l, ["x1", "x2", "y1", "y2"]));
    out.f8 = { xticks: lines.filter(l => l.x1 === l.x2 && l.y2 - l.y1 === 5).map(l => l.x1).sort((a, b) => a - b),
      yticks: lines.filter(l => l.y1 === l.y2 && l.x2 - l.x1 === 5).map(l => l.y1).sort((a, b) => b - a),
      curve: P(svg.querySelector('[data-curve="eff"]').getAttribute("points")),
      points: [...svg.querySelectorAll("circle[data-r]")].map(c => ({ r: +c.dataset.r, cx: +c.getAttribute("cx"), cy: +c.getAttribute("cy") })),
      values: [...svg.querySelectorAll("text[data-value]")].map(t => [+t.dataset.value, t.textContent]),
      bands: [...svg.querySelectorAll("rect[data-from]")].map(r => ({ part: r.closest("[data-part]").dataset.part, from: +r.dataset.from, to: +r.dataset.to, x: +r.getAttribute("x"), w: +r.getAttribute("width"), words: r.parentNode.querySelector("text").textContent })),
      note: (g => ({ at: +g.dataset.at, x: +g.querySelector("line").getAttribute("x1") }))(svg.querySelector('[data-part="realNote"][data-at]')) };
    keys(f, "compression-efficiency"); snap(f);
  }
  out.texts = Object.fromEntries(Object.entries(seen).map(([k, v]) => [k, [...v]]));
  out.measure = measureAll();
  const pre = document.createElement("pre"); pre.id = "l9result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""

# The phone run: the page in a 390 px frame (a browser window cannot be as narrow as a phone).
PHONE = r"""<script>
addEventListener("load", () => setTimeout(() => {
  const out = { errors: PRACTICE_ERRORS, width: document.documentElement.clientWidth, measure: L9T.measureAll() };
  parent.postMessage(JSON.stringify(out), "*");
}, 800));
</script>"""
FRAME = """<!doctype html><html><body style="margin:0"><iframe src="phone.html" width="%d" height="800" style="border:0"></iframe>
<script>addEventListener("message", e => { const p = document.createElement("pre"); p.id = "l9phone"; p.textContent = e.data; document.body.appendChild(p); });</script></body></html>""" % PHONE_WIDTH


def build_page(t, tail, width):
    page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L09") if p.stem == "L09")
    page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
    page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": width}), 1)
    # L07's figure code, loaded beside L09's so that the two valve geometries can be compared (it draws nothing on this page)
    l07 = "<script>\n" + JS7.read_text(encoding="utf-8") + "\n</script>"
    return page.replace("</body>", l07 + COMMON + tail + "\n</body>", 1)


def run_browser(path, profile, size="1280,900"):
    return subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                           "--allow-file-access-from-files", f"--user-data-dir={profile}", f"--window-size={size}",
                           "--virtual-time-budget=120000", "--dump-dom", path.as_uri()], capture_output=True, timeout=480, encoding="utf-8")


# ---- the formulas, recomputed
def burned(th, n):
    t = th + n
    return 0.0 if t <= 0 else 1 - math.exp(-5 * (t / 60) ** 3)


HALF = 60 * (math.log(2) / 5) ** (1 / 3)


def js_round1(v):
    """JavaScript's Math.round(10 v) / 10 (halves go up)."""
    return math.floor(10 * v + 0.5) / 10


def eff(r):
    return 1 - 1 / r ** 0.3


M7 = {"r": 10, "R": 3.5, "g": 1.3, "Q": 40, "h": 0.02, "step": 0.25}


def vol(th):
    t, vc = math.radians(th), 1 / (M7["r"] - 1)
    return vc + 0.5 * (M7["R"] + 1 - math.cos(t) - math.sqrt(M7["R"] ** 2 - math.sin(t) ** 2))


def motored(th):
    return (vol(-180) / vol(th)) ** M7["g"]


def cycle(n):
    """The illustrative model of spark-best: [(theta, p)] from BDC to BDC and the work per cycle; n None for no burning."""
    p, w, out = 1.0, 0.0, [(-180.0, 1.0)]
    g, st = M7["g"], M7["step"]
    for i in range(round(360 / st)):
        t0, t1 = -180 + i * st, -180 + (i + 1) * st
        v0, v1 = vol(t0), vol(t1)
        dq = 0 if n is None else M7["Q"] * (burned(t1, n) - burned(t0, n))
        loss = M7["h"] * (p * v0 - motored(t0) * v0) * st
        p1 = p * (v0 / v1) ** g + (g - 1) * (dq - loss) / ((v0 + v1) / 2)
        w += (p + p1) / 2 * (v1 - v0)
        p = p1
        out.append((t1, p))
    return out, w


def drop(th, a, rr):
    t = math.radians(th)
    return a * (1 - math.cos(t)) + a * rr - math.sqrt((a * rr) ** 2 - (a * math.sin(t)) ** 2)


def inside(pt, poly):
    x, y, n, c = pt[0], pt[1], len(poly), False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class DrawnFigures(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            desk, phone_page = build_page(t, COLLECT, 1280), build_page(t, PHONE, PHONE_WIDTH)     # both built before either is written
            f = Path(t) / "run.html"
            f.write_text(desk, encoding="utf-8")
            (Path(t) / "phone.html").write_text(phone_page, encoding="utf-8")
            frame = Path(t) / "frame.html"
            frame.write_text(FRAME, encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = run_browser(f, profile)
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                phone = run_browser(frame, profile)
        found = re.search(r'<pre id="l9result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))
        found = re.search(r'<pre id="l9phone">(.*?)</pre>', phone.stdout, re.S)
        if not found:
            raise AssertionError("the phone page did not report; stderr: " + phone.stderr[-500:])
        cls.phone = json.loads(html.unescape(found.group(1)))

    def test_no_errors_while_driving_the_figures(self):
        self.assertEqual(self.out["errors"], [])
        self.assertEqual(self.phone["errors"], [])

    # ---- F1 Where the fuel meets the air
    def test_where_the_fuel_joins_the_air_in_each_state(self):
        f1 = self.out["f1"]
        mixed = {st: [r["name"] for r in f1[st]["regions"] if r["fill"] == "mixture"] for st in f1 if st in ("carb", "port", "diesel")}
        order = [r["name"] for r in f1["carb"]["regions"]]
        self.assertEqual(order, ["A", "B", "C", "D", "E", "F"])                 # in the order the charge passes them
        s = {r["name"]: r["s"] for r in f1["carb"]["regions"]}
        self.assertEqual(sorted(s, key=s.get), order)                           # each region further along the path
        # carburetor: mixture from the fuel inlet on, so through the throttle; the inlet is above (before) the throttle
        self.assertEqual(mixed["carb"], ["B", "C", "D", "E", "F"])
        self.assertLess(f1["carb"]["fuelOutlet"][1], f1["carb"]["throttle"]["shaft"][1])
        # port injection: air through the throttle and the manifold, mixture from the injector's tip on
        self.assertEqual(mixed["port"], ["E", "F"])
        tip, shaft = f1["port"]["pjTip"], f1["port"]["throttle"]["shaft"]
        iv = next(v for v in f1["port"]["valves"] if v["part"] == "intakeValve")["axis"]
        self.assertGreater(tip[0], shaft[0])                                     # after the throttle along the path
        face = min(q[0] for q in next(r for r in f1["port"]["regions"] if r["name"] == "D")["poly"])
        self.assertTrue(face < tip[0] < iv[0])                                   # in the cylinder head's intake port, before the valve
        cen = [sum(p[i] for p in f1["port"]["spray"]) / 3 for i in (0, 1)]
        self.assertLess(math.dist(cen, iv), math.dist(tip, iv))                  # the spray points toward the valve
        e = next(r for r in f1["port"]["regions"] if r["name"] == "E")["poly"]
        self.assertAlmostEqual(tip[0], min(q[0] for q in e), delta=0.01)        # the mixture starts at the injector's tip
        # diesel: no throttle, air only everywhere, the cylinder too
        self.assertEqual(mixed["diesel"], [])
        self.assertIsNone(f1["diesel"]["throttle"])
        self.assertTrue(f1["diesel"]["noThrottle"])
        for st in ("carb", "port"):
            self.assertFalse(f1[st]["noThrottle"], st)
            self.assertEqual(f1[st]["throttle"]["angle"], 50, st)

    def test_plug_gap_and_diesel_injector_tip_are_inside_the_chamber(self):
        for st, key in (("carb", "plugGap"), ("port", "plugGap"), ("diesel", "djTip")):
            c = self.out["f1"][st]
            deck = next(v for v in c["valves"] if v["part"] == "exhaustValve")["axis"][1]       # the valve's axis is drawn at the fire deck
            cyl = next(r for r in c["regions"] if r["name"] == "F")["poly"]
            x0, x1 = min(p[0] for p in cyl), max(p[0] for p in cyl)
            pt = c[key]
            self.assertGreater(pt[1], deck, st)                                  # below the head's face
            self.assertTrue(x0 < pt[0] < x1, st)                                 # within the bore
            self.assertTrue(inside(pt, cyl), st)
            # the plug and the diesel injector are not both drawn
            self.assertEqual(("plug" in c["parts"], "dieselInjector" in c["parts"]), (st != "diesel", st == "diesel"), st)
            self.assertNotIn("dieselSpray", c["parts"], st)                      # the diesel's injector is closed on the intake stroke

    def test_intake_stroke_piston_going_down_intake_valve_open_downward_exhaust_closed(self):
        for st in ("carb", "port", "diesel"):
            c = self.out["f1"][st]
            self.assertEqual(c["arrow"], "down", st)
            self.assertEqual(c["crank"], 90, st)
            iv = next(v for v in c["valves"] if v["part"] == "intakeValve")
            xv = next(v for v in c["valves"] if v["part"] == "exhaustValve")
            self.assertGreater(iv["lift"], 0, st)
            self.assertEqual(xv["lift"], 0, st)
            # the open valve's head is below the closed one's, both drawn in the head's own units, y down
            self.assertGreater(max(p[1] for p in iv["head"]), max(p[1] for p in xv["head"]), st)
            self.assertEqual(iv["axis"][1], xv["axis"][1], st)

    def test_fuel_meets_air_caption_and_buttons_follow_the_state(self):
        f1 = self.out["f1"]
        for st, start in (("carb", "Carburetor:"), ("port", "Port fuel injection:"), ("diesel", "Diesel:")):
            self.assertEqual(f1[st]["pressed"], [st])
            self.assertTrue(f1[st]["cap"].startswith(start), st)
            self.assertEqual(f1[st]["state"], st)
        self.assertIn("near the end of the compression stroke", f1["diesel"]["cap"])
        # the throttle sentence belongs to the two gasoline states only: the diesel has no throttle
        for st in ("carb", "port"):
            self.assertIn("The throttle is drawn partly open.", f1[st]["cap"], st)
        self.assertNotIn("throttle is drawn", f1["diesel"]["cap"])
        self.assertNotIn("throttle is drawn", JS.read_text(encoding="utf-8").split("function fuelMeetsAir", 1)[1].split('<p class="l9-note">', 1)[1].split("</p>", 1)[0])

    # ---- F2 The spark lights a flame that travels
    def local(self, pnl, pt):
        """A screen point of a chamber panel in the chamber's own units, from the flame circle's centre and radius."""
        fr = pnl["front"]
        k = fr["c"]["r"] / fr["r"]
        x0, y0 = fr["c"]["cx"] - fr["centre"][0] * k, fr["c"]["cy"] - fr["centre"][1] * k
        return [(pt[0] - x0) / k, (pt[1] - y0) / k]

    def test_flame_grows_from_the_plug_and_the_last_mixture_is_farthest_from_it(self):
        f2 = self.out["f2"]
        self.assertEqual([p["key"] for p in f2], ["spark", "kernel", "half", "end"])
        self.assertIsNone(f2[0]["front"])
        self.assertIsNotNone(f2[0]["spark"])
        radii = []
        for p in f2[1:]:
            fr = p["front"]
            self.assertEqual(fr["centre"], p["gap"], p["key"])                  # centred on the plug's gap
            self.assertAlmostEqual(fr["c"]["r"] / fr["r"], f2[3]["front"]["c"]["r"] / f2[3]["front"]["r"], delta=0.002)
            gas = [self.local(p, q) for q in p["gas"]]
            far = max(gas, key=lambda q: math.dist(q, p["gap"]))
            D = math.dist(far, p["gap"])
            self.assertLess(far[0], p["gap"][0], p["key"])                      # the farthest mixture is across the chamber
            radii.append(fr["r"] / D)
            u = self.local(p, p["unburnedDot"])                                   # the "unburned mixture" label is on unburned mixture
            self.assertGreater(math.dist(u, fr["centre"]), fr["r"], p["key"])
            self.assertTrue(inside(u, gas), p["key"])
        self.assertLess(radii[0], 0.15)
        self.assertTrue(0.4 <= radii[1] <= 0.6, radii)                          # about halfway across
        self.assertTrue(0.9 <= radii[2] < 1, radii)                             # reaching the far wall; the last bit is still unburned
        for p in f2:
            self.assertIsNone(p["self"], p["key"])                              # nothing lights by itself here

    def test_piston_rises_before_tdc_and_goes_down_after_with_the_slider_crank_height(self):
        for fig in ("f2", "f5"):
            ps = self.out[fig]
            for p in ps:
                self.assertEqual(p["dir"], "up" if p["at"] < 0 else "down", (fig, p["key"]))
                self.assertEqual(p["marks"]["now"], p["at"], (fig, p["key"]))
                self.assertEqual((p["marks"]["tdc"], p["marks"]["spark"]), (0, -20), (fig, p["key"]))
            # the crown's height follows the slider-crank: the deck at y = 128, 0.7 to the unit, 6 clear at TDC, crank 60, rod 3.5 cranks
            for p in ps:
                self.assertAlmostEqual(p["crown"], 128 + (6 + drop(p["at"], 60, 3.5)) * 0.7, delta=0.006)
        f2 = self.out["f2"]
        self.assertEqual([p["at"] < 0 for p in f2], [True, True, False, False])       # burning starts before TDC and ends after
        self.assertLess(f2[0]["at"], f2[1]["at"])

    # ---- F5 Normal burning, knock and preignition
    def test_normal_knock_and_preignition_panels(self):
        f5, end = self.out["f5"], self.out["f2"][3]
        self.assertEqual([p["key"] for p in f5], ["normal", "knock", "pre"])
        normal, knock, pre = f5
        # panel 1 is F2's last panel
        self.assertEqual((normal["at"], normal["front"], normal["crown"]), (end["at"], end["front"], end["crown"]))
        self.assertIsNone(normal["self"])
        # knock: after a normal spark, a pocket in the unburned mixture ahead of the front, on the far side, lights by itself
        self.assertEqual(knock["marks"]["start"], -20)
        self.assertGreater(knock["at"], knock["marks"]["spark"])
        fr, sl = knock["front"], knock["self"]
        self.assertGreater(math.dist(sl["centre"], fr["centre"]), fr["r"] + sl["r"])
        self.assertLess(sl["centre"][0], knock["gap"][0])
        gas = [self.local(knock, q) for q in knock["gas"]]
        self.assertTrue(inside(sl["centre"], gas))
        far = max(gas, key=lambda q: math.dist(q, knock["gap"]))
        self.assertLess(math.dist(sl["centre"], far), math.dist(sl["centre"], knock["gap"]))   # nearer the far wall than the plug
        # it is the last of the mixture that lights itself (TM: the final stage; Heywood: the end of the unburned mixture): the
        # front is most of the way across, later than "The spark lights a flame"'s halfway panel, with most of the mixture burned
        D = math.dist(far, knock["gap"])
        self.assertTrue(0.65 <= fr["r"] / D <= 0.85, fr["r"] / D)
        self.assertGreater(knock["at"], next(p for p in self.out["f2"] if p["key"] == "half")["at"])
        self.assertGreater(burned(knock["at"], -knock["marks"]["spark"]), 0.75)
        u = self.local(knock, knock["unburnedDot"])                               # the "unburned mixture" label is on unburned mixture
        self.assertGreater(math.dist(u, fr["centre"]), fr["r"])
        self.assertTrue(inside(u, gas))
        self.assertGreater(math.dist(u, sl["centre"]), sl["r"])
        # preignition: burning starts at a hot spot, the exhaust valve's head, before the spark; the plug has not fired
        self.assertIsNone(pre["spark"])
        self.assertLess(pre["marks"]["start"], pre["at"])
        self.assertLess(pre["at"], pre["marks"]["spark"])
        self.assertEqual(pre["front"]["from"], "hot")
        self.assertEqual(pre["front"]["centre"], pre["hot"]["at"])
        ax = pre["exhaust"]["axis"]
        self.assertAlmostEqual(pre["hot"]["c"]["cx"], ax[0], delta=0.01)        # on the middle of the valve head's lower face
        self.assertAlmostEqual(pre["hot"]["c"]["cy"], ax[1] + 1.5, delta=0.01)
        self.assertEqual(pre["exhaust"]["lift"], 0)
        self.assertIsNone(pre["self"])
        for p in f5:
            self.assertIn("plug", p["parts"])

    # ---- F3 Less power: close the throttle, or cut the fuel
    def test_throttle_closes_and_the_mixture_thins_at_one_ratio_while_the_diesel_cuts_fuel(self):
        f3 = self.out["f3"]
        want = {"idle": (8, "10", 16, "almost closed", "well below atmospheric", "small"),
                "part": (40, "7", 30, "partly open", "below atmospheric", "medium"),
                "full": (90, "5", 46, "wide open", "near atmospheric", "large")}
        for st, (ang, dens, spray, thw, press, fuel) in want.items():
            g, d = f3[st]["gas"], f3[st]["die"]
            self.assertEqual(f3[st]["pressed"], [st])
            self.assertEqual(g["throttle"]["angle"], ang, st)
            # the plate: a flat plate, its ends either side of the shaft, tilted from across the tube by the throttle angle
            (ax, ay), (bx, by) = g["throttle"]["plate"]
            sx, sy = g["throttle"]["shaft"]
            self.assertAlmostEqual((ax + bx) / 2, sx, delta=0.01)
            self.assertAlmostEqual((ay + by) / 2, sy, delta=0.01)
            self.assertAlmostEqual(math.degrees(math.atan2(by - ay, bx - ax)), ang, delta=0.05)
            self.assertAlmostEqual(math.dist((ax, ay), (bx, by)), 35, delta=0.02)
            reg = {r["name"]: r for r in g["regions"]}
            self.assertEqual(reg["A"]["fill"], "air", st)
            self.assertEqual(reg["B"]["density"], "5", st)                     # above the throttle: the same mixture every time
            for n in "CDEF":
                self.assertEqual((reg[n]["fill"], reg[n]["density"]), ("mixture", dens), (st, n))
            self.assertEqual(g["afr"], "air-fuel ratioabout 15:1", st)
            self.assertEqual(f3[st]["gasRead"], [f"Throttle: {thw}", f"After the throttle: {press}"])
            # the diesel: no throttle, air only, the same in every state; only the spray changes
            self.assertIsNone(d["throttle"])
            self.assertTrue(d["noThrottle"])
            self.assertEqual({r["fill"] for r in d["regions"]}, {"air"}, st)
            self.assertEqual(d["dieselSpray"], spray, st)
            self.assertEqual(f3[st]["dieRead"], ["Air: about the same at every load", f"Fuel per cycle: {fuel}"])
            self.assertIsNone(d["afr"])
            # gasoline left, diesel right; both at the end of the intake stroke, piston at BDC
            cols = dict(f3[st]["columns"])
            self.assertLessEqual(cols["gasoline"], cols["diesel"])
            self.assertEqual([p for p, _ in f3[st]["columns"]], ["gasoline", "diesel"])
            for c in (g, d):
                self.assertEqual(c["crank"], 180)
                self.assertIsNone(c["arrow"], st)                                  # at BDC: no arrow is drawn
                self.assertGreater(next(v for v in c["valves"] if v["part"] == "intakeValve")["lift"], 0)
        self.assertEqual(f3["idle"]["die"]["regions"], f3["full"]["die"]["regions"])

    # ---- the set's rule for the dots: the closer the dots, the more mixture in the same space
    def test_mixture_after_a_throttle_that_is_not_wide_open_is_drawn_thinner_than_before_it(self):
        full = None
        cases = [(f"f1 {st}", self.out["f1"][st]) for st in ("carb", "port")]
        cases += [(f"f3 {st}", self.out["f3"][st]["gas"]) for st in ("idle", "part", "full")]
        for name, c in cases:
            reg = {r["name"]: r for r in c["regions"]}
            if "B" in reg and reg["B"]["fill"] == "mixture":
                full = reg["B"]["density"] if full is None else full
                self.assertEqual(reg["B"]["density"], full, name)                    # before the throttle: the carburetor's mixture
            after = [r for n, r in reg.items() if n in "CDEF" and r["fill"] == "mixture"]
            self.assertTrue(after, name)
            spacing = {r["density"] for r in after}
            self.assertEqual(len(spacing), 1, name)                                # one density all the way into the cylinder
            sp = int(spacing.pop())
            if c["throttle"]["angle"] >= 90:
                self.assertEqual(sp, int(full), name)                              # wide open: as dense as before it
            else:
                self.assertGreater(sp, int(full), name)                            # part open: dots further apart
        f3 = self.out["f3"]
        dens = [int(next(r for r in f3[st]["gas"]["regions"] if r["name"] == "F")["density"]) for st in ("full", "part", "idle")]
        self.assertEqual(dens, sorted(dens))                                       # the more the throttle closes, the thinner

    # ---- F4 The work of pulling against the throttle
    def test_pumping_work_is_the_pressure_difference_times_the_swept_volume(self):
        f4 = self.out["f4"]
        for st, p, j, text in (("part", 0.40, 32.5, "32.5"), ("diesel", 0.95, 5.0, "5")):
            s = f4[st]
            self.assertEqual((s["ex"]["p"], s["in"]["p"]), (1.05, p))
            self.assertAlmostEqual(s["j"], (1.05 - p) * 100000 * 0.0005, places=9)
            self.assertAlmostEqual(s["j"], j, places=9)
            self.assertEqual(s["read"], [f"(1.05 − {p:.2f}) bar × 0.5 L", f"Pumping work per cycle: {text} J"])
            # the pressure scale from the chart's own ticks
            t = dict(s["ticks"])
            y0, y1 = t["0"] - 4, t["1.0"] - 4
            y = lambda v: y0 + (y1 - y0) * v
            self.assertAlmostEqual(t["0.5"] - 4, y(0.5), delta=0.01)
            self.assertAlmostEqual(s["ex"]["y"], y(1.05), delta=0.01)
            self.assertAlmostEqual(s["in"]["y"], y(p), delta=0.01)
            self.assertGreater(s["in"]["y"], s["ex"]["y"])                     # the intake line below the exhaust line
            self.assertEqual(s["box"][1], s["ex"]["y"])
            self.assertEqual(s["box"][3], s["in"]["y"])
            # the exhaust stroke goes from the largest volume to the smallest, the intake stroke back
            self.assertGreater(s["exArrow"]["from"][0], s["exArrow"]["to"][0])
            self.assertLess(s["inArrow"]["from"][0], s["inArrow"]["to"][0])

    # ---- F6 How much has burned, crank degree by crank degree
    def test_burn_curve_is_heywoods_formula_at_every_slider_position(self):
        f6 = self.out["f6"]
        self.assertEqual(f6["slider"], {"min": 0, "max": 40, "step": 5, "value": 20})     # it opens at 20 degrees
        xt, grid = f6["xticks"], f6["grid"]
        self.assertEqual(len(xt), 8)
        x = lambda th: xt[0] + (th + 60) * (xt[-1] - xt[0]) / 140
        y100, y0 = grid[0], grid[-1]
        y = lambda v: y0 + (y100 - y0) * v
        self.assertAlmostEqual(grid[1], y(0.5), delta=0.01)
        for i, tx in enumerate(xt):
            self.assertAlmostEqual(tx, x(-60 + 20 * i), delta=0.01)
        rows = {r["N"]: r for r in f6["rows"]}
        self.assertEqual(sorted(rows), list(range(0, 41, 5)))
        prev = None
        for n, r in rows.items():
            self.assertEqual(len(r["curve"]), 141)
            ys = []
            for i, (px, py) in enumerate(r["curve"]):
                th = -60 + i
                self.assertAlmostEqual(px, x(th), delta=0.006)
                self.assertAlmostEqual(py, y(burned(th, n)), delta=0.006)
                ys.append(py)
            self.assertEqual(ys, sorted(ys, reverse=True))                       # never decreases
            self.assertAlmostEqual(r["sparkX"], x(-n), delta=0.006)
            self.assertAlmostEqual(r["tdc"]["cx"], x(0), delta=0.006)
            self.assertAlmostEqual(r["tdc"]["cy"], y(burned(0, n)), delta=0.006)
            self.assertAlmostEqual(r["halfDot"]["x"] + 3.5, x(HALF - n), delta=0.006)
            self.assertAlmostEqual(r["halfDot"]["y"] + 3.5, y(0.5), delta=0.006)
            if prev:                                                             # an earlier spark moves the same curve left
                for i in range(5, 141):
                    self.assertAlmostEqual(r["curve"][i - 5][1], prev["curve"][i][1], delta=0.011)
            prev = r

    def test_burn_readouts_match_the_solved_table_and_the_formula(self):
        rows = {r["N"]: r for r in self.out["f6"]["rows"]}
        solved = {0: ("0.0", "31.1° after TDC"), 10: ("2.3", "21.1° after TDC"), 20: ("16.9", "11.1° after TDC"),
                  30: ("46.5", "1.1° after TDC"), 40: ("77.3", "8.9° before TDC")}
        for n, (pct, half) in solved.items():
            self.assertEqual(rows[n]["before"], f"Burned before TDC: {pct} %")
            self.assertEqual(rows[n]["half"], f"Half burned: {half}")
        self.assertAlmostEqual(HALF, 31.05, places=2)
        for n, r in rows.items():
            self.assertEqual(r["spark"], f"Spark: {n}° before TDC")
            pct = f"{js_round1(100 * burned(0, n)):.1f}"
            v = js_round1(HALF - n)
            half = "at TDC" if v == 0 else f"{v:.1f}° after TDC" if v > 0 else f"{-v:.1f}° before TDC"
            self.assertEqual(r["before"], f"Burned before TDC: {pct} %")
            self.assertEqual(r["half"], f"Half burned: {half}")
            self.assertEqual(r["valuetext"], f"spark {n} degrees before TDC; {pct} percent burned before TDC; half burned {half.replace('°', ' degrees')}")

    # ---- F7 Spark too early, best, too late
    def test_pressure_curves_are_the_models_and_follow_the_no_burning_curve_until_their_spark(self):
        f7 = self.out["f7"]
        xt = f7["xticks"]
        self.assertEqual(len(xt), 9)
        th_of = lambda px: -60 + (px - xt[0]) * 160 / (xt[-1] - xt[0])
        y0 = f7["axisY"]
        mot, _ = cycle(None)
        mp = dict(mot)
        mpts = [(y0 - py, mp[round(th_of(px) * 4) / 4]) for px, py in f7["curves"]["motored"]]
        c = sum(a * b for a, b in mpts) / sum(b * b for a, b in mpts)            # the chart's pressure scale (it has none printed)
        runs = {k: cycle(-f7["sparks"][k]) for k in ("early", "best", "late")}
        for key, (curve, _) in list(runs.items()) + [("motored", (mot, 0))]:
            model = dict(curve)
            drawn = f7["curves"][key]
            self.assertEqual(len(drawn), 641, key)
            for px, py in drawn:
                th = round(th_of(px) * 4) / 4
                self.assertAlmostEqual(py, y0 - c * model[th], delta=0.02, msg=(key, th))
        for k, (curve, _) in runs.items():
            spark = f7["sparks"][k]
            for th, p in curve:
                if th <= spark:
                    self.assertAlmostEqual(p, mp[th], places=9, msg=(k, th))     # no burning before the spark
                elif th >= spark + 1 and th <= 180:
                    self.assertGreater(p, mp[th], (k, th))                       # above it after
            d = f7["sparkDots"][k]
            self.assertAlmostEqual(d["cx"], xt[0] + (spark + 60) * (xt[-1] - xt[0]) / 160, delta=0.01)
            self.assertAlmostEqual(d["cy"], y0 - c * mp[spark], delta=0.02)

    def test_best_timing_peaks_about_16_after_tdc_early_peaks_higher_and_sooner_late_lower_and_later(self):
        f7 = self.out["f7"]
        pk = {k: max(cycle(-f7["sparks"][k])[0], key=lambda q: q[1]) for k in ("early", "best", "late")}
        for k in pk:
            self.assertAlmostEqual(f7["peaks"][k][0], pk[k][0], places=6)
        self.assertTrue(14 <= pk["best"][0] <= 18, pk["best"])                   # Heywood p. 375: about 16; MIT lecture: 14 to 17
        self.assertEqual(f7["peakMark"], 16)
        self.assertLess(pk["early"][0], pk["best"][0])
        self.assertLess(pk["best"][0], pk["late"][0])
        self.assertLessEqual(pk["early"][0], 10)                                 # near TDC
        self.assertGreater(pk["early"][1], pk["best"][1])
        self.assertGreater(pk["best"][1], pk["late"][1])
        at_tdc = {k: dict(cycle(-f7["sparks"][k])[0])[0.0] for k in pk}
        self.assertGreater(at_tdc["early"], at_tdc["best"])                      # the early burn pushes up against the rising piston
        self.assertGreater(at_tdc["best"], at_tdc["late"])
        self.assertEqual(f7["columns"], ["pressure", "torque"])

    def test_torque_curve_has_a_flat_top_at_the_best_timing_and_falls_on_both_sides(self):
        f7 = self.out["f7"]
        w = {n: cycle(n)[1] for n in range(0, 51)}
        best = max(w, key=w.get)
        self.assertEqual(best, -f7["sparks"]["best"])                            # "best" is the model's most torque
        pts = f7["torque"]
        self.assertEqual(len(pts), 51)
        (xa, ya), (xb, yb) = pts[0], pts[best]
        b = (ya - yb) / (w[best] - w[0])
        for n, (px, py) in enumerate(pts):
            self.assertAlmostEqual(px, xa + n * (pts[-1][0] - xa) / 50, delta=0.01)
            self.assertAlmostEqual(py, ya - b * (w[n] - w[0]), delta=0.02)
        ys = [p[1] for p in pts]
        self.assertEqual(ys.index(min(ys)), best)
        self.assertEqual(ys[:best + 1], sorted(ys[:best + 1], reverse=True))     # rises to the best timing
        self.assertEqual(ys[best:], sorted(ys[best:]))                           # and falls after it
        self.assertLess(w[best] - min(w[best - 5], w[best + 5]), 0.1 * (w[best] - min(w[0], w[50])))   # flat near the top
        self.assertGreater(w[best] * 0.995, max(w[0], w[45]))
        self.assertAlmostEqual(f7["bestLine"], pts[best][0], delta=0.01)
        marks = {m["for"]: m for m in f7["tmarks"]}
        for k in ("early", "best", "late"):
            n = -f7["sparks"][k]
            self.assertEqual(marks[k]["n"], n)
            self.assertAlmostEqual(marks[k]["cx"], pts[n][0], delta=0.01)
            self.assertAlmostEqual(marks[k]["cy"], pts[n][1], delta=0.01)
        # the torque axis does not start at zero, so it is drawn cut, with a break mark below the lowest point of the curve
        gap = f7["axisBreak"]
        self.assertIsNotNone(gap)
        self.assertGreater(gap[0], max(ys))
        ya_ = sorted(f7["yAxis"], key=lambda l: -max(l["y1"], l["y2"]))
        self.assertEqual(len(ya_), 2)
        self.assertEqual({l["x1"] for l in ya_}, {ya_[0]["x1"]})
        self.assertAlmostEqual(min(ya_[0]["y1"], ya_[0]["y2"]), gap[1], delta=0.01)    # the lower piece stops at the break
        self.assertAlmostEqual(max(ya_[1]["y1"], ya_[1]["y2"]), gap[0], delta=0.01)    # the upper piece starts above it
        self.assertLess(marks["late"]["cx"], marks["best"]["cx"])               # later spark to the left
        self.assertLess(marks["best"]["cx"], marks["early"]["cx"])

    # ---- F8 Squeeze more, get more work
    def test_efficiency_curve_points_bands_and_note(self):
        f8 = self.out["f8"]
        xt, yt = f8["xticks"], f8["yticks"]
        self.assertEqual((len(xt), len(yt)), (6, 8))
        x = lambda r: xt[0] + (r - 4) * (xt[-1] - xt[0]) / 20
        y = lambda e: yt[0] + e * (yt[-1] - yt[0]) / 0.7
        for i, t in enumerate(yt):
            self.assertAlmostEqual(t, y(i / 10), delta=0.01)
        self.assertEqual(len(f8["curve"]), 201)
        for i, (px, py) in enumerate(f8["curve"]):
            r = 4 + i * 20 / 200
            self.assertAlmostEqual(px, x(r), delta=0.006)
            self.assertAlmostEqual(py, y(eff(r)), delta=0.006)
        self.assertEqual([p["r"] for p in f8["points"]], [8, 10, 16])
        for p in f8["points"]:
            self.assertAlmostEqual(p["cx"], x(p["r"]), delta=0.006)
            self.assertAlmostEqual(p["cy"], y(eff(p["r"])), delta=0.006)
        self.assertEqual(f8["values"], [[8, "0.464"], [10, "0.499"], [16, "0.565"]])
        for r, v in f8["values"]:
            self.assertEqual(f"{eff(r):.3f}", v)
        bands = {b["part"]: b for b in f8["bands"]}
        self.assertEqual((bands["gasBand"]["from"], bands["gasBand"]["to"], bands["dieselBand"]["from"], bands["dieselBand"]["to"]), (8, 12, 12, 24))
        for b in bands.values():
            self.assertAlmostEqual(b["x"], x(b["from"]), delta=0.006)
            self.assertAlmostEqual(b["w"], x(b["to"]) - x(b["from"]), delta=0.011)
        self.assertEqual(bands["gasBand"]["words"], "gasoline engines,about 8 to 12")
        self.assertEqual(bands["dieselBand"]["words"], "diesels, about12 to 24")
        self.assertEqual(f8["note"]["at"], 14)
        self.assertAlmostEqual(f8["note"]["x"], x(14), delta=0.006)
        # rises fast at first, then more slowly
        self.assertGreater(eff(8) - eff(4), eff(24) - eff(20))

    # ---- the shared valve geometry
    def test_every_valve_drawn_is_l07s_shape(self):
        vg = self.out["vg"]
        self.assertGreater(len(vg), 15)
        self.assertTrue(all(v["same"] for v in vg), [v for v in vg if not v["same"]][:3])

    # ---- every figure
    def test_every_drawn_figure_has_one_keyboard_list_of_only_the_parts_it_draws(self):
        names = {}
        for line in re.findall(r"^\s+(\w+): \[\"([^\"]+)\"", JS.read_text(encoding="utf-8"), re.M):
            names.setdefault(line[0], line[1])
        for state, k in self.out["keys"].items():
            self.assertEqual(k["count"], 1, state)
            self.assertEqual(k["summary"], SUMMARY, state)
            self.assertTrue(k["parts"], state)
            # a part is drawn if it has a shape, or a label whose dot marks it on the drawing (the chamber, a point on a chart)
            self.assertTrue(set(k["parts"]) <= set(k["shapes"]) | set(k["marked"]), (state, set(k["parts"]) - set(k["shapes"]) - set(k["marked"])))
            self.assertEqual(k["names"], [names[p] for p in k["parts"]], state)
            self.assertEqual(k["tabStops"], 1, state)
        for fid in DRAWN:
            self.assertTrue(any(s.startswith(fid) for s in self.out["keys"]), fid)

    def test_forbidden_words_and_numbers_and_shades_do_not_appear_in_what_is_rendered(self):
        texts = self.out["texts"]
        self.assertEqual(sorted(texts), sorted(DRAWN))
        for fid, items in texts.items():
            for text in items:
                for pattern in FORBIDDEN:
                    m = re.search(pattern, text, re.I)
                    self.assertIsNone(m, (fid, pattern, m and text[max(0, m.start() - 60):m.end() + 60]))
                for n in FORBIDDEN_NUMBERS:
                    self.assertFalse(has_number(text, n), (fid, n, text[:200]))
                for p in FORBIDDEN_PHRASES:
                    self.assertIsNone(re.search(p, text), (fid, p))
                m = re.search(SHADES, text, re.I)
                self.assertIsNone(m, (fid, m and text[max(0, m.start() - 60):m.end() + 60]))
                if fid in NOT_IN:
                    m = re.search(NOT_IN[fid], text, re.I)
                    self.assertIsNone(m, (fid, m and text[max(0, m.start() - 60):m.end() + 60]))
                for m in re.finditer(r"\b(\d[\d,.]*)\s*(mm|psi|bar\b|kPa|L\b|J\b|cm)", text):
                    self.assertIn(m.group(0), ALLOWED_UNITS, (fid, m.group(0)))

    def test_measured_text_sizes_overlaps_and_tap_targets_at_desktop_and_phone_widths(self):
        self.assertLessEqual(self.phone["width"], PHONE_WIDTH)
        for name, m in (("1280", self.out["measure"]), (str(PHONE_WIDTH), self.phone["measure"])):
            self.assertEqual(m["counted"], {"fuel-meets-air": 3, "flame-travels": 1, "throttle-or-fuel": 3, "pumping-work": 2,
                                            "knock-preignition": 1, "burn-fraction": 9, "spark-best": 1, "compression-efficiency": 1}, name)
            self.assertEqual(m["problems"], [], name)


if __name__ == "__main__":
    unittest.main()
