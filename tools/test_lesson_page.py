"""Tests for tools/lesson_page.py: each check fails on Lesson 1's page broken in one way and passes on the page as it is;
a scaffold from `new` passes for every lesson; the shared stylesheet checks; build_site keeps a failed lesson's old files."""
import contextlib
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site  # noqa: E402
import lesson_page as LP  # noqa: E402
import study  # noqa: E402
import test_practice  # noqa: E402

DOMAIN = "engine-mechanics"


class L01Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.les = LP.Lesson(DOMAIN, "L01")
        cls.src = LP.page_path(cls.les).read_text(encoding="utf-8")

    def check(self, old=None, new=None):
        src = self.src
        if old is not None:
            self.assertIn(old, src)
            src = src.replace(old, new, 1)
        return LP.check_page(self.les, src)

    def fails(self, old, new, *words):
        msgs = " ".join(m for _, m in self.check(old, new).fails)
        self.assertTrue(msgs, f"no failure after replacing {old!r}")
        for w in words:
            self.assertIn(w, msgs)
        return msgs

    def test_page_as_it_is_passes(self):
        rep = self.check()
        self.assertEqual(rep.fails, [])
        self.assertEqual(rep.devs, [])
        self.assertRegex(rep.lines()[-1], r"^L01: 0 failures, 0 deviations, \d+ warnings$")

    # the words
    def test_dropped_sentence(self):
        self.fails("Both valves are closed and the piston rises. ", "", "missing from the page", "both valves are closed")

    def test_changed_sentence(self):
        self.fails("gets very hot", "gets hot", "changed", "gets hot")

    def test_doubled_sentence(self):
        s = "Both valves are closed and the piston rises."
        self.fails(s, s + " " + s, "2 times")

    def test_added_sentence(self):
        self.fails("gets very hot.", "gets very hot. The cam is green.", "not in the lesson", "the cam is green")

    def test_negation_counts(self):
        self.fails("it does not tilt", "it does tilt", "changed")

    def test_qualifiers_count(self):
        self.fails("typically about", "about", "changed")
        self.fails("about 12–24:1", "12–24:1", "changed")

    def test_numbers_count(self):
        self.fails("12–24:1", "12–22:1", "changed")

    def test_hidden_text(self):
        hidden = max(self.les.hidden, key=len)
        self.fails("gets very hot.", "gets very hot. " + hidden, "hidden from learners")

    # figures, notes, links
    def test_figure_missing(self):
        self.fails('<figure-slot id="strokes"></figure-slot>', "", "'strokes' is not placed")

    def test_figure_repeated(self):
        slot = '<figure-slot id="strokes"></figure-slot>'
        self.fails(slot, slot + slot, "placed 2 times")

    def test_figure_unknown(self):
        slot = '<figure-slot id="strokes"></figure-slot>'
        self.fails(slot, slot + '<figure-slot id="nope"></figure-slot>', "not a figure of this lesson")

    def test_broken_footnote(self):
        self.fails('href="#note-1"', 'href="#note-99"', "points to no note")

    def test_broken_anchor(self):
        self.fails('<h3 id="strokes4">', '<h3 id="strokes4"><a href="#nowhere"></a>', "'#nowhere', which is not on the page")

    # structure
    def test_parts_out_of_order(self):
        src = self.src.replace('data-covers="Core definitions"', 'data-covers="X"').replace(
            'data-covers="Core mechanism"', 'data-covers="Core definitions"').replace('data-covers="X"', 'data-covers="Core mechanism"')
        msgs = " ".join(m for _, m in LP.check_page(self.les, src).fails)
        self.assertIn("covers", msgs)

    def test_part_numbers(self):
        self.fails('data-part="2"', 'data-part="3"', "part 2 is numbered")

    def test_script(self):
        self.fails("gets very hot.", "gets very hot.<script>x()</script>", "a script in the page")

    def test_skipped_heading(self):
        self.fails('<h3 id="strokes4">The four strokes</h3>', '<h4 id="strokes4">The four strokes</h4>', "skips a level")

    def test_caution_restyled(self):
        self.fails('<aside class="box caution">', '<aside class="box caution" style="border-color: #000" data-why="darker">', "caution")

    def test_red_used_elsewhere(self):
        self.fails('<aside class="box shop">', '<aside class="box shop" style="color: var(--red)" data-why="urgent">', "red")

    def test_page_colour_contrast(self):
        style = '<style data-why="a quiet label">.quiet { color: #777777; background: #888888; }</style>\n'
        self.fails('<section id="start"', style + '<section id="start"', "4.5:1")

    def test_deviation_with_reason_is_listed_not_failed(self):
        rep = self.check('<aside class="box shop">', '<aside class="box shop" style="margin-top: 0" data-why="sits under the list it explains">')
        self.assertEqual(rep.fails, [])
        self.assertTrue(any("sits under the list" in m for _, m in rep.devs))
        self.assertIn("1 deviations", rep.lines()[-1])

    def test_deviation_reason_on_ancestor(self):
        rep = self.check('<aside class="box shop">', '<aside class="box shop" data-why="the box sits in a list"><span class="odd"></span>')
        self.assertEqual(rep.fails, [])

    def test_deviation_without_reason_fails(self):
        self.fails('<aside class="box shop">', '<aside class="box shop" style="margin-top: 0">', "data-why")

    def test_page_style_block(self):
        style = '<style data-why="one tight list">.tight li { margin: 0; }</style>\n'
        rep = self.check('<section id="start"', style + '<section id="start"')
        self.assertEqual(rep.fails, [])
        self.assertTrue(rep.devs)
        self.fails('<section id="start"', style.replace(' data-why="one tight list"', "") + '<section id="start"', "data-why")
        self.fails('<section id="start"', style + style + '<section id="start"', "style")

    def test_build_removes_reasons(self):
        src = self.src.replace('<aside class="box shop">', '<aside class="box shop" style="margin-top: 0" data-why="a reason">', 1)
        out = LP.build_page(DOMAIN, "L01", src=src, les=self.les)
        self.assertNotIn("data-why", out)
        self.assertIn("margin-top: 0", out)

    def test_build_refuses_failing_page(self):
        with self.assertRaises(LP.PageError):
            LP.build_page(DOMAIN, "L01", src=self.src.replace("gets very hot", "gets hot", 1), les=self.les)


