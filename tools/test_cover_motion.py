"""The moving picture at the top of a course index (courses/<domain>/visuals/cover.js, inlined by build_site.cover).

For every course that has one, in a headless browser (skipped without Edge, Chrome or Chromium): the physical facts of the
drawing over a whole turn and while the parts come apart (from the drawing's own coordinates, through the pure functions it
exposes as window.CoverMotion), that position and speed have no jump anywhere in the loop, that fully apart it is the still
picture (cover.svg) pixel for pixel, that nothing is cut off, the pause and play button, pausing out of view, reduced motion,
and how long a frame takes to draw."""
import html
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_site
import study
from test_practice import BROWSER

COURSES = [d for d in study.domains() if (study.ROOT / "courses" / d / "visuals" / "cover.js").exists()]

# The page's observer of what is in view, replaced so the probe can say when the picture leaves the view and comes back.
SEEN = """<script>window.IntersectionObserver = class { constructor(f) { window.__seen = v => f([{ isIntersecting: v }]); } observe() {} };</script>"""

PROBE = r"""<script>
addEventListener("load", () => setTimeout(async () => {
  const out = { errors: [] };
  try { await probe(out); } catch (e) { out.errors.push(String(e && e.stack || e)); }
  const pre = document.createElement("pre"); pre.id = "probe"; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
}, 300));
addEventListener("error", e => (window.__err = window.__err || []).push(e.message));
async function probe(out) {
  const K = window.CoverMotion, wait = ms => new Promise(r => setTimeout(r, ms));
  const cover = document.querySelector(".cover"), btn = cover.querySelector(".cover-play");
  out.reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  out.button = btn && { name: btn.getAttribute("aria-label"), tag: btn.tagName, type: btn.type, tab: btn.tabIndex };
  const h0 = cover.getBoundingClientRect().height, w0 = cover.getBoundingClientRect().width;
  out.still = cover.querySelector("svg").outerHTML.length;
  await wait(400);
  out.afterLoad = { box: cover.querySelector("svg").getAttribute("viewBox"), hidden: cover.querySelector("svg").getAttribute("aria-hidden") };
  out.sameSize = Math.abs(cover.getBoundingClientRect().height - h0) < 0.5 && Math.abs(cover.getBoundingClientRect().width - w0) < 0.5;
  // pause and play
  const nameBefore = btn.getAttribute("aria-label");
  btn.click(); await wait(50); const nameAfter = btn.getAttribute("aria-label");
  const box1 = cover.querySelector("svg").getAttribute("viewBox"); await wait(300); const box2 = cover.querySelector("svg").getAttribute("viewBox");
  btn.click(); await wait(50);
  out.toggle = { before: nameBefore, after: nameAfter, back: btn.getAttribute("aria-label"), stillWhilePaused: box1 === box2 };
  btn.focus(); out.focusable = document.activeElement === btn;
  out.focusStyle = getComputedStyle(btn).outlineStyle;
  // out of view: the loop stops
  if (!out.reduced) {
    await wait(200);
    out.runningInView = K.mounted[0].running;
    window.__seen(false); await wait(100);           // headless time does not run the browser's own observer: tell it
    out.runningOutOfView = K.mounted[0].running;
    window.__seen(true); await wait(100);
    out.runningBack = K.mounted[0].running;
  }
  if (out.reduced) return;
  const c = K.pose(0, 0), R = 70, L = 150, n = 360;
  const cen = f => [f.reduce((a, p) => a + p[0], 0) / f.length, f.reduce((a, p) => a + p[1], 0) / f.length];
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const T = { crankR: [], journal: 0, webTurn: 0, cw: [], rodLen: [], pinY: 0, pinX: [], pistonTilt: 0, rodX: [], s: [], bore: 0, eyeArc: 0,
    shells: 0, caps: 0, skirtWeb: 1e9, rodSkirt: 1e9, pinTop: 1e9, xSep: true, mainFixed: 0 };
  const proj = (x, y, z) => [145 + 0.866 * (x - y), 470 + 0.5 * (x + y) - z];
  for (let k = 0; k < n; k++) {
    const th = k * 360 / n, S = K.solids(th, 0), p = S.pose;
    const cp = cen(S.crankpin.face);
    T.crankR.push(dist(cp, [0, 0]));
    T.journal = Math.max(T.journal, dist(cen(S.mainJ1.face), [0, 0]), dist(cen(S.mainJ2.face), [0, 0]));
    // both webs turn with the crankpin: the point of the web farthest from the axis points at the crankpin
    for (const w of [S.web1, S.web2]) { const far = w.face.reduce((a, q) => Math.hypot(...q) > Math.hypot(...a) ? q : a); T.webTurn = Math.max(T.webTurn, Math.abs(Math.atan2(far[0], far[1]) - Math.atan2(cp[0], cp[1])) % (2 * Math.PI)); }
    const S2 = K.solids(th + 1, 0), a = proj(146, 0, 0), b1 = proj(146, ...cen(S.crankpin.face)), b2 = proj(146, ...cen(S2.crankpin.face));
    T.cw.push((b1[0] - a[0]) * (b2[1] - a[1]) - (b1[1] - a[1]) * (b2[0] - a[0]));   // > 0: clockwise on screen
    T.rodLen.push(dist(p.eye, cp));
    T.pinY = Math.max(T.pinY, Math.abs(p.pin[0]), Math.abs(cen(S.pin.face)[0]));
    T.pinX.push(S.pin.x.join());
    T.pistonTilt = Math.max(T.pistonTilt, Math.abs(p.piston[0] - 93), Math.abs(p.piston[1]), Math.abs(p.piston[2] - (p.pin[1] - 32)));
    T.rodX.push(S.rod.x.join() + "|" + S.cap.x.join());
    T.s.push(p.pin[1]);
    // the big end's bore and the cap's are round the crankpin; the small end round the pin
    T.bore = Math.max(T.bore, ...S.rod.face.slice(-13).map(q => Math.abs(dist(q, cp) - 22)), ...S.cap.face.slice(-13).map(q => Math.abs(dist(q, cp) - 22)));
    T.eyeArc = Math.max(T.eyeArc, ...S.rod.face.slice(7, 22).map(q => Math.abs(dist(q, p.eye) - 18)));
    T.shells = Math.max(T.shells, dist(p.shellU, cp), dist(p.shellL, cp), ...S.shellU.face.slice(-13).map(q => Math.abs(dist(q, cp) - 21)), ...S.shellL.face.slice(-13).map(q => Math.abs(dist(q, cp) - 21)));
    T.caps = Math.max(T.caps, dist(p.cap, cp));
    T.mainFixed = Math.max(T.mainFixed, Math.abs(p.mainCap), Math.abs(p.mainShell));
    // clearances: piston skirt above both webs and the crankpin; rod inside the skirt; the pin on the crankshaft side of the piston top
    const webTop = Math.max(...S.web1.face.map(q => q[1]));
    T.skirtWeb = Math.min(T.skirtWeb, S.piston.bottom - webTop, S.piston.bottom - (cp[1] + 20));
    for (const q of S.rod.face) if (q[1] >= S.piston.bottom - 1) T.rodSkirt = Math.min(T.rodSkirt, 52 - Math.hypot(8, Math.abs(q[0])) - 0);
    T.pinTop = Math.min(T.pinTop, S.piston.top - (p.pin[1] + 11));
    for (const [A, B] of [[S.rod, S.web1], [S.rod, S.web2], [S.cap, S.web1], [S.cap, S.web2], [S.cap, S.mainCap], [S.rod, S.mainCap]])
      if (!(A.x[1] <= B.x[0] || B.x[1] <= A.x[0])) T.xSep = false;
  }
  const smax = Math.max(...T.s), smin = Math.min(...T.s);
  out.turn = { crankR: [Math.min(...T.crankR), Math.max(...T.crankR)], journal: T.journal, webTurn: T.webTurn, cw: Math.min(...T.cw),
    rodLen: [Math.min(...T.rodLen), Math.max(...T.rodLen)], pinY: T.pinY, pinX: [...new Set(T.pinX)], pistonOff: T.pistonTilt,
    rodX: [...new Set(T.rodX)], stroke: smax - smin, top: T.s.indexOf(smax), bottom: T.s.indexOf(smin), bore: T.bore, eyeArc: T.eyeArc,
    shells: T.shells, caps: T.caps, mainFixed: T.mainFixed, skirtWeb: T.skirtWeb, rodSkirt: T.rodSkirt, pinTop: T.pinTop, xSep: T.xSep,
    pinInPiston: K.solids(0, 0).pin.x[0] >= 93 - 52 && K.solids(0, 0).pin.x[1] <= 93 + 52 && K.solids(0, 0).pin.x[0] <= 85 && K.solids(0, 0).pin.x[1] >= 101 };
  // the piston drawn: moved as a whole, straight up and down
  const tilts = [];
  for (const th of [0, 45, 90, 135, 180, 225, 270, 315]) {
    const g = [...K.drawing(th, 0, 1).querySelectorAll("g")].find(g => /translate/.test(g.getAttribute("transform") || ""));
    tilts.push(g.getAttribute("transform"));
  }
  out.pistonTransforms = tilts;
  // coming apart (at TDC): every part only along its own line, no part through another
  const A = { shellURod: 1e9, shellUPin: 1e9, shellLCap: 1e9, mainShellCap: 1e9, pinRod: 1e9, order: [], straight: 0 };
  for (let k = 0; k <= 1000; k++) {
    const u = k / 1000, S = K.solids(0, u), p = S.pose, Sa = K.apart(u);
    A.straight = Math.max(A.straight, Math.abs(p.B[0]), Math.abs(p.cap[0]), Math.abs(p.shellU[0]), Math.abs(p.shellL[0]), Math.abs(p.pin[0]));
    A.shellURod = Math.min(A.shellURod, p.B[1] - p.shellU[1]);         // the upper shell never above its seat in the rod
    A.shellUPin = Math.min(A.shellUPin, p.shellU[1] - p.C[1]);          // nor below the crankpin
    A.shellLCap = Math.min(A.shellLCap, p.shellL[1] - p.cap[1]);        // the lower shell never below its seat in the cap
    A.mainShellCap = Math.min(A.mainShellCap, p.mainShell - p.mainCap);
    const lift = p.pin[1] - p.eye[1];                                     // the piston off the rod
    if (lift > 0.01 && lift < 11 + 18) A.pinRod = Math.min(A.pinRod, p.pinX[0] - 101);   // the pin out of the rod's small end first
  }
  out.apart = A;
  // first moves, in order
  const first = {}; for (let k = 0; k <= 1000; k++) { const a = K.apart(k / 1000); for (const q in a) if (first[q] == null && a[q] > 0.001) first[q] = k / 1000; }
  out.firstMoves = first;
  // the loop: no jump in position or speed anywhere (1 ms steps), the crankpin at the top while apart
  let worst = { dth: 0, ddth: 0, du: 0, ddu: 0, dclose: 0 }, prev = null, prevV = null, apartTheta = 0, phases = new Set();
  const offs = s => { const a = K.apart(s.u); return Object.keys(a).map(k => a[k] * (K.OUT[k] || 0)); };
  const unwrap = (a, b) => { let d = b - a; while (d > 180) d -= 360; while (d < -180) d += 360; return d; };
  for (let t = 0; t <= K.T + 2; t++) {
    const s = K.at(t); phases.add(s.phase);
    if (s.u > 0) apartTheta = Math.max(apartTheta, Math.min(s.theta, 360 - s.theta));
    if (prev) {
      const o1 = offs(prev), o2 = offs(s);
      const v = { th: unwrap(prev.theta, s.theta), u: o2.map((x, i) => x - o1[i]), close: s.close - prev.close };
      worst.dth = Math.max(worst.dth, Math.abs(v.th)); worst.du = Math.max(worst.du, ...v.u.map(Math.abs)); worst.dclose = Math.max(worst.dclose, Math.abs(v.close));
      if (prevV) { worst.ddth = Math.max(worst.ddth, Math.abs(v.th - prevV.th)); worst.ddu = Math.max(worst.ddu, ...v.u.map((x, i) => Math.abs(x - prevV.u[i]))); worst.ddclose = Math.max(worst.ddclose || 0, Math.abs(v.close - prevV.close)); }
      prevV = v;
    }
    prev = s;
  }
  out.loop = { worst, apartTheta, phases: [...phases], T: K.T, begin: K.at(K.BEGIN), turns: K.PHASES };
  // fully apart is the still picture: drawn to a canvas, pixel for pixel
  const vars = getComputedStyle(cover), fill = s => s.replace(/var\((--[\w-]+)\)/g, (_, v) => vars.getPropertyValue(v).trim());
  const still = document.getElementById("still-copy").content.querySelector("svg"), moving = K.drawing(0, 1, 0);
  const W = 600, H = 1328;
  async function raster(svg) {
    const s = svg.cloneNode(true); s.setAttribute("xmlns", "http://www.w3.org/2000/svg"); s.setAttribute("width", W); s.setAttribute("height", H);
    const img = new Image(); img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(fill(new XMLSerializer().serializeToString(s)));
    await img.decode();
    const cv = document.createElement("canvas"); cv.width = W; cv.height = H; const cx = cv.getContext("2d"); cx.drawImage(img, 0, 0);
    return cx.getImageData(0, 0, W, H).data;
  }
  const [a1, b1] = [await raster(still), await raster(moving)];
  let diff = 0, big = 0, ink = 0;
  for (let i = 0; i < a1.length; i += 4) {
    const d = Math.max(Math.abs(a1[i] - b1[i]), Math.abs(a1[i + 1] - b1[i + 1]), Math.abs(a1[i + 2] - b1[i + 2]), Math.abs(a1[i + 3] - b1[i + 3]));
    if (a1[i + 3] > 0) ink++;
    if (d > 8) diff++;
    if (d > 64) big++;
  }
  out.match = { diff, big, ink, viewBox: moving.getAttribute("viewBox") === still.getAttribute("viewBox") };
  // nothing cut off: every drawn element inside the view, all through the loop
  const host = document.createElement("div"); host.style.cssText = "position:absolute;left:0;top:0;width:300px;height:664px"; document.body.appendChild(host);
  let cut = 0, worstCut = null;
  for (let t = 0; t < K.T; t += 40) {
    const s = K.at(t), svg = K.drawing(s.theta, s.u, s.close); host.replaceChildren(svg);
    const vb = svg.getAttribute("viewBox").split(" ").map(Number);
    for (const e of svg.querySelectorAll("polygon, polyline, ellipse, circle, line")) {
      if (e.style.opacity === "0" || e.closest('[style*="display: none"]') || e.style.display === "none") continue;
      const bb = e.getBBox(), m = e.getCTM(), r = svg.getCTM().inverse().multiply(m);
      const cs = [[bb.x, bb.y], [bb.x + bb.width, bb.y], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y + bb.height]];
      const xs = cs.map(([x, y]) => x * r.a + y * r.c + r.e), ys = cs.map(([x, y]) => x * r.b + y * r.d + r.f);
      const over = Math.max(vb[0] - Math.min(...xs), Math.max(...xs) - vb[0] - vb[2], vb[1] - Math.min(...ys), Math.max(...ys) - vb[1] - vb[3]);
      if (over > cut) { cut = over; worstCut = { t, phase: s.phase, tag: e.tagName }; }
    }
  }
  out.cut = { cut, worstCut };
  // light: script time of a frame
  const t0 = performance.now(); let frames = 0;
  for (let t = 0; t < K.T; t += 16) { K.mounted[0].drawAt(t); frames++; }
  out.frameMs = (performance.now() - t0) / frames;
  host.remove();
  out.errors.push(...(window.__err || []));
}
</script>"""


