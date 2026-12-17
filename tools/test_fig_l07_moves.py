"""The one-press move in the Lesson 7 drawings: "Start the crankshaft turning" (camshaft-drives, the chain panel).

A chain bends freely, so it can only pull. The move draws a chain one link longer than the loop, so that its slack can be seen,
turns the crankshaft two turns with the tensioner backed away, and then lets the tensioner in to take up the slack. The facts the
drawing must show, each checked here with arithmetic done from the drawing's own coordinates, independently of the figure code
(the drive is rebuilt from its tooth counts by test_fig_l07.drive; the path through the tensioner's face is rebuilt here):

1. The camshaft sprocket turns at exactly half the crankshaft sprocket's angle at every moment, and the crankshaft goes from rest
   to rest through two turns, so the drawing ends as it began.
2. The links on each sprocket stay in its teeth: on the crankshaft sprocket at the same angles, against its turning, as the drawing's
   own chain; on the camshaft sprocket at its own whole-tooth steps.
3. The chain keeps its length: N + 1 links, each one pitch (as a chord) from the next, and no link inside a sprocket.
4. The pulled side (from the camshaft sprocket down to the crankshaft sprocket) is straight at every moment: the pull holds it tight.
   All the slack is on the other side, which bows outward while the tensioner is away.
5. The tensioner never cuts into the chain; it is clear of it until it comes in, then presses on it to the end, and at the end
   the chain is tight all round: the path through the tensioner's face is exactly the chain's length.
6. The words drawn with the move never touch a link, the chain's line, the tensioner or each other.
7. The button hides while the move plays (keeping its place and the keyboard focus); the ending sentence comes at the end and
   stays; the drawing fades back in as the move fades out, and is then as it was; a second press starts again from the opening
   sentence, which is never empty; moving another control ends the move cleanly; with reduced motion the end state shows at once,
   then clears.
8. On a 375 x 812 screen the button and the whole chain drawing fit in view together, under the figure's sticky controls.

Without Edge, Chrome or Chromium the browser tests are skipped."""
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
from test_fig_l07 import D7, drive

DOMAIN = "engine-mechanics"
COURSE = Path(study.__file__).resolve().parent.parent / "courses" / DOMAIN
REST = ("A chain bends freely, so it can only pull. Start the crankshaft turning with the tensioner backed away, and watch both "
        "sides of the chain.")
DONE = ("The crankshaft sprocket pulled the chain down on the right, so that side stayed tight and turned the camshaft. The left "
        "side carried no pull and stayed loose until the tensioner pressed on it and took up the slack.")
BUTTON = "Start the crankshaft turning"
ROLLER, FACE_HALF, STATION, T1, T2 = 3.1, 17, 0.42, 20, 40