class Compose(unittest.TestCase):
    """What the build adds round a hand-laid page."""

    @classmethod
    def setUpClass(cls):
        cls.les = LP.Lesson(DOMAIN, "L01")

    def compose(self, body, figures=()):
        root = LP.parse(f'<section id="p1" data-part="1" data-covers="Orientation"><h2>Part one</h2>{body}</section>')
        return LP.compose(root, list(figures), {}, self.les.numbers, "L01")[0]

    def test_neighbouring_figures_with_one_fold_share_a_closed_box(self):
        figs = [{"id": "a", "title": "A", "fold": "Photos"}, {"id": "b", "title": "Photos", "fold": "Photos"}, {"id": "c", "title": "C"},
                {"id": "d", "title": "D", "fold": "Photos"}]
        out = self.compose('<figure-slot id="a"></figure-slot>\n<figure-slot id="b"></figure-slot>\n<figure-slot id="c"></figure-slot>'
                           '<p>Text.</p><figure-slot id="d"></figure-slot>', figs)
        self.assertEqual(out.count('<details class="fig-fold"><summary>Photos</summary>'), 2)
        first = out.split('<details class="fig-fold">')[1].split("</details>")[0]
        self.assertIn('data-figure="a"', first)
        self.assertIn('data-figure="b"', first)
        self.assertNotIn('data-figure="c"', first)
        self.assertIn('class="fig-block vf-dup" aria-label="Photos"', first)
        self.assertNotIn("data-fold", out)
        self.assertNotIn("data-part", out)

    def test_example_keeps_text_written_between_steps(self):
        out = self.compose('<article class="ex worked"><h3>Q</h3><p class="ask">Ask?</p>'
                           '<details class="step"><summary>One</summary><p>1</p></details>\n<details class="step"><summary>Two</summary><p>2</p></details>'
                           '<h4>Between</h4><p>Middle.</p><details class="step"><summary>Three</summary><p>3</p></details>'
                           '<details class="keep"><summary>The idea to keep</summary><p>K</p></details></article>')
        order = [out.index(w) for w in ("Ask?", ">One<", ">Two<", "Between", "Middle.", ">Three<", "The idea to keep")]
        self.assertEqual(order, sorted(order))
        self.assertEqual(out.count('<div class="steps">'), 2)

    def test_stop_buttons_are_tutor_buttons(self):
        page = LP.build_page(DOMAIN, "L01", les=self.les)
        self.assertIn('class="tutor-btn" aria-label="Copy a message for your tutor about part 1"', page)
        self.assertIn('aria-label="Copy a message for your tutor about part 5 and the end-of-lesson questions"', page)
        self.assertIn('<a href="index.html">', LP.build_page(DOMAIN, "L01", links=True, les=self.les))

    def test_page_script_and_styles_for_long_lessons(self):
        css, js = (LP.KIT / "lesson.css").read_text(encoding="utf-8"), (LP.KIT / "lesson.js").read_text(encoding="utf-8")
        self.assertIn(".rail.compact:not(:focus-within) li:not(.cur) > ul { display: none; }", css)   # keyboard reaches every entry
        self.assertIn("scrollbar-width: thin", css)
        self.assertIn(".seq > li > :first-child { margin-top: 0; }", css)
        self.assertIn(".table.more:not(.end)", css)
        self.assertIn(".table th, .table td { padding: var(--s1) var(--s2); }", css)
        self.assertIn("t.tabIndex = 0", js)
        self.assertIn('closest("details:not([open])")', js)