def run(page_html, folder, reduced=False):
    page = re.sub(r"<link [^>]*https?://[^>]*>", "", page_html)
    still = re.search(r'<div class="cover">(<svg.*?</svg>)', page, re.S).group(1)
    page = page.replace("</body>", "", 1) if "</body>" in page else page
    page = page.replace("<style>", SEEN + "<style>", 1)
    page += f'<template id="still-copy">{still}</template>' + PROBE
    f = Path(folder) / ("reduced.html" if reduced else "index-probe.html")
    f.write_text(page, encoding="utf-8")
    extra = ["--force-prefers-reduced-motion"] if reduced else []
    dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--host-resolver-rules=MAP * ~NOTFOUND",
                          f"--user-data-dir={Path(folder) / ('p-r' if reduced else 'p')}", "--window-size=1440,900", *extra,
                          "--virtual-time-budget=60000", "--dump-dom", f.as_uri()], capture_output=True, timeout=240).stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="probe">(.*?)</pre>', dom, re.S)
    if not m:
        raise AssertionError("the page did not finish: " + dom[-400:])
    return json.loads(html.unescape(m.group(1)))


@unittest.skipUnless(BROWSER and COURSES, "no browser, or no course has a moving cover")
class MovingCover(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.out, cls.reduced = {}, {}
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            for d in COURSES:
                build_site.build(d, Path(t) / d)
                page = (Path(t) / d / "index.html").read_text(encoding="utf-8")
                cls.out[d] = run(page, Path(t) / d)
                cls.reduced[d] = run(page, Path(t) / d, reduced=True)

    def each(self):
        return [self.out[d] for d in COURSES]

    def test_no_errors(self):
        for d in COURSES:
            self.assertEqual(self.out[d]["errors"], [], d)
            self.assertEqual(self.reduced[d]["errors"], [], d)

    def test_the_crank_turns_round_its_center_line_clockwise(self):
        for o in self.each():
            t = o["turn"]
            self.assertAlmostEqual(t["crankR"][0], 70, places=6)
            self.assertAlmostEqual(t["crankR"][1], 70, places=6)
            self.assertLess(t["journal"], 1e-9)            # the main journals stay on the center line
            self.assertLess(t["webTurn"], 0.02)             # both webs point at the crankpin at every angle
            self.assertGreater(t["cw"], 0)                  # clockwise on screen, as the course's other crank figures
            self.assertLess(t["mainFixed"], 1e-9)           # main bearing cap and shell stay put

    def test_the_rod_keeps_its_length_and_the_pin_goes_straight_up_and_down(self):
        for o in self.each():
            t = o["turn"]
            self.assertAlmostEqual(t["rodLen"][0], 150, places=6)
            self.assertAlmostEqual(t["rodLen"][1], 150, places=6)
            self.assertLess(t["pinY"], 1e-9)                # directly above the center line
            self.assertEqual(len(t["pinX"]), 1)              # and never along it
            self.assertLess(t["pistonOff"], 1e-9)           # the piston on the pin, straight
            self.assertEqual(t["rodX"], ["85,101|85,101"])   # rod and cap swing across the axis, never along it
            self.assertLess(t["bore"], 1e-6)                # big end and cap bores round the crankpin
            self.assertLess(t["eyeArc"], 1e-6)              # the small end round the pin

    def test_the_piston_is_moved_never_turned(self):
        for o in self.each():
            for tr in o["pistonTransforms"]:
                m = re.fullmatch(r"translate\((-?[\d.]+) (-?[\d.]+)\)", tr)
                self.assertTrue(m, tr)
                self.assertEqual(float(m[1]), 0.0, tr)      # straight up and down on screen too

    def test_stroke_is_twice_the_crank_radius(self):
        for o in self.each():
            t = o["turn"]
            self.assertAlmostEqual(t["stroke"], 140, places=6)
            self.assertEqual(t["top"], 0)                    # highest at TDC
            self.assertEqual(t["bottom"], 180)               # lowest at BDC

    def test_put_together_each_part_is_in_its_place(self):
        for o in self.each():
            t = o["turn"]
            self.assertLess(t["shells"], 1e-6)              # shells round the crankpin, in the big end
            self.assertLess(t["caps"], 1e-9)
            self.assertTrue(t["pinInPiston"])               # pin through the piston and the small end

    def test_nothing_passes_through_anything(self):
        for o in self.each():
            t, a = o["turn"], o["apart"]
            self.assertGreater(t["skirtWeb"], 5)            # piston skirt above the webs and crankpin, BDC included
            self.assertGreater(t["rodSkirt"], 5)            # the rod inside the skirt
            self.assertGreater(t["pinTop"], 5)
            self.assertTrue(t["xSep"])                       # rod and caps between the webs, clear of the main cap
            self.assertLess(a["straight"], 1e-9)            # coming apart, every part on its own line
            self.assertGreaterEqual(a["shellURod"], 0)
            self.assertGreaterEqual(a["shellUPin"], 0)
            self.assertGreaterEqual(a["shellLCap"], 0)
            self.assertGreaterEqual(a["mainShellCap"], 0)
            self.assertGreater(a["pinRod"], 0)              # the pin is out of the small end before the piston lifts

    def test_parts_come_out_in_order(self):
        for o in self.each():
            f = o["firstMoves"]
            self.assertLess(f["cap"], f["rod"])
            self.assertLess(f["rod"], f["shellU"])
            self.assertLess(f["shellU"], f["pin"])
            self.assertLess(f["pin"], f["piston"])
            self.assertLess(f["piston"], f["mainCap"])

    def test_no_jump_in_position_or_speed(self):
        for o in self.each():
            w = o["loop"]["worst"]
            self.assertLess(w["dth"], 0.121)                 # never faster than one turn in 3 s
            self.assertLess(w["ddth"], 0.001)
            self.assertLess(w["du"], 0.5)                    # drawing units a ms: no part jumps
            self.assertLess(w["ddu"], 0.005)                # nor changes speed at once (full speed is about 0.3)
            self.assertLess(w["dclose"], 0.001)
            self.assertLess(w["ddclose"], 0.00001)
            self.assertLess(o["loop"]["apartTheta"], 1e-6)  # the crankpin exactly at the top while apart
            self.assertEqual(o["loop"]["begin"]["u"], 1)     # it starts from the still picture

    def test_fully_apart_is_the_still_picture(self):
        for o in self.each():
            m = o["match"]
            self.assertTrue(m["viewBox"])
            self.assertGreater(m["ink"], 100000)
            self.assertEqual(m["big"], 0, m)
            self.assertLess(m["diff"], 0.002 * m["ink"], m)

    def test_nothing_is_cut_off(self):
        for o in self.each():
            self.assertLess(o["cut"]["cut"], 0.5, o["cut"])

    def test_the_button_pauses_and_plays(self):
        for o in self.each():
            self.assertEqual(o["button"], {"name": "Pause the moving picture", "tag": "BUTTON", "type": "button", "tab": 0})
            self.assertEqual(o["toggle"], {"before": "Pause the moving picture", "after": "Play the moving picture", "back": "Pause the moving picture", "stillWhilePaused": True})
            self.assertTrue(o["focusable"])
            self.assertEqual(o["afterLoad"]["hidden"], "true")   # the drawing stays decorative
            self.assertTrue(o["sameSize"])                        # the page does not move when it starts

    def test_it_stops_out_of_view(self):
        for o in self.each():
            self.assertTrue(o["runningInView"])
            self.assertFalse(o["runningOutOfView"])
            self.assertTrue(o["runningBack"])

    def test_reduced_motion_shows_the_still_picture(self):
        for d in COURSES:
            r = self.reduced[d]
            self.assertTrue(r["reduced"])
            self.assertEqual(r["button"]["name"], "Play the moving picture")
            self.assertEqual(r["afterLoad"]["box"], "104 8 300 664")

    def test_a_frame_is_light(self):
        for o in self.each():
            self.assertLess(o["frameMs"], 4, o["frameMs"])


if __name__ == "__main__":
    unittest.main()
