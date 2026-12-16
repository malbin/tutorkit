"""The tutor messages on lesson pages, the course index (getting started, placeholders) and the About page (build_site).

Every tutor button opens one dialog that offers two messages: a short one for Claude Code, with no commands, and a fuller one
for a chat app, which points at the public repository and TUTOR.md; the repository URL is set in one place. The browser test
clicks every tutor button on each built lesson page and switches between the two (skipped without a browser).
"""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_site
import study
from test_lesson_numbers import MARKED
from test_practice import BROWSER, prepared

ROOT = Path(__file__).resolve().parent.parent


class Static(unittest.TestCase):
    def test_no_commands_in_the_page_script(self):
        js = build_site.PAGE_JS.lower()
        for word in ("python", "study.py", "tools/"):
            self.assertNotIn(word, js)

    def test_the_builder_frames_no_particular_job(self):
        """Text the builder writes itself says nothing of one particular engine job; the course's own wording comes from its files."""
        src = (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8").lower()
        for word in ("rebuild", "backhoe", "supervising mechanic"):
            self.assertNotIn(word, src)

    def test_repo_url_is_set_once(self):
        src = (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8")
        self.assertEqual(src.count(build_site.REPO_URL), 1, "the repository URL should be written only in REPO_URL")
        self.assertTrue(build_site.REPO_URL.startswith("https://"))

    def test_tutor_md_exists_and_is_subject_neutral(self):
        text = (ROOT / "TUTOR.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.splitlines()), 70)
        for d in study.domains():
            title = study.load_course(d)[1]["title"]
            self.assertNotIn(title.lower(), text.lower())
            self.assertNotIn(d, text)
        for must in ("METHOD.md", "courses/<domain>/lessons/<id>.md", "courses/<domain>/assessments/<id>.json", "progress summary"):
            self.assertIn(must, text)


class BuiltPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.built = {d: build_site.build(d, Path(cls.tmp.name) / d) for d in study.domains()}   # build() writes into the folder it is given

    def test_lesson_data_names_the_files_and_the_repo(self):
        for d, paths in self.built.items():
            for p in paths:
                page = p.read_text(encoding="utf-8")
                data = json.loads(page.split('id="lesson-data">')[1].split("</script>")[0])
                with self.subTest(page=p.name):
                    self.assertEqual(data["repoUrl"], build_site.REPO_URL)
                    self.assertTrue((ROOT / data["lessonPath"]).is_file(), data["lessonPath"])
                    self.assertTrue((ROOT / data["bankPath"]).is_file(), data["bankPath"])
                    dialog = page.split('<div class="dialog" id="tutor"')[1].split("</div>\n")[0]
                    self.assertIn('<input type="radio" name="tutor-kind" value="code" checked> Claude Code (keeps your progress)</label>', dialog)
                    self.assertIn('<input type="radio" name="tutor-kind" value="chat"> ChatGPT or another chat app</label>', dialog)
                    for gone in ("chat-app-btn", "No access to the files", "Continue with a tutor", "You have just read"):
                        self.assertNotIn(gone, page)
                    self.assertNotIn("python", re.sub(r"<script\b.*?</script>", "", page, flags=re.S).lower().replace("python.org", ""))

    def test_index_has_the_blurb_steps_and_repo_link(self):
        for d in self.built:
            index = (Path(self.tmp.name) / d / "index.html").read_text(encoding="utf-8")
            title = study.load_course(d)[1]["title"]
            with self.subTest(domain=d):
                self.assertIn(f'{title} is a course built with <a href="{build_site.REPO_URL}">tutorkit</a>, an open tool that pairs you with an AI tutor.', index)
                self.assertIn("then the tutor asks you questions about it.", index)
                self.assertIn(f"<code>/teach {d}</code>", index)
                self.assertGreaterEqual(index.count(f'href="{build_site.REPO_URL}"'), 2)
                start = index.split('<section class="start"')[1].split("</section>")[0]
                # two ways to study, the chat app first; then the six Claude Code steps
                self.assertLess(start.index("<h3>Try it now in a chat app</h3>"), start.index("<h3>For a tutor that remembers your progress</h3>"))
                self.assertLess(start.index("<h3>For a tutor that remembers your progress</h3>"), start.index('<ol class="steps">'))
                for words in ("Nothing to install.", '"ChatGPT or another chat app"', "does not keep a record between conversations", "Use Claude Code with a copy of the course."):
                    self.assertIn(words, start)
                steps = re.search(r'<ol class="steps">(.*?)</ol>', index, re.S).group(1)
                self.assertEqual(steps.count("<li>"), 6)
                for link in ("https://code.claude.com/docs/en/quickstart", "https://claude.com/download", "https://www.python.org/downloads/"):
                    self.assertIn(f'href="{link}"', steps)
                # one sentence on how the lessons were made, with the About page
                self.assertIn(f'{build_site.made_with_ai(study.load_course(d)[1])} <a href="about.html">About this course</a>', index)
                self.assertIn("no human expert has reviewed them", index)
                # cut: the tool label, the bare repository link, the id map
                for gone in ("A tutorkit course", f">{build_site.REPO_URL.split('://')[-1]}</a>", "For maintainers", "<code>L01</code>"):
                    self.assertNotIn(gone, index)

    def test_no_chips_or_bookkeeping_on_any_page(self):
        for d in self.built:
            folder = Path(self.tmp.name) / d
            for p in sorted(folder.glob("*.html")):
                page = p.read_text(encoding="utf-8")
                shown = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", "", page, flags=re.S)
                with self.subTest(page=f"{d}/{p.name}"):
                    self.assertNotIn('class="chip', page)
                    self.assertNotIn("fig-status", page)
                    self.assertNotIn("figureStatus", page)
                    for gone in ("validated", "Validated", "Review candidate", "Target depth", "For maintainers", "Generated from", "figure set",
                                 "lesson id", "Terms ", "No page yet"):
                        self.assertNotIn(gone, shown)
                    if p.name in ("index.html", "about.html") or p.name.endswith("-practice.html"):
                        continue
                    self.assertRegex(shown, r'<p class="(?:duration">About \d+ minutes</p>|meta">About \d+ minutes)')   # generated or hand-laid
                    self.assertIn(build_site.MANUAL, shown)
                    md = json.loads(page.split('id="lesson-data">')[1].split("</script>")[0]).get("markdown")
                    for label in ("**Duration:**", "**Prerequisite lessons:**", "**Leads to:**", "**Where it connects:**", "**Curriculum status:**"):
                        if md is None:                        # a hand-laid page carries no Markdown: look at what it shows
                            self.assertNotIn(label.strip("*"), shown, label)
                        else:
                            self.assertFalse([l for l in md.split("\n") if l.startswith(label)], label)

    def test_about_page(self):
        for d in self.built:
            folder = Path(self.tmp.name) / d
            about = (folder / "about.html").read_text(encoding="utf-8")
            with self.subTest(domain=d):
                self.assertIn("<h1>About this course</h1>", about)
                for words in ("written by AI from the sources listed at its end", "a separate AI reviewer, one that did not write it",
                              "in up to three rounds", "<strong>No human expert has reviewed these lessons.</strong>", "may contain mistakes",
                              build_site.MANUAL, "one question at a time", "does not give you an answer before you have tried",
                              "CC BY-SA 4.0", "MIT licence", f'<a href="{build_site.REPO_URL}">'):
                    self.assertIn(words, about)
                if (study.load_course(d)[0] / "visuals" / "photos" / "CREDITS.md").exists():
                    self.assertIn(f"<code>courses/{d}/visuals/photos/CREDITS.md</code>", about)
                for p in folder.glob("*.html"):
                    if p.name != "about.html":
                        self.assertIn('href="about.html"', p.read_text(encoding="utf-8"), p.name)

    def test_the_page_body_is_inside_body(self):
        for d in self.built:
            for p in sorted((Path(self.tmp.name) / d).glob("*.html")):
                page = p.read_text(encoding="utf-8")
                with self.subTest(page=f"{d}/{p.name}"):
                    head = page.split("</head>")[0]
                    self.assertNotIn('<div class="page', head)
                    self.assertRegex(page.split("<body>")[1], r'^\s*<div class="(?:page|shell)[" ]')

    def test_relative_links_resolve(self):
        """The index and the lesson pages sit side by side in the folder build() was given, so their relative links resolve there."""
        for d, paths in self.built.items():
            folder = Path(self.tmp.name) / d
            for p in [folder / "index.html", *paths]:
                hrefs = re.findall(r'href="([^"#:]+)(?:#[^"]*)?"', p.read_text(encoding="utf-8"))
                with self.subTest(page=f"{d}/{p.name}"):
                    for h in hrefs:
                        self.assertTrue((folder / h).is_file(), h)
                    if p.name == "index.html":
                        self.assertTrue({q.name for q in paths} <= set(hrefs), "the index links to every lesson page")
                    else:
                        self.assertIn("index.html", hrefs)
                    self.assertIn("about.html", hrefs)

    def test_a_lesson_built_on_its_own_has_no_link_that_leads_nowhere(self):
        """--bare --lesson writes the lesson (and its practice page) alone: no index or About page beside it, so no link to them,
        and the footer says in one sentence what the About page would. Built into a folder that has them, the links stay."""
        for d in self.built:
            course = study.load_course(d)[1]
            for l in [l for l in course["lessons"] if l["status"] in study.READY][:3]:
                with tempfile.TemporaryDirectory() as t, self.subTest(lesson=l["id"]):
                    written = []
                    build_site.build(d, t, only=l["id"], bare=True, written=written)
                    self.assertNotIn("index.html", [p.name for p in written])
                    for p in written:
                        page = p.read_text(encoding="utf-8")
                        for h in re.findall(r'href="([^"#:]+)(?:#[^"]*)?"', page):
                            self.assertTrue((Path(t) / h).is_file(), f"{p.name}: {h}")
                        self.assertIn(build_site.html.escape(build_site.made_with_ai(course)), page)
                    full = Path(self.tmp.name) / d
                    build_site.build(d, full, only=l["id"])
                    self.assertIn('href="about.html"', (full / f"{l['id']}.html").read_text(encoding="utf-8"))


# Clicks every tutor button on the page and keeps what the dialog shows for each of its two choices; then checks that Escape
# closes it. The choice made for one button holds for the next: each button is first read with the choice left as it was.
CLICK = r"""<script>
addEventListener("load", () => setTimeout(() => {
  const dlg = document.getElementById("tutor"), ta = dlg.querySelector("textarea"), out = [];
  const pick = v => { const r = dlg.querySelector(`input[value=${v}]`); r.click(); };
  const hint = () => dlg.querySelector(".dlg-hint").textContent;
  for (const b of document.querySelectorAll(".tutor-btn")) {
    b.click();
    const r = { label: b.textContent, aria: b.getAttribute("aria-label"), title: dlg.querySelector(".dlg-title").textContent, shown: !dlg.hidden,
                kept: dlg.querySelector("input:checked").value, keptText: ta.value };
    pick("code"); r.code = ta.value; r.codeHint = hint();
    pick("chat"); r.chat = ta.value; r.chatHint = hint();
    dlg.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    r.closed = dlg.hidden;
    out.push(r);
  }
  const pre = document.createElement("pre");
  pre.id = "prompts"; pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
}, 300));
</script>"""


def prompts(page, folder):
    path = Path(folder) / "page.html"
    path.write_text(prepared(page, {"seed": 7}).replace("</head>", MARKED + "</head>", 1).rsplit("<script>", 1)[0] + CLICK + "</body></html>", encoding="utf-8")
    dom = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--disable-sync", "--disable-background-networking",
                          "--host-resolver-rules=MAP * ~NOTFOUND", "--window-size=1280,900", f"--user-data-dir={Path(folder) / 'profile'}", "--virtual-time-budget=3000",
                          "--dump-dom", path.as_uri()], capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="prompts">(.*?)</pre>', dom, re.S)
    if not m:
        raise AssertionError("the page did not finish: " + dom[-500:])
    return json.loads(build_site.html.unescape(m.group(1)))


@unittest.skipUnless(BROWSER, "no Edge, Chrome or Chromium found (set PRACTICE_BROWSER to its path)")
class PromptsInABrowser(unittest.TestCase):
    def test_prompts(self):
        for d in study.domains():
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
                for p in build_site.build(d, t):
                    page = p.read_text(encoding="utf-8")
                    data = json.loads(page.split('id="lesson-data">')[1].split("</script>")[0])
                    got = prompts(page, t)
                    with self.subTest(page=f"{d}/{p.name}"):
                        self.assertTrue(got)
                        self.assertEqual(got[0]["kept"], "code", "Claude Code is chosen when the page opens")
                        for g in got[1:]:
                            self.assertEqual((g["kept"], g["keptText"]), ("chat", g["chat"]), "the last choice holds for the next button")
                        self.assertTrue(got[0]["code"].startswith("I've read part 1 of "))
                        self.assertIn('I have just read part 1: "Orientation"', got[0]["chat"])
                        self.assertTrue(any("end-of-lesson session" in g["code"] and "end-of-lesson session" in g["chat"] for g in got))
                        self.assertEqual(len({g["chat"] for g in got}), len(got), "each chat-app message names its own part")
                        for g in got:
                            self.assertEqual(g["label"], "Copy a message for your tutor")
                            self.assertTrue(g["aria"].startswith("Copy a message for your tutor "))
                            self.assertTrue(g["shown"] and g["closed"], g)
                            self.assertIn("Claude Code", g["codeHint"])
                            self.assertIn("chat app", g["chatHint"])
                            for text in (g["code"], g["chat"]):
                                self.assertNotIn("python", text.lower())
                                self.assertNotIn("study.py", text)
                                self.assertNotIn("rebuild", text)
                            self.assertNotIn("\n", g["code"])
                            self.assertIn(f"({d} {data['lessonId']})", g["code"])
                            self.assertLess(len(g["code"]), 400)
                            for must in (build_site.REPO_URL, "TUTOR.md", data["lessonPath"], data["bankPath"], "one question per message",
                                         "paste the lesson text", "progress summary", data["courseTitle"]):
                                self.assertIn(must, g["chat"])
                    practice = p.with_name(build_site.practice_file(data["lessonId"]))
                    if practice.exists():           # practice pages have no tutor button, so they carry no dialog either
                        text = practice.read_text(encoding="utf-8")
                        self.assertNotIn('class="tutor-btn"', text)
                        self.assertNotIn('id="tutor"', text)
                        self.assertNotIn("TUTOR_LABEL", text)


if __name__ == "__main__":
    unittest.main()
