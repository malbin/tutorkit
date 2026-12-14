"""The L08 figure set (FIG-L08): what it is meant to hold, that its claims are on file, that none of it gives away a bank answer
or a practice answer, and (with a browser on this machine) that the drawn figures say and show what the rules in this file say,
across the whole range of each control, at a desktop width and at a 375 px phone width.

The physical facts each drawing must obey are written below as tests on the drawing's own coordinates (read from the page, not
from the figure code's model): the cam's outline, turned to the slider's angle, touches the lifter's face and never cuts into it;
the valve moves down, into the cylinder, by the lift the lobe gives; the spring is shorter by that much; both ends of the rocker
arm turn through one angle, so the valve end moves 1.5 times as far; the lobes' tops sit where the open periods put them; the
valve lift is the lifter's rise less the gap and never negative; the check valve's ball sits on the edge of its hole while the
lifter is lifted; each cylinder's bars are the one before shifted 120 crankshaft degrees. Every number a figure shows is worked
out again here. Without Edge, Chrome or Chromium the browser tests are skipped."""
import html
import json
import math
import re
import subprocess
import tempfile
import unittest
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import build_site
import quality
import study
import test_practice

DOMAIN = "engine-mechanics"
COURSE = Path(study.__file__).resolve().parent.parent / "courses" / DOMAIN
IDS = ["cam-lift", "rocker-lever", "spring-speed", "timing-circle", "two-lobes", "camshafts-photo", "lash-lift",
       "hydraulic-lifter", "hydraulic-lifter-tm", "valves-closed", "timing-circle-tm"]
DRAWN = ["cam-lift", "rocker-lever", "spring-speed", "timing-circle", "two-lobes", "lash-lift", "hydraulic-lifter", "valves-closed"]
TM_PHOTOS = {"timing-circle-tm": 67, "hydraulic-lifter-tm": 108}
STATUSES = {"verified", "reasoning", "defers-to-manual"}
JS = COURSE / "visuals" / "l08-figures.js"
JS7 = COURSE / "visuals" / "l07-figures.js"
SUMMARY = "List of the parts drawn, with what each does"

# Never written on a figure (plans/L08-figures.md, "Never write on a figure"; none of these is printed inside the two manual
# drawings' labels we add).
FORBIDDEN = [r"base circle", r"\bnose\b", r"\bflank", r"\bramp\b", r"\bheel\b", r"centreline|centerline", r"lobe separation",
             r"rocker ratio", r"valve float", r"valve bounce", r"pump-up", r"leak-down", r"\bbucket", r"lash adjuster", r"plunger spring",
             r"push ?rod cup", r"\b(IVO|IVC|EVO|EVC)\b", r"your engine",
             # bank and practice answers that are words, not numbers (Q46 to Q50, the practices and Explore questions)
             r"four-cylinder|four cylinder|1-3-4-2", r"gasoline|petrol|spark", r"two-stroke", r"\bheat\b", r"expan", r"\bwarm",
             r"\bburn", r"\bleak", r"\btight", r"\bloose", r"friction", r"stiff", r"stronger spring", r"\bnoise", r"drain",
             r"one turn on", r"three times", r"2\.25", r"between (the )?cylinders", r"\blate\b", r"square root"]
# Numbers that answer a bank item or a practice (Q44 to Q48, session 1's partly guided practice and on-your-own, session 2's).
# The slider readouts are left out of this check: they name the slider's own position (see test_readouts_are_slider_positions).
FORBIDDEN_NUMBERS = ["244", "122", "218", "109", "208", "104", "83", "279", "303", "73", "36.5", "82", "91", "53", "142", "1.6",
                     "7.6", "0.25", "7.36", "0.4", "16", "52", "611", "405", "102", "5 mm", "1.8", "2.25",
                     # since review round 1: Q47 (camshaft set late), Q46 (speed a margin allows), Q48 margins, Heywood's practice
                     "79", "70", "471.5", "253.5", "479.5", "261.5", "340", "619", "413", "1.34",
                     "467.5", "247.5", "345", "590", "370", "220"]
# The drawings are inverted in the dark theme, so nothing drawn may be described by a shade or a colour.
SHADES = r"\b(red|blue|green|gr[ae]y|black|white|dark|darker|shade|shaded|shading|colou?r|colou?red|orange|yellow|brown|pink|silver)\b"


def load(name):
    return json.loads((COURSE / name).read_text(encoding="utf-8"))


def fig_set():
    return next(s for s in load("visuals/figures.json")["sets"] if s["id"] == "FIG-L08")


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


class FigureSet(unittest.TestCase):
    def test_the_set_holds_the_planned_figures_in_order_of_the_lesson(self):
        s = fig_set()
        self.assertEqual(s["lesson"], "L08")
        self.assertEqual([f["id"] for f in s["figures"]], IDS)
        for f in s["files"]:
            self.assertTrue((COURSE / f).is_file(), f)
        self.assertIn("visuals/l08-figures.js", s["files"])

    def test_titles_and_anchors_are_in_the_lesson(self):
        lesson = plain((COURSE / "lessons" / "L08.md").read_text(encoding="utf-8"))
        for f in fig_set()["figures"]:
            self.assertIn(plain(f["after_heading"]), lesson, f["id"])
            if f.get("after_text"):
                self.assertIn(plain(f["after_text"]), lesson, f["id"])
            self.assertIn(plain(f["title"]), lesson, f["id"])

    def test_the_manual_ring_drawing_is_in_session_two(self):
        # TM's ring drawing prints TM's durations and overlap, session 1's practice answers: it is placed where session 2 starts
        lesson = (COURSE / "lessons" / "L08.md").read_text(encoding="utf-8")
        heads = [plain(h) for h in re.findall(r"^## (.+)$", lesson, re.M)]
        by = {f["id"]: f for f in fig_set()["figures"]}
        start = heads.index(plain("Core mechanism, continued: where each lobe points"))
        self.assertGreaterEqual(heads.index(plain(by["timing-circle-tm"]["after_heading"])), start)
        for fid in ("cam-lift", "rocker-lever", "spring-speed", "timing-circle"):
            self.assertLess(heads.index(plain(by[fid]["after_heading"])), start, fid)

    def test_figures_check_out_in_the_course_validator(self):
        sets = quality.validate_figures(COURSE, load("curriculum.json"))
        self.assertIn("FIG-L08", sets)

    def test_the_manual_drawings_come_from_the_manual_pages_the_plan_names(self):
        by = {f["id"]: f for f in fig_set()["figures"]}
        for fid, page in TM_PHOTOS.items():
            p = by[fid]["photo"]
            self.assertIn("tm-9-8000", p["pdf"]["file"].lower().replace("_", "-"), fid)
            self.assertEqual(p["pdf"]["page"], page, fid)
            self.assertTrue((COURSE / "visuals" / "photos" / f"fig-l08-{fid}.png").is_file(), fid)
            self.assertTrue(p.get("labels"), fid)
            self.assertIn("Public domain", p["credit"]["license"], fid)
            self.assertTrue(by[fid].get("fold"), fid)                      # folded: the drawn figure is the main one
        self.assertIn("Figure 2-55", by["timing-circle-tm"]["photo"]["credit"]["title"])
        self.assertIn("Figure 3-56", by["hydraulic-lifter-tm"]["photo"]["credit"]["title"])
        self.assertEqual([l["name"] for l in by["timing-circle-tm"]["photo"]["labels"]], ["TDC", "BDC"])
        self.assertEqual([l["name"] for l in by["hydraulic-lifter-tm"]["photo"]["labels"]], ["Lifter body", "Plunger", "Check valve"])

    def test_the_photograph_is_the_one_checked_on_commons(self):
        f = next(f for f in fig_set()["figures"] if f["id"] == "camshafts-photo")
        c, p = f["photo"]["credit"], f["photo"]
        self.assertEqual(c["author"], "Игоревич")
        self.assertEqual(c["license"], "CC BY-SA 3.0")
        self.assertTrue(c["share_alike"])
        self.assertEqual(c["source_url"], "https://commons.wikimedia.org/wiki/File:Cylinder_head_of_1KD-FTV.JPG")
        self.assertEqual(p["sha256"], "6512d556967cebee7074de867818d793198e23a7ab7967179426bd54feea85c4")
        self.assertTrue((COURSE / "visuals" / "photos" / "fig-l08-camshafts-photo.jpg").is_file())
        # the Commons description names the engine but not its fuel: the caption does not say diesel
        self.assertNotIn("diesel", f["caption"].lower())
        self.assertIn("Not this course's engine", f["caption"])
        self.assertEqual(sorted({l["name"] for l in p["labels"]}), ["Cam lobe", "Camshaft"])   # only what the photo settles

    def test_claims_are_on_file_with_a_status(self):
        claims = load("claims/FIG-L08.json")
        self.assertEqual(claims["artifact_id"], "FIG-L08")
        self.assertFalse(claims["reviewed"])
        ids = [c["id"] for c in claims["claims"]]
        self.assertEqual(ids, [f"FIG-L08-C{i:02d}" for i in range(1, len(ids) + 1)])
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
        for name, texts in (("l08-figures.js", drawn_strings(js)), ("figures.json", [figs])):
            for text in texts:
                for pattern in FORBIDDEN:
                    m = re.search(pattern, text, re.I)
                    self.assertIsNone(m, (name, pattern, m and text[max(0, m.start() - 40):m.end() + 40]))

    def test_no_answer_numbers_in_the_figure_code_or_captions(self):
        js = re.sub(r"/\*.*?\*/|//[^\n]*", "", JS.read_text(encoding="utf-8"), flags=re.S)
        for text in drawn_strings(js):
            for n in FORBIDDEN_NUMBERS:
                self.assertFalse(has_number(text, n), (n, text[:120]))
        for f in fig_set()["figures"]:
            blob = json.dumps({k: v for k, v in f.items() if k != "photo"}, ensure_ascii=False)
            for n in FORBIDDEN_NUMBERS:
                if f["id"] == "timing-circle-tm" and n == "73":                # TM's own drawing prints its overlap; session 2 only
                    continue
                self.assertFalse(has_number(blob, n), (f["id"], n))
        tm = next(f for f in fig_set()["figures"] if f["id"] == "timing-circle-tm")["caption"]
        self.assertFalse(has_number(tm, "279") or has_number(tm, "303"))       # the durations are left for the drawing itself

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
        self.assertFalse(re.findall(r"['\"`>][^'\"`<]*\bL0\d\b[^'\"`<]*['\"`<]", js))
        for f in fig_set()["figures"]:
            self.assertIsNone(re.search(r"\bL0\d\b", f["caption"]), f["id"])

    def test_the_only_lengths_are_the_lessons_made_up_rocker_example(self):
        js = JS.read_text(encoding="utf-8")
        figs = json.dumps(fig_set()["figures"], ensure_ascii=False)
        for text in (js, figs):                                                  # (0 mm: the readouts before the slider moves)
            for m in re.finditer(r"\b(\d[\d,.]*)\s*(mm|inch|thou|psi|bar\b|kPa|rpm|r/min|kN|Nm|mph|°[CF])", text):
                self.assertIn(m.group(0), {"30 mm", "45 mm", "8 mm", "0 mm", "0.0 mm"}, m.group(0))
        self.assertNotRegex(figs + js, r"\b(seconds?|ms|milliseconds?|rpm)\b")    # no real-speed time units

    def test_the_valve_geometry_is_l07s_copied_without_change(self):
        a, b = JS7.read_text(encoding="utf-8"), JS.read_text(encoding="utf-8")
        for start, end in (("const G = {", r"^  \};"), ("const VG = {", r"\};"), ("const SEAT_DECK", r";"), ("const THROAT =", r";"),
                           ("function valveGeom(o)", r"^  \}"), ("function headGeom(insert)", r"^  \}"), ("const mirror =", r";")):
            self.assertEqual(code_of(a, start, end), code_of(b, start, end), start)


