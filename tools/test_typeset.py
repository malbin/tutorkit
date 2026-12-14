"""Formulas on lesson pages: symbol labels as subscripts and formulas kept on one line, in prose only (build_site.typeset)."""
import unittest

import build_site
import study

NB = " "


def ts(md):
    found = []
    return build_site.typeset(md, found), found


class SubscriptTests(unittest.TestCase):
    def test_labels_in_prose(self):
        cases = {
            "a_TDC = r": f"a<sub>TDC</sub>{NB}={NB}r",
            "F_inertia": "F<sub>inertia</sub>",
            "(V_s):": "(V<sub>s</sub>):",
            "m·a_BDC.": "m·a<sub>BDC</sub>.",
            "Ū_max": "Ū<sub>max</sub>",
            "S̄_p = 2LN": f"S̄<sub>p</sub>{NB}={NB}2LN",
            "ρ_a,i (F/A)": "ρ<sub>a,i</sub> (F/A)",
            "P/A_p": "P/A<sub>p</sub>",
            "**V_D**": "**V<sub>D</sub>**",
        }
        for given, want in cases.items():
            self.assertEqual(ts(given)[0], want, given)

    def test_found_lists_each_label(self):
        self.assertEqual(ts("a_TDC and a_BDC, then a_TDC")[1], ["a_TDC", "a_BDC", "a_TDC"])

    def test_words_with_underscores_stay(self):
        for s in ("time_minutes", "target_depth", "L_04_x", "a_b_c", "_italic_", "x _y_", "snake_case_name", "a__b", "2_x",
                  "a_verylonglabel"):
            self.assertEqual(ts(s), (s, []), s)

    def test_never_in_code_links_urls_paths_or_html(self):
        for s in ("`a_TDC = x`", "```\na_TDC = 1 + 2\n```", "[a_TDC](L03.md#a_TDC)", "[see](https://x.org/a_TDC?v_s=1)",
                  "![F_gas](visuals/F_gas.png)", "https://example.org/a_TDC", "courses/x/V_s.json",
                  '<span data-x="a_TDC = 1">', '<a href="#V_s">', "<!-- a_TDC = 1\n+ V_s -->",
                  "<script>\nvar a_b = 1 + 2;\n</script>", "[a_TDC][ref]"):
            self.assertEqual(ts(s), (s, []), s)

    def test_never_in_headings(self):
        self.assertEqual(ts("## Where a_TDC = r"), ("## Where a_TDC = r", []))

    def test_never_in_tutor_notes(self):
        for s in ("- *Tutor note (expected answer):* B = √(4 × A ÷ π) and V_D = A × S.",
                  "*Tutor note:* a_TDC = 1 + 2\ncontinued V_s = 3",
                  "1. **Explore question:** what is F_gas = p × A?"):
            self.assertEqual(ts(s), (s, []), s)
        out, found = ts("*Tutor note:* V_s = 1\n\nThen F_gas = p × A.")
        self.assertEqual(found, ["F_gas"])
        self.assertTrue(out.startswith("*Tutor note:* V_s = 1\n\n"))

    def test_prose_around_skipped_parts_still_set(self):
        out, found = ts("Use `a_TDC` in code; on the page a_TDC.")
        self.assertEqual(found, ["a_TDC"])
        self.assertIn("`a_TDC`", out)
        self.assertTrue(out.endswith("a<sub>TDC</sub>."))


class FormulaSpaceTests(unittest.TestCase):
    def test_operators_bind_their_neighbours(self):
        self.assertEqual(ts("by 1 + 1 ÷ R. At")[0], f"by 1{NB}+{NB}1{NB}÷{NB}R. At")
        self.assertEqual(ts("F = m × a")[0], f"F{NB}={NB}m{NB}×{NB}a")
        self.assertEqual(ts("x ≈ 157 or 2 − 1 or N = Ū / (2·S)")[0],
                         f"x{NB}≈{NB}157 or 2{NB}−{NB}1 or N{NB}={NB}Ū{NB}/{NB}(2·S)")

    def test_a_line_may_still_break_after_equals(self):
        out = ts(f"15{NB}400 × (1 + 0.286) = 15{NB}400 × 1.286 ≈ 19{NB}800")[0]
        self.assertEqual(out, f"15{NB}400{NB}×{NB}(1{NB}+{NB}0.286){NB}= 15{NB}400{NB}×{NB}1.286{NB}≈ 19{NB}800")
        # a short formula stays whole, labels not counted in its length
        self.assertEqual(ts("so a_TDC = r·ω²·(1 + r/l) and")[0], f"so a<sub>TDC</sub>{NB}={NB}r·ω²·(1{NB}+{NB}r/l) and")

    def test_list_markers_and_lone_signs_stay(self):
        for s in ("+ item", "- item", "  + nested", "1. item", "a +b", "a+ b", "and/or", "x -y", "a - b"):
            self.assertEqual(ts(s)[0], s, s)

    def test_markdown_table_and_emphasis_still_parse_the_same(self):
        self.assertEqual(ts("| a = b | c |")[0], "| a = b | c |")   # table cells stay able to wrap
        self.assertEqual(ts("**force = pressure × area**")[0], f"**force{NB}= pressure{NB}×{NB}area**")


class TableRowTests(unittest.TestCase):
    def test_table_cells_can_still_wrap(self):
        out = build_site.typeset("p = a × b\n| Work = push × stroke | V_c = 1 |\nq + r")
        row = out.split("\n")[1]
        self.assertNotIn(build_site.NBSP, row)
        self.assertIn("V<sub>c</sub>", row)
        self.assertIn(build_site.NBSP, out.split("\n")[0])
        self.assertIn(build_site.NBSP, out.split("\n")[2])


class LessonFilesTests(unittest.TestCase):
    def test_lessons_keep_their_text_and_markup(self):
        """Typesetting each course lesson changes only labels and spaces: removing the <sub> tags and no-break spaces gives
        back the file, and nothing in code spans, links or tutor notes changes."""
        for d in study.domains():
            folder, course = study.load_course(d)
            for l in course["lessons"]:
                md = (folder / l["lesson_file"]).read_text(encoding="utf-8").replace("\r\n", "\n")
                out, found = ts(md)
                back = out.replace("<sub>", "_").replace("</sub>", "").replace(NB, " ")
                self.assertEqual(back, md.replace(NB, " "), l["id"])
                for m in build_site.TYPESET_SKIP.finditer(md):
                    self.assertIn(m[0], out, l["id"])


if __name__ == "__main__":
    unittest.main()
