"""The one-press moves in the Lesson 3 drawings: "Lay the inertia force on the gas force" (rod-load), "Run both at the same
piston speed" (stroke-speed) and "Double the rpm" (twice-rpm), and the physical facts of the two new drawings.

With a browser on this machine, the lesson page is built into a temporary folder and each move is pressed the way a reader
would press it. What the drawing shows is compared with arithmetic done here, independently of the figure code:

- rod-load: at every crank position and across the speed and load sliders (no speed, low, high; light and full load), the
  copy of the inertia bar starts at the tip of the gas bar and points the way the inertia force acts, and what is left,
  measured from zero, is exactly the row's own load bar, from the illustrative model of claim FIG-L03-C03. That includes
  TDC on the exhaust stroke, where the gas force is smaller than the inertia force and the end falls on the pulled side.
- stroke-speed: the two cylinders have the same displacement (bore squared times stroke), strokes 3 to 2, the same rod
  ratio, stroke = 2 x crank radius; during the run the short crank has turned 1.5 times as far as the tall one, and each
  bar is the real slider-crank distance at that moment; at the end 2 and 3 turns, 12 units each, both back at TDC.
- twice-rpm: the speed curve is zero at BDC and TDC, up before TDC and down after, largest before 90 degrees, and its slope
  at TDC is r omega^2 (1 + r/l) on the drawing's scale; doubled, the copy is the same curve half as long and twice as tall,
  and its slope triangle has half the run and twice the rise.

Each move must hide its button while it plays, leave its sentence, bring the button back and leave nothing on the drawing;
moving another control of the figure ends a move cleanly; with reduced motion the end state shows, then clears. Without
Edge, Chrome or Chromium the browser tests are skipped."""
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

# rod-load (l03-figures.js and claim FIG-L03-C03): zero line, pixels per unit, row heights, bar offsets in a row
Z, S, RR_LOAD = 180, 1.8, 3.5
ROW_Y = {"fire": 40, "exh": 140, "bdc": 240}
GAS_DY, INERTIA_DY, NET_DY = 16, 36, 56
# stroke-speed: crank axis height, drawing px per unit, bar px per unit, rod ratio, strokes in units
YC, U, DU, RR = 318, 30, 20, 3.5
STROKES = {"tall": 3, "short": 2}
# twice-rpm: TDC on the drawing, px per turn, px per (crank radius x angular speed), slope-triangle run
X0, Y0, W, VY, RUN = 210, 120, 340, 40, 40

LAY_FIRE = ("At TDC the inertia force points back toward the pulled side and lies back over the gas bar; what is left, "
            "from zero, is the load on the rod: still pushed (compression), by less than the gas force.")
LAY_EXH = ("At TDC on the exhaust stroke there is almost no gas force, so the inertia force, laid on from zero, ends on the "
           "pulled side: the rod is pulled (tension) by the whole inertia force.")
LAY_BDC = ("At BDC the inertia force points the same way as the gas force and adds on; at the end of the intake stroke there "
           "is almost no gas force, so the rod is pushed by the inertia force alone.")
LAY_NONE = "The engine is barely turning, so there is almost no inertia force to lay on: the load on the rod is the gas force alone"
RUN_SAID = ("Both pistons travelled 12 units in the same time, so their mean piston speeds are equal, but the short-stroke "
            "crank made 3 turns to the long-stroke crank's 2.")
DOUBLE_SAID = ("At twice the rpm the same part of the turn takes half the time and every speed is twice as high, so at TDC the "
               "speed changes twice as much in half the time: the slope, which is the acceleration, is four times as steep.")
# (position, speed slider, load slider)
CASES = [("fire", 90, 100), ("fire", 100, 0), ("fire", 40, 50), ("exh", 90, 100), ("exh", 100, 0), ("exh", 30, 60),
         ("bdc", 90, 100), ("bdc", 100, 0), ("bdc", 50, 0), ("fire", 0, 50), ("exh", 0, 0), ("bdc", 0, 100)]


def model(pos, speed, load):
    """Gas, signed inertia and load on the rod (compression positive) for one row, from claim FIG-L03-C03."""
    sp, ld = speed / 100, load / 100
    gas = 60 + 60 * ld if pos == "fire" else 0
    inertia = -20 * sp * sp * (1 + 1 / RR_LOAD) if pos != "bdc" else 20 * sp * sp * (1 - 1 / RR_LOAD)
    return gas, inertia, gas + inertia


