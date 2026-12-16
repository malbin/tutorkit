"""Tests for tools/english_review.py: the mechanical steps of the English review stage."""
import io
import json
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import build_site
import english_review as er

LESSON = """# Lesson
## Core definitions
- **Widget:** a small part, on the end of a long thin rod, the **rod**. It turns.
- **Gadget:** a part that holds the widget shut.

The widget turns once per cycle. The gadget holds it shut.
"""

W_ORIG = "- **Widget:** a small part, on the end of a long thin rod, the **rod**. It turns."
W_NEW = "- **Widget:** a small part; the rest is a long thin rod, the **rod**. It turns."
G_ORIG = "- **Gadget:** a part that holds the widget shut."
G_NEW = "- **Gadget:** the part that holds the widget shut."


def report(*entries):
    return {"lesson": "X1", "flagged": list(entries)}


def entry(line, original, rewrite, **kw):
    return {"line": line, "original": original, "rewrite": rewrite, "job": "tighten", "reason_sentence": None, **kw}


class CheckTest(unittest.TestCase):
    def test_clean_rewrite_has_no_problems(self):
        self.assertEqual(er.check(LESSON, report(entry(3, W_ORIG, W_NEW))), {})

    def test_original_must_occur_exactly_once(self):
        p = er.check(LESSON, report(entry(3, "widget", "thing")))
        self.assertIn("found 2 times", p[3][0])
        p = er.check(LESSON, report(entry(3, "not in the lesson", "x")))
        self.assertIn("found 0 times", p[3][0])

    def test_line_citation_in_rewrite_is_refused(self):
        p = er.check(LESSON, report(entry(4, G_ORIG, G_ORIG[:-1] + " (line 3).")))
        self.assertTrue(any("line citation" in x for x in p[4]))
        p = er.check(LESSON, report(entry(4, G_ORIG, G_ORIG[:-1] + " (lines 3, 6).")))
        self.assertTrue(any("line citation" in x for x in p[4]))

    def test_word_budget(self):
        longer = G_ORIG[:-1] + " firmly, always, in every case, at all times, without fail."
        p = er.check(LESSON, report(entry(4, G_ORIG, longer)))
        self.assertTrue(any("word budget" in x for x in p[4]))
        # a supplied reason sentence buys its own length
        reason = "It must stay shut so that the widget can only turn once."
        ok = er.check(LESSON, report(entry(4, G_ORIG, G_NEW + " " + reason, job="reason", reason_sentence=reason)))
        self.assertEqual(ok, {})

    def test_reason_sentence_rules(self):
        reason = "It must stay shut."
        p = er.check(LESSON, report(entry(4, G_ORIG, G_NEW, job="tighten", reason_sentence=reason)))
        self.assertTrue(any("job is not reason" in x for x in p[4]))
        self.assertTrue(any("does not appear" in x for x in p[4]))
        long_reason = " ".join(["word"] * 30) + "."
        p = er.check(LESSON, report(entry(4, G_ORIG, G_NEW + " " + long_reason, job="both",
                                          reason_sentence=long_reason)))
        self.assertTrue(any("30 words" in x for x in p[4]))

    def test_duplicate_and_identical(self):
        p = er.check(LESSON, report(entry(4, G_ORIG, G_ORIG), entry(4, G_ORIG, G_NEW)))
        self.assertTrue(any("identical" in x for x in p[4]))
        self.assertTrue(any("flagged twice" in x for x in p[4]))


class ColdTest(unittest.TestCase):
    Q = {"passages": [
        {"line": 3, "first_words": "Widget: a small part", "questions": [{"q": "What is the rod?"}]},
        {"line": 4, "first_words": "Gadget: a part", "questions": [{"q": "What does the gadget do?"}]},
        {"line": 6, "first_words": "The widget turns", "questions": []}]}

    def test_originals_come_from_the_lesson_lines(self):
        items = er.cold(self.Q, LESSON)
        self.assertEqual([i["line"] for i in items], [3, 4])
        self.assertEqual(items[0]["passage"], W_ORIG)

    def test_rewrites_only_for_flagged_lines(self):
        items = er.cold(self.Q, LESSON, report(entry(3, W_ORIG, W_NEW)))
        self.assertEqual(items, [{"line": 3, "passage": W_NEW, "questions": ["What is the rod?"]}])

    def test_line_mismatch_is_refused(self):
        q = {"passages": [{"line": 4, "first_words": "Widget: a small part", "questions": [{"q": "?"}]}]}
        with self.assertRaises(ValueError):
            er.cold(q, LESSON)


