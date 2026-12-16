"""English review of lesson text: the mechanical steps around the agents (see .claude/skills/english-review).

  scope   LESSON                               the line ranges the learner page shows: the only lines to question or rewrite
  check   LESSON EDITOR_REPORT                 refuse rewrites that cannot be applied, break the brief's hard limits or
                                               change text the learner page does not show
  cold    QUESTIONS LESSON [--report R] --out F  the cold reader's file: originals, or with R the rewrites only; passages the
                                               learner page does not show are left out
  facts   EDITOR_REPORT --out F                the fact checker's file: no editor reasoning
  blind   EDITOR_REPORT --out F --key K        shuffled, unlabelled versions for the blind judge; the key goes to K only
  decide  --report R --check C --factcheck F --blind B --key K --cold-original O --cold-rewrite W --out D
                                               the acceptance rule, one result per rewrite
  apply   LESSON DECISIONS... [--dry-run]      replace each accepted original by its rewrite (exact text, found once)

Judgement stays with the agents; this file only moves their outputs and applies the rule. Which lines the learner page
shows is build_site.py's rule (learner_lines), not a copy of it.
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

import build_site

PASS_CLASSES = {"same_passage_repeat", "kept_elsewhere", "restated"}
FAIL_CLASSES = {"lost", "invented", "false_or_misleading", "editor_note_in_text"}
EFFORT = ["easy", "had to reread", "partly", "could not"]    # best first
SPLIT_SLACK = 5         # words a rewrite may grow by when it only splits an overloaded sentence
REASON_MAX_WORDS = 25   # the brief says "at most about 20"
LINE_CITE = re.compile(r"\(\s*(?:see\s+)?lines?\s+\d+", re.I)


def words(text):
    return len(text.split())


def visible_ranges(lesson_text):
    """The learner-visible lines of the lesson as (first, last) line numbers, counted from 1, blank lines at either end of a
    range left out."""
    lines, shown = lesson_text.splitlines(), build_site.learner_lines(lesson_text)
    ranges, start = [], None
    for n, line in enumerate(lines + [""], 1):
        if n <= len(lines) and shown[n - 1] and (start is not None or line.strip()):
            start = start or n
            if line.strip():
                end = n
        elif start is not None:
            ranges.append((start, end))
            start = None
    return ranges


def _hidden(lesson_text, first, last):
    """True if any of the lines first..last (counted from 1) is one the learner page does not show."""
    shown = build_site.learner_lines(lesson_text)
    return not all(shown[n - 1] for n in range(first, last + 1) if 1 <= n <= len(shown))


def check(lesson_text, report):
    """Problems per flagged line that make a rewrite unusable before any agent looks at it."""
    problems, seen = {}, set()
    for e in report.get("flagged", []):
        line, out = e.get("line"), []
        if line in seen:
            out.append(f"line {line} is flagged twice")
        seen.add(line)
        original, rewrite = e.get("original") or "", e.get("rewrite") or ""
        if not original.strip() or not rewrite.strip():
            out.append("original or rewrite is empty")
        else:
            n = lesson_text.count(original)
            if n != 1:
                out.append(f"original text found {n} times in the lesson (must be exactly once)")
            else:
                first = lesson_text[:lesson_text.index(original)].count("\n") + 1
                if _hidden(lesson_text, first, first + original.count("\n")):
                    out.append("the learner page does not show this passage (a section or note left off the page); "
                               "rewrite only learner-visible text")
            if original == rewrite:
                out.append("rewrite is identical to the original")
        if LINE_CITE.search(rewrite):
            out.append("rewrite contains a line citation")
        reason = e.get("reason_sentence") or ""
        allowance = SPLIT_SLACK
        if reason:
            if e.get("job") not in ("reason", "both"):
                out.append("reason_sentence given but job is not reason or both")
            if reason not in rewrite:
                out.append("reason_sentence does not appear in the rewrite")
            if words(reason) > REASON_MAX_WORDS:
                out.append(f"reason_sentence has {words(reason)} words (limit {REASON_MAX_WORDS})")
            allowance += words(reason)
        if original and words(rewrite) > words(original) + allowance:
            out.append(f"word budget: rewrite {words(rewrite)} words, original {words(original)}, "
                       f"allowed {words(original) + allowance}")
        if out:
            problems.setdefault(line, []).extend(out)
    return problems


def _plain(text):
    return " ".join(re.sub(r"[*_`#>]|^\s*(?:[-+]|\d+\.)\s+", "", text).lower().split())


def cold(questions, lesson_text, report=None, left_out=None):
    """Passages with the question writer's questions, one version only: the lesson's own lines, or, given the
    editor's report, the rewrites of the flagged lines (and nothing else). A passage on a line the learner page does not
    show is left out; its line number is added to left_out, if given."""
    lines = lesson_text.splitlines()
    rewrites = {str(e["line"]): e["rewrite"] for e in (report or {}).get("flagged", [])}
    items = []
    for p in questions.get("passages", []):
        qs = [q["q"] for q in p.get("questions", [])]
        if not qs:
            continue
        line = str(p["line"])
        if _hidden(lesson_text, int(p["line"]), int(p["line"])):
            if left_out is not None:
                left_out.append(p["line"])
            continue
        if report is not None:
            if line not in rewrites:
                continue
            text = rewrites[line]
        else:
            n = int(p["line"])
            if not 1 <= n <= len(lines):
                raise ValueError(f"line {n} is outside the lesson")
            text = lines[n - 1]
            if _plain(p.get("first_words", "")) not in _plain(text):
                raise ValueError(f"line {n} does not start with {p.get('first_words')!r}; line numbers do not match")
        items.append({"line": p["line"], "passage": text, "questions": qs})
    return items


FACT_FIELDS = ("line", "original", "rewrite", "role", "restated_from", "repeated_at", "loosened")


def facts(report):
    """What the fact checker may see of each rewrite: the text, its role and the editor's line pointers, not why."""
    return [{k: e.get(k) for k in FACT_FIELDS} for e in report.get("flagged", [])]


