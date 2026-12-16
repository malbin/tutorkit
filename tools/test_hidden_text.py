"""Built pages carry nothing that the learner page hides for assessment reasons (build_site.learner_markdown): no tutor
note or Explore question, and no answer criteria from the question banks, anywhere in the page source."""
import html
import json
import re
import tempfile
from pathlib import Path
import unittest

import build_site
import study

# A tutor note or Explore question in a lesson file, found here independently of the builder: the line that starts it (a
# paragraph or list item), and every following line up to a blank line, a list item or a heading.
NOTE = re.compile(r"^[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+)?[*_]*(?:tutor note|explore question)[^\n]*"
                  r"(?:\n(?![ \t]*(?:$|[-*+][ \t]|\d+[.)][ \t]|#))[^\n]*)*", re.M | re.I)
NOTE_WORDS = 6        # a phrase is this many words in a row
CRITERIA_WORDS = 5


def norm(text):
    """Text as compared: no Markdown emphasis, subscript tags or no-break spaces; spaces collapsed; lower case."""
    text = re.sub(r"</?sub>", "", text).replace(" ", " ")
    return re.sub(r"\s+", " ", re.sub(r"[*_`]", "", text)).strip().lower()


def page_text(page):
    """The whole page source, with the escapes of its embedded JSON and HTML undone, normalized as norm(). Embedded photos (long
    base64 runs, most of a page's size and without a space in them) are left out: they can hold no phrase."""
    page = re.sub(r"(;base64,)[A-Za-z0-9+/=]{200,}", r"\1", page)
    page = page.replace("<\\/", "</").replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
    return norm(html.unescape(page))


def strings(value):
    if isinstance(value, dict):
        return [s for v in value.values() for s in strings(v)]
    if isinstance(value, list):
        return [s for v in value for s in strings(v)]
    return [value] if isinstance(value, str) else []


def phrases(text, n, ids):
    """Every run of n words of text (all of it if shorter but at least 3 words); runs with a lesson id are left out,
    because the page names lessons by number."""
    words = norm(text).split()
    runs = [words] if 3 <= len(words) < n else [words[i:i + n] for i in range(len(words) - n + 1)]
    return [" ".join(r) for r in runs if not ids.search(" ".join(r))]


def without_removed(md):
    """md without its REMOVED sections (each from its heading to the next second-level heading)."""
    out, gone = [], False
    for line in md.split("\n"):
        if line.startswith("## "):
            gone = any(norm(line[3:]).startswith(norm(p)) for p in build_site.REMOVED)
        if not gone:
            out.append(line)
    return "\n".join(out)


class HiddenTextLeftOut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.courses = []
        for d in study.domains():
            folder, course = study.load_course(d)
            lessons = [l for l in course["lessons"] if l["status"] in study.READY]
            ids = re.compile("|".join(re.escape(l["id"].lower()) for l in course["lessons"]))
            mds = {l["id"]: (folder / l["lesson_file"]).read_text(encoding="utf-8").replace("\r\n", "\n") for l in lessons}
            # what the learner is shown anyway: lesson text outside notes and removed sections, figures, terms, the course file
            shown = [NOTE.sub("", without_removed(md)) for md in mds.values()]
            for f in ("visuals/figures.json", "glossary.json", "curriculum.json"):
                if (folder / f).exists():
                    shown += strings(json.loads((folder / f).read_text(encoding="utf-8")))
            # and the figure scripts and the page's own text, which pages carry whole
            shown += [f.read_text(encoding="utf-8") for f in sorted((folder / "visuals").rglob("*")) if f.suffix in (".js", ".css")]
            shown.append(Path(build_site.__file__).read_text(encoding="utf-8"))
            shown = norm("\n".join(shown))
            notes = {lid: [p for m in NOTE.finditer(md) for p in phrases(m[0], NOTE_WORDS, ids) if p not in shown] for lid, md in mds.items()}
            criteria = {}
            for l in lessons:
                bank = folder / l["assessment_file"] if l.get("assessment_file") else None
                if bank and bank.exists():
                    for q in json.loads(bank.read_text(encoding="utf-8")).get("questions", []):
                        for c in strings(q.get("answer_criteria", [])):
                            criteria.setdefault(q["id"], []).extend(p for p in phrases(c, CRITERIA_WORDS, ids) if p not in shown)
            pages = {}
            for bare in (False, True):
                with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
                    written = []
                    build_site.build(d, t, bare=bare, written=written)
                    pages.update({(bare, p.name): page_text(p.read_text(encoding="utf-8")) for p in written})
            cls.courses.append((d, lessons, mds, notes, criteria, pages))

    def test_the_phrases_checked_are_real(self):
        """Each lesson's notes give phrases to look for, and they would be found if the lesson text were embedded whole."""
        for d, lessons, mds, notes, criteria, _ in self.courses:
            self.assertTrue(any(criteria.values()), d)
            folder, course = study.load_course(d)
            numbers = build_site.ReaderNumbers(course)
            for l in lessons:
                if NOTE.search(mds[l["id"]]):
                    self.assertTrue(notes[l["id"]], l["id"])
                whole = page_text(build_site.esc_json(build_site.typeset(numbers.text(mds[l["id"]], l["id"]))))
                for p in notes[l["id"]]:
                    self.assertIn(p, whole, l["id"])

    def test_no_tutor_note_in_any_page(self):
        for d, _, _, notes, _, pages in self.courses:
            for (bare, name), text in pages.items():
                for lid, found in notes.items():
                    for p in found:
                        self.assertFalse(p in text, f"{d}/{name} (bare={bare}) holds {p!r}, from a tutor note in {lid}")

    def test_no_answer_criteria_in_any_page(self):
        for d, _, _, _, criteria, pages in self.courses:
            for (bare, name), text in pages.items():
                for q, found in criteria.items():
                    for p in found:
                        self.assertFalse(p in text, f"{d}/{name} (bare={bare}) holds {p!r}, from the answer criteria of {q}")

    def test_tutor_lines_are_not_in_any_page(self):
        """The labelled lines learner_markdown drops (session plan, lesson links, where it connects) are in no page source:
        no run of 8 words from one of them is found, unless the page shows those words elsewhere anyway."""
        for d, lessons, mds, _, _, pages in self.courses:
            folder, course = study.load_course(d)
            ids = re.compile("|".join(re.escape(l["id"].lower()) for l in course["lessons"]))
            numbers = build_site.ReaderNumbers(course)
            shown = norm("\n".join([build_site.TUTOR_LINE.sub("", md) for md in mds.values()]
                                    + strings(json.loads((folder / "curriculum.json").read_text(encoding="utf-8")))))
            found = {lid: [p for m in build_site.TUTOR_LINE.finditer(md) for p in phrases(re.sub(r'["\u201c\u201d]', "", numbers.text(m[0].split(":**", 1)[1], lid)), 8, ids)
                           if p not in shown] for lid, md in mds.items()}
            self.assertTrue(any(found.values()), d)
            for (bare, name), text in pages.items():
                for lid, ps in found.items():
                    for p in ps:
                        self.assertFalse(p in text, f"{d}/{name} (bare={bare}) holds {p!r}, from a tutor line in {lid}")

    def test_removed_sections_are_not_in_any_page(self):
        for d, lessons, _, _, _, pages in self.courses:
            for (bare, name), text in pages.items():
                if name.endswith("-practice.html") or name == "index.html":
                    continue
                for p in build_site.REMOVED:
                    self.assertFalse("## " + norm(p) in text, f"{d}/{name} holds the section {p!r}")


