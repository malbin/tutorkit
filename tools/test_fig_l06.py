"""The L06 figure set (FIG-L06): what it is meant to hold, that its claims are on file, that none of it gives away a bank
answer or describes a part by shade, and (with a browser on this machine) that the drawn figures show the numbers the lesson
works out.

The browser part builds the lesson page into a temporary folder, drives each drawn figure the way a learner would, and compares
every readout with arithmetic done here, independently of the figure code (the exact curve is checked against a numeric second
difference of the slider-crank piston position). Without Edge, Chrome or Chromium the browser tests are skipped."""
import html
import json
import math
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_site
import quality
import study
import test_practice

DOMAIN = "engine-mechanics"
COURSE = Path(study.__file__).resolve().parent.parent / "courses" / DOMAIN
IDS = ["arrows-and-waves", "round-and-up-down", "counterweights-tm", "two-waves", "adding-arrows", "crankshaft-twist",
       "damper-inside", "dampers-tm"]
STATUSES = {"verified", "reasoning", "defers-to-manual"}
JS = COURSE / "visuals" / "l06-figures.js"

# Never shown by any figure (the assessed questions Q31 to Q36 ask for these; see plans/L06-figures.md).
FORBIDDEN = [r"unmatched", r"weight-matched", r"\bkN\b", r"\brpm\b", r"in-line three", r"inline three", r"\bthree-cylinder",
             r"\bdamaged\b", r"\bcracked\b", r"\btorn\b", r"\bhardened\b", r"\bseized\b", r"\bseparated\b", r"slipping loose",
             r"harmonic balancer", r"balancer", r"inertia ring", r"shaking force", r"balance shaft", r"\bnodes?\b",
             r"resonance", r"natural frequency"]
# The drawings are inverted in the dark theme, so nothing may be described by a shade or a colour.
SHADES = r"\b(red|blue|green|gr[ae]y|black|white|dark|darker|shade|shaded|shading|colou?r|colou?red|orange|yellow|brown|pink)\b"


def load(name):
    return json.loads((COURSE / name).read_text(encoding="utf-8"))


def fig_set():
    return next(s for s in load("visuals/figures.json")["sets"] if s["id"] == "FIG-L06")


def plain(text):
    return re.sub(r"\s+", " ", text.replace("*", "").replace(" ", " ")).strip().lower()


