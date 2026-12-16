#!/usr/bin/env python3
"""Portable, stdlib-only CLI for a learning repo. Does not call any LLM and never grades.

Commands
  validate   check every course (or --domain) plus the attempts log
  status     lessons, per-concept evidence-derived proficiency, review dates
  next       deterministic suggestion for what to study next
  questions  list bank prompts (answer keys omitted)
  due        due concepts and due/unseen bank questions
  record     append ONE learner-confirmed attempt to state/attempts.jsonl
  sources    check the course source catalog (files present, hashes, text files, claim counts)
  spine      list curriculum-spine units and their mapping; --check re-fetches pages and compares fingerprints
  crosswalk  spine unit -> module -> lesson -> objective (version, depth) -> sections -> items -> evidence
  packet     print the independent validator's brief for --lesson (round-aware)
  validation show / --add FILE / --decide validation rounds and approval for --lesson
  calibrate  run deterministic checks on calibration fixtures; --score FILE scores an LLM validator run
  insights   learner-evidence patterns that may call for an instructional change
  feedback   log learner-reported confusion (learner's own words)
  position   show, or with --lesson/--section/--next save, where the learner is (any tutor resumes from it)
  changes    claims-first revision check: changed factual lines vs a git revision must be in the change manifest
  backup     copy state/ and notes/ to the backup folder set with --dest (saved in state/backup.json); never deletes

The learner's record (state/, notes/) is not tracked in git; the learner-facing commands create it on first use.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys

import quality

ROOT = Path(__file__).resolve().parent.parent
# STUDY_DATA_ROOT relocates courses/ and state/ (tests, or a second learner); tooling and profiles stay in the repo.
DATA_ROOT = Path(os.environ.get("STUDY_DATA_ROOT") or ROOT)
COURSE_DIR = DATA_ROOT / "courses"
LOG = DATA_ROOT / "state" / "attempts.jsonl"

REVIEW_DAYS = (1, 3, 7, 14, 30, 60)   # heuristic spacing ladder, not a validated model
RETENTION_DAYS = 7                    # min gap before a repeat counts as "retained"
KINDS = ("unit", "mechanism", "integration", "transfer")
HIGHER = {"mechanism", "integration", "transfer"}
MODES = ("diagnostic", "practice", "assess", "review")
COLD_MODES = {"diagnostic", "assess", "review"}   # answer not just shown/scaffolded
LESSON_STATUSES = ("draft_outline", "draft", "review_candidate", "reviewed")
READY = {"review_candidate", "reviewed"}
LEVELS = ("unseen", "attempted", "recognition", "developing", "applied", "retained")
UPSTREAM_LEVEL = {   # approximate Jane Street 0-5 equivalent; see METHOD.md
    "unseen": "0", "attempted": "1", "recognition": "2",
    "developing": "3", "applied": "4", "retained": "4+",
}


# ---------------------------------------------------------------- loading
def domains():
    return sorted(p.parent.name for p in COURSE_DIR.glob("*/curriculum.json"))


def resolve_domain(domain):
    if domain:
        return domain
    found = domains()
    if len(found) == 1:
        return found[0]
    raise ValueError(f"Specify --domain (available: {', '.join(found) or 'none'})")


def load_course(domain, folder=None):
    folder = Path(folder) if folder else COURSE_DIR / domain
    target = folder / "curriculum.json"
    if not target.exists():
        raise ValueError(f"Unknown domain: {domain!r}; expected {target}")
    return folder, json.loads(target.read_text(encoding="utf-8"))


def lesson_number(course, lesson_id):
    """The number a reader sees: the lesson's place in the curriculum's study order. Ids are only creation labels."""
    return 1 + next(i for i, l in enumerate(course["lessons"]) if l["id"] == lesson_id)


def lesson_label(course, lesson_id):
    """The id with the number the lesson pages show, e.g. "L04 (Lesson 4)"; the bare id if the course has no such lesson."""
    known = any(l["id"] == lesson_id for l in course["lessons"])
    return f"{lesson_id} (Lesson {lesson_number(course, lesson_id)})" if known else str(lesson_id)


def load_banks(folder, course):
    questions = {}
    for lesson in course["lessons"]:
        bankfile = lesson.get("assessment_file")
        if not bankfile:
            continue
        bank = json.loads((folder / bankfile).read_text(encoding="utf-8"))
        if bank["lesson_id"] != lesson["id"]:
            raise ValueError(f"Assessment lesson mismatch for {lesson['id']}")
        for question in bank["questions"]:
            if question["id"] in questions:
                raise ValueError(f"Repeated question id: {question['id']}")
            questions[question["id"]] = dict(question, lesson_id=lesson["id"])
    return questions


def load_attempts():
    if not LOG.exists():
        return []
    events = []
    for number, line in enumerate(LOG.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Malformed attempts log line {number}: {exc}") from exc
    return events


# ---------------------------------------------------------------- evidence
def mode_of(a):
    return a.get("mode") or "assess"   # v1 log entries pre-date modes; they came from /assess


def is_independent(a):
    return a["score"] == 2 and a.get("hints", 0) == 0


def day_of(a):
    return date.fromisoformat(a["date"][:10])


def item_key(a):
    return a.get("question_id") or "adhoc:" + (a.get("asked") or a["date"])


def attempt_history(attempts, domain, qid):
    return sorted((a for a in attempts if a.get("domain") == domain and a.get("question_id") == qid),
                  key=lambda a: a["date"])


def concept_history(attempts, domain, concept):
    return sorted((a for a in attempts if a.get("domain") == domain and concept in a.get("concept_ids", [])),
                  key=lambda a: a["date"])


def next_due(history):
    """Next review date. A *day* counts as a success only if every attempt that day was
    independent (score 2, no hints); repeats within one day do not count as spacing."""
    if not history:
        return date.min
    days = {}
    for a in history:
        days.setdefault(day_of(a), []).append(a)
    streak = 0
    for day in sorted(days):
        streak = streak + 1 if all(is_independent(a) for a in days[day]) else 0
    interval = REVIEW_DAYS[min(streak, len(REVIEW_DAYS)) - 1] if streak else 1
    return max(days) + timedelta(days=interval)


DEFAULT_RULE = {"classes": sorted(HIGHER), "min_distinct_items": 2, "need_one_of": ["integration", "transfer"]}


def depth_ok(a, target):
    """Evidence counts toward a target depth only if the item was rated at that depth or deeper.
    Unrated (legacy or ad-hoc without --depth) evidence never establishes a depth-targeted level."""
    if target is None:
        return True
    d = a.get("item_depth")
    return d in quality.DEPTHS and quality.depth_index(d) >= quality.depth_index(target)


def _rule_gaps(history, target, rule):
    indep = [a for a in history if is_independent(a) and a["question_type"] in rule["classes"] and depth_ok(a, target)]
    missing = []
    if len({item_key(a) for a in indep}) < rule["min_distinct_items"]:
        missing.append(f"needs >={rule['min_distinct_items']} different independent {'/'.join(rule['classes'])} items"
                       + (f" rated {target}+" if target else ""))
    if rule["need_one_of"] and not any(a["question_type"] in rule["need_one_of"] for a in indep):
        missing.append(f"needs an independent {'/'.join(rule['need_one_of'])} item" + (f" rated {target}+" if target else ""))
    if not any(mode_of(a) in COLD_MODES for a in indep):
        missing.append("needs one independent answer outside practice mode")
    return indep, missing


def applied_depth(history):
    """Deepest depth at which the 'applied' rule of that depth's profile is met (or None). Survives target changes."""
    best = None
    for d in quality.DEPTHS:
        if not _rule_gaps(history, d, quality.applied_rule(d))[1]:
            best = d
    return best


def proficiency(history, target=None):
    """Derive a descriptive level from recorded attempts only. Returns (level, reasons, lapsed).
    With a target depth, 'applied'/'retained' use that depth's rule and only evidence rated at that depth or deeper;
    shallower independent evidence supports at most 'developing'."""
    if not history:
        return "unseen", ["no recorded attempts"], False
    rule = quality.applied_rule(target) if target else DEFAULT_RULE
    credited = [a for a in history if a["score"] >= 1]
    higher_credit = [a for a in credited if a["question_type"] in HIGHER]
    if not credited:
        level, reasons = "attempted", ["attempts recorded but none credited yet"]
    elif not higher_credit and "unit" not in rule["classes"]:
        level, reasons = "recognition", ["credit only on unit (recall/identification) items"]
    else:
        level, reasons = "developing", ["mechanism-level credit, but not yet the independent evidence for 'applied'"]
        indep, missing = _rule_gaps(history, target, rule)
        if missing:
            reasons = missing
            if target and not _rule_gaps(history, None, rule)[1]:
                reasons = [f"independent evidence exists only on items rated below {target}; "
                           f"{target} proficiency needs items that demand {target}"] + missing
        else:
            level, reasons = "applied", [f"independent on >={rule['min_distinct_items']} distinct items"
                                         + (f" rated {target}+" if target else "") + " per the applied rule"]
            first = min(day_of(a) for a in indep)
            later = [a for a in indep
                     if mode_of(a) in COLD_MODES and (day_of(a) - first).days >= RETENTION_DAYS]
            if later:
                level, reasons = "retained", [f"independent again >= {RETENTION_DAYS} days after first independent success"]
    cold = [a for a in history if mode_of(a) in COLD_MODES]
    lapsed = bool(cold) and not is_independent(cold[-1]) and LEVELS.index(level) > LEVELS.index("developing")
    if lapsed:
        level, reasons = "developing", ["most recent unscaffolded attempt was not independent (lapse); revisit"]
    return level, reasons, lapsed


def scaffolding(history, n=3):
    """Current guidance need, from the last n attempts (heuristic; independent of depth and level).
    low: all independent and unscaffolded; high: average hints >= 1.5 or >= 2 incorrect; else medium."""
    recent = history[-n:]
    if not recent:
        return "unknown"
    if all(is_independent(a) and mode_of(a) in COLD_MODES for a in recent):
        return "low"
    if sum(a.get("hints", 0) for a in recent) / len(recent) >= 1.5 or sum(a["score"] == 0 for a in recent) >= 2:
        return "high"
    return "medium"


def concept_target(course, cid):
    """Target depth for a concept: its own override, else the lesson that teaches it, else the course."""
    c = next((c for c in course["concepts"] if c["id"] == cid), {})
    if c.get("target_depth"):
        return c["target_depth"]
    for lesson in course["lessons"]:
        if cid in lesson["concept_ids"]:
            return quality.lesson_target(course, lesson)
    return course.get("target_depth")


def evidence_counts(history):
    """{kind: (independent, assisted_or_partial, incorrect)} for display."""
    out = {}
    for kind in KINDS:
        rows = [a for a in history if a["question_type"] == kind]
        ind = sum(is_independent(a) for a in rows)
        wrong = sum(a["score"] == 0 for a in rows)
        out[kind] = (ind, len(rows) - ind - wrong, wrong)
    return out


# ---------------------------------------------------------------- validation
def _lesson_prereq_closure(lessons, lid, seen=None):
    seen = set() if seen is None else seen
    for p in lessons[lid].get("prerequisite_lesson_ids", []):
        if p in seen:
            continue
        seen.add(p)
        _lesson_prereq_closure(lessons, p, seen)
    return seen


def _check_acyclic(graph, label):
    visited, active = set(), set()

    def dfs(node):
        if node in active:
            raise ValueError(f"Circular {label} graph at {node}")
        if node in visited:
            return
        active.add(node)
        for previous in graph[node]:
            dfs(previous)
        active.remove(node)
        visited.add(node)
    for node in graph:
        dfs(node)