class LearnerMarkdownTests(unittest.TestCase):
    MD = "\n".join([
        "# L9: title",
        "",
        "**Curriculum status:** `draft`.",
        "**Duration:** about 40 minutes; plan two sessions, a tenth secret.",
        "**Prerequisite lessons:** L8, an eleventh secret. **Leads to:** L10.",
        "",
        "## Orientation",
        "**What this is:** shown orientation line.",
        "**Where it connects:** a twelfth secret.",
        "**Why it matters:** shown second line.",
        "",
        "*Tutor note:* first secret",
        "that goes on here.",
        "",
        "Shown paragraph.",
        "",
        "1. Item one.",
        "   - *Tutor note:* second secret",
        "     with a deeper line",
        "lazy third secret",
        "   - Shown sub-item.",
        "2. Item two.",
        "   - **Explore question:** fourth secret",
        "",
        "     - nested fifth secret",
        "3. Item three, mentioning a tutor note in passing.",
        "",
        "```",
        "*Tutor note:* shown, as code",
        "```",
        "",
        "## Common misconceptions to probe",
        "- A misconception, which is a ninth secret.",
        "- *Tutor note:* sixth secret",
        "",
        "## Check for understanding",
        "Seventh secret.",
        "### Sub",
        "eighth secret",
        "",
        "## References",
        "- Shown reference.",
    ])

    def test_hidden_blocks_go_and_the_rest_stays(self):
        out = build_site.learner_markdown(self.MD)
        self.assertNotIn("secret", out)
        self.assertNotIn("title", out)
        self.assertNotIn("Curriculum status", out)
        for label in ("Duration", "Prerequisite lessons", "Leads to", "Where it connects"):
            self.assertNotIn(label, out)
        self.assertNotIn("misconception", out.lower())
        for kept in ("**What this is:** shown orientation line.", "**Why it matters:** shown second line.", "Shown paragraph.", "1. Item one.", "   - Shown sub-item.", "2. Item two.", "3. Item three, mentioning a tutor note in passing.",
                     "*Tutor note:* shown, as code", "## References", "- Shown reference."):
            self.assertIn(kept, out.split("\n"), kept)

    def test_a_paragraph_leaves_a_gap_so_the_blocks_around_it_stay_apart(self):
        out = build_site.learner_markdown("1. a\n\n*Tutor note:* x\n\n1. b\n")
        self.assertEqual(out, f"1. a\n\n{build_site.GAP}\n\n1. b\n")

    def test_a_tutor_line_goes_only_at_the_start_of_a_line(self):
        md = "Text that mentions **Duration:** in passing.\n**Why it matters for the rebuild:** stays, under either label.\n"
        self.assertEqual(build_site.learner_markdown(md), md)
        self.assertEqual(build_site.learner_markdown("a\n**Where it connects:** x"), "a\n")

    def test_a_continuation_line_is_not_a_block(self):
        md = "Some text\n*Tutor note:* stays, part of the paragraph above\n"
        self.assertEqual(build_site.learner_markdown(md), md)


if __name__ == "__main__":
    unittest.main()