class FigureSet(unittest.TestCase):
    def test_the_set_holds_the_planned_figures_in_order_of_the_lesson(self):
        s = fig_set()
        self.assertEqual(s["lesson"], "L06")
        self.assertEqual([f["id"] for f in s["figures"]], IDS)
        for f in s["files"]:
            self.assertTrue((COURSE / f).is_file(), f)

    def test_titles_and_anchors_are_in_the_lesson(self):
        lesson = plain((COURSE / "lessons" / "L06.md").read_text(encoding="utf-8"))
        for f in fig_set()["figures"]:
            self.assertIn(plain(f["title"]), lesson, f["id"])
            self.assertIn(plain(f["after_heading"]), lesson, f["id"])
            if f.get("after_text"):
                self.assertIn(plain(f["after_text"]), lesson, f["id"])

    def test_the_second_hand_length_is_called_illustrative(self):
        # the turning-hand panel draws the twice-as-fast hand half as long, while the lesson's rod ratio 4 gives a quarter:
        # the caption must say the drawn length is only for telling the two apart, and give the engine's rule
        f = next(f for f in fig_set()["figures"] if f["id"] == "arrows-and-waves")
        cap = plain(f["caption"])
        self.assertIn("half as long only so that the two are easy to tell apart", cap)
        self.assertIn("divided by the rod ratio", cap)
        self.assertIn("a quarter for a rod ratio of 4", cap)
        self.assertIn("RH / 2", JS.read_text(encoding="utf-8"))        # the drawing is still half length, as the caption says

    def test_figures_check_out_in_the_course_validator(self):
        sets = quality.validate_figures(COURSE, load("curriculum.json"))
        self.assertIn("FIG-L06", sets)

    def test_the_photo_figures_come_from_the_manual_only(self):
        photos = {f["id"]: f for f in fig_set()["figures"] if f.get("photo")}
        self.assertEqual(sorted(photos), ["counterweights-tm", "dampers-tm"])
        for f in photos.values():
            self.assertIn("tm-9-8000", f["photo"]["pdf"]["file"].lower().replace("_", "-").replace(" ", "-") or "tm-9-8000")
            self.assertTrue((COURSE / "visuals" / "photos" / f"fig-l06-{f['id']}.png").is_file(), f["id"])
            self.assertTrue(f["photo"].get("labels"), f["id"])

    def test_the_damper_drawing_is_cut_above_the_next_figure(self):
        f = next(f for f in fig_set()["figures"] if f["id"] == "dampers-tm")
        self.assertEqual(f["photo"]["crop"], [0, 0, 2112, 1700])

    def test_claims_are_on_file_with_a_status(self):
        claims = load("claims/FIG-L06.json")
        self.assertEqual(claims["artifact_id"], "FIG-L06")
        self.assertFalse(claims["reviewed"])
        ids = [c["id"] for c in claims["claims"]]
        self.assertEqual(ids, [f"FIG-L06-C{i:02d}" for i in range(1, len(ids) + 1)])
        for c in claims["claims"]:
            self.assertIn(c["status"], STATUSES, c["id"])
            self.assertTrue(c["citations"], c["id"])
            self.assertTrue(c["note"].strip(), c["id"])
        self.assertTrue(any(c["status"] == "defers-to-manual" for c in claims["claims"]))

    def test_forbidden_cases_are_not_in_the_figure_code_or_set(self):
        js = JS.read_text(encoding="utf-8")
        figs = json.dumps(fig_set()["figures"], ensure_ascii=False)
        for name, text in (("l06-figures.js", js), ("figures.json", figs)):
            for pattern in FORBIDDEN:
                self.assertIsNone(re.search(pattern, text, re.I if pattern != r"\bkN\b" else 0), (name, pattern))

    def test_no_shade_or_colour_words_in_the_figure_code_or_set(self):
        js = JS.read_text(encoding="utf-8")
        figs = json.dumps([{k: v for k, v in f.items() if k != "photo" or True} for f in fig_set()["figures"]], ensure_ascii=False)
        css = re.sub(r"/\*.*?\*/|//[^\n]*", "", js, flags=re.S)
        strings = re.findall(r'"([^"\n]{3,})"|`([^`]{3,})`', css)
        learner = [a or b for a, b in strings if re.search(r"[A-Za-z]{4,} [A-Za-z]{3,}", a or b) and "var(--" not in (a or b)]
        for text in learner + [figs]:
            self.assertIsNone(re.search(SHADES, text, re.I), text[:100])

    def test_no_numbers_for_a_single_cylinder_or_a_stated_speed(self):
        figs = json.dumps(fig_set()["figures"], ensure_ascii=False)
        js = JS.read_text(encoding="utf-8")
        for text in (figs, js):
            self.assertIsNone(re.search(r"\b\d[\d,.]*\s*(kN|N\b|newtons?|rpm|r/min)", text), text[:0])

    def test_no_lesson_id_in_what_a_learner_sees(self):
        js = JS.read_text(encoding="utf-8")
        self.assertFalse(re.findall(r"['\"`>][^'\"`<]*\bL0\d\b[^'\"`<]*['\"`<]", js))

    def test_the_figures_offer_no_free_entry_and_no_unmatched_mode(self):
        js = JS.read_text(encoding="utf-8")
        self.assertNotIn('type="number"', js)
        self.assertNotIn('type="text"', js)
        self.assertEqual(re.findall(r'data-e="(\w+)"', js)[:2], ["four", "six"])          # only the two engines the lesson names


# ---------------------------------------------------------------------------------------------- browser

