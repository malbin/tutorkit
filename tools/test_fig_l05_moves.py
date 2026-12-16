"""The two one-press moves in the Lesson 5 drawings: "Fold the second turn onto the first" (fold-turns) and "Line them up"
(the stroke chart), checked against arithmetic done here, independently of the figure code (claims FIG-L05-C15 and C16).

With a browser on this machine, the lesson page is built into a temporary folder and each move is pressed the way a reader
would press it, with the clock slowed so the drawing can be read at many moments of the move:

- fold-turns: the six marks stand at 0, 120, ..., 600 degrees of a 720 degree strip, in the firing order 1-5-3-6-2-4, each
  120 degrees after the one before; during the move the second turn only moves down and then to the left, never past one
  turn; at the end it lies one turn (360 degrees) to the left, under the first, and the marks stand in three columns,
  1 over 6, 5 over 2, 3 over 4, each column 360 degrees apart and in one outline style per pair, never in a stroke color. No two labels overlap at any moment.
- Line them up: the button is there only once every row is uncovered. At every sampled moment each row's copy fills the
  same 720 degree window, its strokes are the ones the cylinder is on at that point of its own cycle, shifted to the left
  by how far the bar has moved (a stroke leaving the left end comes back in at the right with its own name), the slide
  never goes past the row's firing delay, and at the end every bar has moved left by exactly its firing delay
  (120 degrees per place) and is cylinder 1's. Before the move, the row's own TDC on the compression stroke stood that far
  after now: the lesson's rule "X degrees after cylinder 1 is X degrees before its own TDC on the compression stroke".

Each move hides its button while it plays, leaves its sentence, brings the button back and leaves nothing on the drawing;
with reduced motion the end state shows, then clears. Without Edge, Chrome or Chromium the browser tests are skipped."""
import html
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_site
import study
import test_practice

DOMAIN = "engine-mechanics"
COURSE = Path(study.__file__).resolve().parent.parent / "courses" / DOMAIN
ORDER = [1, 5, 3, 6, 2, 4]                      # TM 9-8000's six (claim FIG-L05-C14)
STROKES = ["intake", "compression", "power", "exhaust"]
PARTNER = {1: 6, 5: 2, 3: 4}

FOLD_SAID = ("The second turn slid under the first, and 1 and 6, 5 and 2, 3 and 4 landed together: each pair reaches TDC "
             "at the same crankshaft position, one turn (360°) apart. So when one of a pair is at TDC on its compression stroke, "
             "the other is at TDC on its exhaust stroke, and an in-line six needs its throws to point only three ways, two "
             "throws each way.")
LINE_SAID = ("Each bar moved left by its firing delay, 120° for each place after cylinder 1, until it matched cylinder 1's: "
             "every cylinder runs the same cycle, only later. A bar that had to move X degrees had its own TDC on the "
             "compression stroke X degrees after now, so at now that cylinder was X degrees before it. 600° before is the "
             "same as 120° after, because a whole cycle is 720°.")


