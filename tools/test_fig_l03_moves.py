"""The one-press moves in the Lesson 3 drawings: "Lay the inertia force on the gas force" (rod-load), "Run both at the same
mean piston speed" (stroke-speed) and "Double the rpm" (twice-rpm), and the physical facts of the two new drawings.

With a browser on this machine, the lesson page is built into a temporary folder and each move is pressed the way a reader
would press it. What the drawing shows is compared with arithmetic done here, independently of the figure code:

- rod-load: at every crank position and across the speed and load sliders (no speed, low, high; light and full load), the
  copy of the inertia bar starts at the tip of the gas bar and points the way its effect on the rod goes, and what is left,
  measured from zero, is exactly the row's own load bar, from the illustrative model of claim FIG-L03-C03. That includes
  TDC on the exhaust stroke, where the gas force is smaller than the inertia force and the end falls on the pulled side.
  The ending sentence says what the inertia part does to the load (adds, takes away, pulls), with no direction for the
  inertia force, and it clears as soon as the position, a row or a slider changes, also during the move. The parts that
  carry the load are outlined, and the shell filled, in the arrow's colour.
- labels: in the acceleration drawing (every degree, every rod length) and the big end, no leader runs through another
  label's dot.
- stroke-speed: the two cylinders have the same displacement (bore squared times stroke), strokes 3 to 2, the same rod
  ratio, stroke = 2 x crank radius; during the run the short crank has turned 1.5 times as far as the tall one, and each
  bar is the real slider-crank distance at that moment; at the end 2 and 3 turns, 12 units each, both back at TDC.
- twice-rpm: one reversal (mid-stroke up to mid-stroke down) changes the speed by exactly 2 r omega for any rod; the move
  pauses with the block twice as tall, then half as wide; the ramp keeps the block's steepness at every moment; at the end it
  reaches the top of four stacked unit blocks, counted 1 to 4; past the doubled block the ramp is dashed, and "in half the
  time" has gone by then. No two labels overlap at any moment of the move, and the
  labels are at least as large, for the drawing's width, as the rod-load figure's.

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
# twice-rpm: origin of the axes, unit block (one reversal) width and height, x of the stack
X0, Y0, WU, HU, SX = 70, 296, 140, 62, 234

# The ending sentences say what the inertia part does to the load on the rod, never which way the inertia force points:
# the lesson defines that force as the one the reversal needs (toward the crank at TDC, away from it at BDC).
LAY_FIRE = ("At TDC the inertia part takes away from the push on the rod: the gas force supplies the piston's reversal, and "
            "what is left still pushes the rod (compression), by less than the gas force.")
LAY_EXH = ("At TDC on the exhaust stroke there is almost no gas force to take the inertia part away from, so it pulls on the "
           "rod: the rod is pulled (tension) by the whole inertia force.")
LAY_BDC = ("At BDC the inertia part adds to the push on the rod: the rod has to push the piston up for its reversal. At the "
           "end of the intake stroke there is almost no gas force, so all of the push comes from the reversal.")
LAY_NONE = "The engine is barely turning, so the inertia part is almost zero: the load on the rod is the gas force alone"
DIRECTION_WORDS = ("points", "toward", "same way", "opposite")
RUN_SAID = ("Both pistons travelled 12 units in the same time, so their mean piston speeds are equal, but the short-stroke "
            "crank made 3 turns to the long-stroke crank's 2.")
DOUBLE_SAID = ("At twice the rpm the speed changes twice as much in half the time; in the same time that is four times as much, "
               "so the acceleration, and the force, is four times as large.")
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
    const saidLine = f.querySelector('[data-r="said"]');
    out.layStop = {};
    for (const [name, act] of [["slider", () => set(spd, 70)], ["load", () => set(ld, 20)], ["position", () => f.querySelector('[data-pos="fire"]').click()]]) {
      b.click(); await wait(600);
      const mid = moving(f);
      act();
      out.layStop[name] = { mid, layer: moving(f), button: btnState(b), said: saidLine.textContent };
      await wait(5000);
      Object.assign(out.layStop[name], { later: moving(f), saidLater: saidLine.textContent });
    }
    // after a finished move the sentence stays only until the case changes
    out.layClear = {};
    for (const [name, act] of [["slider", () => set(spd, 20)], ["load", () => set(ld, 80)], ["position", () => f.querySelector('[data-pos="exh"]').click()],
                               ["row", () => f.querySelector('[data-row="bdc"]').dispatchEvent(new MouseEvent("click", { bubbles: true }))]]) {
      set(spd, 90); f.querySelector('[data-pos="fire"]').click();
      const r = await press(f, '[data-m="lay"]', read, null, '[data-r="said"]');
      act();
      out.layClear[name] = { before: r.stateAfter, after: saidLine.textContent, shown: shown(saidLine) };
    }
    // the parts that carry the load, at 390 px: outlined, and the shell filled, in the arrow's colour
    const bigSvg = f.querySelectorAll("svg")[1];
    const look = name => [...bigSvg.querySelectorAll(`g[data-part="${name}"][role="img"] > *`)].map(n => { const cs = getComputedStyle(n); return { sw: cs.strokeWidth, stroke: cs.stroke, fill: cs.fill }; });
    const arrow = () => getComputedStyle(bigSvg.querySelector('g[data-part="load"][role="img"] > line')).stroke;   // the arrow's colour, resolved here
    out.carry = {};
    set(spd, 90); set(ld, 100);
    f.querySelector('[data-pos="fire"]').click(); out.carry.ink = arrow(); out.carry.push = { shellU: look("shellU"), shellL: look("shellL"), cap: look("cap"), bolt: look("bolt") };
    f.querySelector('[data-pos="exh"]').click(); out.carry.pull_ = arrow(); out.carry.pull = { shellU: look("shellU"), shellL: look("shellL"), cap: look("cap"), bolt: look("bolt") };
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
  // ---- labels: no leader runs through another label's dot
  { const leaders = svg => [...svg.querySelectorAll('g.fig-part[aria-hidden="true"]')].filter(g => g.querySelector(":scope > circle") && g.querySelector(":scope > line"))
      .map(g => { const c = g.querySelector(":scope > circle"), l = g.querySelector(":scope > line");
        return { name: g.dataset.part, dot: [+c.getAttribute("cx"), +c.getAttribute("cy")], line: ["x1", "y1", "x2", "y2"].map(a => +l.getAttribute(a)) }; });
    const f = fig("piston-acceleration"), th = f.querySelector('input[data-a="th"]');
    out.leaders = [];
    for (const R of ["3", "3.5", "4", "1000"]) {
      f.querySelector(`[data-r3="${R}"]`).click();
      for (let a = 0; a < 360; a += 1) { set(th, a); out.leaders.push({ fig: "accel", R, a, ls: leaders(f.querySelector(".fig-engine svg")) }); }
    }
    const rl = fig("rod-load");
    for (const pos of ["fire", "exh", "bdc"]) { rl.querySelector(`[data-pos="${pos}"]`).click(); out.leaders.push({ fig: "bigEnd", pos, ls: leaders(rl.querySelectorAll("svg")[1]) }); }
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
  { const f = fig("twice-rpm"), q = k => f.querySelector(`[data-k="${k}"]`);
    const line = n => ["x1", "y1", "x2", "y2"].map(a => +n.getAttribute(a));
    out.unit = box(q("unit")); out.unitRamp = line(q("unitRamp"));
    const vb = s => +s.getAttribute("viewBox").split(" ")[2];
    out.sizes = { twice: 15 / vb(f.querySelector(".fig-engine svg")), rod: 13 / vb(fig("rod-load").querySelector(".fig-engine svg")),
      fs: [...f.querySelectorAll("svg text")].map(t => +t.getAttribute("font-size")) };
    const texts = () => [...f.querySelectorAll("svg text")].filter(shown).map(t => { const r = t.getBoundingClientRect(); return { s: t.textContent, l: r.left, r: r.right, t: r.top, b: r.bottom }; });
    const read = () => ({ block: box(q("block")), ramp: line(q("ramp")), rampOn: line(q("rampOn")), rampOnShown: shown(q("rampOn")),
      rampOnDash: q("rampOn").getAttribute("stroke-dasharray"), twiceY: +q("twice").getAttribute("y"), texts: texts(), on: ["twice", "half", "sc", "reach"].filter(k => shown(q(k))),
      copies: [...f.querySelectorAll('[data-k="copy"]')].map(g => Object.assign(box(g.querySelector("rect")), { n: g.querySelector("text").textContent, shown: shown(g), nShown: shown(g.querySelector("text")) })) });
    const before = drawn(f);
    out.dbl = await press(f, '[data-m="double"]', read, { read, until: "At twice" });
    out.dbl.sameAfter = drawn(f) === before;
    out.dbl.restOn = ["sc"].filter(k => shown(q(k)));
    const mm = window.matchMedia;
    window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
    const b = f.querySelector('[data-m="double"]');
    b.click(); await wait(100);
    out.dblStill = { end: read(), layer: moving(f) };
    await until(() => b.getAttribute("aria-disabled") === "false");
    out.dblStill.layerAfter = moving(f);
    out.dblStill.scAfter = shown(q("sc"));
    window.matchMedia = mm;
  }
  const pre = document.createElement("pre"); pre.id = "l3result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""


class Records(unittest.TestCase):
    def test_each_move_has_its_claim(self):
        claims = json.loads((COURSE / "claims" / "FIG-L03.json").read_text(encoding="utf-8"))["claims"]
        where = " ".join(c["where"] for c in claims)
        for words in ("'Lay the inertia force on the gas force' button", "'Run both at the same mean piston speed' button",
                      "'Double the rpm' button", "strokeSpeed (cylinders, bore and stroke dimensions"):
            self.assertIn(words, where)

    def test_the_looks_name_the_buttons_and_the_figures_are_placed(self):
        figs = {f["id"]: f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                for f in s["figures"]}
        self.assertIn("Lay the inertia force on the gas force", figs["rod-load"]["look"])
        self.assertIn("Run both at the same mean piston speed", figs["stroke-speed"]["look"])
        self.assertIn("mean piston speed", figs["stroke-speed"]["title"])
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
            for w in DIRECTION_WORDS:                                                         # no direction for the inertia force
                self.assertNotIn(w, r["said"], key)
            if r["pos"] == "fire" and abs(inertia) >= 0.5:                                    # the lesson: the gas force supplies it
                self.assertGreater(net, 0, key)
            if r["pos"] == "exh" and abs(inertia) >= 0.5:
                self.assertLess(net, 0, key)
            if r["pos"] == "bdc":
                self.assertGreaterEqual(net, gas, key)

    def test_the_lay_button_goes_and_comes_back(self):
        for r in self.out["lay"]:
            self.check_button(r, "Lay the inertia force on the gas force")

    def test_another_control_ends_the_lay_move(self):
        for name, s in self.out["layStop"].items():
            self.assertTrue(s["mid"], name)
            self.assertFalse(s["layer"], name)
            self.assertFalse(s["later"], name)
            self.assertEqual((s["button"]["opacity"], s["button"]["disabled"], s["button"]["visible"]), ("", "false", True), name)
            self.assertEqual((s["said"], s["saidLater"]), ("", ""), name)                          # no sentence for a case gone

    def test_the_sentence_clears_when_the_case_changes(self):
        self.assertEqual(sorted(self.out["layClear"]), ["load", "position", "row", "slider"])
        for name, c in self.out["layClear"].items():
            self.assertEqual(c["before"], LAY_FIRE, name)
            self.assertEqual(c["after"], "", name)
            self.assertFalse(c["shown"], name)

    def test_the_parts_that_carry_the_load_are_marked(self):
        z = self.out["carry"]
        def marked(parts, colour):
            return all(n["sw"] == "3px" and n["stroke"] == colour for n in parts)
        push, pull = z["push"], z["pull"]
        self.assertTrue(marked(push["shellU"], z["ink"]))
        self.assertTrue(all(n["fill"] == z["ink"] for n in push["shellU"]))
        for k in ("shellL", "cap", "bolt"):
            self.assertFalse(any(n["sw"] == "3px" for n in push[k]), k)
            self.assertTrue(marked(pull[k], z["pull_"]), k)
        self.assertNotEqual(z["ink"], z["pull_"])
        self.assertTrue(all(n["fill"] == z["pull_"] for n in pull["shellL"]))
        self.assertFalse(any(n["sw"] == "3px" for n in pull["shellU"]))

    def test_no_leader_runs_through_another_labels_dot(self):
        def dist(p, x1, y1, x2, y2):
            dx, dy = x2 - x1, y2 - y1
            t = max(0, min(1, ((p[0] - x1) * dx + (p[1] - y1) * dy) / (dx * dx + dy * dy))) if dx or dy else 0
            return math.hypot(p[0] - x1 - t * dx, p[1] - y1 - t * dy)
        self.assertEqual(len(self.out["leaders"]), 4 * 360 + 3)
        for case in self.out["leaders"]:
            ls = case["ls"]
            self.assertGreaterEqual(len(ls), 6, case.get("a"))
            for p in ls:
                for q in ls:
                    if p is not q:
                        self.assertGreaterEqual(dist(q["dot"], *p["line"]), 5.9, (case["fig"], case.get("R"), case.get("a"), case.get("pos"), p["name"], q["name"]))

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
        self.check_button(r, "Run both at the same mean piston speed")
        self.assertEqual([d["fill"]["h"] for d in self.out["runRest"]], [0, 0])

    # ---- twice-rpm
    def test_one_reversal_changes_the_speed_by_two_r_omega_for_any_rod(self):
        for R in (3, 3.5, 4, 1000):
            self.assertAlmostEqual(up_speed(-90, R), 1, places=6)                           # mid-stroke going up: r omega up
            self.assertAlmostEqual(up_speed(90, R), -1, places=6)                           # mid-stroke going down: r omega down
        # at twice the rpm: change x 2, time x 1/2, so the average rate (and every rate) x 4
        self.assertEqual((2 * 2) / (1 / 2) / (2 / 1), 4)

    def test_the_unit_block_and_its_ramp(self):
        self.assertEqual(self.out["unit"], {"x": X0, "y": Y0 - HU, "w": WU, "h": HU})
        self.assertEqual(self.out["unitRamp"], [X0, Y0, X0 + WU, Y0 - HU])

    def test_the_move_pauses_twice_as_tall_then_half_as_wide(self):
        blocks = [(round(s["block"]["w"], 2), round(s["block"]["h"], 2)) for s in self.out["dbl"]["samples"]]
        self.assertGreaterEqual(blocks.count((WU, 2 * HU)), 3)                               # step 1, held
        self.assertGreaterEqual(blocks.count((WU / 2, 2 * HU)), 8)                           # step 2, held, then step 3
        first = blocks.index((WU, 2 * HU))
        self.assertLess(first, blocks.index((WU / 2, 2 * HU)))                               # taller first, then narrower
        self.assertTrue(all(h >= HU - 0.01 and w <= WU + 0.01 for w, h in blocks))

    def test_the_ramp_keeps_the_blocks_steepness_and_ends_at_four_blocks(self):
        for s in self.out["dbl"]["samples"] + [self.out["dbl"]["atEnd"]]:
            b, (x1, y1, x2, y2) = s["block"], s["ramp"]
            self.assertEqual((x1, y1), (X0, Y0))
            self.assertAlmostEqual((y1 - y2) / (x2 - x1), b["h"] / b["w"], delta=0.01)
            self.assertLessEqual(x2, X0 + b["w"] + 0.01)                                       # solid only across the block
            if s["rampOnShown"]:                                                               # carried on past it: dashed
                u1, v1, u2, v2 = s["rampOn"]
                self.assertEqual((u1, v1), (x2, y2))
                self.assertAlmostEqual((v1 - v2) / (u2 - u1), b["h"] / b["w"], delta=0.01)
                self.assertTrue(s["rampOnDash"])
                self.assertNotIn("half", s["on"])                                              # "in half the time" has gone
            if "twice" in s["on"]:                                                             # beside the doubled block's top
                self.assertAlmostEqual(s["twiceY"], b["y"] + 5, delta=0.01)
            self.assertTrue(all(c["shown"] or not c["nShown"] for c in s["copies"]))
        end = self.out["dbl"]["atEnd"]
        self.assertEqual(end["ramp"], [X0, Y0, X0 + WU / 2, Y0 - 2 * HU])                      # one reversal at twice the rpm
        self.assertTrue(end["rampOnShown"])
        self.assertEqual(end["rampOn"], [X0 + WU / 2, Y0 - 2 * HU, X0 + WU, Y0 - 4 * HU])      # the original time, four times the change
        self.assertAlmostEqual(((Y0 - end["rampOn"][3]) / WU) / (HU / WU), 4, places=6)
        copies = end["copies"]
        self.assertEqual([c["n"] for c in copies], ["1", "2", "3", "4"])
        top = Y0
        for c in copies:                                                                       # stacked from the axis, no gap, no overlap
            self.assertTrue(c["shown"] and c["nShown"])
            self.assertAlmostEqual(c["y"] + c["h"], top, places=2)
            self.assertEqual((c["x"], c["w"], c["h"]), (SX, WU, HU))
            top = c["y"]
        self.assertAlmostEqual(top, end["rampOn"][3], places=2)                                # the stack reaches the ramp's end
        self.assertEqual(sorted(end["on"]), ["reach"])
        self.assertEqual(self.out["dbl"]["said"], DOUBLE_SAID)

    def test_the_numbers_appear_one_by_one_in_order(self):
        counts = [sum(c["nShown"] for c in s["copies"]) for s in self.out["dbl"]["samples"]]
        self.assertEqual(counts, sorted(counts))
        self.assertEqual(sorted(set(counts)), [0, 1, 2, 3, 4] if 4 in counts else sorted(set(counts)))
        for s in self.out["dbl"]["samples"]:
            n = [c["n"] for c in s["copies"] if c["nShown"]]
            self.assertEqual(n, [str(k + 1) for k in range(len(n))])

    def test_no_two_labels_overlap_at_any_moment(self):
        for s in self.out["dbl"]["samples"] + [self.out["dbl"]["atEnd"], self.out["dblStill"]["end"]]:
            ts = s["texts"]
            for i in range(len(ts)):
                for j in range(i + 1, len(ts)):
                    a, b = ts[i], ts[j]
                    hit = a["l"] < b["r"] - 1 and b["l"] < a["r"] - 1 and a["t"] < b["b"] - 1 and b["t"] < a["b"] - 1
                    self.assertFalse(hit, (a["s"], b["s"]))

    def test_the_labels_are_as_large_as_the_rod_load_labels(self):
        z = self.out["sizes"]
        self.assertGreaterEqual(min(z["fs"]), 15)
        self.assertGreaterEqual(z["twice"], z["rod"])

    def test_the_double_button_goes_and_comes_back(self):
        self.check_button(self.out["dbl"], "Double the rpm")
        self.assertEqual(self.out["dbl"]["restOn"], ["sc"])                                   # the "speed change" label is back
        s = self.out["dblStill"]
        self.assertTrue(s["layer"])
        self.assertEqual(s["end"]["rampOn"], [X0 + WU / 2, Y0 - 2 * HU, X0 + WU, Y0 - 4 * HU])
        self.assertFalse(s["layerAfter"])
        self.assertTrue(s["scAfter"])

if __name__ == "__main__":
    unittest.main()
