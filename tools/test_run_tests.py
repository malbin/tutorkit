"""Tests for tools/run_tests.py: which files it picks, and that a failing or empty file is never reported as passed."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_tests  # noqa: E402

NAMES = sorted(p.stem for p in run_tests.TOOLS.glob("test_*.py"))
CASE = "import unittest\nclass T(unittest.TestCase):\n    def test_it(self): self.assertTrue({})\n"


class Picking(unittest.TestCase):
    def test_every_file_without_words(self):
        self.assertEqual(run_tests.pick(NAMES, []), NAMES)

    def test_the_named_files_exist(self):
        self.assertEqual((set(run_tests.ALONE) | {f"test_{p}" for p in run_tests.PAGES}) - set(NAMES), set())

    def test_parts_of_names(self):
        names = ["test_fig_l05", "test_fig_l05_moves", "test_fig_l06", "test_lesson_page", "test_quality"]   # not the real files: they grow
        self.assertEqual(run_tests.pick(names, ["fig_l05", "lesson_page"]), ["test_fig_l05", "test_fig_l05_moves", "test_lesson_page"])

    def test_a_mistyped_name_is_refused(self):
        with self.assertRaises(SystemExit):
            run_tests.pick(NAMES, ["pages", "lesson_pgae"])


class Running(unittest.TestCase):
    def result(self, **files):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(run_tests, "TOOLS", Path(t)), contextlib.redirect_stdout(io.StringIO()) as out:
            for name, text in files.items():
                (Path(t) / f"test_{name}.py").write_text(text, encoding="utf-8")
            return run_tests.main([]), out.getvalue()

    def test_passes(self):
        self.assertEqual(self.result(a=CASE.format(1), b=CASE.format(1))[0], 0)

    def test_one_failure_fails_the_run(self):
        code, out = self.result(a=CASE.format(1), b=CASE.format(0))
        self.assertEqual(code, 1)
        self.assertIn("FAILED: test_b", out)

    def test_a_file_in_which_nothing_ran_fails(self):
        self.assertEqual(self.result(a="import unittest\n")[0], 1)

    def test_a_file_that_cannot_load_fails(self):
        self.assertEqual(self.result(a="import no_such_module_here\n")[0], 1)


if __name__ == "__main__":
    unittest.main()
