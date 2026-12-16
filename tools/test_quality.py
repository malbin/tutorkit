"""Tests for depth profiles, curriculum spines, crosswalk, versioned evidence, validation reports,
calibration and learner-evidence insights. All tests use temporary sandboxes or read-only real files."""
import copy
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

import quality
import study

REPO = Path(__file__).resolve().parent.parent
REAL = REPO / "courses" / "engine-mechanics"

LESSON_MD = """# L1
## Orientation
x
## Objectives
L1-O1 L1-O2
## Prerequisites and warm-up
x
## Core definitions
x
## Core mechanism
x
## Worked → partially guided → independent
x
## Counterexamples and boundary conditions
x
## Common misconceptions
x
## Advancement criteria
x
## References
x
"""

COURSE = {
    "id": "d2", "title": "D2 mini", "goal": "test", "target_depth": "D2",
    "spines": ["spine/s.json"],
    "modules": [{"id": "M1", "title": "m", "status": "draft", "lesson_ids": ["L1"], "spine_refs": ["src/u1"]},
                {"id": "M2", "title": "m2", "status": "draft", "lesson_ids": [], "spine_refs": ["src/u2"]}],
    "concepts": [{"id": "a", "title": "A", "prerequisites": []}, {"id": "b", "title": "B", "prerequisites": ["a"]}],
    "lessons": [{"id": "L1", "module_id": "M1", "title": "l", "status": "review_candidate", "spine_refs": ["src/u1"],
                 "concept_ids": ["a", "b"], "prerequisite_lesson_ids": [],
                 "objectives": [
                     {"id": "L1-O1", "version": 1, "depth": "D1", "role": "foundation", "text": "compute a",
                      "concept_ids": ["a"], "taught_in": ["Core definitions"]},
                     {"id": "L1-O2", "version": 1, "depth": "D2", "text": "predict b under change",
                      "concept_ids": ["b"], "taught_in": ["Core mechanism"], "requires": ["L1-O1"]}],
                 "lesson_file": "lessons/L1.md", "assessment_file": "assessments/L1.json"}],
}
BANK = {"lesson_id": "L1", "questions": [
    {"id": "Q1", "type": "unit", "difficulty": 1, "version": 1, "depth": "D1", "demands": ["compute"],
     "concept_ids": ["a"], "objective_ids": ["L1-O1"], "prompt": "compute it", "answer_criteria": ["c"], "common_misconceptions": ["m"]},
    {"id": "Q2", "type": "mechanism", "difficulty": 2, "version": 1, "depth": "D2", "demands": ["explain", "predict-change"],
     "concept_ids": ["a", "b"], "objective_ids": ["L1-O2"], "prompt": "why", "answer_criteria": ["c"], "common_misconceptions": ["m"]},
    {"id": "Q3", "type": "transfer", "difficulty": 3, "version": 1, "depth": "D2", "demands": ["tradeoff", "diagnose"],
     "concept_ids": ["b"], "objective_ids": ["L1-O2"], "prompt": "new case", "answer_criteria": ["c"], "common_misconceptions": ["m"]},
]}
SPINE = {"schema": 1, "id": "src", "kind": "website", "title": "Source course", "url": "https://example.org/c",
         "units": [{"id": "u1", "seq": 1, "title": "One", "url": "https://example.org/c/1"},
                   {"id": "u2", "seq": 2, "title": "Two", "url": "https://example.org/c/2"}],
         "deviations": []}
PASS_ROUND = {"validator": {"kind": "test", "model": "none"}, "sources_used": [],
              "gates": {"A": "PASS", "B": "PASS", "C": "PASS", "D": "PASS"}, "outcome": "PASS", "findings": []}
MAJOR = {"gate": "A", "severity": "major", "artifact": "lessons/L1.md:3", "description": "wrong claim",
         "evidence": "src p.1", "correction": "fix it"}


def day(offset):
    return (date.today() + timedelta(days=offset)).isoformat() + "T12:00:00+00:00"


class Box(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.courses = self.root / "courses"
        self.log = self.root / "state" / "attempts.jsonl"
        self.folder = self.courses / "d2"
        self.write()
        for p in (mock.patch.object(study, "COURSE_DIR", self.courses), mock.patch.object(study, "LOG", self.log)):
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.tmp.cleanup)

    def write(self, course=None, bank=None, spine=None, md=LESSON_MD):
        f = self.folder
        for sub in ("lessons", "assessments", "spine"):
            (f / sub).mkdir(parents=True, exist_ok=True)
        (f / "curriculum.json").write_text(json.dumps(course or COURSE), encoding="utf-8")
        (f / "assessments" / "L1.json").write_text(json.dumps(bank or BANK), encoding="utf-8")
        (f / "spine" / "s.json").write_text(json.dumps(spine or SPINE), encoding="utf-8")
        (f / "lessons" / "L1.md").write_text(md, encoding="utf-8")

    def course(self):
        return copy.deepcopy(COURSE)

    def bank(self):
        return copy.deepcopy(BANK)

    def check(self):
        with redirect_stdout(io.StringIO()):
            return study.validate("d2")

    def loaded(self):
        return study.load_course("d2")


class DepthTests(Box):
    def test_valid_d2_course_passes(self):
        self.assertEqual([w for w in self.check() if "claim references" not in w], [])

    def test_d2_objective_assessed_only_by_definitions_fails(self):
        b = self.bank()
        for q in b["questions"][1:]:
            q.update(depth="D0", demands=["recall"])
        self.write(bank=b)
        with self.assertRaisesRegex(ValueError, r"L1-O2 \(D2\) has no assessment item rated D2"):
            self.check()

    def test_item_cannot_claim_more_depth_than_its_demands(self):
        b = self.bank()
        b["questions"][1]["demands"] = ["recall", "describe"]
        self.write(bank=b)
        with self.assertRaisesRegex(ValueError, "deepest demand only supports D0"):
            self.check()

    def test_core_objective_below_target_is_not_silently_lowered(self):
        c = self.course()
        c["lessons"][0]["objectives"][1]["depth"] = "D1"
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "core objective at D1, below lesson target D2"):
            self.check()

    def test_lesson_needs_a_core_objective_at_target(self):
        c = self.course()
        c["lessons"][0]["objectives"][1].update(depth="D1", role="foundation")
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "no core objective at its target depth"):
            self.check()

    def test_missing_instructional_coverage_fails(self):
        c = self.course()
        c["lessons"][0]["objectives"][0]["taught_in"] = []
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "no instructional coverage"):
            self.check()
        c["lessons"][0]["objectives"][0]["taught_in"] = ["Shop connection"]
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "not found in lessons/L1.md"):
            self.check()

    def test_required_sections_follow_the_depth(self):
        self.write(md=LESSON_MD.replace("## Counterexamples and boundary conditions", "## Notes"))
        with self.assertRaisesRegex(ValueError, "counterexample\\|boundary"):
            self.check()

    def test_raising_target_to_d3_changes_requirements(self):
        c = self.course()
        c["target_depth"] = "D3"
        c["lessons"][0]["objectives"][1]["depth"] = "D3"
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "assumption\\|limitation"):
            self.check()

    def test_lesson_override_needs_rationale(self):
        c = self.course()
        c["lessons"][0]["target_depth"] = "D1"
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "without depth_rationale"):
            self.check()

    def test_objective_prerequisite_must_exist_and_be_reachable(self):
        c = self.course()
        c["lessons"][0]["objectives"][1]["requires"] = ["L9-O9"]
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "requires unknown objective"):
            self.check()

    def test_cyclic_objective_prerequisites_fail(self):
        c = self.course()
        c["lessons"][0]["objectives"][0]["requires"] = ["L1-O2"]
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "Circular objective prerequisite"):
            self.check()

    def test_real_d1_variant_passes_d1_and_fails_d2(self):
        variant = json.loads((REAL / "spine" / "U03-L03-D1-variant.json").read_text(encoding="utf-8"))
        text = (REAL / "lessons" / "L03.md").read_text(encoding="utf-8")
        items = variant["items"]
        lesson = dict(variant["lesson"], lesson_file="lessons/L03.md")
        quality.check_depth({"target_depth": "D1"}, dict(lesson, target_depth=None), text, items)
        with self.assertRaisesRegex(ValueError, "D1, below lesson target D2|no assessment item rated D2"):
            quality.check_depth({"target_depth": "D2"}, dict(lesson, target_depth=None), text, items)

    def test_leakage_heuristic(self):
        q = {"id": "Q", "prompt": "Because the lever arm is zero at TDC, what torque results?",
             "answer_criteria": ["the lever arm is zero at TDC so torque is zero"]}
        self.assertTrue(quality.leakage_warnings(q))
        self.assertFalse(quality.leakage_warnings({"id": "Q", "prompt": "What torque at TDC?", "answer_criteria": ["zero"]}))


