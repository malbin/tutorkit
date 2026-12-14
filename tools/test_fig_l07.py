"""The L07 figure set (FIG-L07): what it is meant to hold, that its claims are on file, that none of it gives away a bank
answer, a names-practice answer before the attempt or a part by shade, and (with a browser on this machine) that the drawn
figures say and show what the rules in this file say, across the whole range of each control.

The browser part builds the lesson page into a temporary folder, drives each drawn figure the way a learner would, and compares
the words, readouts and positions with arithmetic done here, independently of the figure code (the camshaft drive is rebuilt
here from the tooth counts: chain pitch, loop length, center distance by bisection, link positions along the loop). Without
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
import quality
import study
import test_practice

DOMAIN = "engine-mechanics"
COURSE = Path(study.__file__).resolve().parent.parent / "courses" / DOMAIN
IDS = ["valve-parts", "valve-assembly-tm", "lifter-types", "lifters-tm", "three-spaces", "exhaust-heat", "exhaust-valves-tm",
       "valvetrain-layouts", "valvetrains-tm", "valve-gear-old-diesel", "valve-gear-truck-diesel", "camshaft-drives",
       "camshaft-drives-tm", "timing-gears-photo-l07", "end-pivot-ohc"]
TM_PHOTOS = {"valve-assembly-tm": 104, "lifters-tm": 107, "exhaust-valves-tm": 103, "valvetrains-tm": 56, "camshaft-drives-tm": 106}
STATUSES = {"verified", "reasoning", "defers-to-manual"}
JS = COURSE / "visuals" / "l07-figures.js"

# Never written on a figure (see plans/L07-figures.md) and never shown by one (the assessed questions Q37 to Q42). The words
# 'vacuum' and 'lash adjuster' may be printed inside a manual drawing, but no figure of ours uses either.
FORBIDDEN = [r"valve bridge", r"crosshead", r"\bbucket", r"\bcollets?\b", r"\bcotters?\b", r"valve float", r"rocker ratio",
             r"\bboost", r"harmonic balancer", r"base circle", r"\bsmoke\b", r"turbo", r"fill level", r"wear track", r"skid",
             r"\bgapped\b", r"\bcracked\b", r"\bloose seat", r"\brecut\b", r"\bground face", r"removed or missing",
             r"\bvacuum\b", r"lash adjuster"]
# The drawings are inverted in the dark theme, so nothing drawn may be described by a shade or a colour.
SHADES = r"\b(red|blue|green|gr[ae]y|black|white|dark|darker|shade|shaded|shading|colou?r|colou?red|orange|yellow|brown|pink|silver)\b"


def load(name):
    return json.loads((COURSE / name).read_text(encoding="utf-8"))


def fig_set():
    return next(s for s in load("visuals/figures.json")["sets"] if s["id"] == "FIG-L07")


def plain(text):
    return re.sub(r"\s+", " ", text.replace("*", "").replace(" ", " ")).strip().lower()


def drawn_strings(js):
    css = re.sub(r"/\*.*?\*/|//[^\n]*", "", js, flags=re.S)
    strings = re.findall(r'"([^"\n]{3,})"|`([^`]{3,})`', css)
    return [a or b for a, b in strings if re.search(r"[A-Za-z]{4,} [A-Za-z]{3,}", a or b) and "var(--" not in (a or b)]


class FigureSet(unittest.TestCase):
    def test_the_set_holds_the_planned_figures_in_order_of_the_lesson(self):
        s = fig_set()
        self.assertEqual(s["lesson"], "L07")
        self.assertEqual([f["id"] for f in s["figures"]], IDS)
        for f in s["files"]:
            self.assertTrue((COURSE / f).is_file(), f)

    def test_titles_and_anchors_are_in_the_lesson(self):
        lesson = plain((COURSE / "lessons" / "L07.md").read_text(encoding="utf-8"))
        for f in fig_set()["figures"]:
            self.assertIn(plain(f["after_heading"]), lesson, f["id"])
            if f.get("after_text"):
                self.assertIn(plain(f["after_text"]), lesson, f["id"])
            if not f.get("fold"):                                   # the folded extras are not named in the lesson's text
                self.assertIn(plain(f["title"]), lesson, f["id"])

    def test_figures_check_out_in_the_course_validator(self):
        sets = quality.validate_figures(COURSE, load("curriculum.json"))
        self.assertIn("FIG-L07", sets)

    def test_the_manual_drawings_come_from_the_manual_pages_the_plan_names(self):
        by = {f["id"]: f for f in fig_set()["figures"]}
        for fid, page in TM_PHOTOS.items():
            p = by[fid]["photo"]
            self.assertIn("tm-9-8000", p["pdf"]["file"].lower().replace("_", "-"), fid)
            self.assertEqual(p["pdf"]["page"], page, fid)
            self.assertTrue((COURSE / "visuals" / "photos" / f"fig-l07-{fid}.png").is_file(), fid)
            self.assertTrue(p.get("labels"), fid)
            self.assertIn("Public domain", p["credit"]["license"], fid)

    def test_the_photographs_are_the_ones_the_plan_names_with_their_licenses(self):
        by = {f["id"]: f for f in fig_set()["figures"]}
        want = {"valve-gear-old-diesel": ("Uberprutser", "CC BY-SA 3.0"), "valve-gear-truck-diesel": ("Panoha", "CC BY-SA 3.0"),
                "timing-gears-photo-l07": ("Ks1030", "CC BY-SA 3.0")}
        for fid, (author, lic) in want.items():
            c = by[fid]["photo"]["credit"]
            self.assertIn(author, c["author"], fid)
            self.assertEqual(c["license"], lic, fid)
            self.assertTrue(c["share_alike"], fid)
            self.assertEqual(len(by[fid]["photo"]["sha256"]), 64, fid)
            self.assertTrue(list((COURSE / "visuals" / "photos").glob(f"fig-l07-{fid}.*")), fid)
        # the Valmet photo is the one FIG-L01 shows, with the same crop and the same hash
        l01 = next(f for s in load("visuals/figures.json")["sets"] if s["id"] == "FIG-L01" for f in s["figures"] if f["id"] == "timing-gears-photo")
        self.assertEqual(by["timing-gears-photo-l07"]["photo"]["sha256"], l01["photo"]["sha256"])
        self.assertEqual(by["timing-gears-photo-l07"]["photo"]["crop"], l01["photo"]["crop"])

    def test_claims_are_on_file_with_a_status(self):
        claims = load("claims/FIG-L07.json")
        self.assertEqual(claims["artifact_id"], "FIG-L07")
        self.assertFalse(claims["reviewed"])
        ids = [c["id"] for c in claims["claims"]]
        self.assertEqual(ids, [f"FIG-L07-C{i:02d}" for i in range(1, len(ids) + 1)])
        for c in claims["claims"]:
            self.assertIn(c["status"], STATUSES, c["id"])
            self.assertTrue(c["citations"], c["id"])
            self.assertTrue(c["note"].strip(), c["id"])
        self.assertTrue(any(c["status"] == "defers-to-manual" for c in claims["claims"]))
        text = json.dumps(claims["claims"])
        for fid in IDS:                                            # every figure of the set is covered by a claim that names it
            self.assertIn(fid, text, fid)

    def test_forbidden_cases_are_not_in_the_figure_code_or_set(self):
        js = JS.read_text(encoding="utf-8")
        figs = json.dumps(fig_set()["figures"], ensure_ascii=False)
        for name, text in (("l07-figures.js", js), ("figures.json", figs)):
            for pattern in FORBIDDEN:
                m = re.search(pattern, text, re.I)
                self.assertIsNone(m, (name, pattern, m and text[max(0, m.start() - 40):m.end() + 40]))

    def test_no_shade_or_colour_words_in_the_drawn_figures(self):
        # The drawings are inverted in the dark theme: nothing drawn is told apart by a shade. (A photograph is not inverted, so
        # the places a practice names on a photograph may say what colour a thing is.)
        js = JS.read_text(encoding="utf-8")
        for text in drawn_strings(js):
            self.assertIsNone(re.search(SHADES, text, re.I), text[:100])
        for f in fig_set()["figures"]:
            if f.get("photo"):
                continue
            blob = json.dumps(f, ensure_ascii=False)
            self.assertIsNone(re.search(SHADES, blob, re.I), f["id"])
        self.assertNotRegex(js, r'fill:\s*"(?:#|rgb|hsl)')              # only the page's own variables are used

    def test_no_lesson_id_in_what_a_learner_sees(self):
        js = JS.read_text(encoding="utf-8")
        self.assertFalse(re.findall(r"['\"`>][^'\"`<]*\bL0\d\b[^'\"`<]*['\"`<]", js))
        for f in fig_set()["figures"]:
            self.assertIsNone(re.search(r"\bL0\d\b", f["caption"]), f["id"])

    def test_no_numbers_for_a_particular_engine(self):
        js = JS.read_text(encoding="utf-8")
        figs = json.dumps(fig_set()["figures"], ensure_ascii=False)
        for text in (js, figs):
            self.assertIsNone(re.search(r"\b\d[\d,.]*\s*(mm|inch|thou|psi|bar\b|kPa|rpm|r/min|kN|Nm|mph)", text))
        # the only temperature is the manual's own, in the caption of the heat figure, attributed
        self.assertLessEqual(len(re.findall(r"\d+\s*\S?[FC]\b", figs)), 2)
        heat = next(f for f in fig_set()["figures"] if f["id"] == "exhaust-heat")["caption"]
        self.assertIn("TM 9-8000 gives the exhaust valve's temperature as possibly over 1300", heat)

    def test_the_names_practices_match_the_labels_and_give_nothing_away(self):
        glossary = {re.sub(r"\s*\(.*?\)", "", t).lower() for e in load("glossary.json")["entries"] for t in [e["term"]] + e.get("match", [])}
        js = JS.read_text(encoding="utf-8")
        n = 0
        for f in fig_set()["figures"]:
            for p in f.get("practice") or []:
                n += 1
                names = [i["name"] for i in p["items"]]
                self.assertGreaterEqual(len(names), 3, f["id"])
                self.assertEqual([i["group"] for i in p["items"]], sorted(i["group"] for i in p["items"]), f["id"])   # group by group
                for it in p["items"]:
                    self.assertIn(it["name"].lower(), glossary, (f["id"], it["name"]))
                    for part in it["mark"] + it.get("accept", []):
                        if f.get("photo"):
                            self.assertTrue(any(l["part"] == part for l in f["photo"]["labels"]), (f["id"], part))   # the answer key is a label on the photo
                        else:
                            self.assertRegex(js, re.escape(part) + r"\s*:\s*\[", (f["id"], part))               # ... or a part of the drawing
                    # the line is shown after the attempt, so it may use the name; the place text, shown before, may not
                    for part in it["mark"]:
                        where = (p.get("where") or {}).get(part)
                        if f.get("photo"):
                            self.assertTrue(where, (f["id"], part))
                        for nm in names + it.get("also", []):
                            self.assertNotIn(nm.lower(), (where or "").lower(), (f["id"], part, nm))
        self.assertEqual(n, 2)                                            # the drawn valve and the old diesel photograph

    def test_the_valve_head_answer_takes_the_face_too_and_the_truck_photo_names_only_what_is_sure(self):
        by = {f["id"]: f for f in fig_set()["figures"]}
        vh = next(i for i in by["valve-parts"]["practice"][0]["items"] if i["name"] == "Valve head")
        self.assertEqual(vh["accept"], ["valveHead", "valveFace"])          # the face is part of the head: a tap on it counts
        # The truck photo names only the parts the photo settles. The nut on a stud at the end of a rocker arm was dropped: from the
        # photo alone it cannot be told apart from another adjuster (the course has no source for this engine), and two names are
        # too few for a practice, so the truck photo has labels and no practice of its own.
        truck = by["valve-gear-truck-diesel"]
        self.assertEqual([l["name"] for l in truck["photo"]["labels"]], ["Rocker arm", "Valve spring"])
        self.assertNotIn("practice", truck)
        self.assertNotIn("next", by["valve-gear-old-diesel"]["practice"][0])
        # Where its camshaft runs is not stated: the only source is the photo's description, and the photo does not settle it.
        self.assertIn("the photo alone does not settle it", truck["caption"])
        self.assertNotIn("overhead", (truck["title"] + " " + truck["caption"]).lower())
        roller = next(l for l in by["lifters-tm"]["photo"]["labels"] if l["part"] == "roller")
        self.assertNotRegex(roller["text"].lower(), r"slid|rub|wear|friction|instead")   # what the part is, not why (Q42)

    def test_the_valve_practice_starts_from_the_plain_state_and_asks_in_order_from_the_cylinder_up(self):
        f = next(f for f in fig_set()["figures"] if f["id"] == "valve-parts")
        p = f["practice"][0]
        self.assertEqual(p["setup"], ['[data-seat="cut"]', '[data-apart="off"]', '[data-rot="plain"]'])
        self.assertEqual([i["name"] for i in p["items"]], ["Valve head", "Valve face", "Valve stem", "Valve seat", "Valve guide",
                                                           "Valve stem seal", "Valve spring", "Valve spring retainer", "Valve keepers"])


# ---------------------------------------------------------------------------------------------- browser

COLLECT = r"""<script>
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: PRACTICE_ERRORS, f1: [], f2: {}, f3: [], f7: {}, f8: {}, texts: [] };
  const fig = id => document.querySelector(`[data-figure="${id}"]`);
  const seen = new Set();
  const snap = root => {
    seen.add(root.textContent.replace(/\s+/g, " "));
    root.querySelectorAll("[aria-label],[title],[aria-valuetext]").forEach(e => { for (const a of ["aria-label", "title", "aria-valuetext"]) if (e.getAttribute(a)) seen.add(e.getAttribute(a)); });
  };
  const txt = (root, sel) => root.querySelector(sel).textContent.trim();
  const drawnNames = root => [...new Set([...root.querySelectorAll("svg g.fig-part[data-part]")].map(g => g.getAttribute("aria-label")).filter(Boolean))].sort();
  const keyNames = root => [...root.querySelectorAll(".fig-key button")].map(b => b.textContent.trim());
  // ---- F1: every state of the three switches
  { const f = fig("valve-parts");
    for (const seat of ["cut", "insert"]) for (const rot of ["plain", "rotator"]) for (const apart of ["on", "off"]) {
      f.querySelector(`[data-seat="${seat}"]`).click(); f.querySelector(`[data-rot="${rot}"]`).click(); f.querySelector(`[data-apart="${apart}"]`).click();
      out.f1.push({ seat, rot, apart, cap: txt(f, '[data-r="cap"]'), lists: f.querySelectorAll(".fig-key").length, key: keyNames(f),
        drawnInst: drawnNames(f.querySelector('[data-r="inst"]')), drawnApart: drawnNames(f.querySelector('[data-r="apart"]')),
        apartHidden: f.querySelector('[data-r="apartBox"]').hidden,
        pressed: [...f.querySelectorAll("button[aria-pressed=true]")].map(b => b.textContent.trim()) });
      snap(f);
    }
  }
  // ---- F2
  { const f = fig("lifter-types"), pass = f.querySelector('[data-act="pass"]'), reset = f.querySelector('[data-act="reset"]');
    out.f2.rows = [];
    const row = () => out.f2.rows.push({ cap: txt(f, '[data-r="cap"]'), mark: f.querySelector("[data-mark]").dataset.mark });
    row();
    for (let i = 0; i < 30; i++) { pass.click(); row(); }
    reset.click(); row(); pass.click(); row();
    out.f2.model = L07Model.lifterContact(L07Model.LIFT.R, L07Model.LIFT.THETA); out.f2.lift = L07Model.LIFT;
    out.f2.drawn = drawnNames(f.querySelector('[data-r="four"]'));
    snap(f);
  }
  // ---- F3
  { const f = fig("three-spaces");
    const state = () => ({ cap: txt(f, '[data-r="cap"]'), st: f.dataset.state, pressed: [...f.querySelectorAll("[data-b][aria-pressed=true]")].map(b => b.dataset.b),
      stem: [...new Set([...f.querySelectorAll('[data-part="valveStem"] line')].filter(l => l.getAttribute("x1") === l.getAttribute("x2")).map(l => Math.abs(+l.getAttribute("x1"))))] });
    out.f3.push({ did: "start", ...state() });
    const pts = e => e.getAttribute("points").trim().split(/\s+/).map(p => p.split(",").map(Number));
    for (const b of ["face", "guide", "seal", "worn", "face"]) {
      f.querySelector(`[data-b="${b}"]`).click(); out.f3.push({ did: b, ...state() }); snap(f);
      if (b === "worn") {             // the worked example: where the gas arrows end, the stem seal and the worn guide's walls
        const sv = f.querySelector('[data-r="svg"] svg'), ov = sv.querySelector('g[aria-hidden="true"][pointer-events="none"]');
        out.f3worn = { tips: [...ov.querySelectorAll("polygon")].map(p => pts(p)[0]), seal: [...sv.querySelectorAll('[data-part="stemSeal"] polygon')].map(pts),
          guide: [...sv.querySelectorAll('[data-part="valveGuide"] rect')].map(r => ["x", "y", "width", "height"].map(a => +r.getAttribute(a))) };
      }
    }
    f.querySelector('[data-b="face"]').click(); out.f3.push({ did: "face again", ...state() });
    f.querySelector('[data-b="worn"]').click(); f.querySelector('[data-b="worn"]').click(); out.f3.push({ did: "worn twice", ...state() });
    out.f3legend = [...f.querySelectorAll('[data-r="legend"] li')].map(li => li.textContent.replace(/\s+/g, " ").trim());
  }
  // ---- F7: the whole range by slider, then the buttons
  { const f = fig("camshaft-drives"), sl = f.querySelector('[data-r="slider"]');
    const set = v => { sl.value = v; sl.dispatchEvent(new Event("input", { bubbles: true })); };
    const tf = e => e.getAttribute("transform");
    const rot = e => +/rotate\(([-\d.]+)\)/.exec(tf(e))[1];
    const snapState = () => {
      const gp = f.querySelector('[data-r="g"] [data-part="gearsT"]');
      const row = { crank: f.dataset.crank, cam: f.dataset.cam, marks: f.dataset.marks, deg: txt(f, '[data-r="deg"]'), read: txt(f, '[data-r="read"]'), cap: txt(f, '[data-r="cap"]'),
        val: sl.value, vt: sl.getAttribute("aria-valuetext"), gearCam: rot(gp.children[0]), gearCrank: rot(gp.children[1]) };
      for (const [k, key] of [["chain", "c"], ["belt", "b"]]) {
        const sp = f.querySelector(`[data-r="${key}"] [data-part="sprocket"]`);
        row[k] = { camR: rot(sp.children[0].firstElementChild), crR: rot(sp.children[1].firstElementChild), l0: sp.parentNode.dataset.l0 };
        const run = f.querySelector(`[data-r="${key}"] [data-part="${k === "chain" ? "chainT" : "beltT"}"]`);
        row[k].links = k === "chain" ? [...run.querySelectorAll("circle")].map(c => [+c.getAttribute("cx"), +c.getAttribute("cy")])
          : [...run.querySelectorAll("line")].map(l => { const m = /translate\(([-\d.]+) ([-\d.]+)\)/.exec(tf(l)); return [+m[1], +m[2]]; });
      }
      return row;
    };
    out.f7.rows = [];
    for (let a = 0; a <= 720; a += 5) { set(a); out.f7.rows.push(snapState()); if (a % 180 === 0) snap(f); }
    out.f7.buttons = [];
    const click = act => { f.querySelector(`[data-act="${act}"]`).click(); out.f7.buttons.push({ act, crank: f.dataset.crank }); };
    set(0); click("back"); click("back"); click("fwd"); click("fwd"); click("fwd"); set(720); click("fwd"); click("fwd"); click("back");
    const play = f.querySelector('[data-act="play"]');
    out.f7.playHidden = play.hidden; out.f7.playPressed = [];
    if (!play.hidden) { play.click(); out.f7.playPressed.push([play.getAttribute("aria-pressed"), play.textContent.trim()]); play.click(); out.f7.playPressed.push([play.getAttribute("aria-pressed"), play.textContent.trim()]); }
    out.f7.sticky = getComputedStyle(f.querySelector(".l7-sticky")).position;
    out.f7.sliderKeys = { type: sl.type, min: sl.min, max: sl.max, step: sl.step };
    // the live caption changes only when its words change
    const capEl = f.querySelector('[data-r="cap"]'); let changes = 0;
    const mo = new MutationObserver(() => { changes++; }); mo.observe(capEl, { childList: true, characterData: true, subtree: true });
    out.f7.sweepWords = []; let prev = null;
    set(0);
    for (let a = 0; a <= 720; a += 5) { set(a); const t = capEl.textContent; if (t !== prev) out.f7.sweepWords.push([a, t]); prev = t; }
    await Promise.resolve(); await new Promise(r => setTimeout(r, 50));
    out.f7.captionMutations = changes;
  }
  // ---- F8
  { const f = fig("end-pivot-ohc");
    const panel = () => ({ svgs: [...f.querySelectorAll("svg")].map(s => s.getAttribute("aria-label") + " | " + [...s.querySelectorAll("[aria-label]")].map(e => e.getAttribute("aria-label")).join(" | ") + " | " + s.textContent.replace(/\s+/g, " ")),
      cap: txt(f, '[data-r="cap"]'), note: txt(f, '[data-r="note"]'), key: keyNames(f), btn: f.querySelector("[data-names]").textContent.trim(), pressed: f.querySelector("[data-names]").getAttribute("aria-pressed"),
      state: f.dataset.names, drawn: drawnNames(f) });
    out.f8.before = panel();
    f.querySelector("[data-names]").click(); out.f8.after = panel(); snap(f);
    f.querySelector("[data-names]").click(); out.f8.again = panel();
    out.f8.buttonTag = f.querySelector("[data-names]").tagName;
  }
  // ---- the shared valve geometry: the model's numbers, and every valve, face and head-metal shape each figure draws
  { const M = L07Model, pts = e => e.getAttribute("points").trim().split(/\s+/).map(p => p.split(",").map(Number));
    out.vg = { VG: M.VG, closed: M.valveGeom({}), opened: M.valveGeom({ lift: 8 }), pushedUp: M.valveGeom({ lift: -3 }), sodium: M.valveGeom({ stem: 9, stemTop: -190 }),
      head: M.headGeom(false), insert: M.headGeom(true), drawn: {} };
    for (const id of ["valve-parts", "three-spaces", "exhaust-heat", "valvetrain-layouts", "end-pivot-ohc"]) {
      const f = fig(id), d = out.vg.drawn[id] = {};
      if (id === "valve-parts") f.querySelector('[data-seat="insert"]').click();      // draw both seats: the insert's recess too
      for (const kind of ["head", "face", "metal", "outline", "ring"]) d[kind] = [...f.querySelectorAll(`polygon[data-vg="${kind}"]`)].map(pts);
      d.facelines = [...f.querySelectorAll('line[data-vg="faceline"]')].map(l => ["x1", "y1", "x2", "y2"].map(a => +l.getAttribute(a)));
      if (id === "valve-parts") f.querySelector('[data-seat="cut"]').click();
    }
  }
  // ---- how each layout moves its valve: the positions every drawn cam, follower, pivot and valve was drawn at
  { const pos = (e, a) => e && e.getAttribute(a) ? e.getAttribute(a).split(",").map(Number) : null;
    const read = svg => ({ centre: pos(svg.querySelector("[data-centre]"), "data-centre"), nose: pos(svg.querySelector("[data-nose]"), "data-nose"),
      contacts: [...svg.querySelectorAll("[data-contact]")].map(e => ({ part: e.dataset.part, at: pos(e, "data-contact") })),
      pivot: pos(svg.querySelector("[data-pivot]"), "data-pivot"), axis: +svg.querySelector("[data-axis]").dataset.axis,
      screw: svg.querySelector('[data-part="adjScrew"][data-x]') ? +svg.querySelector('[data-part="adjScrew"][data-x]').dataset.x : null,
      aria: svg.getAttribute("aria-label") });
    out.kin = { layouts: [...fig("valvetrain-layouts").querySelectorAll("svg")].map(read) };
    const f = fig("end-pivot-ohc"); out.kin.endPivot = read(f.querySelector("svg"));
  }
  // ---- the keyboard list of parts in each drawn figure
  out.keys = {};
  for (const id of ["valve-parts", "lifter-types", "three-spaces", "exhaust-heat", "valvetrain-layouts", "camshaft-drives"]) {
    const f = fig(id), box = f.querySelector(":scope > .l7-keybox");
    out.keys[id] = box && { parts: box.dataset.parts.split(" "), names: [...box.querySelectorAll(".fig-key button")].map(b => b.textContent.trim()),
      drawn: [...new Set([...f.querySelectorAll("svg [data-part]")].map(n => n.dataset.part))],
      shapes: [...new Set([...f.querySelectorAll("svg g.fig-part[data-part]:not(.l7-lab)")].map(n => n.dataset.part))],
      tabStops: [...box.querySelectorAll("button")].filter(b => b.tabIndex === 0).length, summary: box.querySelector("summary").textContent.trim() };
  }
  for (const id of ["valve-parts", "lifter-types", "three-spaces", "exhaust-heat", "valvetrain-layouts", "camshaft-drives"]) snap(fig(id));
  // ---- the valve names practice, from memory: what can be read in the figure during each Name step, and the figure's own
  // switch rows and live caption before, during and after the practice
  { const f = fig("valve-parts"), block = f.closest(".fig-block"), panel = block.querySelector(".np-panel");
    const vis = root => { const found = [], w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) { const p = w.currentNode.parentElement; if (w.currentNode.textContent.trim() && !p.closest("style, script, title, desc, defs") && p.checkVisibility({ visibilityProperty: true, opacityProperty: true })) found.push(w.currentNode.textContent); }
      return found.join(" "); };
    const btn = t => [...block.querySelectorAll(".np-btns button")].find(b => b.textContent.startsWith(t));
    const shown = () => [...f.querySelectorAll(".l7-btns, .l7-cap")].map(e => e.checkVisibility());
    out.np = { before: shown(), during: [], steps: [] };
    document.querySelector('[data-np-figure="valve-parts"]').click();
    btn("Name all").click();
    for (let i = 0; i < 40 && btn("Show the name"); i++) {
      const text = [...block.children].filter(c => c !== panel).map(vis).join(" ");
      out.np.during.push(shown());
      btn("Show the name").click();
      out.np.steps.push({ name: panel.querySelector(".np-prompt").textContent, text });
      btn("I had it").click();
    }
    if (btn("Leave practice")) btn("Leave practice").click();
    out.np.after = shown();
  }
  out.texts = [...seen];
  const pre = document.createElement("pre"); pre.id = "l7result"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 800));