def pin_height(th, r, R):
    t = math.radians(th)
    return r * math.cos(t) + math.sqrt((R * r) ** 2 - (r * math.sin(t)) ** 2)


def travelled(th, r, R):
    """Distance the piston pin has moved since TDC, for a crank angle th in degrees (may pass 360)."""
    f = math.floor(th / 360)
    t = th - 360 * f
    s = lambda a: pin_height(a, r, R)
    return f * 4 * r + (s(0) - s(t) if t <= 180 else 2 * r + s(t) - s(180))


def up_speed(th, R):
    """Upward piston speed in units of crank radius x angular speed (derivative of the pin height, by a small step)."""
    e = 1e-4
    return (pin_height(th + e, 1, R) - pin_height(th - e, 1, R)) / math.radians(2 * e)


COLLECT = r"""<script>
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS };
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (ok, max = 20000) => { const t = performance.now(); while (!ok() && performance.now() - t < max) await wait(40); return ok(); };
  const set = (input, v) => { input.value = v; input.dispatchEvent(new Event("input", { bubbles: true })); };
  const btnState = b => ({ opacity: b.style.opacity, events: b.style.pointerEvents, disabled: b.getAttribute("aria-disabled"),
    focused: document.activeElement === b, visible: b.checkVisibility(), text: b.textContent.trim() });
  const shown = n => { for (let e = n; e && e.nodeType === 1; e = e.parentNode) { const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return false; } return true; };
  const drawn = f => [...f.querySelectorAll(".fig-engine svg *")].filter(n => !n.children.length && shown(n))
    .map(n => n.tagName + [...n.attributes].filter(a => a.name !== "class").map(a => a.name + "=" + a.value).join(" ") + n.textContent).join("\n");
  const box = r => ({ x: +r.getAttribute("x"), y: +r.getAttribute("y"), w: +r.getAttribute("width"), h: +r.getAttribute("height") });
  const moving = f => [...f.querySelectorAll(".fig-move")].some(shown);
  async function press(f, sel, read, during, said = '[data-r="state"]') {
    const b = f.querySelector(sel), state = f.querySelector(said);
    b.focus(); b.click();
    const r = { during: btnState(b), samples: [] };
    const layer = f.querySelector(".fig-move");
    if (during) while (parseFloat(layer.style.opacity) >= 1 && !state.textContent.startsWith(during.until)) { r.samples.push(during.read()); await wait(97); }
    const done = await until(() => parseFloat(layer.style.opacity) < 1);
    r.said = state.textContent; r.atEnd = done && read();
    r.layerAtEnd = moving(f);
    await until(() => b.getAttribute("aria-disabled") === "false");
    r.after = btnState(b);
    r.layerAfter = moving(f);
    r.stateAfter = state.textContent;
    return r;
  }
  // ---- rod-load
  { const f = fig("rod-load"), spd = f.querySelector('input[data-a="spd"]'), ld = f.querySelector('input[data-a="load"]');
    const row = k => { const g = f.querySelector(`[data-row="${k}"]`), rect = p => box(g.querySelector(`g[data-part="${p}"] rect`));
      return { gas: rect("gas"), inertia: rect("inertia"), net: rect("net") }; };
    const read = () => { const [c, l] = f.querySelectorAll(".fig-move rect"); return { copy: box(c), left: box(l), leftShown: shown(l), copyShown: shown(c) }; };
    out.lay = [];
    for (const [pos, s, l] of CASES) {
      set(spd, s); set(ld, l);
      f.querySelector(`[data-pos="${pos}"]`).click();
      const before = drawn(f);
      const r = await press(f, '[data-m="lay"]', read, null, '[data-r="said"]');
      Object.assign(r, { pos, s, l, row: row(pos), sameAfter: drawn(f) === before });
      out.lay.push(r);
    }
    // moving a slider, or choosing another position, during the move ends it
    const b = f.querySelector('[data-m="lay"]');
    out.layStop = {};
    for (const [name, act] of [["slider", () => set(spd, 70)], ["position", () => f.querySelector('[data-pos="fire"]').click()]]) {
      b.click(); await wait(600);
      const mid = moving(f);
      act();
      out.layStop[name] = { mid, layer: moving(f), button: btnState(b) };
      await wait(5000);
      out.layStop[name].later = moving(f);
    }
    // with reduced motion: the end state at once, then cleared
    const mm = window.matchMedia;
    window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
    set(spd, 90); set(ld, 100); f.querySelector('[data-pos="exh"]').click();
    b.click(); await wait(100);
    out.layStill = { end: read(), net: row("exh").net, layer: moving(f), said: f.querySelector('[data-r="said"]').textContent };
    await until(() => b.getAttribute("aria-disabled") === "false");
    out.layStill.layerAfter = moving(f);
    window.matchMedia = mm;
  }
  // ---- stroke-speed
  { const f = fig("stroke-speed");
    const parts = name => [...f.querySelectorAll(`g[data-part="${name}"][role="img"]`)];
    const cyl = i => {
      const crank = parts("crank")[i], circles = crank.querySelectorAll("circle");
      return { piston: box(parts("piston")[i].querySelector("rect")), pin: { x: +parts("piston")[i].querySelector("circle").getAttribute("cx"), y: +parts("piston")[i].querySelector("circle").getAttribute("cy") },
        cp: { x: +circles[0].getAttribute("cx"), y: +circles[0].getAttribute("cy") }, axis: { x: +circles[1].getAttribute("cx"), y: +circles[1].getAttribute("cy") },
        walls: [...parts("wall")[i].querySelectorAll("rect")].map(box),
        stroke: [...parts("stroke")[i].querySelectorAll("line")].map(l => ({ x1: +l.getAttribute("x1"), y1: +l.getAttribute("y1"), x2: +l.getAttribute("x2"), y2: +l.getAttribute("y2") })),
        strokeText: parts("stroke")[i].querySelector("text").textContent,
        frame: box(parts("travel")[i].querySelector("rect")),
        marks: [...parts("travel")[i].querySelectorAll("line")].map(l => +l.getAttribute("y1")) };
    };
    out.cyl = [cyl(0), cyl(1)];
    const dyn = () => { const fills = [...f.querySelectorAll(".fig-move > rect")], counts = [...f.querySelectorAll('.fig-move [data-part="turns"] text')];
      return [0, 1].map(i => { const c = parts("crank")[i].querySelector("circle");
        return { cp: { x: +c.getAttribute("cx"), y: +c.getAttribute("cy") }, fill: box(fills[i]), count: counts[i].textContent }; }); };
    const before = drawn(f);
    out.run = await press(f, '[data-m="run"]', dyn, { read: dyn, until: "Both" });
    out.run.sameAfter = drawn(f) === before;
    out.runRest = dyn();
  }
  // ---- twice-rpm
  { const f = fig("twice-rpm");
    const ptsOf = s => s.trim().split(/\s+/).map(p => p.split(",").map(Number));
    out.base = ptsOf(f.querySelector('g[data-part="curve"][role="img"] polyline').getAttribute("points"));
    out.baseTri = ptsOf(f.querySelector('g[data-part="slope"][role="img"] polygon').getAttribute("points"));
    const read = () => ({ copy: ptsOf(f.querySelector(".fig-move polyline").getAttribute("points")), tri: ptsOf(f.querySelector(".fig-move polygon").getAttribute("points")),
      labels: [...f.querySelectorAll(".fig-move text")].filter(shown).map(t => t.textContent) });
    const before = drawn(f);
    out.dbl = await press(f, '[data-m="double"]', read);
    out.dbl.sameAfter = drawn(f) === before;
    const mm = window.matchMedia;
    window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
    const b = f.querySelector('[data-m="double"]');
    b.click(); await wait(100);
    out.dblStill = { end: read(), layer: moving(f) };
    await until(() => b.getAttribute("aria-disabled") === "false");
    out.dblStill.layerAfter = moving(f);
    window.matchMedia = mm;
  }
  const pre = document.createElement("pre"); pre.id = "l3result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""


class Records(unittest.TestCase):
    def test_each_move_has_its_claim(self):
        claims = json.loads((COURSE / "claims" / "FIG-L03.json").read_text(encoding="utf-8"))["claims"]
        where = " ".join(c["where"] for c in claims)
        for words in ("'Lay the inertia force on the gas force' button", "'Run both at the same piston speed' button",
                      "'Double the rpm' button", "strokeSpeed (cylinders, bore and stroke dimensions"):
            self.assertIn(words, where)

    def test_the_looks_name_the_buttons_and_the_figures_are_placed(self):
        figs = {f["id"]: f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                for f in s["figures"]}
        self.assertIn("Lay the inertia force on the gas force", figs["rod-load"]["look"])
        self.assertIn("Run both at the same piston speed", figs["stroke-speed"]["look"])
        self.assertIn("Double the rpm", figs["twice-rpm"]["look"])
        self.assertIn("example", figs["stroke-speed"]["about"])
        lesson = (COURSE / "lessons" / "L03.md").read_text(encoding="utf-8")
        page = (COURSE / "pages" / "L03.html").read_text(encoding="utf-8")
        for fid in ("stroke-speed", "twice-rpm"):
            self.assertIn(figs[fid]["after_text"], lesson)
            self.assertIn(f'<figure-slot id="{fid}"></figure-slot>', page)

    def test_the_new_figures_give_no_number_of_the_worked_example_or_the_bank(self):
        code = (COURSE / "visuals" / "l03-figures.js").read_text(encoding="utf-8")
        start = code.index("same displacement, same mean piston speed")
        new = code[start:code.index("K.register(", start)]
        figs = {f["id"]: f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                for f in s["figures"]}
        text = new + " ".join(figs[i][k] for i in ("stroke-speed", "twice-rpm") for k in ("caption", "look", "about") if k in figs[i])
        for n in ("127", "96", "106", "105", "115", "1.32", "1.69", "2600", "1.5625", "1.56", "15%", "25%"):
            self.assertNotRegex(text, rf"(?<![\d.]){re.escape(n)}(?![\d])", n)
        self.assertNotRegex(text, r"\d\s*mm\b")


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class Moves(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L03") if p.stem == "L03")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", COLLECT.replace("CASES", json.dumps(CASES)) + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                                      "--virtual-time-budget=400000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=400, encoding="utf-8")
        found = re.search(r'<pre id="l3result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))

    def test_no_errors_while_pressing_the_buttons(self):
        self.assertEqual(self.out["errors"], [])

    def check_button(self, r, text):
        d, a = r["during"], r["after"]
        self.assertEqual((d["opacity"], d["events"], d["disabled"], d["focused"]), ("0", "none", "true", True), text)
        self.assertEqual((a["opacity"], a["events"], a["disabled"], a["visible"], a["text"]), ("", "", "false", True, text))
        self.assertTrue(r["layerAtEnd"], text)
        self.assertFalse(r["layerAfter"], text)
        self.assertTrue(r["sameAfter"], text)
        self.assertEqual(r["stateAfter"], r["said"], text)                                    # the sentence stays

    # ---- rod-load: the inertia force laid on the gas force
    def test_the_drawn_bars_follow_the_model(self):
        for r in self.out["lay"]:
            gas, inertia, net = model(r["pos"], r["s"], r["l"])
            y = ROW_Y[r["pos"]]
            for name, v, dy in (("gas", gas, GAS_DY), ("inertia", inertia, INERTIA_DY), ("net", net, NET_DY)):
                b = r["row"][name]
                self.assertAlmostEqual(b["y"], y + dy, places=2)
                self.assertAlmostEqual(b["w"], max(0.5, abs(v) * S), delta=0.01, msg=(r["pos"], name))
                self.assertAlmostEqual(b["x"], Z if v >= 0 else Z - abs(v) * S, delta=0.01, msg=(r["pos"], name))

    def test_the_copy_starts_at_the_tip_of_the_gas_bar_and_points_the_way_it_acts(self):
        for r in self.out["lay"]:
            gas, inertia, net = model(r["pos"], r["s"], r["l"])
            c, key = r["atEnd"]["copy"], (r["pos"], r["s"], r["l"])
            self.assertTrue(r["atEnd"]["copyShown"], key)
            self.assertAlmostEqual(c["y"], ROW_Y[r["pos"]] + GAS_DY, places=2, msg=key)    # on the gas bar's line
            self.assertAlmostEqual(c["w"], max(0.5, abs(inertia) * S), delta=0.02, msg=key)  # as long as the inertia bar
            tip = Z + gas * S
            if abs(inertia) >= 0.5:
                if r["pos"] == "bdc":                                                         # points to the pushed side
                    self.assertAlmostEqual(c["x"], tip, delta=0.02, msg=key)
                else:                                                                         # points to the pulled side
                    self.assertAlmostEqual(c["x"] + c["w"], tip, delta=0.02, msg=key)

    def test_what_is_left_is_the_load_on_the_rod_and_covers_the_third_bar(self):
        for r in self.out["lay"]:
            gas, inertia, net = model(r["pos"], r["s"], r["l"])
            left, bar, key = r["atEnd"]["left"], r["row"]["net"], (r["pos"], r["s"], r["l"])
            self.assertTrue(r["atEnd"]["leftShown"], key)
            for k in ("x", "y", "w", "h"):
                self.assertAlmostEqual(left[k], bar[k], delta=0.02, msg=(key, k))
            end = Z + net * S                                                                 # measured from zero
            if abs(net * S) >= 0.5:
                self.assertAlmostEqual(left["x"] if net < 0 else left["x"] + left["w"], end, delta=0.02, msg=key)
                self.assertAlmostEqual(left["x"] + left["w"] if net < 0 else left["x"], Z, delta=0.02, msg=key)
            if r["pos"] == "fire":
                self.assertGreater(end, Z, key)                                               # firing TDC: still pushed
                self.assertLessEqual(end, Z + gas * S + 1e-6, key)                            # lies back over the gas bar
            elif r["pos"] == "exh" and r["s"]:
                self.assertLess(gas, -inertia, key)                                           # gas force smaller than inertia
                self.assertLess(end, Z, key)                                                  # ends on the pulled side
            elif r["pos"] == "bdc":
                self.assertGreaterEqual(end, Z + gas * S, key)                                # adds on

    def test_the_sentence_fits_the_case(self):
        for r in self.out["lay"]:
            gas, inertia, net = model(r["pos"], r["s"], r["l"])
            key = (r["pos"], r["s"], r["l"])
            if abs(inertia) < 0.5:
                self.assertTrue(r["said"].startswith(LAY_NONE), key)
                self.assertEqual(r["said"].endswith("about zero here."), gas < 0.5, key)
            else:
                self.assertEqual(r["said"], {"fire": LAY_FIRE, "exh": LAY_EXH, "bdc": LAY_BDC}[r["pos"]], key)

    def test_the_lay_button_goes_and_comes_back(self):
        for r in self.out["lay"]:
            self.check_button(r, "Lay the inertia force on the gas force")

    def test_another_control_ends_the_lay_move(self):
        for name, s in self.out["layStop"].items():
            self.assertTrue(s["mid"], name)
            self.assertFalse(s["layer"], name)
            self.assertFalse(s["later"], name)
            self.assertEqual((s["button"]["opacity"], s["button"]["disabled"], s["button"]["visible"]), ("", "false", True), name)

    def test_with_reduced_motion_the_lay_move_shows_the_end_then_clears(self):
        s = self.out["layStill"]
        self.assertTrue(s["layer"])
        for k in ("x", "y", "w"):
            self.assertAlmostEqual(s["end"]["left"][k], s["net"][k], delta=0.02)
        self.assertEqual(s["said"], LAY_EXH)
        self.assertFalse(s["layerAfter"])

    # ---- stroke-speed: the drawing at rest
    def test_the_two_cylinders_have_the_same_displacement(self):
        tall, short = self.out["cyl"]
        r = [YC - c["cp"]["y"] for c in (tall, short)]
        self.assertAlmostEqual(r[0] / r[1], 3 / 2, places=6)                                   # strokes 3 to 2
        self.assertAlmostEqual(r[0], STROKES["tall"] / 2 * U, places=2)
        for c, rr in zip((tall, short), r):
            self.assertAlmostEqual(c["cp"]["x"], c["axis"]["x"], places=2)                      # at TDC: crankpin straight above the axis
            self.assertAlmostEqual(c["pin"]["x"], c["axis"]["x"], places=2)                     # the pin moves on the cylinder's center line
            self.assertAlmostEqual((c["cp"]["y"] - c["pin"]["y"]) / rr, RR, places=4)          # rod 3.5 crank radii, the same for both
            inner = sorted(c["walls"][:2], key=lambda w: w["x"])
            bore = inner[1]["x"] - (inner[0]["x"] + inner[0]["w"])
            self.assertAlmostEqual(c["piston"]["w"], bore, places=2)                           # the piston fills the bore
            self.assertAlmostEqual(c["piston"]["x"], inner[0]["x"] + inner[0]["w"], places=2)
            c["bore"] = bore
        self.assertAlmostEqual(tall["bore"] ** 2 * r[0], short["bore"] ** 2 * r[1], delta=1e-3 * tall["bore"] ** 2 * r[0])
        self.assertAlmostEqual(short["bore"] / tall["bore"], math.sqrt(1.5), places=4)
        self.assertGreater(short["bore"], tall["bore"])
        self.assertLess(short["piston"]["w"] / (2 * r[1]), 1.5)

    def test_the_stroke_is_marked_from_tdc_to_bdc(self):
        for c, (k, n) in zip(self.out["cyl"], STROKES.items()):
            rr = YC - c["cp"]["y"]
            crown = c["piston"]["y"]
            dim = next(l for l in c["stroke"] if l["x1"] == l["x2"])
            self.assertAlmostEqual(dim["y1"], crown + 2, places=2)
            self.assertAlmostEqual(dim["y2"], crown + 2 * rr - 2, places=2)                     # crown at TDC to crown at BDC = 2r
            self.assertEqual(c["strokeText"], f"stroke {n}")
            walls = c["walls"]
            self.assertTrue(all(w["y"] + w["h"] >= crown + 2 * rr + c["piston"]["h"] for w in walls[:2]), k)   # the walls reach the BDC skirt

    def test_the_bars_share_a_base_and_a_scale(self):
        tall, short = self.out["cyl"]
        for c, n in zip((tall, short), STROKES.values()):
            self.assertEqual((c["frame"]["y"] + c["frame"]["h"], c["frame"]["h"]), (YC, 12 * DU))
            self.assertEqual(sorted(c["marks"]), sorted(YC - d * DU for d in range(n, 12, n)))  # a mark at every stroke

    # ---- stroke-speed: the run
    def test_the_run_keeps_the_same_piston_speed_and_shows_real_distances(self):
        samples, ratios = self.out["run"]["samples"], []
        self.assertGreater(len(samples), 10)
        for s in samples:
            ths = []
            for c, d, n in zip(self.out["cyl"], s, STROKES.values()):
                rr = n / 2 * U
                th = math.degrees(math.atan2(d["cp"]["x"] - c["axis"]["x"], YC - d["cp"]["y"])) % 360
                turns = int(d["count"].split(": ")[1])
                if min(th, 360 - th) < 1:
                    break                                                                        # the counter's step falls here
                ths.append(360 * turns + th)
                self.assertAlmostEqual(math.hypot(d["cp"]["x"] - c["axis"]["x"], YC - d["cp"]["y"]), rr, delta=0.02)
                self.assertAlmostEqual(d["fill"]["h"], travelled(360 * turns + th, n / 2, RR) * DU, delta=0.15)
                self.assertAlmostEqual(d["fill"]["y"] + d["fill"]["h"], YC, delta=0.01)
            else:
                self.assertAlmostEqual(ths[1], 1.5 * ths[0], delta=0.3)                        # 3 turns to 2: the same mean piston speed
                if s[0]["fill"]["h"] > 5:
                    ratios.append(s[1]["fill"]["h"] / s[0]["fill"]["h"])
        self.assertGreater(max(ratios) - min(ratios), 0.05)                                     # uneven, not in a fixed proportion

    def test_the_run_ends_at_2_and_3_turns_and_12_units_each(self):
        r = self.out["run"]
        self.assertEqual(r["said"], RUN_SAID)
        self.assertEqual([d["count"] for d in r["atEnd"]], ["turns: 2", "turns: 3"])
        self.assertEqual(travelled(720, 1.5, RR), 12.0)
        self.assertAlmostEqual(travelled(1080, 1.0, RR), 12.0, places=9)
        for c, d in zip(self.out["cyl"], r["atEnd"]):
            self.assertAlmostEqual(d["fill"]["h"], 12 * DU, delta=0.01)
            self.assertAlmostEqual(d["cp"]["x"], c["cp"]["x"], delta=0.01)                     # back at TDC
            self.assertAlmostEqual(d["cp"]["y"], c["cp"]["y"], delta=0.01)
        self.check_button(r, "Run both at the same piston speed")
        self.assertEqual([d["fill"]["h"] for d in self.out["runRest"]], [0, 0])

    # ---- twice-rpm
    def test_the_speed_curve_is_the_piston_motion(self):
        base = self.out["base"]
        self.assertEqual(len(base), 181)
        for (x, y), th in zip(base, range(-180, 181, 2)):
            self.assertAlmostEqual(x, X0 + W * th / 360, delta=0.01)
            self.assertAlmostEqual(y, Y0 - VY * up_speed(th, RR), delta=0.02)
        mid = base[90]
        self.assertEqual(mid, [X0, Y0])                                                          # zero at TDC
        self.assertAlmostEqual(base[0][1], Y0, delta=0.01); self.assertAlmostEqual(base[-1][1], Y0, delta=0.01)   # and at BDC
        self.assertTrue(all(y < Y0 for x, y in base[1:90]))                                    # going up before TDC
        self.assertTrue(all(y > Y0 for x, y in base[91:-1]))                                   # going down after
        peak = max(range(181), key=lambda i: abs(base[i][1] - Y0))
        self.assertLess(abs(range(-180, 181, 2)[peak]), 90)                                    # fastest nearer TDC than mid-turn

    def test_the_slope_triangle_sits_on_the_tangent_at_tdc(self):
        k = VY * (1 + 1 / RR) * 2 * math.pi / W                                                # r w^2 (1 + r/l), drawn
        base = self.out["base"]
        self.assertAlmostEqual((base[91][1] - base[89][1]) / (base[91][0] - base[89][0]), k, delta=0.005 * k)
        (ax, ay), (bx, by), (cx, cy) = self.out["baseTri"]
        self.assertEqual(((ax, ay), (bx, by)), ((X0, Y0), (X0 + RUN, Y0)))
        self.assertAlmostEqual(cx, X0 + RUN, places=2)
        self.assertAlmostEqual((cy - ay) / (cx - ax), k, delta=0.01)

    def test_doubling_makes_the_curve_half_as_long_and_twice_as_tall(self):
        r = self.out["dbl"]
        self.assertEqual(r["said"], DOUBLE_SAID)
        copy, base = r["atEnd"]["copy"], self.out["base"]
        self.assertEqual(len(copy), len(base))
        for (x, y), (bx, by) in zip(copy, base):
            self.assertAlmostEqual(x, X0 + (bx - X0) / 2, delta=0.02)
            self.assertAlmostEqual(y, Y0 + (by - Y0) * 2, delta=0.02)
        self.assertAlmostEqual(copy[0][0] - copy[-1][0], (base[0][0] - base[-1][0]) / 2, delta=0.02)

    def test_the_doubled_slope_is_four_times_as_steep(self):
        k = VY * (1 + 1 / RR) * 2 * math.pi / W
        (ax, ay), (bx, by), (cx, cy) = self.out["dbl"]["atEnd"]["tri"]
        (bax, bay), (bbx, bby), (bcx, bcy) = self.out["baseTri"]
        run, rise = ax - bx, ay - cy
        self.assertEqual((ax, ay), (X0, Y0))
        self.assertAlmostEqual(by, Y0, places=2)
        self.assertAlmostEqual(cx, bx, places=2)
        self.assertAlmostEqual(run, (bbx - bax) / 2, delta=0.02)                               # half the time
        self.assertAlmostEqual(rise, 2 * (bcy - bay), delta=0.02)                              # twice the change of speed
        self.assertAlmostEqual((rise / run) / k, 4, delta=0.01)
        self.assertEqual(sorted(self.out["dbl"]["atEnd"]["labels"]), sorted(["½", "× 2", "at twice that rpm"]))

    def test_the_double_button_goes_and_comes_back(self):
        self.check_button(self.out["dbl"], "Double the rpm")
        s = self.out["dblStill"]
        self.assertTrue(s["layer"])
        self.assertAlmostEqual(s["end"]["tri"][1][0], X0 - RUN / 2, delta=0.02)
        self.assertFalse(s["layerAfter"])


if __name__ == "__main__":
    unittest.main()