# ---------------------------------------------------------------------------------------------- browser

COMMON = r"""<script>
window.L8T = (() => {
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const R = (f, k) => f.querySelector(`[data-r="${k}"]`);
  const slide = (f, v) => { const s = R(f, "slider"); s.value = v; s.dispatchEvent(new Event("input", { bubbles: true })); };
  const click = (f, sel) => f.querySelector(sel).click();
  const range = (a, b, st) => { const o = []; for (let v = a; v <= b + 1e-9; v += st || 1) o.push(+v.toFixed(3)); return o; };
  // every state of every drawn figure, as [label, action]
  const states = step => ({
    "cam-lift": range(0, 360, step.cam).map(v => [`cam ${v}`, f => slide(f, v)]),
    "rocker-lever": range(0, 8, 0.5).map(v => [`rise ${v}`, f => slide(f, v)]),
    "spring-speed": ["slow", "fast"].map(v => [v, f => click(f, `[data-speed="${v}"]`)]),
    "timing-circle": ["doe", "early"].map(v => [v, f => click(f, `[data-t="${v}"]`)]),
    "two-lobes": ["textbook", "doe", "early"].flatMap(w => range(0, 359, step.lobes).map(v => [`${w} ${v}`, f => { click(f, `[data-lobes="${w}"]`); slide(f, v); }])),
    "lash-lift": ["none", "gap"].map(v => [v, f => click(f, `[data-gap="${v}"]`)]),
    "hydraulic-lifter": ["fill", "lift"].map(v => [v, f => click(f, `[data-hl="${v}"]`)]),
    "valves-closed": ["0", "20"].map(v => [v, f => click(f, `[data-nw="${v}"]`)]),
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
    f.querySelectorAll(".l8-panel svg").forEach(svg => {
      const ctm = svg.getScreenCTM(), sr = svg.getBoundingClientRect();
      if (!ctm || !sr.width) return;
      const scale = Math.hypot(ctm.a, ctm.b);
      const texts = [...svg.querySelectorAll("text")].filter(t => t.textContent.trim()).map(t => ({ t, r: t.getBoundingClientRect(), g: t.closest(".l8-lab"), s: t.textContent.trim() }));
      texts.forEach(({ t, r, s }) => {
        const fs = parseFloat(t.getAttribute("font-size")) * scale;
        smallest[id] = Math.min(smallest[id] || 99, fs);
        if (!(fs >= 10.95)) out.push(`"${s}" is ${fs.toFixed(2)} px`);
        if (r.left < sr.left - 0.5 || r.right > sr.right + 0.5 || r.top < sr.top - 0.5 || r.bottom > sr.bottom + 0.5) out.push(`"${s}" spills out of its drawing`);
      });
      for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++)
        if (hit(texts[i].r, texts[j].r, 0.5)) out.push(`"${texts[i].s}" overlaps "${texts[j].s}"`);
      const P = (x, y) => ({ x: ctm.a * x + ctm.c * y + ctm.e, y: ctm.b * x + ctm.d * y + ctm.f });
      svg.querySelectorAll("g.l8-lab").forEach(g => {
        const dot = g.querySelector(".l8-dot").getBoundingClientRect(), ln = g.querySelector(".l8-leader");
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
  function measureAll(step) {
    const found = {}, counted = {};
    const st = states(step);
    for (const id of Object.keys(st)) {
      const f = fig(id);
      f.querySelectorAll("details.l8-keybox").forEach(d => d.open = true);
      counted[id] = 0;
      for (const [label, act] of st[id]) {
        act(f); f.querySelectorAll("details.l8-keybox").forEach(d => d.open = true);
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
addEventListener("load", () => setTimeout(async () => {
  const { fig, R, slide, click, range, states, measureAll } = L8T;
  const out = { errors: PRACTICE_ERRORS, texts: [], readouts: [] };
  const seen = new Set();
  // everything a reader can see or hear in a figure, but the slider readouts (they name the slider's position)
  const snap = f => {
    const c = f.cloneNode(true);
    c.querySelectorAll('[data-r="cam"], [data-r="crank"], [data-r="rise"], [data-r="vlift"], style').forEach(e => e.remove());
    seen.add(c.textContent.replace(/\s+/g, " "));
    f.querySelectorAll("[aria-label],[title]").forEach(e => { for (const a of ["aria-label", "title"]) if (e.getAttribute(a)) seen.add(e.getAttribute(a)); });
    f.closest(".fig-block") && f.closest(".fig-block").querySelectorAll(".fig-tip").forEach(e => seen.add(e.textContent));
  };
  const nums = s => s.split(",").map(Number);
  const pts = e => e.getAttribute("points").trim().split(/\s+/).map(p => p.split(",").map(Number));
  const key = f => { const box = f.querySelector(":scope > .l8-keybox");
    return { count: f.querySelectorAll(":scope > .l8-keybox").length, parts: box.dataset.parts.split(" "), names: [...box.querySelectorAll(".fig-key button")].map(b => b.textContent.trim()),
      shapes: [...new Set([...f.querySelectorAll("svg [data-part]")].filter(n => !n.classList.contains("l8-lab")).map(n => n.dataset.part))],
      marked: [...new Set([...f.querySelectorAll("svg g.l8-lab[data-part]")].filter(n => n.querySelector(".l8-dot")).map(n => n.dataset.part))],
      tabStops: [...box.querySelectorAll(".fig-key button")].filter(b => b.tabIndex === 0).length, summary: box.querySelector("summary").textContent.trim() }; };
  // one record per rewrite of the caption (the observer reports them in batches)
  const watch = el => { const o = { n: 0 }; new MutationObserver(recs => { o.n += recs.filter(r => r.target === el).length; }).observe(el, { childList: true, characterData: true, subtree: true }); return o; };
  const settle = () => new Promise(r => setTimeout(r, 30));
  out.keys = {};

  // ---- F1: every camshaft degree
  { const f = fig("cam-lift"), cap = R(f, "cap"), w = watch(cap);
    out.f1 = { rows: [] };
    for (const v of range(0, 360)) {
      slide(f, v);
      const camG = f.querySelector('[data-angle]'), cam = f.querySelector('[data-part="camLobe"]:not(.l8-lab)');
      const lif = f.querySelector('[data-part="lifter"]:not(.l8-lab)'), valve = f.querySelector('[data-part="valve"]:not(.l8-lab)');
      const spring = f.querySelector('[data-part="valveSpring"]:not(.l8-lab)'), cur = R(f, "cursor");
      out.f1.rows.push({ v, cam: R(f, "cam").textContent, crank: R(f, "crank").textContent, vt: R(f, "slider").getAttribute("aria-valuetext"),
        lift: +f.dataset.lift, state: f.dataset.state, cap: cap.textContent, angle: +camG.dataset.angle, top: +lif.dataset.top, inner: +lif.dataset.inner,
        vlift: +valve.dataset.lift, head: pts(valve.querySelector('[data-vg="head"]')), spring: +spring.dataset.length, cx: +cur.dataset.x, cy: +cur.dataset.y,
        centre: nums(cam.dataset.centre) });
      if (v % 30 === 0) { snap(f); out.keys["cam-lift " + v] = key(f); }
    }
    out.f1.outline = pts(f.querySelector('[data-part="camLobe"]:not(.l8-lab) polygon[data-cam]'));
    out.f1.curve = pts(f.querySelector('[data-curve="lift"]'));
    await settle(); out.f1.capChanges = w.n;
    const play = f.querySelector('[data-act="play"]');
    out.f1.play = { hidden: play.hidden, next359: f.l8next(359), next0: f.l8next(0) };
    play.click(); out.f1.play.on = [play.getAttribute("aria-pressed"), play.textContent];
    play.click(); out.f1.play.off = [play.getAttribute("aria-pressed"), play.textContent];
    const s = R(f, "slider"); out.f1.slider = { min: s.min, max: s.max, step: s.step, type: s.type };
    out.f1.sticky = getComputedStyle(f.querySelector(".l8-sticky")).position;
    out.f1.turnArrow = !!f.querySelector('[data-r="turn"]');
  }
  // ---- F2: every step of lifter rise
  { const f = fig("rocker-lever"), cap = R(f, "cap");
    out.f2 = { rows: [] };
    for (const v of range(0, 8, 0.5)) {
      slide(f, v);
      const q = k => f.querySelector(`[data-part="${k}"]:not(.l8-lab)`);
      const arm = q("rockerArm"), cam = q("camLobe");
      out.f2.rows.push({ v, rise: R(f, "rise").textContent, vlift: R(f, "vlift").textContent, cap: cap.textContent, vt: R(f, "slider").getAttribute("aria-valuetext"),
        angle: +arm.dataset.angle, push: nums(arm.dataset.push), valve: nums(arm.dataset.valve), pivot: nums(q("rockerShaft").dataset.pivot),
        lifterTop: +q("lifter").dataset.top, lifterX: +q("lifter").dataset.x, rodTop: nums(q("pushrod").dataset.top), rodBottom: nums(q("pushrod").dataset.bottom),
        rodLineTop: [+q("pushrod").querySelector("line").getAttribute("x1"), +q("pushrod").querySelector("line").getAttribute("y1")], rodCap: +q("pushrod").dataset.cap,
        rodWidth: +q("pushrod").querySelector("line").getAttribute("stroke-width"),
        valveLift: +q("valve").dataset.lift, axis: +f.querySelector("[data-axis]").dataset.axis, camAngle: +cam.parentNode.dataset.angle, camCentre: nums(cam.dataset.centre),
        outline: v === 0 ? pts(cam.querySelector("polygon[data-cam]")) : null, spring: +q("valveSpring").dataset.length,
        dims: [...f.querySelectorAll('[data-part="pushrodSide"], [data-part="valveSide"]')].map(d => [d.dataset.part, +d.dataset.from, +d.dataset.to, d.querySelector("text").textContent]) });
      if (v % 2 === 0) { snap(f); out.keys["rocker-lever " + v] = key(f); }
    }
  }
  // ---- F3
  { const f = fig("spring-speed"), cap = R(f, "cap"), w = watch(cap);
    out.f3 = { rows: [] };
    for (const v of ["slow", "fast", "fast", "slow"]) {
      click(f, `[data-speed="${v}"]`);
      const q = k => f.querySelector(`[data-part="${k}"]:not(.l8-lab)`);
      out.f3.rows.push({ v, cap: cap.textContent, spring: +q("springBar").querySelector("rect").dataset.h, need: +q("needBar").dataset.h,
        excess: q("excess").dataset.h ? +q("excess").dataset.h : null, pressed: [...f.querySelectorAll("button[aria-pressed=true]")].map(b => b.textContent),
        level: +f.querySelector("[data-level]").dataset.level });
      snap(f); out.keys["spring-speed " + v] = key(f);
    }
    await settle(); out.f3.capChanges = w.n;
    const sk = R(f, "sketch").querySelector("svg"), q = k => sk.querySelector(`[data-part="${k}"]:not(.l8-lab)`);
    out.f3.sketch = { rise: +sk.dataset.rise, before: +sk.dataset.camBefore, valveLift: +q("valve").dataset.lift, lifterTop: +q("lifter").dataset.top,
      moving: q("moving").dataset.dir, push: q("springPush").dataset.dir, tip: nums(q("springPush").dataset.tip),
      arrowLine: [...q("springPush").querySelectorAll("line")].map(l => ["x1", "y1", "x2", "y2"].map(a => +l.getAttribute(a)))[0],
      retainer: [...q("retainer").querySelectorAll("polygon")].map(pts), retainerG: q("retainer").closest("g[transform]").getAttribute("transform"),
      lobeDot: (d => [+d.getAttribute("cx"), +d.getAttribute("cy")])(sk.querySelector('g.l8-lab[data-part="camLobe"] .l8-dot')),
      camCentre: nums(q("camLobe").dataset.centre), camAngle: +q("camLobe").parentNode.dataset.angle, camOutline: pts(q("camLobe").querySelector("polygon[data-cam]")),
      rodTop: nums(q("pushrod").dataset.top), armPush: nums(q("rockerArm").dataset.push),
      rodLineTop: [+q("pushrod").querySelector("line").getAttribute("x1"), +q("pushrod").querySelector("line").getAttribute("y1")], rodCap: +q("pushrod").dataset.cap };
  }
  // ---- F4
  { const f = fig("timing-circle"), cap = R(f, "cap"), w = watch(cap);
    out.f4 = { rows: [] };
    for (const v of ["doe", "early", "early", "doe"]) {
      click(f, `[data-t="${v}"]`);
      const q = k => [...f.querySelectorAll(`[data-part="${k}"]:not(.l8-lab)`)];
      out.f4.rows.push({ v, cap: cap.textContent, legend: [...R(f, "legend").querySelectorAll("li")].map(l => l.textContent.trim()),
        intake: [+q("intakeArc")[0].dataset.from, +q("intakeArc")[0].dataset.to], exhaust: [+q("exhaustArc")[0].dataset.from, +q("exhaustArc")[0].dataset.to],
        overlap: [+q("overlap")[0].dataset.from, +q("overlap")[0].dataset.to],
        marks: [...q("openPt"), ...q("closePt")].map(g => [g.dataset.part, g.dataset.kind, +g.dataset.angle, g.querySelector("text").textContent]),
        tdc: +q("tdc")[0].dataset.angle, bdc: +q("bdc")[0].dataset.angle, turning: [+q("turning")[0].dataset.from, +q("turning")[0].dataset.to],
        dims: [...q("openPt"), ...q("closePt")].map(g => [g.dataset.kind, +g.dataset.angle, +g.dataset.from, g.querySelector("path[data-dim]").dataset.dim]),
        dotted: [...f.querySelectorAll('svg circle[stroke-dasharray]')].length });
      snap(f); out.keys["timing-circle " + v] = key(f);
    }
    await settle(); out.f4.capChanges = w.n;
  }
  // ---- F5: every camshaft degree in each of the three timings
  { const f = fig("two-lobes"), cap = R(f, "cap");
    out.f5 = { states: {} };
    for (const which of ["textbook", "doe", "early"]) {
      click(f, `[data-lobes="${which}"]`);
      const st = out.f5.states[which] = { rows: [], cap: null };
      st.inPoly = pts(f.querySelector('polygon[data-cam="in"]')); st.exPoly = pts(f.querySelector('polygon[data-cam="ex"]'));
      st.angleText = f.querySelector('[data-r="angle"]').textContent; st.angle = +f.querySelector('[data-part="angle"]').dataset.angle;
      for (const v of range(0, 359)) {
        slide(f, v);
        const L = f.querySelector('[data-part="lifters"]:not(.l8-lab)');
        st.rows.push([v, +f.querySelector("svg g[data-angle]").dataset.angle, +L.dataset.in, +L.dataset.ex, f.dataset.inLifted, f.dataset.exLifted,
          R(f, "cam").textContent, R(f, "ex").textContent, R(f, "in").textContent]);
      }
      st.cap = cap.textContent;
      snap(f); out.keys["two-lobes " + which] = key(f);
    }
    out.f5.six = [...f.querySelectorAll('[data-r="six"] line[data-cyl]')].map(l => [+l.dataset.cyl, +l.dataset.angle]);
    out.f5.sixText = f.querySelector('[data-r="six"] svg').textContent;
  }
  // ---- F6
  { const f = fig("lash-lift"), cap = R(f, "cap"), w = watch(cap);
    out.f6 = { rows: [] };
    for (const v of ["none", "gap", "gap", "none", "gap"]) {
      click(f, `[data-gap="${v}"]`);
      const q = k => f.querySelector(`[data-part="${k}"]:not(.l8-lab)`);
      out.f6.rows.push({ v, cap: cap.textContent, passed: pts(f.querySelector('[data-curve="passed"]')), valve: pts(f.querySelector('[data-curve="valve"]')),
        marks: ["liftStart", "openPt", "closePt", "liftEnd"].map(k => q(k) ? +q(k).dataset.angle : null),
        lash: q("lashGap") ? [+q("lashGap").dataset.from, +q("lashGap").dataset.to] : null, gap: +f.querySelector("svg[data-gap]").dataset.gap,
        axisTitle: (t => { const bb = t.getBBox(); return { text: t.textContent, x: bb.x, w: bb.width, size: +t.getAttribute("font-size"), view: t.ownerSVGElement.viewBox.baseVal.width }; })(f.querySelector('svg[data-gap] [data-title="axis"]')) });
      snap(f); out.keys["lash-lift " + v] = key(f);
    }
    await settle(); out.f6.capChanges = w.n;
  }
  // ---- F7
  { const f = fig("hydraulic-lifter"), cap = R(f, "cap"), w = watch(cap);
    out.f7 = { rows: [] };
    for (const v of ["fill", "lift", "lift", "fill"]) {
      click(f, `[data-hl="${v}"]`);
      const q = k => f.querySelector(`[data-part="${k}"]:not(.l8-lab)`);
      const body = q("body"), pl = q("plunger"), ck = q("check"), bl = q("block");
      out.f7.rows.push({ v, cap: cap.textContent, face: +body.dataset.face, band: nums(body.dataset.band), hole: +body.dataset.hole, bore: +body.dataset.bore,
        plTop: +pl.dataset.top, plBottom: +pl.dataset.bottom, plWidth: +pl.dataset.width, ball: +ck.dataset.ball, seat: +ck.dataset.seat, r: +ck.dataset.r, holeR: +ck.dataset.hole,
        passage: +bl.dataset.passage, camTop: +q("camLobe").dataset.top, rodBottom: +q("pushrod").dataset.bottom, space: !!q("space"), trapped: !!q("trapped"),
        spaceTop: (q("space") || q("trapped")).dataset.top, flow: !!f.querySelector('[data-r="flow"]'),
        seatCircle: nums(pl.dataset.seat), dish: pl.dataset.dish.trim().split(/\s+/).map(p => p.split(",").map(Number)), rodEnd: nums(q("pushrod").dataset.end),
        plFills: [...pl.querySelectorAll("polygon")].map(e => e.getAttribute("fill")), bodyFills: [...body.querySelectorAll("polygon, rect")].map(e => e.getAttribute("fill")),
        lobeDot: (d => [+d.getAttribute("cx"), +d.getAttribute("cy")])(f.querySelector('g.l8-lab[data-part="camLobe"] .l8-dot')),
        camCentre: nums(q("camLobe").dataset.centre), camR0: +q("camLobe").dataset.r0 });
      snap(f); out.keys["hydraulic-lifter " + v] = key(f);
    }
    await settle(); out.f7.capChanges = w.n;
  }
  // ---- F8
  { const f = fig("valves-closed"), cap = R(f, "cap"), w = watch(cap);
    out.f8 = { rows: [] };
    out.f8.bars = [...f.querySelectorAll("svg rect[data-cyl]")].map(r => [+r.dataset.cyl, r.closest("[data-part]").dataset.part, +r.dataset.from, +r.dataset.to, +r.getAttribute("x"), +r.getAttribute("width")]);
    out.f8.rowsOrder = [...f.querySelectorAll("svg text[data-row]")].map(t => +t.dataset.row);
    for (const v of ["0", "20", "20", "0"]) {
      click(f, `[data-nw="${v}"]`);
      out.f8.rows.push({ v, cap: cap.textContent, at: +f.querySelector('[data-part="now"]:not(.l8-lab)').dataset.at,
        table: [...R(f, "table").querySelectorAll("tbody tr")].map(tr => [...tr.children].map(c => c.textContent)) });
      snap(f); out.keys["valves-closed " + v] = key(f);
    }
    await settle(); out.f8.capChanges = w.n;
    out.f8.controls = [...f.querySelectorAll(".l8-btns button")].map(b => b.textContent);
  }
  // ---- the shared valve geometry: L07's functions, loaded beside L08's, give the same shapes for the same inputs
  { const A = window.L07Model, B = window.L08Model, ins = [{}, { lift: 8 }, { lift: 10 }, { lift: 12 }, { lift: 0.37 }, { lift: -3 }, { stem: 9, stemTop: -190 }];
    out.vg = { loaded: !!(A && A.valveGeom), same: A && A.valveGeom ? ins.map(o => JSON.stringify(A.valveGeom(o)) === JSON.stringify(B.valveGeom(o))) : [],
      heads: A && A.headGeom ? [false, true].map(i => JSON.stringify(A.headGeom(i)) === JSON.stringify(B.headGeom(i))) : [],
      VG: JSON.stringify(A && A.VG) === JSON.stringify(B.VG) };
    // the valve heads drawn in F1 and F2 are that geometry's, at the lift they show
    const f1 = fig("cam-lift"); slide(f1, 200);
    const L1 = +f1.dataset.lift, h1 = pts(f1.querySelector('[data-vg="head"]'));
    out.vg.f1 = JSON.stringify(h1) === JSON.stringify(A.valveGeom({ lift: L1 }).head);
    const f2 = fig("rocker-lever"); slide(f2, 6.5);
    const L2 = +f2.querySelector('[data-part="valve"]:not(.l8-lab)').dataset.lift, h2 = pts(f2.querySelector('[data-vg="head"]'));
    out.vg.f2 = h2.every((p, i) => Math.abs(p[0] - A.valveGeom({ lift: L2 }).head[i][0]) < 0.011 && Math.abs(p[1] - A.valveGeom({ lift: L2 }).head[i][1]) < 0.011);
    out.vg.seat = [...f1.querySelectorAll('polygon[data-vg="metal"]')].map(pts);
    out.vg.seatWant = [A.headGeom(false).up, A.headGeom(false).low];
  }
  for (const id of ["cam-lift", "rocker-lever", "spring-speed", "timing-circle", "two-lobes", "lash-lift", "hydraulic-lifter", "valves-closed"]) { snap(fig(id)); out.keys[id] = key(fig(id)); }
  out.texts = [...seen];
  out.measure = measureAll({ cam: 1, lobes: 1 });
  const pre = document.createElement("pre"); pre.id = "l8result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""

# The phone run: the page in a 375 px frame (a browser window cannot be as narrow as a phone), with reduced motion asked for.
PHONE = r"""<script>
addEventListener("load", () => setTimeout(() => {
  const { fig, R, slide, measureAll } = L8T;
  const f = fig("cam-lift"), play = f.querySelector('[data-act="play"]');
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  slide(f, 100); const stepped = R(f, "cam").textContent;
  const out = { errors: PRACTICE_ERRORS, width: document.documentElement.clientWidth, reduced, playHidden: play.hidden, stepped, measure: measureAll({ cam: 1, lobes: 1 }) };
  parent.postMessage(JSON.stringify(out), "*");
}, 800));
</script>"""
FRAME = """<!doctype html><html><body style="margin:0"><iframe src="phone.html" width="375" height="800" style="border:0"></iframe>
<script>addEventListener("message", e => { const p = document.createElement("pre"); p.id = "l8phone"; p.textContent = e.data; document.body.appendChild(p); });</script></body></html>"""


def lift(th, c, h, lmax):
    d = (th - c + 180) % 360 - 180
    return lmax * (1 + math.cos(math.pi * d / h)) / 2 if abs(d) < h else 0.0


def turned(poly, deg):
    a = math.radians(deg)
    return [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in poly]


def half_up(v, places=1):
    return str(Decimal(repr(v)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def mm(v):
    return f"{v:g}"


def now_text(theta, open_, close):
    t, o, c = theta % 720, open_ % 720, close % 720
    is_open = (o < t < c) if o < c else (t > o or t < c)
    return "open" if is_open else f"closed {(theta - close) % 720}° ago, opens in {(open_ - theta) % 720}°"


F1WORDS = {
    "closed": "The round part of the cam is under the lifter: the valve is closed and nothing moves.",
    "opening": "The lobe is pushing the lifter down: the valve is opening, moving down away from its seat.",
    "top": "The top of the lobe is under the lifter: the valve is at its maximum lift.",
    "closing": "The lobe is turning away: the spring pushes the valve back up toward its seat.",
}


def build_page(t, tail, width):
    page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L08") if p.stem == "L08")
    page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
    page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": width}), 1)
    # L07's figure code, loaded beside L08's so that the two valve geometries can be compared (it draws nothing on this page)
    l07 = "<script>\n" + JS7.read_text(encoding="utf-8") + "\n</script>"
    return page.replace("</body>", l07 + COMMON + tail + "\n</body>", 1)


def run_browser(path, profile, extra=(), size="1280,900"):
    return subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                           "--allow-file-access-from-files", f"--user-data-dir={profile}", f"--window-size={size}", *extra,
                           "--virtual-time-budget=120000", "--dump-dom", path.as_uri()], capture_output=True, timeout=480, encoding="utf-8")


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class DrawnFigures(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            desk, phone_page = build_page(t, COLLECT, 1280), build_page(t, PHONE, 375)     # both built before either is written
            f = Path(t) / "run.html"
            f.write_text(desk, encoding="utf-8")
            (Path(t) / "phone.html").write_text(phone_page, encoding="utf-8")
            frame = Path(t) / "frame.html"
            frame.write_text(FRAME, encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = run_browser(f, profile)
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                phone = run_browser(frame, profile, ("--force-prefers-reduced-motion",))
        found = re.search(r'<pre id="l8result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))
        found = re.search(r'<pre id="l8phone">(.*?)</pre>', phone.stdout, re.S)
        if not found:
            raise AssertionError("the phone page did not report; stderr: " + phone.stderr[-500:])
        cls.phone = json.loads(html.unescape(found.group(1)))

    def test_no_errors_while_driving_the_figures(self):
        self.assertEqual(self.out["errors"], [])
        self.assertEqual(self.phone["errors"], [])

    # ---- F1 One turn of the cam, one lift of the valve
    def test_cam_lift_readouts_and_words_at_every_camshaft_degree(self):
        rows = self.out["f1"]["rows"]
        self.assertEqual([r["v"] for r in rows], list(range(361)))
        for r in rows:
            v = r["v"]
            self.assertEqual(r["cam"], f"Camshaft: {v}°")
            self.assertEqual(r["crank"], f"Crankshaft: {2 * v}°")                     # the camshaft turns at half crankshaft speed
            self.assertEqual(r["vt"], f"camshaft {v} degrees, crankshaft {2 * v} degrees")
            self.assertAlmostEqual(r["lift"], lift(v, 180, 62.75, 10), places=9)
            d = v - 180
            state = "closed" if abs(d) >= 62.75 else "opening" if d < 0 else "top" if d == 0 else "closing"
            self.assertEqual(r["state"], state, v)
            self.assertEqual(r["cap"], F1WORDS[state], v)
        # the open period is 125.5 camshaft degrees (the DOE example's 251 crankshaft degrees): open from 118 to 242 inclusive
        opened = [r["v"] for r in rows if r["lift"] > 0]
        self.assertEqual((opened[0], opened[-1]), (118, 242))
        self.assertEqual(rows[360]["state"], rows[0]["state"])                      # 360 is where it started

    def test_cam_touches_the_lifter_and_the_valve_opens_down_by_the_lift(self):
        f1 = self.out["f1"]
        outline = f1["outline"]
        for r in f1["rows"]:
            L = r["lift"]
            self.assertEqual(r["angle"], r["v"])                                    # the cam is drawn turned to the slider's angle
            cam = turned(outline, r["angle"])
            low = max(y for x, y in cam)                                             # screen y grows downward
            touch = max(cam, key=lambda p: p[1])
            # the lifter's top face is r0 + L below the camshaft's centre; the cam reaches it and never cuts into it
            face = r["top"] - r["centre"][1]
            self.assertAlmostEqual(face, 40 + L, delta=0.011)
            self.assertAlmostEqual(low, face, delta=0.3, msg=r["v"])
            self.assertLess(abs(touch[0]), 34 - 2, r["v"])                          # the touching point is on the lifter's face
            self.assertAlmostEqual(r["vlift"], round(L, 2), delta=0.006)
            self.assertGreaterEqual(r["vlift"], 0)                                  # down, into the cylinder, never up
            self.assertAlmostEqual(r["inner"], -172 + L, delta=0.011)               # the lifter rests on the stem's top
            self.assertAlmostEqual(r["spring"], 55 - L, delta=0.011)                # the spring is squeezed shorter by the lift
            closed = [p[1] for p in f1["rows"][0]["head"]]
            self.assertTrue(all(abs(y - y0 - L) < 0.011 for (x, y), y0 in zip(r["head"], closed)), r["v"])

    def test_cam_lift_chart_and_cursor_follow_the_lift_rule(self):
        f1 = self.out["f1"]
        x = lambda th: 96 + th * 210 / 360
        y = lambda L: 150 - L * 9
        self.assertEqual(len(f1["curve"]), 361)
        for th, (px, py) in enumerate(f1["curve"]):
            self.assertAlmostEqual(px, x(th), delta=0.006)
            self.assertAlmostEqual(py, y(lift(th, 180, 62.75, 10)), delta=0.006)
        for r in f1["rows"]:
            self.assertAlmostEqual(r["cx"], x(r["v"]), delta=0.006)
            self.assertAlmostEqual(r["cy"], y(r["lift"]), delta=0.006)
        # the hump is the same on both sides of the top
        self.assertTrue(all(abs(f1["curve"][180 - k][1] - f1["curve"][180 + k][1]) < 0.011 for k in range(180)))

    def test_cam_lift_caption_changes_only_on_a_state_change_and_play_steps_round(self):
        f1 = self.out["f1"]
        self.assertEqual(f1["capChanges"], 4)                                       # closed, opening, top, closing, closed
        self.assertFalse(f1["play"]["hidden"])
        self.assertEqual((f1["play"]["next359"], f1["play"]["next0"]), (0, 1))      # play wraps from 359 to 0
        self.assertEqual(f1["play"]["on"], ["true", "Pause"])
        self.assertEqual(f1["play"]["off"], ["false", "Play"])
        self.assertEqual(f1["slider"], {"min": "0", "max": "360", "step": "1", "type": "range"})
        self.assertEqual(f1["sticky"], "sticky")
        self.assertTrue(f1["turnArrow"])
        # reduced motion: no Play button; the slider still steps the cam
        self.assertTrue(self.phone["reduced"])
        self.assertTrue(self.phone["playHidden"])
        self.assertEqual(self.phone["stepped"], "Camshaft: 100°")

    # ---- F2 The rocker arm as a lever
    def test_rocker_arm_turns_both_ends_through_one_angle_and_the_valve_moves_one_and_a_half_times(self):
        rows = self.out["f2"]["rows"]
        self.assertEqual([r["v"] for r in rows], [i / 2 for i in range(17)])
        a, b = 30 * 1.5, 45 * 1.5                                                    # drawing units: 1.5 per mm
        for r in rows:
            x = r["v"]
            phi = math.asin(x / 30)
            self.assertAlmostEqual(r["angle"], math.degrees(phi), delta=0.006)
            px, py = r["pivot"]
            self.assertEqual((px, py), (150, 76))
            # both ends on the arm's straight line through the shaft, one angle
            self.assertAlmostEqual(r["push"][0], px - a * math.cos(phi), delta=0.006)
            self.assertAlmostEqual(r["push"][1], py - a * math.sin(phi), delta=0.006)
            self.assertAlmostEqual(r["valve"][0], px + b * math.cos(phi), delta=0.006)
            self.assertAlmostEqual(r["valve"][1], py + b * math.sin(phi), delta=0.006)
            rise, drop = py - r["push"][1], r["valve"][1] - py
            self.assertAlmostEqual(rise, 1.5 * x, delta=0.011)                      # the pushrod end rises as far as the lifter
            self.assertAlmostEqual(drop, 1.5 * rise, delta=0.02)                    # 45 / 30 (coordinates are drawn to 0.01)
            # no gap anywhere: the pushrod's ends are on the arm and on the lifter; the arm's end is on the stem's top
            self.assertEqual(r["rodTop"], r["push"])
            self.assertEqual(r["rodBottom"], [r["lifterX"], r["lifterTop"]])
            # contact, from the drawn line: its round end (half the stroke width) reaches the arm's end and stops there
            self.assertEqual(r["rodCap"], r["rodWidth"] / 2)
            self.assertAlmostEqual(r["rodLineTop"][0], r["push"][0], delta=0.006)
            self.assertAlmostEqual(r["rodLineTop"][1] - r["rodCap"], r["push"][1], delta=0.011)
            self.assertAlmostEqual(r["lifterTop"], 270 - 1.5 * x, delta=0.006)
            self.assertAlmostEqual(r["valveLift"], b * math.sin(phi), delta=0.006)
            self.assertAlmostEqual(76 + r["valveLift"], r["valve"][1], delta=0.011)   # the stem's top (248 - 172 + lift) under the arm's end
            self.assertLess(abs(r["valve"][0] - r["axis"]), 4)                       # over the stem (radius 4) all the way
            self.assertAlmostEqual(r["spring"], 55 - r["valveLift"], delta=0.011)
            # the cam holds the lifter up: its outline, turned, reaches the lifter's lower face and not past it
            cam = turned(rows[0]["outline"], r["camAngle"])
            top = min(y for _, y in cam)
            self.assertAlmostEqual(r["camCentre"][1] + top, r["lifterTop"] + 34, delta=0.3, msg=x)
            touch = min(cam, key=lambda p: p[1])
            self.assertLess(abs(touch[0]), 19 - 1, x)                                # the touching point is on the lifter's face
            # the readouts: the slider's lifter rise, and 1.5 times it to a tenth of a millimetre
            self.assertEqual(r["rise"], f"Lifter rise: {mm(x)} mm")
            self.assertEqual(r["vlift"], f"Valve lift: {half_up(1.5 * x)} mm")
            self.assertEqual(r["vt"], f"lifter rise {mm(x)} millimetres, valve lift {half_up(1.5 * x)} millimetres")
            self.assertEqual(sorted(d[0] for d in r["dims"]), ["pushrodSide", "valveSide"])
            self.assertEqual({d[0]: (d[2] - d[1], d[3]) for d in r["dims"]}, {"pushrodSide": (45, "pushrod side30 mm"), "valveSide": (67.5, "valve side45 mm")})
        self.assertEqual(rows[0]["cap"], "The lifter is down: the arm rests level and the valve is closed.")
        self.assertTrue(all(r["cap"].startswith("Both ends of the arm turn through the same angle") for r in rows[1:]))

    # ---- F3 What the spring must do
    def test_spring_bars_are_two_one_and_four_and_only_the_speed_changes(self):
        rows = self.out["f3"]["rows"]
        want = {"slow": (2, 1, None), "fast": (2, 4, 2)}
        for r in rows:
            self.assertEqual((r["spring"], r["need"], r["excess"]), want[r["v"]], r)
            self.assertEqual(r["level"], 2)
            self.assertEqual(r["pressed"], ["slow" if r["v"] == "slow" else "twice as fast"])
        self.assertEqual(want["fast"][1] / want["slow"][1], 2 ** 2)                 # twice the speed, four times the force
        self.assertEqual(self.out["f3"]["capChanges"], 2)                           # slow -> fast, fast -> slow (repeats change nothing)
        sk = self.out["f3"]["sketch"]
        self.assertEqual(sk["before"], 12)
        self.assertAlmostEqual(sk["rise"], 8 * (1 + math.cos(math.pi * 12 / 62.75)) / 2, delta=0.006)
        self.assertAlmostEqual(sk["valveLift"], 67.5 * sk["rise"] / 30, delta=0.011)
        self.assertGreater(sk["valveLift"], 0)
        self.assertEqual((sk["moving"], sk["push"]), ("up-at-pushrod,down-at-valve", "up-on-valve"))
        # the spring's arrow: under the retainer, pointing up, its tip on the retainer's underside (-147 + lift, from the deck at 248)
        x1, y1, x2, y2 = sk["arrowLine"]
        self.assertEqual(x1, x2)
        self.assertGreater(y1, y2)                                                   # drawn upward
        self.assertAlmostEqual(sk["tip"][1], 248 - 147 + sk["valveLift"], delta=0.011)
        dx = sk["tip"][0] - float(sk["retainerG"].split("(")[1].split()[0])          # across from the valve's axis
        self.assertTrue(17 + 2.7 + 4.5 / 2 < dx + 0.01 and dx < 27, dx)              # outside the coils, under the retainer's flange
        # the pushrod's round end reaches the arm's end here too
        self.assertEqual(sk["rodTop"], sk["armPush"])
        self.assertAlmostEqual(sk["rodLineTop"][1] - sk["rodCap"], sk["armPush"][1], delta=0.011)
        # the 'Cam lobe' dot is on the raised part: farther from the centre than the round part's radius (40), inside the outline
        cam = turned(sk["camOutline"], sk["camAngle"])
        dot = (sk["lobeDot"][0] - sk["camCentre"][0], sk["lobeDot"][1] - sk["camCentre"][1])
        self.assertGreater(math.hypot(*dot), 40 + 1)
        a = math.atan2(dot[1], dot[0])
        edge = max((p for p in cam), key=lambda p: math.cos(math.atan2(p[1], p[0]) - a))
        self.assertLess(math.hypot(*dot), math.hypot(*edge))

    # ---- F4 Valve timing on a circle
    def test_timing_circle_angles_durations_and_overlap(self):
        doe = dict(inOpen=28, inClose=43, exOpen=48, exClose=23)
        early = dict(doe, inOpen=38)
        for r in self.out["f4"]["rows"]:
            t = doe if r["v"] == "doe" else early
            self.assertEqual(r["intake"], [-t["inOpen"], 180 + t["inClose"]])
            self.assertEqual(r["exhaust"], [180 - t["exOpen"], 360 + t["exClose"]])
            self.assertEqual(r["overlap"], [-t["inOpen"], t["exClose"]])
            ind, exd, ov = t["inOpen"] + 180 + t["inClose"], t["exOpen"] + 180 + t["exClose"], t["inOpen"] + t["exClose"]
            self.assertEqual((ind, exd, ov), (251, 251, 51) if r["v"] == "doe" else (261, 251, 61))
            self.assertEqual(r["legend"], [f"Intake (solid): opening point {t['inOpen']}° before TDC, closing point {t['inClose']}° after BDC; duration {ind}°.",
                                           f"Exhaust (dashed): opening point {t['exOpen']}° before BDC, closing point {t['exClose']}° after TDC; duration {exd}°.",
                                           f"Valve overlap (hatched): both valves open, {ov}° around TDC."])
            self.assertEqual(sorted(m[1:] for m in r["marks"]), sorted([["intake", -t["inOpen"], f"{t['inOpen']}°"], ["intake", 180 + t["inClose"], f"{t['inClose']}°"],
                                                                        ["exhaust", 180 - t["exOpen"], f"{t['exOpen']}°"], ["exhaust", 360 + t["exClose"], f"{t['exClose']}°"]]))
            self.assertEqual((r["tdc"], r["bdc"]), (0, 180))
            self.assertLess(r["turning"][0], r["turning"][1])                        # clockwise, as the angles grow
            # each number counts from a dead centre, drawn as a thin arc from it to the mark; no unexplained dotted circle
            self.assertEqual(sorted(d[:3] for d in r["dims"]), sorted([["intake", -t["inOpen"], 0], ["intake", 180 + t["inClose"], 180],
                                                                     ["exhaust", 180 - t["exOpen"], 180], ["exhaust", 360 + t["exClose"], 360]]))
            for kind, a, frm, dim in r["dims"]:
                self.assertEqual(dim, f"{frm},{a}")
                self.assertLessEqual(abs(a - frm), 90)                                # never more than a quarter turn from its dead centre
            self.assertEqual(r["dotted"], 0)
        self.assertEqual(self.out["f4"]["capChanges"], 2)

    # ---- F5 Two lobes for one cylinder
    def test_lobe_tops_are_half_the_crank_angle_apart_and_the_lifters_follow_them(self):
        periods = {"textbook": ((180, 360), (360, 540)), "doe": ((132, 383), (332, 583)), "early": ((132, 383), (322, 583))}
        labels = {"textbook": "Valves at the dead centres (90°)", "doe": "DOE example (100°)", "early": "DOE, intake opening 10° earlier (97.5°)"}
        for which, (ex, inn) in periods.items():
            st = self.out["f5"]["states"][which]
            sep = ((inn[0] + inn[1]) / 2 - (ex[0] + ex[1]) / 2) / 2                 # crankshaft degrees halved: camshaft degrees
            self.assertEqual(st["angle"], sep)
            self.assertEqual(st["angleText"], f"{sep:g}°")
            self.assertEqual(st["cap"], f"{labels[which]}: the lobe tops are {sep:g} camshaft degrees apart, half the {2 * sep:g} crankshaft degrees between "
                                        "the middles of the exhaust and intake open periods. The exhaust lobe comes to its lifter first.")
            ce = 180 - sep / 2
            ci = ce + sep
            he, hi = (ex[1] - ex[0]) / 4, (inn[1] - inn[0]) / 4                     # half each open period, in camshaft degrees
            first = {}
            for v, ang, yin, yex, inl, exl, cam, ext, intx in st["rows"]:
                Li, Le = lift(v, ci, hi, 7.5), lift(v, ce, he, 7.5)
                self.assertEqual(ang, v)
                self.assertAlmostEqual(yin, 150 - 60 - Li, delta=0.006)
                self.assertAlmostEqual(yex, 150 - 60 - Le, delta=0.006)
                il, el = abs((v - ci + 180) % 360 - 180) < hi, abs((v - ce + 180) % 360 - 180) < he
                self.assertEqual((inl, exl), (str(il).lower(), str(el).lower()), (which, v))
                self.assertEqual((cam, ext, intx), (f"Camshaft: {v}°", f"Exhaust lifter: {'lifted' if el else 'not lifted'}", f"Intake lifter: {'lifted' if il else 'not lifted'}"))
                # each lifter's lower face rests on its own lobe, turned to the slider's angle
                for poly, y in ((st["inPoly"], yin), (st["exPoly"], yex)):
                    top = min(py for _, py in turned(poly, v))
                    self.assertAlmostEqual(150 + top, y, delta=0.3, msg=(which, v))
                if il and "in" not in first:
                    first["in"] = v
                if el and "ex" not in first:
                    first["ex"] = v
            self.assertLess(first["ex"], first["in"], which)                         # turning from 0, the exhaust lobe comes first

    def test_six_intake_lobes_are_sixty_camshaft_degrees_apart_in_firing_order(self):
        six = self.out["f5"]["six"]
        self.assertEqual([c for c, _ in six], [1, 5, 3, 6, 2, 4])
        self.assertEqual([a for _, a in six], [0, -60, -120, -180, -240, -300])      # 120 crankshaft degrees apart, halved
        self.assertEqual(dict(six)[6] % 360, 180)                                     # cylinder 6 opposite cylinder 1
        self.assertIn("Firing order 1-5-3-6-2-4; 60° apart", self.out["f5"]["sixText"])

    # ---- F6 What lash does to the valve's lift
    def test_valve_lift_is_the_lifters_rise_less_the_gap_and_never_negative(self):
        y = lambda L: 200 - L * 12.4
        for r in self.out["f6"]["rows"]:
            gap = 1 if r["v"] == "gap" else 0
            self.assertEqual(r["gap"], gap)
            self.assertEqual(len(r["passed"]), 361)
            for k, ((x1, y1), (x2, y2)) in enumerate(zip(r["passed"], r["valve"])):
                th = 180 + k
                P = lift(th / 2, 180, 62.75, 10)
                self.assertAlmostEqual(y1, y(P), delta=0.006)
                self.assertAlmostEqual(y2, y(max(0, P - gap)), delta=0.006)
                self.assertGreaterEqual(y2, y1 - 0.006)                             # never above the lifter's rise
                self.assertLessEqual(y2, 200 + 0.006)                               # never below zero lift
            if gap:
                o = 360 - 125.5 * math.acos(2 * gap / 10 - 1) / math.pi
                self.assertEqual(r["marks"], [234.5, round(o, 2), round(720 - o, 2), 485.5])
                self.assertTrue(234.5 < o < 360 < 720 - o < 485.5)                   # opens later, closes earlier
                self.assertEqual(r["lash"], [y(10), round(y(9), 2)])
            else:
                self.assertEqual(r["passed"], r["valve"])
                self.assertEqual(r["marks"], [None] * 4)
                self.assertIsNone(r["lash"])
        self.assertEqual(self.out["f6"]["capChanges"], 3)                           # none -> gap -> none -> gap

    def test_lash_chart_axis_title_is_centred_and_inside_the_drawing(self):
        # Review round 2 (FIG-L08, teaching): the title ran to the drawing's right edge. Centred on the drawing, shorter, not smaller.
        for r in self.out["f6"]["rows"]:
            t = r["axisTitle"]
            self.assertEqual(t["text"], "crankshaft degrees (arbitrary start)")
            self.assertGreaterEqual(t["size"], 12)
            self.assertGreaterEqual(t["x"], 20, t)                                  # a margin of 20 drawing units on each side
            self.assertLessEqual(t["x"] + t["w"], t["view"] - 20, t)
            self.assertAlmostEqual(t["x"] + t["w"] / 2, t["view"] / 2, delta=0.5)    # centred on the drawing

    # ---- F7 Inside a hydraulic lifter
    def test_hydraulic_lifter_ball_seats_when_lifting_and_the_parts_rise_together(self):
        rows = {r["v"]: r for r in self.out["f7"]["rows"]}
        fill, lift_ = rows["fill"], rows["lift"]
        for r in rows.values():
            # the ball's seat: the ball (radius 8) touching both edges of the hole (radius 5) in the plunger's floor
            self.assertAlmostEqual(math.hypot(r["holeR"], r["seat"] - r["plBottom"]), r["r"], delta=0.006)
            self.assertLess(r["plWidth"], r["bore"])                                 # the plunger fits inside the body
            self.assertAlmostEqual(r["camTop"], r["face"], delta=0.006)              # the body stands on the cam
            self.assertTrue(r["band"][0] < r["passage"] < r["band"][1], r["v"])      # the passage faces the body's band
            # the pushrod rests in the seat that closes the plunger's top: its round end is the seat's dish circle, lowest point shared
            cx, cy, sr, sb = r["seatCircle"]
            self.assertEqual(r["rodEnd"], [cx, cy, sr])
            self.assertEqual(r["rodBottom"], sb)
            self.assertEqual(sb, r["plTop"] + 5)
            self.assertGreater(len(r["dish"]), 5)
            for x, y in r["dish"]:
                self.assertAlmostEqual(math.hypot(x - cx, y - cy), sr, delta=0.011)  # every point of the dish touches the rod's end
                self.assertGreaterEqual(y, r["plTop"] - 0.006)
            self.assertAlmostEqual(min(x for x, _ in r["dish"]), cx - math.sqrt(sr * sr - (r["plTop"] - cy) ** 2), delta=0.011)
            # cut metal is hatched, the plunger as the body
            hatch = [f for f in r["plFills"] if f and f.startswith("url(") and f.endswith("-metal)")]
            self.assertEqual(len(hatch), 4)                                          # the seat, the left wall, two right wall pieces
            self.assertEqual(len(r["plFills"]), 8)                                   # each over a plain underlay, as the body's
            self.assertTrue(set(hatch) <= set(r["bodyFills"]))                        # the same pattern as the body's cut metal
            # the 'Cam lobe' dot is on the raised part when the lobe is up, the round part's radius being 50
            if r["v"] == "lift":
                self.assertGreater(math.hypot(r["lobeDot"][0] - r["camCentre"][0], r["lobeDot"][1] - r["camCentre"][1]), r["camR0"] + 1)
            self.assertEqual(r["spaceTop"], str(r["plBottom"]))
        self.assertGreater(fill["ball"], fill["seat"])                               # filling: pushed down off its seat
        self.assertAlmostEqual(lift_["ball"], lift_["seat"], delta=0.006)           # lifting: on its seat
        up = fill["face"] - lift_["face"]
        self.assertEqual(up, 16)
        self.assertEqual(fill["plTop"] - lift_["plTop"], up)                         # body, plunger and pushrod rise together
        self.assertEqual(fill["rodBottom"] - lift_["rodBottom"], up)
        self.assertEqual((fill["space"], fill["trapped"], fill["flow"]), (True, False, True))
        self.assertEqual((lift_["space"], lift_["trapped"], lift_["flow"]), (False, True, False))
        self.assertEqual(self.out["f7"]["capChanges"], 2)

    # ---- F8 Which valves are closed?
    def test_valves_closed_table_matches_the_count_for_both_positions(self):
        order = [1, 5, 3, 6, 2, 4]
        for r in self.out["f8"]["rows"]:
            extra = int(r["v"])
            self.assertEqual(r["at"], extra)
            want = [[str(c), now_text((-120 * k + extra) % 720, 332, 583), now_text((-120 * k + extra) % 720, 132, 383)] for k, c in enumerate(order)]
            self.assertEqual(r["table"], want)
        # the lesson's worked example, at "now": cylinder 5's intake closed 17 ago, cylinder 4's exhaust opens in 12, 6 in the overlap
        now = {row[0]: row for row in self.out["f8"]["rows"][0]["table"]}
        self.assertTrue(now["5"][1].startswith("closed 17° ago"))
        self.assertTrue(now["4"][2].endswith("opens in 12°"))
        self.assertEqual(now["6"][1:], ["open", "open"])
        self.assertEqual(self.out["f8"]["capChanges"], 2)
        self.assertEqual(self.out["f8"]["controls"], ["Now", "Crank turned 20° too far"])   # no one-turn-on control
        # the 20-degree state names what grows: each cylinder's position, with its meaning ('count' is not a label the lesson uses)
        cap20 = next(r["cap"] for r in self.out["f8"]["rows"] if r["v"] == "20")
        self.assertIn("every cylinder's position (crank degrees after its own TDC on the compression stroke) grows by 20", cap20)
        self.assertNotIn("count", " ".join(r["cap"] for r in self.out["f8"]["rows"]))

    def test_valves_closed_bars_are_each_row_shifted_120_degrees(self):
        bars, order = self.out["f8"]["bars"], [1, 5, 3, 6, 2, 4]
        self.assertEqual(self.out["f8"]["rowsOrder"], order)
        x = lambda d: 46 + (d + 300) * 272 / 600
        lengths = {"inBar": (332, 583), "exBar": (132, 383), "overlap": (332, 383)}
        for k, cyl in enumerate(order):
            for kind, (o, c) in lengths.items():
                mine = sorted(b for b in bars if b[0] == cyl and b[1] == kind)
                starts = [s for s in ((o + 120 * k) % 720 - 720 * j for j in (-1, 0, 1, 2)) if s < 300 and s + c - o > -300]
                self.assertEqual(sorted(b[2] for b in mine), sorted(starts), (cyl, kind))   # every period that reaches the window, and no other
                for _, _, a, b, bx, bw in mine:
                    self.assertEqual(b - a, c - o)                                    # 251, 251 and 51 crankshaft degrees
                    self.assertEqual((a - (o + 120 * k)) % 720, 0, (cyl, kind))     # cylinder k places on is 120 k behind
                    lo, hi = max(a, -300), min(b, 300)
                    self.assertAlmostEqual(bx, x(lo), delta=0.006)
                    self.assertAlmostEqual(bw, x(hi) - x(lo), delta=0.011)
                    self.assertTrue(46 - 0.01 <= bx and bx + bw <= 318 + 0.01)

    # ---- the shared valve geometry
    def test_the_copied_valve_geometry_gives_l07s_shapes(self):
        vg = self.out["vg"]
        self.assertTrue(vg["loaded"])
        self.assertTrue(all(vg["same"]) and len(vg["same"]) == 7, vg["same"])
        self.assertEqual(vg["heads"], [True, True])
        self.assertTrue(vg["VG"])
        self.assertTrue(vg["f1"])
        self.assertTrue(vg["f2"])
        drawn = [p for i, p in enumerate(vg["seat"]) if p not in vg["seat"][:i]]      # each shape is drawn twice (blank, then hatched)
        self.assertEqual(drawn, vg["seatWant"])

    # ---- every figure
    def test_every_drawn_figure_has_one_keyboard_list_of_only_the_parts_it_draws(self):
        names = {}
        for line in re.findall(r"^\s+(\w+): \[\"([^\"]+)\"", JS.read_text(encoding="utf-8"), re.M):
            names.setdefault(line[0], line[1])
        for state, k in self.out["keys"].items():
            self.assertEqual(k["count"], 1, state)
            self.assertEqual(k["summary"], SUMMARY, state)
            # a part is drawn if it has a shape, or a label whose dot marks it on the drawing (a point on a chart, the cam's round part)
            self.assertTrue(set(k["parts"]) <= set(k["shapes"]) | set(k["marked"]), (state, set(k["parts"]) - set(k["shapes"]) - set(k["marked"])))
            self.assertEqual(k["names"], [names[p] for p in k["parts"]], state)
            self.assertEqual(k["tabStops"], 1, state)
        for fid in DRAWN:
            self.assertIn(fid, self.out["keys"])

    def test_forbidden_words_and_numbers_and_shades_do_not_appear_in_what_is_rendered(self):
        texts = self.out["texts"]
        self.assertGreater(len(texts), 60)
        for text in texts:
            for pattern in FORBIDDEN:
                m = re.search(pattern, text, re.I)
                self.assertIsNone(m, (pattern, m and text[max(0, m.start() - 60):m.end() + 60]))
            for n in FORBIDDEN_NUMBERS:
                self.assertFalse(has_number(text, n), (n, text[:200]))
            # the parts lists' and hovers' words are drawn-figure words: no shades
            m = re.search(SHADES, text, re.I)
            self.assertIsNone(m, m and text[max(0, m.start() - 60):m.end() + 60])
        # Q46: no other engine speed and no speed ratio beyond twice
        spring = [t for t in texts if "spring gives" in t]
        self.assertTrue(spring)
        for t in spring:
            self.assertNotRegex(t, r"1\.5 times|three times|half as fast|stiffer")

    def test_readouts_are_slider_positions(self):
        # The readouts left out of the number check: they show the slider's own position, every degree or half millimetre in turn,
        # so a number in them is never singled out (spec F1, F2). Recomputed above: these are exactly those positions.
        self.assertEqual({r["cam"] for r in self.out["f1"]["rows"]}, {f"Camshaft: {v}°" for v in range(361)})
        self.assertEqual({r["rise"] for r in self.out["f2"]["rows"]}, {f"Lifter rise: {mm(v / 2)} mm" for v in range(17)})

    def test_measured_text_sizes_overlaps_and_tap_targets_at_desktop_and_phone_widths(self):
        self.assertLessEqual(self.phone["width"], 375)
        for name, m in (("1280", self.out["measure"]), ("375", self.phone["measure"])):
            self.assertEqual(m["counted"], {"cam-lift": 361, "rocker-lever": 17, "spring-speed": 2, "timing-circle": 2, "two-lobes": 1080,
                                            "lash-lift": 2, "hydraulic-lifter": 2, "valves-closed": 2}, name)
            self.assertEqual(m["problems"], [], name)


if __name__ == "__main__":
    unittest.main()
