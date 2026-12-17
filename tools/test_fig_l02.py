"""The exploded view's "Follow the push" steps (FIG-L02): what they say is on file as a claim, they never start by
themselves, and (with a browser on this machine) they step through the parts in order, marking each one, and leave nothing
marked when they end or when the names practice starts. The big end, marked by itself, shows on the drawing. On the
lever-arm figure, at every whole degree and each rod length, the crankpin's and crank throw's leaders cross neither the
lever arm, the line of the rod's push nor any other leader, and pass clear of them and of the other labels.

The browser part builds the lesson page into a temporary folder and drives the steps the way a learner would: the buttons,
a hover and a tap on another part, Back, Next, Done and the names practice. Without Edge, Chrome or Chromium the browser
tests are skipped."""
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
STEPS = [
    (["piston"], "Piston", "Gas pressure pushes down on its top."),
    (["pin"], "Piston pin", "It passes through the piston and the upper end of the rod, so the push goes into the rod."),
    (["rod", "rodUpper", "bigEnd"], "Connecting rod", "It carries the push down along its length."),
    (["bigEnd", "rodShellU", "rodCap"], "Big end, rod bearing and rod cap", "The top half of the big end pushes on the crankpin through the upper bearing shell; the cap holds the big end together round the pin."),
    (["crankpin", "radius", "centerLine"], "Crankpin", "It takes the push, one crank radius away from the crankshaft's center line."),
    (["crankpin", "throw"], "Crank throw", "Its two side pieces hold the crankpin out from the main journals and carry the push to them."),
    (["mainJ", "mainShell", "mainCap", "centerLine"], "Main journals", "They sit on the line the crankshaft turns about and press on the main bearings, held by the main bearing caps and the block (not drawn)."),
]


def line(k):
    _, name, text = STEPS[k]
    return f"{k + 1} of {len(STEPS)}{name}. {text}"


class Records(unittest.TestCase):
    def test_every_sentence_is_in_a_claim(self):
        claims = json.loads((COURSE / "claims" / "FIG-L02.json").read_text(encoding="utf-8"))["claims"]
        c = next(c for c in claims if "Follow the push" in c["text"])
        for _, name, text in STEPS:
            self.assertIn(text[0].lower() + text[1:], c["text"], name)
        self.assertTrue(c["citations"])

    def test_the_look_line_points_to_the_steps(self):
        figs = json.loads((COURSE / "visuals" / "figures.json").read_text(encoding="utf-8"))
        f = next(f for s in figs["sets"] for f in s["figures"] if f["id"] == "exploded-view")
        self.assertIn("Step through the push", f["look"])

    def test_the_page_cannot_start_the_steps_by_itself(self):
        """The page plays a figure that has a play button (data-a or data-act "play", or a button worded Play or Pause)."""
        js = (COURSE / "visuals" / "l02-figures.js").read_text(encoding="utf-8")
        body = js[js.index("function explodedView"):js.index("function equalDisplacement")]
        self.assertNotRegex(body, r'data-(a|act)"?[:=]\s*"play"')
        self.assertNotRegex(body, r'btn\("\w+", "(Play|Pause)"\)')


# ---------------------------------------------------------------------------------------------- browser

