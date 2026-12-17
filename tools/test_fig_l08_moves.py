"""The one-press move in the Lesson 8 drawing "What lash does to the valve's lift": "Take up the gap".

With a browser on this machine, the lesson page is built into a temporary folder and the button is pressed the way a reader
would press it. What the drawing shows is compared with arithmetic done here, independently of the figure code:

- the dashed copy of the lifter's rise passed on is, at every sampled moment and every crankshaft degree, that rise lowered by
  how far it has come down and cut off at the base line (V = max(0, P - s)); it comes down steadily from nothing to the drawn
  gap and ends exactly on the valve lift line. The gap is measured at the valve, so no rocker ratio enters the slide;
- the band is the part of the gap not yet below the line: it sits on the base line, its top touches the copy wherever the rise
  is smaller than the gap and is never above it, and it is gone at the end;
- no moving point touches a label;
- the opening sentence names the shaded strip (the gap, measured at the valve) and the dotted copy;
- the button hides while the move plays and comes back; the opening sentence is shown first on every press, and the ending
  sentence stays after the drawing resets to the state it was in; the No gap and With a gap buttons end a move cleanly; with
  reduced motion the end state shows at once, then clears;
- in a 375 by 812 frame, the button sits above the drawing, and the button, the ending sentence and the whole drawing fit on
  the screen together.

No number of the bank's lash items is shown, and the sentences do not mention overlap. Without Edge, Chrome or Chromium the
browser tests are skipped."""
import html
import json
import math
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

# F6 in l08-figures.js: open-period centre and half-width (crankshaft degrees), maximum rise, drawn gap, axes
C6, HW6, PMAX, GAP = 360, 125.5, 10, 1
X0, X1, A0, A1, BASE, TOP = 30, 310, 180, 540, 200, 76
OPEN = ("The shaded strip is the gap, measured at the valve. Watch the dotted copy of the lifter rise, passed on, slide down "
        "by the gap onto the valve lift.")
DONE = ("The gap was taken out of the bottom of the lifter rise, passed on: what slid below the line never reached the valve. "
        "So the valve opened later, closed earlier and lifted less.")
NO_GAP = "No gap: the valve moves as soon as the lifter does, and lifts as far as the lobe pushes it."


def rise(th):
    """Lifter rise passed on, at the valve, for crankshaft degree th: the raised-cosine lobe of claim FIG-L08-C05."""
    d = th - C6
    return PMAX * (1 + math.cos(math.pi * d / HW6)) / 2 if abs(d) < HW6 else 0.0


def x(th):
    return X0 + (th - A0) * (X1 - X0) / (A1 - A0)


def y(lift):
    return BASE - lift * (BASE - TOP) / PMAX