def validate(domain, folder=None, quiet=False):
    folder, course = load_course(domain, folder)
    depth_warnings = []
    if course.get("target_depth"):   # legacy courses without a target depth skip depth checks
        quality.load_profiles()
        quality.depth_index(course["target_depth"])
    module_ids = [m["id"] for m in course["modules"]]
    lesson_ids = [l["id"] for l in course["lessons"]]
    concept_ids = [c["id"] for c in course["concepts"]]
    for label, values in (("module", module_ids), ("lesson", lesson_ids), ("concept", concept_ids)):
        if len(values) != len(set(values)):
            raise ValueError(f"Duplicate {label} ID")
    module_set, lesson_set, concept_set = set(module_ids), set(lesson_ids), set(concept_ids)
    concepts = {c["id"]: c for c in course["concepts"]}
    lessons = {l["id"]: l for l in course["lessons"]}
    for m in course["modules"]:
        if not set(m.get("lesson_ids", [])).issubset(lesson_set):
            raise ValueError(f"Unknown lesson in module {m['id']}")
    for c in course["concepts"]:
        if c["id"] in c.get("prerequisites", []):
            raise ValueError(f"Self-dependent concept: {c['id']}")
        if not set(c.get("prerequisites", [])).issubset(concept_set):
            raise ValueError(f"Bad prerequisites in concept {c['id']}")
    _check_acyclic({c: concepts[c].get("prerequisites", []) for c in concepts}, "concept prerequisite")
    for lid, lesson in lessons.items():
        prereqs = lesson.get("prerequisite_lesson_ids", [])
        if lid in prereqs or not set(prereqs).issubset(lesson_set):
            raise ValueError(f"Bad lesson prerequisites for {lid}")
    _check_acyclic({l: lessons[l].get("prerequisite_lesson_ids", []) for l in lessons}, "lesson prerequisite")

    qs = load_banks(folder, course)
    for lid, lesson in lessons.items():
        if lesson["status"] not in LESSON_STATUSES:
            raise ValueError(f"Lesson {lid} has unknown status {lesson['status']!r}")
        if lesson["module_id"] not in module_set:
            raise ValueError(f"Unknown module for lesson {lid}")
        if lid not in next(m for m in course["modules"] if m["id"] == lesson["module_id"]).get("lesson_ids", []):
            raise ValueError(f"Lesson {lid} not included in its module lesson_ids")
        lconcepts = set(lesson["concept_ids"])
        if not lconcepts.issubset(concept_set):
            raise ValueError(f"Unknown concept in lesson {lid}")
        lesson_file = folder / lesson["lesson_file"]
        if not lesson_file.exists():
            raise ValueError(f"Missing lesson file for {lid}")
        # Every concept prerequisite must be taught here or in an earlier (prerequisite) lesson.
        taught = set(lconcepts)
        for p in _lesson_prereq_closure(lessons, lid):
            taught |= set(lessons[p]["concept_ids"])
        for cid in lconcepts:
            gap = set(concepts[cid].get("prerequisites", [])) - taught
            if gap:
                raise ValueError(f"Lesson {lid}: concept {cid} needs {sorted(gap)}, not taught in {lid} or its prerequisite lessons")
        objectives = lesson.get("objectives", [])
        oids = [o["id"] for o in objectives]
        if len(oids) != len(set(oids)):
            raise ValueError(f"Duplicate objective ID in {lid}")
        for o in objectives:
            if not o.get("text") or not o.get("concept_ids") or not set(o["concept_ids"]).issubset(lconcepts):
                raise ValueError(f"Objective {o['id']} must have text and concept_ids declared in {lid}")
        if lesson["status"] not in READY:
            continue
        if not lesson.get("assessment_file"):
            raise ValueError(f"Non-draft lesson {lid} is missing assessment bank")
        if not objectives:
            raise ValueError(f"Non-draft lesson {lid} has no objectives")
        text = lesson_file.read_text(encoding="utf-8")
        for oid in oids:
            if oid not in text:
                raise ValueError(f"Objective {oid} is not referenced in {lesson['lesson_file']}")
        mine = [q for q in qs.values() if q["lesson_id"] == lid]
        types = {q["type"] for q in mine}
        if not ({"unit", "mechanism"} <= types and types & {"integration", "transfer"}):
            raise ValueError(f"Lesson {lid} lacks a mix of unit, mechanism and integration/transfer questions")
        for q in mine:
            if not q.get("objective_ids") or not set(q["objective_ids"]).issubset(set(oids)):
                raise ValueError(f"Question {q['id']} must reference objectives of {lid}")
        covered_o = set().union(*(q.get("objective_ids", []) for q in mine)) if mine else set()
        if set(oids) - covered_o:
            raise ValueError(f"Lesson {lid}: objectives without any assessment item: {sorted(set(oids) - covered_o)}")
        covered_c = set().union(*(q["concept_ids"] for q in mine)) if mine else set()
        if lconcepts - covered_c:
            raise ValueError(f"Lesson {lid}: concepts without any assessment item: {sorted(lconcepts - covered_c)}")
        if course.get("target_depth"):
            depth_warnings += quality.check_depth(course, lesson, text, mine)
        known_objectives = {o["id"] for l in lessons.values() for o in l.get("objectives", [])}
        for o in objectives:
            for r in o.get("requires", []):
                if r not in known_objectives or r == o["id"]:
                    raise ValueError(f"Objective {o['id']} requires unknown objective {r}")
                owner = next(l["id"] for l in lessons.values() if any(x["id"] == r for x in l.get("objectives", [])))
                if owner != lid and owner not in _lesson_prereq_closure(lessons, lid):
                    raise ValueError(f"Objective {o['id']} requires {r} from {owner}, which is not a prerequisite lesson of {lid}")
    for qid, q in qs.items():
        if q["type"] not in KINDS:
            raise ValueError(f"Unknown question type {qid}: {q['type']}")
        if q.get("difficulty") not in (1, 2, 3):
            raise ValueError(f"Question {qid} difficulty must be 1, 2 or 3")
        if not q.get("prompt") or not q.get("answer_criteria") or not q.get("common_misconceptions"):
            raise ValueError(f"Missing question/rubric/misconceptions in {qid}")
        if not set(q["concept_ids"]).issubset(concept_set):
            raise ValueError(f"Unknown concept in question {qid}")
        if not set(q["concept_ids"]).issubset(set(lessons[q["lesson_id"]]["concept_ids"])):
            raise ValueError(f"Question {qid} tests a concept not declared in its lesson")
    _check_objective_graph(lessons)
    validate_sources(folder, lessons)
    depth_warnings += quality.validate_spines(folder, course)
    figure_sets = quality.validate_figures(folder, course)
    for sid in figure_sets:
        rep = quality.load_report(folder, sid)
        if rep:
            quality.check_report(rep)
        if quality.approval_state(folder, course, sid)["state"] == "stale":
            depth_warnings.append(f"Figure set {sid}: changed since its validation approval; revalidate before routine use")
    depth_warnings += quality.validate_tracked_photos(folder, figure_sets)
    depth_warnings += validate_language(folder, course, figure_sets)
    depth_warnings += validate_position(domain, course, folder)
    if (folder / "pages").is_dir():                       # hand-laid lesson pages: the same check as lesson_page.py check
        import lesson_page                                # here, not at the top: lesson_page imports this module
        ok, lines = lesson_page.check(domain)
        if not ok:
            raise ValueError("lesson page check failed (python3 tools/lesson_page.py check):\n"
                             + "\n".join(l for l in lines if ": FAIL " in l))
    for lid, lesson in lessons.items():
        rep = quality.load_report(folder, lid)
        if rep:
            quality.check_report(rep)
        state = quality.approval_state(folder, course, lid)
        if lesson["status"] == "reviewed" and state["state"] != "approved":
            raise ValueError(f"Lesson {lid} is 'reviewed' but has no current validation approval "
                             f"(state: {state['state']}); approved content may not be replaced by unvalidated revisions")
        if state["state"] == "stale":
            depth_warnings.append(f"Lesson {lid}: content changed since its validation approval; revalidate before routine use")
    warnings = depth_warnings + validate_attempts(domain, qs, concept_set, lessons)
    if not quiet:
        print(f"PASS {domain}: {len(course['modules'])} modules, {len(course['lessons'])} lessons, "
              f"{len(course['concepts'])} concepts, {len(qs)} assessed questions")
        for w in warnings:
            print(f"WARN {w}")
    return warnings


def validate_language(folder, course, figure_sets):
    """Glossary schema and approval, wording the glossary says to avoid, defined terms missing from the glossary, and
    text diagrams (fenced blocks) in lessons. Returns warnings."""
    warnings = []
    catalog = load_catalog(folder) or {"sources": []}
    g = quality.validate_glossary(folder, {s["id"] for s in catalog["sources"]})
    if g is not None:
        rep = quality.load_report(folder, quality.GLOSSARY_ID)
        if rep:
            quality.check_report(rep)
        if quality.approval_state(folder, course, quality.GLOSSARY_ID)["state"] == "stale":
            warnings.append("Glossary: changed since its validation approval; revalidate the changed entries (delta review)")
        pending = [e["key"] for e in g["entries"] if e["status"] != "verified"]
        if pending:
            warnings.append(f"Glossary: entries still need a source: {', '.join(pending)}")
    texts = {}
    for l in course["lessons"]:
        texts[l["lesson_file"]] = (folder / l["lesson_file"]).read_text(encoding="utf-8")
        if l.get("assessment_file") and (folder / l["assessment_file"]).exists():
            texts[l["assessment_file"]] = (folder / l["assessment_file"]).read_text(encoding="utf-8")
    for s in figure_sets.values():
        for f in s["files"]:
            texts[f] = (folder / f).read_text(encoding="utf-8")
    if figure_sets:
        texts["visuals/figures.json"] = (folder / "visuals" / "figures.json").read_text(encoding="utf-8")
    for name, text in texts.items():
        for avoid, use, key, n in quality.glossary_avoid_hits(text, g):
            warnings.append(f"{name}: uses {avoid!r} {n}x; the glossary ({key}) says use {use!r}")
    for l in course["lessons"]:
        text = texts[l["lesson_file"]]
        if g is not None:
            known = {m.lower() for e in g["entries"] for m in e.get("match", []) + [e["term"]]}
            missing = [t for t in quality.defined_terms(text) if t.lower() not in known]
            if missing:
                warnings.append(f"Lesson {l['id']}: defines terms not in the glossary: {', '.join(missing)}")
        fences = [i + 1 for i, line in enumerate(text.splitlines()) if line.strip().startswith("```")]
        if fences:
            warnings.append(f"Lesson {l['id']}: text diagram or code block at line(s) {', '.join(map(str, fences[::2]))}; "
                            "use a drawn figure")
    return warnings


def _check_objective_graph(lessons):
    graph = {o["id"]: o.get("requires", []) for l in lessons.values() for o in l.get("objectives", [])}
    if len(graph) != sum(len(l.get("objectives", [])) for l in lessons.values()):
        raise ValueError("Duplicate objective ID across lessons")
    quality_graph = {k: [r for r in v if r in graph] for k, v in graph.items()}
    _check_acyclic(quality_graph, "objective prerequisite")


def validate_attempts(domain, questions, concept_set, lessons=None):
    warnings = []
    objectives = {o["id"]: o for l in (lessons or {}).values() for o in l.get("objectives", [])}
    for n, a in enumerate(load_attempts(), 1):
        if a.get("domain") != domain:
            continue
        for key in ("date", "score", "question_type", "concept_ids"):
            if key not in a:
                raise ValueError(f"attempts line {n}: missing {key}")
        datetime.fromisoformat(a["date"])
        if a["score"] not in (0, 1, 2) or a.get("hints", 0) < 0:
            raise ValueError(f"attempts line {n}: bad score/hints")
        if a.get("confidence") is not None and not 1 <= a["confidence"] <= 5:
            raise ValueError(f"attempts line {n}: confidence must be 1-5 or null")
        if mode_of(a) not in MODES:
            raise ValueError(f"attempts line {n}: unknown mode {a.get('mode')!r}")
        if a.get("question_id") and a["question_id"] not in questions:
            warnings.append(f"attempts line {n}: question {a['question_id']} no longer in bank")
        if set(a["concept_ids"]) - concept_set:
            warnings.append(f"attempts line {n}: unknown concepts {sorted(set(a['concept_ids']) - concept_set)}")
        if a.get("item_depth") is not None and a["item_depth"] not in quality.DEPTHS:
            raise ValueError(f"attempts line {n}: unknown item_depth {a['item_depth']!r}")
        q = questions.get(a.get("question_id"))
        if q and a.get("question_version") and q.get("version") and a["question_version"] > q["version"]:
            raise ValueError(f"attempts line {n}: question {q['id']} v{a['question_version']} is newer than the bank (v{q['version']})")
        for ref in a.get("objective_refs", []):
            o = objectives.get(ref.get("id"))
            if not o:
                warnings.append(f"attempts line {n}: objective {ref.get('id')} no longer exists")
                continue
            versions = quality.objective_versions(o)
            if ref.get("version") not in versions:
                raise ValueError(f"attempts line {n}: objective {ref['id']} v{ref.get('version')} is not the current "
                                 "version or in its history; keep old versions in the objective's history")
            if ref.get("hash") and ref["hash"] != versions[ref["version"]]:
                raise ValueError(f"attempts line {n}: objective {ref['id']} v{ref['version']} changed since evidence "
                                 "was recorded; bump its version and keep the old text/depth in history")
    return warnings


# ---------------------------------------------------------------- sources and claims
SOURCE_ROLES = ("engine-specific", "theory", "practice", "physics")
CLAIM_STATUSES = ("verified", "reasoning", "defers-to-manual", "unverified", "conflict")
OPEN_CLAIMS = {"unverified", "conflict"}
CLAIM_KINDS = ("sourced-fact", "simplified-model", "illustrative-assumption", "instructor-example", "safety")
CLAIM_CATEGORIES = ("engine-specific", "principle", "typical-range", "hardware-practice", "physics",
                    "technology-status", "curriculum-framing")