COLLECT = r"""<script>
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS, steps: [] };
  try { await drive(out); } catch (e) { out.errors.push("driving: " + e); }
  const pre = document.createElement("pre"); pre.id = "l2result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
async function drive(out) {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const fig = document.querySelector('[data-figure="exploded-view"]'), svg = fig.querySelector("svg");
  const b = k => fig.querySelector(`[data-push="${k}"]`);
  const shown = n => !!n && n.offsetParent !== null;
  const hot = () => [...new Set([...svg.querySelectorAll("[data-part].fig-hot")].map(n => n.dataset.part))].sort();
  const live = fig.querySelector('[data-r="push"]'), lineBox = live.parentElement;
  const state = () => ({ hot: hot(), live: live.textContent, line: shown(lineBox), go: shown(b("go")), next: shown(b("next")),
    back: shown(b("back")), done: shown(b("done")), focus: document.activeElement && document.activeElement.dataset.push || null });
  const partNode = k => svg.querySelector(`[data-part="${k}"][role="img"]`);
  const at = (k, type) => { const r = partNode(k).getBoundingClientRect(); return { clientX: r.left + r.width / 2, clientY: r.top + r.height / 2 }; };
  out.rest = state();
  const be = svg.querySelector('[data-part="bigEnd"][role="img"] polygon');
  out.bigEndFill = getComputedStyle(be).fill;
  out.rodFill = getComputedStyle(svg.querySelector('[data-part="rod"][role="img"] polygon:last-of-type')).fill;
  b("go").click(); await wait(200);
  for (let k = 0; k < 7; k++) {
    const s = state(); s.backDisabled = b("back").disabled; s.height = lineBox.getBoundingClientRect().height;
    s.bigEndFaded = svg.querySelector('[data-part="bigEnd"][role="img"]').matches("svg.push-on > .fig-part:not(.fig-hot)");
    out.steps.push(s);
    if (k < 6) { b("next").click(); await wait(20); }
  }
  // back from the last step, then hover another part and leave the drawing
  b("back").click(); await wait(20); out.back = state();
  svg.querySelector('[data-part="rod"][role="img"] polygon').dispatchEvent(new PointerEvent("pointermove", Object.assign({ bubbles: true, pointerType: "mouse" }, at("rod"))));
  out.hover = state();
  svg.dispatchEvent(new PointerEvent("pointerleave", { pointerType: "mouse" }));
  out.left = state();
  // tap another part, then Next: the step's mark only
  svg.querySelector('[data-part="pin"][role="img"] polygon').dispatchEvent(new MouseEvent("click", Object.assign({ bubbles: true }, at("pin"))));
  out.tapped = state();
  b("next").click(); await wait(20); out.afterTap = state();
  svg.dispatchEvent(new PointerEvent("pointerleave", { pointerType: "mouse" }));
  out.afterTapLeave = state();
  b("next").click(); await wait(20);
  out.ended = state();
  svg.dispatchEvent(new PointerEvent("pointerleave", { pointerType: "mouse" }));
  out.endedLeave = state();
  // Done part way, and Escape
  b("go").click(); await wait(200); b("next").click(); await wait(20);
  b("done").click(); await wait(20); out.done = state();
  b("go").click(); await wait(200);
  b("next").dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true })); await wait(20); out.escape = state();
  // the names practice ends the steps and hides the control; leaving it shows the control at rest
  b("go").click(); await wait(200); b("next").click(); await wait(20);
  document.querySelector('[data-np-figure="exploded-view"]').click(); await wait(200);
  out.practice = state(); out.practicePush = shown(fig.querySelector(".fig-push"));
  out.practiceHot = hot();
  await wait(300);
  out.practiceLate = live.textContent;
  [...document.querySelectorAll(".np-exit")].find(shown).click(); await wait(200);
  out.leftPractice = state(); out.leftPush = shown(fig.querySelector(".fig-push"));
  leverSweep(out);
}
// the lever-arm figure at every whole degree for each rod length, turning up from TDC and then down from BDC: the lines,
// the label boxes (in drawing units) and where the three moving labels sit
function leverSweep(out) {
  const fig = document.querySelector('[data-figure="lever-arm"]'), svg = fig.querySelector("svg");
  const slider = fig.querySelector('input[data-a="th"]');
  const ln = n => ["x1", "y1", "x2", "y2"].map(a => +n.getAttribute(a));
  const lab = k => svg.querySelector(`g[data-part="${k}"][aria-hidden="true"]`);
  const box = g => { if (!g || g.style.display === "none") return null; const b = g.querySelector("text").getBBox(); return [b.x, b.y, b.x + b.width, b.y + b.height]; };
  const at = k => { const t = lab(k).querySelector("text"); return [+t.querySelector("tspan").getAttribute("x"), +t.getAttribute("y")]; };
  out.lever = [];
  for (const R of ["3", "3.5", "4"]) {
    slider.value = 0; slider.dispatchEvent(new Event("input"));
    fig.querySelector(`[data-r3="${R}"]`).click();
    for (const way of ["up", "down"]) for (let i = 0; i <= 180; i++) {
      const th = way === "up" ? i : 180 - i;
      slider.value = th; slider.dispatchEvent(new Event("input"));
      const armG = svg.querySelector('[data-part="arm"][role="img"]'), sq = armG.querySelector("path").getAttribute("d");
      const cp = svg.querySelector('[data-part="crankpin"][role="img"] circle'), arm = ln(armG.querySelector("line"));
      const rec = { R: +R, th, way, arm, square: sq ? sq.match(/-?[\d.]+/g).map(Number) : [],
        rodLine: ln(svg.querySelector('[data-part="rodLine"][role="img"] line')), pin: [+cp.getAttribute("cx"), +cp.getAttribute("cy"), +cp.getAttribute("r")],
        leaders: {}, boxes: {}, where: [at("crankpin"), at("crank"), lab("arm").style.display === "none" ? null : Math.round(at("arm")[1] - arm[3])] };
      for (const k of ["crankpin", "crank", "rod", "pin", "journal", "wall"]) { const l = lab(k).querySelector("line"); if (l) rec.leaders[k] = ln(l); }
      for (const k of ["crankpin", "crank", "rod", "pin", "journal", "wall", "arm", "piston"]) rec.boxes[k] = box(lab(k));
      out.lever.push(rec);
    }
  }
}
</script>"""