class Scaffolds(unittest.TestCase):
    def test_new_then_check_passes_for_every_lesson(self):
        folder, course = study.load_course(DOMAIN)
        with tempfile.TemporaryDirectory() as tmp:
            for l in course["lessons"]:
                les = LP.Lesson(DOMAIN, l["id"])
                path = Path(tmp) / f"{l['id']}.html"
                path.write_text(LP.new_page(les), encoding="utf-8")
                rep = LP.check_page(les, path.read_text(encoding="utf-8"))
                self.assertEqual(rep.fails, [], l["id"])

    def test_new_refuses_to_overwrite(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(LP.main(["new", "L01"]), 1)
        self.assertIn("never overwrites", err.getvalue())


class SharedSheet(unittest.TestCase):
    """The checks of tools/page/lesson.css against design/foundations.md, run on a copy."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.kit = Path(self.tmp) / "page"
        shutil.copytree(LP.KIT, self.kit)
        patcher = mock.patch.object(LP, "KIT", self.kit)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(shutil.rmtree, self.tmp)

    def edit(self, old, new, name="lesson.css"):
        p = self.kit / name
        text = p.read_text(encoding="utf-8")
        self.assertIn(old, text)
        p.write_text(text.replace(old, new, 1), encoding="utf-8")

    def fails(self):
        rep = LP.Report("lesson.css")
        LP.sheet(rep)
        LP.guide_cover(rep)
        return " ".join(m for _, m in rep.fails)

    def test_sheet_as_it_is_passes(self):
        self.assertEqual(self.fails(), "")

    def test_raw_values_below_tokens(self):
        self.edit("#lesson sub { font-size: var(--t-small);", "#lesson sub { font-size: 13px;")
        self.assertIn("raw value", self.fails())

    def test_raw_colour_below_tokens(self):
        self.edit("#lesson sub { font-size: var(--t-small);", "#lesson sub { color: #123456; font-size: var(--t-small);")
        self.assertIn("raw value", self.fails())

    def test_low_contrast_token(self):
        light, *_ = LP.tokens()
        self.edit(f"--muted: {light['--muted']};", "--muted: #b0b0b0;")
        msgs = self.fails()
        self.assertIn("contrast, light", msgs)
        self.assertIn("--muted", msgs)

    def test_foundations_values(self):
        self.edit("--s5: 24px;", "--s5: 20px;")
        self.assertIn("--s5", self.fails())

    def test_class_missing_from_guide(self):
        self.edit("/* ===== end of tokens ===== */", "/* ===== end of tokens ===== */\n.unshown { color: var(--ink); }")
        self.assertIn("'unshown'", self.fails())

    def test_component_missing_from_guide(self):
        self.edit('<ol class="seq">', '<ol class="steps-x">', "guide.html")
        self.assertIn("seq", self.fails())


class SiteBuild(unittest.TestCase):
    """build_site.py with a hand-laid page that fails: the old files stay, the reason goes to stderr, the exit code is not 0."""

    def test_failed_page_keeps_old_files(self):
        with tempfile.TemporaryDirectory() as out:
            old = Path(out) / "L01.html"
            old.write_text("old page", encoding="utf-8")
            failed, err = [], io.StringIO()
            with mock.patch.object(LP, "build_page", side_effect=LP.PageError("L01: FAIL line 3: a script in the page")), \
                    contextlib.redirect_stderr(err):
                build_site.build(DOMAIN, out, only="L01", failed=failed)
            self.assertEqual(old.read_text(encoding="utf-8"), "old page")
            self.assertEqual(failed, ["L01"])
            self.assertIn("a script in the page", err.getvalue())
            self.assertEqual([p for p in os.listdir(out) if p.startswith(".")], [])

    def test_full_build_writes_style_guide_and_survives_its_failure(self):
        with tempfile.TemporaryDirectory() as out, \
                mock.patch.object(build_site, "lesson_page", return_value="<p>lesson</p>"), \
                mock.patch.object(build_site, "practice_page", return_value="<p>practice</p>"), \
                mock.patch.object(LP, "build_page", return_value="<!doctype html>hand"):
            with mock.patch.object(LP, "guide_html", return_value="<!doctype html>guide"):
                build_site.build(DOMAIN, out)
            self.assertEqual((Path(out) / build_site.STYLE_GUIDE).read_text(encoding="utf-8"), "<!doctype html>guide")
            failed, err = [], io.StringIO()
            with mock.patch.object(LP, "guide_html", side_effect=RuntimeError("no figure")), contextlib.redirect_stderr(err):
                build_site.build(DOMAIN, out, failed=failed)
            self.assertEqual(failed, ["style-guide"])
            self.assertIn("no figure", err.getvalue())
            self.assertEqual((Path(out) / build_site.STYLE_GUIDE).read_text(encoding="utf-8"), "<!doctype html>guide")
            self.assertTrue((Path(out) / "L02.html").is_file())

    def test_main_exits_non_zero(self):
        with tempfile.TemporaryDirectory() as out, \
                mock.patch.object(LP, "build_page", side_effect=LP.PageError("broken")), \
                mock.patch.object(sys, "argv", ["build_site.py", "--domain", DOMAIN, "--lesson", "L01", "--out", out]), \
                contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaises(SystemExit) as e:
            build_site.main()
        self.assertEqual(e.exception.code, 1)

    def test_hand_page_is_built(self):
        with tempfile.TemporaryDirectory() as out:
            with mock.patch.object(LP, "build_page", return_value="<!doctype html>hand") as built:
                build_site.build(DOMAIN, out, only="L01")
            built.assert_called_once()
            self.assertEqual((Path(out) / "L01.html").read_text(encoding="utf-8"), "<!doctype html>hand")

    def test_atomic_write_keeps_old_file_on_error(self):
        with tempfile.TemporaryDirectory() as out:
            p = Path(out) / "x.html"
            p.write_text("old", encoding="utf-8")
            with self.assertRaises(TypeError):
                LP.write_atomic(p, 42)
            self.assertEqual(p.read_text(encoding="utf-8"), "old")
            self.assertEqual(os.listdir(out), ["x.html"])

    def test_written_file_gets_normal_mode(self):
        with tempfile.TemporaryDirectory() as out:
            p = Path(out) / "x.html"
            with mock.patch.object(build_site.os, "chmod", wraps=os.chmod) as chmod:
                build_site.write_atomic(p, "page")
            umask = os.umask(0)
            os.umask(umask)
            self.assertEqual(chmod.call_args[0][1], 0o666 & ~umask)
            self.assertEqual(p.read_text(encoding="utf-8"), "page")
            if os.name == "posix":
                self.assertEqual(p.stat().st_mode & 0o777, 0o666 & ~umask)

    def test_build_site_write_keeps_old_file_on_error(self):
        with tempfile.TemporaryDirectory() as out:
            p = Path(out) / "x.html"
            p.write_text("old", encoding="utf-8")
            with mock.patch.object(build_site.os, "replace", side_effect=OSError("disk full")), self.assertRaises(OSError):
                build_site.write_atomic(p, "new")
            self.assertEqual(p.read_text(encoding="utf-8"), "old")
            self.assertEqual(os.listdir(out), ["x.html"])


@unittest.skipUnless(test_practice.BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class InTheBrowser(unittest.TestCase):
    """What the built page does with its figures, in a headless browser."""
    PROBE = """<script>(() => {
      const art = document.getElementById("lesson"), out = { first: window.vfAutoplay };
      const tip = art.querySelector('[data-figure="valve-train"] .fig-tip'), c = (e, p) => getComputedStyle(e)[p];
      tip.hidden = false; tip.innerHTML = "<strong>rocker arm</strong><span>What it does.</span>";
      out.tips = ["light", "dark"].map(t => { document.documentElement.dataset.theme = t;
        return [c(tip, "backgroundColor"), c(tip.firstChild, "color"), c(tip.lastChild, "color")]; });
      // with the figures after it gone, the next thing the reader does with the figure is the practice task in the next part
      const figs = [...art.querySelectorAll(".fig-block")], at = figs.findIndex(f => f.querySelector('[data-figure="cycle720"]'));
      figs.slice(at + 1).forEach(f => (f.closest(".fig-fold") || f).remove());
      out.second = autoplayFigures(art, data.blockPhrases);
      const pre = document.createElement("pre"); pre.id = "dump"; pre.textContent = JSON.stringify(out); document.body.append(pre);
    })();</script>"""

    @classmethod
    def setUpClass(cls):
        page = LP.build_page(DOMAIN, "L01")
        at = page.rindex("</body>")
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            path = Path(t) / "page.html"
            path.write_text(page[:at] + cls.PROBE + page[at:], encoding="utf-8")
            dom = subprocess.run([test_practice.BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                  "--host-resolver-rules=MAP * ~NOTFOUND", f"--user-data-dir={Path(t) / 'profile'}",
                                  "--virtual-time-budget=10000", "--dump-dom", path.as_uri()],
                                 capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
        m = re.search(r'<pre id="dump">(.*?)</pre>', dom, re.S)
        if not m:
            raise AssertionError("the page did not finish: " + dom[-300:])
        cls.r = json.loads(html.unescape(m[1]))

    def test_playable_figures_start_by_themselves(self):
        self.assertEqual({f["id"]: f["autoplay"] for f in self.r["first"]}, {"valve-train": True, "cycle720": True})

    def test_a_figure_the_next_practice_task_uses_does_not(self):
        d = {f["id"]: f for f in self.r["second"]}
        self.assertTrue(d["valve-train"]["autoplay"])
        self.assertFalse(d["cycle720"]["autoplay"])
        self.assertIn("practice task", d["cycle720"]["why"])

    def test_the_heading_of_a_figure_pop_up_can_be_read(self):
        for back, heading, text in self.r["tips"]:
            self.assertNotEqual(heading, back)
            self.assertEqual(heading, text)


if __name__ == "__main__":
    unittest.main()