class LearnerScopeTest(unittest.TestCase):
    """Only text the learner page shows is questioned or rewritten; which text that is comes from build_site.py."""
    LESSON = """# Lesson
## Core definitions
- **Widget:** a small part that turns.

## **Common misconceptions** to probe
- The widget is thought to slide.

## Worked examples
The widget turns once per cycle.
"""
    SHOWN = "- **Widget:** a small part that turns."
    HIDDEN = "- The widget is thought to slide."
    Q = {"passages": [
        {"line": 3, "first_words": "Widget: a small part", "questions": [{"q": "What does the widget do?"}]},
        {"line": 6, "first_words": "The widget is thought", "questions": [{"q": "What do people think?"}]}]}

    def test_rewrite_of_a_hidden_section_fails_check(self):
        p = er.check(self.LESSON, report(entry(6, self.HIDDEN, "- People think the widget slides.")))
        self.assertTrue(any("learner page does not show" in x for x in p[6]))

    def test_rewrite_of_a_visible_section_passes_check(self):
        self.assertEqual(er.check(self.LESSON, report(entry(3, self.SHOWN, "- **Widget:** the small part that turns."))), {})

    def test_cold_leaves_out_hidden_passages(self):
        left_out = []
        items = er.cold(self.Q, self.LESSON, left_out=left_out)
        self.assertEqual([i["line"] for i in items], [3])
        self.assertEqual(left_out, [6])
        left_out = []
        items = er.cold(self.Q, self.LESSON, report(entry(3, self.SHOWN, "- **Widget:** the small part that turns."),
                                                   entry(6, self.HIDDEN, "- People think it slides.")), left_out)
        self.assertEqual([i["line"] for i in items], [3])
        self.assertEqual(left_out, [6])

    def test_scope_gives_the_visible_line_ranges(self):
        self.assertEqual(er.visible_ranges(self.LESSON), [(2, 3), (8, 9)])
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as d:
            lesson = Path(d) / "X1.md"
            lesson.write_text(self.LESSON, encoding="utf-8")
            with redirect_stdout(out):
                self.assertEqual(er.main(["scope", str(lesson)]), 0)
        self.assertIn("2-3, 8-9", out.getvalue())

    def test_rule_follows_build_site_list(self):
        rewrite = report(entry(6, self.HIDDEN, "- People think the widget slides."))
        with mock.patch.object(build_site, "REMOVED", [p for p in build_site.REMOVED if p != "Common misconceptions"]):
            self.assertEqual(er.check(self.LESSON, rewrite), {})
            self.assertEqual(er.visible_ranges(self.LESSON), [(2, 9)])
        with mock.patch.object(build_site, "REMOVED", build_site.REMOVED + ["worked EXAMPLES"]):
            self.assertEqual(er.visible_ranges(self.LESSON), [(2, 3)])
            self.assertEqual([i["line"] for i in er.cold(self.Q, self.LESSON)], [3])


class FactsTest(unittest.TestCase):
    def test_fact_checker_gets_no_reasoning(self):
        e = entry(3, W_ORIG, W_NEW, role="mechanism", problem="says end twice", role_note="n", faults=[2],
                  restated_from=[], repeated_at=[{"cut": "end", "line": "same passage"}], loosened=[])
        out = er.facts(report(e))[0]
        self.assertEqual(set(out), set(er.FACT_FIELDS))
        self.assertNotIn("says end twice", json.dumps(out))


class BlindTest(unittest.TestCase):
    def test_judge_file_carries_no_labels_and_key_maps_back(self):
        items, key = er.blind(report(entry(3, W_ORIG, W_NEW), entry(4, G_ORIG, G_NEW)), random.Random(1))
        text = json.dumps(items)
        self.assertNotIn("original", text)
        self.assertNotIn("rewrite", text)
        for it in items:
            k = key[str(it["line"])]
            self.assertEqual(sorted(k.values()), ["original", "rewrite"])
            self.assertEqual(sorted(it["versions"]), ["A", "B"])

    def test_order_is_shuffled(self):
        firsts = {er.blind(report(entry(3, W_ORIG, W_NEW)), random.Random(s))[1]["3"]["A"] for s in range(20)}
        self.assertEqual(firsts, {"original", "rewrite"})


def passing(line, key_a="rewrite"):
    """Inputs under which the rewrite at `line` passes every check."""
    key = {str(line): {"A": key_a, "B": "original" if key_a == "rewrite" else "rewrite"}}
    fc = [{"line": line, "differences": [{"what": "x", "class": "same_passage_repeat", "evidence": "y"}],
           "verdict": "pass"}]
    bl = [{"line": line, "prefer": "A", "strength": "clear", "why": "w"}]
    co = [{"line": line, "answers": [{"q": "Q1", "effort": "had to reread"}]}]
    cw = [{"line": line, "answers": [{"q": "Q1", "effort": "easy"}]}]
    return fc, bl, key, co, cw