COLLECT = r"""<script>
addEventListener("load", () => setTimeout(() => {
  const out = { errors: PRACTICE_ERRORS, f0: {}, f1: {}, f2: {}, f3: {}, f4: {}, f5: {}, texts: [] };
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const set = (input, v) => { input.value = v; input.dispatchEvent(new Event("input", { bubbles: true })); };
  const chk = (input, v) => { input.checked = v; input.dispatchEvent(new Event("change", { bubbles: true })); };
  const seen = new Set();
  const snap = root => {
    seen.add(root.textContent.replace(/\s+/g, " "));
    root.querySelectorAll("[aria-label],[title],[aria-valuetext]").forEach(e => { for (const a of ["aria-label", "title", "aria-valuetext"]) if (e.getAttribute(a)) seen.add(e.getAttribute(a)); });
  };
  const txt = (root, sel) => root.querySelector(sel).textContent.trim();

  // ---- F0
  { const f = fig("arrows-and-waves"), A = f.querySelectorAll(".l6-sec")[0], B = f.querySelectorAll(".l6-sec")[1];
    out.f0.preset = [];
    A.querySelectorAll("[data-p]").forEach((b, i) => {
      b.click();
      for (const want of [false, true]) {
        const tt = A.querySelector('[data-a="tt"]');
        if (tt.getAttribute("aria-pressed") !== String(want)) tt.click();
        out.f0.preset.push({ i, tt: want, cap: txt(A, '[data-r="capA"]'), svg: A.querySelector("svg").textContent.replace(/\s+/g, " ") });
        snap(f);
      }
    });
    const sl = B.querySelector('[data-a="turn"]'), two = B.querySelector('[data-a="two"]');
    out.f0.wave = [];
    for (const second of [false, true]) {
      chk(two, second);
      for (let a = 0; a <= 360; a += 15) {
        set(sl, a);
        out.f0.wave.push({ a, second, ang: txt(B, '[data-r="ang"]'), h1: txt(B, '[data-r="h1"]'), h2: txt(B, '[data-r="h2"]'), box: !B.querySelector('[data-r="h2box"]').hidden });
      }
      snap(f);
    }
  }
  // ---- F1
  { const f = fig("round-and-up-down"), sl = f.querySelector('[data-a="turn"]'), P = f.querySelector('[data-a="pulls"]'), H = f.querySelector('[data-a="heavy"]');
    chk(P, false); chk(H, false);
    out.f1.heavyDisabledWithoutPulls = H.disabled; out.f1.splitHiddenWithoutPulls = f.querySelector('[data-r="split"]').hidden;
    chk(P, true); out.f1.heavyEnabledWithPulls = !H.disabled; snap(f);
    chk(H, true); out.f1.splitShown = !f.querySelector('[data-r="split"]').hidden; snap(f);
    out.f1.rows = [];
    for (let a = 0; a <= 360; a += 10) { set(sl, a); out.f1.rows.push({ a, lo: txt(f, '[data-r="lo"]'), ud: txt(f, '[data-r="ud"]'), sw: txt(f, '[data-r="sw"]') }); }
    chk(P, false); out.f1.heavyOffAgain = !H.checked && f.querySelector('[data-r="split"]').hidden;
  }
  // ---- F2
  { const f = fig("two-waves"), sl = f.querySelector('[data-a="R"]');
    out.f2.rows = [];
    for (let R = 3; R <= 6; R += 0.5) { set(sl, R); out.f2.rows.push({ R, eq: f.querySelector('[data-r="eq"]').innerHTML }); snap(f); }
  }
  // ---- F3
  { const f = fig("adding-arrows"), sl = f.querySelector('[data-a="turn"]'), show = f.querySelector('[data-a="show"]');
    out.f3.rows = [];
    for (const eng of ["four", "six"]) {
      f.querySelector(`[data-e="${eng}"]`).click();
      const covered = { eng, tot: txt(f, '[data-r="tot"]'), btn: show.textContent.trim(), cols: [...f.querySelectorAll('[data-r="c0"],[data-r="c1"]')].map(c => c.textContent.replace(/\s+/g, " ")).join(" | ") };
      out.f3[eng + "Covered"] = covered; snap(f);
      for (const s of [0, 1]) {
        f.querySelector(`[data-s="${s}"]`).click();
        if (!show.textContent.includes("Cover")) show.click();
        for (let a = 0; a <= 360; a += 5) {
          set(sl, a);
          out.f3.rows.push({ eng, s, a, ang: txt(f, '[data-r="ang"]'), tot: txt(f, '[data-r="tot"]'), strip: [...f.querySelectorAll('[data-r="strip"] text')].map(t => t.textContent.trim()) });
          if (a % 90 === 0) snap(f);
        }
      }
      show.click();                                          // cover again
      out.f3[eng + "Recovered"] = txt(f, '[data-r="tot"]');
      if (!show.textContent.includes("Show")) out.f3[eng + "BtnAfterCover"] = show.textContent.trim();
      show.click();                                          // shown, then switching the engine must cover
      const other = eng === "four" ? "six" : "four";
      f.querySelector(`[data-e="${other}"]`).click();
      out.f3[eng + "SwitchTot"] = txt(f, '[data-r="tot"]'); out.f3[eng + "SwitchBtn"] = show.textContent.trim();
      f.querySelector(`[data-e="${eng}"]`).click();
    }
  }
  // ---- F4
  { const f = fig("crankshaft-twist"), sl = f.querySelector('[data-a="t"]');
    out.f4.rows = [];
    for (const k of [0, 5]) {
      f.querySelector(`[data-k="${k}"]`).click();
      for (let t = 0; t <= 3.0001; t += 0.25) {
        set(sl, t.toFixed(2));
        out.f4.rows.push({ k, t: +t.toFixed(2), front: +f.querySelector('[data-dial="front"]').getAttribute("data-angle"), rear: +f.querySelector('[data-dial="rear"]').getAttribute("data-angle"), f: txt(f, '[data-r="f"]'), r: txt(f, '[data-r="r"]') });
        if (t % 1 === 0) snap(f);
      }
    }
  }
  // ---- F5: every slider step of the whole run, both types
  { const f = fig("damper-inside"), sl = f.querySelector('[data-a="t"]');
    out.f5.rows = []; out.f5.max = {}; out.f5.keys = [];
    const keyNow = kind => ({ kind, lists: f.querySelectorAll(".fig-key").length, key: [...f.querySelectorAll(".fig-key button")].map(b => b.textContent.trim()),
      drawn: [...new Set([...f.querySelectorAll("svg [data-part]")].map(n => n.getAttribute("aria-label")))] });
    for (const kind of ["rubber", "friction"]) {
      f.querySelector(`[data-k="${kind}"]`).click();
      out.f5.keys.push(keyNow(kind));
      out.f5.max[kind] = { max: +sl.max, label: sl.getAttribute("aria-label") };
      for (let i = 0; i <= Math.round(+sl.max / 0.05); i++) {
        const t = +(i * 0.05).toFixed(2);
        set(sl, t.toFixed(2));
        const say = f.querySelector("[data-say]");
        out.f5.rows.push({ kind, t, hub: +f.querySelector('[data-mark="hub"]').getAttribute("data-angle"), outer: +f.querySelector('[data-mark="outer"]').getAttribute("data-angle"),
          speed: +f.querySelector('[data-mark="outer"]').getAttribute("data-speed"), key: say.getAttribute("data-say"), say: [...say.querySelectorAll("text")].map(e => e.textContent.trim()).join(" "),
          cap: txt(f, '[data-r="cap"]'), hubr: txt(f, '[data-r="hub"]'), outr: txt(f, '[data-r="out"]') });
        if (i % 20 === 0) snap(f);
      }
    }
    f.querySelector('[data-k="rubber"]').click();
    out.f5.keys.push(keyNow("rubber"));
  }
  out.texts = [...seen];
  const pre = document.createElement("pre"); pre.id = "l6result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""

MINUS = "−"


def num(s):
    return float(s.replace(MINUS, "-").replace("+", ""))


def fmt2(v):
    s = f"{v:.2f}"
    return s[1:] if re.fullmatch(r"-0(\.0+)?", s) else s


def mn(s):
    return s.replace("-", MINUS)


def cosd(a):
    return math.cos(math.radians(a))


def sind(a):
    return math.sin(math.radians(a))


def piston_force(a_deg, R, h=1e-3):
    """Force of the reciprocating parts on the engine, in units of m r w^2, positive away from the crankshaft: minus the
    piston's acceleration, from a numeric second difference of its distance from the crank center."""
    def x(t):
        return math.cos(t) + math.sqrt(R * R - math.sin(t) ** 2)
    t = math.radians(a_deg)
    return -(x(t + h) - 2 * x(t) + x(t - h)) / (h * h)


