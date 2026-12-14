import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import quality
import study
from study import (load_course, load_banks, validate, next_due, proficiency, record,
                   load_attempts, concept_history, domains)


def day(offset):
    """ISO timestamp `offset` days from today (negative = past)."""
    return (date.today() + timedelta(days=offset)).isoformat() + "T12:00:00+00:00"


def att(offset, qtype="mechanism", score=2, hints=0, mode="assess", qid=None, concepts=("c",)):
    return {"date": day(offset), "question_type": qtype, "score": score, "hints": hints,
            "mode": mode, "question_id": qid or f"{qtype}-{offset}-{score}", "concept_ids": list(concepts)}


MINI_COURSE = {
    "id": "mini", "title": "Mini", "goal": "test",
    "modules": [{"id": "M1", "title": "m", "status": "draft", "lesson_ids": ["L1"]}],
    "concepts": [{"id": "a", "title": "A", "prerequisites": []},
                 {"id": "b", "title": "B", "prerequisites": ["a"]}],
    "lessons": [{"id": "L1", "module_id": "M1", "title": "l", "status": "review_candidate",
                 "concept_ids": ["a", "b"], "prerequisite_lesson_ids": [],
                 "objectives": [{"id": "L1-O1", "text": "x", "concept_ids": ["a"]},
                                {"id": "L1-O2", "text": "y", "concept_ids": ["b"]}],
                 "lesson_file": "lessons/L1.md", "assessment_file": "assessments/L1.json"}],
}
MINI_BANK = {"lesson_id": "L1", "questions": [
    {"id": "Q1", "type": "unit", "difficulty": 1, "concept_ids": ["a"], "objective_ids": ["L1-O1"],
     "prompt": "p", "answer_criteria": ["c"], "common_misconceptions": ["m"]},
    {"id": "Q2", "type": "mechanism", "difficulty": 2, "concept_ids": ["a", "b"], "objective_ids": ["L1-O2"],
     "prompt": "p", "answer_criteria": ["c"], "common_misconceptions": ["m"]},
    {"id": "Q3", "type": "transfer", "difficulty": 3, "concept_ids": ["b"], "objective_ids": ["L1-O2"],
     "prompt": "p", "answer_criteria": ["c"], "common_misconceptions": ["m"]},
]}


PASS_ROUND = {"validator": {"kind": "test", "model": "none"}, "sources_used": [],
              "gates": {"A": "PASS", "B": "PASS", "C": "PASS", "D": "PASS"}, "outcome": "PASS", "findings": []}


def approve(folder, lid):
    """Record a passing validation round + decision for a sandbox lesson."""
    _, course = load_course(folder.name, folder)
    quality.add_round(folder, course, lid, copy.deepcopy(PASS_ROUND), (True, "PASS"))
    quality.decide(folder, course, lid)


