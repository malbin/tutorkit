"""The timing-gears figure in Lesson 1 with the camshaft gear put on one tooth off: the claim is on file, and (with a browser on
this machine) the drawn gears and the valve strip show what one tooth of error does.

The browser part builds the lesson page into a temporary folder, turns the crankshaft over the whole slider in the correct
setting, puts the camshaft gear one tooth off, turns it again, puts the gear back and turns it once more. Every readout, gear
angle and valve bar is compared with arithmetic done here from the drawing's tooth counts and the course's valve timing,
independently of the figure code. Without Edge, Chrome or Chromium the browser tests are skipped."""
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
TEETH = {"crankGear": 24, "idlerGear": 30, "camGear": 48, "pumpGear": 48}
RATIO = {"crankGear": 1, "idlerGear": -24 / 30, "camGear": 24 / 48, "pumpGear": 24 / 48}
MESHES = [("crankGear", "idlerGear"), ("idlerGear", "camGear"), ("idlerGear", "pumpGear")]
CAM_TOOTH = 360 / TEETH["camGear"]                    # 7.5 camshaft degrees
CRANK_TOOTH = CAM_TOOTH / RATIO["camGear"]            # 15 crankshaft degrees
VALVES = {"intake": (-15, 235), "exhaust": (490, 740)}  # FIG-L01-C03: the course's example timing, in crank degrees
STEPS = list(range(0, 3601, 15))


def load(name):
    return json.loads((COURSE / name).read_text(encoding="utf-8"))


class Records(unittest.TestCase):
    def test_the_figure_code_uses_the_course_valve_timing(self):
        js = (COURSE / "visuals" / "engine-figures.js").read_text(encoding="utf-8")
        self.assertIn("intake: { open: -15, close: 235", js)
        self.assertIn("exhaust: { open: 490, close: 740", js)

    def test_the_one_tooth_claim_is_on_file(self):
        claims = load("claims/FIG-L01.json")["claims"]
        c = next((c for c in claims if "one tooth off" in c["text"]), None)
        self.assertIsNotNone(c)
        self.assertIn("timing-gears", c["where"])
        self.assertTrue(c["citations"])
        for words in ("7.5", "15"):
            self.assertIn(words, c["text"])

    def test_the_look_line_names_the_move(self):
        f = next(f for s in load("visuals/figures.json")["sets"] if s["id"] == "FIG-L01" for f in s["figures"] if f["id"] == "timing-gears")
        self.assertIn("one tooth ahead, the way it turns", f["look"])
        self.assertIsNone(re.search(r"\d|°|early", f["look"]))     # the look line names the move, not its result