class DecideTest(unittest.TestCase):
    R = report(entry(3, W_ORIG, W_NEW))

    def run_decide(self, fc, bl, key, co, cw, problems=None):
        return er.decide(self.R, problems or {}, fc, bl, key, co, cw)["results"][0]

    def test_all_checks_pass(self):
        r = self.run_decide(*passing(3))
        self.assertTrue(r["accepted"], r["failures"])
        self.assertEqual(r["manifest"], "framing")

    def test_restated_fact_makes_the_change_factual(self):
        fc, bl, key, co, cw = passing(3)
        fc[0]["differences"].append({"what": "added", "class": "restated", "evidence": "line 6"})
        r = self.run_decide(fc, bl, key, co, cw)
        self.assertTrue(r["accepted"])
        self.assertEqual(r["manifest"], "factual")

    def test_failing_fact_class_rejects(self):
        for cls in ["lost", "invented", "false_or_misleading", "editor_note_in_text", "something_else"]:
            fc, bl, key, co, cw = passing(3)
            fc[0]["differences"].append({"what": "w", "class": cls, "evidence": "e"})
            fc[0]["verdict"] = "pass"      # a wrong verdict from the checker does not rescue it
            self.assertFalse(self.run_decide(fc, bl, key, co, cw)["accepted"], cls)

    def test_fail_verdict_alone_rejects(self):
        fc, bl, key, co, cw = passing(3)
        fc[0]["verdict"] = "fail"
        self.assertFalse(self.run_decide(fc, bl, key, co, cw)["accepted"])

    def test_blind_preference_for_original_rejects_and_equal_passes(self):
        fc, bl, key, co, cw = passing(3, key_a="original")    # judge picked A, which is the original
        r = self.run_decide(fc, bl, key, co, cw)
        self.assertFalse(r["accepted"])
        self.assertIn("prefers the original", r["failures"][0])
        bl[0]["prefer"] = "equal"
        self.assertTrue(self.run_decide(fc, bl, key, co, cw)["accepted"])

    def test_cold_reader_doing_worse_rejects(self):
        fc, bl, key, co, cw = passing(3)
        cw[0]["answers"][0]["effort"] = "partly"
        r = self.run_decide(fc, bl, key, co, cw)
        self.assertFalse(r["accepted"])
        self.assertIn("did worse", r["failures"][0])
        cw[0]["answers"] = []                       # a missing answer counts as "could not"
        self.assertFalse(self.run_decide(fc, bl, key, co, cw)["accepted"])

    def test_missing_verdicts_reject(self):
        fc, bl, key, co, cw = passing(3)
        self.assertFalse(self.run_decide([], bl, key, co, cw)["accepted"])
        self.assertFalse(self.run_decide(fc, [], key, co, cw)["accepted"])

    def test_no_questions_means_no_cold_comparison(self):
        fc, bl, key, _, _ = passing(3)
        self.assertTrue(self.run_decide(fc, bl, key, [], [])["accepted"])

    def test_check_problems_reject(self):
        r = self.run_decide(*passing(3), problems={3: ["word budget"]})
        self.assertFalse(r["accepted"])


class ApplyTest(unittest.TestCase):
    def test_replaces_each_original(self):
        out = er.apply(LESSON, [(W_ORIG, W_NEW), (G_ORIG, G_NEW)])
        self.assertIn(W_NEW, out)
        self.assertIn(G_NEW, out)
        self.assertNotIn(W_ORIG, out)

    def test_rewrite_containing_another_original_is_not_rewritten_again(self):
        out = er.apply(LESSON, [(G_ORIG, G_ORIG + " " + G_ORIG), (W_ORIG, W_NEW)])
        self.assertEqual(out.count(G_ORIG), 2)

    def test_refuses_when_not_found_exactly_once(self):
        with self.assertRaises(ValueError):
            er.apply(LESSON, [("widget", "thing")])
        with self.assertRaises(ValueError):
            er.apply(LESSON, [("absent", "x")])

    def test_refuses_overlap(self):
        with self.assertRaises(ValueError):
            er.apply(LESSON, [(W_ORIG, W_NEW), ("long thin rod, the **rod**. It turns.\n- **Gadget", "x")])

    def test_later_decision_file_wins(self):
        first = {"results": [{"line": 3, "accepted": False, "original": W_ORIG, "rewrite": "bad"}]}
        repair = {"results": [{"line": 3, "accepted": True, "original": W_ORIG, "rewrite": W_NEW}]}
        self.assertEqual([r["rewrite"] for r in er.accepted([first, repair])], [W_NEW])
        self.assertEqual(er.accepted([repair, first]), [])

    def test_cli_apply_keeps_line_ends_and_refuses_without_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            lesson = Path(tmp) / "X1.md"
            lesson.write_bytes(LESSON.replace("\n", "\r\n").encode("utf-8"))
            dec = Path(tmp) / "d.json"
            dec.write_text(json.dumps({"results": [{"line": 4, "accepted": True, "original": G_ORIG,
                                                    "rewrite": G_NEW}]}), encoding="utf-8")
            def run(*a):
                with redirect_stdout(io.StringIO()):
                    return er.main(list(a))
            self.assertEqual(run("apply", str(lesson), str(dec), "--dry-run"), 0)
            self.assertIn(G_ORIG.encode(), lesson.read_bytes())
            self.assertEqual(run("apply", str(lesson), str(dec)), 0)
            data = lesson.read_bytes()
            self.assertIn(G_NEW.encode() + b"\r\n", data)
            before = data
            self.assertEqual(run("apply", str(lesson), str(dec)), 1)   # original no longer there
            self.assertEqual(lesson.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