def two_wave(a_deg, R):
    return cosd(a_deg) + cosd(2 * a_deg) / R


def max_gap(R):
    return max(abs(piston_force(a, R) - two_wave(a, R)) for a in range(0, 361)) * 100


# L06's two engines: throw angles of cylinders 1..n (the same pairs as the L05 crankshafts)
BASE = {"four": [0, 180, 180, 0], "six": [0, 240, 120, 120, 240, 0]}
ROD = 4

# twist model of the crankshaft figure
TW = dict(P=1.4, G=1.0, AMP=50, FLY=0.05, U_FLY=460, U0=90, PITCH=62)


def twist(u, push, t):
    w = 2 * math.pi / TW["P"]
    tstar = math.atan(w / TW["G"]) / w
    K = 1 / (math.exp(-TW["G"] * tstar) * math.sin(w * tstar))
    f = K * math.exp(-TW["G"] * t) * math.sin(w * t)
    up = TW["U0"] + TW["PITCH"] * push
    length = (TW["U_FLY"] - up) / (TW["U_FLY"] - TW["U0"])
    return TW["AMP"] * length * f * (TW["FLY"] + (1 - TW["FLY"]) * min(1, (TW["U_FLY"] - u) / (TW["U_FLY"] - up)))


def word(a):
    return "level with steady turning" if abs(a) < 1 else ("ahead of steady turning" if a > 0 else "behind steady turning")


# damper model (the same arithmetic as damperAt in l06-figures.js, written again here)
DM = dict(D=28, T1=1.0, T2=2.2, TEND=dict(rubber=4.0, friction=2.5), TAU=0.35, A=80, DT=0.005, MOVE=2, LINE=0.05)


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def hub_at(t):
    if t < DM["T1"]:
        return DM["D"] * smooth(t / DM["T1"])
    if t < DM["T2"]:
        return DM["D"] * (1 - smooth((t - DM["T1"]) / (DM["T2"] - DM["T1"])))
    return 0.0


def hub_v(t):
    if t < DM["T1"]:
        x = t / DM["T1"]
        return DM["D"] / DM["T1"] * 6 * x * (1 - x)
    if t < DM["T2"]:
        L = DM["T2"] - DM["T1"]
        y = (t - DM["T1"]) / L
        return -DM["D"] / L * 6 * y * (1 - y)
    return 0.0


def hub_a(t):
    if t < DM["T1"]:
        x = t / DM["T1"]
        return DM["D"] / DM["T1"] / DM["T1"] * 6 * (1 - 2 * x)
    if t < DM["T2"]:
        L = DM["T2"] - DM["T1"]
        y = (t - DM["T1"]) / L
        return -DM["D"] / L / L * 6 * (1 - 2 * y)
    return 0.0