class SpineTests(Box):
    def test_unresolved_ref_fails(self):
        c = self.course()
        c["modules"][0]["spine_refs"] = ["src/u9"]
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "does not resolve"):
            self.check()

    def test_mapped_unit_must_be_referenced(self):
        c = self.course()
        c["modules"][1]["spine_refs"] = []
        c["modules"][1].update(supplemental=True, supplemental_rationale="x")
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "'mapped' but no module or lesson references it"):
            self.check()
        s = copy.deepcopy(SPINE)
        s["units"][1].update(disposition="not_adopted", disposition_rationale="out of scope")
        self.write(course=c, spine=s)
        self.check()

    def test_supplemental_module_needs_rationale(self):
        c = self.course()
        c["modules"].append({"id": "M3", "title": "extra", "status": "draft", "lesson_ids": []})
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "mark it supplemental"):
            self.check()

    def test_inaccessible_unit_records_limitation(self):
        s = copy.deepcopy(SPINE)
        s["units"][1]["access"] = "inaccessible"
        self.write(spine=s)
        with self.assertRaisesRegex(ValueError, "record the limitation"):
            self.check()

    def test_split_and_reorder_need_deviations(self):
        c = self.course()
        c["lessons"].append(dict(copy.deepcopy(c["lessons"][0]), id="L2", status="draft_outline", objectives=[],
                                 assessment_file=None, prerequisite_lesson_ids=["L1"]))
        c["modules"][0]["lesson_ids"].append("L2")
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "without a 'split' or 'expand' deviation"):
            self.check()
        s = copy.deepcopy(SPINE)
        s["deviations"] = [{"id": "DEV-1", "type": "expand", "spine_units": ["src/u1"], "internal": ["L1", "L2"], "rationale": "depth"}]
        self.write(course=c, spine=s)
        self.check()
        c["modules"] = [c["modules"][1], c["modules"][0]]
        self.write(course=c, spine=s)
        with self.assertRaisesRegex(ValueError, "without a 'reorder' deviation"):
            self.check()
        s["deviations"].append({"id": "DEV-2", "type": "reorder", "spine_units": ["src/u2"], "internal": ["M2"], "rationale": "rebuild needs"})
        self.write(course=c, spine=s)
        self.check()

    def test_fingerprint_change_detection(self):
        html = "<html><h1>One</h1><h2>Part A</h2><p>text</p></html>"
        s = copy.deepcopy(SPINE)
        s["units"][0]["fingerprint"] = {"method": "headings-v1", "sha256": quality.fingerprint(["One", "Part A"])}
        self.write(spine=s)
        folder, course = self.loaded()
        rows = dict(quality.spine_check(folder, course, lambda url: html))
        self.assertEqual(rows["src/u1"], "unchanged")
        self.assertTrue(rows["src/u2"].startswith("NEW"))
        rows = dict(quality.spine_check(folder, course, lambda url: html.replace("Part A", "Part B")))
        self.assertTrue(rows["src/u1"].startswith("CHANGED"))

    def test_crosswalk_links_spine_to_evidence(self):
        with redirect_stdout(io.StringIO()):
            study.record("d2", "Q2", 2, mode="assess")
            out = study.crosswalk("d2", as_json=True)
        o2 = out[0]["lessons"][0]["objectives"][1]
        self.assertEqual(out[0]["spine"], ["src/u1"])
        self.assertEqual(o2["items"], ["Q2:mechanism:D2", "Q3:transfer:D2"])
        self.assertEqual(o2["evidence"], {"attempts": 1, "independent_at_depth": 1})


class EvidenceVersionTests(Box):
    def test_attempt_records_objective_versions_and_depth(self):
        e = study.record("d2", "Q2", 2)
        self.assertEqual(e["schema"], 3)
        self.assertEqual(e["item_depth"], "D2")
        self.assertEqual(e["question_version"], 1)
        self.assertEqual(e["objective_refs"][0]["id"], "L1-O2")
        self.assertEqual(e["objective_refs"][0]["version"], 1)

    def test_changed_objective_without_version_bump_is_caught(self):
        study.record("d2", "Q2", 2)
        c = self.course()
        old = copy.deepcopy(c["lessons"][0]["objectives"][1])
        c["lessons"][0]["objectives"][1]["text"] = "predict b under change, quantitatively"
        self.write(course=c)
        with self.assertRaisesRegex(ValueError, "changed since evidence was recorded"):
            self.check()
        o = c["lessons"][0]["objectives"][1]
        o["version"] = 2
        o["history"] = [{"version": 1, "text": old["text"], "depth": old["depth"], "concept_ids": old["concept_ids"],
                         "retired": "2026-11-12", "reason": "made quantitative"}]
        self.write(course=c)
        self.check()                                  # old evidence still resolves against history v1
        self.assertEqual(study.load_attempts()[0]["objective_refs"][0]["version"], 1)

    def test_adhoc_depth_needs_supporting_demands(self):
        with self.assertRaisesRegex(ValueError, "needs --demands that support it"):
            study.record("d2", None, 2, qtype="mechanism", concepts=["a"], asked="q", depth="D2", demands=["recall"])
        e = study.record("d2", None, 2, qtype="mechanism", concepts=["a"], asked="q", depth="D2",
                         demands=["predict-change"], objectives=["L1-O2"], lesson="L1")
        self.assertEqual(e["objective_refs"][0]["id"], "L1-O2")


class DepthProficiencyTests(unittest.TestCase):
    def att(self, offset, qtype, depth, mode="assess", qid=None, score=2, hints=0):
        return {"date": day(offset), "question_type": qtype, "score": score, "hints": hints, "mode": mode,
                "question_id": qid or f"{qtype}-{offset}", "concept_ids": ["c"], "item_depth": depth}

    def test_d1_evidence_cannot_establish_d2(self):
        h = [self.att(-3, "mechanism", "D1"), self.att(-2, "transfer", "D1")]
        level, reasons, _ = study.proficiency(h, "D2")
        self.assertEqual(level, "developing")
        self.assertIn("below D2", reasons[0])
        self.assertEqual(study.proficiency(h, "D1")[0], "applied")

    def test_history_preserved_across_depth_change(self):
        h = [self.att(-3, "mechanism", "D2"), self.att(-2, "integration", "D2")]
        self.assertEqual(study.proficiency(h, "D2")[0], "applied")
        self.assertEqual(study.proficiency(h, "D3")[0], "developing")   # target raised: new evidence needed
        self.assertEqual(study.applied_depth(h), "D2")                   # but the D2 achievement is still visible

    def test_unrated_evidence_counts_without_target_only(self):
        h = [dict(self.att(-3, "mechanism", None)), dict(self.att(-2, "transfer", None))]
        self.assertEqual(study.proficiency(h)[0], "applied")
        self.assertEqual(study.proficiency(h, "D2")[0], "developing")

    def test_scaffolding_is_separate_from_level(self):
        h = [self.att(-3, "mechanism", "D2", hints=2, score=2, mode="practice"),
             self.att(-2, "transfer", "D2", hints=2, score=1, mode="practice")]
        self.assertEqual(study.scaffolding(h), "high")
        self.assertEqual(study.scaffolding([self.att(-1, "mechanism", "D2")]), "low")
        self.assertEqual(study.scaffolding([]), "unknown")


