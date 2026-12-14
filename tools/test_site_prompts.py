"""The tutor prompts on lesson pages and the course index's getting-started text (build_site).

Learner-facing prompts are short and hold no commands; the chat-app prompt points at the public repository and TUTOR.md;
the repository URL is set in one place. The browser test clicks every prompt button on each built lesson page (skipped
without a browser).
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
                    self.assertIn("chat-app-btn", page)
                    self.assertNotIn("python", re.sub(r"<script\b.*?</script>", "", page, flags=re.S).lower().replace("python.org", ""))

    def test_index_has_the_blurb_steps_and_repo_link(self):
        for d in self.built:
            index = (Path(self.tmp.name) / d / "index.html").read_text(encoding="utf-8")
            title = study.load_course(d)[1]["title"]
            with self.subTest(domain=d):
                self.assertIn(f'{title} is a course built with <a href="{build_site.REPO_URL}">tutorkit</a>, an open tool that pairs you with an AI tutor.', index)
                self.assertIn("then the tutor asks you questions about it and keeps track of what you know.", index)
                self.assertIn(f"<code>/teach {d}</code>", index)
                self.assertGreaterEqual(index.count(f'href="{build_site.REPO_URL}"'), 2)
                steps = re.search(r'<ol class="steps">(.*?)</ol>', index, re.S).group(1)
                self.assertEqual(steps.count("<li>"), 6)
                for link in ("https://code.claude.com/docs/en/quickstart", "https://claude.com/download", "https://www.python.org/downloads/"):
                    self.assertIn(f'href="{link}"', steps)
                self.assertIn("chat app", index)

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


# Clicks every prompt button on the page and keeps what the dialog shows; then checks that Escape closes it.
CLICK = r"""<script>
addEventListener("load", () => setTimeout(() => {
  const dlg = document.getElementById("tutor"), ta = dlg.querySelector("textarea"), out = [];
  for (const b of document.querySelectorAll(".tutor-btn, .chat-app-btn")) {
    b.click();
    out.push({ kind: b.className, label: b.textContent, title: dlg.querySelector(".dlg-title").textContent, text: ta.value, shown: !dlg.hidden });
    dlg.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    out[out.length - 1].closed = dlg.hidden;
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
                        chat = [g for g in got if "chat-app-btn" in g["kind"]]
                        short = [g for g in got if "tutor-btn" in g["kind"]]
                        self.assertEqual(len(chat), 1, "one chat-app button per page")
                        self.assertTrue(short)
                        self.assertTrue(any(g["text"].startswith("I've read part 1 of ") for g in short))
                        self.assertTrue(any("end-of-lesson session" in g["text"] for g in short))
                        for g in got:
                            self.assertTrue(g["shown"] and g["closed"], g)
                            self.assertNotIn("python", g["text"].lower())
                            self.assertNotIn("study.py", g["text"])
                        for g in short:
                            self.assertNotIn("\n", g["text"])
                            self.assertIn(f"({d} {data['lessonId']})", g["text"])
                            self.assertLess(len(g["text"]), 400)
                        text = chat[0]["text"]
                        for must in (build_site.REPO_URL, "TUTOR.md", data["lessonPath"], data["bankPath"], "one question per message",
                                     "paste the lesson text", "progress summary", data["courseTitle"]):
                            self.assertIn(must, text)


if __name__ == "__main__":
    unittest.main()