def damper_run(kind, t, trace=None):
    """State after t: hub angle, ring angle, hub speed, ring speed, locked. trace, if a list, gets the ring speed of every step."""
    n = round(t / DM["DT"])
    o, w, locked, off = 0.0, 0.0, True, 0.0
    A, DT = DM["A"], DM["DT"]
    for k in range(n):
        tk = k * DT
        if kind == "rubber":
            w = (hub_at(tk) - o) / DM["TAU"]
            o += DT * w
        else:
            hv, ha = hub_v(tk), hub_a(tk)
            if locked and abs(ha) > A:
                locked = False
            if locked:
                w = hv
            else:
                dv = hv - w
                if abs(dv) <= A * DT:
                    w = hv
                    if abs(ha) <= A:
                        locked, off = True, hub_at(tk) - o
                else:
                    w += A * DT * (1 if dv > 0 else -1)
            o = hub_at((k + 1) * DT) - off if locked else o + w * DT
        if trace is not None:
            trace.append(w)
    tn = n * DT
    if kind == "rubber":
        w = (hub_at(tn) - o) / DM["TAU"]
    return dict(hub=hub_at(tn), outer=o, hub_speed=hub_v(tn), ring_speed=w, locked=kind == "friction" and locked)


def damper_key(kind, t, st):
    """Which state the drawing must name, worked from the model state (not copied from the figure's wording)."""
    gap, small = st["hub"] - st["outer"], 0.02 * DM["D"]
    still = abs(st["hub_speed"]) < DM["MOVE"] and abs(st["ring_speed"]) < DM["MOVE"]
    if t == 0:
        return "rest"
    if kind == "friction":
        if not st["locked"]:
            return "slip"
        if not still:
            return "hold"
        return "rest" if abs(gap) <= small else "offset"
    if t > DM["T1"] and still and abs(st["hub"]) < DM["LINE"] and abs(st["outer"]) < DM["LINE"]:
        return "back"
    if abs(gap) <= small:
        if st["hub_speed"] > 0:
            return "squeeze"
        return "cross" if abs(st["hub_speed"]) >= DM["MOVE"] else "settle"     # passing only while the hub moves
    if gap * (st["hub_speed"] - st["ring_speed"]) <= 0:
        return "release"
    return "squeeze" if gap > 0 else "squeeze-back"