COLLECT = r"""<script>
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS };
  const f = document.querySelector('[data-figure="lash-lift"]');
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (ok, max = 20000) => { const t = performance.now(); while (!ok() && performance.now() - t < max) await wait(40); return ok(); };
  const shown = n => { for (let e = n; e && e.nodeType === 1; e = e.parentNode) { const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return false; } return true; };
  const b = f.querySelector('[data-m="take"]'), cap = f.querySelector('[data-r="cap"]');
  const btn = () => ({ opacity: b.style.opacity, events: b.style.pointerEvents, disabled: b.getAttribute("aria-disabled"), visible: b.checkVisibility(), text: b.textContent.trim() });
  const layer = () => f.querySelector(".fig-move");
  const P = s => (s || "").trim() ? s.trim().split(/\s+/).map(p => p.split(",").map(Number)) : [];
  const labels = () => [...f.querySelectorAll('[data-r="svg"] svg text')].filter(shown).map(t => { const r = t.getBBox(); return { s: t.textContent, l: r.x, r: r.x + r.width, t: r.y, b: r.y + r.height }; });
  const read = () => { const L = layer(), band = L.querySelector('[data-move="band"]');
    return { copy: P(L.querySelector('[data-move="copy"]').getAttribute("points")), band: shown(band) ? P(band.getAttribute("points")) : [],
             bandShown: shown(band) && P(band.getAttribute("points")).length > 0, shift: +L.getAttribute("data-shift"), cap: cap.textContent }; };
  const valve = () => P(f.querySelector('[data-curve="valve"]').getAttribute("points"));
  async function press(from) {
    f.querySelector(`[data-gap="${from}"]`).click();
    b.focus(); b.click();
    const r = { from, first: cap.textContent, during: btn(), samples: [], labels: labels() };
    while (cap.textContent === r.first && r.samples.length < 1000) { r.samples.push(read()); await wait(37); }
    r.atEnd = read(); r.valveAtEnd = valve(); r.layerAtEnd = shown(layer());
    await until(() => parseFloat(layer().style.opacity) < 1);
    await until(() => b.getAttribute("aria-disabled") === "false");
    r.after = btn(); r.layerAfter = shown(layer()); r.capAfter = cap.textContent; r.gapAfter = f.dataset.gap;
    // a second press brings the opening sentence back first
    b.click(); r.second = cap.textContent;
    await until(() => b.getAttribute("aria-disabled") === "false");
    return r;
  }
  out.runs = [await press("none"), await press("gap")];
  // the gap buttons end the move
  out.stop = {};
  for (const v of ["none", "gap"]) {
    f.querySelector('[data-gap="gap"]').click();
    b.click(); await wait(1500);
    const mid = shown(layer());
    f.querySelector(`[data-gap="${v}"]`).click();
    out.stop[v] = { mid, layer: shown(layer()), button: btn(), cap: cap.textContent, gap: f.dataset.gap };
    await wait(6000);
    Object.assign(out.stop[v], { later: shown(layer()), capLater: cap.textContent, gapLater: f.dataset.gap });
  }
  // reduced motion: the end state at once, then cleared
  const mm = window.matchMedia;
  window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
  f.querySelector('[data-gap="none"]').click();
  b.click(); await wait(60);
  out.still = { end: read(), valve: valve(), layer: shown(layer()) };
  await until(() => b.getAttribute("aria-disabled") === "false");
  Object.assign(out.still, { layerAfter: shown(layer()), cap: cap.textContent, gap: f.dataset.gap });
  window.matchMedia = mm;
  const pre = document.createElement("pre"); pre.id = "l8moves"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""

PHONE = r"""<script>
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
addEventListener("load", () => setTimeout(async () => {
  const f = document.querySelector('[data-figure="lash-lift"]'), b = f.querySelector('[data-m="take"]');
  b.scrollIntoView({ block: "start" });
  const mm = window.matchMedia;                  // reduced motion: the end state and the ending sentence (the longer one) at once
  window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
  b.click();
  await new Promise(r => setTimeout(r, 200));
  window.matchMedia = mm;
  const svg = f.querySelector('[data-r="svg"] svg');   // drawn again by the press
  const r = e => { const x = e.getBoundingClientRect(); return { t: x.top, b: x.bottom, l: x.left, r: x.right }; };
  const cap = f.querySelector('[data-r="cap"]');
  const out = { errors: PRACTICE_ERRORS, width: document.documentElement.clientWidth, height: innerHeight, button: r(b), svg: r(svg),
                cap: r(cap), said: cap.textContent };
  parent.postMessage(JSON.stringify(out), "*");
}, 800));
</script>"""
FRAME = """<!doctype html><html><body style="margin:0"><iframe src="phone.html" width="375" height="812" style="border:0"></iframe>
<script>addEventListener("message", e => { const p = document.createElement("pre"); p.id = "l8phone"; p.textContent = e.data; document.body.appendChild(p); });</script></body></html>"""


def build_page(t, tail, width):
    page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L08") if p.stem == "L08")
    page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
    page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": width}), 1)
    return page.replace("</body>", tail + "\n</body>", 1)


def run_browser(path, profile):
    return subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                           "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                           "--virtual-time-budget=200000", "--dump-dom", path.as_uri()], capture_output=True, timeout=400, encoding="utf-8")


class Records(unittest.TestCase):
    def test_the_move_has_its_claim_and_the_look_names_the_button(self):
        claims = json.loads((COURSE / "claims" / "FIG-L08.json").read_text(encoding="utf-8"))["claims"]
        self.assertTrue(any("'Take up the gap' button" in c["where"] for c in claims))
        figs = {f["id"]: f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                for f in s["figures"]}
        self.assertIn("Take up the gap", figs["lash-lift"]["look"])
        self.assertIn("speed of the move", figs["lash-lift"]["about"])

    def test_the_sentences_give_no_number_and_say_nothing_of_overlap(self):
        code = (COURSE / "visuals" / "l08-figures.js").read_text(encoding="utf-8")
        for s in (OPEN, DONE):
            self.assertIn(s, code)
            self.assertNotRegex(s, r"\d")
            self.assertNotIn("overlap", s.lower())


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class TakeUpTheGap(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            desk, phone = build_page(t, COLLECT, 1280), build_page(t, PHONE, 375)
            (Path(t) / "run.html").write_text(desk, encoding="utf-8")
            (Path(t) / "phone.html").write_text(phone, encoding="utf-8")
            (Path(t) / "frame.html").write_text(FRAME, encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = run_browser(Path(t) / "run.html", profile)
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                frame = run_browser(Path(t) / "frame.html", profile)
        found = re.search(r'<pre id="l8moves">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figure did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))
        found = re.search(r'<pre id="l8phone">(.*?)</pre>', frame.stdout, re.S)
        if not found:
            raise AssertionError("the phone page did not report; stderr: " + frame.stderr[-500:])
        cls.phone = json.loads(html.unescape(found.group(1)))

    def test_no_errors(self):
        self.assertEqual(self.out["errors"], [])
        self.assertEqual(self.phone["errors"], [])

    def check_copy(self, copy, s, key):
        self.assertEqual([round(px, 2) for px, _ in copy], [round(x(th), 2) for th in range(A0, A1 + 1)], key)
        for (px, py), th in zip(copy, range(A0, A1 + 1)):
            self.assertAlmostEqual(py, y(max(0.0, rise(th) - s)), delta=0.011, msg=(key, th))

    def shift_of(self, sample):
        """How far the copy has come down, read from the drawing at the lobe's top, where the rise is the maximum."""
        py = sample["copy"][C6 - A0][1]
        return PMAX - (BASE - py) * PMAX / (BASE - TOP)

    def test_the_copy_is_the_rise_lowered_and_cut_at_the_line_at_every_moment(self):
        for r in self.out["runs"]:
            self.assertGreater(len(r["samples"]), 40, r["from"])
            for i, smp in enumerate(r["samples"] + [r["atEnd"]]):
                s = self.shift_of(smp)
                self.assertGreaterEqual(s, -0.002)
                self.assertLessEqual(s, GAP + 0.002)
                self.assertAlmostEqual(smp["shift"], s, delta=0.006)
                self.check_copy(smp["copy"], s, (r["from"], i))

    def test_it_comes_down_steadily_from_nothing_to_the_gap_and_lands_on_the_valve_lift(self):
        for r in self.out["runs"]:
            shifts = [self.shift_of(smp) for smp in r["samples"]]
            self.assertAlmostEqual(shifts[0], 0, delta=0.002)
            self.assertTrue(all(b >= a - 0.002 for a, b in zip(shifts, shifts[1:])), r["from"])
            self.assertTrue(any(0.3 < s < 0.7 for s in shifts), r["from"])                 # seen part way down
            self.assertAlmostEqual(self.shift_of(r["atEnd"]), GAP, delta=0.002)
            self.assertEqual(r["atEnd"]["copy"], r["valveAtEnd"], r["from"])                # exactly on the valve lift

    def test_the_band_is_what_of_the_gap_is_not_yet_below_the_line(self):
        for r in self.out["runs"]:
            for i, smp in enumerate(r["samples"]):
                s = self.shift_of(smp)
                if not smp["bandShown"]:
                    self.assertGreater(s, GAP - 0.01, (r["from"], i))
                    continue
                band = smp["band"]
                n = len(band) // 2
                top, bottom = band[:n], band[n:][::-1]
                for (tx, ty), (bx, by) in zip(top, bottom):
                    self.assertEqual(tx, bx)
                    th = round(A0 + (tx - X0) * (A1 - A0) / (X1 - X0))
                    self.assertAlmostEqual(by, BASE, delta=0.011, msg=(r["from"], i, th))       # sits on the base line
                    self.assertAlmostEqual(ty, y(min(rise(th), GAP) - s), delta=0.011, msg=(r["from"], i, th))
                    cy = smp["copy"][th - A0][1]
                    self.assertGreaterEqual(ty, cy - 0.011)                                     # never above the copy
                    if rise(th) <= GAP:
                        self.assertAlmostEqual(ty, cy, delta=0.011)                             # and touches it here
            self.assertFalse(r["atEnd"]["bandShown"], r["from"])

    def test_no_moving_point_touches_a_label(self):
        for r in self.out["runs"]:
            for i, smp in enumerate(r["samples"]):
                for px, py in smp["copy"] + smp["band"]:
                    for lab in r["labels"]:
                        inside = lab["l"] - 1 < px < lab["r"] + 1 and lab["t"] - 1 < py < lab["b"] + 1
                        self.assertFalse(inside, (r["from"], i, lab["s"], px, py))

    def test_the_button_goes_and_comes_back_and_the_sentences(self):
        for r in self.out["runs"]:
            d, a = r["during"], r["after"]
            self.assertEqual((d["opacity"], d["events"], d["disabled"]), ("0", "none", "true"), r["from"])
            self.assertEqual((a["opacity"], a["events"], a["disabled"], a["visible"], a["text"]), ("", "", "false", True, "Take up the gap"))
            self.assertEqual(r["first"], OPEN)
            self.assertTrue(all(smp["cap"] == OPEN for smp in r["samples"]))
            self.assertEqual(r["atEnd"]["cap"], DONE)
            self.assertTrue(r["layerAtEnd"])
            self.assertFalse(r["layerAfter"])
            self.assertEqual(r["capAfter"], DONE)                                                # the sentence stays
            self.assertEqual(r["gapAfter"], r["from"])                                           # the drawing is back as it was
            self.assertEqual(r["second"], OPEN)                                                  # never empty, opening first

    def test_the_gap_buttons_end_a_move(self):
        for v, r in self.out["stop"].items():
            self.assertTrue(r["mid"], v)
            self.assertFalse(r["layer"], v)
            self.assertEqual((r["button"]["opacity"], r["button"]["disabled"]), ("", "false"), v)
            self.assertEqual(r["gap"], v)
            self.assertNotEqual(r["cap"], DONE)
            if v == "none":
                self.assertEqual(r["cap"], NO_GAP)
            self.assertFalse(r["later"], v)
            self.assertEqual((r["capLater"], r["gapLater"]), (r["cap"], v))                      # nothing comes back later

    def test_with_reduced_motion_the_end_state_shows_then_clears(self):
        s = self.out["still"]
        self.assertTrue(s["layer"])
        self.assertAlmostEqual(self.shift_of(s["end"]), GAP, delta=0.002)
        self.assertEqual(s["end"]["copy"], s["valve"])
        self.assertEqual(s["end"]["cap"], DONE)
        self.assertFalse(s["layerAfter"])
        self.assertEqual((s["cap"], s["gap"]), (DONE, "none"))

    def test_at_375_by_812_the_button_is_above_and_everything_fits(self):
        p = self.phone
        self.assertLessEqual(p["width"], 375)
        self.assertLessEqual(p["button"]["b"], p["svg"]["t"])
        self.assertGreaterEqual(p["button"]["t"], 0)
        self.assertLessEqual(p["svg"]["b"], p["height"])
        self.assertLessEqual(p["svg"]["r"], p["width"])
        self.assertEqual(p["said"], DONE)                                                    # the ending sentence and the drawing
        self.assertGreaterEqual(p["cap"]["t"], 0)                                            # can be read together
        self.assertLessEqual(p["cap"]["b"], p["svg"]["t"])


if __name__ == "__main__":
    unittest.main()