def stroke_at(k, d, slid):
    """The stroke shown at window point d (0 to 720, 360 = now) by the row at place k after a slide of `slid` degrees:
    the cylinder's own cycle angle there is d + slid - 120 k, counted from its TDC at the end of the exhaust stroke."""
    return STROKES[int(((d + slid - 120 * k) % 720) // 180)]


COLLECT = r"""<script>
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
// a slowed clock: the moves read performance.now(), so the drawing can be sampled many times while it moves
{ const pn = performance.now.bind(performance); let base = pn(), vt = base; window.__rate = 1;
  performance.now = () => { const n = pn(); vt += (n - base) * window.__rate; base = n; return vt; }; }
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS };
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (ok, max = 30000) => { const t = performance.now(); while (!ok() && performance.now() - t < max) await wait(40); return ok(); };
  const shown = n => { for (let e = n; e && e.nodeType === 1; e = e.parentNode) { const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return false; } return true; };
  const btnState = b => ({ opacity: b.style.opacity, events: b.style.pointerEvents, disabled: b.getAttribute("aria-disabled"),
    focused: document.activeElement === b, visible: b.checkVisibility(), text: b.textContent.trim() });
  // what a reader sees: every shown element with no child elements, where it is relative to the drawing, its text and its
  // colors (compared in Python to a tenth of a pixel, so a fractional scroll position does not count)
  const drawn = root => { const o = root.getBoundingClientRect();
    return [...root.querySelectorAll("*")].filter(n => !n.children.length && shown(n)).map(n => { const cs = getComputedStyle(n), r = n.getBoundingClientRect();
      return [[n.tagName, n.textContent, cs.fill, cs.stroke, cs.strokeWidth, cs.backgroundColor, cs.color].join("|"), r.left - o.left, r.top - o.top, r.width, r.height]; }); };
  const rect = n => { const r = n.getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom, s: n.textContent }; };
  async function press(f, b, sample, said) {
    const state = f.querySelector('[data-r="state"]'), layer = f.querySelector(".fig-move");
    b.focus(); b.click();
    const r = { during: btnState(b), samples: [] };
    window.__rate = 0.25;
    while (!state.textContent.startsWith(said)) { r.samples.push(sample()); await wait(80); }
    window.__rate = 1;
    r.said = state.textContent; r.atEnd = sample(); r.layerAtEnd = shown(layer);
    await until(() => b.getAttribute("aria-disabled") === "false");
    r.after = btnState(b); r.layerAfter = shown(layer); r.stateAfter = state.textContent;
    return r;
  }
  { const res = out;
    // ---- fold-turns
    { const f = fig("fold-turns"), b = f.querySelector('[data-m="fold"]');
      const svg = f.querySelector("svg"), vb = svg.viewBox.baseVal;
      const marks = half => [...f.querySelectorAll(`[data-half="${half}"] [data-cyl]`)].map(g => { const c = g.querySelector("circle");
        return { cyl: +g.dataset.cyl, deg: +g.dataset.deg, cx: +c.getAttribute("cx"), cy: +c.getAttribute("cy"), stroke: c.style.stroke, dash: c.style.strokeDasharray }; });
      res.fold = { first: marks("first"), second: marks("second"), scale: svg.getBoundingClientRect().width / vb.width,
        sizes: [...f.querySelectorAll("svg text")].map(t => +t.getAttribute("font-size")),
        strip: [...f.querySelectorAll('[data-half="first"] > rect, [data-half="second"] > rect')].map(r => [+r.getAttribute("x"), +r.getAttribute("width")]) };
      const sample = () => { const c = f.querySelector('[data-half="copy"]');
        return { dx: +c.dataset.dx, dy: +c.dataset.dy, marks: marks("copy"), top: marks("first"), secondShown: shown(f.querySelector('[data-half="second"]')),
          texts: [...f.querySelectorAll("svg text")].filter(shown).map(rect), view: rect(svg) }; };
      const before = drawn(svg);
      res.fold.move = await press(f, b, sample, "The second turn");
      res.fold.drawn = [before, drawn(svg)];
    }
    // ---- stroke chart: Line them up
    { const f = fig("stroke-chart"), lineBox = f.querySelector(".l5-line"), b = lineBox.querySelector("button");
      res.line = { shownBefore: [] };
      const heads = () => [...f.querySelectorAll(".l5-head button")];
      res.line.shownBefore.push(shown(lineBox));
      while (heads().length) { heads()[0].click(); await wait(30); res.line.shownBefore.push([heads().length, shown(lineBox)]); }
      // the readings in the six rows before the move (where each row's TDC on the compression stroke stands)
      res.line.tdc = [...f.querySelectorAll(".l5-row .l5-bar")].map(bar => {
        const segs = [...bar.querySelectorAll(".l5-seg")].map(s => ({ name: s.textContent, l: parseFloat(s.style.left) * 7.2, w: parseFloat(s.style.width) * 7.2 }));
        const c = segs.find(s => s.name === "Compression" && s.l + s.w < 720 - 1e-6) || segs.find(s => s.name === "Compression");
        return c.l + c.w; });
      const sample = () => ({ rows: [...f.querySelectorAll(".fig-move .l5-bar")].map(bar => ({ k: +bar.dataset.k, slid: +bar.dataset.slid,
          segs: [...bar.querySelectorAll(".l5-seg")].map(s => ({ s: +s.dataset.s, e: +s.dataset.e, stroke: s.dataset.stroke, name: s.textContent })),
          box: rect(bar), covered: !!bar.querySelector(".l5-covered") })),
        reads: [...f.querySelectorAll(".fig-move .l5-ovread")].map(rect),
        heads: [...f.querySelectorAll(".l5-head strong, .l5-order")].filter(shown).map(rect),
        bars: [...f.querySelectorAll(".l5-row > .l5-bar")].map(rect) });
      const before = drawn(f.querySelector(".l5-rows"));
      res.line.move = await press(f, b, sample, "Each bar moved");
      res.line.drawn = [before, drawn(f.querySelector(".l5-rows"))];
    }
  }
  // ---- reduced motion: the end state at once, then cleared
  { const mm = window.matchMedia;
    window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
    const f = fig("fold-turns"), b = f.querySelector('[data-m="fold"]');
    b.click(); await wait(100);
    const c = f.querySelector('[data-half="copy"]');
    out.foldStill = { dx: +c.dataset.dx, dy: +c.dataset.dy, layer: shown(f.querySelector(".fig-move")) };
    await until(() => b.getAttribute("aria-disabled") === "false");
    out.foldStill.layerAfter = shown(f.querySelector(".fig-move"));
    const g = fig("stroke-chart"), lb = g.querySelector('[data-m="line"]');
    lb.click(); await wait(100);
    out.lineStill = { slid: [...g.querySelectorAll(".fig-move .l5-bar")].map(x => +x.dataset.slid), layer: shown(g.querySelector(".fig-move")) };
    await until(() => lb.getAttribute("aria-disabled") === "false");
    out.lineStill.layerAfter = shown(g.querySelector(".fig-move"));
    // moving the pointer during the move ends it
    window.matchMedia = mm;
    lb.click(); await wait(400);
    const mid = shown(g.querySelector(".fig-move")), sl = g.querySelector(".l5-slide input");
    sl.value = 300; sl.dispatchEvent(new Event("input", { bubbles: true }));
    out.lineStop = { mid, layer: shown(g.querySelector(".fig-move")), button: lb.getAttribute("aria-disabled") };
  }
  out.width = innerWidth;
  parent.postMessage(JSON.stringify(out), "*");
}, 800));
</script>"""


FRAMES = """<!doctype html><html><body style="margin:0">
<iframe src="run.html" width="1280" height="900" style="border:0"></iframe><iframe src="run.html" width="390" height="900" style="border:0"></iframe>
<script>
const got = [];
addEventListener("message", e => { got.push(JSON.parse(e.data)); if (got.length === 2) {
  const pre = document.createElement("pre"); pre.id = "l5moves"; pre.textContent = JSON.stringify(got); document.body.appendChild(pre); } });
</script></body></html>"""


def overlaps(a, b, pad=0.5):
    return a["l"] < b["r"] - pad and b["l"] < a["r"] - pad and a["t"] < b["b"] - pad and b["t"] < a["b"] - pad


class Records(unittest.TestCase):
    def test_each_move_has_its_claim(self):
        claims = {c["id"]: c for c in json.loads((COURSE / "claims" / "FIG-L05.json").read_text(encoding="utf-8"))["claims"]}
        self.assertIn("'Fold the second turn onto the first' button", claims["FIG-L05-C15"]["where"])
        self.assertIn("'Line them up' button", claims["FIG-L05-C16"]["where"])

    def test_the_looks_name_the_buttons_and_the_new_figure_is_placed(self):
        figs = {f["id"]: f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                for f in s["figures"]}
        self.assertIn("Fold the second turn onto the first", figs["fold-turns"]["look"])
        self.assertIn("Line them up", figs["stroke-chart"]["look"])
        self.assertIn("example", figs["fold-turns"]["about"])
        lesson = (COURSE / "lessons" / "L05.md").read_text(encoding="utf-8")
        page = (COURSE / "pages" / "L05.html").read_text(encoding="utf-8")
        self.assertIn(figs["fold-turns"]["after_text"], lesson)
        self.assertIn(f'{figs["fold-turns"]["after_text"]}', page)
        self.assertIn('<figure-slot id="fold-turns"></figure-slot>', page)

    def test_the_moves_give_away_no_bank_item(self):
        code = (COURSE / "visuals" / "l05-figures.js").read_text(encoding="utf-8")
        new = code[code.index("Line them up (one press"):code.index('K.register("cylinder-layouts"')]
        for s in ("1-4-2-6-3-5", "1-8-4-3-6-5-7-2", "130", "150", "twelve", "V-type", "dead", "misfir", "5 and 8"):
            self.assertNotIn(s, new + FOLD_SAID + LINE_SAID, s)


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class Moves(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L05") if p.stem == "L05")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            (Path(t) / "run.html").write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            # a browser window cannot be as narrow as a phone, so the page runs in two frames side by side, one per width
            f = Path(t) / "frames.html"
            f.write_text(FRAMES, encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1720,960",
                                      "--virtual-time-budget=600000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=400, encoding="utf-8")
        found = re.search(r'<pre id="l5moves">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = {str(o["width"]): o for o in json.loads(html.unescape(found.group(1)))}
        if sorted(cls.out) != ["1280", "390"]:
            raise AssertionError(f"expected reports at 1280 and 390 px, got {sorted(cls.out)}")
        cls.widths = [cls.out["1280"], cls.out["390"]]

    def test_no_errors_while_pressing_the_buttons(self):
        for res in self.widths:
            self.assertEqual(res["errors"], [])

    def check_same(self, drawn):
        """The drawing after the move is the drawing before it: the same elements, text and colors, in the same places."""
        before, after = drawn
        self.assertEqual([d[0] for d in after], [d[0] for d in before])
        for a, b in zip(after, before):
            for x, y in zip(a[1:], b[1:]):
                self.assertAlmostEqual(x, y, delta=0.1, msg=a[0])

    def check_button(self, r, text):
        d, a = r["during"], r["after"]
        self.assertEqual((d["opacity"], d["events"], d["disabled"], d["focused"]), ("0", "none", "true", True), text)
        self.assertEqual((a["opacity"], a["events"], a["disabled"], a["visible"], a["text"]), ("", "", "false", True, text))
        self.assertTrue(r["layerAtEnd"], text)
        self.assertFalse(r["layerAfter"], text)
        self.assertEqual(r["stateAfter"], r["said"], text)                                    # the sentence stays

    # ---- fold-turns
    def test_the_marks_are_the_firing_order_120_degrees_apart(self):
        for res in self.widths:
            fold = res["fold"]
            marks = fold["first"] + fold["second"]
            self.assertEqual([m["cyl"] for m in marks], ORDER)
            self.assertEqual([m["deg"] for m in marks], [0, 120, 240, 360, 480, 600])
            (x0, w0), (x1, w1) = fold["strip"]
            self.assertAlmostEqual(w0, w1, places=6)                                            # two equal turns
            self.assertAlmostEqual(x0 + w0, x1, places=6)                                       # end to end
            for m in marks:                                                                     # the drawn place is the angle
                self.assertAlmostEqual(m["cx"], x0 + 2 * w0 * m["deg"] / 720, places=6, msg=m)
                self.assertEqual(m["cy"], marks[0]["cy"])

    def test_the_second_turn_folds_onto_the_first_in_three_pairs(self):
        for res in self.widths:
            fold, mv = res["fold"], res["fold"]["move"]
            turn = fold["strip"][0][1]
            self.assertGreater(len(mv["samples"]), 10)
            last_dx = 0
            for s in mv["samples"] + [mv["atEnd"]]:
                self.assertFalse(s["secondShown"])                                              # only the moving copy is drawn
                self.assertLessEqual(-s["dx"], turn + 1e-6)                                     # never past one turn
                self.assertLessEqual(s["dx"], last_dx + 1e-6)                                   # only ever to the left
                last_dx = s["dx"]
                if s["dx"] < 0:
                    self.assertGreater(s["dy"], 0)                                              # down first, then across
            end = mv["atEnd"]
            self.assertAlmostEqual(-end["dx"], turn, places=3)                                  # one turn: 360 degrees
            top = {m["cyl"]: m for m in end["top"]}
            for m in end["marks"]:
                partner = next(c for c, p in PARTNER.items() if p == m["cyl"])
                self.assertAlmostEqual(m["cx"] + end["dx"], top[partner]["cx"], places=3, msg=m)  # lands under its partner
                self.assertEqual(m["deg"] - top[partner]["deg"], 360)                           # one turn apart
                self.assertTrue(m["dash"] and m["dash"] == top[partner]["dash"], m)             # one outline style per pair
                self.assertEqual(m["stroke"], "var(--ink)", m)                                  # never a stroke color
            self.assertEqual(len({m["dash"] for m in end["marks"]}), 3)
            self.assertEqual(mv["said"], FOLD_SAID)
            self.check_button(mv, "Fold the second turn onto the first")
            self.check_same(fold["drawn"])

    def test_nothing_overlaps_in_the_fold_and_it_reads_on_a_phone(self):
        for res in self.widths:
            for s in res["fold"]["move"]["samples"] + [res["fold"]["move"]["atEnd"]]:
                texts = s["texts"]
                for i, a in enumerate(texts):
                    self.assertTrue(s["view"]["l"] - 0.5 <= a["l"] and a["r"] <= s["view"]["r"] + 0.5, a)
                    for b in texts[i + 1:]:
                        self.assertFalse(overlaps(a, b), (a, b))
        phone = self.out["390"]["fold"]
        self.assertGreaterEqual(min(phone["sizes"]) * phone["scale"], 12)

    def test_with_reduced_motion_the_fold_shows_the_end_then_clears(self):
        s = self.widths[0]["foldStill"]
        self.assertTrue(s["layer"])
        self.assertLess(s["dx"], 0)
        self.assertGreater(s["dy"], 0)
        self.assertFalse(s["layerAfter"])

    # ---- stroke chart: Line them up
    def test_the_button_comes_only_once_every_row_is_uncovered(self):
        for res in self.widths:
            seen = res["line"]["shownBefore"]
            self.assertFalse(seen[0])
            for left, shown in seen[1:]:
                self.assertEqual(shown, left == 0)

    def test_before_the_move_each_tdc_stands_its_firing_delay_after_now(self):
        for res in self.widths:
            for k, end in enumerate(res["line"]["tdc"]):
                self.assertAlmostEqual(end, 360 + 120 * k if 360 + 120 * k <= 720 else 120 * k - 360, places=3, msg=k)

    def test_every_moment_of_the_move_shows_the_right_strokes(self):
        for res in self.widths:
            mv = res["line"]["move"]
            self.assertGreater(len(mv["samples"]), 10)
            for s in mv["samples"] + [mv["atEnd"]]:
                self.assertEqual([r["k"] for r in s["rows"]], list(range(6)))
                for r in s["rows"]:
                    k, slid = r["k"], r["slid"]
                    self.assertFalse(r["covered"])
                    self.assertTrue(-1e-9 <= slid <= 120 * k + 1e-9, (k, slid))                 # left, never past its delay
                    segs = r["segs"]
                    self.assertAlmostEqual(segs[0]["s"], 0, places=6)                           # fills the 720 degree window
                    self.assertAlmostEqual(segs[-1]["e"], 720, places=6)
                    for a, b in zip(segs, segs[1:]):
                        self.assertAlmostEqual(a["e"], b["s"], places=6)
                    for g in segs:
                        mid = (g["s"] + g["e"]) / 2
                        self.assertEqual(g["stroke"], stroke_at(k, mid, slid), (k, slid, g))
                        self.assertEqual(g["name"], g["stroke"].capitalize())                   # labelled with its own name
                        self.assertLessEqual(g["e"] - g["s"], 180 + 1e-6)
                    for a, b in zip(segs, segs[1:]):                                            # cut only where the stroke changes
                        if a["stroke"] == b["stroke"]:
                            self.fail((k, slid, a, b))

    def test_at_the_end_every_bar_is_cylinder_1s(self):
        for res in self.widths:
            end = res["line"]["move"]["atEnd"]["rows"]
            for r in end:
                self.assertAlmostEqual(r["slid"], 120 * r["k"], places=6)                     # its firing delay
                self.assertEqual([(round(g["s"], 3), round(g["e"], 3), g["stroke"]) for g in r["segs"]],
                                 [(0.0, 180.0, "intake"), (180.0, 360.0, "compression"), (360.0, 540.0, "power"), (540.0, 720.0, "exhaust")])
            mv = res["line"]["move"]
            self.assertEqual(mv["said"], LINE_SAID)
            self.check_button(mv, "Line them up")
            self.check_same(res["line"]["drawn"])

    def test_the_copies_lie_on_the_bars_and_cover_no_heading(self):
        for res in self.widths:
            mv = res["line"]["move"]
            for s in mv["samples"] + [mv["atEnd"]]:
                for r, bar in zip(s["rows"], s["bars"]):
                    for k in ("l", "r", "t", "b"):
                        self.assertAlmostEqual(r["box"][k], bar[k], delta=0.6)
                items = [r["box"] for r in s["rows"]] + s["reads"]
                for i, a in enumerate(items):
                    for b in items[i + 1:]:
                        self.assertFalse(overlaps(a, b), (a, b))
                    for h in s["heads"]:
                        self.assertFalse(overlaps(a, h), (a, h))

    def test_with_reduced_motion_the_line_up_shows_the_end_then_clears(self):
        s = self.widths[0]["lineStill"]
        self.assertTrue(s["layer"])
        self.assertEqual(s["slid"], [120 * k for k in range(6)])
        self.assertFalse(s["layerAfter"])

    def test_moving_the_pointer_ends_the_line_up(self):
        s = self.widths[0]["lineStop"]
        self.assertTrue(s["mid"])
        self.assertFalse(s["layer"])
        self.assertEqual(s["button"], "false")


if __name__ == "__main__":
    unittest.main()