def blind(report, rng=None):
    """Original and rewrite per passage under shuffled letters. Returns (judge file, key)."""
    rng = rng or random.SystemRandom()
    items, key = [], {}
    for e in report.get("flagged", []):
        pair = [("original", e["original"]), ("rewrite", e["rewrite"])]
        rng.shuffle(pair)
        items.append({"line": e["line"], "versions": {"A": pair[0][1], "B": pair[1][1]}})
        key[str(e["line"])] = {"A": pair[0][0], "B": pair[1][0]}
    return items, key


def _by_line(entries):
    return {str(x.get("line")): x for x in entries or []}


def _effort(answer):
    return EFFORT.index(answer["effort"]) if answer and answer.get("effort") in EFFORT else len(EFFORT) - 1


def decide(report, check_problems, factcheck, blind_result, key, cold_original, cold_rewrite):
    """A rewrite is accepted only if it passes the check, the fact check passes, the blind judge does not prefer
    the original, and the cold reader does no worse on any question than on the original."""
    fc, bl, co, cw = _by_line(factcheck), _by_line(blind_result), _by_line(cold_original), _by_line(cold_rewrite)
    results = []
    for e in report.get("flagged", []):
        line, failures = str(e["line"]), []
        failures += [f"check: {p}" for p in check_problems.get(e["line"], check_problems.get(line, []))]
        f = fc.get(line)
        restated = []
        if f is None:
            failures.append("fact check: no verdict for this passage")
        else:
            for d in f.get("differences", []):
                c = d.get("class")
                if c not in PASS_CLASSES:
                    failures.append(f"fact check: {c}: {d.get('what', '')}")
                elif c == "restated":
                    restated.append(d.get("evidence", ""))
            if f.get("verdict") != "pass" and not any(x.startswith("fact check:") for x in failures):
                failures.append("fact check: verdict fail")
        b = bl.get(line)
        if b is None or line not in key:
            failures.append("blind judge: no verdict for this passage")
        elif b.get("prefer") not in ("A", "B", "equal"):
            failures.append(f"blind judge: unreadable verdict {b.get('prefer')!r}")
        elif b["prefer"] != "equal" and key[line][b["prefer"]] == "original":
            failures.append(f"blind judge prefers the original ({b.get('strength', '')}): {b.get('why', '')}")
        o = co.get(line)
        if o and o.get("answers"):
            got = {a.get("q"): a for a in (cw.get(line) or {}).get("answers", [])}
            for a in o["answers"]:
                before, after = _effort(a), _effort(got.get(a.get("q")))
                if after > before:
                    failures.append(f"cold reader did worse on {a.get('q')!r}: "
                                    f"{EFFORT[before]} on the original, {EFFORT[after]} on the rewrite")
        results.append({"line": e["line"], "accepted": not failures, "failures": failures,
                        "original": e["original"], "rewrite": e["rewrite"],
                        "manifest": "factual" if restated else "framing", "restated": restated})
    return {"lesson": report.get("lesson"), "results": results}


def accepted(decision_files):
    """Accepted rewrites, a later file's result for a line replacing an earlier one (the repair attempt)."""
    out = {}
    for d in decision_files:
        for r in d.get("results", []):
            out[str(r["line"])] = r
    return [r for r in out.values() if r.get("accepted")]