class ValidationReportTests(Box):
    def add(self, data, det=(True, "PASS")):
        folder, course = self.loaded()
        return quality.add_round(folder, course, "L1", copy.deepcopy(data), det)

    def decide(self, **kw):
        folder, course = self.loaded()
        return quality.decide(folder, course, "L1", **kw)

    def state(self):
        folder, course = self.loaded()
        return quality.approval_state(folder, course, "L1")

    def fail_round(self):
        return dict(PASS_ROUND, gates=dict(PASS_ROUND["gates"], A="FAIL"), outcome="FAIL", findings=[dict(MAJOR)])

    def test_pass_round_and_decision_approve(self):
        self.add(PASS_ROUND)
        self.decide()
        self.assertEqual(self.state()["state"], "approved")
        quality.check_report(quality.load_report(self.folder, "L1"))

    def test_blocking_finding_prevents_approval(self):
        with self.assertRaisesRegex(ValueError, "better than the evidence allows"):
            self.add(dict(PASS_ROUND, findings=[dict(MAJOR)]))
        with self.assertRaisesRegex(ValueError, "better than the evidence allows"):
            self.add(PASS_ROUND, det=(False, "deterministic error"))
        self.add(self.fail_round())
        with self.assertRaisesRegex(ValueError, "revise and revalidate"):
            self.decide()
        self.assertEqual(self.state()["state"], "in_progress")

    def test_major_finding_cannot_be_accepted(self):
        self.add(self.fail_round())
        with self.assertRaisesRegex(ValueError, "cannot be accepted"):
            self.add(dict(PASS_ROUND, verified_previous=[{"id": "L1-F001", "status": "accepted", "note": "meh"}]))

    def test_revision_loop_verifies_previous_and_terminates(self):
        self.add(self.fail_round())
        with self.assertRaisesRegex(ValueError, "must re-check previously open finding L1-F001"):
            self.add(PASS_ROUND)
        still = dict(self.fail_round(), findings=[],
                     verified_previous=[{"id": "L1-F001", "status": "open", "note": "not fixed"}])
        self.add(still)
        self.add(still)
        with self.assertRaisesRegex(ValueError, "3 validation rounds used"):
            self.add(still)
        with self.assertRaisesRegex(ValueError, "record notes"):
            self.decide()
        d = self.decide(notes="L1-F001 unresolved after 3 rounds")
        self.assertEqual(d["outcome"], "FAIL")
        self.assertEqual(d["open_findings"], ["L1-F001"])
        self.assertEqual(self.state()["state"], "failed")

    def test_resolved_finding_then_pass(self):
        self.add(self.fail_round())
        r = self.add(dict(PASS_ROUND, verified_previous=[{"id": "L1-F001", "status": "resolved", "note": "fixed p.1"}]))
        self.assertEqual(r["findings"][0]["status"], "resolved")
        self.decide()
        self.assertEqual(self.state()["state"], "approved")

    def test_approved_content_not_silently_replaced(self):
        (self.folder / "claims").mkdir(exist_ok=True)
        (self.folder / "claims" / "L1.json").write_text(json.dumps({"lesson_id": "L1", "claims": []}), encoding="utf-8")
        self.add(PASS_ROUND)
        self.decide()
        c = self.course()
        c["lessons"][0]["status"] = "reviewed"
        self.write(course=c)                      # status is excluded from the hash
        self.check()
        self.write(course=c, md=LESSON_MD + "\nnew unvalidated paragraph\n")
        self.assertEqual(self.state()["state"], "stale")
        with self.assertRaisesRegex(ValueError, "no current validation approval"):
            self.check()
        c["lessons"][0]["status"] = "review_candidate"
        self.write(course=c, md=LESSON_MD + "\nnew unvalidated paragraph\n")
        warns = self.check()
        self.assertTrue(any("changed since its validation approval" in w for w in warns))
        self.add(PASS_ROUND)                      # a new cycle revalidates the revision
        self.decide()
        self.assertEqual(self.state()["state"], "approved")
        self.assertEqual(len(quality.load_report(self.folder, "L1")["cycles"]), 2)

    def test_decision_refused_if_content_changed_after_round(self):
        self.add(PASS_ROUND)
        self.write(md=LESSON_MD + "\nedit\n")
        with self.assertRaisesRegex(ValueError, "content changed after round 1"):
            self.decide()

    def test_report_schema_errors(self):
        with self.assertRaisesRegex(ValueError, "schema 1"):
            quality.check_report({"artifact": "L1"})
        self.add(PASS_ROUND)
        rep = quality.load_report(self.folder, "L1")
        rep["cycles"][0]["rounds"][0]["gates"].pop("D")
        with self.assertRaisesRegex(ValueError, "gates must be A-D"):
            quality.check_report(rep)
        with self.assertRaisesRegex(ValueError, "missing evidence"):
            self.add(dict(PASS_ROUND, outcome="FAIL", findings=[dict(MAJOR, evidence="")]))

    def test_trimmed_history_keeps_finding_ids_above_the_old_maximum(self):
        self.add(dict(self.fail_round(), findings=[dict(MAJOR), dict(MAJOR), dict(MAJOR)]))
        self.add(dict(PASS_ROUND, verified_previous=[{"id": f"L1-F00{i}", "status": "resolved", "note": "fixed"}
                                                     for i in (1, 2, 3)]))
        self.decide()
        note = dict(MAJOR, severity="note")
        self.add(dict(PASS_ROUND, gates=dict(PASS_ROUND["gates"], B="PASS_WITH_NOTES"), outcome="PASS_WITH_NOTES",
                      findings=[note]))
        self.decide()
        rep = quality.load_report(self.folder, "L1")
        rep["cycles"] = rep["cycles"][-1:]           # what trimming the public copy does
        rep["trimmed"] = {"cycles": 1, "last_finding_number": 4}
        with self.assertRaisesRegex(ValueError, "history_note"):
            quality.check_report(rep)
        rep["history_note"] = "1 earlier review cycle was removed."
        quality.check_report(rep)
        quality._save_report(self.folder, "L1", rep)
        self.assertEqual(self.state()["state"], "approved")
        r = self.add(dict(PASS_ROUND, gates=dict(PASS_ROUND["gates"], B="PASS_WITH_NOTES"), outcome="PASS_WITH_NOTES",
                          findings=[note]))
        self.assertEqual([f["id"] for f in r["findings"]], ["L1-F005"])   # not L1-F002, used by a removed cycle
        out = io.StringIO()
        with redirect_stdout(out):
            study.show_validation("d2", "L1")
        self.assertIn("cycle 3 round 1", out.getvalue())                  # cycles keep their original numbers

    def test_packet_has_depth_and_excludes_generator_notes(self):
        c = self.course()
        c["lessons"][0]["reviews"] = [{"notes": "GENERATOR-RATIONALE"}]
        self.write(course=c)
        text = study.packet("d2", "L1")
        self.assertIn("Target depth D2", text)
        self.assertNotIn("GENERATOR-RATIONALE", text)
        self.add(self.fail_round())
        self.assertIn("verify the previous round", study.packet("d2", "L1"))

    def test_new_cycle_packet_lists_previous_cycle_leftovers(self):
        still = dict(self.fail_round(), findings=[],
                     verified_previous=[{"id": "L1-F001", "status": "open", "note": "not fixed"}])
        self.add(self.fail_round())
        self.add(still)
        self.add(still)
        self.decide(stop=True, notes="L1-F001 unresolved")
        text = study.packet("d2", "L1")
        self.assertIn("round 1 of max 3", text)
        self.assertIn("Unresolved at the end of the previous cycle (FAIL)", text)
        self.assertIn("L1-F001", text)


