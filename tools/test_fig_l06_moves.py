"""The one-press moves in the Lesson 6 drawings: "Double the angles" (adding-arrows) and "Lay the counterweight's pull on
the throw's" (round-and-up-down).

With a browser on this machine, the lesson page is built into a temporary folder and each move is pressed the way a reader
would press it. What the drawing shows is compared with arithmetic done here, independently of the figure code:

- double: for the in-line four and the in-line six at several crank angles, at every sampled moment each cylinder's arrow
  is at its throw's angle a times (1 + s), with one s for all the arrows, and its length goes from the once-per-turn
  arrow's to half of it with the same s. At the end every arrow points at twice its crank angle, the way the right-hand end
  view draws that cylinder's twice-per-turn arrow, and the arrows are laid tip to tail: the six close (the last tip on the
  first tail), the four stack to four arrows in one direction. Nothing leaves the clock face.
- lay: at the crank angle that is set, the copy of the throw's pull is 72 units long, pointing out along the throw; the copy
  of the counterweight's pull is as long (or 1.5 times as long, with the heavier counterweight), points the opposite way and
  ends with its tail on the throw copy's tip (12 units to one side). What is left is their sum: nothing, or half a throw's
  pull pointing the counterweight's way, whose upright part is 36 |cos angle| and sideways part 36 |sin angle|. It is laid
  in clear space, heads included: left of the cylinder, or above it near level. Once the leftover is drawn the
  counterweight copy's head fades. The pulls and their key show while the move runs, and "Show the pulls" goes back to the
  reader's setting afterwards. The ending sentence fits the angle.

Each move must hide its button while it plays, write its sentence directly under the drawing and leave it there, bring the
button back and leave the drawing as it was; a second press clears the sentence first; moving another control ends a move cleanly; with reduced motion the
end state shows, then clears. Without Edge, Chrome or Chromium the browser tests are skipped."""
import html
import json
import math
import os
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

# adding-arrows (l06-figures.js): clock-face center and radius; the doubled arrows are half the once-per-turn arrow
CX, CY, RING = 130, 108, 82
DLEN = RING / 2
ENGINES = {"four": [0, 180, 180, 0], "six": [0, 240, 120, 120, 240, 0]}
ORDER = {"four": [1, 4, 2, 3], "six": [1, 6, 3, 4, 2, 5]}
# round-and-up-down: crankshaft center, start and length of the throw's pull, side step, the heavier counterweight's factor
OX, OY, S0, LT, OFF, HEAVY = 140, 322, 16, 72, 12, 1.5
SVG_W, SVG_H = 280, 458


def clear_of_the_drawing(x, y):
    """The clear space of round-and-up-down: above the cylinder head (y 65.5 and below it), beside its top right (the TDC line
    is at y 92), left of the cylinder wall (x 113.75) above the crank, and far left beside the crank (the heavier
    counterweight reaches x 58)."""
    return (2 <= x <= SVG_W - 2 and 2 <= y <= SVG_H - 2
            and (y <= 63 or (x >= 178 and y <= 82) or (x <= 111 and y <= 240) or (x <= 54)))


Q = "\u2019"
DOUBLED = (f"Turned to twice its crank angle, each arrow became its cylinder{Q}s twice-per-turn arrow, whose height is the "
           "twice-per-turn force; at twice the angle it comes round twice per crankshaft turn.")
DOUBLE_FOUR = DOUBLED + (" Laid tip to tail, all four pointed the same way and stacked to four times one arrow: nothing "
                         "cancelled, so the four shakes up and down twice per turn.")
DOUBLE_FOUR_LEVEL = DOUBLED + (" Laid tip to tail, all four pointed the same way and stacked to four times one arrow: nothing "
                               "cancelled. At this crank angle the stack pointed sideways, so its height, the force, was zero; "
                               "an eighth of a turn later it pointed straight up or down. So the four shakes up and down twice "
                               "per turn.")
DOUBLE_SIX = DOUBLED + (" Laid tip to tail, the six made a closed triangle, two arrows to a side, and ended where they began: "
                        "nothing was left over.")
LAY_EQUAL = (f"Laid tip to tail, the counterweight{Q}s pull ended where the throw{Q}s pull began: nothing was left over. "
             "The same happens at every crank angle.")
LAY_HEAVY = (f"Laid tip to tail, the heavier counterweight{Q}s pull went past the start: half the throw{Q}s pull was left "
             f"over, pointing the counterweight{Q}s way.")