class Sandbox(unittest.TestCase):
    """Runs against a temporary course dir and attempts log; never touches real state."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.courses = root / "courses"
        self.log = root / "state" / "attempts.jsonl"
        self.write_course(MINI_COURSE, MINI_BANK)
        patches = [mock.patch.object(study, "COURSE_DIR", self.courses), mock.patch.object(study, "LOG", self.log)]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.tmp.cleanup)

    def write_course(self, course, bank, lesson_text="Objectives L1-O1 and L1-O2"):
        folder = self.courses / "mini"
        (folder / "lessons").mkdir(parents=True, exist_ok=True)
        (folder / "assessments").mkdir(parents=True, exist_ok=True)
        (folder / "curriculum.json").write_text(json.dumps(course), encoding="utf-8")
        (folder / "assessments" / "L1.json").write_text(json.dumps(bank), encoding="utf-8")
        (folder / "lessons" / "L1.md").write_text(lesson_text, encoding="utf-8")

    def quiet_validate(self):
        with redirect_stdout(io.StringIO()):
            return validate("mini")


class ProgressTests(Sandbox):
    def put(self, *events):
        self.log.parent.mkdir(parents=True, exist_ok=True)
        with self.log.open("a", encoding="utf-8") as f:
            for e in events:
                f.write(json.dumps({"domain": "mini", **e}) + "\n")

    def out(self, **kw):
        buf = io.StringIO()
        with redirect_stdout(buf):
            study.progress("mini", **kw)
        return buf.getvalue()

    def test_level_mapping_and_titles(self):
        self.put(att(-20, "unit", 1, concepts=("a",)),
                 att(-1, "mechanism", 2, qid="x1", concepts=("b",)))
        text = self.out()
        self.assertIn("Level 1 – Recognise the parts and terms", text)
        self.assertIn("Level 2 – Explain and predict with some help", text)
        self.assertIn("\n  A\n", text)          # human title, not id
        self.assertIn("0 of 2 topics", text)

    def test_unseen_applied_retained(self):
        self.put(att(-10, "mechanism", 2, qid="m1", concepts=("a",)), att(-9, "transfer", 2, qid="t1", concepts=("a",)),
                 att(-1, "integration", 2, qid="i1", concepts=("a",)))
        text = self.out()
        self.assertIn("Level 4 – Still solid a week or more later", text)
        self.assertIn("Level 0 – New", text)
        self.assertIn("1 of 2 topics", text)

    def test_lapse_shows_revisit_and_level_two(self):
        self.put(att(-10, "mechanism", 2, qid="m1", concepts=("a",)), att(-9, "transfer", 2, qid="t1", concepts=("a",)),
                 att(-1, "integration", 1, qid="i1", concepts=("a",)))
        text = self.out()
        self.assertIn("Level 2", text)
        self.assertIn("revisit", text)
        self.assertIn("review due", text)

    def test_teach_back_flag(self):
        tb = att(-1, "mechanism", 2, qid="tb", concepts=("a",))
        tb["demands"] = ["teach-back"]
        helped = att(-1, "mechanism", 2, hints=1, qid="tb2", concepts=("b",))
        helped["demands"] = ["teach-back"]
        self.put(tb, helped)
        text = self.out()
        self.assertEqual(text.count("explained to someone else: yes"), 1)
        self.assertEqual(text.count("explained to someone else: not yet"), 1)

    def test_no_scores_or_tallies(self):
        self.put(att(-3, "unit", 1, hints=2, concepts=("a",)), att(-1, "mechanism", 2, qid="m", concepts=("b",)))
        text = self.out()
        for banned in ("score", "hint", "scaffold", "U/M/I/T", "D1", "D2", "D3", "1/0/0"):
            self.assertNotIn(banned, text)

    def test_lesson_filter_and_unknown(self):
        self.assertIn("Target: Level 3", self.out(lesson="L1"))
        with self.assertRaises(ValueError):
            self.out(lesson="nope")

    def test_teach_back_accepted_as_adhoc_demand_with_depth(self):
        record("mini", None, 2, 0, None, "", qtype="mechanism", concepts=["a"], asked="Explain it to me",
               depth="D1", demands=["teach-back", "explain"])
        self.assertIn("teach-back", load_attempts()[0]["demands"])


class RealCourseTests(unittest.TestCase):
    def test_every_course_validates(self):
        with redirect_stdout(io.StringIO()):
            for d in domains():
                validate(d)

    def test_real_banks_cover_all_four_classes(self):
        folder, course = load_course("engine-mechanics")
        types = {q["type"] for q in load_banks(folder, course).values()}
        self.assertTrue({"unit", "mechanism", "integration", "transfer"} <= types)


class ValidationTests(Sandbox):
    def test_mini_course_passes(self):
        self.assertEqual(self.quiet_validate(), [])

    def test_objective_without_assessment_fails(self):
        bank = copy.deepcopy(MINI_BANK)
        for q in bank["questions"]:
            q["objective_ids"] = ["L1-O1"]
        self.write_course(MINI_COURSE, bank)
        with self.assertRaisesRegex(ValueError, "objectives without any assessment item"):
            self.quiet_validate()

    def test_question_with_unknown_objective_fails(self):
        bank = copy.deepcopy(MINI_BANK)
        bank["questions"][0]["objective_ids"] = ["L9-O9"]
        self.write_course(MINI_COURSE, bank)
        with self.assertRaisesRegex(ValueError, "must reference objectives"):
            self.quiet_validate()

    def test_objective_missing_from_lesson_text_fails(self):
        self.write_course(MINI_COURSE, MINI_BANK, lesson_text="only L1-O1")
        with self.assertRaisesRegex(ValueError, "L1-O2 is not referenced"):
            self.quiet_validate()

    def test_concept_prerequisite_not_taught_fails(self):
        course = copy.deepcopy(MINI_COURSE)
        course["lessons"][0]["concept_ids"] = ["b"]
        course["lessons"][0]["objectives"] = [{"id": "L1-O1", "text": "x", "concept_ids": ["b"]}]
        bank = {"lesson_id": "L1", "questions": [dict(q, concept_ids=["b"], objective_ids=["L1-O1"]) for q in MINI_BANK["questions"]]}
        self.write_course(course, bank)
        with self.assertRaisesRegex(ValueError, "needs \\['a'\\]"):
            self.quiet_validate()

    def test_concept_cycle_fails(self):
        course = copy.deepcopy(MINI_COURSE)
        course["concepts"][0]["prerequisites"] = ["b"]
        self.write_course(course, MINI_BANK)
        with self.assertRaisesRegex(ValueError, "Circular"):
            self.quiet_validate()

    def test_bad_difficulty_fails(self):
        bank = copy.deepcopy(MINI_BANK)
        bank["questions"][0]["difficulty"] = 7
        self.write_course(MINI_COURSE, bank)
        with self.assertRaisesRegex(ValueError, "difficulty"):
            self.quiet_validate()

    def test_draft_outline_needs_no_bank(self):
        course = copy.deepcopy(MINI_COURSE)
        course["lessons"][0].update(status="draft_outline", assessment_file=None, objectives=[])
        self.write_course(course, MINI_BANK, lesson_text="outline")
        self.assertEqual(self.quiet_validate(), [])


class AdvancementTests(unittest.TestCase):
    """Proficiency comes only from recorded evidence, with the stated thresholds."""

    def level(self, history):
        return proficiency(history)[0]

    def test_no_evidence_is_unseen(self):
        self.assertEqual(self.level([]), "unseen")

    def test_only_incorrect_is_attempted_not_credited(self):
        self.assertEqual(self.level([att(-1, score=0)]), "attempted")

    def test_unit_only_success_is_recognition(self):
        self.assertEqual(self.level([att(-2, "unit"), att(-1, "unit")]), "recognition")

    def test_single_independent_mechanism_is_not_applied(self):
        self.assertEqual(self.level([att(-1, "mechanism")]), "developing")

    def test_two_independent_mechanism_without_transfer_is_not_applied(self):
        self.assertEqual(self.level([att(-2, "mechanism"), att(-1, "mechanism", qid="other")]), "developing")

    def test_independent_mechanism_plus_transfer_is_applied(self):
        self.assertEqual(self.level([att(-2, "mechanism"), att(-1, "transfer")]), "applied")

    def test_same_item_twice_does_not_count_as_two_demonstrations(self):
        h = [att(-2, "transfer", qid="Q5"), att(-1, "transfer", qid="Q5")]
        self.assertEqual(self.level(h), "developing")

    def test_practice_mode_only_is_not_applied(self):
        h = [att(-2, "mechanism", mode="practice"), att(-1, "transfer", mode="practice")]
        self.assertEqual(self.level(h), "developing")

    def test_retained_requires_spaced_independent_repeat(self):
        h = [att(-10, "mechanism"), att(-10, "transfer"), att(0, "integration", mode="review")]
        self.assertEqual(self.level(h), "retained")
        h_short = [att(-3, "mechanism"), att(-3, "transfer"), att(0, "integration", mode="review")]
        self.assertEqual(self.level(h_short), "applied")

    def test_failed_review_lapses_to_developing(self):
        h = [att(-10, "mechanism"), att(-9, "transfer"), att(0, "mechanism", score=0, mode="review", qid="r")]
        level, _, lapsed = proficiency(h)
        self.assertEqual(level, "developing")
        self.assertTrue(lapsed)

    def test_legacy_entry_without_mode_counts_as_assess(self):
        legacy = [{k: v for k, v in a.items() if k != "mode"} for a in (att(-2, "mechanism"), att(-1, "transfer"))]
        self.assertEqual(self.level(legacy), "applied")


class HintTests(unittest.TestCase):
    def test_correct_with_hint_is_assisted_not_independent(self):
        h = [att(-2, "mechanism", hints=1), att(-1, "transfer", hints=2)]
        self.assertEqual(proficiency(h)[0], "developing")

    def test_hinted_success_does_not_extend_review_interval(self):
        self.assertEqual(next_due([att(-1, hints=1)]), date.today())

    def test_hinted_answer_in_review_is_a_lapse(self):
        h = [att(-10, "mechanism"), att(-9, "transfer"), att(0, "mechanism", hints=1, mode="review", qid="r")]
        self.assertTrue(proficiency(h)[2])


class ReviewScheduleTests(unittest.TestCase):
    def test_unseen_is_due_immediately(self):
        self.assertEqual(next_due([]), date.min)

    def test_first_success_reviews_next_day(self):
        self.assertEqual(next_due([att(-1)]), date.today())

    def test_successes_on_separate_days_expand_interval(self):
        self.assertEqual(next_due([att(-4), att(-1)]), date.today() + timedelta(days=2))

    def test_same_day_repeats_do_not_count_as_spacing(self):
        self.assertEqual(next_due([att(-1), att(-1)]), date.today())

    def test_failure_resets_streak(self):
        self.assertEqual(next_due([att(-20), att(-10), att(-1, score=1)]), date.today())

    def test_any_miss_on_a_day_makes_the_day_a_miss(self):
        self.assertEqual(next_due([att(-1), att(-1, score=0)]), date.today())


class PersistenceTests(Sandbox):
    def test_record_round_trip_bank_item(self):
        record("mini", "Q2", 2, 0, None, "note", mode="assess", response="answer", misconceptions=["m1"])
        [entry] = load_attempts()
        self.assertEqual(entry["question_id"], "Q2")
        self.assertEqual(entry["concept_ids"], ["a", "b"])
        self.assertIsNone(entry["confidence"])           # not invented when not given
        self.assertEqual(entry["misconceptions"], ["m1"])
        self.assertTrue(entry["learner_confirmed"])
        self.assertEqual(len(concept_history(load_attempts(), "mini", "b")), 1)

    def test_record_appends_not_overwrites(self):
        record("mini", "Q1", 2, 0, 4, "")
        record("mini", "Q1", 0, 0, 2, "")
        self.assertEqual([a["score"] for a in load_attempts()], [2, 0])

    def test_adhoc_diagnostic_item(self):
        record("mini", None, 1, 1, 3, "", mode="diagnostic", qtype="mechanism", concepts=["a"],
               asked="Why does X?", criteria="names Y")
        [entry] = load_attempts()
        self.assertEqual((entry["source"], entry["question_id"], entry["mode"]), ("adhoc", None, "diagnostic"))
        self.assertEqual(self.quiet_validate(), [])

    def test_adhoc_requires_wording_type_and_concepts(self):
        with self.assertRaises(ValueError):
            record("mini", None, 2, 0, None, "", qtype="mechanism", concepts=["a"])
        with self.assertRaises(ValueError):
            record("mini", None, 2, 0, None, "", qtype="mechanism", concepts=["zzz"], asked="q")

    def test_rejects_unknown_question_and_bad_values(self):
        for kwargs in ({"qid": "Q99", "score": 2}, {"qid": "Q1", "score": 3}, {"qid": "Q1", "score": 2, "confidence": 9},
                       {"qid": "Q1", "score": 2, "hints": -1}):
            with self.assertRaises(ValueError):
                record("mini", **kwargs)
        with self.assertRaises(ValueError):
            record("mini", "Q1", 2, mode="vibes")
        self.assertEqual(load_attempts(), [])

    def test_evidence_accumulates_across_sessions(self):
        t0 = datetime.now(timezone.utc) - timedelta(days=9)
        record("mini", "Q2", 2, now=t0)
        record("mini", "Q3", 2, now=t0)
        record("mini", "Q2", 2, mode="review", asked="new variant wording")
        self.assertEqual(proficiency(concept_history(load_attempts(), "mini", "b"))[0], "retained")

    def test_validate_rejects_malformed_log(self):
        self.log.parent.mkdir(parents=True, exist_ok=True)
        self.log.write_text('{"domain": "mini", "date": "2026-01-01T00:00:00+00:00", "score": 5, '
                            '"question_type": "unit", "concept_ids": ["a"]}\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "bad score"):
            self.quiet_validate()

    def test_cli_record_requires_confirmation(self):
        argv = ["study.py", "record", "--domain", "mini", "--question", "Q1", "--score", "2"]
        with mock.patch("sys.argv", argv), redirect_stdout(io.StringIO()), \
                mock.patch("sys.stderr", io.StringIO()), self.assertRaises(SystemExit):
            study.main()
        self.assertEqual(load_attempts(), [])


class SourcesTests(Sandbox):
    """Course source catalog and claims ledger: structure, links to lessons, gating of 'reviewed'."""

    CATALOG = {"course": "mini", "sources": [
        {"id": "book", "title": "B", "role": "theory", "license": "personal copy", "use_for": "x",
         "files": [{"path": "book/b.pdf", "text": "book/b.txt"}]},
        {"id": "manual", "title": "M", "role": "engine-specific", "license": "oem", "use_for": "y", "files": []}]}

    def write_sources(self, catalog=None, claims=None):
        folder = self.courses / "mini"
        (folder / "sources").mkdir(parents=True, exist_ok=True)
        (folder / "sources" / "catalog.json").write_text(json.dumps(catalog or self.CATALOG), encoding="utf-8")
        if claims is not None:
            (folder / "claims").mkdir(exist_ok=True)
            (folder / "claims" / "L1.json").write_text(json.dumps({"lesson_id": "L1", "claims": claims}), encoding="utf-8")
        return folder

    def claim(self, status="verified", cites=({"source": "book", "loc": "p. 12"},), note="why"):
        return {"id": "L1-C1", "text": "t", "status": status, "citations": list(cites), "note": note}

    def set_status(self, status):
        course = copy.deepcopy(MINI_COURSE)
        course["lessons"][0]["status"] = status
        self.write_course(course, MINI_BANK)

    def test_valid_catalog_and_claims_pass(self):
        self.write_sources(claims=[self.claim()])
        self.assertEqual(self.quiet_validate(), [])

    def test_unknown_source_in_claim_fails(self):
        self.write_sources(claims=[self.claim(cites=[{"source": "nope", "loc": "p. 1"}])])
        with self.assertRaisesRegex(ValueError, "unknown source"):
            self.quiet_validate()

    def test_citation_without_location_fails(self):
        self.write_sources(claims=[self.claim(cites=[{"source": "book", "loc": ""}])])
        with self.assertRaisesRegex(ValueError, "location"):
            self.quiet_validate()

    def test_verified_without_citation_fails(self):
        self.write_sources(claims=[self.claim(cites=[])])
        with self.assertRaisesRegex(ValueError, "needs at least one"):
            self.quiet_validate()

    def test_reasoning_requires_the_chain(self):
        self.write_sources(claims=[self.claim(status="reasoning", cites=[], note="")])
        with self.assertRaisesRegex(ValueError, "needs a note"):
            self.quiet_validate()

    def test_bad_role_and_escaping_paths_fail(self):
        bad = copy.deepcopy(self.CATALOG); bad["sources"][0]["role"] = "vibes"
        self.write_sources(catalog=bad)
        with self.assertRaisesRegex(ValueError, "role"):
            self.quiet_validate()
        bad = copy.deepcopy(self.CATALOG); bad["sources"][0]["files"][0]["path"] = "../../secret.pdf"
        self.write_sources(catalog=bad)
        with self.assertRaisesRegex(ValueError, "relative"):
            self.quiet_validate()

    def test_reviewed_lesson_needs_ledger_without_open_claims(self):
        self.set_status("reviewed")
        self.write_sources()
        with self.assertRaisesRegex(ValueError, "no claims ledger"):
            self.quiet_validate()
        self.write_sources(claims=[self.claim(status="unverified", cites=[])])
        with self.assertRaisesRegex(ValueError, "open claims"):
            self.quiet_validate()
        self.write_sources(claims=[self.claim()])
        with self.assertRaisesRegex(ValueError, "no current validation approval"):
            self.quiet_validate()
        approve(self.courses / "mini", "L1")
        self.assertEqual(self.quiet_validate(), [])

    def test_sources_report_detects_missing_and_hash_mismatch(self):
        folder = self.write_sources()
        with redirect_stdout(io.StringIO()):
            rows = {r[0]: r for r in study.sources_report("mini")}
        self.assertEqual(rows["book"][2], "check")
        self.assertEqual(rows["manual"][2], "not acquired")
        f = folder / "sources" / "files" / "book"; f.mkdir(parents=True)
        (f / "b.pdf").write_bytes(b"%PDF-1.4 fake"); (f / "b.txt").write_text("[[page 1]]\nx", encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            rows = {r[0]: r for r in study.sources_report("mini", record_hashes=True)}
        self.assertEqual(rows["book"][2], "ok")
        self.assertIn("sha256", json.loads((folder / "sources" / "catalog.json").read_text())["sources"][0]["files"][0])
        (f / "b.pdf").write_bytes(b"%PDF-1.4 changed")
        with redirect_stdout(io.StringIO()):
            rows = {r[0]: r for r in study.sources_report("mini")}
        self.assertTrue(any("HASH MISMATCH" in n for n in rows["book"][3]))


if __name__ == "__main__":
    unittest.main()
