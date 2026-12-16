#!/usr/bin/env python3
"""Run the tests, several files at a time, and list how long each took.

    python3 tools/run_tests.py                  all of them (before merging to main)
    python3 tools/run_tests.py pages            what a change to pages, styles or lesson text can break (before pushing to staging)
    python3 tools/run_tests.py pages practice   the same with the names practice (when a figure or the practice changed)
    python3 tools/run_tests.py lesson_page l05  only the files with these words in their names (while working)

The files in ALONE run one at a time after the others. Each file runs in its own process, as `python3 -m unittest <file>` would. Exit code 1 if any file fails, or if no file matches."""
import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PAGES = ["hidden_text", "learner_text", "lesson_numbers", "lesson_page", "photos", "site_design", "site_out",
         "site_prompts", "typeset", "worked_reveal"]
# Each of these opens every practice page at once in one browser, which keeps all processors busy: run beside other files they
# reach their own time limit. So they come after the others, one at a time.
ALONE = ["test_practice", "test_practice_pages"]


def pick(names, words):
    """The test files for these words; every word must match a file, so that a typing mistake cannot pass as a clean run."""
    if not words:
        return sorted(names)
    out = set()
    for w in words:
        hits = {f"test_{p}" for p in PAGES} & set(names) if w == "pages" else {n for n in names if w in n.removeprefix("test_")}
        if not hits:
            raise SystemExit(f"no test file matches {w!r}")
        out |= hits
    return sorted(out)


def run(name):
    t = time.monotonic()
    # With Windows' __COMPAT_LAYER set (Git Bash can inherit it), Edge starts and exits without printing the page.
    env = {**{k: v for k, v in os.environ.items() if k.upper() != "__COMPAT_LAYER"}, "PYTHONIOENCODING": "utf-8"}
    p = subprocess.run([sys.executable, "-m", "unittest", name], cwd=TOOLS, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env)
    m = re.search(r"^Ran (\d+) tests? in", p.stderr, re.M)
    skipped = re.search(r"skipped=(\d+)", p.stderr)
    # a file in which nothing ran has not passed
    return name, p.returncode == 0 and bool(m) and int(m[1]) > 0, int(m[1]) if m else 0, int(skipped[1]) if skipped else 0, time.monotonic() - t, p.stdout + p.stderr


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*", metavar="name", help="parts of test file names, or 'pages'; none means every file")
    ap.add_argument("-j", "--jobs", type=int, default=max(1, min(8, (os.cpu_count() or 2) // 2)), help="files at a time (default %(default)s)")
    a = ap.parse_args(argv)
    names = pick([p.stem for p in TOOLS.glob("test_*.py")], a.words)
    start, results = time.monotonic(), []
    for jobs, batch in ((a.jobs, [n for n in names if n not in ALONE]), (1, [n for n in names if n in ALONE])):
        with ThreadPoolExecutor(jobs) as pool:
            for f in as_completed([pool.submit(run, n) for n in batch]):
                results.append(f.result())
                name, ok, n, skipped, secs, _ = results[-1]
                print(f"{'ok  ' if ok else 'FAIL'} {secs:6.1f}s {n:4} tests  {name}" + (f"  ({skipped} skipped)" if skipped else ""), flush=True)
    bad = [r for r in results if not r[1]]
    for r in bad:
        print(f"\n===== {r[0]}\n{r[5]}")
    print(f"\n{'FAILED: ' + ', '.join(r[0] for r in bad) if bad else 'OK'}: {sum(r[2] for r in results)} tests in {len(results)} files, "
          f"{sum(r[3] for r in results)} skipped, {time.monotonic() - start:.0f}s")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