# the words each state must and must not use
STATE_WORDS = {"rest": ("at rest", "lined up"), "back": ("back at rest", "lined up again"), "slip": ("slips", None),
               "hold": ("holds", "turns with the hub"), "offset": ("holds", "offset"), "squeeze": ("squeezed", "stored"),
               "squeeze-back": ("squeezed the other way", "stored"), "release": ("springs back", "given back"),
               "cross": ("line up for a moment", "not squeezed"), "settle": ("nearly back at rest", "easing back into line")}


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class DrawnFigures(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L06") if p.stem == "L06")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                                      "--virtual-time-budget=30000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=240, encoding="utf-8")
        found = re.search(r'<pre id="l6result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))

    def test_no_errors_while_driving_the_figures(self):
        self.assertEqual(self.out["errors"], [])

    # ---- F0
    def test_arrows_that_close_a_loop_say_total_zero_only_when_put_tip_to_tail(self):
        rows = self.out["f0"]["preset"]
        self.assertEqual(len(rows), 6)
        for r in rows:
            zero = r["i"] in (0, 2) and r["tt"]
            self.assertEqual("total: zero" in r["svg"], zero, r)
            self.assertEqual("total: zero" in r["cap"], zero, r)
        # two pulls the same way: no zero, whatever the view
        for r in rows:
            if r["i"] == 1:
                self.assertNotIn("zero", r["cap"].replace("total:", ""), r)

    def test_the_turning_hand_reads_cos_and_half_cos_of_twice_the_angle(self):
        rows = self.out["f0"]["wave"]
        self.assertEqual(len(rows), 50)
        for r in rows:
            self.assertEqual(r["ang"], f"{r['a']}°")
            self.assertEqual(r["h1"], mn(fmt2(cosd(r["a"]))), r)
            self.assertEqual(r["box"], r["second"])
            if r["second"]:
                self.assertEqual(r["h2"], mn(fmt2(0.5 * cosd(2 * r["a"]))), r)

    # ---- F1
    def test_the_heavier_counterweight_needs_the_pulls_and_leaves_half_the_throws_pull(self):
        f1 = self.out["f1"]
        self.assertTrue(f1["heavyDisabledWithoutPulls"])
        self.assertTrue(f1["splitHiddenWithoutPulls"])
        self.assertTrue(f1["heavyEnabledWithPulls"])
        self.assertTrue(f1["splitShown"])
        self.assertTrue(f1["heavyOffAgain"])
        self.assertEqual(len(f1["rows"]), 37)
        for r in f1["rows"]:
            self.assertEqual(r["lo"], "0.50", r)
            self.assertEqual(r["ud"], fmt2(abs(0.5 * cosd(r["a"]))), r)
            self.assertEqual(r["sw"], fmt2(abs(0.5 * sind(r["a"]))), r)

    # ---- F2
    def test_two_waves_readouts_follow_the_rod_ratio(self):
        rows = self.out["f2"]["rows"]
        self.assertEqual([r["R"] for r in rows], [3, 3.5, 4, 4.5, 5, 5.5, 6])
        for r in rows:
            R = r["R"]
            eq = r["eq"]
            Rs = f"{R:g}"
            self.assertIn(f"1 + 1 ÷ {Rs} = {fmt2(1 + 1 / R)}", eq)
            self.assertIn(f"1 {MINUS} 1 ÷ {Rs} = {fmt2(1 - 1 / R)} (toward the crankshaft)", eq)
            self.assertIn(f"1 ÷ {Rs} = {fmt2(1 / R)}", eq)
            gap = float(re.search(r"([\d.]+)% of", eq).group(1))
            self.assertAlmostEqual(gap, max_gap(R), delta=0.006, msg=R)

    def test_the_exact_curve_is_the_slider_crank_acceleration(self):
        """The closed form the figure draws (Heywood eq. 13.17) against a numeric second difference of the piston's position."""
        for R in (3, 4, 5, 6):
            for a in range(0, 361, 7):
                s = sind(a)
                closed = cosd(a) + (R * R * cosd(2 * a) + s ** 4) / (R * R - s * s) ** 1.5
                self.assertAlmostEqual(closed, piston_force(a, R), delta=2e-5, msg=(R, a))

    def test_the_numbers_quoted_for_the_gap_are_right(self):
        self.assertAlmostEqual(max_gap(4), 0.82, delta=0.006)
        self.assertAlmostEqual(max_gap(3), 2.02, delta=0.006)
        claims = json.dumps(load("claims/FIG-L06.json"))
        self.assertIn("0.82 percent", claims)
        self.assertIn("2.02 percent", claims)
        caps = json.dumps(fig_set()["figures"], ensure_ascii=False).replace("\u00a0", " ")
        self.assertIn("less than 1%", caps)

    # ---- F3
    def test_the_sums_start_covered_and_are_covered_again_on_changing_engine(self):
        f3 = self.out["f3"]
        for eng in ("four", "six"):
            c = f3[eng + "Covered"]
            self.assertEqual(c["tot"], "covered", eng)
            self.assertEqual(c["btn"], "Show the sums", eng)
            self.assertNotIn("total", c["cols"].replace("Tip to tail", ""), eng)
            self.assertEqual(f3[eng + "Recovered"], "covered", eng)
            self.assertEqual(f3[eng + "SwitchTot"], "covered", eng)
            self.assertEqual(f3[eng + "SwitchBtn"], "Show the sums", eng)

    def test_the_totals_of_the_four_and_the_six(self):
        rows = self.out["f3"]["rows"]
        self.assertEqual(len(rows), 2 * 2 * 73)
        for r in rows:
            base = BASE[r["eng"]]
            once = sum(cosd(r["a"] + b) for b in base)
            twice = sum(cosd(2 * (r["a"] + b)) / ROD for b in base)
            self.assertEqual(r["ang"], f"{r['a']}°")
            sg = lambda v: ("+" if v > 1e-7 else "") + fmt2(v)
            self.assertEqual(r["tot"], f"once per turn {mn(sg(once))}; twice per turn {mn(sg(twice))} (units of m·r·ω²)", r)
            if r["eng"] == "four":
                self.assertAlmostEqual(once, 0, places=9)
                self.assertAlmostEqual(twice, cosd(2 * r["a"]), places=9)      # 4 x 1/4 x cos 2a
            else:
                self.assertAlmostEqual(once, 0, places=9)
                self.assertAlmostEqual(twice, 0, places=9)

    def test_the_side_strip_shows_each_cylinders_height(self):
        for r in self.out["f3"]["rows"]:
            base = BASE[r["eng"]]
            if r["s"] == 0:
                want = [cosd(r["a"] + b) for b in base]
            else:
                want = [cosd(2 * (r["a"] + b)) / ROD for b in base]
            got = [num(t) for t in r["strip"] if re.fullmatch(rf"[+{MINUS}]?\d\.\d\d", t)]
            self.assertEqual(len(got), len(base), r)
            for g, w in zip(sorted(got), sorted(want)):                      # shown to 2 places: half a unit in the last place
                self.assertLessEqual(abs(g - w), 0.0051, r)
            self.assertIn("rocking: none", r["strip"], r)

    # ---- F4
    def test_the_twist_dials_follow_the_model(self):
        rows = self.out["f4"]["rows"]
        self.assertEqual(len(rows), 2 * 13)
        for r in rows:
            front = twist(0, r["k"], r["t"])
            rear = twist(TW["U_FLY"], r["k"], r["t"])
            self.assertAlmostEqual(r["front"], front, delta=0.006, msg=r)
            self.assertAlmostEqual(r["rear"], rear, delta=0.006, msg=r)
            self.assertEqual(r["f"], word(round(front, 2)), r)
            self.assertEqual(r["r"], word(round(rear, 2)), r)

    def test_the_front_end_swings_more_than_the_flywheel_end_and_a_far_push_twists_more(self):
        rows = {(r["k"], r["t"]): r for r in self.out["f4"]["rows"]}
        peak = lambda k, key: max(abs(r[key]) for r in self.out["f4"]["rows"] if r["k"] == k)
        for k in (0, 5):
            self.assertGreater(peak(k, "front"), 5 * peak(k, "rear"))
        self.assertGreater(peak(0, "front"), peak(5, "front"))
        self.assertAlmostEqual(rows[(0, 0.0)]["front"], 0, places=6)

    # ---- F5
    def test_the_damper_run_is_stepped_through_whole_in_both_types(self):
        rows = self.out["f5"]["rows"]
        n = {}
        for kind in ("rubber", "friction"):
            got = self.out["f5"]["max"][kind]
            self.assertEqual(got["max"], DM["TEND"][kind], kind)                  # each type has its own run length
            self.assertTrue(got["label"].endswith(f"from 0 to {DM['TEND'][kind]:g}"), got)
            n[kind] = round(DM["TEND"][kind] / 0.05) + 1
        self.assertEqual([r["kind"] for r in rows], ["rubber"] * n["rubber"] + ["friction"] * n["friction"])

    def test_the_friction_run_ends_shortly_after_it_locks_at_rest(self):
        rows = [r for r in self.out["f5"]["rows"] if r["kind"] == "friction"]
        first_offset = next(i for i, r in enumerate(rows) if r["key"] == "offset")
        self.assertLessEqual(len(rows) - first_offset, 6, rows[first_offset])     # Play does not sit on an unchanging drawing

    def test_the_damper_marks_and_words_follow_the_model(self):
        def ah(a):
            return "0° (lined up)" if abs(a) < DM["LINE"] else f"{abs(a):.1f}° {'behind' if a < 0 else 'ahead'}"
        for r in self.out["f5"]["rows"]:
            st = damper_run(r["kind"], r["t"])
            self.assertAlmostEqual(r["hub"], st["hub"], delta=0.006, msg=r)
            self.assertAlmostEqual(r["outer"], st["outer"], delta=0.006, msg=r)
            self.assertAlmostEqual(r["speed"], st["ring_speed"], delta=0.0006, msg=r)
            self.assertEqual(r["hubr"], ah(st["hub"]), r)
            self.assertEqual(r["outr"], ah(st["outer"]), r)
            key = damper_key(r["kind"], r["t"], st)
            self.assertEqual(r["key"], key, r)
            must, also = STATE_WORDS[key]
            said = r["say"].lower()
            self.assertIn(must, said, r)
            if also:
                self.assertIn(also, said, r)
            # 'slips' only while the speeds differ, 'at rest' only when nothing moves, 'lined up' only when the marks are
            self.assertEqual("slips" in said, r["kind"] == "friction" and not st["locked"], r)
            if "at rest" in said:
                self.assertLess(abs(st["hub_speed"]), DM["MOVE"], r)
                self.assertLess(abs(st["ring_speed"]), DM["MOVE"], r)
            if "lined up" in said and "moment" not in said:
                self.assertLessEqual(abs(st["hub"] - st["outer"]), 0.02 * DM["D"], r)
            self.assertIn(r["say"].split(":")[0], r["cap"], r)                     # the live caption names the same state

    def test_the_friction_rings_speed_changes_no_faster_than_the_clutch_allows(self):
        for kind in ("friction",):
            trace = []
            damper_run(kind, DM["TEND"][kind], trace)
            steps = [abs(b - a) for a, b in zip([0.0] + trace, trace)]
            self.assertLessEqual(max(steps), DM["A"] * DM["DT"] * (1 + 1e-9) + 1e-12)
        # and on the page, between slider steps 0.05 apart, by no more than the rate allows over that time
        rows = [r for r in self.out["f5"]["rows"] if r["kind"] == "friction"]
        for a, b in zip(rows, rows[1:]):
            self.assertLessEqual(abs(b["speed"] - a["speed"]), DM["A"] * 0.05 + 0.002, (a, b))

    def test_the_friction_run_slips_holds_and_ends_locked_with_the_marks_offset(self):
        rows = [r for r in self.out["f5"]["rows"] if r["kind"] == "friction"]
        keys = [r["key"] for r in rows]
        self.assertIn("slip", keys)
        self.assertIn("hold", keys)                                              # it locks while still moving, too
        end = damper_run("friction", DM["TEND"]["friction"])
        self.assertTrue(end["locked"])
        self.assertEqual(end["hub"], 0.0)
        self.assertEqual(end["ring_speed"], 0.0)
        self.assertGreater(abs(end["hub"] - end["outer"]), 1.0)                  # the marks end offset, not pulled back into line
        self.assertEqual(keys[-1], "offset")
        self.assertIn("offset", rows[-1]["say"])
        # once locked at rest it stays: no slipping after the hub has stopped and the ring has caught it
        last_slip = max(i for i, k in enumerate(keys) if k == "slip")
        self.assertTrue(all(k == "offset" for k in keys[last_slip + 1:]))

    def test_the_rubber_run_ends_back_at_rest(self):
        rows = [r for r in self.out["f5"]["rows"] if r["kind"] == "rubber"]
        self.assertEqual(rows[-1]["key"], "back")
        backs = [r["t"] for r in rows if r["key"] == "back"]
        self.assertGreater(min(backs), DM["T2"])                                  # never 'back at rest' while still moving

    def test_the_marks_line_up_for_a_moment_only_while_the_hub_moves(self):
        rows = [r for r in self.out["f5"]["rows"] if r["kind"] == "rubber"]
        run = 0
        for r in rows:
            st = damper_run("rubber", r["t"])
            if "for a moment" in r["say"].lower():
                self.assertGreaterEqual(abs(st["hub_speed"]), DM["MOVE"], r)      # never while the hub is at rest
                self.assertNotEqual(st["hub"], 0.0, r)
                run += 1
                self.assertLessEqual(run, 2, r)                                   # a moment: at most two slider steps in a row
            else:
                run = 0
        # after the hub has stopped, the ring settles: 'nearly back at rest' with the ring still off the line, then 'back at rest'
        settle = [r for r in rows if r["key"] == "settle"]
        self.assertTrue(settle)
        for r in settle:
            st = damper_run("rubber", r["t"])
            self.assertEqual(st["hub_speed"], 0.0, r)
            self.assertGreaterEqual(abs(st["outer"]), DM["LINE"], r)              # not yet lined up, as its readout shows
            self.assertNotEqual(r["outr"], "0° (lined up)", r)
            self.assertLess(abs(st["ring_speed"]), DM["MOVE"], r)                 # 'nearly at rest': the ring barely moves
        keys = [r["key"] for r in rows]
        self.assertEqual(keys[keys.index("settle"):], ["settle"] * keys.count("settle") + ["back"] * keys.count("back"))

    def test_the_rubber_runs_words_and_readout_agree_at_the_end(self):
        rows = [r for r in self.out["f5"]["rows"] if r["kind"] == "rubber"]
        end = rows[-1]
        self.assertIn("Back at rest", end["cap"])
        self.assertEqual((end["hubr"], end["outr"]), ("0° (lined up)", "0° (lined up)"), end)
        # anywhere in either run: words that say the marks are lined up (not 'line up for a moment') come with readouts
        # that say so too, and 'back at rest' never shows while a readout gives an offset
        for r in self.out["f5"]["rows"]:
            if "lined up" in r["say"].lower() or r["key"] == "back":
                self.assertEqual((r["hubr"], r["outr"]), ("0° (lined up)", "0° (lined up)"), r)

    def test_the_damper_parts_list_names_only_the_parts_of_the_type_shown(self):
        want = {"rubber": ["Hub", "Rubber isolator", "Outer ring", "Crankshaft (front end)", "The two marks"],
                "friction": ["Hub", "Outer ring", "Friction clutch", "Adjusting screw", "Crankshaft (front end)", "The two marks"]}
        keys = self.out["f5"]["keys"]
        self.assertEqual([k["kind"] for k in keys], ["rubber", "friction", "rubber"])
        for k in keys:
            self.assertEqual(k["lists"], 1, k)                                    # rebuilt, not added to
            self.assertEqual(k["key"], want[k["kind"]], k)
            self.assertEqual(sorted(k["key"]), sorted(k["drawn"]), k)             # the same parts as the drawing

    # ---- what the learner reads
    def test_forbidden_cases_and_shades_do_not_appear_in_what_is_rendered(self):
        texts = self.out["texts"]
        self.assertGreater(len(texts), 50)
        for text in texts:
            for pattern in FORBIDDEN:
                self.assertIsNone(re.search(pattern, text, re.I if pattern != r"\bkN\b" else 0), (pattern, text[:120]))
            self.assertIsNone(re.search(SHADES, text, re.I), text[:120])
            self.assertIsNone(re.search(r"\bL0\d\b", text), text[:120])


if __name__ == "__main__":
    unittest.main()
