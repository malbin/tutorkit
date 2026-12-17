"""The one-press move in the Lesson 4 drawings: "Crank it slowly" (crank-slowly), beside worked example 1.

Two identical worn cylinders compress the same air, one at 2000 rpm and one at 200 rpm. The model is worked example 1's own:
the leak takes the same share of the air every millisecond, so the share lost is that rate times the time, not compounded.
The facts the drawing must show, each checked here with arithmetic done from the drawing's own coordinates, independently of
the figure code:

1. One compression stroke is half a revolution: 15 ms at 2000 rpm and 150 ms at 200 rpm, ten times as long.
2. Both cylinders are slowed by the same factor (30): the running piston reaches TDC after about 0.45 s, the cranking one after
   about 4.5 s, and the two times are in the ratio 10.
3. Each bar grows at the same steady rate while its piston rises (rate x time, a straight line), and the running bar stops when
   its piston reaches TDC.
4. The bars end at 1% and 10% on the shared scale (15 drawing units per percent); compounding would have given 9.6%.
5. Both pistons start at BDC and end at TDC.
6. No text in the drawing overlaps another text or a shape at any moment of the move.
7. The button hides while the move plays (keeping its place and the keyboard focus), its sentence stays, the button comes back
   and the drawing is as it was. With reduced motion the end state shows at once, then clears.
8. A second press starts again from the opening line, and the pistons go back to BDC by fading, not by a jump.

Also the oil-control drawing (FIG-L04-C13): on the way up the oil control ring's rails stay pressed against the wall (no
lift, no oil under them); on the way down the oil they scrape collects between the rails, and the lower rail pushes a bead
of oil ahead of it.

Without Edge, Chrome or Chromium the browser tests are skipped."""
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

# The drawing's coordinates (l04-figures.js crankSlowly): piston crown at TDC and BDC, the bars' top and base (0% to 12%).
TDC, BDC, BAR_TOP, BAR_BASE = 62, 182, 56, 236
PER = (BAR_BASE - BAR_TOP) / 12                      # drawing units per percent
RPM = (2000, 200)
SLOW = 30
LOSS = 1                                             # % over one compression stroke at 2000 rpm
STROKE_MS = tuple(60000 / n / 2 for n in RPM)        # half a revolution
DONE = ("In this model both lose air at the same rate every millisecond. At 2000 rpm the stroke was over in 15 ms and about 1% had leaked; "
        "at 200 rpm it took 150 ms, ten times as long, so about 10% leaked. A rough estimate, not a measurement.")
# Worked example 1's own numbers, which the figure must not use (it sits after the example's steps, but keeps its own).
EXAMPLE_NUMBERS = ("1800", "150 rpm", "0.5%", "1.5%", "18%", "6%", "12 times", "0.4 s", "0.033")