</script>"""


def fmt(v, d=0):
    s = f"{v:.{d}f}"
    return s[1:] if re.fullmatch(r"-0(\.0+)?", s) else s


# ---- the camshaft drive, rebuilt here from the tooth counts (not copied from the figure code)
D7 = dict(R1=40, R2=80, T1=20, T2=40, N=56)


def loop_length(D, r1, r2):
    b = math.asin((r2 - r1) / D)
    return 2 * D * math.cos(b) + r1 * (math.pi - 2 * b) + r2 * (math.pi + 2 * b)


def drive():
    r1, r2 = D7["R1"], D7["R2"]
    pitch = 2 * math.pi * r1 / D7["T1"]
    want = D7["N"] * pitch
    lo, hi = r2 - r1 + 1e-6, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if loop_length(mid, r1, r2) < want:
            lo = mid
        else:
            hi = mid
    D = (lo + hi) / 2
    beta = math.asin((r2 - r1) / D)
    return dict(r1=r1, r2=r2, pitch=pitch, L=want, D=D, beta=beta, Lt=D * math.cos(beta))


def at(m, s):
    """Point at arc length s along the loop: down the right run, round the crankshaft sprocket (at the origin), up the left run,
    over the camshaft sprocket (above it). Screen coordinates, y down."""
    r1, r2, D, b, Lt, L = m["r1"], m["r2"], m["D"], m["beta"], m["Lt"], m["L"]
    aC = r1 * (math.pi - 2 * b)
    s %= L
    if s < Lt:
        u = s / Lt
        x0, y0, x1, y1 = r2 * math.cos(b), -D + r2 * math.sin(b), r1 * math.cos(b), r1 * math.sin(b)
        return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
    if s < Lt + aC:
        a = b + (s - Lt) / r1
        return (r1 * math.cos(a), r1 * math.sin(a))
    if s < 2 * Lt + aC:
        u = (s - Lt - aC) / Lt
        x0, y0, x1, y1 = -r1 * math.cos(b), r1 * math.sin(b), -r2 * math.cos(b), -D + r2 * math.sin(b)
        return (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
    a = math.pi - b + (s - 2 * Lt - aC) / r2
    return (r2 * math.cos(a), -D + r2 * math.sin(a))


F3WORDS = {
    "none": "Three spaces meet at every valve: the cylinder, the port and the space under the valve cover. Press a button to outline one boundary.",
    "face": "Face on seat: separates the cylinder from the port.",
    "guide": "Guide's close fit: separates the port from the space under the valve cover.",
    "seal": "Stem seal: keeps most of the oil running down the stem away from the guide; it does not hold the cylinder's pressure.",
    "worn": "Worked example, a worn exhaust guide (the clearance is drawn far too large): on the exhaust stroke, gas from the port goes up the guide, past the stem and its seal, to the space under the valve cover.",
}


def f1_caption(seat, rot, apart):
    a = ("The seat is a separate ring of its own metal, pressed into the head (drawn with its own hatching). Many seats are cut in the head itself."
         if seat == "insert" else "The seat is cut in the head itself, as many are.")
    b = (" The retainer is shown as a rotator, a two-piece retainer used on some heavy-duty exhaust valves; its inside is not drawn."
         if rot == "rotator" else " The retainer is the plain cup that holds the spring.")
    c = ' The drawing "The same parts, pulled apart" shows them moved apart along the stem\'s line.' if apart == "on" else ""
    return a + b + c


def f1_key(seat, rot):
    return ["Valve head", "Valve face", "Valve stem", "Valve seat insert" if seat == "insert" else "Valve seat", "Valve guide", "Valve stem seal",
            "Valve spring", "Valve rotator" if rot == "rotator" else "Valve spring retainer", "Valve keepers", "Port", "Cylinder head", "Combustion chamber"]


def inside(p, poly, tol=1e-6):
    """True if the point is strictly inside the polygon (not on its edge)."""
    x, y = p
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy or 1)))
        if math.hypot(x - x1 - t * dx, y - y1 - t * dy) < tol:
            return False
    n = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            n = not n
    return n


def same_shape(a, b):
    key = lambda pts: sorted((round(x, 2), round(y, 2)) for x, y in pts)
    return key(a) == key(b) or key(a) == key([[-x, y] for x, y in b])


def valve_moves(k):
    """How far the valve moves (screen units; + is down, into the cylinder) for one unit of lift at the follower, worked out from
    the drawn positions: the lobe pushes the follower away from the camshaft's center; a lever turning on a pivot passes that on
    in proportion to the distances from the pivot."""
    (cx, cy), (nx, ny) = k["centre"], k["nose"]
    (fx, fy) = k["contacts"][0]["at"]
    push = 1 if fy > cy else -1                                       # the follower is pushed away from the center
    if k["pivot"] is None:
        return push
    px = k["pivot"][0]
    into = k["screw"] if k["screw"] is not None and abs(k["screw"] - k["axis"]) > 1 else fx    # where the push reaches the lever
    return push * (k["axis"] - px) / (into - px)


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class DrawnFigures(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            page = next(p.read_text(encoding="utf-8") for p in build_site.build(DOMAIN, t, only="L07") if p.stem == "L07")
            page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
            page = page.replace("<head>", "<head>\n" + test_practice.PRELUDE % json.dumps({"seed": 7, "width": 1280}), 1)
            f = Path(t) / "run.html"
            f.write_text(page.replace("</body>", COLLECT + "\n</body>", 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                run = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--allow-file-access-from-files", f"--user-data-dir={profile}", "--window-size=1280,900",
                                      "--virtual-time-budget=30000", "--dump-dom", f.as_uri()],
                                     capture_output=True, timeout=240, encoding="utf-8")
        found = re.search(r'<pre id="l7result">(.*?)</pre>', run.stdout, re.S)
        if not found:
            raise AssertionError("the figures did not report; stderr: " + run.stderr[-500:])
        cls.out = json.loads(html.unescape(found.group(1)))

    def test_no_errors_while_driving_the_figures(self):
        self.assertEqual(self.out["errors"], [])

    # ---- F1
    def test_valve_parts_words_and_key_follow_the_three_switches(self):
        rows = self.out["f1"]
        self.assertEqual(len(rows), 8)
        for r in rows:
            self.assertEqual(r["cap"], f1_caption(r["seat"], r["rot"], r["apart"]), r)
            self.assertEqual(r["lists"], 1, r)                                            # rebuilt, not added to
            self.assertEqual(r["key"], f1_key(r["seat"], r["rot"]), r)
            self.assertEqual(r["apartHidden"], r["apart"] == "off", r)
            self.assertEqual(sorted(r["pressed"]), sorted(["Cut in the head" if r["seat"] == "cut" else "Separate insert", "Shown" if r["apart"] == "on" else "Hidden",
                                                           "Plain retainer" if r["rot"] == "plain" else "Some heavy-duty exhaust valves"]), r)

    def test_valve_parts_key_lists_only_what_is_drawn(self):
        for r in self.out["f1"]:
            self.assertEqual(sorted(r["key"]), r["drawnInst"], r)                         # the same parts as the installed drawing
            self.assertNotIn("Valve seat insert" if r["seat"] == "cut" else "Valve seat", r["drawnInst"], r)
            self.assertNotIn("Valve rotator" if r["rot"] == "plain" else "Valve spring retainer", r["drawnInst"], r)
            if r["apart"] == "on":
                self.assertTrue(set(r["drawnApart"]) <= set(r["drawnInst"]), r)           # nothing pulled apart that is not installed
                self.assertEqual(set(r["drawnInst"]) - set(r["drawnApart"]), {"Port", "Combustion chamber"}, r)
            else:
                self.assertEqual(r["drawnApart"], [], r)

    # ---- F2
    def test_lifter_contact_is_off_center_by_the_arithmetic_and_the_mark_turns_a_step_per_pass(self):
        m, lift = self.out["f2"]["model"], self.out["f2"]["lift"]
        x = -lift["R"] * math.sin(math.radians(lift["THETA"]))
        self.assertAlmostEqual(m["x"], x, places=9)
        self.assertGreater(abs(m["x"]), 5)                                                 # clearly off center
        self.assertEqual(lift["STEP"], 25)
        rows = self.out["f2"]["rows"]
        for i in range(31):
            turned = (i * 25) % 360
            self.assertEqual(float(rows[i]["mark"]), turned, i)
            if i == 0:
                self.assertTrue(rows[0]["cap"].startswith('Press "Lobe passes"'), rows[0])
            else:
                want = f"The lobe has passed {i} time{'' if i == 1 else 's'}. The mark has turned {turned}° from where it started, as drawn."
                self.assertEqual(rows[i]["cap"], want, i)
        self.assertEqual(float(rows[31]["mark"]), 0)                                      # "Back to start"
        self.assertEqual(rows[31]["cap"], rows[0]["cap"])
        self.assertEqual(float(rows[32]["mark"]), 25)
        self.assertIn("1 time.", rows[32]["cap"])
        self.assertEqual(self.out["f2"]["drawn"], ["Cam lobe", "Hydraulic lifter", "Mechanical lifter", "Mushroom lifter", "Roller lifter"])

    # ---- F3
    def test_three_spaces_states_say_what_the_pressed_button_says(self):
        rows = self.out["f3"]
        seq = [("start", "none", []), ("face", "face", ["face"]), ("guide", "guide", ["guide"]), ("seal", "seal", ["seal"]), ("worn", "worn", ["worn"]),
               ("face", "face", ["face"]), ("face again", "none", []), ("worn twice", "none", [])]
        self.assertEqual([r["did"] for r in rows], [s[0] for s in seq])
        for r, (_, st, pressed) in zip(rows, seq):
            self.assertEqual(r["st"], st, r)
            self.assertEqual(r["cap"], F3WORDS[st], r)
            self.assertEqual(r["pressed"], pressed, r)
        # each boundary line names exactly the two spaces it keeps apart, and never a third
        for st, spaces in (("face", ("cylinder", "port")), ("guide", ("port", "space under the valve cover"))):
            m = re.fullmatch(r"[^:]+: separates the (.+) from the (.+)\.", F3WORDS[st])
            self.assertEqual(m.groups(), spaces, st)
            self.assertNotIn("|", F3WORDS[st])
        self.assertEqual(len(self.out["f3legend"]), 3)

    def test_the_stem_is_drawn_the_same_in_every_state(self):
        # only the guide's bore is worn in the worked example: the stem keeps the radius of the shared geometry, so it does not
        # thin when the view is chosen and the keepers (drawn from x = 4) still sit on it
        rows = self.out["f3"]
        self.assertIn("worn", [r["st"] for r in rows])
        for r in rows:
            self.assertEqual(r["stem"], [self.out["vg"]["closed"]["stem"]], r)
        w = self.out["f3worn"]
        for seal in w["seal"]:                                    # the seal's inner edge is on the stem
            self.assertEqual(min(abs(x) for x, _ in seal), self.out["vg"]["closed"]["stem"], seal)

    def test_the_worked_example_gas_goes_past_the_seal_into_the_space_under_the_cover(self):
        w = self.out["f3worn"]
        w["guide"] = sorted({tuple(r) for r in w["guide"]})                # each wall is drawn twice: a plain fill, then its hatching
        self.assertEqual((len(w["seal"]), len(w["tips"]), len(w["guide"])), (2, 4, 2))
        for tip in w["tips"]:                                     # no arrow ends inside the seal ...
            for seal in w["seal"]:
                self.assertFalse(inside(tip, seal), (tip, seal))
        top = min(y for seal in w["seal"] for _, y in seal)
        self.assertEqual(sum(y < top for _, y in w["tips"]), 2)    # ... and one on each side goes on above it, into the cover space
        for x, y, wd, ht in w["guide"]:                           # the seal sits on the guide, not across its wall
            wall = [[x, y], [x + wd, y], [x + wd, y + ht], [x, y + ht]]
            for seal in w["seal"]:
                self.assertFalse(any(inside(p, wall) for p in seal), (seal, wall))
                self.assertFalse(any(inside(p, seal) for p in wall), (seal, wall))

    # ---- F7
    def test_drive_readouts_and_gear_angles_for_every_slider_step(self):
        rows = self.out["f7"]["rows"]
        self.assertEqual(len(rows), 145)
        for i, r in enumerate(rows):
            a = 5 * i
            cam = a / 2
            self.assertEqual(r["val"], str(a))
            self.assertEqual(r["deg"], str(a))
            self.assertEqual(float(r["cam"]), cam)
            self.assertEqual(r["read"], f"Crankshaft {a}°. Camshaft {fmt(cam, 1)}°. Timing marks: {'lined up' if a in (0, 720) else 'not lined up'}.", r)
            self.assertEqual(r["vt"], f"crankshaft {a} degrees, camshaft {fmt(cam, 1)} degrees")
            self.assertEqual(r["marks"], "lined" if a in (0, 720) else "not")
            self.assertAlmostEqual(r["gearCrank"], a, places=6)
            self.assertAlmostEqual(r["gearCam"], -cam, places=6)                           # meshing gears turn opposite ways
            for k in ("chain", "belt"):
                self.assertAlmostEqual(r[k]["crR"], a, places=6)
                self.assertAlmostEqual(r[k]["camR"], cam, places=6)                         # both sprockets the same way, at 1 to 2
        # a full crankshaft turn (360) is not enough: the marks line up again only after two
        self.assertEqual([5 * i for i, r in enumerate(rows) if r["marks"] == "lined"], [0, 720])

    def test_chain_and_belt_links_sit_one_pitch_apart_along_the_loop_at_every_angle(self):
        m = drive()
        self.assertAlmostEqual(m["pitch"], 2 * math.pi * 40 / 20)
        self.assertAlmostEqual(D7["N"] * m["pitch"], loop_length(m["D"], m["r1"], m["r2"]), places=6)     # a whole number of links
        self.assertAlmostEqual(m["r2"] / m["r1"], D7["T2"] / D7["T1"])                       # radii follow the tooth counts: 1 to 2
        for r in self.out["f7"]["rows"]:
            a = float(r["crank"])
            s0 = m["r1"] * math.radians(a)
            for k in ("chain", "belt"):
                links = r[k]["links"]
                self.assertEqual(len(links), D7["N"])
                for i, l in enumerate(links):
                    x, y = at(m, s0 + i * m["pitch"])
                    self.assertAlmostEqual(l[0], x, delta=0.02, msg=(a, k, i))
                    self.assertAlmostEqual(l[1], y, delta=0.02, msg=(a, k, i))
            x, y = r["chain"]["links"][0]
            self.assertEqual(r["chain"]["l0"], f"{x:.2f},{y:.2f}")

    def test_buttons_step_ninety_degrees_and_wrap_at_the_ends(self):
        got = [(b["act"], int(b["crank"])) for b in self.out["f7"]["buttons"]]
        self.assertEqual(got, [("back", 630), ("back", 540), ("fwd", 630), ("fwd", 0), ("fwd", 90), ("fwd", 90), ("fwd", 180), ("back", 90)])   # 720 is the same place as 0

    def test_the_drive_live_caption_changes_only_when_its_words_change(self):
        words = self.out["f7"]["sweepWords"]
        self.assertEqual([a for a, _ in words], [0, 5, 720])                                # lined up, then not, then lined up again
        self.assertTrue(words[0][1].startswith("The timing marks are lined up."))
        self.assertTrue(words[1][1].startswith("The timing marks are not lined up."))
        self.assertIn("twice the teeth", words[1][1])
        self.assertEqual(words[2][1], words[0][1])
        self.assertLessEqual(self.out["f7"]["captionMutations"], 4)                         # three changes at most, not one per step (145)

    def test_the_drive_runs_by_slider_and_buttons_and_can_play_or_pause(self):
        f7 = self.out["f7"]
        self.assertEqual(f7["sliderKeys"], {"type": "range", "min": "0", "max": "720", "step": "5"})
        if not f7["playHidden"]:
            self.assertEqual(f7["playPressed"], [["true", "Pause"], ["false", "Play"]])
        self.assertEqual(f7["sticky"], "sticky")

    # ---- F8
    def test_the_end_pivot_figure_gives_no_name_until_the_learner_asks(self):
        f8 = self.out["f8"]
        names = ["camshaft", "cam lobe", "lobe", "rocker", "spring", "pivot", "post", "valve", "lifter", "stem", "pushrod", "retainer", "keeper",
                 "lash", "screw", "shim", "hydraulic"]
        b = f8["before"]
        blob = " ".join(b["svgs"] + [b["cap"], b["note"], " ".join(b["key"])]).lower()
        for n in names:
            self.assertNotIn(n, blob, n)
        self.assertEqual((b["state"], b["btn"], b["pressed"], b["key"], b["cap"]), ("hidden", "Show the names", "false", [], ""))
        self.assertTrue(set(b["drawn"]) <= {"A part of the drawing"}, b["drawn"])
        a = f8["after"]
        six = ["Camshaft", "Cam lobe", "Rocker arm", "Valve", "Valve spring", "Post the arm turns on"]
        self.assertEqual((a["state"], a["btn"], a["pressed"]), ("shown", "Hide the names", "true"))
        self.assertEqual(a["key"], six)
        # the lobe is the raised part of the cam, not a shape of its own: it is named by a label on the cam, so the parts that are
        # drawn as shapes are the other five
        self.assertEqual(sorted(x for x in a["drawn"] if x != "A part of the drawing"), sorted(x for x in six if x != "Cam lobe"))
        self.assertIn("Cam lobe", a["svgs"][0])
        for n in ("lifter", "hydraulic", "lash", "screw", "shim"):                              # never named, even after
            self.assertNotIn(n, " ".join(a["svgs"] + a["key"] + [a["cap"]]).lower(), n)
        again = f8["again"]
        self.assertEqual((again["state"], again["key"], again["cap"]), ("hidden", [], ""))
        self.assertEqual(f8["buttonTag"], "BUTTON")

    # ---- the shared valve geometry
    def test_the_valve_is_the_right_way_up_and_can_open_only_into_the_cylinder(self):
        g = self.out["vg"]
        VGc, closed, head = g["VG"], g["closed"], g["head"]
        hp = closed["head"]
        low = max(y for _, y in hp)
        widest = max(abs(x) for x, _ in hp)
        self.assertEqual(low, 0)                                                            # the head's lower face is at the fire deck
        self.assertTrue(all(abs(x) == widest for x, y in hp if y == low), hp)               # widest at its lower (cylinder) face
        right = sorted([p for p in hp if p[0] >= 0], key=lambda p: -p[1])                  # going up from the lower face
        self.assertTrue(all(b[0] <= a[0] + 1e-9 for a, b in zip(right, right[1:])), right)  # ... it only narrows toward the stem
        (dx, dy), (tx, ty) = head["cone"]
        self.assertGreater(dx, VGc["R"])                                                     # the seat is wider than the head at the deck
        self.assertLess(tx, VGc["R"])                                                        # ... and the port's throat narrower above
        self.assertLess(ty, dy)                                                              # the throat is above the deck
        A, B = closed["A"], closed["B"]
        self.assertTrue(B[0] < A[0] and B[1] < A[1])                                         # the face slopes inward going up
        for P in (A, B):                                                                     # ... and lies on the seat's slope
            self.assertAlmostEqual((P[0] - dx) * (ty - dy) - (P[1] - dy) * (tx - dx), 0, places=6)
        metal = [head["up"], head["low"]]
        stuck = lambda v: [p for p in v["head"] if any(inside(p, m) for m in metal)]
        self.assertEqual(stuck(closed), [])                                                  # closed: touching the seat, not in it
        self.assertEqual(stuck(g["opened"]), [])                                             # moved down, into the cylinder: free
        self.assertTrue(stuck(g["pushedUp"]))                                                # moved up: it would have to go through the head
        self.assertEqual(g["opened"]["head"][0][1] - closed["head"][0][1], 8)

    def test_every_drawn_valve_seat_and_head_is_the_shared_geometry(self):
        g = self.out["vg"]
        heads, faces = [g["closed"]["head"]], [g["closed"]["face"]]
        metals = [g[k][m] for k in ("head", "insert") for m in ("up", "low")] + [[[-x, y] for x, y in g[k]["low"]] for k in ("head", "insert")]
        for fid, d in g["drawn"].items():
            for kind, allowed in (("head", heads), ("face", faces), ("metal", metals), ("ring", [g["insert"]["ring"]])):
                for poly in d[kind]:
                    self.assertTrue(any(same_shape(poly, a) for a in allowed), (fid, kind, poly))
            self.assertTrue(d["head"], fid)
            self.assertTrue(d["metal"], fid)
        self.assertTrue(g["drawn"]["valve-parts"]["ring"])
        sod = g["drawn"]["exhaust-heat"]
        self.assertEqual(len(sod["outline"]), 1)
        self.assertTrue(same_shape(sod["outline"][0], g["sodium"]["outline"]))
        A, B = g["sodium"]["A"], g["sodium"]["B"]
        self.assertEqual(sorted(map(tuple, sod["facelines"])), sorted([(A[0], A[1], B[0], B[1]), (-A[0], A[1], -B[0], B[1])]))

    def test_each_layout_pushes_its_valve_down_when_the_lobe_comes_round(self):
        k = self.out["kin"]
        self.assertEqual(len(k["layouts"]), 3)
        for i, lay in enumerate(k["layouts"] + [k["endPivot"]]):
            (cx, cy), (nx, ny) = lay["centre"], lay["nose"]
            fy = lay["contacts"][0]["at"][1]
            self.assertEqual(len(lay["contacts"]), 1, i)
            self.assertNotEqual(ny > cy, fy > cy, i)                     # valve closed: the nose points away from the follower
            self.assertAlmostEqual(nx, cx, places=6)
            self.assertGreater(valve_moves(lay), 0, i)                   # the valve goes down, open
        p1, p2, p3 = k["layouts"]
        self.assertEqual([c["part"] for l in (p1, p2, p3) for c in l["contacts"]], ["lifter", "rockerArm", "shim"])
        self.assertGreater(p1["centre"][1], p1["contacts"][0]["at"][1])  # camshaft in the block: under its lifter
        self.assertGreater(p2["centre"][1], p2["contacts"][0]["at"][1])  # overhead, rocker arm: under the arm's far end
        self.assertLess(p2["centre"][0], p2["pivot"][0])                 # ... on the other side of the shaft from the valve
        self.assertEqual(p2["screw"], p2["axis"])                        # ... and the screw end over the valve
        self.assertIsNone(p3["pivot"])
        self.assertLess(p3["centre"][1], p3["contacts"][0]["at"][1])     # acting directly: over the valve
        self.assertEqual(p3["centre"][0], p3["axis"])
        e = k["endPivot"]
        self.assertTrue(e["pivot"][0] < e["contacts"][0]["at"][0] < e["axis"])   # the post at one end, the cam between, the valve at the far end
        for lay in (p1, p2, p3):
            self.assertRegex(lay["aria"], r"the valve,? (straight )?down, open")
            self.assertIn("When the lobe's nose comes round", lay["aria"])

    def test_every_drawn_figure_has_a_keyboard_list_of_only_the_parts_it_draws(self):
        for fid, k in self.out["keys"].items():
            self.assertTrue(k, fid)
            self.assertEqual(len(k["parts"]), len(k["names"]), fid)
            self.assertTrue(set(k["parts"]) <= set(k["drawn"]), (fid, set(k["parts"]) - set(k["drawn"])))
            self.assertEqual(len(set(k["names"])), len(k["names"]), fid)
            self.assertEqual(k["tabStops"], 1, fid)                       # one tab stop; the arrow keys move along the list
            self.assertEqual(k["summary"], "List of the parts drawn, with what each does")
            missing = set(k["shapes"]) - set(k["parts"])
            self.assertEqual(missing, set(), fid)                          # every drawn part is in the list

    # ---- the names practice
    def test_no_answer_can_be_read_on_the_valve_figure_while_it_is_asked(self):
        np_ = self.out["np"]
        names = ["Valve head", "Valve face", "Valve stem", "Valve seat", "Valve guide", "Valve stem seal", "Valve spring", "Valve spring retainer", "Valve keepers"]
        asked = [re.split(r" \(|\.$", s["name"].strip())[0] for s in np_["steps"]]
        self.assertEqual(sorted(asked), sorted(names))
        for s, name in zip(np_["steps"], asked):
            for word in name.lower().split():
                if word == "valve":                               # in every name, and in the panel heading "Installed, valve closed"
                    continue
                self.assertIsNone(re.search(r"(?<![\w-])" + word + r"(?:e?s)?(?![\w-])", s["text"], re.I), (name, word, s["text"][:300]))
        self.assertGreaterEqual(len(np_["before"]), 4)                     # three switch rows and the live caption
        self.assertTrue(all(np_["before"]) and all(np_["after"]), np_)     # shown before the practice, and back after it
        self.assertTrue(np_["during"] and not any(any(d) for d in np_["during"]), np_["during"])   # hidden at every Name step

    # ---- what the learner reads
    def test_forbidden_cases_and_shades_do_not_appear_in_what_is_rendered(self):
        texts = self.out["texts"]
        self.assertGreater(len(texts), 40)
        for text in texts:
            for pattern in FORBIDDEN:
                self.assertIsNone(re.search(pattern, text, re.I), (pattern, text[:120]))
            self.assertIsNone(re.search(SHADES, text, re.I), text[:120])
            self.assertIsNone(re.search(r"\bL0\d\b", text), text[:120])


if __name__ == "__main__":
    unittest.main()
