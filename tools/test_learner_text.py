"""What the learner page shows in place of text meant for the authors and the tutor (build_site.learner_markdown,
hide_objective_codes, hide_author_notes, learner_headings): no objective codes, no asides or file names that point at the authors'
records, and plainer section headings, with the page keeping each section's source heading for its anchor, its reading part, its
figures and the tutor messages. The lesson files keep everything."""
import unittest

import build_site
import study

hide = build_site.hide_objective_codes
notes = build_site.hide_author_notes


class ObjectiveCodes(unittest.TestCase):
    def test_a_code_after_a_title_goes(self):
        self.assertEqual(hide("3. **Worked example (O5): which TDC is this?** A piston rises."),
                         "3. **Worked example: which TDC is this?** A piston rises.")
        self.assertEqual(hide("2. **Guided practice (O1).** *Which stroke?*"), "2. **Guided practice.** *Which stroke?*")

    def test_a_list_of_codes_goes_with_or_without_a_lesson_id(self):
        self.assertEqual(hide("1. **Worked example: how much leaks (L04-O2, L04-O4).** Rough numbers."),
                         "1. **Worked example: how much leaks.** Rough numbers.")
        self.assertEqual(hide("**Partly guided (O1, O3 and O4):** next."), "**Partly guided:** next.")

    def test_the_objectives_list_keeps_its_numbers_in_words(self):
        self.assertEqual(hide("- **Objective 1 (O1).** Trace one cycle."), "- **Objective 1.** Trace one cycle.")
        self.assertEqual(hide("- **O2.** Explain the gear."), "- **Objective 2.** Explain the gear.")

    def test_a_bare_code_in_a_sentence_is_put_in_words(self):
        self.assertEqual(hide("Shown when O1 and O2 are shown independently."), "Shown when objective 1 and objective 2 are shown independently.")
        self.assertEqual(hide("O4 and O5 may still be shaky. Then L09-O2 follows."), "Objective 4 and objective 5 may still be shaky. Then objective 2 follows.")

    def test_words_that_only_look_like_codes_are_untouched(self):
        for s in ("An O-ring seals it.", "An OHV engine.", "CO2 and NOx.", "O2x and O-2.", "Type O."):
            with self.subTest(s=s):
                self.assertEqual(hide(s), s)

    def test_code_spans_links_and_fences_are_untouched(self):
        for s in ("See `O1` here.", "[O1 notes](https://example.org/O1)", "```\nO1 (O2)\n```"):
            with self.subTest(s=s):
                self.assertEqual(hide(s), s)

    def test_learner_markdown_applies_it(self):
        self.assertIn("**Worked example: which TDC is this?**", build_site.learner_markdown("3. **Worked example (O5): which TDC is this?** x\n"))


class AuthorNotes(unittest.TestCase):
    def test_asides_that_point_at_the_authors_records_go(self):
        self.assertEqual(notes("- **Reasoning, not citation** (chains in the ledger): the formula."), "- **Reasoning, not citation**: the formula.")
        self.assertEqual(notes("- **Reasoning, not citation:** derived from the principles (see the ledger notes)."),
                         "- **Reasoning, not citation:** derived from the principles.")
        self.assertEqual(notes("- **heywood-1e:** p. 17 (tutor note only)."), "- **heywood-1e:** p. 17.")
        self.assertEqual(notes("- **tm:** fig. 3 (bank criteria), p. 4 (tutor notes)."), "- **tm:** fig. 3, p. 4.")
        self.assertEqual(notes("- **Reasoning** (the reasoning steps are recorded with the claims): leak direction."), "- **Reasoning**: leak direction.")
        self.assertEqual(notes("Other brackets (like this one) stay."), "Other brackets (like this one) stay.")

    def test_a_sentence_naming_a_repository_file_goes_and_the_rest_of_the_line_stays(self):
        self.assertEqual(notes("Claim-by-claim citations: `claims/L03.json`. Source catalog: `sources/catalog.json`. All numbers were confirmed."),
                         "All numbers were confirmed.")
        self.assertEqual(notes("Claim-by-claim citations with page numbers are in `claims/L01.json`; the source catalog is `sources/catalog.json`.\n- **a:** b."),
                         "- **a:** b.")

    def test_a_list_item_left_with_only_its_label_goes(self):
        self.assertEqual(notes("- **x:** y.\n- **Spine claims checked here:** see `spine/U03-x.md` for which claims were confirmed.\n- **z:** w."),
                         "- **x:** y.\n- **z:** w.")

    def test_formulas_in_code_spans_stay(self):
        self.assertEqual(notes("Power is `P = T × ω`. Simple."), "Power is `P = T × ω`. Simple.")