COLLECT = r"""<script>
window.requestAnimationFrame = cb => setTimeout(() => cb(performance.now()), 16);
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS, width: innerWidth, height: innerHeight };
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const until = async (ok, max = 30000) => { const t = performance.now(); while (!ok() && performance.now() - t < max) await wait(40); return ok(); };
  const f = document.querySelector('[data-figure="camshaft-drives"]'), b = f.querySelector('[data-m="pull"]'), said = f.querySelector('[data-r="said"]');
  const svg = f.querySelector('[data-r="c"] svg'), layer = svg.querySelector(".fig-move"), g = layer.parentNode;
  const shown = n => { for (let e = n; e && e.nodeType === 1; e = e.parentNode) { const cs = getComputedStyle(e); if (cs.display === "none" || cs.visibility === "hidden" || +cs.opacity === 0) return false; } return true; };
  const op = n => { let o = 1; for (let e = n; e && e.nodeType === 1; e = e.parentNode) { const cs = getComputedStyle(e); if (cs.display === "none") return 0; o *= +cs.opacity; } return o; };
  const btnState = () => ({ opacity: b.style.opacity, events: b.style.pointerEvents, disabled: b.getAttribute("aria-disabled"),
    focused: document.activeElement === b, visible: b.checkVisibility(), text: b.textContent.trim() });
  const rot = n => +(/rotate\(([-\d.e]+)\)/.exec(n.getAttribute("transform") || "rotate(0)") || [0, 0])[1];
  const sprockets = () => { const gs = [...svg.querySelectorAll('[data-part="sprocket"] > g')]; return { cam: gs[0].firstElementChild, crank: gs[1].firstElementChild }; };
  const drawn = () => [...svg.querySelectorAll("*")].filter(n => !n.children.length && shown(n))
    .map(n => n.tagName + [...n.attributes].filter(a => a.name !== "class").map(a => a.name + "=" + a.value).join(" ") + n.textContent).join("\n");
  // a point of an element's own frame, in the frame of the group the chain is drawn in (crankshaft at 0, 0)
  const inG = (n, x, y) => { const m = g.getCTM().inverse().multiply(n.getCTM()); return [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]; };
  const k = () => svg.viewBox.baseVal.width / svg.getBoundingClientRect().width;
  // an element's box on screen, in the chain group's frame (the svg's units, shifted to the crankshaft's center)
  const boxG = n => { const r = n.getBoundingClientRect(), s = svg.getBoundingClientRect(), kk = k(), o = inG(svg, 0, 0);
    return { x: (r.left - s.left) * kk + o[0], y: (r.top - s.top) * kk + o[1], w: r.width * kk, h: r.height * kk }; };
  const read = () => {
    const sp = sprockets(), mv = layer.firstElementChild, ten = mv.querySelector("rect");
    const texts = [...mv.querySelectorAll("text")].filter(t => op(t) > 0.01).map(t => Object.assign(boxG(t), { s: t.textContent }));
    const arrow = [...mv.querySelectorAll("g > g line, g > g polygon")].filter(n => op(n) > 0.01).map(boxG);
    return { crank: rot(sp.crank), cam: rot(sp.cam),
      rollers: [...mv.querySelectorAll("circle")].map(c => [+c.getAttribute("cx"), +c.getAttribute("cy")]),
      line: (mv.querySelector("path").getAttribute("d") || "").slice(1).replace(" Z", "").split(" L").filter(Boolean).filter((_, i) => i % 4 === 0).map(p => p.split(",").map(Number)),
      ten: [[0, 0], [30, 0], [30, 12], [0, 12]].map(([x, y]) => inG(ten, x, y)),
      texts, arrow, layerOp: op(layer), stillOp: op(svg.querySelector('[data-part="chainT"]')), said: said.textContent,
      readout: f.querySelector('[data-r="read"]').textContent, deg: f.querySelector('[data-r="deg"]').textContent,
      slider: f.querySelector('input[type="range"]').value };
  };
  // the drawing's own chain at rest, for the link angles on the crankshaft sprocket
  { const run = svg.querySelector('[data-part="chainT"]'), sp = sprockets();
    out.rest = { crank: rot(sp.crank), cam: rot(sp.cam), rollers: [...run.querySelectorAll("circle")].map(c => [+c.getAttribute("cx"), +c.getAttribute("cy")]) }; }
  // the layout on this screen: the button, the sticky controls and the chain drawing, scrolled so the button is just under them
  { const sticky = f.querySelector(".l7-sticky");
    b.scrollIntoView({ block: "start" }); await wait(50);
    window.scrollBy(0, b.getBoundingClientRect().top - sticky.getBoundingClientRect().height - 8); await wait(50);
    const r = n => n.getBoundingClientRect().toJSON();
    out.layout = { sticky: r(sticky), button: r(b), said: r(said.parentNode), svg: r(svg), scrollW: document.documentElement.scrollWidth }; }
  // ---- one press, sampled all the way through
  const before = drawn();
  b.focus(); b.click();
  const run = { during: btnState(), samples: [] };
  while (layer.style.display !== "none") { run.samples.push(read()); await wait(61); }
  run.after = btnState(); run.sameAfter = drawn() === before; run.saidAfter = said.textContent;
  out.run = run;
  // ---- a second press starts again from the opening sentence
  await until(() => b.getAttribute("aria-disabled") === "false");
  b.click(); await wait(30);
  out.second = { said: said.textContent, before: run.saidAfter };
  // ---- another control ends it cleanly
  await wait(1500);
  f.querySelector('[data-act="fwd"]').click(); await wait(60);
  out.ended = { layer: shown(layer), button: btnState(), stillOp: op(svg.querySelector('[data-part="chainT"]')), crank: rot(sprockets().crank),
    readCrank: f.dataset.crank, said: said.textContent };
  // ---- reduced motion: the loose state at once, then the end state with the closing sentence, then cleared
  const mm = window.matchMedia;
  window.matchMedia = q => /reduce/.test(q) ? { matches: true } : mm.call(window, q);
  const before2 = drawn();
  b.click(); await wait(60);
  out.still = { loose: read() };
  await until(() => said.textContent !== out.still.loose.said); await wait(60);
  out.still.end = read(); out.still.said = said.textContent;
  await until(() => b.getAttribute("aria-disabled") === "false");
  out.still.layerAfter = shown(layer); out.still.sameAfter = drawn() === before2; out.still.saidAfter = said.textContent;
  window.matchMedia = mm;
  const pre = document.createElement("pre"); pre.id = "l7moves"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
  if (parent !== window) { const p2 = parent.document.createElement("pre"); p2.id = "l7moves"; p2.textContent = pre.textContent; parent.document.body.appendChild(p2); }
}, 800));
</script>"""


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def seg_dist(p, a, b):
    ax, ay, bx, by = *a, *b
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    t = max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L2)) if L2 else 0.0
    return math.hypot(p[0] - ax - t * (bx - ax), p[1] - ay - t * (by - ay))


