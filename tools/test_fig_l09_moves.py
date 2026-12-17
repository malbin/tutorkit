"""The one-press moves in the Lesson 9 drawings: "Run the race" (knock-preignition) and "Sweep the spark" (spark-best).

With a browser on this machine, the lesson page is built into a temporary folder and each move is pressed the way a reader
would press it. What the drawing shows is sampled through the whole move and compared with arithmetic done here,
independently of the figure code:

- the race: from the spark, the flame front's radius is the share burned (the burn formula of FIG-L09, spark 20 degrees
  before TDC) times the distance from the plug's gap to the farthest point of the gas, and the piston sits where the
  slider-crank puts it. The meter is the sum of dt / tau (Heywood eq. 9.60), tau = A p^-n exp(B / T), p from the spark-best
  model with the spark at 20 before TDC, T from squeezing the unburned mixture from T0 without heat loss; A is set so that
  the meter would stand at 0.7 (first race) or 1.25 (second race) when the flame arrives at the star's circle. In the first
  race the flame arrives with the meter short of full and the meter stops there; in the second the meter fills before the
  flame arrives, and only then does the star appear. Both races start at the spark and the crank turns at the same rate.
- the sweep: the spark goes steadily from the drawing's too-late spark (0) to its too-early one (45 before TDC); at every
  moment the pressure curve is the model's for that spark, on the chart's own scale; the circle is the spark on the
  no-burning curve; the point on the torque chart is that cycle's work on the torque curve's scale, and the trail behind it
  is the work at every half degree passed. The torque climbs to the best spark and falls after it.

Both: the button hides while the move plays and comes back; the ending sentence stays; the layer fades out and leaves the
drawing exactly as it was; a second press brings the opening sentence back first; the sentence box is never empty; with
reduced motion the end state shows at once, then clears. No two labels of a move overlap, and the moving curve never runs
through a label. On a 375 x 812 phone, the button and everything that moves fit on the screen together. Without Edge, Chrome
or Chromium the browser tests are skipped."""
import html
import json
import math
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_site
import test_practice
from test_fig_l09 import COURSE, DOMAIN, JS, M7, burned, cycle, drop, motored

SPARK, END1, LIT, HOLD = -20, 36, 1.5, 16
K1, K2 = 0.7, 1.25
N_AI, B_AI, T0_AI = 1.7, 3800, 350
GAP, SELF_C, SELF_R = (68, -32), (-84, -6), 10
CH = {"X": 165, "Y": 128, "k": 0.7, "CLR": 6, "A": 60, "ROD": 3.5, "BORE": 100}
RACE_T, SWEEP_T, FADE = 7500, 6000, 700
F7 = {"X0": 46, "X1": 316, "Y0": 206, "Y1": 40, "TH0": -60, "TH1": 100}
TQ = {"X0": 46, "X1": 300, "Y0": 196, "Y1": 62, "N0": 0, "N1": 50, "LO": 0.7}
LATE, BEST, EARLY = 0, 22, 45

RACE_REST = ("A race: the flame front crosses the chamber, while the last of the mixture, squeezed and heated ahead of it, "
             "gets nearer to lighting by itself.")
RACE_DONE = ("In the first race the flame reached the last of the mixture first and burned it normally. In the second, the last "
             "of the mixture lit by itself before the flame arrived: that was knock.")
SWEEP_REST = ("From too late to too early: as the spark moves, the pressure curve moves with it, and a point draws the torque for "
              "each spark.")
SWEEP_DONE = ("As the spark moved earlier, the pressure curve moved earlier with it and its peak rose. The torque climbed to its "
              "top at the best timing, then fell as the spark went on to too early.")


def crown(th):
    return CH["CLR"] + drop(th, CH["A"], CH["ROD"])


def farthest(th):
    return math.hypot(GAP[0] + CH["BORE"], crown(th) - GAP[1])