class Headings(unittest.TestCase):
    def test_the_note_at_the_end_of_a_standard_heading_goes_and_renames_apply(self):
        md, source = build_site.learner_headings("## Objectives (observable, without notes)\nx\n## Counterexamples and boundary conditions\ny\n"
                                                 "## Shop connection (preparation, not procedure)\nz\n## Core mechanism, continued: twisting (torsional vibration) and the damper\nw\n### Sub (kept)\n")
        self.assertEqual([l for l in md.split("\n") if l.startswith("#")],
                         ["## Objectives", "## " + build_site.LEARNER_HEADINGS["Counterexamples and boundary conditions"], "## Shop connection",
                          "## Core mechanism, continued: twisting (torsional vibration) and the damper", "### Sub (kept)"])
        self.assertEqual(source, {"Objectives": "Objectives (observable, without notes)",
                                  "Where this does not hold": "Counterexamples and boundary conditions",
                                  "Shop connection": "Shop connection (preparation, not procedure)"})

    def test_the_block_tagging_phrases_still_match_the_plainer_headings(self):
        md, _ = build_site.learner_headings("## Shop connection (preparation, not procedure)\n## Core definitions\n## References\n")
        heads = [l[3:] for l in md.split("\n") if l]
        self.assertTrue(heads[0].startswith(build_site.BLOCK_PHRASES["shop_section"][0]))
        self.assertTrue(heads[1].startswith(build_site.BLOCK_PHRASES["definitions"][0]))

    def test_the_page_goes_by_the_source_heading_for_anchors_parts_figures_and_tutor_messages(self):
        js = build_site.PAGE_JS
        self.assertIn("(data.headingSource || {})[norm(h.textContent)] || h.textContent", js)
        self.assertIn("h.id = slug(names.get(h))", js)
        self.assertIn("norm(names.get(x)).startsWith(norm(f.after_heading))", js)
        self.assertIn("const secs = hs.map(h => names.get(h));", js)
        self.assertIn("tocItems.push([h.id, h.textContent]);", js)


class OnTheBuiltPages(unittest.TestCase):
    """The rules on the courses' own lessons: no objective code or repository file name is left in what a page embeds, and every
    renamed heading maps back to a heading of the lesson file whose reading part it keeps."""

    def test_the_lesson_pages(self):
        import re
        for folder in sorted((study.ROOT / "courses").iterdir()):
            if not (folder / "curriculum.json").exists():
                continue
            d, (fold, course) = folder.name, study.load_course(folder.name)
            for lesson in course["lessons"]:
                src = (fold / lesson["lesson_file"]).read_text(encoding="utf-8").replace("\r\n", "\n")
                md = build_site.learner_markdown(src)
                shown, source = build_site.learner_headings(md)
                with self.subTest(lesson=lesson["id"]):
                    self.assertFalse(re.findall(build_site.OBJECTIVE_CODE, re.sub(r"`[^`]*`", "", shown)))
                    self.assertFalse(build_site.REPO_PATH.search(shown))
                    self.assertFalse(build_site.AUTHOR_ASIDE.search(shown))
                    heads = set(re.findall(r"^## (.*)$", md, re.M))
                    for old in source.values():
                        self.assertIn(old, heads)


if __name__ == "__main__":
    unittest.main()