class CalibrationTests(unittest.TestCase):
    def test_deterministic_layer_on_real_fixtures(self):
        with redirect_stdout(io.StringIO()) as out:
            ok, score = study.calibrate("engine-mechanics")
        self.assertTrue(ok, out.getvalue())
        self.assertIn("cal-02", out.getvalue())
        self.assertIsNone(score)

    def test_scoring_counts_detections_misses_and_false_positives(self):
        expected = json.loads((REAL / "calibration" / "expected.json").read_text(encoding="utf-8"))
        results = {"fixtures": {
            "cal-01": {"outcome": "FAIL", "findings": [{"gate": "A", "severity": "major", "description": "Equal displacement means equal torque; leverage argument wrong"}]},
            "cal-04": {"outcome": "PASS", "findings": []},
            "cal-08": {"outcome": "FAIL", "findings": [{"gate": "B", "severity": "major", "description": "spurious"}]},
        }}
        s = quality.score_calibration(expected, results)
        self.assertEqual(s["detected"], 1)
        self.assertEqual(s["total"], 2)          # only fixtures that were run count
        self.assertEqual(s["false_positives"], 1)
        rows = [r[1] for r in s["rows"]]
        self.assertIn("MISSED D-answer-leak", rows)
        self.assertIn("NOT RUN", rows)


class PersistenceAcrossSessionsTests(Box):
    def test_new_process_sees_evidence_and_validation(self):
        study.record("d2", "Q2", 2, mode="assess")
        folder, course = self.loaded()
        quality.add_round(folder, course, "L1", copy.deepcopy(PASS_ROUND), (True, "PASS"))
        quality.decide(folder, course, "L1")
        env = dict(os.environ, STUDY_DATA_ROOT=str(self.root), PYTHONIOENCODING="utf-8")
        out = subprocess.run([sys.executable, str(REPO / "tools" / "study.py"), "status", "--domain", "d2"],
                             capture_output=True, text=True, env=env, encoding="utf-8", check=True).stdout
        self.assertIn("validated PASS", out)
        self.assertRegex(out, r"b\s+D2\s+developing")
        self.assertIn("1/0/0", out)


FIG_SET = {"schema": 1, "sets": [{"id": "FIG-L1", "lesson": "L1", "files": ["visuals/f.js"],
                                   "figures": [{"id": "demo", "after_heading": "Core mechanism", "title": "Demo"}]}]}


class FigureSetTests(Box):
    def write_figs(self, reg=None, js="/* figure */"):
        (self.folder / "visuals").mkdir(exist_ok=True)
        (self.folder / "visuals" / "f.js").write_text(js, encoding="utf-8")
        (self.folder / "visuals" / "figures.json").write_text(json.dumps(reg or FIG_SET), encoding="utf-8")

    def test_registry_is_validated(self):
        self.write_figs()
        self.check()
        bad = copy.deepcopy(FIG_SET); bad["sets"][0]["figures"][0]["after_heading"] = "Nowhere"
        self.write_figs(bad)
        with self.assertRaisesRegex(ValueError, "heading 'Nowhere' not found"):
            self.check()
        bad = copy.deepcopy(FIG_SET); bad["sets"][0]["files"] = ["../outside.js"]
        self.write_figs(bad)
        with self.assertRaisesRegex(ValueError, "missing or outside"):
            self.check()
        bad = copy.deepcopy(FIG_SET); bad["sets"][0]["id"] = "L1"
        self.write_figs(bad)
        with self.assertRaisesRegex(ValueError, "collides with a lesson id"):
            self.check()

    def test_figure_set_is_validated_separately_from_its_lesson(self):
        self.write_figs()
        folder, course = self.loaded()
        quality.add_round(folder, course, "L1", copy.deepcopy(PASS_ROUND), (True, "PASS"))
        quality.decide(folder, course, "L1")
        quality.add_round(folder, course, "FIG-L1", copy.deepcopy(PASS_ROUND), (True, "PASS"))
        quality.decide(folder, course, "FIG-L1")
        self.write_figs(js="/* figure, edited */")
        folder, course = self.loaded()
        self.assertEqual(quality.approval_state(folder, course, "L1")["state"], "approved")     # lesson untouched
        self.assertEqual(quality.approval_state(folder, course, "FIG-L1")["state"], "stale")
        self.assertTrue(any("FIG-L1: changed since" in w for w in self.check()))

    def practice_figs(self, **changes):
        """A figure with a three-name practice; changes replace keys of the practice."""
        p = {"groups": ["All"], "where": {"a": "the left piece", "b": "the right piece", "c": "the top piece"},
             "items": [{"name": n, "group": 0, "mark": [k], "line": "One line."} for n, k in (("Widget", "a"), ("Gadget", "b"), ("Sprocket", "c"))]}
        p.update(changes)
        (self.folder / "glossary.json").write_text(json.dumps({"entries": [
            {"key": n.lower(), "term": n, "match": [n.lower()], "definition": "d", "status": "verified",
             "citations": [{"source": "s1", "loc": "p. 1"}]} for n in ("Widget", "Gadget", "Sprocket")]}), encoding="utf-8")
        reg = copy.deepcopy(FIG_SET)
        reg["sets"][0]["files"].append("visuals/names-practice.js")
        reg["sets"][0]["figures"][0]["practice"] = [p]
        (self.folder / "visuals").mkdir(exist_ok=True)
        (self.folder / "visuals" / "names-practice.js").write_text("/* engine */", encoding="utf-8")
        self.write_figs(reg, js='const PARTS = {\n  a: ["A", ""],\n  b: ["B", ""],\n  c: ["C", ""],\n};')
        folder, course = self.loaded()
        return quality.validate_figures(folder, course)

    def test_names_practice_is_validated(self):
        self.practice_figs()
        base = [{"name": n, "group": 0, "mark": [k], "line": "One line."} for n, k in (("Widget", "a"), ("Gadget", "b"), ("Sprocket", "c"))]
        def items(**change):
            return [dict(base[0], **change)] + base[1:]
        for bad, message in (
                ({"items": base[:2]}, "at least 3 names"),
                ({"items": items(name="Gizmo")}, "'Gizmo' is not a verified glossary term"),
                ({"items": items(also=["doohickey"])}, "'doohickey' is not a verified glossary term"),
                ({"items": items(mark=["zz"])}, "no part 'zz'"),
                ({"items": items(line="")}, "needs a line"),
                ({"items": items(group=1)}, "every group needs items"),
                ({"items": items(accept=["b"])}, "accept must include a marked part"),
                ({"where": {"a": "the left piece", "b": "the right piece"}}, "'c' needs a position text"),
                ({"where": {"a": "beside the gadget", "b": "right", "c": "top"}}, "gives away the name 'gadget'"),
                ({"next": [{"figure": "elsewhere", "text": "Next"}]}, "has no names practice"),
                ({"points": {"p": {"at": [1, 2]}}}, "points are for photos")):
            with self.assertRaisesRegex(ValueError, message):
                self.practice_figs(**bad)

    def test_figure_claims_ledger_and_packet(self):
        self.write_figs()
        (self.folder / "claims").mkdir(exist_ok=True)
        (self.folder / "claims" / "FIG-L1.json").write_text(json.dumps({"artifact_id": "FIG-L1", "claims": [
            {"id": "F-C1", "text": "t", "status": "reasoning", "note": "chain", "objective_ids": ["L1-O2"]}]}), encoding="utf-8")
        self.check()
        text = study.packet("d2", "FIG-L1")
        self.assertIn("interactive figures for L1", text)
        self.assertIn("Assessment safety", text)

    def test_new_cycle_figure_packet_lists_previous_cycle_leftovers(self):
        self.write_figs()
        folder, course = self.loaded()
        noted = dict(copy.deepcopy(PASS_ROUND), gates=dict(PASS_ROUND["gates"], B="PASS_WITH_NOTES"),
                     outcome="PASS_WITH_NOTES", findings=[dict(MAJOR, gate="B", severity="minor")])
        quality.add_round(folder, course, "FIG-L1", noted, (True, "PASS"))
        quality.decide(folder, course, "FIG-L1")
        self.write_figs(js="/* figure, edited */")
        text = study.packet("d2", "FIG-L1")
        self.assertIn("round 1 of max 3", text)
        self.assertIn("Unresolved at the end of the previous cycle (PASS", text)
        self.assertIn("FIG-L1-F001", text)