def inside(p, poly):
    n, c = len(poly), False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def poly_dist(p, poly):
    """Distance from p to a closed polygon's edge, negative inside."""
    d = min(seg_dist(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))
    return -d if inside(p, poly) else d


def overlap(a, b, pad=0.0):
    return a["x"] < b["x"] + b["w"] + pad and b["x"] < a["x"] + a["w"] + pad and a["y"] < b["y"] + b["h"] + pad and b["y"] < a["y"] + a["h"] + pad


class Geometry:
    """The drive rebuilt from its tooth counts, and the path round the tensioner's face (the chain one link longer)."""

    def __init__(self):
        m = drive()
        self.m = m
        r1, r2, D, b, Lt = m["r1"], m["r2"], m["D"], m["beta"], m["Lt"]
        self.A2, self.A1 = (r2 * math.cos(b), -D + r2 * math.sin(b)), (r1 * math.cos(b), r1 * math.sin(b))
        self.S1, self.S2 = (-r1 * math.cos(b), r1 * math.sin(b)), (-r2 * math.cos(b), -D + r2 * math.sin(b))
        self.u = ((self.S2[0] - self.S1[0]) / Lt, (self.S2[1] - self.S1[1]) / Lt)
        self.n_out = (self.u[1], -self.u[0])                   # points away from the loop's inside, to the left
        self.Lc = m["L"] + m["pitch"]

    def offset_left(self, p):
        """How far p is outward of the loose side's straight line, and how far along it (0 to 1) from the crankshaft sprocket."""
        d = (p[0] - self.S1[0], p[1] - self.S1[1])
        return d[0] * self.n_out[0] + d[1] * self.n_out[1], (d[0] * self.u[0] + d[1] * self.u[1]) / self.m["Lt"]

    def taut_length(self, mo):
        """Length of the path with no slack through the face at offset mo (outward positive)."""
        m, (ux, uy), (nx, ny) = self.m, self.u, self.n_out
        r1, r2, D, b, Lt = m["r1"], m["r2"], m["D"], m["beta"], m["Lt"]
        M = (self.S1[0] + ux * Lt * STATION + nx * mo, self.S1[1] + uy * Lt * STATION + ny * mo)
        E1, E2 = (M[0] - ux * FACE_HALF, M[1] - uy * FACE_HALF), (M[0] + ux * FACE_HALF, M[1] + uy * FACE_HALF)
        d1, q = math.hypot(*E1), (E2[0], E2[1] + D)
        d2 = math.hypot(*q)
        f1 = math.atan2(E1[1], E1[0]) - math.acos(r1 / d1)
        while f1 < b:
            f1 += 2 * math.pi
        f2 = (math.atan2(q[1], q[0]) + math.acos(r2 / d2)) % (2 * math.pi)
        return (Lt + r1 * (f1 - b) + math.sqrt(d1 * d1 - r1 * r1) + 2 * FACE_HALF + math.sqrt(d2 * d2 - r2 * r2)
                + r2 * (2 * math.pi + b - f2))


def residue(angle, step):
    r = angle % step
    return min(r, step - r)


def mod_diff(a, b, step):
    d = (a - b) % step
    return min(d, step - d)