REST = {"hot": [], "live": "", "line": False, "go": True, "next": False, "back": False, "done": False}


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class FollowThePush(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t) if p.stem == "L02")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                                      "--virtual-time-budget=20000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=180, encoding="utf-8")
        found = re.search(r'<pre id="l2result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figure did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))

    def at_rest(self, s, focus=None):
        self.assertEqual({k: s[k] for k in REST}, REST)
        if focus:
            self.assertEqual(s["focus"], focus)

    def test_no_errors(self):
        self.assertEqual(self.out["errors"], [])

    def test_at_rest_only_the_button_shows(self):
        self.at_rest(self.out["rest"])

    def test_the_steps_mark_each_part_in_order_with_its_sentence(self):
        steps = self.out["steps"]
        self.assertEqual(len(steps), 7)
        for k, s in enumerate(steps):
            self.assertEqual(s["hot"], sorted(STEPS[k][0]), k)
            self.assertEqual(s["live"], line(k), k)
            self.assertTrue(s["line"] and s["next"] and s["back"] and s["done"] and not s["go"], k)
            self.assertEqual(s["backDisabled"], k == 0, k)
            self.assertEqual(s["focus"], "next", k)

    def test_the_line_keeps_one_height(self):
        self.assertEqual(len({round(s["height"], 1) for s in self.out["steps"]}), 1)

    def test_back_goes_one_step_back(self):
        self.assertEqual(self.out["back"]["hot"], sorted(STEPS[5][0]))
        self.assertEqual(self.out["back"]["live"], line(5))

    def test_a_hovered_part_is_marked_alone_and_the_step_comes_back(self):
        self.assertEqual(self.out["hover"]["hot"], ["rod"])
        self.assertEqual(self.out["left"]["hot"], sorted(STEPS[5][0]))

    def test_a_tapped_part_gives_way_to_the_next_step(self):
        self.assertEqual(self.out["tapped"]["hot"], ["pin"])
        self.assertEqual(self.out["afterTap"]["hot"], sorted(STEPS[6][0]))
        self.assertEqual(self.out["afterTapLeave"]["hot"], sorted(STEPS[6][0]))
        self.assertEqual(self.out["afterTap"]["live"], line(6))

    def test_next_on_the_last_step_ends_with_nothing_marked(self):
        self.at_rest(self.out["ended"], "go")
        self.at_rest(self.out["endedLeave"])

    def test_done_and_escape_end_the_steps(self):
        self.at_rest(self.out["done"], "go")
        self.at_rest(self.out["escape"], "go")

    def test_the_names_practice_ends_the_steps_and_hides_them(self):
        self.assertFalse(self.out["practicePush"])
        self.assertEqual(self.out["practice"]["live"], "")
        self.assertEqual(self.out["practiceLate"], "")
        self.assertEqual(self.out["practiceHot"], [])

    def test_the_big_end_shows_when_marked(self):
        """The big end is drawn in the rod's colour over the rod (not a see-through overlay), and it is not faded in the
        steps that mark it."""
        self.assertNotIn(self.out["bigEndFill"], ("transparent", "none", "rgba(0, 0, 0, 0)"))
        self.assertEqual(self.out["bigEndFill"], self.out["rodFill"])
        for k, s in enumerate(self.out["steps"]):
            self.assertEqual(s["bigEndFaded"], "bigEnd" not in STEPS[k][0], k)

    def test_lever_arm_leaders_stay_clear(self):
        """At every whole degree and each rod length, the crankpin's and crank throw's leaders (outside the crankpin's
        circle) cross no lever arm, line of the rod's push or other leader, keep at least 2 units from the drawn edge of
        the lever arm, its right-angle mark and the rod's line, and run through no other label."""
        recs = self.out["lever"]
        self.assertEqual(len(recs), 3 * 2 * 181)
        bad = []
        for r in recs:
            for k in ("crankpin", "crank"):
                ax, ay, bx, by = r["leaders"][k]
                a, b = (ax, ay), (bx, by)
                if k == "crankpin":
                    a = leave_circle(a, b, r["pin"][:2], r["pin"][2])
                others = [(r["rodLine"], 0.75)]
                if math.dist(r["arm"][:2], r["arm"][2:]) > 6:
                    others.append((r["arm"], 2))
                    sq = r["square"]
                    others += [((sq[0], sq[1], sq[2], sq[3]), 0.75), ((sq[2], sq[3], sq[4], sq[5]), 0.75)]
                others += [(v, 0.4) for n, v in r["leaders"].items() if n != k]
                for (x1, y1, x2, y2), w in others:
                    if seg_gap(a, b, (x1, y1), (x2, y2)) - w < 2:
                        bad.append((r["R"], r["th"], k, "line", (x1, y1, x2, y2)))
                for n, bx_ in r["boxes"].items():
                    if bx_ and n != k and seg_box_gap(a, b, bx_) < 1:
                        bad.append((r["R"], r["th"], k, "label", n))
                if seg_gap(a, b, (150, 330), (150, 330)) < 9:
                    bad.append((r["R"], r["th"], k, "journal"))
        self.assertEqual(bad, [])

    def test_lever_arm_labels_keep_apart(self):
        """At every whole degree, each rod length and either way of turning, no two labels' boxes come closer than 3
        drawing units (a readable gap between lines of 13-unit type)."""
        bad = []
        for r in self.out["lever"]:
            boxes = [(k, b) for k, b in r["boxes"].items() if b]
            for i, (k, a) in enumerate(boxes):
                for n, b in boxes[i + 1:]:
                    if {k, n} <= {"rod", "pin", "journal", "wall", "piston"}:
                        continue                                     # labels that do not move with the crank's layout
                    if box_gap(a, b) < 3:
                        bad.append((r["R"], r["way"], r["th"], k, n, round(box_gap(a, b), 1)))
        self.assertEqual(bad, [])

    def test_lever_arm_labels_move_seldom(self):
        """Turning the crank from TDC to BDC or back, the moving labels (crankpin, crank throw, lever arm) change place
        at most 5 times, and a layout once left does not come back in the same sweep: no label goes back and forth."""
        for R in (3, 3.5, 4):
            for way in ("up", "down"):
                # the lever arm's label being hidden or shown is not a move
                lays, last = [], None
                for r in (x for x in self.out["lever"] if x["R"] == R and x["way"] == way):
                    w = r["where"]
                    key = (tuple(w[0]), tuple(w[1]), w[2] if w[2] is not None else (last[2] if last else None))
                    if key != last:
                        lays.append(key)
                    last = key
                self.assertLessEqual(len(lays) - 1, 5, (R, way, lays))
                self.assertEqual(len(lays), len(set(lays)), (R, way, lays))

    def test_after_the_practice_the_control_is_at_rest(self):
        self.assertTrue(self.out["leftPush"])
        self.at_rest(self.out["leftPractice"])


def _pd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    q = dx * dx + dy * dy
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / q)) if q else 0
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _crosses(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def seg_gap(a, b, c, d):
    """Least distance between segments a-b and c-d (0 if they cross)."""
    if _crosses(a, b, c, d):
        return 0
    return min(_pd(a, c, d), _pd(b, c, d), _pd(c, a, b), _pd(d, a, b))


def box_gap(a, b):
    """Least distance between two boxes [x0, y0, x1, y1] (0 if they overlap)."""
    dx, dy = max(a[0] - b[2], b[0] - a[2], 0), max(a[1] - b[3], b[1] - a[3], 0)
    return math.hypot(dx, dy)


def seg_box_gap(a, b, box):
    x0, y0, x1, y1 = box
    if x0 <= a[0] <= x1 and y0 <= a[1] <= y1:
        return 0
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return min(seg_gap(a, b, c[i], c[(i + 1) % 4]) for i in range(4))


def leave_circle(a, b, c, r):
    """Where the segment from a (inside the circle) toward b leaves the circle about c of radius r."""
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    fx, fy = a[0] - c[0], a[1] - c[1]
    k, q = fx * ux + fy * uy, fx * fx + fy * fy - r * r
    if q >= 0:
        return a
    s = -k + math.sqrt(k * k - q)
    return (a[0] + ux * s, a[1] + uy * s)


if __name__ == "__main__":
    unittest.main()