def race_model():
    """The meter's sum at every step, the flame's arrival, and the moment the second race's mixture lights by itself."""
    c, _ = cycle(-SPARK)
    acc, s = [0.0], 0.0
    for (t0, p0), (t1, p1) in zip(c, c[1:]):
        p = (p0 + p1) / 2
        s += p ** N_AI * math.exp(-B_AI / (T0_AI * p ** ((M7["g"] - 1) / M7["g"]))) * M7["step"]
        acc.append(s)

    def total(th):
        u = (th + 180) / M7["step"]
        i = max(0, min(len(acc) - 2, math.floor(u)))
        return acc[i] + (acc[i + 1] - acc[i]) * max(0.0, min(1.0, u - i))

    reach = math.hypot(GAP[0] - SELF_C[0], GAP[1] - SELF_C[1]) - SELF_R
    ta = SPARK
    while burned(ta, -SPARK) * farthest(ta) < reach:
        ta += M7["step"]
    meter = lambda k, th: k * total(th) / total(ta)
    ti = SPARK
    while meter(K2, ti) < 1:
        ti += M7["step"]
    return {"reach": reach, "ta": ta, "ti": ti, "meter": meter}


def py_scale():
    pmax = max(p for _, p in cycle(EARLY)[0])
    return lambda p: F7["Y0"] - p * (F7["Y0"] - F7["Y1"]) / (pmax * 1.04)


def ty_scale():
    wbest = max(cycle(n)[1] for n in range(TQ["N0"], TQ["N1"] + 1))
    return lambda w: TQ["Y0"] - (w / wbest - TQ["LO"]) * (TQ["Y0"] - TQ["Y1"]) / (1 - TQ["LO"])


f7x = lambda th: F7["X0"] + (th - F7["TH0"]) * (F7["X1"] - F7["X0"]) / (F7["TH1"] - F7["TH0"])
tqx = lambda n: TQ["X0"] + (n - TQ["N0"]) * (TQ["X1"] - TQ["X0"]) / (TQ["N1"] - TQ["N0"])
P2 = lambda x, y: (CH["X"] + x * CH["k"], CH["Y"] + y * CH["k"])