class Records(unittest.TestCase):
    def test_the_move_has_its_claim_and_its_words(self):
        claims = json.loads((COURSE / "claims" / "FIG-L07.json").read_text(encoding="utf-8"))["claims"]
        where = " ".join(c["where"] for c in claims)
        self.assertIn(f"'{BUTTON}' button", where)
        fig = next(f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                   for f in s["figures"] if f["id"] == "camshaft-drives")
        self.assertIn(BUTTON, fig["look"])
        self.assertIn("one link longer", fig["about"])          # the slack is drawn larger than life, and the page says so
        js = (COURSE / "visuals" / "l07-figures.js").read_text(encoding="utf-8")
        self.assertIn(json.dumps(REST), js)
        self.assertIn(json.dumps(DONE), js)

    def test_no_slack_or_tension_figure_is_given(self):
        fig = next(f for s in json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))["sets"]
                   for f in s["figures"] if f["id"] == "camshaft-drives")
        text = REST + DONE + fig["look"] + fig["about"]
        self.assertNotRegex(text, r"\d\s*(mm|in|inch|N|lb|%)\b")


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class Move(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L07") if p.stem == "L07")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 375}), 1)
            (Path(t) / "run.html").write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            # a browser window cannot be as narrow as a phone: the page runs in a frame of the phone's size
            f = Path(t) / "phone.html"
            f.write_text('<!doctype html><body style="margin:0"><iframe src="run.html" width="375" height="812" style="border:0">'
                         '</iframe></body>', encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=800,900",
                                      "--virtual-time-budget=200000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=300, encoding="utf-8")
        found = re.search(r'<pre id="l7moves">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figure did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))
        cls.geo = Geometry()
        cls.moving = [s for s in cls.out["run"]["samples"] if s["layerOp"] > 0.999]

    def test_no_errors_while_pressing_the_button(self):
        self.assertEqual(self.out["errors"], [])

    def test_the_run_was_sampled_from_start_to_end(self):
        s = self.out["run"]["samples"]
        self.assertGreater(len(s), 100)
        self.assertAlmostEqual(s[0]["crank"], self.out["rest"]["crank"], places=6)
        self.assertAlmostEqual(s[-1]["crank"] - s[0]["crank"], 720, places=3)

    # 1
    def test_the_camshaft_turns_at_half_the_crankshafts_angle_at_every_moment(self):
        for s in self.out["run"]["samples"]:
            self.assertAlmostEqual(s["cam"], s["crank"] / 2, places=2, msg=s["crank"])

    def test_the_crankshaft_starts_from_rest_and_comes_to_rest(self):
        c = [s["crank"] for s in self.out["run"]["samples"]]
        steps = [b - a for a, b in zip(c, c[1:])]
        self.assertTrue(all(d >= -1e-9 for d in steps))                 # only forward
        top = max(steps)
        self.assertLess(steps[next(i for i, d in enumerate(steps) if d > 0)], top / 3)    # it starts slowly
        last = max(i for i, d in enumerate(steps) if d > 0)
        self.assertLess(steps[last], top / 3)                             # and slows to a stop

    # 2, 3
    def test_the_links_stay_in_the_teeth_and_the_chain_keeps_its_length(self):
        m, geo = self.geo.m, self.geo
        p, r1, r2, D = m["pitch"], m["r1"], m["r2"], m["D"]
        step1, step2 = 360 / T1, 360 / T2
        on1 = lambda q: abs(math.hypot(*q) - r1) < 0.05
        on2 = lambda q: abs(math.hypot(q[0], q[1] + D) - r2) < 0.05
        ang1 = lambda q: math.degrees(math.atan2(q[1], q[0]))
        ang2 = lambda q: math.degrees(math.atan2(q[1] + D, q[0]))
        rest = self.out["rest"]
        ref1 = next(ang1(q) - rest["crank"] for q in rest["rollers"] if on1(q))
        ref2 = next(ang2(q) - rest["cam"] for q in rest["rollers"] if on2(q))
        for s in self.out["run"]["samples"] + [self.out["still"]["end"]]:
            R = s["rollers"]
            self.assertEqual(len(R), D7["N"] + 1)
            n1 = [q for q in R if on1(q)]
            n2 = [q for q in R if on2(q)]
            self.assertGreaterEqual(len(n1), 6)
            self.assertGreaterEqual(len(n2), 16)
            for q in n1:
                self.assertLess(mod_diff(ang1(q) - s["crank"], ref1, step1), 0.02, (s["crank"], q))
            for q in n2:
                self.assertLess(mod_diff(ang2(q) - s["cam"], ref2, step2), 0.02, (s["crank"], q))
            for a, b in zip(R, R[1:] + R[:1]):
                self.assertLessEqual(dist(a, b), p + 0.02, s["crank"])
                # links are set a pitch apart along the path (as the drawing's own chain is), so where the path bends round a
                # corner of the tensioner's face the straight distance across is shorter; the links never overlap
                self.assertGreater(dist(a, b), 0.85 * p, s["crank"])
            for q in R:
                self.assertGreater(math.hypot(*q), r1 - 0.05)
                self.assertGreater(math.hypot(q[0], q[1] + D), r2 - 0.05)

    # 4
    def test_the_pulled_side_is_straight_and_the_slack_is_on_the_other_side(self):
        A1, A2 = self.geo.A1, self.geo.A2
        for s in self.out["run"]["samples"]:
            right = [q for q in s["rollers"] if q[0] > 0 and A2[1] + 4 < q[1] < A1[1] - 4]
            self.assertGreaterEqual(len(right), 10)
            for q in right:
                self.assertLess(seg_dist(q, A2, A1), 0.05, (s["crank"], q))
        # while the tensioner is away, the loose side bows outward along its whole length between the sprockets
        free = [s for s in self.moving if self.clearance(s) > 1]
        self.assertGreater(len(free), 30)
        for s in free:
            left = [self.geo.offset_left(q) for q in s["rollers"] if q[0] < 0]
            mid = [o for o, t in left if 0.25 < t < 0.75]
            self.assertTrue(mid and all(o > 3 for o in mid), (s["crank"], mid))

    def clearance(self, s):
        """How far the tensioner is from the chain: from its outline to the nearest link, less the link's radius."""
        return min(poly_dist(q, s["ten"]) for q in s["rollers"]) - ROLLER

    # 5
    def test_the_tensioner_never_cuts_in_comes_in_and_presses_to_the_end(self):
        c = [self.clearance(s) for s in self.out["run"]["samples"]]
        self.assertTrue(all(x > -0.35 for x in c), min(c))                 # never into the chain (the links' round edges, drawn)
        touching = [i for i, x in enumerate(c) if x < 0.35]
        self.assertTrue(touching)
        first = touching[0]
        self.assertGreater(c[0], 15)                                        # it starts well away
        self.assertTrue(all(x < 0.35 for x in c[first:]))                   # once it is on the chain it stays on it
        self.assertLess(first / len(c), 0.6)

    def test_at_the_end_the_chain_is_tight_all_round(self):
        geo = self.geo
        for end in (self.out["run"]["samples"][-1], self.out["still"]["end"]):
            ten = end["ten"]
            # the face's line, from the tensioner's outline: the side nearer the loop, less the link's radius
            face = sorted(ten, key=lambda q: geo.offset_left(q)[0])[:2]
            mo = sum(geo.offset_left(q)[0] for q in face) / 2 - ROLLER
            self.assertLess(mo, -5)                                         # pressed in past the straight line
            self.assertAlmostEqual(geo.taut_length(mo), geo.Lc, delta=0.3)  # and the chain has nothing left over
        # the drawn chain really is longer than the drawing's own loop by one link: its slack
        self.assertAlmostEqual(geo.taut_length(0), geo.m["L"], delta=0.01)

    # 6
    def test_the_moves_words_touch_nothing(self):
        for s in self.out["run"]["samples"]:
            T = s["texts"]
            for i, t in enumerate(T):
                for u in T[i + 1:]:
                    self.assertFalse(overlap(t, u), (t, u))
                for q in s["rollers"] + s["line"]:
                    r = {"x": q[0] - ROLLER, "y": q[1] - ROLLER, "w": 2 * ROLLER, "h": 2 * ROLLER}
                    self.assertFalse(overlap(t, r, 1), (s["crank"], t["s"], q))
                xs, ys = [q[0] for q in s["ten"]], [q[1] for q in s["ten"]]
                self.assertFalse(overlap(t, {"x": min(xs), "y": min(ys), "w": max(xs) - min(xs), "h": max(ys) - min(ys)}, 1), t)
                for a in s["arrow"]:
                    self.assertFalse(overlap(t, a, 1), (t, a))
        words = {t["s"] for s in self.out["run"]["samples"] for t in s["texts"]}
        self.assertEqual(words, {"pulledtight", "loose"})

    # 7
    def test_the_button_hides_while_it_plays_and_comes_back(self):
        d, a = self.out["run"]["during"], self.out["run"]["after"]
        self.assertEqual((d["opacity"], d["events"], d["disabled"], d["focused"]), ("0", "none", "true", True))
        self.assertEqual((a["opacity"], a["events"], a["disabled"], a["visible"], a["text"]), ("", "", "false", True, BUTTON))
        self.assertTrue(self.out["run"]["sameAfter"])

    def test_the_sentence_opens_ends_stays_and_is_never_empty(self):
        s = self.out["run"]["samples"]
        self.assertEqual(s[0]["said"], REST)
        self.assertTrue(all(x["said"] in (REST, DONE) for x in s))
        self.assertEqual(s[-1]["said"], DONE)
        self.assertEqual(self.out["run"]["saidAfter"], DONE)
        self.assertEqual(self.out["second"], {"said": REST, "before": DONE})
        # the sentence comes when the turning has stopped and the tensioner is in
        first_done = next(x for x in s if x["said"] == DONE)
        self.assertAlmostEqual(first_done["crank"] - s[0]["crank"], 720, places=3)

    def test_the_drawing_fades_back_in_as_the_move_fades_out(self):
        fading = [x for x in self.out["run"]["samples"] if 0.02 < x["layerOp"] < 0.98]
        self.assertGreater(len(fading), 3)
        for x in fading:
            self.assertAlmostEqual(x["stillOp"] + x["layerOp"], 1, delta=0.04)     # the drawing follows a frame behind
        for x in self.moving[len(self.moving) // 10:]:
            self.assertLess(x["stillOp"], 0.01)                             # the drawing's own chain is gone while the move plays

    def test_another_control_ends_the_move_cleanly(self):
        e = self.out["ended"]
        self.assertFalse(e["layer"])
        self.assertEqual((e["button"]["opacity"], e["button"]["disabled"]), ("", "false"))
        self.assertEqual(e["stillOp"], 1)
        self.assertEqual(float(e["readCrank"]) % 360, e["crank"] % 360)
        self.assertTrue(e["said"])

    def test_with_reduced_motion_the_loose_state_then_the_end_show_then_clear(self):
        st = self.out["still"]
        self.assertEqual(st["loose"]["said"], REST)
        self.assertGreater(self.clearance(st["loose"]), 15)                  # the tensioner backed away, the slack on the loose side
        self.assertEqual({t["s"] for t in st["loose"]["texts"]}, {"pulledtight", "loose"})
        self.assertEqual(st["said"], DONE)
        self.assertLess(self.clearance(st["end"]), 0.35)
        self.assertFalse(st["layerAfter"])
        self.assertTrue(st["sameAfter"])
        self.assertEqual(st["saidAfter"], DONE)

    def test_the_readout_follows_the_move_and_the_slider_stays(self):
        s = self.out["run"]["samples"]
        self.assertEqual(len({x["slider"] for x in s}), 1)
        for x in s:
            want = round(x["crank"]) % 720
            self.assertEqual(int(x["deg"]), want)
            self.assertTrue(x["readout"].startswith(f"Crankshaft {want}°."), x["readout"])
        self.assertGreater(len({x["deg"] for x in s}), 10)

    # 8
    def test_on_a_phone_the_button_and_the_chain_fit_in_view_together(self):
        self.assertEqual((self.out["width"], self.out["height"]), (375, 812))
        L = self.out["layout"]
        self.assertGreaterEqual(L["button"]["top"], L["sticky"]["bottom"] - 1)
        self.assertLessEqual(L["svg"]["bottom"], self.out["height"])
        self.assertLessEqual(L["button"]["bottom"], L["svg"]["top"])          # the button above the drawing
        self.assertGreaterEqual(L["said"]["top"], L["button"]["bottom"])          # the sentence between button and drawing,
        self.assertLessEqual(L["said"]["bottom"], L["svg"]["top"])                # so it is read together with the drawing
        self.assertLessEqual(L["scrollW"], 375)


if __name__ == "__main__":
    unittest.main()