LAY_UPRIGHT = (f" At this crank angle all of it was along the cylinder, against the piston{Q}s once-per-turn force; with the "
               "throw level it would all be sideways.")
LAY_LEVEL = (f" At this crank angle, with the throw level, all of it was sideways; the piston{Q}s force acts only along the "
             "cylinder, so it cancels none of it.")
LAY_BETWEEN = (f" At this crank angle part of it was along the cylinder, against the piston{Q}s once-per-turn force, and part "
               f"was sideways, which the piston{Q}s force, acting only along the cylinder, does not cancel.")

DOUBLE_CASES = [("four", 0), ("four", 30), ("four", 45), ("four", 75), ("four", 135), ("six", 0), ("six", 30), ("six", 75)]
LAY_CASES = [(th, hv) for th in (0, 40, 65, 75, 90, 115, 135, 180, 200, 245, 270, 300, 330) for hv in (False, True)]


def dir_of(a):
    t = math.radians(a)
    return math.sin(t), -math.cos(t)


def angle_of(dx, dy):
    """Clockwise from straight up, in degrees, for a screen vector."""
    return math.degrees(math.atan2(dx, -dy)) % 360


def ang_diff(a, b):
    return abs((a - b + 540) % 360 - 180)


COLLECT = r"""<script>
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS, frames: [] };
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (ok, max = 20000) => { const t = performance.now(); while (!ok() && performance.now() - t < max) await wait(40); return ok(); };
  const set = (input, v) => { input.value = v; input.dispatchEvent(new Event("input", { bubbles: true })); };
  const btnState = b => ({ opacity: b.style.opacity, events: b.style.pointerEvents, disabled: b.getAttribute("aria-disabled"),
    visible: b.checkVisibility(), text: b.textContent.trim() });
  const shown = n => { for (let e = n; e && e.nodeType === 1; e = e.parentNode) { const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden" || cs.opacity === "0") return false; } return true; };
  const moving = f => [...f.querySelectorAll(".fig-move")].some(l => shown(l) && l.childNodes.length);
  const drawn = svg => [...svg.querySelectorAll("*")].filter(n => !n.children.length && !n.closest(".fig-move"))
    .map(n => n.tagName + [...n.attributes].map(a => a.name + "=" + a.value).join(" ") + n.textContent).join("\n")
    .replace(/l6p\d+-/g, "l6p-");                                       // a redraw numbers its hatch patterns afresh
  const pts = s => s.trim().split(/\s+/).map(p => p.split(",").map(Number));
  // an arrow drawn by the figure: a line from its tail and a head whose first point is the tip
  const arrowOf = g => { const l = g.querySelector("line"), h = g.querySelector("polygon");
    return l && h ? { x1: +l.getAttribute("x1"), y1: +l.getAttribute("y1"), tip: pts(h.getAttribute("points"))[0], head: pts(h.getAttribute("points")),
      headOpacity: h.getAttribute("opacity") || "1", dash: l.getAttribute("stroke-dasharray") || "" } : null; };
  const lineOf = l => l ? ["x1", "y1", "x2", "y2"].map(k => +l.getAttribute(k)) : null;
  const svgOf = f => f.querySelector(".fig-move").ownerSVGElement;
  // the move's sentence goes into [data-r="said"], directly under the drawing; the figure's caption keeps its own text
  const gapUnder = (f, said) => { const s = svgOf(f).getBoundingClientRect(), p = said.getBoundingClientRect(); return { gap: p.top - s.bottom, left: p.left - s.left }; };
  async function press(f, sel, read, cap, extra) {
    const b = f.querySelector(sel), capEl = f.querySelector(cap), said = f.querySelector('[data-r="said"]'), layer = f.querySelector(".fig-move");
    const opening = capEl.textContent;
    b.click();
    const r = { during: btnState(b), first: read(), samples: [], opening, saidAtStart: said.textContent, saidHiddenAtStart: said.hidden,
                extraDuring: extra ? extra() : null };
    while (parseFloat(layer.style.opacity) >= 1 && layer.style.display !== "none") { await wait(97); r.samples.push(read()); r.capDuring = r.capDuring || capEl.textContent; }
    r.said = said.textContent; r.saidShown = said.checkVisibility(); r.under = gapUnder(f, said);
    r.atEnd = read(); r.layerAtEnd = moving(f); r.closed = !!f.querySelector('.fig-move [data-k="closed"]');
    await until(() => b.getAttribute("aria-disabled") === "false");
    r.after = btnState(b); r.layerAfter = moving(f); r.stateAfter = said.textContent; r.extraAfter = extra ? extra() : null;
    return r;
  }
  const saidOf = f => f.querySelector('[data-r="said"]');

  // ---- double the angles
  { const f = fig("adding-arrows"), b = f.querySelector('[data-m="double"]'), cap = '[data-r="cap"]';
    const turn = f.querySelector('input[data-a="turn"]'), svgs = () => [...f.querySelectorAll("svg")];
    const read = () => [...f.querySelectorAll('.fig-move [data-k="dbl"]')].map(g => Object.assign({ c: +g.dataset.c }, arrowOf(g)));
    const twice = () => [...svgs()[1].querySelectorAll('[data-k="end"]')].map(g => arrowOf(g)).filter(Boolean)
      .map(a => Math.atan2(a.tip[0] - a.x1, -(a.tip[1] - a.y1)) * 180 / Math.PI);
    out.dbl = [];
    for (const [eng, phi] of DOUBLE_CASES) {
      f.querySelector(`[data-e="${eng}"]`).click(); set(turn, phi);
      const before = drawn(svgs()[0]);
      const r = await press(f, '[data-m="double"]', read, cap);
      const now = drawn(svgs()[0]);
      Object.assign(r, { eng, phi, twice: twice(), sameAfter: now === before });
      if (now !== before) { const a = before.split("\n"), z = now.split("\n"); r.diff = a.filter(x => !z.includes(x)).slice(0, 3).concat(["//"], z.filter(x => !a.includes(x)).slice(0, 3)); }
      out.dbl.push(r);
    }
    // a second press: the opening sentence first, then the same end
    f.querySelector('[data-e="six"]').click(); set(turn, 30);
    await press(f, '[data-m="double"]', read, cap);
    const before2 = saidOf(f).textContent;
    b.click(); await wait(60);
    out.dblSecond = { before: before2, saidAtStart: saidOf(f).textContent, hiddenAtStart: saidOf(f).hidden };
    await until(() => b.getAttribute("aria-disabled") === "false");
    out.dblSecond.said = saidOf(f).textContent;
    // frames for looking at by eye
    for (const eng of ["four", "six"]) {
      f.querySelector(`[data-e="${eng}"]`).click(); set(turn, 30);
      const fr = { name: "double " + eng + " at 30", svgs: [] };
      b.click();
      for (let k = 0; k < 8; k++) { fr.svgs.push(svgs()[0].outerHTML); await wait(750); }
      out.frames.push(fr);
      await until(() => b.getAttribute("aria-disabled") === "false");
    }
    // another control during the move ends it
    out.dblStop = {};
    for (const [name, act] of [["engine", () => f.querySelector('[data-e="four"]').click()], ["slider", () => set(turn, 50)],
                               ["play", () => f.querySelector('[data-a="play"]').click()]]) {
      b.click(); await wait(500);
      const mid = moving(f);
      act();
      out.dblStop[name] = { mid, layer: moving(f), button: btnState(b), dim: !!f.querySelector(".l6-dim"), said: saidOf(f).textContent };
      if (name === "play") f.querySelector('[data-a="play"]').click();
      await wait(300);
    }
    // pressing it while the crankshaft turns stops the turning first
    f.querySelector('[data-a="play"]').click(); await wait(300);
    b.click(); await wait(300);
    out.dblWhilePlaying = { moving: moving(f), play: f.querySelector('[data-a="play"]').getAttribute("aria-pressed") };
    await until(() => b.getAttribute("aria-disabled") === "false");
    // with reduced motion: the end state at once, then cleared
    const mm = window.matchMedia;
    window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
    f.querySelector('[data-e="four"]').click(); set(turn, 30);
    b.click(); await wait(60);
    out.dblStill = { end: read(), layer: moving(f), said: saidOf(f).textContent };
    await until(() => b.getAttribute("aria-disabled") === "false");
    out.dblStill.layerAfter = moving(f);
    window.matchMedia = mm;
  }

  // ---- lay the counterweight's pull on the throw's
  { const f = fig("round-and-up-down"), b = f.querySelector('[data-m="lay"]'), cap = '[data-r="cap"]';
    const turn = f.querySelector('input[data-a="turn"]'), pulls = f.querySelector('[data-a="pulls"]'), heavy = f.querySelector('[data-a="heavy"]');
    const q = k => f.querySelector(`.fig-move [data-k="${k}"]`);
    const read = () => ({ throwPull: q("throwPull") && arrowOf(q("throwPull")), cwPull: q("cwPull") && arrowOf(q("cwPull")),
      leftover: q("leftover") && arrowOf(q("leftover")), nothing: q("nothing") ? [+q("nothing").getAttribute("cx"), +q("nothing").getAttribute("cy")] : null,
      along: lineOf(q("along")), sideways: lineOf(q("sideways")) });
    const setCase = (th, hv) => { if (!pulls.checked) pulls.click(); if (heavy.checked !== hv) heavy.click(); set(turn, th); };
    out.lay = [];
    for (const [th, hv] of LAY_CASES) {
      setCase(th, hv);
      const before = drawn(svgOf(f));
      const r = await press(f, '[data-m="lay"]', read, cap);
      Object.assign(r, { th, hv, sameAfter: drawn(svgOf(f)) === before });
      out.lay.push(r);
    }
    // with the pulls hidden: they and their key show while it runs, and the reader's setting comes back
    const keyState = () => ({ checked: pulls.checked, lgA: !f.querySelector('[data-r="lgA"]').hidden, lgB: !f.querySelector('[data-r="lgB"]').hidden,
                              heavyEnabled: !heavy.disabled });
    pulls.click(); set(turn, 40);
    { const before = drawn(svgOf(f)); out.layNoPulls = await press(f, '[data-m="lay"]', read, cap, keyState); out.layNoPulls.sameAfter = drawn(svgOf(f)) === before; }
    // moving the slider during such a move also gives the setting back
    b.click(); await wait(500); set(turn, 70); await wait(100);
    out.layNoPullsStopped = keyState();
    // a second press clears the sentence first
    setCase(40, true);
    await press(f, '[data-m="lay"]', read, cap);
    const before2 = saidOf(f).textContent;
    b.click(); await wait(60);
    out.laySecond = { before: before2, saidAtStart: saidOf(f).textContent, hiddenAtStart: saidOf(f).hidden };
    await until(() => b.getAttribute("aria-disabled") === "false");
    // frames for looking at by eye
    for (const [th, hv] of [[40, true], [90, true], [0, false]]) {
      setCase(th, hv);
      const fr = { name: `lay at ${th}${hv ? ", heavier" : ""}`, svgs: [] };
      b.click();
      for (let k = 0; k < 8; k++) { fr.svgs.push(svgOf(f).outerHTML); await wait(560); }
      out.frames.push(fr);
      await until(() => b.getAttribute("aria-disabled") === "false");
    }
    // another control during the move ends it
    out.layStop = {};
    for (const [name, act] of [["slider", () => set(turn, 70)], ["pulls", () => pulls.click()], ["heavy", () => heavy.click()]]) {
      setCase(40, true);
      b.click(); await wait(500);
      const mid = moving(f);
      act();
      out.layStop[name] = { mid, layer: moving(f), button: btnState(b), faint: !!f.querySelector(".l6-faint"), said: saidOf(f).textContent };
      await wait(300);
    }
    // with reduced motion: the end state at once, then cleared
    const mm = window.matchMedia;
    window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
    setCase(90, true);
    b.click(); await wait(60);
    out.layStill = { end: read(), layer: moving(f), said: saidOf(f).textContent };
    await until(() => b.getAttribute("aria-disabled") === "false");
    out.layStill.layerAfter = moving(f);
    window.matchMedia = mm;
  }
  const pre = document.createElement("pre"); pre.id = "l6result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""


class Records(unittest.TestCase):
    def test_each_move_has_its_claim(self):
        claims = json.loads((COURSE / "claims" / "FIG-L06.json").read_text(encoding="utf-8"))["claims"]
        where = " ".join(c["where"] for c in claims)
        for words in ("'Double the angles' button", f"'Lay the counterweight{Q}s pull on the throw{Q}s' button"):
            self.assertIn(words, where)

    def test_the_looks_name_the_buttons_and_the_abouts_say_what_the_drawing_chose(self):
        figs = {f["id"]: f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                for f in s["figures"]}
        self.assertIn("Double the angles", figs["adding-arrows"]["look"])
        self.assertIn(f"Lay the counterweight{Q}s pull on the throw{Q}s", figs["round-and-up-down"]["look"])
        self.assertIn("twice as long", figs["adding-arrows"]["about"])
        self.assertIn("1.5", figs["round-and-up-down"]["about"])

    def test_the_moves_give_no_number_of_the_bank_or_the_worked_example(self):
        code = (COURSE / "visuals" / "l06-figures.js").read_text(encoding="utf-8")
        for n in ("6 575", "6575", "1 644", "1644", "6.6", "9.5", "2400", "2000", "4.65"):
            self.assertNotIn(n, code, n)


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class Moves(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L06") if p.stem == "L06")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            script = (COLLECT.replace("DOUBLE_CASES", json.dumps(DOUBLE_CASES))
                      .replace("LAY_CASES", json.dumps([[th, hv] for th, hv in LAY_CASES])))
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", script + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                                      "--virtual-time-budget=600000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=600, encoding="utf-8")
        found = re.search(r'<pre id="l6result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))
        frames = os.environ.get("L06_MOVE_FRAMES")                    # to look at the moves by eye: a page of sampled frames
        if frames:
            Path(frames).write_text("<!DOCTYPE html><meta charset='utf-8'><style>body{background:#1d2024;color:#eee;--ink:#eee;"
                                    "--line:#888;--panel:#1d2024;--mono:monospace}svg{width:180px;border:1px solid #444}</style>"
                                    + "".join(f"<h3>{html.escape(fr['name'])}</h3>" + "".join(fr["svgs"]) for fr in cls.out["frames"]),
                                    encoding="utf-8")

    def test_no_errors_while_pressing_the_buttons(self):
        self.assertEqual(self.out["errors"], [])

    def check_button(self, r, text, same_caption=True):
        d, a = r["during"], r["after"]
        self.assertEqual((d["opacity"], d["events"], d["disabled"]), ("0", "none", "true"), text)
        self.assertEqual((a["opacity"], a["events"], a["disabled"], a["visible"], a["text"]), ("", "", "false", True, text))
        self.assertTrue(r["layerAtEnd"], text)
        self.assertFalse(r["layerAfter"], text)
        self.assertTrue(r["sameAfter"], text)
        self.assertEqual(r["stateAfter"], r["said"], text)                                    # the sentence stays
        self.assertTrue(r["saidShown"], text)
        self.assertEqual((r["saidAtStart"], r["saidHiddenAtStart"]), ("", True), text)         # nothing said until the end
        self.assertTrue(0 <= r["under"]["gap"] < 24 and abs(r["under"]["left"]) < 24, (text, r["under"]))  # right under the drawing
        if not same_caption:
            self.assertTrue(r["capDuring"], text)
        else:
            self.assertEqual(r["capDuring"], r["opening"], text)                              # the caption keeps its text

    # ---- double the angles
    def test_every_arrow_turns_by_its_own_angle_with_one_share_for_all(self):
        for r in self.out["dbl"]:
            base = [(r["phi"] + b) % 360 for b in ENGINES[r["eng"]]]
            self.assertGreater(len(r["samples"]), 20, r["eng"])
            for arrows in [r["first"]] + r["samples"]:
                self.assertEqual(sorted(a["c"] for a in arrows), list(range(1, len(base) + 1)))
                ref = max(arrows, key=lambda a: base[a["c"] - 1])
                a0 = base[ref["c"] - 1]
                if a0 < 1:                                                                    # every arrow straight up: nothing turns
                    continue
                turned = angle_of(ref["tip"][0] - ref["x1"], ref["tip"][1] - ref["y1"])
                s = ((turned - a0) % 360) / a0                                                 # a(1 + s), s from 0 to 1
                if s > 1 + 1e-6:
                    s = ((turned - a0) % 360 - 360) / a0
                for a in arrows:
                    ai = base[a["c"] - 1]
                    want = ai * (1 + s)
                    got = angle_of(a["tip"][0] - a["x1"], a["tip"][1] - a["y1"])
                    self.assertLess(ang_diff(got, want), 0.5, (r["eng"], r["phi"], a["c"], s))
                    length = math.hypot(a["tip"][0] - a["x1"], a["tip"][1] - a["y1"])
                    self.assertAlmostEqual(length, RING + (DLEN - RING) * s, delta=0.3, msg=(r["eng"], r["phi"], a["c"]))

    def test_at_the_end_each_arrow_points_at_twice_its_crank_angle_like_the_twice_per_turn_view(self):
        for r in self.out["dbl"]:
            base = [(r["phi"] + b) % 360 for b in ENGINES[r["eng"]]]
            ends = {a["c"]: a for a in r["atEnd"]}
            for c, a in ends.items():
                got = angle_of(a["tip"][0] - a["x1"], a["tip"][1] - a["y1"])
                self.assertLess(ang_diff(got, 2 * base[c - 1]), 0.5, (r["eng"], r["phi"], c))
                self.assertAlmostEqual(math.hypot(a["tip"][0] - a["x1"], a["tip"][1] - a["y1"]), DLEN, delta=0.3)
                self.assertTrue(any(ang_diff(got, t % 360) < 0.5 for t in r["twice"]), (r["eng"], r["phi"], c))

    def test_the_arrows_are_laid_tip_to_tail_and_the_sum_is_right(self):
        for r in self.out["dbl"]:
            ends = {a["c"]: a for a in r["atEnd"]}
            order = ORDER[r["eng"]]
            for c, nxt in zip(order, order[1:]):
                self.assertAlmostEqual(ends[nxt]["x1"], ends[c]["tip"][0], delta=0.3, msg=(r["eng"], r["phi"], c))
                self.assertAlmostEqual(ends[nxt]["y1"], ends[c]["tip"][1], delta=0.3, msg=(r["eng"], r["phi"], c))
            first, last = ends[order[0]], ends[order[-1]]
            gap = math.hypot(last["tip"][0] - first["x1"], last["tip"][1] - first["y1"])
            # independent sum of the twice-per-turn arrows, each DLEN long
            sx = sum(dir_of(2 * ((r["phi"] + b) % 360))[0] for b in ENGINES[r["eng"]]) * DLEN
            sy = sum(dir_of(2 * ((r["phi"] + b) % 360))[1] for b in ENGINES[r["eng"]]) * DLEN
            self.assertAlmostEqual(gap, math.hypot(sx, sy), delta=0.5, msg=(r["eng"], r["phi"]))
            if r["eng"] == "six":
                self.assertLess(gap, 0.3)
                self.assertTrue(r["closed"])
            else:
                self.assertAlmostEqual(gap, 4 * DLEN, delta=0.3)
                self.assertFalse(r["closed"])

    def test_nothing_leaves_the_clock_face(self):
        for r in self.out["dbl"]:
            for arrows in [r["first"]] + r["samples"] + [r["atEnd"]]:
                for a in arrows:
                    for x, y in ((a["x1"], a["y1"]), a["tip"]):
                        self.assertLessEqual(math.hypot(x - CX, y - CY), RING + 6, (r["eng"], r["phi"], a["c"]))

    def test_the_double_sentence_fits_the_engine(self):
        for r in self.out["dbl"]:
            if r["eng"] == "six":
                self.assertEqual(r["said"], DOUBLE_SIX)
            else:                                                     # the stack is level when twice the angle is
                self.assertEqual(r["said"], DOUBLE_FOUR_LEVEL if (2 * r["phi"]) % 180 == 90 else DOUBLE_FOUR, r["phi"])

    def test_the_double_button_goes_and_comes_back(self):
        for r in self.out["dbl"]:
            self.assertTrue(r["sameAfter"], r.get("diff"))
            self.check_button(r, "Double the angles")

    def test_a_second_double_press_clears_the_sentence_first(self):
        s = self.out["dblSecond"]
        self.assertEqual(s["before"], DOUBLE_SIX)
        self.assertEqual((s["saidAtStart"], s["hiddenAtStart"]), ("", True))
        self.assertEqual(s["said"], DOUBLE_SIX)

    def test_another_control_ends_the_double_move(self):
        self.assertEqual(sorted(self.out["dblStop"]), ["engine", "play", "slider"])
        for name, s in self.out["dblStop"].items():
            self.assertTrue(s["mid"], name)
            self.assertFalse(s["layer"], name)
            self.assertFalse(s["dim"], name)
            self.assertEqual(s["said"], "", name)
            self.assertEqual((s["button"]["opacity"], s["button"]["disabled"], s["button"]["visible"]), ("", "false", True), name)

    def test_pressing_double_while_the_crankshaft_turns_stops_the_turning(self):
        self.assertEqual(self.out["dblWhilePlaying"], {"moving": True, "play": "false"})

    def test_with_reduced_motion_the_double_move_shows_the_end_then_clears(self):
        s = self.out["dblStill"]
        self.assertTrue(s["layer"])
        self.assertEqual(s["said"], DOUBLE_FOUR)
        for a in s["end"]:
            self.assertAlmostEqual(math.hypot(a["tip"][0] - a["x1"], a["tip"][1] - a["y1"]), DLEN, delta=0.3)
        self.assertFalse(s["layerAfter"])

    # ---- lay the counterweight's pull on the throw's
    def test_the_copies_start_where_the_pulls_are_drawn(self):
        for r in self.out["lay"]:
            u, f = dir_of(r["th"]), r["first"]
            t, c = f["throwPull"], f["cwPull"]
            self.assertAlmostEqual(t["x1"], OX + u[0] * S0, delta=0.05)
            self.assertAlmostEqual(t["y1"], OY + u[1] * S0, delta=0.05)
            self.assertAlmostEqual(c["x1"], OX - u[0] * S0, delta=0.05)
            self.assertAlmostEqual(c["y1"], OY - u[1] * S0, delta=0.05)

    def test_the_copies_keep_their_length_and_direction_at_every_moment(self):
        for r in self.out["lay"]:
            u, lc = dir_of(r["th"]), LT * (HEAVY if r["hv"] else 1)
            self.assertGreater(len(r["samples"]), 20)
            for s in [r["first"]] + r["samples"] + [r["atEnd"]]:
                t, c = s["throwPull"], s["cwPull"]
                self.assertAlmostEqual(t["tip"][0] - t["x1"], u[0] * LT, delta=0.05, msg=r["th"])
                self.assertAlmostEqual(t["tip"][1] - t["y1"], u[1] * LT, delta=0.05, msg=r["th"])
                self.assertAlmostEqual(c["tip"][0] - c["x1"], -u[0] * lc, delta=0.05, msg=r["th"])
                self.assertAlmostEqual(c["tip"][1] - c["y1"], -u[1] * lc, delta=0.05, msg=r["th"])
                self.assertTrue(c["dash"] and not t["dash"])                                    # dashed and solid, as drawn

    def test_at_the_end_the_counterweights_pull_sits_on_the_tip_and_what_is_left_is_the_sum(self):
        for r in self.out["lay"]:
            u, e, key = dir_of(r["th"]), r["atEnd"], (r["th"], r["hv"])
            n = (-u[1], u[0])
            t, c = e["throwPull"], e["cwPull"]
            self.assertAlmostEqual(c["x1"], t["tip"][0] + n[0] * OFF, delta=0.05, msg=key)
            self.assertAlmostEqual(c["y1"], t["tip"][1] + n[1] * OFF, delta=0.05, msg=key)
            # the sum, done here: throw's pull + counterweight's pull, in units of the throw's 72
            k = 1 - (HEAVY if r["hv"] else 1)
            sx, sy = u[0] * LT * k, u[1] * LT * k
            if not r["hv"]:
                self.assertIsNone(e["leftover"], key)
                self.assertAlmostEqual(e["nothing"][0], t["x1"], delta=0.05)
                self.assertAlmostEqual(e["nothing"][1], t["y1"], delta=0.05)
                self.assertAlmostEqual(math.hypot(c["tip"][0] - n[0] * OFF - t["x1"], c["tip"][1] - n[1] * OFF - t["y1"]), 0, delta=0.05)
                continue
            l = e["leftover"]
            self.assertAlmostEqual(l["x1"], t["x1"], delta=0.05, msg=key)                      # from the throw copy's tail
            self.assertAlmostEqual(l["y1"], t["y1"], delta=0.05, msg=key)
            self.assertAlmostEqual(l["tip"][0] - l["x1"], sx, delta=0.05, msg=key)
            self.assertAlmostEqual(l["tip"][1] - l["y1"], sy, delta=0.05, msg=key)
            self.assertAlmostEqual(math.hypot(sx, sy), LT / 2, delta=0.01)                     # half a throw's pull
            self.assertAlmostEqual(c["tip"][0] - n[0] * OFF, l["tip"][0], delta=0.05, msg=key)  # where the moved copy ends
            self.assertAlmostEqual(c["tip"][1] - n[1] * OFF, l["tip"][1], delta=0.05, msg=key)
            up, side = abs(sy), abs(sx)
            self.assertAlmostEqual(up, LT / 2 * abs(math.cos(math.radians(r["th"]))), delta=0.01)
            if min(up, side) <= 0.5:                                                            # all one way: the arrow is that part
                self.assertIsNone(e["along"], key)
                self.assertIsNone(e["sideways"], key)
                continue
            if up > 0.5:
                a = e["along"]
                self.assertEqual((a[0], a[2]), (l["x1"], l["x1"]), key)                         # upright
                self.assertAlmostEqual(abs(a[3] - a[1]), up, delta=0.05, msg=key)
                if 0 < r["th"] % 360 < 90 or 270 < r["th"] % 360 < 360 or r["th"] % 360 == 0:
                    self.assertGreater(a[3], a[1], key)                                         # throw up: what is left points down
            else:
                self.assertIsNone(e["along"], key)
            if side > 0.5:
                s = e["sideways"]
                self.assertEqual(s[1], s[3], key)                                               # level
                self.assertAlmostEqual(abs(s[2] - s[0]), side, delta=0.05, msg=key)
            else:
                self.assertIsNone(e["sideways"], key)

    def test_the_laid_pulls_and_their_heads_are_in_clear_space(self):
        for r in self.out["lay"]:
            e = r["atEnd"]
            arrows = [e["throwPull"], e["cwPull"]] + ([e["leftover"]] if e["leftover"] else [])
            for a in arrows:
                for x, y in [(a["x1"], a["y1"])] + a["head"]:
                    self.assertTrue(clear_of_the_drawing(x, y), (r["th"], r["hv"], x, y))

    def test_once_the_leftover_is_drawn_the_copys_head_fades(self):
        for r in self.out["lay"]:
            e = r["atEnd"]
            self.assertEqual(e["cwPull"]["headOpacity"], ".3" if r["hv"] else "1", r["th"])
            self.assertEqual(e["leftover"]["headOpacity"] if e["leftover"] else "1", "1")

    def test_the_lay_sentence_fits_the_angle(self):
        for r in self.out["lay"]:
            if not r["hv"]:
                self.assertEqual(r["said"], LAY_EQUAL)
                continue
            a = r["th"] % 180
            tail = LAY_UPRIGHT if a == 0 else LAY_LEVEL if a == 90 else LAY_BETWEEN
            self.assertEqual(r["said"], LAY_HEAVY + tail, r["th"])

    def test_the_lay_button_goes_and_comes_back(self):
        for r in self.out["lay"]:
            self.check_button(r, f"Lay the counterweight{Q}s pull on the throw{Q}s")
        self.check_button(self.out["layNoPulls"], f"Lay the counterweight{Q}s pull on the throw{Q}s", same_caption=False)

    def test_with_the_pulls_off_the_move_shows_them_and_their_key_then_gives_the_setting_back(self):
        r = self.out["layNoPulls"]
        self.assertEqual(r["extraDuring"], {"checked": True, "lgA": True, "lgB": True, "heavyEnabled": True})
        self.assertEqual(r["extraAfter"], {"checked": False, "lgA": False, "lgB": False, "heavyEnabled": False})
        self.assertEqual(self.out["layNoPullsStopped"], {"checked": False, "lgA": False, "lgB": False, "heavyEnabled": False})

    def test_a_second_lay_press_clears_the_sentence_first(self):
        s = self.out["laySecond"]
        self.assertEqual(s["before"], LAY_HEAVY + LAY_BETWEEN)
        self.assertEqual((s["saidAtStart"], s["hiddenAtStart"]), ("", True))

    def test_another_control_ends_the_lay_move(self):
        self.assertEqual(sorted(self.out["layStop"]), ["heavy", "pulls", "slider"])
        for name, s in self.out["layStop"].items():
            self.assertTrue(s["mid"], name)
            self.assertFalse(s["layer"], name)
            self.assertFalse(s["faint"], name)
            self.assertEqual(s["said"], "", name)
            self.assertEqual((s["button"]["opacity"], s["button"]["disabled"], s["button"]["visible"]), ("", "false", True), name)

    def test_with_reduced_motion_the_lay_move_shows_the_end_then_clears(self):
        s = self.out["layStill"]
        self.assertTrue(s["layer"])
        self.assertEqual(s["said"], LAY_HEAVY + LAY_LEVEL)
        self.assertAlmostEqual(s["end"]["leftover"]["tip"][1], s["end"]["leftover"]["y1"], delta=0.05)   # level: all sideways
        self.assertIsNone(s["end"]["along"])
        self.assertFalse(s["layerAfter"])


if __name__ == "__main__":
    unittest.main()
