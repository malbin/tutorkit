"""Names practice (METHOD.md section 14), used the way a learner would: builds the lesson pages into a temporary folder
and plays every practice set on them in a headless browser, at phone and desktop width. practice_driver.js does the
tapping and judges from the practice data; this file serves the pages and checks the reports.

Needs Edge, Chrome or Chromium on this machine (or its path in PRACTICE_BROWSER); without one the tests are skipped.
Nothing is fetched from the internet, and the page's random order is seeded, so a failure repeats. PRACTICE_SEED sets the
first seed (20 when it is not set), to play the same pages in another random order.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import build_site
import study

SIZES = {"phone": (375, 812), "desktop": (1280, 800)}
TIMEOUT = 240
SEED = int(os.environ.get("PRACTICE_SEED", "20"))
DRIVER = Path(__file__).with_name("practice_driver.js")

# Runs first in the page: a seeded random order, a record of every error, and enough of a Markdown reader to place the
# figures under their headings (the real one comes from the internet).
PRELUDE = r"""<script>
window.PRACTICE_RUN = %s; window.PRACTICE_ERRORS = [];
// "ResizeObserver loop ..." only says that a figure fitted its labels one frame later; nothing failed.
addEventListener("error", e => { if (!/^ResizeObserver loop/.test(e.message)) PRACTICE_ERRORS.push(String(e.message || e.type)); });
addEventListener("unhandledrejection", e => PRACTICE_ERRORS.push("promise: " + e.reason));
console.error = (...a) => PRACTICE_ERRORS.push(a.join(" "));
let seed = PRACTICE_RUN.seed;
Math.random = () => { seed = seed * 48271 %% 2147483647; return seed / 2147483647; };
window.marked = { parse: md => md.split(/\n\s*\n|\n(?=#)/).map(p => p.trim()).filter(Boolean).map(p => {
  const h = p.match(/^(#{1,6}) (.*)/), e = document.createElement(h ? "h" + h[1].length : "p"); e.textContent = h ? h[2] : p; return e.outerHTML; }).join("") };
</script>
"""
# Shows all pages at once, each in a frame of the wanted size (a browser window cannot be as narrow as a phone) and under
# its own host name, so that the browser gives each one its own process and they run side by side.
FRAME = '<iframe src="http://p{n}.localhost:{port}/page/{n}" width="{width}" height="{height}" style="border:0"></iframe>'


def find_browser():
    named = os.environ.get("PRACTICE_BROWSER")
    if named:
        return named if Path(named).is_file() else None
    on_path = filter(None, map(shutil.which, ("msedge", "microsoft-edge", "google-chrome", "chrome", "chromium", "chromium-browser")))
    places = [Path(os.environ[v]) / p for v in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if os.environ.get(v)
              for p in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe")]
    places += [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"), Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")]
    return next(on_path, None) or next((str(p) for p in places if p.is_file()), None)


BROWSER = find_browser()


def practice_sets(page):
    """[(figure id, index, practice data)] on a built page."""
    data = json.loads(re.search(r'id="lesson-data">(.*?)</script>', page, re.S).group(1))
    return [(f["id"], i, p) for f in data["figures"] for i, p in enumerate(f.get("practice") or [])]


def build_pages(folder):
    """{(domain, lesson): page} for every lesson page that has a names practice."""
    built = {(d, p.stem): p.read_text(encoding="utf-8") for d in study.domains() for p in build_site.build(d, Path(folder) / d)}
    return {k: page for k, page in built.items() if practice_sets(page)}


def prepared(page, run):
    page = re.sub(r"<link [^>]*https?://[^>]*>", "", page).replace(f'<script src="{build_site.MARKED}"></script>', "")
    page = page.replace("<head>", "<head>\n" + PRELUDE % json.dumps(run), 1)
    return page.replace("</body>", f"<script>{DRIVER.read_text(encoding='utf-8')}</script>\n</body>", 1)


def play(pages, sizes=tuple(SIZES)):
    """Plays every practice on every page at every size; returns {(domain, lesson, size): report}."""
    keys = [(*key, size) for key in pages for size in sizes]
    served, reports, finished = {}, {}, threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body=b""):
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            page = served.get(self.path)
            self.reply(200 if page else 404, (page or "").encode("utf-8"))

        def do_POST(self):
            report = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.reply(200)
            reports[keys[int(self.path.rsplit("/", 1)[1])]] = report
            if len(reports) == len(keys):
                finished.set()

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    frames = []
    for n, (domain, lesson, size) in enumerate(keys):
        width, height = SIZES[size]
        served[f"/page/{n}"] = prepared(pages[domain, lesson], {"send": f"/report/{n}", "width": width, "seed": SEED + n})
        frames.append(FRAME.format(n=n, port=server.server_port, width=width, height=height))
    served["/"] = f'<!doctype html><meta charset="utf-8"><body style="margin:0">{"".join(frames)}'
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        flags = ["--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                 "--disable-sync", "--disable-background-networking", "--disable-component-update", "--window-size=3400,2500",
                 "--host-resolver-rules=MAP *.localhost 127.0.0.1, MAP * ~NOTFOUND, EXCLUDE 127.0.0.1", f"--user-data-dir={profile}"]
        browser = subprocess.Popen([BROWSER, *flags, f"http://127.0.0.1:{server.server_port}/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if not finished.wait(TIMEOUT):
                raise AssertionError(f"no report within {TIMEOUT} s from: {', '.join(' '.join(k) for k in keys if k not in reports)}")
        finally:
            if sys.platform == "win32":      # with its helper processes, by the number of the one started here
                subprocess.run(["taskkill", "/PID", str(browser.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                browser.terminate()
            browser.wait(20)
            server.shutdown()
            server.server_close()
    return reports


def problems(reports, check):
    return [f"{' '.join(key)}, {s['figure']} set {s['set']}: {p['text']}"
            for key, r in reports.items() for s in r["sets"] for p in s["problems"] if p["check"] == check]


@unittest.skipUnless(BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class NamesPractice(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as t:
            cls.pages = build_pages(t)
        if not cls.pages:
            raise unittest.SkipTest("no lesson has a names practice")
        cls.reports = play(cls.pages)

    def assert_none(self, found):
        self.assertFalse(found, "\n" + "\n".join(found))

    def test_every_set_was_played(self):
        for key, r in self.reports.items():
            self.assertEqual([(s["figure"], s["set"]) for s in r["sets"]], [(f, i) for f, i, _ in practice_sets(self.pages[key[:2]])], key)
            self.assertEqual(r["width"], SIZES[key[2]][0], "the page did not get the width it was meant to have")
            for s in r["sets"]:
                for what in ("labels", "taps", "misses", "looks", "names", "runs", "leaves"):
                    self.assertTrue(s["counts"].get(what), f"{key} {s['figure']}: nothing was checked under {what}")

    def test_taps_are_judged_and_named_correctly(self):
        self.assert_none(problems(self.reports, "tap"))

    def test_only_the_pieces_a_name_covers_are_marked(self):
        self.assert_none(problems(self.reports, "marks"))

    def test_a_name_cannot_be_read_while_it_is_asked(self):
        self.assert_none(problems(self.reports, "hidden"))

    def test_names_in_meet_are_large_enough(self):
        self.assert_none(problems(self.reports, "size"))

    def test_a_name_tapped_in_meet_lights_up_on_screen(self):
        self.assert_none(problems(self.reports, "lit"))

    def test_names_are_hidden_at_the_start_unless_asked_for(self):
        self.assert_none(problems(self.reports, "start"))

    def test_a_miss_says_what_the_part_is(self):
        self.assert_none(problems(self.reports, "teach"))

    def test_every_set_can_be_finished(self):
        self.assert_none(problems(self.reports, "finish"))

    def test_leaving_restores_the_figure(self):
        self.assert_none(problems(self.reports, "leave"))

    def test_a_playing_figure_stands_still_during_practice(self):
        self.assert_none(problems(self.reports, "still"))

    def test_no_errors_on_the_page(self):
        self.assert_none([f"{' '.join(k)}: {e}" for k, r in self.reports.items() for e in r["errors"]] + problems(self.reports, "errors"))

    # The checks themselves: put back mistakes that were once made, in a copy of the pages, and see each caught.
    def assert_caught(self, check, good, mistake):
        pages = {k: p.replace(good, mistake) for k, p in self.pages.items()}
        if pages == self.pages:
            self.skipTest(f"names-practice.js no longer has this line, so write the mistake anew: {good}")
        self.assertTrue(any(problems(play({k: p}, ["desktop"]), check) for k, p in pages.items()), "the mistake was not noticed")

    def test_checks_catch_marking_more_than_the_part(self):
        self.assert_caught("marks", "const mark = q.it.any ? goal.filter(x => no.has(x)) : q.it.mark;", "const mark = set.points ? goal.filter(x => no.has(x)) : q.it.mark;")

    def test_checks_catch_the_answer_above_the_question(self):
        self.assert_caught("hidden", "const i = queue.findIndex(x => ok(x.it));", "const i = 0;")

    def test_checks_catch_the_next_answer_inside_the_confirmation(self):
        self.assert_caught("hidden", "safe = it => other(it) && !says(o.first.note, it)", "safe = other")

    def test_checks_catch_a_figure_that_plays_on(self):
        self.assert_caught("still", 'host.dispatchEvent(new CustomEvent("np-start"));', "")

    def test_checks_catch_a_plural_of_the_name_asked(self):
        self.assert_caught("hidden", "(?:e?s)?", "")

    def test_checks_catch_an_untrue_reply_beside_the_parts(self):
        self.assert_caught("tap", "That is not one of the numbered parts.", "There is no part there.")

    def test_checks_catch_a_practice_inside_a_closed_box(self):
        self.assert_caught("finish", "if (fold) fold.open = true;", "")

    def test_checks_catch_a_missing_closing_line(self):
        self.assert_caught("finish", '"You have named all of them.", set.closing || ""', '"You have named all of them.", set.groups.length > 1 && set.closing || ""')


if __name__ == "__main__":
    unittest.main()
