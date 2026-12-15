"""`build_site.py --out X` writes the course's pages into X itself; sub-folders only for several courses in one run."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_learner_data import write_mini

REPO = Path(__file__).resolve().parent.parent


class OutFolderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "data"
        write_mini(self.root)

    def build(self, *args):
        env = dict(os.environ, STUDY_DATA_ROOT=str(self.root), PYTHONIOENCODING="utf-8")
        run = subprocess.run([sys.executable, str(REPO / "tools" / "build_site.py"), *args], capture_output=True,
                             text=True, encoding="utf-8", env=env)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_one_course_goes_straight_into_out(self):
        out = Path(self.tmp.name) / "www"
        self.build("--out", str(out))
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["L1.html", "about.html", "index.html"])
        self.build("--domain", "mini", "--out", str(out))
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["L1.html", "about.html", "index.html"])

    def test_several_courses_without_domain_get_one_folder_each(self):
        shutil.copytree(self.root / "courses" / "mini", self.root / "courses" / "other")
        cur = self.root / "courses" / "other" / "curriculum.json"
        cur.write_text(cur.read_text(encoding="utf-8").replace('"id": "mini"', '"id": "other"'), encoding="utf-8")
        out = Path(self.tmp.name) / "www"
        self.build("--out", str(out))
        self.assertTrue((out / "mini" / "index.html").exists())
        self.assertTrue((out / "other" / "L1.html").exists())
        one = Path(self.tmp.name) / "one"
        self.build("--domain", "other", "--out", str(one))
        self.assertTrue((one / "index.html").exists())


if __name__ == "__main__":
    unittest.main()
