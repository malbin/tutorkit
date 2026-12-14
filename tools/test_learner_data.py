"""The learner's record is not in git: a fresh clone starts with no state/ or notes/, and `study.py backup` copies them."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import study
from test_study import MINI_BANK, MINI_COURSE

REPO = Path(__file__).resolve().parent.parent


def write_mini(root):
    folder = root / "courses" / "mini"
    for sub in ("lessons", "assessments"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    (folder / "curriculum.json").write_text(json.dumps(MINI_COURSE), encoding="utf-8")
    (folder / "assessments" / "L1.json").write_text(json.dumps(MINI_BANK), encoding="utf-8")
    (folder / "lessons" / "L1.md").write_text("# L1\n\nObjectives L1-O1 and L1-O2\n\n## Core mechanism\n\nx\n",
                                              encoding="utf-8")


class FreshCloneTests(unittest.TestCase):
    """A clone has courses but no learner data; the commands must work and create what they need."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        write_mini(self.root)

    def run_study(self, *args):
        env = dict(os.environ, STUDY_DATA_ROOT=str(self.root), PYTHONIOENCODING="utf-8")
        return subprocess.run([sys.executable, str(REPO / "tools" / "study.py"), *args], capture_output=True,
                              text=True, encoding="utf-8", env=env)

    def test_commands_work_with_no_state_and_create_it_on_first_use(self):
        run = self.run_study("validate")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("PASS mini", run.stdout)
        self.assertFalse((self.root / "state").exists())          # validate only reads

        for args in (["status"], ["next"], ["position"]):
            run = self.run_study(*args, "--domain", "mini")
            self.assertEqual(run.returncode, 0, (args, run.stderr))
        self.assertIn("No saved position for mini", run.stdout)

        state, notes = self.root / "state", self.root / "notes"
        self.assertEqual((state / "attempts.jsonl").read_text(encoding="utf-8"), "")
        self.assertEqual(json.loads((state / "position.json").read_text(encoding="utf-8")), {})
        self.assertEqual((state / "learner.md").read_bytes(), (REPO / "templates" / "learner.md").read_bytes())
        self.assertEqual((state / "journal" / "README.md").read_bytes(),
                         (REPO / "templates" / "journal-README.md").read_bytes())
        self.assertEqual((notes / "README.md").read_bytes(), (REPO / "templates" / "notes-README.md").read_bytes())

        run = self.run_study("record", "--domain", "mini", "--question", "Q1", "--score", "2", "--confirmed")
        self.assertEqual(run.returncode, 0, run.stderr)
        run = self.run_study("position", "--domain", "mini", "--lesson", "L1", "--section", "Core mechanism")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(study.log_length(state / "attempts.jsonl"), 1)
        self.assertEqual(json.loads((state / "position.json").read_text(encoding="utf-8"))["mini"]["lesson_id"], "L1")
        self.assertEqual(self.run_study("validate").returncode, 0)

    def test_first_use_never_changes_existing_files(self):
        state = self.root / "state"
        state.mkdir()
        (state / "learner.md").write_text("mine", encoding="utf-8")
        (state / "attempts.jsonl").write_text('{"x": 1}\n', encoding="utf-8")
        with mock.patch.object(study, "LOG", state / "attempts.jsonl"):
            created = study.ensure_state()
        self.assertEqual((state / "learner.md").read_text(encoding="utf-8"), "mine")
        self.assertEqual((state / "attempts.jsonl").read_text(encoding="utf-8"), '{"x": 1}\n')
        self.assertNotIn(state / "learner.md", created)
        self.assertIn(state / "position.json", created)

    def test_learner_template_has_the_profile_headings_and_no_answers(self):
        text = (REPO / "templates" / "learner.md").read_text(encoding="utf-8")
        heads = [l for l in text.splitlines() if l.startswith("## ")]
        self.assertEqual(heads, ["## Goals", "## Scope (learner-stated, YYYY-MM-DD)", "## Teaching preferences",
                                 "## Existing exposure (NOT verified mastery)",
                                 "## Observed confusions to revisit (not diagnoses)", "## Calibration preferences",
                                 "## Shop context"])


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.state, self.notes, self.dest = root / "data" / "state", root / "data" / "notes", root / "backup"
        p = mock.patch.object(study, "LOG", self.state / "attempts.jsonl")
        p.start()
        self.addCleanup(p.stop)
        self.lines = []

    def backup(self, *args, **kw):
        return study.backup(*args, out=self.lines.append, **kw)

    def write_log(self, path, n):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps({"n": i}) + "\n" for i in range(n)), encoding="utf-8")

    def test_no_destination_is_a_quiet_hint(self):
        self.write_log(self.state / "attempts.jsonl", 2)
        self.assertIsNone(self.backup())
        self.assertEqual(len(self.lines), 1)
        self.assertIn("--dest", self.lines[0])

    def test_copies_state_and_notes_saves_the_destination_and_never_deletes(self):
        self.write_log(self.state / "attempts.jsonl", 2)
        (self.state / "journal").mkdir()
        (self.state / "journal" / "2026-01-01-x.md").write_text("entry", encoding="utf-8")
        self.notes.mkdir(parents=True)
        (self.notes / "n.md").write_text("note", encoding="utf-8")
        (self.dest / "state").mkdir(parents=True)
        (self.dest / "state" / "old-only-here.txt").write_text("keep", encoding="utf-8")

        copied = self.backup(self.dest)
        self.assertEqual(json.loads((self.state / "backup.json").read_text(encoding="utf-8"))["dest"], str(self.dest))
        self.assertEqual((self.dest / "state" / "journal" / "2026-01-01-x.md").read_text(encoding="utf-8"), "entry")
        self.assertEqual((self.dest / "notes" / "n.md").read_text(encoding="utf-8"), "note")
        self.assertEqual((self.dest / "state" / "attempts.jsonl").read_bytes(),
                         (self.state / "attempts.jsonl").read_bytes())
        self.assertEqual((self.dest / "state" / "old-only-here.txt").read_text(encoding="utf-8"), "keep")
        self.assertIn(self.dest / "notes" / "n.md", copied)
        self.assertTrue(any("notes/n.md" in l for l in self.lines))

        self.lines.clear()                                    # second run: saved destination, nothing new to copy
        self.assertEqual(self.backup(), [])
        self.assertIn("already up to date", self.lines[0])

    def test_refuses_an_empty_or_shorter_log_unless_forced(self):
        self.write_log(self.dest / "state" / "attempts.jsonl", 3)
        self.state.mkdir(parents=True)
        (self.state / "attempts.jsonl").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "refused.*0 entries.*3"):
            self.backup(self.dest)
        self.write_log(self.state / "attempts.jsonl", 2)
        with self.assertRaisesRegex(ValueError, "--force"):
            self.backup()
        self.assertEqual(study.log_length(self.dest / "state" / "attempts.jsonl"), 3)
        self.backup(force=True)
        self.assertEqual(study.log_length(self.dest / "state" / "attempts.jsonl"), 2)

    def test_cli_refusal_exits_with_a_message(self):
        self.state.mkdir(parents=True)
        (self.state / "attempts.jsonl").write_text("", encoding="utf-8")
        err = io.StringIO()
        with mock.patch("sys.argv", ["study.py", "backup", "--dest", str(self.dest)]), \
                redirect_stdout(io.StringIO()), mock.patch("sys.stderr", err), self.assertRaises(SystemExit) as stop:
            study.main()
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("backup refused", err.getvalue())
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()