COLLECT = r"""<script>
// A headless browser on virtual time draws no animation frames; a frame every 16 ms of its time stands in for them.
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS };
  const f = document.querySelector('[data-figure="crank-slowly"]'), svg = f.querySelector(".fig-engine svg");
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (ok, max = 15000) => { const t = performance.now(); while (!ok() && performance.now() - t < max) await wait(20); return ok(); };
  const btnState = b => ({ opacity: b.style.opacity, events: b.style.pointerEvents, disabled: b.getAttribute("aria-disabled"),
    focused: document.activeElement === b, visible: b.checkVisibility(), text: b.textContent.trim() });
  const shown = n => { for (let e = n; e && e.nodeType === 1; e = e.parentNode) { const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return false; } return true; };
  const drawn = () => [...svg.querySelectorAll("*")].filter(n => !n.children.length && shown(n))
    .map(n => n.tagName + [...n.attributes].filter(a => a.name !== "class").map(a => a.name + "=" + a.value).join(" ") + n.textContent).join("\n");
  // every text against every other drawn text and shape, in drawing units (screen boxes, so transforms count)
  const overlaps = () => {
    const sr = svg.getBoundingClientRect(), k = svg.viewBox.baseVal.width / sr.width;
    const box = n => { const r = n.getBoundingClientRect(); return { x: (r.left - sr.left) * k + 0.5, y: (r.top - sr.top) * k + 0.5, w: r.width * k - 1, h: r.height * k - 1 }; };
    const items = [...svg.querySelectorAll("text, rect, line")].filter(shown).filter(n => n.tagName !== "text" || n.textContent).map(n => ({ n, b: box(n) }));
    const hit = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
    const bad = [];
    for (const a of items) if (a.n.tagName === "text") for (const b of items) if (a !== b && hit(a.b, b.b)) bad.push(a.n.textContent + " / " + (b.n.textContent || b.n.tagName));
    return bad;
  };
  const read = () => ({
    crowns: [...f.querySelectorAll(".fig-move .cs-piston")].map(g => +/translate\(0 ([-\d.]+)\)/.exec(g.getAttribute("transform"))[1]),
    fills: [...f.querySelectorAll(".fig-move rect[data-k]")].map(r => ({ y: +r.getAttribute("y"), h: +r.getAttribute("height") })),
    vals: [...f.querySelectorAll(".fig-move text")].map(t => t.textContent),
  });
  out.labels = [...svg.querySelectorAll("text")].map(t => t.textContent).filter(Boolean);
  out.rest = read();
  out.restOverlaps = overlaps();
  const before = drawn(), b = f.querySelector('[data-m="crank"]'), state = f.querySelector('[data-r="state"]');
  out.restSaid = state.textContent;
  // one press, sampled every 20 ms of the page's time until the layer starts to fade
  b.focus(); b.click();
  const t0 = performance.now();
  out.during = btnState(b);
  out.samples = []; out.overlaps = [];
  const layer = f.querySelector(".fig-move");
  while (performance.now() - t0 < 12000 && !(parseFloat(layer.style.opacity) < 1)) {
    out.samples.push(Object.assign({ t: performance.now() - t0 }, read()));
    out.overlaps.push(...overlaps());
    await wait(20);
  }
  out.end = read();
  out.said = state.textContent;
  out.layerAtEnd = shown(layer);
  await until(() => b.getAttribute("aria-disabled") === "false");
  out.after = btnState(b);
  out.layerAfter = shown(layer);
  out.stateAfter = state.textContent;
  out.sameAfter = drawn() === before;
  out.afterRead = read();
  // with reduced motion: the end state at once, then cleared
  const mm = window.matchMedia;
  window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
  b.click();
  await wait(100);
  out.still = Object.assign({ layer: shown(layer) }, read());
  await until(() => b.getAttribute("aria-disabled") === "false");
  out.still.layerAfter = shown(layer);
  out.still.sameAfter = drawn() === before;
  window.matchMedia = mm;
  // a second press starts from the opening line; as the bars fade, the moving pistons fade and the pistons at BDC fade in
  b.click();
  await wait(100);
  out.second = { state: state.textContent, stillAtStart: [...f.querySelectorAll(".cs-still")].map(g => g.style.opacity) };
  await until(() => parseFloat(layer.style.opacity) < 0.6);
  await wait(40);
  out.second.fade = { layer: parseFloat(layer.style.opacity), still: [...f.querySelectorAll(".cs-still")].map(g => parseFloat(g.style.opacity)),
    crowns: read().crowns };
  await until(() => b.getAttribute("aria-disabled") === "false");
  out.second.after = [...f.querySelectorAll(".cs-still")].map(g => g.style.opacity);
  // ---- oil-control: what the rails do going down and going up, and where the scraped oil collects
  { const o = document.querySelector('[data-figure="oil-control"]'), osvg = o.querySelector("svg"), slider = o.querySelector('input[data-a="pos"]');
    const setPos = v => { slider.value = v; slider.dispatchEvent(new Event("input", { bubbles: true })); };
    const nums = d => (d.match(/-?\d+(\.\d+)?/g) || []).map(Number);
    const readOil = () => {
      const p = nums(osvg.querySelector('[data-part="piston"] path').getAttribute("d"))[1];
      const rails = [...osvg.querySelectorAll('[data-part="oilRing"] rect')].filter(r => +r.getAttribute("height") === 8 && +r.getAttribute("width") > 20)   // the rails, not the back piece
        .map(r => ({ y: +r.getAttribute("y") - p, right: +r.getAttribute("x") + +r.getAttribute("width") }));
      const filmRects = [...osvg.querySelectorAll('[data-part="oilFilm"] rect')].map(r => +r.getAttribute("y") - p);
      const paths = sel => [...osvg.querySelectorAll(sel)].map(e => { const n = nums(e.getAttribute("d")); const ys = n.filter((_, i) => i % 2); return { top: Math.min(...ys) - p, bottom: Math.max(...ys) - p }; });
      return { p, rails, filmRects, gather: paths('[data-part="slots"] path'), beads: paths('[data-part="oilFilm"] path').slice(1),
        state: o.querySelector('[data-r="state"]').textContent };
    };
    for (let v = 0; v <= 100; v += 2) { setPos(v); await wait(20); }
    out.oilDown = readOil();
    await wait(30);
    for (let v = 100; v >= 0; v -= 2) { setPos(v); await wait(20); }
    out.oilUp = readOil();
    // Play for three full cycles, checking every drawn frame: no gap between a rail's tip and the oil film at its height;
    // on every downstroke frame, extra oil just below both rails and the normal "Moving down" line; a state line that fits
    // the direction; no bead carried up under the lower rail; no rail tip jumping from one frame to the next.
    const WALL = 470, filmPts = () => { const n = nums(osvg.querySelector('[data-part="oilFilm"] path').getAttribute("d")); const pts = []; for (let i = 0; i + 1 < n.length; i += 2) pts.push([n[i], n[i + 1]]); return pts; };
    const play = o.querySelector('[data-a="play"]');
    const pl = { frames: 0, gaps: [], mismatches: [], beadsUp: [], turns: 0, maxGap: 0, downFrames: 0, jumps: [], maxJump: 0 };
    let last = null, lastDir = 0, lastTips = null;
    play.click();
    const t0 = performance.now();
    while (performance.now() - t0 < 20000) {
      await wait(16);
      const r = readOil(), pts = filmPts(), p = r.p;
      if (last !== null && Math.abs(p - last) < 1e-6) continue;
      const dp = last === null ? 0 : p - last; last = p; pl.frames++;
      const d = Math.sign(dp);
      if (d && lastDir && d !== lastDir) pl.turns++;
      if (d) lastDir = d;
      for (const rail of r.rails) {
        const top = rail.y + p, inSpan = pts.filter(([x, y]) => y >= top - 1e-6 && y <= top + 8 + 1e-6);
        const surface = Math.max(...inSpan.map(([x]) => x)), gap = surface - rail.right;
        pl.maxGap = Math.max(pl.maxGap, gap);
        if (gap > 0.6) pl.gaps.push([Math.round(p), rail.y, +gap.toFixed(1)]);
      }
      const tips = Object.fromEntries(r.rails.map(x => [Math.round(x.y), x.right]));   // 134: upper rail, 170: lower
      if (lastTips) for (const k of [134, 170]) {
        let j = Math.abs(tips[k] - lastTips[k]); if (!Number.isFinite(j)) j = 99;   // a missing rail counts as a jump
        pl.maxJump = Math.max(pl.maxJump, j);
        if (j > 1.5) pl.jumps.push([Math.round(p), +k, d, +j.toFixed(1)]);
      }
      lastTips = tips;
      const thickAt = (a, b, t) => pts.some(([x, y]) => y >= p + a && y <= p + b && WALL - x > t + 0.3);
      const scraping = thickAt(179, 185, 13) && thickAt(143, 147, 7);   // extra oil below the lower rail and below the upper
      const s = r.state;
      const saysScrape = s.startsWith("Moving down: the rails"), saysUp = s.startsWith("Moving up");
      if (dp > 0) pl.downFrames++;
      if ((dp > 0 && !(saysScrape && scraping)) || (dp < 0 && !saysUp) || s.includes("nothing to scrape"))
        pl.mismatches.push([Math.round(p), +dp.toFixed(1), scraping, s.slice(0, 40)]);
      if (dp < -1 && r.beads.some(b => b.top >= 178)) pl.beadsUp.push(Math.round(p));
    }
    play.click();
    out.oilPlay = Object.assign(pl, { gaps: pl.gaps.slice(0, 10), mismatches: pl.mismatches.slice(0, 10), beadsUp: pl.beadsUp.slice(0, 10), jumps: pl.jumps.slice(0, 10),
      nJumps: pl.jumps.length, nGaps: pl.gaps.length, nMismatches: pl.mismatches.length, nBeadsUp: pl.beadsUp.length });
  }
  const pre = document.createElement("pre"); pre.id = "l4result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""


def figure(fid):
    return next(f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                for f in s["figures"] if f["id"] == fid)


class Records(unittest.TestCase):
    def test_the_move_has_its_claim(self):
        claims = json.loads((COURSE / "claims" / "FIG-L04.json").read_text(encoding="utf-8"))["claims"]
        c = next(c for c in claims if "crankSlowly" in c["where"])
        for words in ("same share of the trapped air every millisecond", "15 ms", "150 ms", "30 times slower", "10%", "no compounding"):
            self.assertIn(words, c["text"])

    def test_the_arithmetic(self):
        self.assertEqual(STROKE_MS, (15, 150))
        self.assertEqual(STROKE_MS[1] / STROKE_MS[0], 10)
        self.assertEqual(LOSS * STROKE_MS[1] / STROKE_MS[0], 10)                 # rate x time
        self.assertAlmostEqual(100 * (1 - (1 - LOSS / 100) ** 10), 9.56, places=2)   # compounded would be a little less
        self.assertEqual(PER, 15)

    def test_the_look_names_the_button_and_the_about_says_what_is_simplified(self):
        f = figure("crank-slowly")
        self.assertIn("Crank it slowly", f["look"])
        for words in ("worked example 1", "every millisecond", "rough estimate", "30 times", "illustrative"):
            self.assertIn(words, f["about"])

    def test_the_figure_keeps_its_own_numbers(self):
        f = figure("crank-slowly")
        code = (COURSE / "visuals" / "l04-figures.js").read_text(encoding="utf-8")
        body = code[code.index("function crankSlowly"):code.index('K.register("cylinder-seals"')]
        for text in (f["caption"], f["look"], f["about"], body):
            for n in EXAMPLE_NUMBERS:
                self.assertNotIn(n, text)


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class Move(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L04") if p.stem == "L04")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 390}), 1)
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=390,844",
                                      "--virtual-time-budget=60000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=240, encoding="utf-8")
        found = re.search(r'<pre id="l4result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figure did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))

    def test_no_errors(self):
        self.assertEqual(self.out["errors"], [])

    def test_at_rest_both_pistons_at_bdc_with_empty_bars_and_the_stroke_times(self):
        self.assertEqual(self.out["rest"]["crowns"], [BDC, BDC])
        self.assertEqual([f["h"] for f in self.out["rest"]["fills"]], [0, 0])
        for n, ms in zip(RPM, STROKE_MS):
            self.assertIn(f"{n} rpm", " ".join(self.out["labels"]))
            self.assertIn(f"one stroke: {ms:g} ms", self.out["labels"])
        self.assertIn(f"both shown {SLOW} times slower", self.out["labels"])
        self.assertEqual(self.out["restOverlaps"], [])

    def reach_tdc(self, i):
        return next(s["t"] for s in self.out["samples"] if s["crowns"][i] <= TDC + 0.01)

    def test_the_same_slow_motion_factor_for_both(self):
        fast, slow = self.reach_tdc(0), self.reach_tdc(1)
        self.assertAlmostEqual(fast, STROKE_MS[0] * SLOW, delta=60)              # 450 ms
        self.assertAlmostEqual(slow, STROKE_MS[1] * SLOW, delta=60)              # 4500 ms
        self.assertAlmostEqual(slow / fast, 10, delta=1.5)

    def test_each_bar_grows_as_rate_times_time_and_stops_at_tdc(self):
        rate = LOSS / STROKE_MS[0] * PER                                         # drawing units per engine millisecond
        for s in self.out["samples"][1:]:
            for i in (0, 1):
                engine_ms = min(s["t"] / SLOW, STROKE_MS[i])
                self.assertAlmostEqual(s["fills"][i]["h"], rate * engine_ms, delta=rate * 50 / SLOW + 0.01)   # within a 50 ms sample
                self.assertAlmostEqual(s["fills"][i]["y"] + s["fills"][i]["h"], BAR_BASE, places=1)            # it grows up from 0%
        later = [s["fills"][0]["h"] for s in self.out["samples"] if s["t"] > STROKE_MS[0] * SLOW + 60]
        self.assertTrue(later and all(abs(h - LOSS * PER) < 0.01 for h in later))   # the running bar has stopped

    def test_the_end(self):
        e = self.out["end"]
        self.assertEqual(e["crowns"], [TDC, TDC])
        self.assertEqual([round(f["h"], 2) for f in e["fills"]], [LOSS * PER, 10 * LOSS * PER])   # 15 and 150 drawing units
        self.assertEqual(e["vals"], ["1%", "10%"])
        self.assertTrue(self.out["layerAtEnd"])
        self.assertEqual(self.out["said"], DONE)

    def test_nothing_overlaps_at_any_moment(self):
        self.assertGreater(len(self.out["samples"]), 100)
        self.assertEqual(sorted(set(self.out["overlaps"])), [])

    def test_the_button_goes_and_comes_back_and_the_drawing_is_as_it_was(self):
        d, a = self.out["during"], self.out["after"]
        self.assertEqual((d["opacity"], d["events"], d["disabled"], d["focused"]), ("0", "none", "true", True))
        self.assertEqual((a["opacity"], a["events"], a["disabled"], a["visible"], a["text"]), ("", "", "false", True, "Crank it slowly"))
        self.assertFalse(self.out["layerAfter"])
        self.assertEqual(self.out["stateAfter"], DONE)                           # the sentence stays
        self.assertTrue(self.out["sameAfter"])
        self.assertEqual(self.out["afterRead"]["crowns"], [BDC, BDC])

    def test_a_second_press_starts_from_the_opening_line_and_the_pistons_fade_back(self):
        s = self.out["second"]
        self.assertEqual(s["state"], self.out["restSaid"])
        self.assertEqual(s["stillAtStart"], ["0", "0"])                         # the pistons at BDC are hidden while the move plays
        f = s["fade"]
        self.assertEqual(f["crowns"], [TDC, TDC])                                 # the moving pistons stay at TDC while they fade
        for v in f["still"]:
            self.assertGreater(v, 0.2)                                            # and the pistons at BDC are fading in
            self.assertAlmostEqual(v, 1 - f["layer"], delta=0.25)
        self.assertEqual(s["after"], ["", ""])

    # ---- oil-control (FIG-L04-C13): the rails stay on the wall both ways; the scraped oil collects between the rails
    def test_oil_rails_never_lift_onto_oil_going_up(self):
        down, up = self.out["oilDown"], self.out["oilUp"]
        self.assertEqual(sorted(r["y"] for r in up["rails"]), [134, 170])
        for y in (134, 170):
            self.assertNotIn(y, up["filmRects"])                                  # no oil strip drawn under a rail on the way up
        self.assertIn("rails rest on the thin film", up["state"])

    def test_oil_rails_rest_on_the_film_and_always_scrape_going_down_through_three_cycles(self):
        pl = self.out["oilPlay"]
        self.assertGreaterEqual(pl["turns"], 6, pl)                               # three full cycles: six turnarounds
        self.assertGreater(pl["frames"], 500)
        self.assertEqual((pl["nGaps"], pl["gaps"]), (0, []))                      # no rail ever stands clear of the oil
        self.assertEqual((pl["nMismatches"], pl["mismatches"]), (0, []))           # every down frame: oil to scrape, normal line
        self.assertEqual((pl["nJumps"], pl["jumps"]), (0, []))                    # no rail tip moves more than 1.5 units a frame
        self.assertEqual((pl["nBeadsUp"], pl["beadsUp"]), (0, []))                 # the pushed-ahead oil is not carried back up
        self.assertGreater(pl["downFrames"], 250)

    def test_scraped_oil_collects_between_the_rails_and_the_lower_rail_pushes_some_ahead(self):
        down = self.out["oilDown"]
        self.assertTrue(down["gather"], "no oil collected between the rails on the way down")
        for g in down["gather"]:
            self.assertGreaterEqual(g["top"], 142)                                 # below the upper rail's scraping edge
            self.assertLessEqual(g["bottom"], 170)                                 # above the lower rail
        self.assertTrue(any(b["top"] >= 178 for b in down["beads"]), "no bead under the lower rail")
        self.assertIn("collects between the rails", down["state"])

    def test_with_reduced_motion_the_end_shows_then_clears(self):
        s = self.out["still"]
        self.assertTrue(s["layer"])
        self.assertEqual(s["crowns"], [TDC, TDC])
        self.assertEqual(s["vals"], ["1%", "10%"])
        self.assertFalse(s["layerAfter"])
        self.assertTrue(s["sameAfter"])


if __name__ == "__main__":
    unittest.main()