def load_catalog(folder):
    path = folder / "sources" / "catalog.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def load_claims(folder):
    out = {}
    for path in sorted((folder / "claims").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        out[data.get("lesson_id") or data["artifact_id"]] = data
    return out


def validate_sources(folder, lessons):
    catalog = load_catalog(folder)
    ids, authority = set(), {}
    if catalog:
        for s in catalog["sources"]:
            if s["id"] in ids:
                raise ValueError(f"Duplicate source id {s['id']}")
            ids.add(s["id"])
            if s.get("role") not in SOURCE_ROLES:
                raise ValueError(f"Source {s['id']} role must be one of {SOURCE_ROLES}")
            if not s.get("license") or not s.get("use_for"):
                raise ValueError(f"Source {s['id']} needs license and use_for")
            bad = set(s.get("authority_for", [])) - set(CLAIM_CATEGORIES)
            if bad:
                raise ValueError(f"Source {s['id']}: unknown authority_for categories {sorted(bad)}")
            authority[s["id"]] = set(s.get("authority_for", []))
            for f in s.get("files", []):
                for key in ("path", "text"):
                    p = f.get(key)
                    if p and (p.startswith(("/", "\\")) or ".." in Path(p).parts):
                        raise ValueError(f"Source {s['id']}: file paths must be relative to sources/files/")
    sets = quality.load_figure_sets(folder)
    for lid, data in load_claims(folder).items():
        if lid not in lessons and lid not in sets:
            raise ValueError(f"Claims file for unknown lesson or figure set {lid}")
        owner = lessons[lid] if lid in lessons else lessons[sets[lid]["lesson"]]
        seen = set()
        for c in data["claims"]:
            cid = c.get("id")
            if not cid or cid in seen:
                raise ValueError(f"Claims {lid}: missing or duplicate claim id {cid!r}")
            seen.add(cid)
            if c.get("status") not in CLAIM_STATUSES:
                raise ValueError(f"Claim {cid}: status must be one of {CLAIM_STATUSES}")
            if not c.get("text"):
                raise ValueError(f"Claim {cid}: missing text")
            for cite in c.get("citations", []):
                if cite.get("source") not in ids:
                    raise ValueError(f"Claim {cid}: unknown source {cite.get('source')!r}")
                if not cite.get("loc"):
                    raise ValueError(f"Claim {cid}: citation needs a location (page/section)")
            if c["status"] == "verified" and not c.get("citations"):
                raise ValueError(f"Claim {cid}: 'verified' needs at least one catalog citation")
            if c["status"] in ("reasoning", "conflict") and not c.get("note"):
                raise ValueError(f"Claim {cid}: '{c['status']}' needs a note (the reasoning chain / the disagreement)")
            if c.get("kind") and c["kind"] not in CLAIM_KINDS:
                raise ValueError(f"Claim {cid}: kind must be one of {CLAIM_KINDS}")
            if c.get("category"):
                if c["category"] not in CLAIM_CATEGORIES:
                    raise ValueError(f"Claim {cid}: category must be one of {CLAIM_CATEGORIES}")
                if c["status"] == "verified" and not any(c["category"] in authority.get(cite["source"], ())
                                                         for cite in c.get("citations", [])):
                    raise ValueError(f"Claim {cid} ({c['category']}) is 'verified' but cites no source with authority "
                                     f"for that claim type (catalog authority_for)")
            for oid in c.get("objective_ids", []):
                if oid not in {o["id"] for o in owner.get("objectives", [])}:
                    raise ValueError(f"Claim {cid}: unknown objective {oid} for {lid}")
    claims = load_claims(folder)
    for lid, lesson in lessons.items():
        ledger = {c["id"] for c in claims.get(lid, {}).get("claims", [])}
        for o in lesson.get("objectives", []):
            bad = [r for r in o.get("references", []) if r not in ledger]
            if bad:
                raise ValueError(f"Objective {o['id']} references unknown claim(s) {bad} (claims/{lid}.json)")
        if lesson["status"] == "reviewed":
            data = claims.get(lid)
            if not data:
                raise ValueError(f"Lesson {lid} is 'reviewed' but has no claims ledger")
            still_open = [c["id"] for c in data["claims"] if c["status"] in OPEN_CLAIMS]
            if still_open:
                raise ValueError(f"Lesson {lid} is 'reviewed' but has open claims: {still_open}")


def _sha256(path):
    import hashlib
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_text(pdf, out):
    """pdftotext -> text file with [[page N]] markers (PDF page index). Returns pages written."""
    import shutil
    import subprocess
    exe = shutil.which("pdftotext")
    if not exe:
        raise ValueError("pdftotext not found (install poppler; Git for Windows ships it in mingw64/bin)")
    raw = subprocess.run([exe, "-layout", str(pdf), "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace")
    pages = raw.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    out.write_text("".join(f"[[page {i}]]\n{t}\n" for i, t in enumerate(pages, 1)), encoding="utf-8")
    return len(pages)


def sources_report(domain, extract=False, record_hashes=False):
    folder, _ = load_course(domain)
    catalog = load_catalog(folder)
    if not catalog:
        print(f"No sources/catalog.json for {domain}.")
        return []
    base = folder / "sources" / "files"
    rows, changed = [], False
    for s in catalog["sources"]:
        files = s.get("files", [])
        notes = []
        for f in files:
            p = base / f["path"]
            if not p.exists():
                notes.append(f"MISSING {f['path']}")
                continue
            if record_hashes and not f.get("sha256"):
                f["sha256"], changed = _sha256(p), True
            elif f.get("sha256") and _sha256(p) != f["sha256"]:
                notes.append(f"HASH MISMATCH {f['path']}")
            if f.get("text"):
                t = base / f["text"]
                if not t.exists():
                    if f.get("text_method") == "ocr":
                        notes.append(f"no OCR text {f['text']} (build with tools/scan/)")
                    elif extract and p.suffix.lower() == ".pdf":
                        n = extract_text(p, t)
                        notes.append(f"extracted {n} pages -> {f['text']}")
                        if n and not t.read_text(encoding="utf-8").replace("[[page", "").strip():
                            notes.append("no text layer (scan?) - see tools/scan/README.md")
                    else:
                        notes.append(f"no text file {f['text']}")
        state = "not acquired" if not files else ("ok" if not any(n.startswith(("MISSING", "HASH", "no text", "no OCR")) for n in notes) else "check")
        rows.append((s["id"], s["role"], state, notes))
        print(f"  {s['id']:28} {s['role']:16} {state}")
        for n in notes:
            print(f"      {n}")
    if changed:
        (folder / "sources" / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("  recorded sha256 for new files in catalog.json")
    claims = load_claims(folder)
    for lid, data in claims.items():
        counts = {}
        for c in data["claims"]:
            counts[c["status"]] = counts.get(c["status"], 0) + 1
        print(f"  claims {lid}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return rows


# ---------------------------------------------------------------- reports
def concept_rows(domain, course, events):
    rows = []
    for c in course["concepts"]:
        hist = concept_history(events, domain, c["id"])
        target = concept_target(course, c["id"])
        level, reasons, lapsed = proficiency(hist, target)
        rows.append({"id": c["id"], "level": level, "reasons": reasons, "lapsed": lapsed, "target": target,
                     "applied_at": applied_depth(hist) if target else None, "scaffolding": scaffolding(hist),
                     "due": next_due(hist), "counts": evidence_counts(hist), "n": len(hist)})
    return rows


VSTATE = {"none": lambda v: "not gate-validated", "approved": lambda v: f"validated {v.get('outcome')}",
          "stale": lambda v: "approval STALE (changed since validation)",
          "in_progress": lambda v: f"validation in progress, round {v.get('rounds')} {v.get('last_outcome')}",
          "failed": lambda v: f"validation {v.get('outcome')} (stopped)"}


def status(domain):
    folder, course = load_course(domain)
    questions = load_banks(folder, course)
    events = load_attempts()
    print(f"\n{course['title']} - {course['goal']}\n")
    print("Curriculum status (content review state, NOT learner mastery):")
    for m in course["modules"]:
        print(f"  {m['id']}: {m['title']} [{m['status']}]")
        for lid in m["lesson_ids"]:
            lesson = next(l for l in course["lessons"] if l["id"] == lid)
            n = sum(q["lesson_id"] == lid for q in questions.values())
            v = quality.approval_state(folder, course, lid)
            vtext = VSTATE[v["state"]](v)
            depth = quality.lesson_target(course, lesson)
            print(f"    {lesson_label(course, lid)}: {lesson['title']} [{lesson['status']}{', ' + depth if depth else ''}; {vtext}]"
                  + (f"; {n} bank items" if n else ""))
            for sid, fs in quality.load_figure_sets(folder).items():
                if fs["lesson"] == lid:
                    fv = quality.approval_state(folder, course, sid)
                    print(f"      {sid}: {len(fs.get('figures', []))} interactive figure(s) [{VSTATE[fv['state']](fv)}]")
    pos = load_positions().get(domain)
    if pos:
        print(f"\nResume point (state/position.json): {lesson_label(course, pos['lesson_id'])}"
              + (f", section \"{pos['section']}\"" if pos.get("section") else "") + (f"; next: {pos['next']}" if pos.get("next") else ""))
    print("\nLearner evidence by concept (derived only from learner-confirmed attempts):")
    print(f"  {'concept':24} {'target':6} {'level':12} {'~JS':4} {'applied@':8} {'scaffold':8} "
          f"{'U':7} {'M':7} {'I':7} {'T':7} review")
    today = date.today()
    for r in concept_rows(domain, course, events):
        cells = [("-" if sum(r["counts"][k]) == 0 else "{}/{}/{}".format(*r["counts"][k])) for k in KINDS]
        due = "-" if r["due"] == date.min else ("DUE" if r["due"] <= today else r["due"].isoformat())
        flag = " (lapsed)" if r["lapsed"] else ""
        print(f"  {r['id']:24} {r['target'] or '-':6} {r['level']:12} {UPSTREAM_LEVEL[r['level']]:4} "
              f"{r['applied_at'] or '-':8} {r['scaffolding']:8} " + " ".join(f"{c:7}" for c in cells) + f" {due}{flag}")
    print("  target = required depth (curriculum); level = demonstrated at that depth; applied@ = deepest depth")
    print("  whose 'applied' rule is met; scaffold = current guidance need (last 3 attempts). Independent variables.")
    print("  cells = independent/assisted-or-partial/incorrect for Unit, Mechanism, Integration, Transfer")
    print("  Levels are evidence summaries, not certification. Lesson completion earns no level.\n")


LEARNER_LEVELS = {
    "unseen": "Level 0 – New",
    "attempted": "Level 1 – Recognise the parts and terms",
    "recognition": "Level 1 – Recognise the parts and terms",
    "developing": "Level 2 – Explain and predict with some help",
    "applied": "Level 3 – Explain and apply independently",
    "retained": "Level 4 – Still solid a week or more later",
}
PROGRESS_TARGET = ("applied", "retained")   # learner-facing Level 3 or better
TEACH_BACK = "teach-back"


def has_teach_back(history):
    return any(TEACH_BACK in (a.get("demands") or []) and is_independent(a) for a in history)


def progress(domain, lesson=None, today=None):
    """Learner-facing view: plain level names only; no scores, hint counts or tallies."""
    _, course = load_course(domain)
    events = load_attempts()
    today = today or date.today()
    rows = {r["id"]: r for r in concept_rows(domain, course, events)}
    titles = {c["id"]: c.get("title") or c["id"] for c in course["concepts"]}
    lessons = course["lessons"]
    if lesson:
        if lesson not in {l["id"] for l in lessons}:
            raise ValueError(f"Unknown lesson {lesson}")
        lessons = [l for l in lessons if l["id"] == lesson]
    groups, seen = [], set()
    for l in lessons:
        ids = [c for c in l["concept_ids"] if c in rows and c not in seen]
        seen.update(ids)
        if ids:
            groups.append((l["title"], ids))
    if not lesson:
        rest = [c for c in rows if not any(c in l["concept_ids"] for l in lessons)]
        if rest:
            groups.append(("Other topics", rest))
    print(f"\nYour progress - {course['title']}\n")
    reached = total = 0
    for heading, ids in groups:
        print(heading)
        for cid in ids:
            r = rows[cid]
            total += 1
            reached += r["level"] in PROGRESS_TARGET
            flags = []
            if r["n"] and r["due"] <= today:
                flags.append("review due")
            if r["lapsed"]:
                flags.append("revisit")
            tb = "yes" if has_teach_back(concept_history(events, domain, cid)) else "not yet"
            print(f"  {titles[cid]}")
            print(f"    {LEARNER_LEVELS[r['level']]}" + (f" ({', '.join(flags)})" if flags else ""))
            print(f"    explained to someone else: {tb}")
        print()
    print(f"Target: Level 3 on every topic. You have reached it on {reached} of {total} topics.\n")


def next_steps(domain):
    folder, course = load_course(domain)
    events = load_attempts()
    rows = {r["id"]: r for r in concept_rows(domain, course, events)}
    today = date.today()
    lapsed = [c for c, r in rows.items() if r["lapsed"]]
    due = [c for c, r in rows.items() if r["n"] and r["due"] <= today and c not in lapsed]
    if lapsed:
        print("1. Revisit lapsed concepts (re-teach the missing link, then a NEW variant): " + ", ".join(lapsed))
    if due:
        print(("2. " if lapsed else "1. ") + "Spaced review due (use a new surface form): " + ", ".join(due))
    for lesson in course["lessons"]:
        below = [c for c in lesson["concept_ids"] if LEVELS.index(rows[c]["level"]) < LEVELS.index("applied")]
        if not below:
            continue
        if lesson["status"] not in READY:
            print(f"Next: {lesson_label(course, lesson['id'])}, {lesson['title']}, is '{lesson['status']}': run /plan then /audit before teaching.")
        else:
            unseen = [c for c in below if rows[c]["level"] == "unseen"]
            how = "start with a short diagnostic" if unseen else "skip re-diagnosis; work from recorded evidence"
            print(f"{lesson_label(course, lesson['id'])}, {lesson['title']}: concepts below 'applied': {', '.join(below)}; {how}.")
            weak_pre = [p for p in lesson.get("prerequisite_lesson_ids", [])
                        if any(LEVELS.index(rows[c]["level"]) < LEVELS.index("developing")
                               for c in next(l for l in course["lessons"] if l["id"] == p)["concept_ids"])]
            if weak_pre:
                print(f"  Note: prerequisite lesson(s) {', '.join(lesson_label(course, p) for p in weak_pre)} have concepts below 'developing'.")
        return
    print("All lessons' concepts reach 'applied'. Plan the next slice with /plan.")


def show_questions(domain, lesson=None, due_only=False):
    folder, course = load_course(domain)
    questions = load_banks(folder, course)
    events = load_attempts()
    if lesson and lesson not in {l["id"] for l in course["lessons"]}:
        raise ValueError(f"Unknown lesson {lesson}")
    today = date.today()
    if due_only:
        rows = [r for r in concept_rows(domain, course, events) if r["n"] and r["due"] <= today]
        print("Due concepts: " + (", ".join(r["id"] for r in rows) or "none"))
    for q in questions.values():
        if lesson and q["lesson_id"] != lesson:
            continue
        due_date = next_due(attempt_history(events, domain, q["id"]))
        if due_only and due_date > today:
            continue
        marker = "unseen" if due_date == date.min else f"due {due_date.isoformat()}"
        print(f"\n{q['id']} [{q['type']}, {q['lesson_id']}; {marker}]\n{q['prompt']}")
    print("\nScoring keys intentionally omitted. Tutor should give these one at a time.\n")


# ---------------------------------------------------------------- recording
def objective_refs(course, lesson_id, objective_ids):
    lesson = next((l for l in course["lessons"] if l["id"] == lesson_id), None)
    objs = {o["id"]: o for l in course["lessons"] for o in l.get("objectives", [])}
    out = []
    for oid in objective_ids:
        if oid not in objs:
            raise ValueError(f"Unknown objective {oid}")
        o = objs[oid]
        out.append({"id": oid, "version": o.get("version", 1), "depth": o.get("depth"),
                    "hash": quality.objective_hash(o)})
    return out, (quality.lesson_target(course, lesson) if lesson else course.get("target_depth"))


def record(domain, qid=None, score=None, hints=0, confidence=None, note="", *, mode="assess",
           response="", misconceptions=(), asked="", qtype=None, concepts=None, lesson=None,
           criteria="", depth=None, demands=None, objectives=None, now=None):
    folder, course = load_course(domain)
    questions = load_banks(folder, course)
    if score not in (0, 1, 2) or hints < 0:
        raise ValueError("score must be 0, 1 or 2; hints must be >= 0")
    if confidence is not None and not 1 <= confidence <= 5:
        raise ValueError("confidence must be 1-5 (omit it if the learner did not give one)")
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    if qid:
        if qid not in questions:
            raise ValueError(f"Question {qid!r} does not exist in {domain}")
        q = questions[qid]
        lesson_id, qtype, concept_ids, source = q["lesson_id"], q["type"], q["concept_ids"], "bank"
        version, item_depth, item_demands = q.get("version"), q.get("depth"), q.get("demands", [])
        obj_ids = q.get("objective_ids", [])
    else:
        concept_set = {c["id"] for c in course["concepts"]}
        if qtype not in KINDS or not concepts or not asked:
            raise ValueError("ad-hoc record needs --type, --concepts and --asked (the question actually asked)")
        if set(concepts) - concept_set:
            raise ValueError(f"Unknown concepts: {sorted(set(concepts) - concept_set)}")
        if lesson and lesson not in {l['id'] for l in course["lessons"]}:
            raise ValueError(f"Unknown lesson {lesson}")
        lesson_id, concept_ids, source = lesson, list(concepts), "adhoc"
        version, item_depth, item_demands, obj_ids = None, depth, list(demands or []), list(objectives or [])
        if item_depth is not None:
            ceiling = quality.item_max_depth([d for d in item_demands if d != TEACH_BACK], quality.load_profiles())
            if not [d for d in item_demands if d != TEACH_BACK] or quality.depth_index(item_depth) > quality.depth_index(ceiling):
                raise ValueError(f"ad-hoc --depth {item_depth} needs --demands that support it (deepest given: {ceiling})")
    refs, target = objective_refs(course, lesson_id, obj_ids)
    entry = {
        "schema": 3,
        "date": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
        "domain": domain, "lesson_id": lesson_id, "question_id": qid, "question_version": version,
        "source": source, "question_type": qtype, "concept_ids": concept_ids,
        "item_depth": item_depth, "demands": item_demands, "objective_refs": refs, "target_depth": target,
        "mode": mode, "score": score, "hints": hints, "confidence": confidence,
        "asked": asked, "criteria": criteria, "response": response,
        "misconceptions": list(misconceptions), "note": note or "", "learner_confirmed": True,
    }
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as out:
        out.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def feedback_path():
    return LOG.parent / "feedback.jsonl"


def feedback(domain, text, concepts=None, lesson=None, now=None):
    """Learner-reported confusion, in the learner's words (not evidence of mastery; an input to `insights`)."""
    folder, course = load_course(domain)
    if not text:
        raise ValueError("feedback needs --text")
    concept_set = {c["id"] for c in course["concepts"]}
    if concepts and set(concepts) - concept_set:
        raise ValueError(f"Unknown concepts: {sorted(set(concepts) - concept_set)}")
    entry = {"date": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds"), "domain": domain,
             "lesson_id": lesson, "concept_ids": list(concepts or []), "text": text, "learner_reported": True}
    target = feedback_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as out:
        out.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def load_feedback(domain):
    path = feedback_path()
    if not path.exists():
        return []
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    return [r for r in rows if r.get("domain") == domain]


def show_insights(domain):
    folder, course = load_course(domain)
    questions = load_banks(folder, course)
    events = [a for a in load_attempts() if a.get("domain") == domain]
    rows = quality.insights(events, load_feedback(domain), course, questions, is_independent, mode_of)
    if not rows:
        print("No patterns yet (repeated misconceptions, hint dependence, transfer gaps, review lapses, "
              "prerequisite gaps, flawed-item signals, learner-reported confusion).")
        return rows
    print("Learner-evidence patterns (signals for an improvement proposal, NOT proof the material is defective):")
    for kind, summary, evidence in rows:
        print(f"- [{kind}] {summary}")
        for e in evidence[:6]:
            print(f"    evidence: {e}")
    print("\nPossible causes to weigh: missing prerequisite, inadequate explanation, misconception, cognitive load, "
          "insufficient practice, poorly constructed item. Write a proposal with templates/improvement-proposal.md; "
          "substantial revisions go through the validation gates before replacing approved material.")
    return rows


# ---------------------------------------------------------------- learner data on disk (not in git)
# state/ and notes/ hold the learner's own record and are git-ignored, so a fresh clone has none. The learner-facing
# commands create what they need on first use; templates/ holds the starting files.
TEMPLATES = ROOT / "templates"
STARTING_FILES = (("learner.md", "learner.md"), ("journal/README.md", "journal-README.md"))


def state_dir():
    return LOG.parent


def notes_dir():
    return state_dir().parent / "notes"


def ensure_state():
    """Create the learner folders and starting files that are missing; never change a file that exists."""
    created = []
    for folder in (state_dir(), state_dir() / "journal", notes_dir()):
        if not folder.exists():
            folder.mkdir(parents=True)
            created.append(folder)
    files = [(LOG, ""), (position_path(), "{}\n")]
    files += [(state_dir() / rel, TEMPLATES / src) for rel, src in STARTING_FILES]
    files.append((notes_dir() / "README.md", TEMPLATES / "notes-README.md"))
    for target, start in files:
        if target.exists():
            continue
        target.write_bytes(start.read_bytes() if isinstance(start, Path) else start.encode("utf-8"))
        created.append(target)
    return created


def log_length(path):
    """Number of entries in an attempts log (0 if it is missing)."""
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def backup_config_path():
    return state_dir() / "backup.json"


def backup_dest():
    p = backup_config_path()
    if not p.exists():
        return None
    dest = json.loads(p.read_text(encoding="utf-8")).get("dest")
    return Path(dest) if dest else None


def backup(dest=None, force=False, out=print):
    """Copy state/ and notes/ into <dest>/state and <dest>/notes. Never deletes anything at the destination.

    The destination is saved in state/backup.json (untracked); passing dest saves it there. Returns the list of
    files copied, or None when nothing was done. Refuses, unless forced, when the local attempts log is empty or
    shorter than the destination's, so a wiped folder cannot overwrite a good backup.
    """
    if dest:
        state_dir().mkdir(parents=True, exist_ok=True)
        backup_config_path().write_text(json.dumps({"dest": str(dest)}, indent=2) + "\n", encoding="utf-8")
    dest = backup_dest()
    if dest is None:
        out("No backup destination set; run `study.py backup --dest DIR` once to set it (saved in state/backup.json).")
        return None
    local, remote = log_length(LOG), log_length(dest / "state" / LOG.name)
    if not force and (local == 0 or local < remote):
        raise ValueError(f"backup refused: the local attempts log has {local} entries and the backup at {dest} has "
                         f"{remote}; an empty or shorter log may mean the local folder was wiped. Check, then rerun "
                         "with --force to copy anyway (nothing at the destination is ever deleted).")
    copied = []
    for source in (state_dir(), notes_dir()):
        if not source.exists():
            continue
        for f in sorted(p for p in source.rglob("*") if p.is_file()):
            target = dest / source.name / f.relative_to(source)
            data = f.read_bytes()
            if target.is_file() and target.read_bytes() == data:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            copied.append(target)
    out(f"Backed up to {dest}: {len(copied)} file(s) copied" + (":" if copied else ", all already up to date."))
    for t in copied:
        out(f"  {t.relative_to(dest).as_posix()}")
    return copied


# ---------------------------------------------------------------- learner position (resume point for any tutor)
def position_path():
    return LOG.parent / "position.json"


def load_positions():
    p = position_path()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def validate_position(domain, course, folder):
    pos = load_positions().get(domain)
    if not pos:
        return []
    lessons = {l["id"]: l for l in course["lessons"]}
    if pos.get("lesson_id") not in lessons:
        return [f"state/position.json: unknown lesson {pos.get('lesson_id')!r} for {domain}"]
    heads = quality.headings((folder / lessons[pos["lesson_id"]]["lesson_file"]).read_text(encoding="utf-8"))
    sec = pos.get("section")
    if sec and not any(h == quality.norm_heading(sec) or h.startswith(quality.norm_heading(sec)) for h in heads):
        return [f"state/position.json: section {sec!r} not found in {pos['lesson_id']}"]
    return []


def set_position(domain, lesson, section="", next_step="", note="", now=None):
    """Record where the learner is, so any tutor (any session, any model) can resume. Not evidence."""
    folder, course = load_course(domain)
    lessons = {l["id"]: l for l in course["lessons"]}
    if lesson not in lessons:
        raise ValueError(f"Unknown lesson {lesson}")
    if section:
        heads = quality.headings((folder / lessons[lesson]["lesson_file"]).read_text(encoding="utf-8"))
        if not any(h == quality.norm_heading(section) or h.startswith(quality.norm_heading(section)) for h in heads):
            raise ValueError(f"Section {section!r} is not a heading in {lessons[lesson]['lesson_file']}")
    allpos = load_positions()
    allpos[domain] = {"lesson_id": lesson, "section": section, "next": next_step, "note": note,
                      "updated": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")}
    position_path().parent.mkdir(parents=True, exist_ok=True)
    position_path().write_text(json.dumps(allpos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return allpos[domain]


def show_position(domain):
    pos = load_positions().get(domain)
    if not pos:
        print(f"No saved position for {domain}. Use `study.py next` to choose where to start.")
        return None
    print(f"Resume {domain}: {lesson_label(load_course(domain)[1], pos['lesson_id'])}" + (f", section \"{pos['section']}\"" if pos.get("section") else "")
          + f" (saved {pos['updated'][:16].replace('T', ' ')})")
    if pos.get("next"):
        print(f"  next: {pos['next']}")
    if pos.get("note"):
        print(f"  note: {pos['note']}")
    return pos


# ---------------------------------------------------------------- spine and crosswalk
def show_spine(domain, check=False, update=False):
    folder, course = load_course(domain)
    spines = quality.load_spines(folder, course)
    if not spines:
        print(f"{domain} has no curriculum spine.")
        return
    refs = {}
    for row in course["modules"] + course["lessons"]:
        for r in row.get("spine_refs", []):
            refs.setdefault(r, []).append(row["id"])
    for sid, s in spines.items():
        print(f"{s['title']} ({sid}, {s['kind']}; retrieved {s.get('retrieved', '?')})")
        for u in sorted(s["units"], key=lambda u: u["seq"]):
            ref = f"{sid}/{u['id']}"
            where = ", ".join(refs.get(ref, [])) or "-"
            print(f"  {u['seq']:>2} {u['id']:8} {u['title'][:38]:38} {u.get('disposition', 'mapped'):11} -> {where}")
        for d in s.get("deviations", []):
            print(f"  deviation {d['id']} [{d['type']}] {', '.join(d.get('spine_units', []))} -> "
                  f"{', '.join(d.get('internal', []))}: {d['rationale'][:110]}")
    if check:
        import urllib.request

        def fetch(url):
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (curriculum-spine-check)"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", "replace")
        print("\nFingerprint check (headings-v1):")
        for ref, state in quality.spine_check(folder, course, fetch, update, date.today().isoformat()):
            print(f"  {ref:28} {state}")


def crosswalk(domain, as_json=False):
    folder, course = load_course(domain)
    questions = load_banks(folder, course)
    events = [a for a in load_attempts() if a.get("domain") == domain]
    lessons = {l["id"]: l for l in course["lessons"]}
    spines = quality.load_spines(folder, course)
    units = {f"{sid}/{u['id']}": u for sid, s in spines.items() for u in s["units"]}
    concepts = {c["id"]: c for c in course["concepts"]}
    out = []
    for m in course["modules"]:
        mrow = {"module": m["id"], "title": m["title"], "spine": m.get("spine_refs", []),
                "supplemental": bool(m.get("supplemental")), "lessons": []}
        for lid in m["lesson_ids"]:
            l = lessons[lid]
            target = quality.lesson_target(course, l)
            lrow = {"lesson": lid, "status": l["status"], "target_depth": target, "spine": l.get("spine_refs", []),
                    "validation": quality.approval_state(folder, course, lid)["state"], "objectives": []}
            for o in l.get("objectives", []):
                items = [q for q in questions.values() if o["id"] in q.get("objective_ids", [])]
                item_ids = {q["id"] for q in items}
                ev = [a for a in events if any(r.get("id") == o["id"] for r in a.get("objective_refs", []))
                      or (a.get("question_id") in item_ids and not a.get("objective_refs"))]
                deep = [a for a in ev if is_independent(a) and depth_ok(a, o.get("depth"))]
                lrow["objectives"].append({
                    "id": o["id"], "version": o.get("version"), "depth": o.get("depth"), "role": o.get("role", "core"),
                    "competency": o["text"], "requires": o.get("requires", []),
                    "concept_prereqs": sorted({p for c in o["concept_ids"] for p in concepts[c].get("prerequisites", [])}),
                    "taught_in": o.get("taught_in", []), "references": o.get("references", []),
                    "items": [f"{q['id']}:{q['type']}:{q.get('depth', '?')}" for q in items],
                    "advancement": o.get("advancement") or (
                        f"profile {o['depth']} applied rule: {quality.applied_rule(o['depth'])}" if o.get("depth")
                        else "lesson criteria"),
                    "evidence": {"attempts": len(ev), "independent_at_depth": len(deep)}})
            mrow["lessons"].append(lrow)
        out.append(mrow)
    if as_json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return out
    for mrow in out:
        src = ", ".join(f"{r} '{units[r]['title']}'" for r in mrow["spine"] if r in units) or \
            ("supplemental" if mrow["supplemental"] else "-")
        print(f"{mrow['module']} {mrow['title']}  <=  {src}")
        for lrow in mrow["lessons"]:
            print(f"  {lrow['lesson']} [{lrow['status']}, {lrow['target_depth']}, validation {lrow['validation']}]"
                  + (f" spine {', '.join(lrow['spine'])}" if lrow["spine"] else ""))
            for o in lrow["objectives"]:
                print(f"    {o['id']} v{o['version']} {o['depth']} {o['role']}: {o['competency'][:70]}")
                print(f"      taught_in: {'; '.join(o['taught_in']) or 'MISSING'} | items: {', '.join(o['items']) or 'NONE'}"
                      f" | refs: {len(o['references'])} | evidence: {o['evidence']['attempts']} attempts, "
                      f"{o['evidence']['independent_at_depth']} independent at {o['depth']}")
    return out


# ---------------------------------------------------------------- validation loop
def artifact_files(folder, course, aid):
    if aid == quality.GLOSSARY_ID:
        return [quality.glossary_path(folder)]
    sets = quality.load_figure_sets(folder)
    if aid in sets:
        return [folder / f for f in sets[aid]["files"]] + [folder / "visuals" / "figures.json"]
    l = next(x for x in course["lessons"] if x["id"] == aid)
    return [folder / l["lesson_file"]] + ([folder / l["assessment_file"]] if l.get("assessment_file") else [])


def changed_lines(paths, since="HEAD"):
    """Lines added or changed in `paths` relative to a git revision (working tree included)."""
    import subprocess
    out = []
    for p in paths:
        d, name = str(p.resolve().parent), p.name
        tracked = subprocess.run(["git", "-C", d, "cat-file", "-e", f"{since}:./{name}"], capture_output=True).returncode == 0
        if not tracked:
            out += [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
            continue
        diff = subprocess.run(["git", "-C", d, "diff", "--unified=0", "--no-color", since, "--", name],
                              capture_output=True, text=True, encoding="utf-8").stdout
        out += [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++") and l[1:].strip()]
    return out


def revision_check(domain, aid, since="HEAD", quiet=False):
    """Claims-first revisions: changed factual lines must appear in validation/<id>.changes.json, mapped to claims."""
    folder, course = load_course(domain)
    if aid not in quality.artifact_ids(folder, course):
        raise ValueError(f"Unknown lesson or figure set {aid}")
    mpath = folder / "validation" / f"{aid}.changes.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else None
    if aid == quality.GLOSSARY_ID:
        # entry-level: every added, changed or removed entry must be listed in the manifest with a reason
        added, removed, changed = glossary_entry_diff(folder, since)
        keys = [k for k, _, _ in added + changed + removed]
        listed = {c.get("entry") for c in (manifest or {}).get("changes", [])}
        missing = [k for k in keys if k not in listed]
        if not quiet:
            print(f"{aid}: {len(added)} added, {len(changed)} changed, {len(removed)} removed entries since {since}.")
            for k in missing:
                print(f"  NOT IN MANIFEST: entry {k}")
            if keys and not missing:
                print(f"  every changed entry is listed in {mpath.name}.")
        return missing, []
    then_id, pairs = files_then(folder, course, aid, since, claims=False)
    if then_id == aid:
        lines = changed_lines(artifact_files(folder, course, aid), since)
    else:
        lines = [l for p, r in pairs for l in _diff_then(folder, since, r, p, 0)[1]]
    claims = load_claims(folder).get(aid, {}).get("claims", [])
    uncovered, problems = quality.check_change_manifest(lines, manifest, claims)
    if not quiet:
        print(f"{aid}: {len(lines)} changed line(s) since {since}; {sum(quality.is_factual(l) for l in lines)} factual.")
        if not lines:
            print("  nothing changed.")
        for pr in problems:
            print(f"  MANIFEST: {pr}")
        for l in uncovered:
            print(f"  NOT IN MANIFEST: {l.strip()[:140]}")
        if lines and not uncovered and not problems:
            print(f"  every factual change is mapped to a claim or marked framing ({mpath.name}).")
    return uncovered, problems


def run_deterministic(domain, folder=None):
    try:
        validate(domain, folder, quiet=True)
        return True, "PASS"
    except ValueError as exc:
        return False, str(exc)


def _git(folder, *args, text=True):
    import subprocess
    r = subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=text,
                       **({"encoding": "utf-8"} if text else {}))
    if r.returncode != 0:
        raise ValueError(f"git {' '.join(args)}: {(r.stderr or b'').strip() if text else r.stderr.decode(errors='replace').strip()}")
    return r.stdout


def hash_at_revision(domain, folder, aid, rev):
    """Content hash of an artifact as it was at a git revision (the course folder is exported to a temporary copy)."""
    import io
    import tarfile
    import tempfile
    prefix = _git(folder, "rev-parse", "--show-prefix").strip().rstrip("/")
    top = _git(folder, "rev-parse", "--show-toplevel").strip()     # archive narrows to the cwd, so run it from the top
    blob = _git(top, "archive", "--format=tar", f"{rev}:{prefix}" if prefix else rev, text=False)
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(blob)) as tf:
            tf.extractall(tmp, filter="data")
        f2, c2 = load_course(domain, tmp)
        try:
            return quality.artifact_hash(f2, c2, id_at_revision(folder, aid, rev))
        except (StopIteration, KeyError, FileNotFoundError):
            return None


def _is_ancestor(folder, rev, of):
    """True if git revision `rev` is `of` or one of its ancestors."""
    import subprocess
    r = subprocess.run(["git", "-C", str(folder), "merge-base", "--is-ancestor", rev, of], capture_output=True, text=True)
    if r.returncode not in (0, 1):
        raise ValueError(f"git merge-base --is-ancestor {rev} {of}: {r.stderr.strip()}")
    return r.returncode == 0


def id_at_revision(folder, aid, rev):
    """The id an artifact had at a git revision. An artifact whose id changed records it in its validation report:
    "renamed": [{"from": <old id>, "last_rev": <last commit that used the old id>, ...}], oldest first. At last_rev and
    its ancestors the artifact is known by the old id, and so is its approved content there: the hash check and the
    delta diff read it under that id, not under a file name that another artifact may hold at that revision."""
    then = aid
    for r in reversed((quality.load_report(folder, aid) or {}).get("renamed", [])):
        if not _is_ancestor(folder, rev, r["last_rev"]):
            break
        then = r["from"]
    return then


def files_then(folder, course, aid, rev, claims=True):
    """(id at rev, [(current file, its path at rev relative to the course folder, or None if it had none)]) for an
    artifact's files and, with claims, its claims ledger. Without a rename each file pairs with its own path."""
    paths = artifact_files(folder, course, aid) + ([folder / "claims" / f"{aid}.json"] if claims else [])
    now = [p.relative_to(folder).as_posix() for p in paths]
    then = aid if aid == quality.GLOSSARY_ID else id_at_revision(folder, aid, rev)
    if then == aid:
        return aid, list(zip(paths, now))
    show = lambda rel: json.loads(_git(folder, "show", f"{rev}:./{rel}"))
    try:
        if aid in quality.load_figure_sets(folder):
            old = next(s for s in show("visuals/figures.json")["sets"] if s["id"] == then)["files"] + ["visuals/figures.json"]
        else:
            l = next(x for x in show("curriculum.json")["lessons"] if x["id"] == then)
            old = [l["lesson_file"]] + ([l["assessment_file"]] if l.get("assessment_file") else [])
    except StopIteration:
        raise ValueError(f"{aid}: no artifact {then} at {rev}") from None
    old += [f"claims/{then}.json"] if claims else []
    rest = [r for r in old if r not in now]             # a path the artifact had then pairs with itself, the others in order
    return then, [(p, r if r in old else (rest.pop(0) if rest else None)) for p, r in zip(paths, now)]


def _diff_then(folder, rev, then_rel, path, unified=6):
    """(diff text, added or changed lines) of a working-tree file against the file at `then_rel` as it was at `rev`,
    for a file whose name changed since rev. Both sides are compared with LF line ends, as git compares them."""
    import subprocess
    import tempfile
    prefix = _git(folder, "rev-parse", "--show-prefix").strip()
    now_rel = path.relative_to(folder).as_posix()
    new = path.read_text(encoding="utf-8") if path.exists() else ""
    try:
        old = _git(folder, "show", f"{rev}:./{then_rel}") if then_rel else None
    except ValueError:
        old = None
    if old is None:
        return (f"\n--- new file since {rev}: {now_rel}\n" + new if new else ""), [l for l in new.splitlines() if l.strip()]
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in (("a", old), ("b", new)):
            Path(tmp, name).write_text(text, encoding="utf-8", newline="")
        r = subprocess.run(["git", "diff", "--no-index", "--no-color", f"--unified={unified}", "a", "b"], cwd=tmp,
                           capture_output=True, text=True, encoding="utf-8")
    if r.returncode not in (0, 1):
        raise ValueError(f"git diff --no-index: {r.stderr.strip()}")
    body = r.stdout[r.stdout.find("\n@@") + 1:] if "\n@@" in r.stdout else ""
    if not body:
        return "", []
    head = f"diff --git a/{prefix}{then_rel} b/{prefix}{now_rel}\n--- a/{prefix}{then_rel} (at {rev})\n+++ b/{prefix}{now_rel}\n"
    plus = [l[1:] for l in body.splitlines() if l.startswith("+") and l[1:].strip()]
    return head + body, plus


def glossary_entry_diff(folder, rev):
    """Entry-level comparison of the glossary with its version at `rev`: (added, removed, changed) as lists of
    (key, old entry, new entry). Layout changes in the JSON file do not count."""
    try:
        old = json.loads(_git(folder, "show", f"{rev}:./glossary.json"))
    except ValueError:
        old = {"entries": []}
    new = quality.load_glossary(folder) or {"entries": []}
    o = {e["key"]: e for e in old["entries"]}
    n = {e["key"]: e for e in new["entries"]}
    added = [(k, None, n[k]) for k in n if k not in o]
    removed = [(k, o[k], None) for k in o if k not in n]
    changed = [(k, o[k], n[k]) for k in n if k in o and o[k] != n[k]]
    return added, removed, changed


def _diff_since(folder, course, aid, rev):
    """(diff text, changed line count, total lines, claims new or changed since rev) for an artifact and its ledger.
    The glossary is compared entry by entry (count = entries added, removed or changed)."""
    if aid == quality.GLOSSARY_ID:
        added, removed, changed = glossary_entry_diff(folder, rev)
        parts = []
        for label, rows in (("added", added), ("changed", changed), ("removed", removed)):
            for k, before, after in rows:
                parts.append(f"### {k} ({label})")
                if before is not None and after is not None:      # changed: only the fields that differ
                    for f in sorted(set(before) | set(after)):
                        if before.get(f) != after.get(f):
                            parts.append(f"- {f}: " + json.dumps(before.get(f), ensure_ascii=False))
                            parts.append(f"+ {f}: " + json.dumps(after.get(f), ensure_ascii=False))
                elif before is not None:
                    parts.append("- removed: " + json.dumps(before, ensure_ascii=False))
                else:
                    parts.append("+ added: " + json.dumps(after, ensure_ascii=False))
        total = len((quality.load_glossary(folder) or {"entries": []})["entries"])
        return "\n".join(parts), len(added) + len(removed) + len(changed), total, []
    then, pairs = files_then(folder, course, aid, rev)
    if then != aid:                    # renamed since rev: compare each file with its own content under the old id
        pairs = [(p, r) for p, r in pairs if p.exists()]
        diff = "\n".join(d for d in (_diff_then(folder, rev, r, p)[0] for p, r in pairs) if d)
        changed = sum(len(_diff_then(folder, rev, r, p, 0)[1]) for p, r in pairs)
        total = sum(len(p.read_text(encoding="utf-8").splitlines()) for p, _ in pairs)
        import re
        try:
            old_ledger = _git(folder, "show", f"{rev}:./claims/{then}.json")
        except ValueError:
            old_ledger = '{"claims": []}'
        # Claims carry the artifact's own id (claim ids L04-C02, objective ids), its file names and a figure set's claims
        # its lesson's id: a claim that differs only by those is not listed as changed; one that differs otherwise is.
        own = {then: aid, **{Path(r).name: p.name for p, r in pairs if r and Path(r).name != p.name}}
        sets = quality.load_figure_sets(folder)
        if aid in sets:
            was = next(s for s in json.loads(_git(folder, "show", f"{rev}:./visuals/figures.json"))["sets"] if s["id"] == then)
            own[was["lesson"]] = sets[aid]["lesson"]
        ids = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(map(re.escape, sorted(own, key=len, reverse=True))) + r")(?![0-9])")
        old = {c["id"]: c for c in json.loads(ids.sub(lambda m: own[m[1]], old_ledger))["claims"]}
        now = load_claims(folder).get(aid, {}).get("claims", [])
        return diff, changed, total, [c for c in now if old.get(c["id"]) != c]
    paths = artifact_files(folder, course, aid) + [folder / "claims" / f"{aid}.json"]
    rels = [p.relative_to(folder).as_posix() for p in paths if p.exists()]
    tracked = {r for r in rels if _git(folder, "ls-tree", "--name-only", rev, "--", r).strip()}
    diff = _git(folder, "diff", "--no-color", "--unified=6", rev, "--", *sorted(tracked)) if tracked else ""
    for r in sorted(set(rels) - tracked):
        diff += f"\n--- new file since {rev}: {r}\n" + (folder / r).read_text(encoding="utf-8")
    changed = len(changed_lines([folder / r for r in rels], rev))
    total = sum(len((folder / r).read_text(encoding="utf-8").splitlines()) for r in rels)
    old = {}
    if f"claims/{aid}.json" in tracked:
        old = {c["id"]: c for c in json.loads(_git(folder, "show", f"{rev}:./claims/{aid}.json"))["claims"]}
    now = load_claims(folder).get(aid, {}).get("claims", [])
    return diff, changed, total, [c for c in now if old.get(c["id"]) != c]


def delta_base(report):
    """The approved base revision of a running delta cycle (from its first round), else None."""
    cycle = report["cycles"][-1] if report and report.get("cycles") else None
    if cycle and not cycle.get("decision") and cycle["rounds"] and (cycle["rounds"][0].get("scope") or {}).get("kind") == "delta":
        return cycle["rounds"][0]["scope"].get("since") or None
    return None


# How a delta review treats what the last cycle left open, so that a small change is not charged for re-checking old notes
# on material it does not touch. Printed in every first-round delta packet (it used to depend on the orchestrator's brief).
CARRIED_NOTES = ("Leftover findings: a leftover of severity `note` on material the diff does not touch is carried, not "
                 "re-checked: report it again as a `note` finding whose description starts \"Carried, not re-checked "
                 "(former <id>)\" and repeats the old description; do not re-read its evidence, the sources or the pages "
                 "for it. Re-check, against the current files, every leftover of severity minor or higher and every note "
                 "whose material the diff changed. Carry every leftover note this rule covers, whatever its gate, unless "
                 "the brief names another reviewer for this artifact in this round; only then carry just the notes of "
                 "your own focus (technical: Gate A; teaching: Gates B, C and D), so that none is recorded twice. A "
                 "reviewer of another artifact, or of an earlier round, does not count.")


def delta_section(domain, folder, course, aid, rev, round_since=None):
    """Scope a packet to the changes since the approved version at `rev`. Refuses unless the latest decision approved the
    artifact and `rev` holds exactly that approved content. With `round_since` (later rounds of a delta cycle), the
    reviewer gets only the changes since the previous round, plus the previous round's findings to verify."""
    report = quality.load_report(folder, aid)
    approved = quality.last_approved(report)
    if not approved:
        raise ValueError(f"{aid}: no current approval to review against (the latest decision is not an approval); "
                         "run a full review")
    if hash_at_revision(domain, folder, aid, rev) != approved["content_hash"]:
        raise ValueError(f"{aid}: revision {rev} does not hold the approved version (content hash differs); pass the "
                         "commit where the approval was recorded, or run a full review")
    diff, changed, total, touched = _diff_since(folder, course, aid, rev)
    share = changed / total if total else 1
    lines = ["## Scope: DELTA REVIEW (changes since the approved version)",
             f"This artifact was approved on {approved['date'][:10]} ({approved['outcome']}). Git revision {rev} holds exactly "
             "that approved version (checked by content hash). Review only what changed since then."]
    then = id_at_revision(folder, aid, rev)
    if then != aid:
        lines.append(f"At {rev} this artifact was called {then}; its id has changed since (see \"renamed\" in "
                     f"validation/{aid}.json). The diff compares each file with its own approved content under the old "
                     "name, so lines that differ only by that id, and by the other ids renamed with it, show as changed. "
                     "A claim that differs only by the artifact's own id and file names (and a figure set's claim by its lesson's id) is "
                     "not listed under the new or changed claims.")
    if round_since:
        rdiff, rchanged, _, rtouched = _diff_since(folder, course, aid, round_since)
        lines += [f"This is a later round of the delta cycle: the previous round already reviewed the changes from {rev} to "
                  f"{round_since}. Review:",
                  f"1. Every added or changed line since {round_since} (diff below): is it correct, supported and clear, and "
                  "does it fix what it set out to fix?",
                  "2. Every mapping in the author's change manifest; check the cited pages for the claims changed this round.",
                  "3. The surroundings of each change: does it break anything it touches? Read the current files as far as "
                  "that needs.",
                  "4. Every finding of the previous round (listed further down): resolved or still open.",
                  f"Do not re-review the earlier changes; run `git diff {rev}` on the artifact files only if a check needs "
                  "that context."]
    else:
        lines += ["1. Every added or changed line in the diff below: is it correct, supported and clear?",
                  "2. Every mapping in the author's change manifest: do the cited claims support the new wording? Check the "
                  "cited pages for the new or changed claims listed below.",
                  "3. The surroundings of each change: does it break or contradict anything it touches (other code paths, "
                  "layout, the lesson text, bank items, existing claims)? Read the current files as far as that needs.",
                  "4. The leftover findings listed further down, by the rule that follows.",
                  CARRIED_NOTES]
    lines += ["Do not re-derive or re-audit material the changes do not touch: the approval covers it. If you find evidence "
              "that a change has effects beyond what is shown, report it as a finding and say that a full review is needed. "
              "Gate outcomes refer to the changed material. Any focus instructions above apply within this scope. Set "
              f"validator.scope to \"delta\" and validator.since to \"{rev}\".",
              f"Size of change since the approved version: {changed} changed line(s) of {total} in the artifact files "
              f"({share:.0%})."]
    if share > quality.DELTA_SHARE_FOR_FULL:
        lines.append(f"NOTE: more than {quality.DELTA_SHARE_FOR_FULL:.0%} of the artifact changed; the orchestrator should "
                     "consider a full review instead.")
    if round_since:
        lines += ["", f"### Diff since the previous round ({round_since}; {rchanged} changed line(s))",
                  "```diff", rdiff.strip(), "```", "",
                  "### Claims new or changed since the previous round",
                  "```json", json.dumps(rtouched, indent=1, ensure_ascii=False), "```"]
    else:
        lines += ["", f"### Diff since {rev}", "```diff", diff.strip(), "```", "",
                  "### New or changed claims since the approved version",
                  "```json", json.dumps(touched, indent=1, ensure_ascii=False), "```"]
    return "\n".join(lines)


def later_round_section(folder, course, aid):
    """Rounds 2-3 of a full-review cycle: round 1 audited the whole artifact, so the packet adds the diff since the
    previous round (the change manifest's `since`) and asks for the findings and the changes to be checked, not a
    second full audit. Empty for round 1 or when no manifest revision is recorded."""
    report = quality.load_report(folder, aid)
    cycle = report["cycles"][-1] if report and report["cycles"] and not report["cycles"][-1].get("decision") else None
    mpath = folder / "validation" / f"{aid}.changes.json"
    since = json.loads(mpath.read_text(encoding="utf-8")).get("since") if mpath.exists() else None
    if not cycle or not since:
        return ""
    try:
        diff, changed, _, touched = _diff_since(folder, course, aid, since)
    except ValueError:
        return ""
    return "\n".join(["", "", f"## Changes since the previous round ({since}; {changed} changed line(s))",
                      "Round 1 of this cycle reviewed the whole artifact. In this round: (1) verify every previous finding "
                      "against the current files; (2) check every change below, including whether a fix introduced a new "
                      "defect; (3) check the surroundings of each change. Do not re-audit material that is unchanged and was "
                      "not the subject of a finding; if you notice something there anyway, report it.",
                      "```diff", diff.strip(), "```",
                      "Claims new or changed since the previous round:", "```json",
                      json.dumps(touched, indent=1, ensure_ascii=False), "```"])


def packet(domain, lesson_id, folder=None, sources_files=None, focus=None, delta=None):
    text = _packet(domain, lesson_id, folder, sources_files)
    if focus:
        if focus not in quality.FOCUS_TEXT:
            raise ValueError(f"focus must be one of {sorted(quality.FOCUS_TEXT)}")
        text = text.replace("\n\n", f"\n\n## {quality.FOCUS_TEXT[focus]}\nSet validator.focus to \"{focus}\".\n\n", 1)
    folder_, course_ = load_course(domain, folder)
    if delta:
        mpath = folder_ / "validation" / f"{lesson_id}.changes.json"
        since = json.loads(mpath.read_text(encoding="utf-8")).get("since") if mpath.exists() else None
        base = delta_base(quality.load_report(folder_, lesson_id))
        if delta == "auto":
            delta = base or since
            if not delta:
                raise ValueError(f"{lesson_id}: --delta without a revision needs 'since' in {mpath.name}")
        round_since = since if base and since and since != delta else None
        head, rest = text.split("\n## Sources", 1) if "\n## Sources" in text else (text, None)
        section = delta_section(domain, folder_, course_, lesson_id, delta, round_since)
        text = head + "\n" + section + "\n\n## Sources" + rest if rest is not None else text + "\n\n" + section
    else:
        text += later_round_section(folder_, course_, lesson_id)
    mpath = folder_ / "validation" / f"{lesson_id}.changes.json"
    if mpath.exists():
        text += ("\n\n## Author's change manifest for this revision\nEach changed factual line is mapped to claim ids (or marked "
                 "framing). Verify the mapping: do the claims really support the new wording? A wrong mapping is a finding.\n"
                 "```json\n" + mpath.read_text(encoding="utf-8") + "\n```")
    return text


def glossary_section(folder, course, text, rel):
    """Packet section on language: the approved glossary entries the artifact uses (not to be re-verified), wording the
    glossary says to avoid, and the language criteria."""
    lines = ["## Language and terminology",
             "Learner-facing text must use the standard terms the learner needs to read the service manual and talk to "
             "mechanics, and plain words otherwise: no jargon that does not serve the objectives (including teaching-method "
             "jargon), no invented idioms or labels, and no text diagrams (drawn figures only). Report violations under "
             "Gate B; a wrong or non-standard technical term is a Gate A finding."]
    g = quality.load_glossary(folder)
    if g is None:
        return lines + ["No course glossary exists yet.", ""]
    state = quality.approval_state(folder, course, quality.GLOSSARY_ID)["state"]
    used = quality.glossary_terms_in(text, g)
    lines.append(f"Course glossary: {rel('glossary.json')} (validation state: {state}). "
                 + ("Its definitions are approved: do not re-verify them; check only that the artifact uses each term "
                    "consistently with its entry." if state == "approved" else
                    "It is not approved yet, so check any definition the artifact relies on."))
    if used:
        lines.append("Glossary entries this artifact uses:")
        lines += [f"- **{e['term']}**: {e['definition']}" + (f" (also called: {', '.join(e['also_called'])})"
                                                             if e.get("also_called") else "") for e in used]
    hits = quality.glossary_avoid_hits(text, g)
    if hits:
        lines.append("Wording the glossary says to avoid, found in this artifact:")
        lines += [f"- {a!r} {n}x: use {u!r} ({k})" for a, u, k, n in hits]
    return lines + [""]


def glossary_packet(domain, folder=None, sources_files=None):
    """Validator brief for the course glossary: each entry's term must be the standard one, its definition plain and
    correct, its citations must support it, and its avoid list must name real non-standard wording."""
    folder, course = load_course(domain, folder)
    report = quality.load_report(folder, quality.GLOSSARY_ID)
    cycle = report["cycles"][-1] if report and report["cycles"] and not report["cycles"][-1].get("decision") else None
    rnd = len(cycle["rounds"]) + 1 if cycle else 1

    def rel(p):
        path = folder / p
        try:
            return path.relative_to(ROOT).as_posix()
        except ValueError:
            return path.as_posix()
    ok, msg = run_deterministic(domain, folder)
    catalog = load_catalog(folder) or {"sources": []}
    lines = [f"# Validator packet: {domain} {quality.GLOSSARY_ID} (course glossary), round {rnd} of max {quality.MAX_ROUNDS}", "",
             "You are an independent validator with fresh context. The artifact is the course glossary: the vocabulary "
             "every lesson, figure and quiz item will reuse without re-checking. Judge each entry against the sources, not "
             "against the author's intentions. Do not edit any course file. Model agreement is not evidence; cite pages.", "",
             "## Artifact",
             f"- Glossary: {rel('glossary.json')}",
             f"- Content hash: {quality.artifact_hash(folder, course, quality.GLOSSARY_ID)}",
             f"- Deterministic validation: {msg}",
             "- Context: the lessons in courses/" + domain + "/lessons/ show how terms are used; the learner profile is "
             "state/learner.md (a novice helping rebuild a diesel engine, who must be able to read its service manual).", "",
             "## Sources (read sources/README.md first; authority depends on the claim type)"]
    for s in catalog["sources"]:
        files = [(Path(sources_files) / (f.get("text") or f["path"])).as_posix() if sources_files
                 else rel("sources/files/" + (f.get("text") or f["path"])) for f in s.get("files", [])]
        lines.append(f"- {s['id']} ({s['role']}; authority for {', '.join(s.get('authority_for', [])) or '-'}): "
                     + (", ".join(files) or "NOT ACQUIRED"))
    lines += ["", "## Gates and acceptance criteria (as applied to a glossary)",
              "A. Technical accuracy: each term is the standard one used in the sources and in service manuals (not an "
              "invented or regional label presented as standard); each definition is correct and not over-general; each "
              "citation exists at the stated location and supports the entry; 'also_called' names are real synonyms; each "
              "'avoid' item really is non-standard or misleading and its replacement is correct. Entries marked "
              "needs-source must not be presented as verified.",
              "B. Clarity: definitions are plain, short and usable by a novice; no definition relies on a term that is "
              "neither defined in the glossary nor plain English; no jargon beyond the term itself.",
              "C. Fit: the entries cover the terms the lessons define and use; nothing is defined in a way that contradicts "
              "a lesson.",
              "D. Assessment safety: no entry gives away a bank item's answer (definitions are fine; worked reasoning is not).",
              "", "Severity: critical, major (blocks approval), minor, note. Gate outcome: PASS, PASS_WITH_NOTES, FAIL, BLOCKED.",
              "", "## Output: write ONE JSON file in the same schema as lesson validation",
              "(validator, sources_used, gates A-D, outcome, summary, verified_previous, findings[gate, severity, artifact "
              "(use the entry key), description, evidence, correction, status])."]
    lines += previous_findings_section(report, cycle, rnd)
    return "\n".join(lines)


def _packet(domain, lesson_id, folder=None, sources_files=None):
    """The validator's brief: artifact, objectives and depth, prerequisites, sources, gates, output schema.
    Deliberately excludes the generator's own review notes and rationale. `sources_files` points source paths at
    another course's sources/files (used for blind calibration copies)."""
    folder, course = load_course(domain, folder)
    lessons = {l["id"]: l for l in course["lessons"]}
    if lesson_id == quality.GLOSSARY_ID:
        return glossary_packet(domain, folder, sources_files)
    if lesson_id in quality.load_figure_sets(folder):
        return figure_packet(domain, lesson_id, folder, sources_files)
    if lesson_id not in lessons:
        raise ValueError(f"Unknown lesson {lesson_id}")
    l = lessons[lesson_id]
    target = quality.lesson_target(course, l)
    profiles = quality.load_profiles()
    report = quality.load_report(folder, lesson_id)
    cycle = report["cycles"][-1] if report and report["cycles"] and not report["cycles"][-1].get("decision") else None
    rnd = len(cycle["rounds"]) + 1 if cycle else 1

    def rel(p):
        path = folder / p
        try:
            return path.relative_to(ROOT).as_posix()
        except ValueError:
            return path.as_posix()
    ok, msg = run_deterministic(domain, folder)
    entry = {k: v for k, v in l.items() if k not in ("reviews",)}
    prereq = sorted(_lesson_prereq_closure(lessons, lesson_id))
    catalog = load_catalog(folder) or {"sources": []}
    ledger = folder / "claims" / f"{lesson_id}.json"
    lines = [f"# Validator packet: {domain} {lesson_id}, round {rnd} of max {quality.MAX_ROUNDS}", "",
             "You are an independent validator with fresh context. Judge the artifact against the sources and the "
             "acceptance criteria below, not against the author's intentions. Do not edit any course file except the "
             "claims ledger if Gate A asks you to write it. Model agreement is not evidence; cite pages.", "",
             "## Artifact",
             f"- Lesson file: {rel(l['lesson_file'])}",
             f"- Assessment bank: {rel(l['assessment_file']) if l.get('assessment_file') else 'none'}",
             f"- Claims ledger: {rel('claims/' + lesson_id + '.json')}"
             + ("" if ledger.exists() else " (does not exist yet: create it in Gate A)"),
             f"- Content hash: {quality.artifact_hash(folder, course, lesson_id)}",
             f"- Deterministic validation (study.py validate): {msg}", "",
             "Curriculum entry (objectives, depth, coverage):", "```json",
             json.dumps(entry, indent=1, ensure_ascii=False), "```", "",
             f"## Target depth {target}: {profiles['levels'][target]['name']}",
             "Capabilities: " + "; ".join(profiles["levels"][target]["capabilities"]) + ".",
             f"Instruction must provide: {profiles['levels'][target]['instruction']}",
             f"Worked examples must show: {profiles['levels'][target]['worked_examples']}",
             "Item demands vocabulary and the depth each supports: "
             + ", ".join(f"{k}={v}" for k, v in quality.demand_levels(profiles).items()), "",
             "## Prerequisites",
             "- Prerequisite lessons (what the learner has been taught): "
             + (", ".join(f"{p} ({rel(lessons[p]['lesson_file'])})" for p in prereq) or "none"),
             "- Concept prerequisites: " + "; ".join(
                 f"{c['id']} <- {', '.join(c.get('prerequisites', [])) or 'none'}"
                 for c in course["concepts"] if c["id"] in l["concept_ids"]),
             "- Learner scope and profile: state/learner.md", ""]
    lesson_text = (folder / l["lesson_file"]).read_text(encoding="utf-8")
    bank_text = (folder / l["assessment_file"]).read_text(encoding="utf-8") if l.get("assessment_file") else ""
    lines += glossary_section(folder, course, lesson_text + "\n" + bank_text, rel)
    lines += ["## Sources (read sources/README.md first; authority depends on the claim type)",
              f"- Rules: {rel('sources/README.md')}"]
    def src(p):
        return (Path(sources_files) / p).as_posix() if sources_files else rel("sources/files/" + p)
    for s in catalog["sources"]:
        files = [src(f.get("text") or f["path"]) for f in s.get("files", [])]
        lines.append(f"- {s['id']} ({s['role']}; authority for {', '.join(s.get('authority_for', [])) or '-'}): "
                     + (", ".join(files) or "NOT ACQUIRED"))
    lines += ["- Heywood is an OCR'd scan: confirm every number, symbol and formula on the page image "
              "(tools/scan/README.md: ocr_spreads.ps1 -KeepPng -Only <scan>).", "",
              "## Gates and acceptance criteria",
              "A. Technical accuracy: every substantive claim, number, formula and diagram is correct and supported at the "
              "cited location; calculations re-done; simplifications labelled as such and not misleading; general theory "
              "kept apart from engine-specific procedure (which must defer to the manual); no invented specs. Write or "
              "refresh the claims ledger (id, text, where, status, kind, category, objective_ids, citations{source,loc}, note).",
              "B. Instructional quality (novice learner): orientation; every prerequisite either taught earlier or taught here "
              "explicitly; explanations are mechanistic, not glossary-like; diagrams/analogies have stated limits; worked -> "
              "partially guided -> independent sequence present; cognitive load manageable for the stated time.",
              f"C. Depth and objective alignment: objectives genuinely reach {target}; the instruction teaches every ability "
              "the objectives and items require; foundation objectives are prerequisites, not a silent lowering of the target; "
              "depth is not confused with length; item depth/demand labels are honest.",
              "D. Assessment validity: technically correct; unambiguous; rubrics specific and derivable from what was taught; "
              "unit/mechanism/integration/transfer items exercise different operations; items are not worked examples with "
              "new wording; no answer leakage; no item needs concepts never taught; enough evidence for proficiency decisions.", "",
              "Severity: critical (wrong or unsafe teaching), major (material defect: blocks approval), minor, note. "
              "Gate outcome: PASS, PASS_WITH_NOTES, FAIL, BLOCKED (sources unavailable, unresolved conflict, cannot establish "
              "validity). Any open major/critical finding means FAIL. Do not invent defects to look thorough.", "",
              "## Output: write ONE JSON file",
              "```json",
              json.dumps({"validator": {"kind": "llm-fresh-context", "model": "<model id>", "notes": "<scope, limits>"},
                          "sources_used": ["<source id: locations read>"],
                          "gates": {g: "PASS|PASS_WITH_NOTES|FAIL|BLOCKED" for g in quality.GATES},
                          "outcome": "PASS|PASS_WITH_NOTES|FAIL|BLOCKED", "summary": "<2-4 sentences>",
                          "verified_previous": [{"id": "<prior finding id>", "status": "resolved|open|withdrawn",
                                                 "note": "<what you checked>"}],
                          "findings": [{"gate": "A|B|C|D", "severity": "critical|major|minor|note",
                                        "artifact": "<file:line or item id>", "description": "<the problem>",
                                        "evidence": "<source loc, calculation, or a quote under 15 words>",
                                        "correction": "<required or recommended fix>", "status": "open"}]},
                         indent=1), "```"]
    lines += previous_findings_section(report, cycle, rnd)
    return "\n".join(lines)


def previous_findings_section(report, cycle, rnd):
    """Packet tail shared by lesson and figure packets: in a running cycle, the previous round's open findings to verify;
    at the start of a new cycle, what the last cycle left open (to be re-checked and re-reported as new findings)."""
    lines = []
    if not cycle and report and report["cycles"]:
        prev = report["cycles"][-1]
        left = [f for f in prev["rounds"][-1]["findings"] if f["status"] == "open"]
        if left:
            lines += ["", f"## Unresolved at the end of the previous cycle ({prev['decision']['outcome']})",
                      "This is a new cycle, so verified_previous stays empty. Check each item below against the CURRENT "
                      "files; if a defect is still present, report it as a new finding at its honest severity.", ""]
            for f in left:
                lines.append(f"- {f['id']} [{f['gate']}, {f['severity']}] {f['artifact']}: {f['description']}")
    if cycle:
        last = cycle["rounds"][-1]
        lines += ["", f"## Round {rnd}: verify the previous round", "Re-check each finding below against the CURRENT "
                  "files (put each in verified_previous), then look for new defects, including ones the fixes introduced.", ""]
        for f in last["findings"]:
            if f["status"] == "open":
                lines.append(f"- {f['id']} [{f['gate']}, {f['severity']}] {f['artifact']}: {f['description']} "
                             f"(requested: {f['correction']})")
    return lines


def figure_packet(domain, set_id, folder=None, sources_files=None):
    """Validator brief for a lesson's figure set: the figures are judged as teaching material in their lesson."""
    folder, course = load_course(domain, folder)
    fs = quality.load_figure_sets(folder)[set_id]
    lesson = next(l for l in course["lessons"] if l["id"] == fs["lesson"])
    report = quality.load_report(folder, set_id)
    cycle = report["cycles"][-1] if report and report["cycles"] and not report["cycles"][-1].get("decision") else None
    rnd = len(cycle["rounds"]) + 1 if cycle else 1

    def rel(p):
        path = folder / p
        try:
            return path.relative_to(ROOT).as_posix()
        except ValueError:
            return path.as_posix()
    ok, msg = run_deterministic(domain, folder)
    catalog = load_catalog(folder) or {"sources": []}
    lines = [f"# Validator packet: {domain} {set_id} (interactive figures for {lesson['id']}), round {rnd} of max {quality.MAX_ROUNDS}", "",
             "You are an independent validator with fresh context. The artifact is a set of interactive figures that will be shown "
             "inside a lesson page. Judge them as teaching material in that lesson, against the sources, not against the author's "
             "intentions. Do not edit any course file except this set's claims ledger. Model agreement is not evidence.", "",
             "## Artifact",
             *[f"- Figure code: {rel(f)}" for f in fs["files"]],
             f"- Registry entry: {rel('visuals/figures.json')} (set {set_id})",
             f"- Lesson the figures sit in: {rel(lesson['lesson_file'])} (validated separately; read it for context)",
             f"- Assessment bank of that lesson: {rel(lesson['assessment_file'])} (the figures must not give away its answers)",
             f"- Claims ledger: {rel('claims/' + set_id + '.json')}"
             + ("" if (folder / 'claims' / f'{set_id}.json').exists() else " (does not exist yet: create it in Gate A)"),
             f"- Content hash: {quality.artifact_hash(folder, course, set_id)}",
             f"- Deterministic validation: {msg}",
             "- To see the figures rendered, build the lesson page: `python3 tools/build_site.py --domain " + domain
             + f" --lesson {lesson['id']}` (writes site/{domain}/{lesson['id']}.html), or read the code directly.", "",
             "Figures and placement:", "```json", json.dumps(fs, indent=1, ensure_ascii=False), "```", ""]
    fig_text = "\n".join((folder / f).read_text(encoding="utf-8") for f in fs["files"]) + "\n" + json.dumps(fs, ensure_ascii=False)
    lines += glossary_section(folder, course, fig_text, rel)
    lines += ["## Sources (read sources/README.md first; authority depends on the claim type)"]
    for s in catalog["sources"]:
        files = [(Path(sources_files) / (f.get("text") or f["path"])).as_posix() if sources_files
                 else rel("sources/files/" + (f.get("text") or f["path"])) for f in s.get("files", [])]
        lines.append(f"- {s['id']} ({s['role']}; authority for {', '.join(s.get('authority_for', [])) or '-'}): "
                     + (", ".join(files) or "NOT ACQUIRED"))
    lines += ["", "## Gates and acceptance criteria (as applied to figures)",
              "A. Technical accuracy: geometry and kinematics computed correctly (re-derive them from the code); every number, angle, "
              "label, part description and caption true and supported; anything illustrative is labelled as such on the page; "
              "nothing engine-specific is presented as a spec. Write the claims ledger (same schema as lesson ledgers; set "
              "`artifact_id` instead of `lesson_id`).",
              "B. Instructional quality: each figure supports the section it is placed in; labels are clear to a novice; controls are "
              "understandable; motion and colour do not mislead or overload; works on a phone; accessible (keyboard, reduced motion).",
              "C. Alignment: the figures serve the lesson's objectives at its target depth and do not teach anything the lesson "
              "contradicts or withholds on purpose (check the lesson's tutor notes).",
              "D. Assessment safety and practice validity: no figure gives away a bank item's answer or rehearses a bank item so "
              "closely that the item stops being independent evidence; any practice feedback in a figure is correct.", "",
              "Severity: critical, major (blocks approval), minor, note. Gate outcome: PASS, PASS_WITH_NOTES, FAIL, BLOCKED.", "",
              "## Output: write ONE JSON file in the same schema as lesson validation",
              "(validator, sources_used, gates A-D, outcome, summary, verified_previous, findings[gate, severity, artifact, "
              "description, evidence, correction, status])."]
    lines += previous_findings_section(report, cycle, rnd)
    return "\n".join(lines)


def show_validation(domain, lesson_id, add=None, decide=False, stop=False, notes=""):
    folder, course = load_course(domain)
    if lesson_id not in quality.artifact_ids(folder, course):
        raise ValueError(f"Unknown lesson or figure set {lesson_id}")
    if add:
        adds = add if isinstance(add, list) else [add]
        data = quality.merge_outputs([json.loads(Path(a).read_text(encoding="utf-8")) for a in adds])
        r = quality.add_round(folder, course, lesson_id, data, run_deterministic(domain))
        print(f"Recorded round {r['round']} for {lesson_id}: {r['outcome']} "
              f"({sum(f['status'] == 'open' for f in r['findings'])} open findings).")
    if decide:
        d = quality.decide(folder, course, lesson_id, stop=stop, notes=notes)
        print(f"Decision for {lesson_id}: {d['outcome']} at round {d['round']}.")
    report = quality.load_report(folder, lesson_id)
    state = quality.approval_state(folder, course, lesson_id)
    print(f"{lesson_id}: validation state {state['state']}" + (f" ({state.get('outcome')})" if state.get("outcome") else ""))
    if not report:
        return state
    if report.get("trimmed"):
        print(f"  {report['history_note']}")
    for ci, c in enumerate(report["cycles"], 1 + (report.get("trimmed") or {}).get("cycles", 0)):
        for r in c["rounds"]:
            opened = [f for f in r["findings"] if f["status"] == "open"]
            print(f"  cycle {ci} round {r['round']} {r['date'][:10]} {r['outcome']:16} gates "
                  + " ".join(f"{g}:{v}" for g, v in r["gates"].items())
                  + f"  open {len(opened)} / total {len(r['findings'])}  [{r['validator'].get('model', '?')}]")
        if c.get("decision"):
            print(f"  cycle {ci} decision: {c['decision']['outcome']} ({c['decision']['date'][:10]})"
                  + (f" open: {', '.join(c['decision']['open_findings'])}" if c["decision"]["open_findings"] else ""))
    last = report["cycles"][-1]["rounds"][-1]
    for f in last["findings"]:
        if f["status"] == "open":
            print(f"    OPEN {f['id']} [{f['gate']} {f['severity']}] {f['artifact']}: {f['description'][:140]}")
    return state


def calibrate(domain, results=None):
    """Deterministic layer always; LLM layer when a results file is given. Returns (deterministic_ok, llm_score)."""
    folder, _ = load_course(domain)
    cal = folder / "calibration"
    expected = json.loads((cal / "expected.json").read_text(encoding="utf-8"))
    print("Deterministic layer (study.py validate on each fixture):")
    det_ok = True
    for fx in expected["fixtures"]:
        try:
            warns = validate(fx["id"], cal / fx["path"], quiet=True)
            ok, msg = True, "PASS"
        except ValueError as exc:
            ok, msg, warns = False, str(exc), []
        leaks = [w for w in warns if "leakage" in w]
        det = [d for d in fx.get("defects", []) if d["layer"] == "deterministic"]
        if det:
            hit = (not ok) and any(k.lower() in msg.lower() for d in det for k in d["match_any"])
            print(f"  {fx['id']:30} {'caught' if hit else 'MISSED'}: {msg[:110]}")
            det_ok &= hit
        else:
            print(f"  {fx['id']:30} " + ("passes (seeded defect, if any, is for the LLM layer)" if ok else "FAILS: " + msg[:90])
                  + (f"; heuristic: {len(leaks)} possible-leakage warning(s)" if leaks else ""))
            det_ok &= ok
    score = None
    if results:
        data = json.loads(Path(results).read_text(encoding="utf-8"))
        score = quality.score_calibration(expected, data)
        run = data.get("run", {})
        print(f"\nLLM validator layer ({run.get('model', '?')}, {run.get('date', '?')}):")
        for fid, what, detail in score["rows"]:
            print(f"  {fid:30} {what}" + (f"  {detail}" if detail else ""))
        print(f"  detected {score['detected']}/{score['total']} seeded LLM-layer defects; "
              f"{score['false_positives']} false positive(s) on controls")
    return det_ok, score


# Commands that read or write the learner's record; they create state/ and notes/ when missing.
LEARNER_ACTIONS = {"status", "next", "progress", "questions", "due", "record", "feedback", "position", "insights"}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["validate", "status", "next", "questions", "due", "record", "sources",
                                           "spine", "crosswalk", "packet", "validation", "calibrate", "insights",
                                           "feedback", "position", "changes", "progress", "backup"])
    parser.add_argument("--extract", action="store_true", help="sources: build missing text files with pdftotext")
    parser.add_argument("--record-hashes", action="store_true", help="sources: store sha256 of present files in the catalog")
    parser.add_argument("--domain")
    parser.add_argument("--lesson")
    parser.add_argument("--question", help="bank question id; omit for an ad-hoc (diagnostic/Socratic) item")
    parser.add_argument("--score", type=int, help="0 incorrect, 1 partial, 2 correct (all essential causal steps)")
    parser.add_argument("--hints", type=int, default=0, help="number of hints/scaffolds given before the answer")
    parser.add_argument("--confidence", type=int, help="learner-stated 1-5; omit if not given")
    parser.add_argument("--mode", default="assess", choices=MODES)
    parser.add_argument("--response", default="", help="learner's answer, verbatim or close paraphrase")
    parser.add_argument("--misconception", action="append", default=[], help="observed misconception (repeatable)")
    parser.add_argument("--asked", default="", help="exact wording asked, if it differs from the bank / for ad-hoc")
    parser.add_argument("--type", dest="qtype", choices=KINDS, help="ad-hoc item class")
    parser.add_argument("--concepts", help="ad-hoc item concept ids, comma-separated")
    parser.add_argument("--criteria", default="", help="ad-hoc: the answer criteria used to score")
    parser.add_argument("--depth", choices=quality.DEPTHS, help="ad-hoc: depth the item demands (needs --demands)")
    parser.add_argument("--demands", help="ad-hoc: cognitive operations, comma-separated (depth-profiles.json; \"teach-back\" also accepted)")
    parser.add_argument("--objectives", help="ad-hoc: objective ids the item evidences, comma-separated")
    parser.add_argument("--note", default="")
    parser.add_argument("--text", default="", help="feedback: the learner's own description of the confusion")
    parser.add_argument("--confirmed", action="store_true", help="required: the learner actually gave this answer in the session (record without asking them to agree to a score)")
    parser.add_argument("--check", action="store_true", help="spine: re-fetch unit pages and compare fingerprints")
    parser.add_argument("--update", action="store_true", help="spine --check: store new fingerprints")
    parser.add_argument("--json", action="store_true", help="crosswalk: JSON output")
    parser.add_argument("--add", action="append", help="validation: validator output JSON for the next round (repeat for parallel reviewers; merged strictest-wins)")
    parser.add_argument("--focus", choices=["technical", "teaching"], help="packet: brief for one of two parallel reviewers")
    parser.add_argument("--since", default="HEAD", help="changes: git revision to compare against")
    parser.add_argument("--delta", nargs="?", const="auto", metavar="REV",
                        help="packet: review only the changes since the approved version at REV (default: the change manifest's since)")
    parser.add_argument("--decide", action="store_true", help="validation: record the decision for the current cycle")
    parser.add_argument("--stop", action="store_true", help="validation --decide: stop with FAIL/BLOCKED before round 3")
    parser.add_argument("--results", help="calibrate: score an LLM validator results file")
    parser.add_argument("--section", default="", help="position: lesson section heading")
    parser.add_argument("--next", dest="next_step", default="", help="position: the next step, in a few words")
    parser.add_argument("--dest", help="backup: the backup folder; saved in state/backup.json for later runs")
    parser.add_argument("--force", action="store_true", help="backup: copy even if the local attempts log is empty or shorter")
    args = parser.parse_args()

    def split(v):
        return [x.strip() for x in v.split(",") if x.strip()] if v else None
    try:
        if args.action == "validate":
            for d in ([args.domain] if args.domain else domains()):
                validate(d)
            return
        if args.action == "backup":
            backup(args.dest, args.force)
            return
        if args.action in LEARNER_ACTIONS:
            for p in ensure_state():
                print(f"(first use) created {p.relative_to(DATA_ROOT).as_posix() if p.is_relative_to(DATA_ROOT) else p}",
                      file=sys.stderr)
        domain = resolve_domain(args.domain)
        if args.action == "status":
            status(domain)
        elif args.action == "next":
            next_steps(domain)
        elif args.action == "progress":
            progress(domain, args.lesson)
        elif args.action == "sources":
            sources_report(domain, args.extract, args.record_hashes)
        elif args.action in ("questions", "due"):
            show_questions(domain, args.lesson, args.action == "due")
        elif args.action == "spine":
            show_spine(domain, args.check, args.update)
        elif args.action == "crosswalk":
            crosswalk(domain, args.json)
        elif args.action == "packet":
            if not args.lesson:
                parser.error("packet requires --lesson")
            print(packet(domain, args.lesson, focus=args.focus, delta=args.delta))
        elif args.action == "validation":
            if not args.lesson:
                parser.error("validation requires --lesson")
            show_validation(domain, args.lesson, args.add, args.decide, args.stop, args.note)
        elif args.action == "calibrate":
            ok, _ = calibrate(domain, args.results)
            if not ok:
                sys.exit(1)
        elif args.action == "insights":
            show_insights(domain)
        elif args.action == "changes":
            if not args.lesson:
                parser.error("changes requires --lesson (a lesson or figure set id)")
            uncovered, problems = revision_check(domain, args.lesson, args.since)
            if uncovered or problems:
                sys.exit(1)
        elif args.action == "position":
            if args.lesson:
                set_position(domain, args.lesson, args.section, args.next_step, args.note)
            show_position(domain)
        elif args.action == "feedback":
            e = feedback(domain, args.text, split(args.concepts), args.lesson)
            print(f"Logged learner-reported confusion ({', '.join(e['concept_ids']) or 'no concept'}).")
        elif args.action == "record":
            if args.score is None:
                parser.error("record requires --score")
            if not args.confirmed:
                parser.error("record requires --confirmed: log only an answer the learner actually gave in the session")
            entry = record(domain, args.question, args.score, args.hints, args.confidence, args.note,
                           mode=args.mode, response=args.response, misconceptions=args.misconception,
                           asked=args.asked, qtype=args.qtype, concepts=split(args.concepts), lesson=args.lesson,
                           criteria=args.criteria, depth=args.depth, demands=split(args.demands),
                           objectives=split(args.objectives))
            _, course = load_course(domain)
            events = load_attempts()
            label = entry["question_id"] or "ad-hoc item"
            print(f"Recorded {label} ({entry['mode']}, score {entry['score']}, hints {entry['hints']}, "
                  f"item depth {entry['item_depth'] or 'unrated'}).")
            for c in entry["concept_ids"]:
                hist = concept_history(events, domain, c)
                target = concept_target(course, c)
                level, _, _ = proficiency(hist, target)
                print(f"  {c}: {level} at target {target or '-'}; next review {next_due(hist).isoformat()} (heuristic)")
    except (ValueError, FileNotFoundError, KeyError, StopIteration) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