COLLECT = r"""<script>
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS, runs: {} };
  const fig = document.querySelector('[data-figure="timing-gears"]');
  const slider = fig.querySelector('[data-a="th"]'), btn = fig.querySelector('[data-a="tooth"]');
  const set = v => { slider.value = v; slider.dispatchEvent(new Event("input", { bubbles: true })); };
  const nums = s => s.match(/-?[\d.]+/g).map(Number);
  const gears = () => Object.fromEntries(["crankGear", "idlerGear", "camGear", "pumpGear"].map(p => {
    const t = nums(fig.querySelector(`svg > [data-part="${p}"]`).firstElementChild.getAttribute("transform"));
    return [p, t];
  }));
  const strip = () => [...fig.querySelectorAll(".fig-tooth-strip rect")].filter(r => r.style.display !== "none").map(r => ({
    due: r.getAttribute("stroke-dasharray") !== null, c: r.getAttribute("fill") === "none" ? r.style.stroke : r.style.fill,
    x: +r.getAttribute("x"), w: +r.getAttribute("width") }));
  const cursor = () => +[...fig.querySelectorAll(".fig-tooth-strip line")].pop().getAttribute("x1");
  const due = () => { const d = fig.querySelector('[data-part="camMarkDue"]').parentElement; return d.style.display !== "none"; };
  function run(name) {
    const r = out.runs[name] = { button: btn.textContent.trim(), state: fig.querySelector('[data-r="tooth"]').textContent.trim(),
      label: fig.querySelector(".fig-tooth-strip svg").getAttribute("aria-label"), steps: {} };
    for (let th = 0; th <= 3600; th += 15) {
      set(th);
      r.steps[th] = { gears: gears(), marks: [...fig.querySelectorAll('[data-r="marks"] li')].map(l => [l.className, l.textContent.trim()]),
        strip: strip(), cursor: cursor(), due: due(), crank: fig.querySelector('[data-r="crank"]').textContent };
    }
    set(0);
  }
  const press = async () => {
    const before = btn.textContent;
    btn.click();
    out.during = fig.querySelector('[data-r="tooth"]').textContent.trim();
    for (let i = 0; i < 100 && btn.textContent === before; i++) await new Promise(r => setTimeout(r, 100));
  };
  run("right");
  // frames of the move in between, called at set times (the figure's own frames only draw these)
  out.frames = {};
  for (const t of [0, 0.1, 0.15, 0.3, 0.5, 0.7, 0.85, 0.95, 1]) {
    fig.toothPose(t, 1);
    out.frames[t] = { gears: gears(), strip: strip(), due: due() };
  }
  fig.toothPose(0, 1);
  out.afterFrames = { gears: gears(), strip: strip(), due: due() };
  set(1000 - 1000 % 15);
  await press();
  out.afterPressCrank = slider.value;
  run("off");
  await press();
  run("back");
  out.live = fig.querySelector('[data-r="tooth"]').getAttribute("aria-live");
  const pre = document.createElement("pre"); pre.id = "toothresult"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""


def home(x):
    d = x % 360
    return min(d, 360 - d) < 1e-6


def expected_marks(th, teeth):
    ang = {g: RATIO[g] * th + (CAM_TOOTH * teeth if g == "camGear" else 0) for g in TEETH}
    both = home(th) and home(th / 2)
    out = [both]
    for a, b in MESHES:
        out.append("lined up" if home(ang[a]) and home(ang[b]) else
                   "one tooth apart" if teeth and b == "camGear" and home(ang[a]) and home(RATIO[b] * th) else "not lined up")
    return out


def sx(d):
    return 10 + 700 * d / 720


def spans(a, b):
    a, b = a % 720, b % 720
    return [(a, b)] if a < b else [(a, 720), (0, b)]


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class OneToothOff(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t) if p.stem == "L01")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                                      "--virtual-time-budget=60000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=300, encoding="utf-8")
        found = re.search(r'<pre id="toothresult">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figure did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))
        cls.runs = cls.out["runs"]

    def test_no_errors_while_driving_the_figure(self):
        self.assertEqual(self.out["errors"], [])

    def test_the_button_says_what_it_will_do(self):
        self.assertEqual(self.runs["right"]["button"], "Put the camshaft gear in one tooth ahead")
        self.assertEqual(self.runs["off"]["button"], "Put the camshaft gear back on its mark")
        self.assertEqual(self.runs["back"]["button"], "Put the camshaft gear in one tooth ahead")
        self.assertEqual(self.out["live"], "polite")

    def test_the_change_is_made_where_the_marks_line_up(self):
        self.assertEqual(self.out["afterPressCrank"], "0")
        self.assertIn("one tooth", self.out["during"])          # read while the gear goes back onto its mark
        js = (COURSE / "visuals" / "engine-figures.js").read_text(encoding="utf-8")
        self.assertIn("turned one tooth ahead, the way it turns, and put back.", js)   # the words on the way out name the direction

    def test_the_shift_is_one_tooth_of_the_camshaft_gear_only(self):
        for th in STEPS:
            right, off = self.runs["right"]["steps"][str(th)]["gears"], self.runs["off"]["steps"][str(th)]["gears"]
            for g in TEETH:
                self.assertAlmostEqual(off[g][0], right[g][0], places=3)          # centres unchanged
                self.assertAlmostEqual(off[g][1], right[g][1], places=3)
                self.assertAlmostEqual(off[g][2] - right[g][2], CAM_TOOTH if g == "camGear" else 0, places=2, msg=(th, g))

    def test_the_gears_still_mesh_in_both_settings(self):
        """At each mesh the tooth phases of the two gears add up to half a pitch: a tooth of one sits in a gap of the other."""
        for name in ("right", "off", "back"):
            for th in STEPS:
                gs = self.runs[name]["steps"][str(th)]["gears"]
                for a, b in MESHES:
                    (xa, ya, ra), (xb, yb, rb) = gs[a], gs[b]
                    beta = math.degrees(math.atan2(yb - ya, xb - xa))
                    fa = ((beta - ra) / (360 / TEETH[a])) % 1
                    fb = ((beta + 180 - rb) / (360 / TEETH[b])) % 1
                    s = (fa + fb) % 1
                    self.assertAlmostEqual(min(abs(s - 0.5), 1 - abs(s - 0.5)), 0, places=3, msg=(name, th, a, b))

    def test_mark_readouts_in_both_settings(self):
        for name, teeth in (("right", 0), ("off", 1), ("back", 0)):
            for th in STEPS:
                marks = self.runs[name]["steps"][str(th)]["marks"]
                both, *pairs = expected_marks(th, teeth)
                self.assertEqual(marks[0][1].endswith("yes"), both, (name, th))
                self.assertEqual([m[1].split(": ")[1] for m in marks[1:4]], pairs, (name, th))
                self.assertEqual([m[0] == "on" for m in marks[1:4]], [p == "lined up" for p in pairs], (name, th))

    def test_only_the_camshaft_pair_is_out_at_every_return_of_the_marks(self):
        for th in STEPS:
            marks = [m[1] for m in self.runs["off"]["steps"][str(th)]["marks"]]
            self.assertNotIn("idler–camshaft marks: lined up", marks, th)
            if th % 3600 == 0:
                self.assertEqual(marks[1:4], ["crankshaft–idler marks: lined up", "idler–camshaft marks: one tooth apart", "idler–pump marks: lined up"])
            if th % 720 == 0 and th % 3600:
                self.assertIn("still one tooth ahead", marks[-1])   # the note at every other return of crankshaft and camshaft
            if th % 3600 == 0:
                self.assertEqual(len(marks), 4, th)             # no note that repeats the list
        self.assertEqual(sum(1 for th in STEPS if "one tooth apart" in " ".join(m[1] for m in self.runs["off"]["steps"][str(th)]["marks"])), 2)

    def test_the_correct_setting_reads_as_before(self):
        for th in (720, 1440, 2160, 2880):
            self.assertTrue(self.runs["right"]["steps"][str(th)]["marks"][-1][1].startswith("Still correctly timed"), th)
        for th in (0, 1800, 3600):
            self.assertNotEqual(self.runs["right"]["steps"][str(th)]["marks"][-1][0], "note", th)
        self.assertTrue(self.runs["right"]["steps"]["0"]["marks"][0][1].startswith("crankshaft and camshaft both back at the start"))

    def test_valve_events_move_15_crank_degrees_early_at_every_cycle(self):
        self.assertEqual(CRANK_TOOTH, 15)
        for name, shift in (("right", 0), ("off", -CRANK_TOOTH), ("back", 0)):
            for th in STEPS:
                st = self.runs[name]["steps"][str(th)]
                for due, sh in ((True, 0), (False, shift)):
                    got = sorted((r["c"], round(r["x"], 2), round(r["w"], 2)) for r in st["strip"] if r["due"] == due)
                    want = sorted((f"var(--{k})", round(sx(a), 2), round(sx(b) - sx(a), 2))
                                  for k, (o, c) in VALVES.items() for a, b in spans(o + sh, c + sh))
                    self.assertEqual(got, want, (name, th, due))
                self.assertAlmostEqual(st["cursor"], sx(th % 720), places=2)

    def test_the_words_give_the_direction_and_no_degrees(self):
        """Working out the degrees is the learner's (bank items Q04, Q19), so the words name the direction and nothing more."""
        self.assertEqual(self.runs["off"]["state"], "The camshaft gear went in one tooth ahead, the way it turns. Every valve event now comes "
                         "early, all by the same amount, however far you turn the crankshaft. The pistons still follow the crankshaft as before.")
        for name in ("right", "off", "back"):
            self.assertIsNone(re.search(r"\d|°", self.runs[name]["state"]), name)
        self.assertIsNone(re.search(r"\d|°", self.out["during"]))
        self.assertEqual(self.runs["right"]["state"], "The camshaft gear is on its mark: each bar fills its dashed outline.")
        self.assertEqual(self.runs["right"]["state"], self.runs["back"]["state"])

    def test_the_strip_label_says_in_words_what_the_bars_show(self):
        off, right = self.runs["off"]["label"], self.runs["right"]["label"]
        for label in (off, right):
            self.assertIsNone(re.search(r"\d|°", label))                  # no numbers to copy into Q04 or Q19
            self.assertIn("from TDC at the start of the intake stroke", label)
        for words in ("one tooth ahead of its mark", "starts and ends before its dashed outline",
                      "The intake valve opens and closes early, and so does the exhaust valve"):
            self.assertIn(words, off)
        self.assertIn("on its mark", right)
        self.assertIn("Each bar fills its dashed outline", right)
        self.assertNotIn("early", right)
        self.assertEqual(self.runs["back"]["label"], right)

    def test_the_bars_move_with_the_gear_while_it_turns(self):
        """In between, the camshaft gear is out of mesh and part-way round, and the bars are shifted by twice its turn."""
        base = self.runs["right"]["steps"]["0"]
        def turn(f):
            return f["gears"]["camGear"][2] - base["gears"]["camGear"][2]
        def bar_shift(f):
            # the intake's main bar starts at TDC (0) only in the correct setting; measure its end instead (closing)
            r = [r for r in f["strip"] if not r["due"] and r["c"] == "var(--intake)" and abs(r["x"] - 10) < 0.01]
            return (r[0]["x"] + r[0]["w"] - 10) * 720 / 700 - 235
        turns, shifts = [], []
        for t in ("0", "0.1", "0.15", "0.3", "0.5", "0.7", "0.85", "0.95", "1"):
            f = self.out["frames"][t]
            turns.append(turn(f)); shifts.append(bar_shift(f))
            self.assertAlmostEqual(shifts[-1], -turns[-1] * 2, places=1, msg=t)      # bars move with the gear: 2 crank deg per cam deg
        self.assertAlmostEqual(turns[0], 0, places=2)
        self.assertAlmostEqual(turns[-1], CAM_TOOTH, places=2)
        self.assertTrue(all(a <= b + 1e-9 for a, b in zip(turns, turns[1:])), turns)
        self.assertTrue(0.5 < turns[4] < CAM_TOOTH - 0.5, turns)                     # half-way: part-way round, not a jump
        mid = self.out["frames"]["0.5"]["gears"]["camGear"]
        self.assertGreater(math.hypot(mid[0] - base["gears"]["camGear"][0], mid[1] - base["gears"]["camGear"][1]), 8)   # out of mesh
        self.assertTrue(self.out["frames"]["0.5"]["due"])
        for g in ("crankGear", "idlerGear", "pumpGear"):
            self.assertEqual(self.out["frames"]["0.5"]["gears"][g], base["gears"][g])
        self.assertEqual(self.out["afterFrames"]["gears"], base["gears"])
        self.assertEqual(self.out["afterFrames"]["strip"], base["strip"])

    def test_the_mark_where_it_should_be_shows_only_when_off(self):
        for th in STEPS:
            self.assertFalse(self.runs["right"]["steps"][str(th)]["due"])
            self.assertTrue(self.runs["off"]["steps"][str(th)]["due"])
            self.assertFalse(self.runs["back"]["steps"][str(th)]["due"])

    def test_changing_back_restores_everything(self):
        self.assertEqual(self.runs["back"]["steps"], self.runs["right"]["steps"])


if __name__ == "__main__":
    unittest.main()
