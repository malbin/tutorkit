"""The one-press moves in the Lesson 2 drawings: "Count the compression ratio" (cylinder-volumes), "Lay the radius on the
stroke" (crank-end-on) and "Lay one rectangle on the other" (equal-displacement).

With a browser on this machine, the lesson page is built into a temporary folder and each move is pressed the way a reader
would press it. The end positions of the drawn copies are compared with arithmetic done here from the drawing's own
dimensions, independently of the figure code: five clearance volumes fill the space from the head to BDC with no gap and
no overlap; two crank radii cover the 2r dimension exactly, from two different crank positions. Each move must hide its
button while it plays (keeping its place and the keyboard focus), leave its sentence, bring the button back, and leave
nothing on the drawing. A names practice started during the count ends the count cleanly. Without Edge, Chrome or Chromium
the browser tests are skipped."""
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

# The drawing's dimensions (l02-figures.js): cylinder-volumes head, TDC and BDC heights; crank-end-on center, crank radius
# and the x of the 2r dimension.
HEADY, TDC, BDC = 34, 74, 234
O_Y, R, SX = 124, 62, 356
COUNT_SAID = ("The clearance volume fits five times into the whole space, so this drawing's compression ratio is 5:1. "
              "A real diesel's is usually between 12 and 24.")
LAY_SAID = "The crank radius fits exactly twice between the top and the bottom: stroke = 2r."
RECT_SAID = ("Turned a quarter turn, the long-stroke rectangle covers the short-stroke one exactly: the same area, so the "
             "same gas force × lever arm.")