def apply(text, pairs):
    """Replace each original by its rewrite. Every original must occur exactly once and no two may overlap;
    otherwise nothing is changed."""
    spans = []
    for original, rewrite in pairs:
        n = text.count(original)
        if not original or n != 1:
            raise ValueError(f"original found {n} times (must be exactly once): {original[:80]!r}")
        i = text.index(original)
        spans.append((i, i + len(original), rewrite))
    spans.sort()
    for (_, end, _), (start, _, _) in zip(spans, spans[1:]):
        if start < end:
            raise ValueError("two originals overlap; apply them in separate runs")
    out, pos = [], 0
    for start, end, rewrite in spans:
        out += [text[pos:start], rewrite]
        pos = end
    return "".join(out + [text[pos:]])


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _dump(obj, path):
    Path(path).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sc = sub.add_parser("scope")
    sc.add_argument("lesson")
    c = sub.add_parser("check")
    c.add_argument("lesson")
    c.add_argument("report")
    c.add_argument("--out")
    k = sub.add_parser("cold")
    k.add_argument("questions")
    k.add_argument("lesson")
    k.add_argument("--report")
    k.add_argument("--out", required=True)
    f = sub.add_parser("facts")
    f.add_argument("report")
    f.add_argument("--out", required=True)
    b = sub.add_parser("blind")
    b.add_argument("report")
    b.add_argument("--out", required=True)
    b.add_argument("--key", required=True)
    d = sub.add_parser("decide")
    for name in ("report", "check", "factcheck", "blind", "key", "cold-original", "cold-rewrite", "out"):
        d.add_argument(f"--{name}", required=name != "check")
    a = sub.add_parser("apply")
    a.add_argument("lesson")
    a.add_argument("decisions", nargs="+")
    a.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    if args.cmd == "scope":
        ranges = visible_ranges(Path(args.lesson).read_text(encoding="utf-8"))
        print("Learner-visible lines (write questions and rewrites only for these; read the whole lesson for context): "
              + ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in ranges))
        return 0
    if args.cmd == "check":
        text = Path(args.lesson).read_text(encoding="utf-8")
        problems = check(text, _load(args.report))
        if args.out:
            _dump({str(k): v for k, v in problems.items()}, args.out)
        for line, ps in problems.items():
            for p in ps:
                print(f"line {line}: {p}")
        print(f"{len(problems)} rewrite(s) with problems.")
        return 1 if problems else 0
    if args.cmd == "cold":
        text = Path(args.lesson).read_text(encoding="utf-8")
        left_out = []
        items = cold(_load(args.questions), text, _load(args.report) if args.report else None, left_out)
        _dump(items, args.out)
        print(f"{len(items)} passage(s) with questions ({'rewrites' if args.report else 'originals'}).")
        if left_out:
            print(f"{len(left_out)} passage(s) left out: the learner page does not show them (lines "
                  + ", ".join(map(str, left_out)) + ").")
        return 0
    if args.cmd == "facts":
        items = facts(_load(args.report))
        _dump(items, args.out)
        print(f"{len(items)} rewrite(s) for the fact check.")
        return 0
    if args.cmd == "blind":
        items, key = blind(_load(args.report))
        if Path(args.out).resolve().parent == Path(args.key).resolve().parent:
            print("warning: the key is in the same folder as the judge's file; keep it where the judge cannot read it")
        _dump(items, args.out)
        _dump(key, args.key)
        print(f"{len(items)} passage(s) shuffled.")
        return 0
    if args.cmd == "decide":
        result = decide(_load(args.report), _load(args.check) if args.check else {}, _load(args.factcheck),
                        _load(args.blind), _load(args.key), _load(args.cold_original), _load(args.cold_rewrite))
        _dump(result, args.out)
        for r in result["results"]:
            print(f"line {r['line']}: {'accepted (' + r['manifest'] + ')' if r['accepted'] else 'FAILED'}")
            for f in r["failures"]:
                print(f"  {f}")
        return 0
    if args.cmd == "apply":
        path = Path(args.lesson)
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        chosen = accepted([_load(p) for p in args.decisions])
        try:
            new = apply(text, [(r["original"], r["rewrite"]) for r in chosen])
        except ValueError as exc:
            print(f"refused, nothing changed: {exc}")
            return 1
        if not args.dry_run:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(new)
        print(f"{'would replace' if args.dry_run else 'replaced'} {len(chosen)} passage(s) in {path.name}: "
              + ", ".join(f"line {r['line']}" for r in sorted(chosen, key=lambda r: int(r['line']))))
        return 0


if __name__ == "__main__":
    sys.exit(main())