COLLECT = r"""<script>
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS };
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (ok, max = 30000) => { const t = performance.now(); while (!ok() && performance.now() - t < max) await wait(20); return ok(); };
  const btnState = b => ({ opacity: b.style.opacity, events: b.style.pointerEvents, disabled: b.getAttribute("aria-disabled"), text: b.textContent.trim() });
  const pts = s => (s || "").trim().split(/\s+/).filter(Boolean).map(q => q.split(",").map(Number));
  const still = svg => [...svg.querySelectorAll("*")].filter(n => !n.closest(".fig-move")).map(n => n.outerHTML.length + n.getAttribute("style")).join("|");
  const boxes = (svg, sel) => [...svg.querySelectorAll(sel)].filter(t => t.getClientRects().length).map(t => { const b = t.getBBox(); return { s: t.textContent, x: b.x, y: b.y, w: b.width, h: b.height }; });
  async function play(btn, layer, said, sample, step) {
    const r = { samples: [], said: [] }, t0 = performance.now();
    btn.click();
    r.first = said.textContent; r.during = btnState(btn);
    await wait(0);                                     // what the reader sees: after the click's own microtasks
    while (layer.style.display !== "none" && (layer.style.opacity === "1" || layer.style.opacity === "")) {
      r.samples.push(Object.assign({ t: performance.now() - t0, text: said.textContent }, sample()));
      await wait(step);
    }
    r.fadeAt = performance.now() - t0; r.fadeSaid = said.textContent;
    await until(() => btn.getAttribute("aria-disabled") === "false");
    r.goneAt = performance.now() - t0; r.after = btnState(btn); r.layerAfter = layer.style.display; r.saidAfter = said.textContent;
    return r;
  }
  async function reduced(btn, layer, said, sample) {
    const mm = window.matchMedia;
    window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
    btn.click(); await wait(60);
    const r = Object.assign({ said: said.textContent, shown: layer.style.display }, sample());
    await until(() => btn.getAttribute("aria-disabled") === "false");
    r.layerAfter = layer.style.display; r.saidAfter = said.textContent;
    window.matchMedia = mm;
    return r;
  }
  // ---- the race
  { const f = document.querySelector('[data-figure="knock-preignition"]'), pnl = f.querySelector('[data-panel="knock"]');
    const svg = pnl.querySelector(".fig-engine > svg"), layer = svg.querySelector(".fig-move"), btn = pnl.querySelector('[data-m="race"]');
    const said = pnl.querySelector('[data-r="race-said"]');
    const sample = () => {
      const pic = layer.querySelector("svg"), fr = pic.querySelector('[data-part="front"]'), sl = pic.querySelector('[data-part="selfLit"]');
      const pi = pic.querySelector('[data-part="piston"]'), nw = pic.querySelector('[data-part="nowMark"]');
      const cb = n => { const b = n.getBoundingClientRect(); return { x: b.left, y: b.top, w: b.width, h: b.height }; };
      const texts = [...pic.querySelectorAll("text")].filter(t => t.textContent.trim()).map(t => Object.assign({ s: t.textContent }, cb(t)));
      return { race: +layer.dataset.race, at: +layer.dataset.at, m: +pic.querySelector('[data-r="meter"]').dataset.m,
        fill: +pic.querySelector('[data-r="meter"] rect').getAttribute("width"),
        front: fr ? { c: fr.dataset.centre, r: +fr.dataset.r } : null, self: sl ? { c: sl.dataset.centre, r: +sl.dataset.r } : null,
        crown: +pi.dataset.crown, now: +nw.dataset.at, spark: !!pic.querySelector('[data-part="spark"]'),
        texts, meterBox: cb(pic.querySelector('[data-r="meter"]')),
        bar: cb(pic.querySelectorAll('[data-r="meter"] rect')[1]),
        parts: [...pic.querySelectorAll('[data-part="head"] > *, [data-part="plug"] > polygon, [data-part="plug"] > polyline, [data-part="exhaustValve"] :not(g), [data-part="wall"] > *')].map(cb) };
    };
    const before = still(svg);
    out.race = await play(btn, layer, said, sample, 40);
    out.race.same = still(svg) === before;
    out.race2 = await play(btn, layer, said, () => ({}), 400);
    out.raceStill = await reduced(btn, layer, said, sample);
    out.raceStill.same = still(svg) === before;
  }
  // ---- the sweep
  { const f = document.querySelector('[data-figure="spark-best"]');
    const svg = f.querySelector('[data-r="p"] svg'), tsvg = f.querySelector('[data-r="t"] svg');
    const layer = svg.querySelector(".fig-move"), tlayer = tsvg.querySelector(".fig-move"), btn = f.querySelector('[data-m="sweep"]');
    const said = f.querySelector('[data-r="sweep-said"]');
    const labels = boxes(svg, ".l9-lab text, text").filter(b => b.s.trim());
    out.sweepLabels = labels;
    const sample = () => {
      const sp = layer.querySelector("circle"), dot = tlayer.querySelector("circle");
      return { n: +layer.dataset.n, curve: pts(layer.querySelector("polyline").getAttribute("points")),
        spark: [+sp.getAttribute("cx"), +sp.getAttribute("cy")], dot: [+dot.getAttribute("cx"), +dot.getAttribute("cy")],
        trail: pts(tlayer.querySelector("polyline").getAttribute("points")), tshown: tlayer.style.display, topacity: tlayer.style.opacity,
        opacity: layer.style.opacity };
    };
    const before = still(svg) + still(tsvg);
    out.sweep = await play(btn, layer, said, sample, 60);
    out.sweep.same = still(svg) + still(tsvg) === before;
    out.sweep.tAfter = tlayer.style.display;
    out.sweep2 = await play(btn, layer, said, () => ({}), 400);
    out.sweepStill = await reduced(btn, layer, said, sample);
    out.sweepStill.same = still(svg) + still(tsvg) === before;
  }
  const pre = document.createElement("pre"); pre.id = "l9moves"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""

PHONE = r"""<script>
addEventListener("load", () => setTimeout(() => {
  const span = (btn, movers) => { const top = btn.getBoundingClientRect().top, bottom = Math.max(...movers.map(m => m.getBoundingClientRect().bottom));
    return { top, bottom, height: bottom - top }; };
  const k = document.querySelector('[data-figure="knock-preignition"] [data-panel="knock"]');
  const s = document.querySelector('[data-figure="spark-best"]');
  const out = { errors: PRACTICE_ERRORS, width: document.documentElement.clientWidth,
    race: span(k.querySelector('[data-m="race"]'), [k.querySelector(".fig-engine > svg")]),
    sweep: span(s.querySelector('[data-m="sweep"]'), [s.querySelector('[data-r="p"] svg'), s.querySelector('[data-r="t"] svg')]) };
  parent.postMessage(JSON.stringify(out), "*");
}, 800));
</script>"""
FRAME = """<!doctype html><html><body style="margin:0"><iframe src="phone.html" width="375" height="812" style="border:0"></iframe>
<script>addEventListener("message", e => { const p = document.createElement("pre"); p.id = "l9phone"; p.textContent = e.data; document.body.appendChild(p); });</script></body></html>"""


def build_page(t, tail, width):
    page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L09") if p.stem == "L09")
    page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
    page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": width}), 1)
    return page.replace("</body>", tail + "\n</body>", 1)


def run_browser(path, profile):
    return subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                           "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                           "--virtual-time-budget=200000", "--dump-dom", path.as_uri()], capture_output=True, timeout=400, encoding="utf-8")


def figs():
    return {f["id"]: f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"] for f in s["figures"]}


def moves_code():
    js = JS.read_text(encoding="utf-8")
    race = js[js.index("// \"Run the race\""):js.index("function knockPreignition")]
    sweep = js[js.index("// \"Sweep the spark\""):js.index("function sparkBest")]
    return race, sweep


class Records(unittest.TestCase):
    def test_the_looks_name_the_buttons_and_the_abouts_say_the_drawing_chose_the_numbers(self):
        f = figs()
        self.assertIn('"Run the race"', f["knock-preignition"]["look"])
        self.assertIn('"Sweep the spark"', f["spark-best"]["look"])
        self.assertIn("own example", f["knock-preignition"]["about"])
        self.assertIn("chosen for the drawing", f["knock-preignition"]["about"])
        self.assertIn("own simple model", f["spark-best"]["about"])
        self.assertIn("not timings for any engine", f["spark-best"]["about"])

    def test_each_move_has_its_claim(self):
        claims = json.loads((COURSE / "claims" / "FIG-L09.json").read_text(encoding="utf-8"))["claims"]
        where = " ".join(c["where"] for c in claims)
        for words in ("'Run the race' button", "'Sweep the spark' button"):
            self.assertIn(words, where)

    def test_the_moves_give_no_bank_answer(self):
        """Q53 and Q56(a): what cooling, octane or the spark does to the race; Q54(c) and Q56(c): their numbers and wording."""
        race, sweep = moves_code()
        f = figs()
        race_text = race + f["knock-preignition"]["about"]
        sweep_text = sweep + f["spark-best"]["about"]
        for word in (r"cool", r"octane", r"radiator", r"\bair\b", r"timing", r"advanc", r"retard", r"hot spot", r"preignit", r"compression ratio",
                     r"diesel", r"fuel"):
            self.assertNotRegex(re.sub(r"//[^\n]*|/\*.*?\*/", "", race_text, flags=re.S), word)
        for words in (r"push(es)? up against", r"already burning", r"late and lower", r"economy", r"wast", r"more power", r"knock",
                      r"throttle", r"\brpm\b", r"2500", r"5000"):
            self.assertNotRegex(re.sub(r"//[^\n]*|/\*.*?\*/", "", sweep_text, flags=re.S), words)

    def test_the_race_model_is_a_race_both_ways(self):
        m = race_model()
        self.assertLess(m["meter"](K1, m["ta"]), 1)                   # first race: the flame arrives with the meter short of full
        self.assertLess(m["ti"], m["ta"])                             # second race: the mixture lights itself before the flame arrives
        self.assertLess(burned(m["ti"], -SPARK) * farthest(m["ti"]), m["reach"])
        self.assertGreater(m["ti"], 0)                                # after the spark and after TDC: the flame most of the way across
        self.assertGreater(burned(m["ti"], -SPARK) * farthest(m["ti"]) / farthest(m["ti"]), 0.6)


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class Moves(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            desk, phone = build_page(t, COLLECT, 1280), build_page(t, PHONE, 375)
            f = Path(t) / "run.html"
            f.write_text(desk, encoding="utf-8")
            (Path(t) / "phone.html").write_text(phone, encoding="utf-8")
            (Path(t) / "frame.html").write_text(FRAME, encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = run_browser(f, profile)
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                ph = run_browser(Path(t) / "frame.html", profile)
        found = re.search(r'<pre id="l9moves">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the moves did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))
        found = re.search(r'<pre id="l9phone">(.*?)</pre>', ph.stdout, re.S)
        if not found:
            raise AssertionError("the phone page did not report; stderr: " + ph.stderr[-500:])
        cls.phone = json.loads(html.unescape(found.group(1)))
        cls.model = race_model()

    def test_no_errors(self):
        self.assertEqual(self.out["errors"], [])
        self.assertEqual(self.phone["errors"], [])

    def check_run(self, r, rest, done, T):
        self.assertEqual(r["first"], rest)                                                    # the opening sentence first
        self.assertEqual((r["during"]["opacity"], r["during"]["events"], r["during"]["disabled"]), ("0", "none", "true"))
        self.assertTrue(all(s["text"].strip() for s in r["samples"]))                         # never empty
        self.assertEqual(r["fadeSaid"], done)
        self.assertEqual(r["saidAfter"], done)                                                # the sentence stays
        self.assertEqual((r["after"]["opacity"], r["after"]["events"], r["after"]["disabled"]), ("", "", "false"))
        self.assertEqual(r["layerAfter"], "none")
        self.assertGreater(r["fadeAt"], T + 2000)                                             # played, held, then faded
        self.assertGreater(r["goneAt"] - r["fadeAt"], 0.5 * FADE)

    # ---- the race
    def test_the_race_plays_once_and_leaves_its_sentence(self):
        self.check_run(self.out["race"], RACE_REST, RACE_DONE, RACE_T)
        self.check_run(self.out["race2"], RACE_REST, RACE_DONE, RACE_T)
        self.assertTrue(self.out["race"]["same"])

    def test_the_flame_and_the_piston_follow_the_formulas(self):
        s = [q for q in self.out["race"]["samples"]]
        self.assertGreater(len(s), 100)
        for q in s:
            th = q["at"]
            self.assertAlmostEqual(q["now"], th, places=6)
            self.assertAlmostEqual(q["crown"], P2(0, crown(th))[1], delta=0.011)
            r = burned(th, -SPARK) * farthest(th)
            if r > 0:
                self.assertEqual(q["front"]["c"], f"{GAP[0]},{GAP[1]}")
                self.assertAlmostEqual(q["front"]["r"], r, delta=0.011, msg=th)
            self.assertEqual(q["spark"], th < SPARK + 6, th)

    def test_the_meter_follows_the_rule_and_the_race_goes_both_ways(self):
        m = self.model
        races = {1: [q for q in self.out["race"]["samples"] if q["race"] == 1], 2: [q for q in self.out["race"]["samples"] if q["race"] == 2]}
        for q in races[1]:
            want = m["meter"](K1, min(q["at"], m["ta"]))
            self.assertAlmostEqual(q["m"], want, delta=1e-6)
            self.assertLess(q["m"], 1)
            self.assertIsNone(q["self"])
            self.assertAlmostEqual(q["fill"], round(want * 106, 2), delta=0.011)
        for q in races[2]:
            want = min(1, m["meter"](K2, q["at"]))
            self.assertAlmostEqual(q["m"], want, delta=1e-6)
            self.assertEqual(q["self"] is not None, q["at"] >= m["ti"], q["at"])
            if q["self"]:
                self.assertEqual(q["self"]["c"], f"{SELF_C[0]},{SELF_C[1]}")
                self.assertLess(q["front"]["r"], m["reach"])                    # the flame has not arrived
        # each race starts at the spark, the first runs to the normal panel's moment, the second until the star has lit
        for k, end in ((1, END1), (2, m["ti"] + LIT)):
            ats = [q["at"] for q in races[k]]
            self.assertAlmostEqual(ats[0], SPARK, delta=1.5)
            self.assertAlmostEqual(ats[-1], end, places=6)
            self.assertEqual(ats, sorted(ats))
        self.assertTrue(any(q["at"] >= m["ta"] for q in races[1]))
        self.assertTrue(any(m["ti"] + LIT > q["at"] >= m["ti"] for q in races[2]) or races[2][-1]["at"] >= m["ti"])

    def test_the_crank_turns_at_the_same_rate_in_both_races(self):
        m = self.model
        U = (END1 - SPARK) + HOLD + (m["ti"] + LIT - SPARK)
        rate = U / RACE_T                                                       # crank degrees per millisecond
        for q in self.out["race"]["samples"]:
            if q["race"] == 1 and q["at"] < END1:
                self.assertAlmostEqual(q["at"] - SPARK, rate * q["t"], delta=rate * 60)
            if q["race"] == 2 and q["at"] < m["ti"] + LIT:
                self.assertAlmostEqual(q["at"] - SPARK, rate * q["t"] - (END1 - SPARK) - HOLD, delta=rate * 60)

    def test_the_race_sentences_follow_the_race(self):
        for q in self.out["race"]["samples"]:
            if q["race"] == 1 and q["at"] < END1:
                self.assertEqual(q["text"], RACE_REST)
            if q["race"] == 2 and q["text"] != RACE_DONE:
                self.assertTrue(q["text"].startswith("Second race"), q["text"])

    def test_the_race_labels_touch_nothing(self):
        def hit(a, b, m=0.5):
            return a["x"] < b["x"] + b["w"] - m and b["x"] < a["x"] + a["w"] - m and a["y"] < b["y"] + b["h"] - m and b["y"] < a["y"] + a["h"] - m
        for q in self.out["race"]["samples"]:
            t = q["texts"]
            for i in range(len(t)):
                for j in range(i + 1, len(t)):
                    self.assertFalse(hit(t[i], t[j]), (t[i]["s"], t[j]["s"]))
            meter_bar = q["bar"]
            for b in t:
                if b["s"] not in ("the last of the mixture:", "how near to lighting by itself"):
                    self.assertFalse(hit(b, q["meterBox"]), b["s"])
                self.assertFalse(hit(b, meter_bar), b["s"])
            for b in q["parts"]:                                                # the meter and the words keep clear of the drawing's lines
                for m in [meter_bar] + t:
                    self.assertFalse(hit(m, b, 0), (m, b))

    def test_with_reduced_motion_the_race_shows_its_end_then_clears(self):
        r, m = self.out["raceStill"], self.model
        self.assertEqual(r["shown"], "")
        self.assertEqual((r["race"], r["m"]), (2, 1))
        self.assertAlmostEqual(r["at"], m["ti"] + LIT, places=6)
        self.assertIsNotNone(r["self"])
        self.assertEqual(r["said"], RACE_DONE)
        self.assertEqual((r["layerAfter"], r["saidAfter"]), ("none", RACE_DONE))
        self.assertTrue(r["same"])

    # ---- the sweep
    def test_the_sweep_plays_once_and_leaves_its_sentence(self):
        self.check_run(self.out["sweep"], SWEEP_REST, SWEEP_DONE, SWEEP_T)
        self.check_run(self.out["sweep2"], SWEEP_REST, SWEEP_DONE, SWEEP_T)
        self.assertTrue(self.out["sweep"]["same"])
        self.assertEqual(self.out["sweep"]["tAfter"], "none")

    def test_the_sweep_follows_the_model_at_every_moment(self):
        py, ty = py_scale(), ty_scale()
        s = self.out["sweep"]["samples"]
        self.assertGreater(len(s), 60)
        ns = [q["n"] for q in s]
        self.assertEqual(ns, sorted(ns))
        self.assertAlmostEqual(ns[0], LATE, delta=0.5)
        self.assertAlmostEqual(ns[-1], EARLY, places=6)
        for q in s[::3] + [s[-1]]:
            n = q["n"]
            c, w = cycle(n)
            want = [(f7x(th), py(p)) for th, p in c if F7["TH0"] - 1e-9 <= th <= F7["TH1"] + 1e-9]
            self.assertEqual(len(q["curve"]), len(want), n)
            for (x, y), (wx, wy) in zip(q["curve"], want):
                self.assertAlmostEqual(x, wx, delta=0.011)
                self.assertAlmostEqual(y, wy, delta=0.011)
            self.assertAlmostEqual(q["spark"][0], f7x(-n), delta=0.011)
            self.assertAlmostEqual(q["spark"][1], py(motored(-n)), delta=0.011)
            self.assertAlmostEqual(q["dot"][0], tqx(n), delta=0.011)
            self.assertAlmostEqual(q["dot"][1], ty(w), delta=0.011)
            passed = [k * 0.5 for k in range(0, 91) if k * 0.5 < n - 1e-9]
            self.assertEqual(len(q["trail"]), len(passed) + 1)
            for (x, y), k in zip(q["trail"], passed):
                self.assertAlmostEqual(x, tqx(k), delta=0.011)
                self.assertAlmostEqual(y, ty(cycle(k)[1]), delta=0.011)
            self.assertEqual((q["tshown"], q["topacity"]), ("", q["opacity"]))          # the torque part goes with the pressure part

    def test_the_sweep_rate_is_steady_and_the_torque_climbs_then_falls(self):
        s = self.out["sweep"]["samples"]
        for q in s:
            if q["n"] < EARLY:
                self.assertAlmostEqual(q["n"], EARLY * q["t"] / SWEEP_T, delta=EARLY * 60 / SWEEP_T)
        ys = [(q["n"], q["dot"][1]) for q in s]
        before = [y for n, y in ys if n <= BEST]
        after = [y for n, y in ys if n >= BEST]
        self.assertTrue(all(b <= a + 1e-6 for a, b in zip(before, before[1:])))       # up the screen while it climbs
        self.assertTrue(all(b >= a - 1e-6 for a, b in zip(after, after[1:])))
        peaks = [max(p for _, p in cycle(n)[0]) for n in (0, 10, 22, 35, 45)]
        self.assertEqual(peaks, sorted(peaks))                                          # "its peak rose"

    def test_the_moving_curve_runs_through_no_label(self):
        labels = [b for b in self.out["sweepLabels"] if not re.fullmatch(r"\d+|TDC", b["s"].strip())]
        def through(p, q, b):
            for k in range(11):
                x, y = p[0] + (q[0] - p[0]) * k / 10, p[1] + (q[1] - p[1]) * k / 10
                if b["x"] + 0.5 < x < b["x"] + b["w"] - 0.5 and b["y"] + 0.5 < y < b["y"] + b["h"] - 0.5:
                    return True
            return False
        for q in self.out["sweep"]["samples"]:
            c = q["curve"]
            for b in labels:
                self.assertFalse(any(through(c[i], c[i + 1], b) for i in range(len(c) - 1)), (q["n"], b["s"]))

    def test_with_reduced_motion_the_sweep_shows_its_end_then_clears(self):
        r = self.out["sweepStill"]
        self.assertEqual(r["shown"], "")
        self.assertAlmostEqual(r["n"], EARLY, places=6)
        self.assertEqual(r["said"], SWEEP_DONE)
        self.assertEqual((r["layerAfter"], r["saidAfter"]), ("none", SWEEP_DONE))
        self.assertTrue(r["same"])

    # ---- on a phone
    def test_on_a_phone_the_button_and_the_moving_parts_fit_on_the_screen(self):
        self.assertGreaterEqual(self.phone["width"], 375 - 20)                           # the frame is 375 wide, less any scroll bar
        for k in ("race", "sweep"):
            self.assertLess(self.phone[k]["height"], 812 - 16, k)


if __name__ == "__main__":
    unittest.main()