COLLECT = r"""<script>
// A headless browser on virtual time draws no animation frames; a frame every 16 ms of its time stands in for them.
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS };
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (ok, max = 15000) => { const t = performance.now(); while (!ok() && performance.now() - t < max) await wait(40); return ok(); };
  const set = (input, v) => { input.value = v; input.dispatchEvent(new Event("input", { bubbles: true })); };
  const btnState = b => ({ opacity: b.style.opacity, events: b.style.pointerEvents, disabled: b.getAttribute("aria-disabled"),
    focused: document.activeElement === b, visible: b.checkVisibility(), text: b.textContent.trim() });
  // drawn: no display: none on it or above it (checkVisibility() reports an svg <g> under display: none as visible)
  const shown = n => { for (let e = n; e && e.nodeType === 1; e = e.parentNode) { const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return false; } return true; };
  // what the drawing shows: every drawn shape and text, with its place (to compare before and after a move)
  const drawn = f => [...f.querySelectorAll(".fig-engine svg *")].filter(n => !n.children.length && shown(n))
    .map(n => n.tagName + [...n.attributes].filter(a => a.name !== "class").map(a => a.name + "=" + a.value).join(" ") + n.textContent).join("\n");
  // One press and the whole move: the button just after the press, the drawing as it starts to fade (the end of the hold,
  // when the move is surely complete), then the button and the drawing once it is over.
  async function press(f, sel, read) {
    const b = f.querySelector(sel), state = f.querySelector('[data-r="state"]'), before = state.textContent;
    b.focus(); b.click();
    const r = { during: btnState(b), before };
    const layer = f.querySelector(".fig-move");
    const done = await until(() => parseFloat(layer.style.opacity) < 1);
    r.said = state.textContent; r.atEnd = done && read();
    r.layerAtEnd = [...f.querySelectorAll(".fig-move")].some(shown);
    await until(() => b.getAttribute("aria-disabled") === "false");
    r.after = btnState(b);
    r.layerAfter = [...f.querySelectorAll(".fig-move")].some(shown);
    r.stateAfter = state.textContent;
    return r;
  }
  // ---- cylinder-volumes: where each copy of the clearance volume ends, and the number shown on it
  { const f = fig("cylinder-volumes");
    const read = () => [...f.querySelectorAll(".fig-move > g")].map(g => {
      const rect = g.querySelector("rect"), m = /translate\(\s*([-\d.]+)[ ,]+([-\d.]+)\)/.exec(g.getAttribute("transform"));
      return { y: +m[2] + +rect.getAttribute("y"), h: +rect.getAttribute("height"), x: +rect.getAttribute("x"), w: +rect.getAttribute("width"),
        n: g.querySelector("text").textContent, shown: shown(g), nShown: shown(g.querySelector("text")) };
    });
    const vc = f.querySelector('[data-part="vc"][role="img"] rect, g[data-part="vc"]:not([aria-hidden]) rect');
    out.vcRect = vc && { x: +vc.getAttribute("x"), y: +vc.getAttribute("y"), w: +vc.getAttribute("width"), h: +vc.getAttribute("height") };
    out.bdcY = +f.querySelector('g[data-part="bdcPiston"][role="img"] rect').getAttribute("y");
    out.headY = +f.querySelector('g[data-part="head"][role="img"] rect').getAttribute("height") + 10;
    const before = drawn(f);
    out.count = await press(f, '[data-a="count"]', read);
    out.count.sameAfter = drawn(f) === before;
    // a names practice started during the count ends it cleanly; the button is out of sight during the practice
    const b = f.querySelector('[data-a="count"]');
    b.click(); await wait(600);
    const midCopies = [...f.querySelectorAll(".fig-move > g")].filter(shown).length;
    document.querySelector('[data-np-figure="cylinder-volumes"]').click();
    await wait(50);
    const block = f.closest(".fig-block"), panel = block.querySelector(".np-panel");
    out.np = { midCopies, layer: [...f.querySelectorAll(".fig-move")].some(shown), button: btnState(b), prompt: panel.querySelector(".np-prompt").textContent };
    await wait(4000);                                     // longer than the count would have taken
    out.np.layerLater = [...f.querySelectorAll(".fig-move")].some(shown);
    out.np.buttonLater = btnState(b);
    const leave = [...block.querySelectorAll(".np-btns button")].find(x => x.textContent.startsWith("Leave practice"));
    if (leave) leave.click();
    await wait(50);
    out.np.buttonAfter = btnState(b);
    // with reduced motion: the end state at once, then cleared
    const mm = window.matchMedia;
    window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
    b.click();
    await wait(100);
    out.still = { copies: read(), layer: [...f.querySelectorAll(".fig-move")].some(shown) };
    await until(() => b.getAttribute("aria-disabled") === "false");
    out.still.layerAfter = [...f.querySelectorAll(".fig-move")].some(shown);
    window.matchMedia = mm;
  }
  // ---- crank-end-on: where the two copies of r end, from two crank positions; turning the crank during the move
  { const f = fig("crank-end-on"), slider = f.querySelector('input[data-a="th"]');
    const read = () => [...f.querySelectorAll(".fig-move > g")].map(g => {
      const l = g.querySelector("line"), a = k => +l.getAttribute(k);
      return { x1: a("x1"), y1: a("y1"), x2: a("x2"), y2: a("y2"), shown: shown(g) };
    });
    const dim = f.querySelector('[data-part="stroke"] line');
    out.dim = { x: +dim.getAttribute("x1") };
    out.lay = {};
    for (const th of [30, 150]) {
      set(slider, th);
      const before = drawn(f);
      const r = await press(f, '[data-m="lay"]', read);
      r.label = (() => { const t = f.querySelector('text[data-part="stroke"]'); return t.textContent; })();
      r.sameAfter = drawn(f) === before;
      out.lay[th] = r;
    }
    const b = f.querySelector('[data-m="lay"]');
    b.click(); await wait(500);
    const mid = [...f.querySelectorAll(".fig-move")].some(shown);
    set(slider, 90);
    out.turned = { mid, layer: [...f.querySelectorAll(".fig-move")].some(shown), button: btnState(b),
      th: f.querySelector('[data-r="th"]').textContent };
  }
  // ---- equal-displacement: the rectangle ends on the short-stroke one, turned a quarter turn
  { const f = fig("equal-displacement");
    const read = () => { const g = f.querySelector(".fig-move"); return { transform: g.getAttribute("transform"), w: +g.getAttribute("width"), h: +g.getAttribute("height"),
      x: +g.getAttribute("x"), y: +g.getAttribute("y") }; };
    out.rects = [...f.querySelectorAll('g[data-part="area"]:not([aria-hidden]) rect')].map(r => ({ x: +r.getAttribute("x"), y: +r.getAttribute("y"), w: +r.getAttribute("width"), h: +r.getAttribute("height") }));
    out.rect = await press(f, '[data-a="lay"]', read);
  }
  const pre = document.createElement("pre"); pre.id = "l2result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""


class Records(unittest.TestCase):
    def test_each_move_has_its_claim(self):
        claims = json.loads((COURSE / "claims" / "FIG-L02.json").read_text(encoding="utf-8"))["claims"]
        where = " ".join(c["where"] for c in claims)
        for words in ("cylinder-volumes (HEADY, TDC, BDC", "crank-end-on (the 'lay' button", "equal-displacement"):
            self.assertIn(words, where)

    def test_the_looks_name_the_buttons(self):
        figs = {f["id"]: f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                for f in s["figures"]}
        self.assertIn("Count the compression ratio", figs["cylinder-volumes"]["look"])
        self.assertIn("Lay the radius on the stroke", figs["crank-end-on"]["look"])


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class Moves(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L02") if p.stem == "L02")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                                      "--virtual-time-budget=120000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=240, encoding="utf-8")
        found = re.search(r'<pre id="l2result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))

    def test_no_errors_while_pressing_the_buttons(self):
        self.assertEqual(self.out["errors"], [])

    def check_button(self, r, text):
        d, a = r["during"], r["after"]
        self.assertEqual((d["opacity"], d["events"], d["disabled"], d["focused"]), ("0", "none", "true", True), text)   # out of sight, keeps the focus
        self.assertEqual((a["opacity"], a["events"], a["disabled"], a["visible"], a["text"]), ("", "", "false", True, text))
        self.assertTrue(r["layerAtEnd"], text)
        self.assertFalse(r["layerAfter"], text)                                               # nothing left on the drawing

    # ---- the count
    def test_the_count_ends_at_five_and_the_copies_exactly_fill_the_space(self):
        self.assertEqual((BDC - HEADY) / (TDC - HEADY), 5)
        self.assertEqual((self.out["headY"], self.out["vcRect"]["y"] + self.out["vcRect"]["h"], self.out["bdcY"]), (HEADY, TDC, BDC))   # as drawn
        r = self.out["count"]
        self.assertEqual(r["said"], COUNT_SAID)
        self.assertEqual(r["stateAfter"], COUNT_SAID)                                         # the sentence stays
        copies = r["atEnd"]
        self.assertEqual([c["n"] for c in copies], ["1", "2", "3", "4", "5"])
        self.assertTrue(all(c["shown"] and c["nShown"] for c in copies))
        vc = self.out["vcRect"]
        self.assertEqual((copies[0]["x"], copies[0]["y"], copies[0]["w"], copies[0]["h"]), (vc["x"], vc["y"], vc["w"], vc["h"]))   # copy 1 is the clearance volume
        top = HEADY
        for c in copies:                                                                      # one after another, no gap, no overlap
            self.assertAlmostEqual(c["y"], top, places=2)
            self.assertEqual((c["x"], c["w"], c["h"]), (vc["x"], vc["w"], TDC - HEADY))
            top = c["y"] + c["h"]
        self.assertAlmostEqual(top, BDC, places=2)

    def test_the_count_button_goes_and_comes_back(self):
        self.check_button(self.out["count"], "Count the compression ratio")
        self.assertTrue(self.out["count"]["sameAfter"])

    def test_a_names_practice_during_the_count_ends_it_cleanly(self):
        np_ = self.out["np"]
        self.assertGreater(np_["midCopies"], 0)                                               # it was under way
        self.assertFalse(np_["layer"])
        self.assertFalse(np_["button"]["visible"])
        self.assertEqual(np_["button"]["disabled"], "false")
        self.assertTrue(np_["prompt"].strip())
        self.assertFalse(np_["layerLater"])                                                   # and does not come back by itself
        self.assertEqual((np_["buttonAfter"]["visible"], np_["buttonAfter"]["opacity"], np_["buttonAfter"]["disabled"]), (True, "", "false"))

    def test_with_reduced_motion_the_count_shows_the_end_then_clears(self):
        s = self.out["still"]
        self.assertTrue(s["layer"])
        self.assertEqual([c["n"] for c in s["copies"] if c["shown"] and c["nShown"]], ["1", "2", "3", "4", "5"])
        self.assertAlmostEqual(s["copies"][-1]["y"] + s["copies"][-1]["h"], BDC, places=2)
        self.assertFalse(s["layerAfter"])

    # ---- the radius on the stroke
    def test_two_radii_exactly_cover_the_stroke_from_two_crank_positions(self):
        self.assertEqual(self.out["dim"]["x"], SX)
        for th in ("30", "150"):
            r = self.out["lay"][th]
            self.assertEqual(r["said"], LAY_SAID, th)
            lower, upper = r["atEnd"]
            spans = []
            for c in (lower, upper):
                self.assertTrue(c["shown"], th)
                self.assertAlmostEqual(c["x1"], SX, places=1); self.assertAlmostEqual(c["x2"], SX, places=1)
                self.assertAlmostEqual(abs(c["y2"] - c["y1"]), R, places=1)                  # each copy is r long
                spans.append(sorted((c["y1"], c["y2"])))
            self.assertAlmostEqual(spans[0][0], O_Y, places=1); self.assertAlmostEqual(spans[0][1], O_Y + R, places=1)   # lower half
            self.assertAlmostEqual(spans[1][0], O_Y - R, places=1); self.assertAlmostEqual(spans[1][1], O_Y, places=1)   # upper half
            self.assertEqual(r["label"], "2r = stroke")

    def test_the_lay_button_goes_and_comes_back(self):
        for th in ("30", "150"):
            self.check_button(self.out["lay"][th], "Lay the radius on the stroke")
            self.assertTrue(self.out["lay"][th]["sameAfter"], th)

    def test_turning_the_crank_during_the_move_ends_it(self):
        t = self.out["turned"]
        self.assertTrue(t["mid"])
        self.assertFalse(t["layer"])
        self.assertEqual((t["button"]["opacity"], t["button"]["disabled"], t["button"]["visible"]), ("", "false", True))
        self.assertEqual(t["th"], "90°")

    # ---- the rectangles
    def test_the_rectangle_ends_turned_on_the_other(self):
        long_, short = self.out["rects"]
        r = self.out["rect"]
        self.assertEqual(r["said"], RECT_SAID)
        m = re.fullmatch(r"translate\(([-\d.]+) ([-\d.]+)\) rotate\(([-\d.]+)\)", r["atEnd"]["transform"])
        cx, cy, turn = map(float, m.groups())
        self.assertEqual(turn, 90)
        self.assertAlmostEqual(cx, short["x"] + short["w"] / 2, places=1)
        self.assertAlmostEqual(cy, short["y"] + short["h"] / 2, places=1)
        self.assertEqual((r["atEnd"]["w"], r["atEnd"]["h"]), (long_["w"], long_["h"]))
        self.assertAlmostEqual(long_["w"], short["h"], delta=0.1)                             # turned, the width becomes the height
        self.assertAlmostEqual(long_["h"], short["w"], delta=0.1)

    def test_the_rectangle_button_goes_and_comes_back(self):
        self.check_button(self.out["rect"], "Lay one rectangle on the other")


if __name__ == "__main__":
    unittest.main()