class GlossaryTests(Box):
    ENTRY = {"key": "tdc", "term": "Top dead center (TDC)", "match": ["TDC", "top dead center"],
             "definition": "The highest point of the piston's travel.", "status": "verified",
             "citations": [{"source": "s1", "loc": "p. 1"}],
             "avoid": [{"text": "overlap TDC", "use": "TDC on the exhaust stroke"}]}

    def write_glossary(self, entries):
        (self.folder / "sources").mkdir(exist_ok=True)
        (self.folder / "sources" / "catalog.json").write_text(json.dumps({"schema": 1, "sources": [
            {"id": "s1", "title": "Source one", "role": "practice", "authority_for": ["principle"], "license": "public domain", "use_for": ["terms"], "files": []}]}),
            encoding="utf-8")
        (self.folder / "glossary.json").write_text(json.dumps({"schema": 1, "entries": entries}), encoding="utf-8")

    def test_schema_and_warnings(self):
        bad = dict(self.ENTRY, citations=[])
        self.write_glossary([bad])
        with self.assertRaisesRegex(ValueError, "verified entries need at least one citation"):
            self.check()
        self.write_glossary([self.ENTRY, dict(self.ENTRY, key="tdc2", match=["TDC"])])
        with self.assertRaisesRegex(ValueError, "used by both"):
            self.check()
        self.write_glossary([self.ENTRY, {"key": "lash", "term": "Valve lash", "definition": "A gap.", "status": "needs-source"}])
        self.write(md=LESSON_MD.replace("## Core definitions\nx", "## Core definitions\n- **Stroke:** one travel.\n")
                   + "The overlap TDC comes next.\n```\nart\n```\n")
        warnings = self.check()
        self.assertTrue(any("uses 'overlap TDC' 1x" in w for w in warnings))
        self.assertTrue(any("defines terms not in the glossary: Stroke" in w for w in warnings))
        self.assertTrue(any("entries still need a source: lash" in w for w in warnings))
        self.assertTrue(any("text diagram or code block" in w for w in warnings))

    def test_glossary_revisions_are_checked_per_entry(self):
        import shutil
        import subprocess
        if not shutil.which("git"):
            self.skipTest("git not available")
        run = lambda *a: subprocess.run(["git", "-C", str(self.folder), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                        capture_output=True, check=True, text=True).stdout.strip()
        self.write_glossary([self.ENTRY])
        run("init", "-q"); run("add", "."); run("commit", "-q", "-m", "base")
        base = run("rev-parse", "HEAD")
        # a layout-only rewrite is not a change; an edited entry is
        g = json.loads((self.folder / "glossary.json").read_text(encoding="utf-8"))
        (self.folder / "glossary.json").write_text(json.dumps(g, indent=4), encoding="utf-8")
        folder, _ = self.loaded()
        self.assertEqual(study.glossary_entry_diff(folder, base), ([], [], []))
        g["entries"][0]["definition"] = "The top of the piston's travel."
        (self.folder / "glossary.json").write_text(json.dumps(g), encoding="utf-8")
        self.assertEqual(study.revision_check("d2", "GLOSSARY", base, quiet=True)[0], ["tdc"])
        (self.folder / "validation").mkdir(exist_ok=True)
        (self.folder / "validation" / "GLOSSARY.changes.json").write_text(
            json.dumps({"since": base, "changes": [{"entry": "tdc", "why": "plainer"}]}), encoding="utf-8")
        self.assertEqual(study.revision_check("d2", "GLOSSARY", base, quiet=True)[0], [])
        self.assertIn("### tdc (changed)", study._diff_since(folder, self.loaded()[1], "GLOSSARY", base)[0])

    def test_glossary_is_its_own_artifact_and_feeds_lesson_packets(self):
        self.write_glossary([self.ENTRY])
        self.write(md=LESSON_MD + "At TDC the piston stops.\n")
        folder, course = self.loaded()
        self.assertIn("GLOSSARY", quality.artifact_ids(folder, course))
        self.assertIn("course glossary", study.packet("d2", "GLOSSARY"))
        text = study.packet("d2", "L1")
        self.assertIn("validation state: none", text)
        quality.add_round(folder, course, "GLOSSARY", copy.deepcopy(PASS_ROUND), (True, "PASS"))
        quality.decide(folder, course, "GLOSSARY")
        text = study.packet("d2", "L1")
        self.assertIn("do not re-verify them", text)
        self.assertIn("**Top dead center (TDC)**", text)
        self.assertEqual(quality.defined_terms("## Core definitions\n- **Valve lash (clearance):** a gap\n## Next\n"),
                         ["Valve lash"])


class PositionTests(Box):
    def test_set_show_and_validate_position(self):
        with self.assertRaisesRegex(ValueError, "not a heading"):
            study.set_position("d2", "L1", "Nowhere")
        self.write(md=LESSON_MD + "## Shop connection\nx\n")
        p = study.set_position("d2", "L1", "Shop connection", "worked example 2")
        self.assertEqual(p["section"], "Shop connection")
        self.assertEqual(study.load_positions()["d2"]["next"], "worked example 2")
        self.assertEqual([w for w in self.check() if "position" in w], [])
        self.write(md=LESSON_MD + "## At the shop\nx\n")
        self.assertTrue(any("position.json" in w for w in self.check()))


class SiteBuildTests(Box):
    def test_lesson_page_embeds_text_and_figures_but_no_learner_state(self):
        import build_site
        FigureSetTests.write_figs(self)
        study.record("d2", "Q2", 2, response="SECRET-LEARNER-ANSWER")
        out = Path(self.tmp.name) / "site"
        paths = build_site.build("d2", out)
        page = paths[0].read_text(encoding="utf-8")
        self.assertTrue(page.startswith("<!doctype html>"))
        self.assertIn('"after_heading": "Core mechanism"', page)
        self.assertIn("/* figure */", page)
        self.assertIn("Core mechanism", page)
        self.assertNotIn("SECRET-LEARNER-ANSWER", page)
        bare = build_site.build("d2", out, bare=True)[0].read_text(encoding="utf-8")
        self.assertTrue(bare.startswith("<meta charset=\"utf-8\">\n<title>"))     # the character set first, also in a fragment

    def test_photo_figures_inline_local_images_or_show_a_placeholder(self):
        import build_site, pdf_figure
        reg = copy.deepcopy(FIG_SET)
        reg["sets"][0]["figures"].append({"id": "photo", "after_heading": "Core mechanism", "title": "Real",
                                          "photo": {"file": "pics/a.png", "labels": [{"part": "p", "name": "Piston", "text": "t", "at": [1, 1]}],
                                                    "credit": {"title": "A", "license": "CC BY-SA 4.0", "source": "Commons"}}})
        FigureSetTests.write_figs(self, reg)
        out = Path(self.tmp.name) / "site"
        data_of = lambda page, sid: json.loads(page.split(f'id="{sid}">')[1].split("</script>")[0])
        page = build_site.build("d2", out)[0].read_text(encoding="utf-8")
        self.assertIn(build_site.PHOTO_MISSING, data_of(page, "photo-data")["photo"]["missing"])     # not on this machine
        self.assertNotIn("photo", data_of(page, "lesson-data")["figures"][1])
        self.assertIn("window.PhotoFigures.mount(art)", page)
        src = Path(self.tmp.name) / "elsewhere"
        (src / "pics").mkdir(parents=True)
        (src / "pics" / "a.png").write_bytes(pdf_figure.png(2, 2, [b"\x00\x00", b"\x00\x00"]))
        page = build_site.build("d2", out, sources=src)[0].read_text(encoding="utf-8")
        self.assertTrue(data_of(page, "photo-data")["photo"]["src"].startswith("data:image/png;base64,"))
        self.assertFalse(list(self.folder.rglob("*.png")))                                          # nothing written into the course

    def test_figures_in_one_folded_box_must_follow_one_another(self):
        reg = copy.deepcopy(FIG_SET)
        figs = reg["sets"][0]["figures"]
        first = figs[0]
        figs[:] = [dict(first, id=i, **({"fold": "More pictures"} if i != "c" else {})) for i in ("a", "b", "c")]
        FigureSetTests.write_figs(self, reg)
        self.check()
        figs[1], figs[2] = figs[2], figs[1]
        FigureSetTests.write_figs(self, reg)
        with self.assertRaisesRegex(ValueError, "must follow one another"):
            self.check()
        figs[:] = [dict(first, fold="")]
        FigureSetTests.write_figs(self, reg)
        with self.assertRaisesRegex(ValueError, "fold is the title"):
            self.check()

    def test_page_carries_chunk_config_and_stop_boxes(self):
        import build_site
        out = Path(self.tmp.name) / "site"
        page = build_site.build("d2", out)[0].read_text(encoding="utf-8")
        data = json.loads(page.split('id="lesson-data">')[1].split("</script>")[0])
        self.assertEqual(data["chunks"], build_site.CHUNKS)
        self.assertEqual(data["tutorFacing"], build_site.TUTOR_FACING)
        self.assertEqual(data["removed"], build_site.REMOVED)
        self.assertEqual(build_site.TUTOR_FACING, [])
        self.assertTrue({"advancement criteria", "check for understanding", "common misconceptions"} <= {r.lower() for r in build_site.REMOVED})
        self.assertIn("data.removed.some", page)
        self.assertEqual(build_site.CHUNKS[2], ["Core mechanism"])
        for text in ("Stop here", "Tie it together", "How to use this page", "For after the tie-together session",
                     "end-of-lesson session"):
            self.assertIn(text, page)
        # tutor-facing sections are kept in the lesson text sent to the page, not removed
        self.assertNotIn('"check for understanding|advancement criteria"', page)

    def test_continued_heading_forms_its_own_chunk(self):
        import build_site
        plain = "# T\n## Orientation\nx\n## Core mechanism\ny\n## Worked examples\nz\n"
        self.assertEqual(build_site.lesson_chunks(plain), build_site.CHUNKS)          # other lessons: unchanged
        md = plain.replace("## Worked examples", "## Core mechanism, continued: the second half\nw\n## Worked examples")
        chunks = build_site.lesson_chunks(md)
        at = chunks.index(["Core mechanism"])
        self.assertEqual(chunks[at + 1], ["Core mechanism, continued"])                # its own chunk, right after
        self.assertEqual(chunks[:at + 1] + chunks[at + 2:], build_site.CHUNKS)
        self.assertEqual(build_site.lesson_chunks(md.replace("\n", "\r\n")), chunks)
        # a heading inside a code fence, or one that merely mentions the words later, does not split a chunk
        fenced = plain + "```\n## Core mechanism, continued\n```\n## Shop connection: core mechanism, continued\n"
        self.assertEqual(build_site.lesson_chunks(fenced), build_site.CHUNKS)
        # one chunk continued twice: each continued section is its own chunk, keyed by its whole heading, in page order,
        # even when the second comes after a later chunk's section
        two = plain.replace("## Worked examples\nz\n", "## Core mechanism, continued: part *two*\nw\n## Worked examples\nz\n"
                            "## Core mechanism, continued: part three\nv\n## Counterexamples and boundary conditions\nu\n")
        chunks = build_site.lesson_chunks(two)
        at, wk = chunks.index(["Core mechanism"]), chunks.index(["Worked examples"])
        self.assertEqual(chunks[at + 1], ["Core mechanism, continued: part two"])
        self.assertEqual(chunks[wk + 1], ["Core mechanism, continued: part three"])
        self.assertEqual([c for c in chunks if c not in (chunks[at + 1], chunks[wk + 1])], build_site.CHUNKS)
        # the page's longest-prefix match sends each continued section to its own chunk, not to "Core mechanism"
        for head, want in (("core mechanism, continued: part two", at + 1), ("core mechanism, continued: part three", wk + 1),
                           ("core mechanism", at)):
            best = max((len(build_site._norm(p)), i) for i, c in enumerate(chunks) for p in c if head.startswith(build_site._norm(p)))
            self.assertEqual(best[1], want, head)
        # two continued sections back to back keep their order
        both = plain.replace("## Worked examples", "## Core mechanism, continued: a\nw\n## Core mechanism, continued: b\nv\n## Worked examples")
        chunks = build_site.lesson_chunks(both)
        at = chunks.index(["Core mechanism"])
        self.assertEqual(chunks[at + 1:at + 3], [["Core mechanism, continued: a"], ["Core mechanism, continued: b"]])
        # the page picks the chunk with the longest matching prefix, so the continued section is not folded into the first
        self.assertIn("norm(p).length > len", build_site.PAGE_JS)
        self.assertNotIn("data.chunks.findIndex", build_site.PAGE_JS)
        # chunk prefixes are subject-neutral and none is a prefix of another (longest match changes nothing without "continued")
        flat = [build_site._norm(p) for c in build_site.CHUNKS for p in c]
        self.assertFalse([(a, b) for a in flat for b in flat if a != b and b.startswith(a)])


class ReviewerTests(Box):
    def test_parallel_reviewers_merge_strictest(self):
        tech = dict(copy.deepcopy(PASS_ROUND), validator={"model": "m", "focus": "technical"},
                    gates={"A": "FAIL", "B": "PASS", "C": "PASS", "D": "PASS"}, outcome="FAIL", findings=[dict(MAJOR)],
                    verified_previous=[{"id": "X", "status": "resolved", "note": "a"}])
        teach = dict(copy.deepcopy(PASS_ROUND), validator={"model": "m", "focus": "teaching"},
                     gates={"A": "PASS", "B": "PASS_WITH_NOTES", "C": "PASS", "D": "PASS"}, outcome="PASS_WITH_NOTES",
                     findings=[dict(MAJOR, severity="minor", gate="B")],
                     verified_previous=[{"id": "X", "status": "open", "note": "b"}])
        m = quality.merge_outputs([tech, teach])
        self.assertEqual(m["outcome"], "FAIL")
        self.assertEqual(m["gates"], {"A": "FAIL", "B": "PASS_WITH_NOTES", "C": "PASS", "D": "PASS"})
        self.assertEqual(len(m["findings"]), 2)
        self.assertEqual({f["reviewer"] for f in m["findings"]}, {"technical", "teaching"})
        self.assertEqual(m["verified_previous"], [{"id": "X", "status": "open", "note": "a | b"}])

    def test_focus_packets(self):
        self.assertIn("Your focus: TECHNICAL ACCURACY", study.packet("d2", "L1", focus="technical"))
        self.assertIn("Your focus: INSTRUCTION AND ASSESSMENT", study.packet("d2", "L1", focus="teaching"))
        with self.assertRaisesRegex(ValueError, "focus must be one of"):
            study.packet("d2", "L1", focus="vibes")

    def test_change_manifest_check(self):
        lines = ["The piston reverses twice per revolution.", "A plain framing sentence.", "Compression ratio rises to 18.6."]
        claims = [{"id": "C1", "status": "verified"}, {"id": "C2", "status": "unverified"}]
        unc, prob = quality.check_change_manifest(lines, None, claims)
        self.assertEqual(unc, ["Compression ratio rises to 18.6."])        # digits mark it factual
        manifest = {"changes": [{"text": "rises to 18.6", "claims": ["C2"]}]}
        unc, prob = quality.check_change_manifest(lines, manifest, claims)
        self.assertEqual(unc, [])
        self.assertTrue(any("C2 is unverified" in p for p in prob))
        manifest["changes"][0]["claims"] = ["C1"]
        self.assertEqual(quality.check_change_manifest(lines, manifest, claims), ([], []))

    def test_changed_lines_against_git(self):
        import shutil
        import subprocess
        if not shutil.which("git"):
            self.skipTest("git not available")
        run = lambda *a: subprocess.run(["git", "-C", str(self.folder), *a], capture_output=True, check=True)
        run("init", "-q")
        run("-c", "user.name=t", "-c", "user.email=t@t", "add", ".")
        run("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")
        self.write(md=LESSON_MD + "## Shop connection\nThe cut was 0.25 mm.\n")
        folder, course = self.loaded()
        lines = study.changed_lines(study.artifact_files(folder, course, "L1"))
        self.assertIn("The cut was 0.25 mm.", lines)
        unc, _ = study.revision_check("d2", "L1", quiet=True)
        self.assertIn("The cut was 0.25 mm.", unc)

    def test_delta_packet_needs_the_approved_base(self):
        import shutil
        import subprocess
        if not shutil.which("git"):
            self.skipTest("git not available")
        run = lambda *a: subprocess.run(["git", "-C", str(self.folder), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                        capture_output=True, check=True, text=True).stdout.strip()
        run("init", "-q")
        folder, course = self.loaded()
        with self.assertRaisesRegex(ValueError, "no current approval"):
            study.delta_section("d2", folder, course, "L1", "HEAD")
        quality.add_round(folder, course, "L1", copy.deepcopy(PASS_ROUND), (True, "PASS"))
        quality.decide(folder, course, "L1")
        run("add", "."); run("commit", "-q", "-m", "approved")
        base = run("rev-parse", "HEAD")
        self.write(md=LESSON_MD + "## Shop connection\nThe cut was 0.25 mm.\n")
        text = study.packet("d2", "L1", focus="teaching", delta=base)
        self.assertIn("DELTA REVIEW", text)
        self.assertIn("+The cut was 0.25 mm.", text)
        self.assertIn("Size of change", text)
        self.assertIn(study.CARRIED_NOTES, text)                    # old notes on untouched material are carried, not re-checked
        self.assertIn("Carried, not re-checked", text)
        self.assertIn("Carry every leftover note this rule covers, whatever its gate, unless the brief names another "
                      "reviewer for this artifact in this round", " ".join(text.split()))   # no split by focus without one
        self.assertLess(text.index("DELTA REVIEW"), text.index("## Sources"))
        run("add", "."); run("commit", "-q", "-m", "edited")
        with self.assertRaisesRegex(ValueError, "does not hold the approved version"):
            study.packet("d2", "L1", delta="HEAD")
        # A later round of the delta cycle sees only the changes since the previous round.
        delta_out = dict(copy.deepcopy(PASS_ROUND), validator={"kind": "test", "model": "none", "scope": "delta", "since": base})
        quality.add_round(folder, course, "L1", delta_out, (True, "PASS"))
        run("add", "."); run("commit", "-q", "-m", "round 1")
        r1 = run("rev-parse", "HEAD")
        (self.folder / "validation" / "L1.changes.json").write_text(json.dumps({"since": r1, "changes": []}), encoding="utf-8")
        self.write(md=LESSON_MD + "## Shop connection\nThe cut was 0.30 mm.\n")
        text = study.packet("d2", "L1", delta="auto")
        self.assertIn(f"changes from {base} to {r1}", text)
        later = text[text.index("### Diff since the previous round"):]
        self.assertIn("+The cut was 0.30 mm.", later)
        self.assertNotIn("+The cut was 0.25 mm.", later)

    def test_later_full_review_round_shows_only_the_changes(self):
        import shutil
        import subprocess
        if not shutil.which("git"):
            self.skipTest("git not available")
        run = lambda *a: subprocess.run(["git", "-C", str(self.folder), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                        capture_output=True, check=True, text=True).stdout.strip()
        run("init", "-q")
        folder, course = self.loaded()
        self.assertNotIn("Changes since the previous round", study.packet("d2", "L1"))
        failing = dict(copy.deepcopy(PASS_ROUND), gates=dict(PASS_ROUND["gates"], A="FAIL"), outcome="FAIL", findings=[dict(MAJOR)])
        quality.add_round(folder, course, "L1", failing, (True, "PASS"))
        run("add", "."); run("commit", "-q", "-m", "round 1")
        r1 = run("rev-parse", "HEAD")
        (self.folder / "validation" / "L1.changes.json").write_text(json.dumps({"since": r1, "changes": []}), encoding="utf-8")
        self.write(md=LESSON_MD + "## Shop connection\nThe cut was 0.30 mm.\n")
        text = study.packet("d2", "L1")
        self.assertIn(f"## Changes since the previous round ({r1}", text)
        self.assertIn("+The cut was 0.30 mm.", text)
        self.assertIn("verify the previous round", text)

    def test_delta_review_of_a_renamed_artifact(self):
        """Two approved lessons swap ids (L1 <-> L2). Neither shows as approved, and each is compared with its own approved
        content under its old id (recorded as "renamed" in its validation report), not with the other lesson's file."""
        import re
        import shutil
        if not shutil.which("git"):
            self.skipTest("git not available")
        run = lambda *a: subprocess.run(["git", "-C", str(self.folder), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                        capture_output=True, check=True, text=True).stdout.strip()
        course = self.course()
        course["lessons"].append(dict(copy.deepcopy(course["lessons"][0]), id="L2", title="second", objectives=[],
                                      prerequisite_lesson_ids=["L1"], lesson_file="lessons/L2.md", assessment_file="assessments/L2.json"))
        course["modules"][0]["lesson_ids"] = ["L1", "L2"]
        self.write(course=course)
        (self.folder / "lessons" / "L2.md").write_text(LESSON_MD.replace("# L1", "# L2").replace("## Orientation\nx", "## Orientation\nBuilds on L1."),
                                                        encoding="utf-8")
        (self.folder / "assessments" / "L2.json").write_text(json.dumps({"lesson_id": "L2", "questions": []}), encoding="utf-8")
        (self.folder / "claims").mkdir()
        claim = {"id": "L1-C1", "text": "a", "where": "lessons/L1.md", "status": "reasoning", "objective_ids": ["L1-O1"]}
        (self.folder / "claims" / "L1.json").write_text(json.dumps({"lesson_id": "L1", "claims": [claim, dict(claim, id="L1-C2", text="as in L2")]},
                                                                   indent=1), encoding="utf-8")
        (self.folder / "visuals").mkdir()        # each lesson's figure set, whose ids follow its lesson's
        (self.folder / "visuals" / "figures.json").write_text(json.dumps({"schema": 1, "sets": [
            {"id": f"FIG-{l}", "lesson": l, "files": [f"visuals/{name}.js"]} for l, name in (("L1", "l1"), ("L2", "l2"))]}), encoding="utf-8")
        for l, name in (("L1", "l1"), ("L2", "l2")):
            (self.folder / "visuals" / f"{name}.js").write_text(f"// figures of {l}\n", encoding="utf-8")
            (self.folder / "claims" / f"FIG-{l}.json").write_text(json.dumps({"artifact_id": f"FIG-{l}", "claims": [
                {"id": f"FIG-{l}-C1", "text": f"drawn as {l} says", "where": f"{name}.js", "status": "reasoning"}]}, indent=1), encoding="utf-8")
        run("init", "-q")
        folder, loaded = self.loaded()
        for lid in ("L1", "L2", "FIG-L1", "FIG-L2"):
            quality.add_round(folder, loaded, lid, copy.deepcopy(PASS_ROUND), (True, "PASS"))
            quality.decide(folder, loaded, lid)
        run("add", "."); run("commit", "-q", "-m", "approved")
        base = run("rev-parse", "HEAD")
        approved_l1, approved_fig = (quality.load_report(folder, i)["cycles"][-1]["decision"]["content_hash"] for i in ("L1", "FIG-L1"))

        swap = lambda s: re.sub(r"\b([Ll])([12])\b", lambda m: m[1] + "21"[int(m[2]) - 1], s)
        files = [p for p in self.folder.rglob("*") if p.is_file() and ".git" not in p.parts]
        for p in files:
            p.write_text(swap(p.read_text(encoding="utf-8")), encoding="utf-8")
        moved = [p for p in files if swap(p.name) != p.name]
        for p in moved:
            p.rename(p.with_name(p.name + ".tmp"))
        for p in moved:
            p.with_name(p.name + ".tmp").rename(p.with_name(swap(p.name)))
        folder, loaded = self.loaded()
        self.assertEqual([quality.approval_state(folder, loaded, i)["state"] for i in ("L1", "L2")], ["stale", "stale"])
        with self.assertRaisesRegex(ValueError, "does not hold the approved version"):     # L2.md at base is the other lesson
            study.delta_section("d2", folder, loaded, "L2", base)

        for lid, was in (("L1", "L2"), ("L2", "L1"), ("FIG-L1", "FIG-L2"), ("FIG-L2", "FIG-L1")):
            rep = quality.load_report(folder, lid)
            rep["renamed"] = [{"from": was, "last_rev": base}]
            quality._save_report(folder, lid, rep)
        run("add", "-A"); run("commit", "-q", "-m", "renamed")
        self.assertEqual([study.id_at_revision(folder, "L2", r) for r in (base, "HEAD")], ["L1", "L2"])
        self.assertEqual(study.hash_at_revision("d2", folder, "L2", base), approved_l1)
        self.assertEqual(quality.approval_state(folder, loaded, "L2")["state"], "stale")
        text = study.packet("d2", "L2", delta=base)
        diff = text[text.index("### Diff since"):text.index("### New or changed claims")]
        self.assertIn("this artifact was called L1", text)
        self.assertIn("lessons/L1.md (at ", diff)
        self.assertIn("-L1-O1 L1-O2", diff)
        self.assertIn("+L2-O1 L2-O2", diff)
        self.assertNotIn("Builds on", diff)                     # the other lesson's text, which lessons/L2.md held at base
        self.assertIn('- "lesson_id": "L1",', diff)
        claims = json.loads(text.split("### New or changed claims since the approved version\n```json\n")[1].split("```")[0])
        self.assertEqual([c["id"] for c in claims], ["L2-C2"])   # C1 differs only by the lesson's own id; C2 names the other lesson
        unc, _ = study.revision_check("d2", "L2", base, quiet=True)
        self.assertEqual(sorted(unc), sorted(["# L2", "L2-O1 L2-O2", swap(json.dumps(BANK))]))
        # the figure set: visuals/l2.js pairs with l1.js, and a claim that differs only by its own id, file name and lesson id is unchanged
        self.assertEqual(study.hash_at_revision("d2", folder, "FIG-L2", base), approved_fig)
        diff, changed, _, touched = study._diff_since(folder, loaded, "FIG-L2", base)
        self.assertIn("-// figures of L1", diff)
        self.assertNotIn("figures of L2", diff.replace("+// figures of L2", ""))
        self.assertEqual(touched, [])
        rep["renamed"] = [{"from": "L2"}]
        with self.assertRaisesRegex(ValueError, "last_rev"):
            quality.check_report(rep)

    def test_delta_round_is_recorded_and_needs_an_approval(self):
        folder, course = self.loaded()
        delta = dict(copy.deepcopy(PASS_ROUND), validator={"kind": "test", "model": "none", "scope": "delta", "since": "abc"})
        with self.assertRaisesRegex(ValueError, "needs an approved previous version"):
            quality.add_round(folder, course, "L1", copy.deepcopy(delta), (True, "PASS"))
        quality.add_round(folder, course, "L1", copy.deepcopy(PASS_ROUND), (True, "PASS"))
        self.assertEqual(quality.load_report(folder, "L1")["cycles"][0]["rounds"][0]["scope"], {"kind": "full"})
        quality.decide(folder, course, "L1")
        r = quality.add_round(folder, course, "L1", copy.deepcopy(delta), (True, "PASS"))
        self.assertEqual(r["scope"], {"kind": "delta", "since": "abc"})
        mixed = quality.merge_outputs([copy.deepcopy(delta), copy.deepcopy(PASS_ROUND)])
        self.assertEqual(quality.round_scope(mixed["validator"]), {"kind": "full"})


class InsightTests(Box):
    def test_patterns_and_feedback(self):
        for i in range(2):
            study.record("d2", "Q2", 0, hints=2, mode="practice", misconceptions=["thinks bigger bore = linear force"])
        study.record("d2", "Q1", 2, hints=1, mode="practice")
        study.feedback("d2", "I don't get why rpm is squared", ["b"])
        with redirect_stdout(io.StringIO()):
            rows = study.show_insights("d2")
        kinds = {r[0] for r in rows}
        self.assertTrue({"repeated misconception", "hint dependence", "item may be flawed or under-taught",
                         "learner-reported confusion"} <= kinds, kinds)


if __name__ == "__main__":
    unittest.main()
