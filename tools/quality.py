"""Deterministic quality machinery for the learning repo (stdlib only; never calls an LLM, never grades).

- depth profiles (D0-D4) applied to objectives, items, lesson sections and advancement
- curriculum spines (external curricula as organizational backbones) and their mapping
- artifact content hashes and validation reports: Generate -> Validate -> Revise -> Revalidate -> Approve
- calibration scoring for the validator (deliberately flawed fixtures + controls)
- learner-evidence insights (the second, learning-outcome feedback loop)

study.py wires these into its CLI. Functions take explicit folders so they work on fixture courses.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import html as htmllib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
PROFILE_FILE = ROOT / "depth-profiles.json"
DEPTHS = ("D0", "D1", "D2", "D3", "D4")
CLASS_RANK = {"unit": 0, "mechanism": 1, "integration": 2, "transfer": 2}
GATES = ("A", "B", "C", "D")
GATE_NAMES = {"A": "technical accuracy", "B": "instructional quality",
              "C": "depth and objective alignment", "D": "assessment validity"}
OUTCOMES = ("PASS", "PASS_WITH_NOTES", "FAIL", "BLOCKED")
SEVERITIES = ("critical", "major", "minor", "note")
BLOCKING = {"critical", "major"}
FINDING_STATUSES = ("open", "resolved", "withdrawn", "accepted")
MAX_ROUNDS = 3
SPINE_ACCESS = ("ok", "partial", "inaccessible")
SPINE_DISPOSITIONS = ("mapped", "planned", "not_adopted")
DEVIATION_TYPES = ("reorder", "split", "merge", "expand", "supplement", "omit", "replace")
OBJECTIVE_ROLES = ("core", "foundation")


# ---------------------------------------------------------------- depth profiles
_profiles_cache = {}


def load_profiles(path=None):
    path = Path(path or PROFILE_FILE)
    if path not in _profiles_cache:
        data = json.loads(path.read_text(encoding="utf-8"))
        for d in DEPTHS:
            if d not in data["levels"]:
                raise ValueError(f"depth-profiles.json lacks level {d}")
        for demand, level in data["demands"].items():
            if not demand.startswith("_") and level not in DEPTHS:
                raise ValueError(f"demand {demand} has unknown level {level}")
        _profiles_cache[path] = data
    return _profiles_cache[path]


def depth_index(d):
    if d not in DEPTHS:
        raise ValueError(f"unknown depth {d!r} (expected one of {DEPTHS})")
    return DEPTHS.index(d)


def demand_levels(profiles):
    return {k: v for k, v in profiles["demands"].items() if not k.startswith("_")}


def item_max_depth(demands, profiles):
    levels = demand_levels(profiles)
    unknown = [d for d in demands if d not in levels]
    if unknown:
        raise ValueError(f"unknown demand(s) {unknown}; see depth-profiles.json")
    return max((levels[d] for d in demands), key=depth_index) if demands else "D0"


def lesson_target(course, lesson):
    return lesson.get("target_depth") or course.get("target_depth")


def applied_rule(target, profiles=None):
    profiles = profiles or load_profiles()
    return profiles["levels"][target]["applied_rule"]


def headings(text):
    out = []
    for line in text.splitlines():
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            out.append(norm_heading(m.group(2)))
    return out


def norm_heading(s):
    s = re.sub(r"[*_`#]", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def _shingles(text, n=5):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def leakage_warnings(question, n=5):
    """Cheap heuristic: a run of n words shared by the prompt and an answer criterion."""
    prompt = _shingles(question.get("prompt", ""), n)
    hits = []
    for crit in question.get("answer_criteria", []):
        shared = prompt & _shingles(crit, n)
        if shared:
            hits.append(sorted(shared)[0])
    return [f"Question {question['id']}: prompt shares wording with its answer criteria "
            f"({hits[0]!r}); check for answer leakage"] if hits else []


def objective_hash(o):
    core = {"text": o.get("text"), "depth": o.get("depth"), "concept_ids": sorted(o.get("concept_ids", []))}
    return hashlib.sha256(json.dumps(core, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def objective_versions(o):
    """{version: hash} for the current objective and its recorded history."""
    out = {o.get("version", 1): objective_hash(o)}
    for h in o.get("history", []):
        out[h["version"]] = objective_hash(h)
    return out


def check_depth(course, lesson, lesson_text, items, profiles=None):
    """Raise ValueError on the first depth/alignment defect of a teachable lesson; return warnings."""
    profiles = profiles or load_profiles()
    lid = lesson["id"]
    target = lesson_target(course, lesson)
    warnings = []
    depth_index(target)
    if lesson.get("target_depth") and lesson["target_depth"] != course.get("target_depth") and not lesson.get("depth_rationale"):
        raise ValueError(f"Lesson {lid} overrides the course depth ({course.get('target_depth')} -> {lesson['target_depth']}) without depth_rationale")
    prof = profiles["levels"][target]
    heads = headings(lesson_text)
    for token in prof["required_sections"]:
        alts = token.split("|")
        if not any(any(a in h for a in alts) for h in heads):
            raise ValueError(f"Lesson {lid} ({target}) lacks a section heading matching {token!r} required by depth profile {target}")
    objectives = lesson.get("objectives", [])
    core_at_target = False
    for o in objectives:
        oid = o["id"]
        if not isinstance(o.get("version"), int) or o["version"] < 1:
            raise ValueError(f"Objective {oid} needs an integer version >= 1")
        od = o.get("depth")
        if od not in DEPTHS:
            raise ValueError(f"Objective {oid} needs a depth (one of {DEPTHS})")
        role = o.get("role", "core")
        if role not in OBJECTIVE_ROLES:
            raise ValueError(f"Objective {oid} role must be one of {OBJECTIVE_ROLES}")
        if role == "core" and depth_index(od) < depth_index(target):
            raise ValueError(f"Objective {oid} is a core objective at {od}, below lesson target {target}: "
                             "mark it role 'foundation' (prerequisite) or raise its depth; do not silently lower targets")
        if depth_index(od) > depth_index(target) and not o.get("depth_rationale"):
            raise ValueError(f"Objective {oid} ({od}) exceeds lesson target {target} without depth_rationale")
        if role == "core" and depth_index(od) >= depth_index(target):
            core_at_target = True
        taught = o.get("taught_in") or []
        if not taught:
            raise ValueError(f"Objective {oid} has no instructional coverage (taught_in: lesson section headings)")
        for t in taught:
            if not any(h == norm_heading(t) or h.startswith(norm_heading(t)) for h in heads):
                raise ValueError(f"Objective {oid}: taught_in section {t!r} not found in {lesson['lesson_file']}")
        seen = {o["version"]}
        for h in o.get("history", []):
            if not isinstance(h.get("version"), int) or h["version"] in seen or h["version"] >= o["version"]:
                raise ValueError(f"Objective {oid}: history versions must be unique and older than the current version")
            if not h.get("text") or h.get("depth") not in DEPTHS:
                raise ValueError(f"Objective {oid}: history entry v{h['version']} needs text and depth")
            seen.add(h["version"])
    if objectives and not core_at_target:
        raise ValueError(f"Lesson {lid} has no core objective at its target depth {target}")
    levels = demand_levels(profiles)
    for q in items:
        qid = q["id"]
        if not isinstance(q.get("version"), int) or q["version"] < 1:
            raise ValueError(f"Question {qid} needs an integer version >= 1")
        if q.get("depth") not in DEPTHS:
            raise ValueError(f"Question {qid} needs a depth (one of {DEPTHS})")
        if not q.get("demands"):
            raise ValueError(f"Question {qid} needs demands (cognitive operations; see depth-profiles.json)")
        ceiling = item_max_depth(q["demands"], profiles)
        if depth_index(q["depth"]) > depth_index(ceiling):
            raise ValueError(f"Question {qid} is rated {q['depth']} but its deepest demand only supports {ceiling} "
                             f"(demands: {', '.join(q['demands'])})")
        warnings += leakage_warnings(q)
    for o in objectives:
        od = o["depth"]
        need = profiles["levels"][od]["objective_min_item_class"]
        ok = [q for q in items if o["id"] in q.get("objective_ids", [])
              and depth_index(q["depth"]) >= depth_index(od) and CLASS_RANK[q["type"]] >= CLASS_RANK[need]]
        if not ok:
            raise ValueError(f"Objective {o['id']} ({od}) has no assessment item rated {od}+ at class {need} or higher; "
                             "a deeper objective cannot be satisfied by shallower items")
        if not o.get("references"):
            warnings.append(f"Objective {o['id']} lists no claim references (claims ledger ids)")
    types = {q["type"] for q in items}
    missing = set(prof["lesson_required_classes"]) - types
    if missing:
        raise ValueError(f"Lesson {lid} ({target}) lacks required item class(es) {sorted(missing)}")
    if prof["lesson_required_any_class"] and not types & set(prof["lesson_required_any_class"]):
        raise ValueError(f"Lesson {lid} ({target}) needs at least one of {prof['lesson_required_any_class']} items")
    deep = {d for q in items if depth_index(q["depth"]) >= depth_index(target)
            for d in q["demands"] if depth_index(levels[d]) >= depth_index(target)}
    if len(deep) < prof["lesson_min_distinct_depth_demands"]:
        raise ValueError(f"Lesson {lid} ({target}) items exercise {len(deep)} distinct {target}-level demand(s) "
                         f"{sorted(deep)}; the profile requires {prof['lesson_min_distinct_depth_demands']}")
    return warnings


# ---------------------------------------------------------------- curriculum spines
class _HeadingParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth, self.buf, self.out = 0, [], []

    def handle_starttag(self, tag, attrs):
        if tag in ("h1", "h2", "h3"):
            self.depth, self.buf = 1, []

    def handle_endtag(self, tag):
        if tag in ("h1", "h2", "h3") and self.depth:
            text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            if text:
                self.out.append(text)
            self.depth = 0

    def handle_data(self, data):
        if self.depth:
            self.buf.append(data)


def html_headings(html_text):
    p = _HeadingParser()
    p.feed(html_text)
    return [htmllib.unescape(h) for h in p.out]


def fingerprint(heading_list):
    """headings-v1: sha256 of normalized h1-h3 texts. Detects structural change, not every typo."""
    norm = "\n".join(re.sub(r"\s+", " ", h).strip().lower() for h in heading_list)
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def load_spines(folder, course):
    out = {}
    for rel in course.get("spines", []):
        path = folder / rel
        if not path.exists():
            raise ValueError(f"Spine file {rel} not found")
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("id") in out:
            raise ValueError(f"Duplicate spine id {data.get('id')}")
        out[data["id"]] = dict(data, _path=rel)
    return out


def _module_order(course):
    return [m["id"] for m in course["modules"]]


def validate_spines(folder, course):
    spines = load_spines(folder, course)
    if not spines:
        return []
    warnings = []
    units = {}
    for sid, s in spines.items():
        for key in ("title", "kind", "units"):
            if not s.get(key):
                raise ValueError(f"Spine {sid} needs {key}")
        seqs = set()
        for u in s["units"]:
            ref = f"{sid}/{u.get('id')}"
            if not u.get("id") or ref in units:
                raise ValueError(f"Spine {sid}: missing or duplicate unit id {u.get('id')!r}")
            if u.get("seq") in seqs or not isinstance(u.get("seq"), int):
                raise ValueError(f"Spine unit {ref} needs a unique integer seq")
            seqs.add(u["seq"])
            if not u.get("title"):
                raise ValueError(f"Spine unit {ref} needs its canonical title")
            if s["kind"] == "website" and not u.get("url"):
                raise ValueError(f"Spine unit {ref} needs its canonical url")
            if u.get("access", "ok") not in SPINE_ACCESS:
                raise ValueError(f"Spine unit {ref} access must be one of {SPINE_ACCESS}")
            if u.get("access", "ok") != "ok" and not u.get("notes"):
                raise ValueError(f"Spine unit {ref} is '{u['access']}' and must record the limitation in notes")
            if u.get("disposition", "mapped") not in SPINE_DISPOSITIONS:
                raise ValueError(f"Spine unit {ref} disposition must be one of {SPINE_DISPOSITIONS}")
            if u.get("disposition", "mapped") != "mapped" and not u.get("disposition_rationale"):
                raise ValueError(f"Spine unit {ref} is '{u['disposition']}' without disposition_rationale")
            units[ref] = u
    referenced = {}
    internal_ids = {m["id"] for m in course["modules"]} | {l["id"] for l in course["lessons"]}
    for kind, rows in (("module", course["modules"]), ("lesson", course["lessons"])):
        for row in rows:
            for ref in row.get("spine_refs", []):
                if ref not in units:
                    raise ValueError(f"{kind} {row['id']}: spine ref {ref!r} does not resolve")
                referenced.setdefault(ref, set()).add(row["id"])
    for m in course["modules"]:
        if not m.get("spine_refs") and not (m.get("supplemental") and m.get("supplemental_rationale")):
            raise ValueError(f"Module {m['id']} has no spine_refs; mark it supplemental with supplemental_rationale")
    for ref, u in units.items():
        if u.get("disposition", "mapped") == "mapped" and ref not in referenced:
            raise ValueError(f"Spine unit {ref} ({u['title']}) is 'mapped' but no module or lesson references it")
    deviations = [d for s in spines.values() for d in s.get("deviations", [])]
    dev_ids = set()
    for d in deviations:
        if not d.get("id") or d["id"] in dev_ids:
            raise ValueError(f"Spine deviation missing or duplicate id {d.get('id')!r}")
        dev_ids.add(d["id"])
        if d.get("type") not in DEVIATION_TYPES:
            raise ValueError(f"Deviation {d['id']} type must be one of {DEVIATION_TYPES}")
        if not d.get("rationale"):
            raise ValueError(f"Deviation {d['id']} needs a rationale")
        for ref in d.get("spine_units", []):
            if ref not in units:
                raise ValueError(f"Deviation {d['id']}: unknown spine unit {ref}")
        for iid in d.get("internal", []):
            if iid not in internal_ids:
                raise ValueError(f"Deviation {d['id']}: unknown internal id {iid}")

    def covered(ref, types):
        return any(ref in d.get("spine_units", []) and d["type"] in types for d in deviations)
    # One source unit expanded into several lessons, or several units merged into one lesson, needs a recorded rationale.
    lesson_refs = {}
    for l in course["lessons"]:
        for ref in l.get("spine_refs", []):
            lesson_refs.setdefault(ref, []).append(l["id"])
        if len(l.get("spine_refs", [])) > 1 and not all(covered(r, {"merge"}) for r in l["spine_refs"]):
            raise ValueError(f"Lesson {l['id']} merges spine units {l['spine_refs']} without a 'merge' deviation")
    for ref, lids in lesson_refs.items():
        if len(lids) > 1 and not covered(ref, {"split", "expand"}):
            raise ValueError(f"Spine unit {ref} maps to lessons {lids} without a 'split' or 'expand' deviation")
    # Module order vs source order: out-of-sequence units need a 'reorder' deviation.
    highest = None
    for mid in _module_order(course):
        m = next(x for x in course["modules"] if x["id"] == mid)
        refs = [r for r in m.get("spine_refs", []) if r in units]
        if not refs:
            continue
        first = min(units[r]["seq"] for r in refs)
        if highest is not None and first < highest[0] and not covered(refs[0], {"reorder"}) \
                and not covered(highest[1], {"reorder"}):
            raise ValueError(f"Module {mid} takes spine unit {refs[0]} after {highest[1]} (source order differs) "
                             "without a 'reorder' deviation")
        top = max(refs, key=lambda r: units[r]["seq"])
        if highest is None or units[top]["seq"] > highest[0]:
            highest = (units[top]["seq"], top)
    return warnings


def spine_check(folder, course, fetch, update=False, today=None):
    """Re-fetch website spine units and compare heading fingerprints. fetch(url) -> html text."""
    rows = []
    for sid, s in load_spines(folder, course).items():
        changed = False
        for u in s["units"]:
            if not u.get("url"):
                rows.append((f"{sid}/{u['id']}", "skipped (no url)"))
                continue
            try:
                heads = html_headings(fetch(u["url"]))
            except Exception as exc:  # network errors are data here
                rows.append((f"{sid}/{u['id']}", f"unreachable: {exc}"))
                continue
            fp = fingerprint(heads)
            old = (u.get("fingerprint") or {}).get("sha256")
            state = "unchanged" if fp == old else ("NEW" if not old else "CHANGED")
            rows.append((f"{sid}/{u['id']}", state + ("" if state == "unchanged" else f": headings now {heads}")))
            if update and fp != old:
                u["fingerprint"] = {"method": "headings-v1", "sha256": fp, "checked": today}
                u["headings"] = heads
                changed = True
        if update and changed:
            data = {k: v for k, v in s.items() if k != "_path"}
            (folder / s["_path"]).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return rows


# ---------------------------------------------------------------- artifact hashes
def load_figure_sets(folder):
    """{set_id: set} from <course>/visuals/figures.json. A figure set is one lesson's interactive figures; it is
    validated and approved as its own artifact so placing or editing figures never invalidates the lesson."""
    path = folder / "visuals" / "figures.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for s in data.get("sets", []):
        if s.get("id") in out:
            raise ValueError(f"Duplicate figure set id {s.get('id')}")
        out[s["id"]] = s
    return out


def validate_figures(folder, course):
    sets = load_figure_sets(folder)
    lessons = {l["id"]: l for l in course["lessons"]}
    for sid, s in sets.items():
        if sid in lessons:
            raise ValueError(f"Figure set id {sid} collides with a lesson id")
        if s.get("lesson") not in lessons:
            raise ValueError(f"Figure set {sid}: unknown lesson {s.get('lesson')!r}")
        if not s.get("files"):
            raise ValueError(f"Figure set {sid} lists no files")
        for f in s["files"]:
            if f.startswith(("/", "\\")) or ".." in Path(f).parts or not (folder / f).exists():
                raise ValueError(f"Figure set {sid}: file {f!r} missing or outside the course folder")
        heads = headings((folder / lessons[s["lesson"]]["lesson_file"]).read_text(encoding="utf-8"))
        seen = set()
        for fig in s.get("figures", []):
            if not fig.get("id") or fig["id"] in seen:
                raise ValueError(f"Figure set {sid}: missing or duplicate figure id {fig.get('id')!r}")
            seen.add(fig["id"])
            if not fig.get("title") or not fig.get("after_heading"):
                raise ValueError(f"Figure {sid}/{fig['id']} needs title and after_heading")
            if not any(h == norm_heading(fig["after_heading"]) or h.startswith(norm_heading(fig["after_heading"])) for h in heads):
                raise ValueError(f"Figure {sid}/{fig['id']}: heading {fig['after_heading']!r} not found in {lessons[s['lesson']]['lesson_file']}")
            fold = fig.get("fold")
            if fold is not None:
                if not isinstance(fold, str) or not fold.strip():
                    raise ValueError(f"Figure {sid}/{fig['id']}: fold is the title of the folded box, as text")
                i, group = s["figures"].index(fig), [f for f in s["figures"] if f.get("fold") == fold]
                if s["figures"][i].get("after_heading") != group[0]["after_heading"] or s["figures"][s["figures"].index(group[0]):][:len(group)] != group:
                    raise ValueError(f"Figure {sid}/{fig['id']}: figures with the fold {fold!r} must follow one another under one heading")
            # Placement inside the section: at its start, after the block that begins with `after_text`, or (default) at its end.
            if fig.get("position") not in (None, "start", "end"):
                raise ValueError(f"Figure {sid}/{fig['id']}: position must be 'start' or 'end'")
            if fig.get("after_text"):
                lesson_text = (folder / lessons[s["lesson"]]["lesson_file"]).read_text(encoding="utf-8")
                plain = re.sub(r"[*_`]", "", lesson_text)
                if re.sub(r"[*_`]", "", fig["after_text"]) not in plain:
                    raise ValueError(f"Figure {sid}/{fig['id']}: after_text {fig['after_text']!r} not found in the lesson")
            validate_practice(folder, sid, s, fig)
    return sets


PRACTICE_KEYS = {"button", "setup", "groups", "items", "points", "where", "ignore", "order", "closing", "next"}
PRACTICE_ITEM_KEYS = {"name", "group", "mark", "accept", "also", "ask_also", "line", "whole", "any", "article"}


def validate_practice(folder, sid, figure_set, fig):
    """A figure's names practice (METHOD.md section 14): every name is a verified glossary term, every part it marks
    exists in the figure, and the spoken position of a part never gives a name away."""
    if not fig.get("practice"):
        return
    where = f"Figure {sid}/{fig['id']}: names practice"
    if not any(Path(f).name == "names-practice.js" for f in figure_set["files"]):
        raise ValueError(f"{where}: add names-practice.js to the set's files")
    glossary = load_glossary(folder) or {"entries": []}
    verified = {m.lower() for e in glossary["entries"] if e.get("status") == "verified"
                for m in [e["term"], *e.get("match", []), *e.get("also_called", [])]}
    photo = fig.get("photo")
    code = "" if photo else "\n".join((folder / f).read_text(encoding="utf-8") for f in figure_set["files"] if f.endswith(".js"))
    practice_ids = {f["id"] + (f"#{i}" if i else "") for f in figure_set["figures"] for i in range(len(f.get("practice") or []))}
    for p in fig["practice"]:
        if set(p) - PRACTICE_KEYS:
            raise ValueError(f"{where}: unknown keys {sorted(set(p) - PRACTICE_KEYS)}")
        items, groups, texts, points = p.get("items") or [], p.get("groups") or [], p.get("where") or {}, p.get("points") or {}
        if len(items) < 3:
            raise ValueError(f"{where}: needs at least 3 names, or two others cannot come between repeats")
        if {i.get("group") for i in items} != set(range(len(groups))):
            raise ValueError(f"{where}: every group needs items, and every item a group number from 0 to {len(groups) - 1}")
        if [i["group"] for i in items] != sorted(i["group"] for i in items):
            raise ValueError(f"{where}: list the items group by group, in physical order (the last pass follows the list)")
        if len({i["name"].lower() for i in items}) != len(items):
            raise ValueError(f"{where}: the same name is listed twice")
        names = [n.lower() for i in items for n in [i["name"], *i.get("also", [])]]
        for i in items:
            label = f"{where}: {i.get('name')!r}"
            if set(i) - PRACTICE_ITEM_KEYS or not i.get("line") or not i.get("mark"):
                raise ValueError(f"{label} needs a line and parts to mark, and no keys beyond {sorted(PRACTICE_ITEM_KEYS)}")
            for n in [i["name"], *i.get("also", [])]:
                if n.lower() not in verified:
                    raise ValueError(f"{label}: {n!r} is not a verified glossary term")
            if i.get("ask_also") and not i.get("also"):
                raise ValueError(f"{label}: ask_also needs a second name in also")
            if not set(i["mark"]) & set(i.get("accept", i["mark"])):
                raise ValueError(f"{label}: accept must include a marked part")
            for part in [*i["mark"], *i.get("accept", [])]:
                known = part in points or (any(l["part"] == part for l in photo["labels"]) if photo
                                           else re.search(rf"\b{re.escape(part)}: \[", code))
                if not known:
                    raise ValueError(f"{label}: the figure has no part {part!r}")
            for part in [*i["mark"], *(a for a in i.get("accept", []) if a in points)]:
                if not texts.get(part):
                    raise ValueError(f"{label}: part {part!r} needs a position text in where")
        for part, text in texts.items():
            for n in names:
                if re.search(rf"\b{re.escape(n)}\b", text.lower()):
                    raise ValueError(f"{where}: the position text of {part!r} gives away the name {n!r}")
        if points and not photo:
            raise ValueError(f"{where}: points are for photos")
        for n in p.get("next", []):
            if n["figure"] not in practice_ids:
                raise ValueError(f"{where}: next set {n['figure']!r} has no names practice")


# ---------------------------------------------------------------- tracked photos
# visuals/photos/ is the one place where images made from sources/files/ may be committed, and only under these licenses.
PHOTO_LICENSES = ("CC BY-SA 3.0", "CC BY-SA 4.0", "Public domain", "Public domain (US government work)")
PHOTO_SPEC_KEYS = ("file", "pdf", "sha256", "crop", "max_width")     # what decides the image's pixels
PHOTO_INDEX, PHOTO_CREDITS = "photos.json", "CREDITS.md"


def photo_made_from(spec):
    return {k: spec[k] for k in PHOTO_SPEC_KEYS if k in spec}


def tracked_photo_matches(entry, spec):
    return bool(spec.get("sha256")) and entry["made_from"] == photo_made_from(spec)


def load_tracked_photos(folder):
    """Entries of <course>/visuals/photos/photos.json ([] if there is none). folder: the photos folder."""
    path = folder / PHOTO_INDEX
    return json.loads(path.read_text(encoding="utf-8"))["images"] if path.exists() else []


def validate_tracked_photos(course_folder, figure_sets):
    """The tracked images must be exactly the listed ones, unchanged, redistributable and credited. Returns warnings for
    images whose figure entry has changed since they were made (the page then needs the local source file)."""
    folder = course_folder / "visuals" / "photos"
    if not folder.exists():
        return []
    entries, warnings = load_tracked_photos(folder), []
    specs = {(sid, f["id"]): f["photo"] for sid, s in figure_sets.items() for f in s.get("figures", []) if f.get("photo")}
    extra = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()} - {PHOTO_INDEX, PHOTO_CREDITS} - {e["file"] for e in entries}
    if extra:
        raise ValueError(f"visuals/photos holds files that {PHOTO_INDEX} does not list: {', '.join(sorted(extra))}")
    credits = (folder / PHOTO_CREDITS).read_text(encoding="utf-8") if (folder / PHOTO_CREDITS).exists() else ""
    for e in entries:
        name = e["file"]
        path = folder / name
        if Path(name).name != name or not path.exists():
            raise ValueError(f"Tracked photo {name!r} is missing or outside visuals/photos")
        if hashlib.sha256(path.read_bytes()).hexdigest() != e["sha256"]:
            raise ValueError(f"Tracked photo {name}: checksum differs from {PHOTO_INDEX}")
        spec = specs.get((e["figure_set"], e["figure"]))
        if spec is None:
            raise ValueError(f"Tracked photo {name}: no photo figure {e['figure_set']}/{e['figure']}")
        c = spec.get("credit") or {}
        if c.get("license") not in PHOTO_LICENSES:
            raise ValueError(f"Tracked photo {name}: license {c.get('license')!r} is not one of {', '.join(PHOTO_LICENSES)}")
        absent = [k for k in ("title", "author", "license", "source_url") if not c.get(k) or c[k] not in credits]
        if name not in credits or absent:
            raise ValueError(f"Tracked photo {name}: {PHOTO_CREDITS} lacks its {', '.join(absent) or 'file name'}")
        if not tracked_photo_matches(e, spec):
            warnings.append(f"Tracked photo {name}: figure {e['figure']} now uses another source file, crop or width; "
                            "run tools/export_photos.py, or a fresh clone will show no photo there")
    return warnings


# ---------------------------------------------------------------- glossary
GLOSSARY_ID = "GLOSSARY"
GLOSSARY_STATUSES = ("verified", "needs-source")


def glossary_path(folder):
    return folder / "glossary.json"


def load_glossary(folder):
    """The course glossary: standard terms with plain definitions, other names, wording to avoid and citations. It is
    validated and approved as its own artifact (GLOSSARY); lessons reuse approved entries instead of re-verifying them."""
    p = glossary_path(folder)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _term_regex(text):
    return re.compile(r"(?<![\w-])" + re.escape(text) + r"(?![\w-])", re.IGNORECASE)


def validate_glossary(folder, source_ids):
    g = load_glossary(folder)
    if g is None:
        return None
    if g.get("schema") != 1 or not isinstance(g.get("entries"), list):
        raise ValueError("glossary.json needs schema 1 and an entries list")
    keys, matches = set(), {}
    for e in g["entries"]:
        k = e.get("key")
        if not k or k in keys:
            raise ValueError(f"Glossary: missing or duplicate key {k!r}")
        keys.add(k)
        if not e.get("term") or not e.get("definition"):
            raise ValueError(f"Glossary {k}: needs term and definition")
        if e.get("status") not in GLOSSARY_STATUSES:
            raise ValueError(f"Glossary {k}: status must be one of {GLOSSARY_STATUSES}")
        cites = e.get("citations", [])
        if e["status"] == "verified" and not cites:
            raise ValueError(f"Glossary {k}: verified entries need at least one citation")
        for c in cites:
            if c.get("source") not in source_ids or not c.get("loc"):
                raise ValueError(f"Glossary {k}: citation needs a catalogued source and a location ({c})")
        for m in e.get("match", []):
            if m.lower() in matches:
                raise ValueError(f"Glossary: match text {m!r} used by both {matches[m.lower()]} and {k}")
            matches[m.lower()] = k
        for a in e.get("avoid", []):
            if not a.get("text") or not a.get("use"):
                raise ValueError(f"Glossary {k}: avoid entries need text and use")
    return g


def glossary_terms_in(text, glossary):
    """Entries whose match texts occur in `text` (case-insensitive, whole words)."""
    return [e for e in (glossary or {}).get("entries", []) if any(_term_regex(m).search(text) for m in e.get("match", []))]


def glossary_avoid_hits(text, glossary):
    """[(avoided text, preferred wording, entry key, count)] for wording the glossary says not to use."""
    out = []
    for e in (glossary or {}).get("entries", []):
        for a in e.get("avoid", []):
            n = len(_term_regex(a["text"]).findall(text))
            if n:
                out.append((a["text"], a["use"], e["key"], n))
    return out


def defined_terms(lesson_text):
    """Bold terms defined in the lesson's 'Core definitions' section ('- **Term:** ...')."""
    m = re.search(r"^## Core definitions\s*$(.*?)(?=^## |\Z)", lesson_text, re.M | re.S)
    if not m:
        return []
    return [re.sub(r"\s*\(.*?\)\s*$", "", t).strip() for t in re.findall(r"^- \*\*(.+?):?\*\*", m.group(1), re.M)]


def artifact_ids(folder, course):
    return [l["id"] for l in course["lessons"]] + list(load_figure_sets(folder)) + \
        ([GLOSSARY_ID] if glossary_path(folder).exists() else [])


def artifact_hash(folder, course, lesson_id):
    if lesson_id == GLOSSARY_ID:
        data = load_glossary(folder)
        return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    sets = load_figure_sets(folder)
    if lesson_id in sets:
        s = sets[lesson_id]
        parts = {"entry": s, "files": {f: (folder / f).read_text(encoding="utf-8").replace("\r\n", "\n") for f in s["files"]}}
        claims = folder / "claims" / f"{lesson_id}.json"
        if claims.exists():
            parts["claims"] = json.loads(claims.read_text(encoding="utf-8"))
        return hashlib.sha256(json.dumps(parts, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    lesson = next(l for l in course["lessons"] if l["id"] == lesson_id)
    entry = {k: v for k, v in lesson.items() if k not in ("status", "reviews")}
    parts = {"entry": entry,
             "lesson_file": (folder / lesson["lesson_file"]).read_text(encoding="utf-8").replace("\r\n", "\n")}
    if lesson.get("assessment_file"):
        parts["bank"] = json.loads((folder / lesson["assessment_file"]).read_text(encoding="utf-8"))
    claims = folder / "claims" / f"{lesson_id}.json"
    if claims.exists():
        parts["claims"] = json.loads(claims.read_text(encoding="utf-8"))
    blob = json.dumps(parts, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


# ---------------------------------------------------------------- validation reports
def report_path(folder, lesson_id):
    return folder / "validation" / f"{lesson_id}.json"


def load_report(folder, lesson_id):
    p = report_path(folder, lesson_id)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _save_report(folder, lesson_id, report):
    p = report_path(folder, lesson_id)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def derived_outcome(gates, findings, deterministic_ok=True):
    """Strictest outcome the evidence allows."""
    open_ = [f for f in findings if f["status"] == "open"]
    if any(g == "BLOCKED" for g in gates.values()):
        return "BLOCKED"
    if not deterministic_ok or any(f["severity"] in BLOCKING for f in open_) or any(g == "FAIL" for g in gates.values()):
        return "FAIL"
    if open_ or any(g == "PASS_WITH_NOTES" for g in gates.values()):
        return "PASS_WITH_NOTES"
    return "PASS"


_RANK = {"PASS": 0, "PASS_WITH_NOTES": 1, "FAIL": 2, "BLOCKED": 3}


def _check_finding(f):
    for key in ("id", "gate", "severity", "artifact", "description", "evidence", "correction", "status"):
        if not f.get(key):
            raise ValueError(f"Finding {f.get('id', '?')}: missing {key}")
    if f["gate"] not in GATES:
        raise ValueError(f"Finding {f['id']}: gate must be one of {GATES}")
    if f["severity"] not in SEVERITIES:
        raise ValueError(f"Finding {f['id']}: severity must be one of {SEVERITIES}")
    if f["status"] not in FINDING_STATUSES:
        raise ValueError(f"Finding {f['id']}: status must be one of {FINDING_STATUSES}")
    if f["status"] in ("resolved", "withdrawn", "accepted") and not f.get("resolution"):
        raise ValueError(f"Finding {f['id']}: status {f['status']} needs a resolution note")
    if f["status"] == "accepted" and f["severity"] in BLOCKING:
        raise ValueError(f"Finding {f['id']}: a {f['severity']} defect cannot be accepted; it must be resolved")


def check_report(report):
    """Schema and consistency check of a stored report. Raises ValueError."""
    if report.get("schema") != 1 or not report.get("artifact") or not isinstance(report.get("cycles"), list):
        raise ValueError("validation report needs schema 1, artifact and cycles")
    for r in report.get("renamed", []):
        if not (isinstance(r, dict) and r.get("from") and r.get("last_rev")):
            raise ValueError(f"{report['artifact']}: each 'renamed' entry needs from (the old id) and last_rev")
    t = report.get("trimmed")
    if t is not None and not (isinstance(t, dict) and isinstance(t.get("cycles"), int) and t["cycles"] > 0
                              and isinstance(t.get("last_finding_number"), int) and t["last_finding_number"] >= 0
                              and report.get("history_note")):
        raise ValueError(f"{report['artifact']}: 'trimmed' needs cycles (> 0) and last_finding_number, and a history_note")
    for ci, cycle in enumerate(report["cycles"], 1):
        rounds = cycle.get("rounds", [])
        if not rounds:
            raise ValueError(f"{report['artifact']} cycle {ci}: no rounds")
        if len(rounds) > MAX_ROUNDS:
            raise ValueError(f"{report['artifact']} cycle {ci}: {len(rounds)} rounds exceeds the limit of {MAX_ROUNDS}")
        prev_open = set()
        for n, r in enumerate(rounds, 1):
            if r.get("round") != n:
                raise ValueError(f"{report['artifact']} cycle {ci}: rounds must be numbered 1..n")
            for key in ("date", "content_hash", "validator", "sources_used", "gates", "outcome", "findings"):
                if key not in r:
                    raise ValueError(f"{report['artifact']} round {n}: missing {key}")
            if set(r["gates"]) != set(GATES) or any(v not in OUTCOMES for v in r["gates"].values()):
                raise ValueError(f"{report['artifact']} round {n}: gates must be A-D with outcomes {OUTCOMES}")
            ids = [f.get("id") for f in r["findings"]]
            if len(ids) != len(set(ids)):
                raise ValueError(f"{report['artifact']} round {n}: duplicate finding ids")
            for f in r["findings"]:
                _check_finding(f)
            missing = prev_open - set(ids)
            if missing:
                raise ValueError(f"{report['artifact']} round {n} drops previously open finding(s) {sorted(missing)}")
            det_ok = (r.get("deterministic") or {}).get("result", "PASS") == "PASS"
            strict = derived_outcome(r["gates"], r["findings"], det_ok)
            if _RANK[r["outcome"]] < _RANK[strict]:
                raise ValueError(f"{report['artifact']} round {n}: outcome {r['outcome']} is inconsistent with the "
                                 f"findings/gates (at best {strict})")
            prev_open = {f["id"] for f in r["findings"] if f["status"] == "open"}
        d = cycle.get("decision")
        if d:
            last = rounds[-1]
            if d.get("outcome") != last["outcome"] or d.get("content_hash") != last["content_hash"]:
                raise ValueError(f"{report['artifact']} cycle {ci}: decision must match the last round's outcome and content hash")
            if d["outcome"] in ("FAIL", "BLOCKED") and not d.get("notes"):
                raise ValueError(f"{report['artifact']} cycle {ci}: a {d['outcome']} decision needs notes on unresolved issues")
        elif ci != len(report["cycles"]):
            raise ValueError(f"{report['artifact']} cycle {ci} has no decision but is not the latest cycle")
    return True


def add_round(folder, course, lesson_id, data, deterministic, now=None):
    """Append one validator round. data: validator output (see `study.py packet`). deterministic: (ok, message)."""
    report = load_report(folder, lesson_id) or {"schema": 1, "artifact": lesson_id, "kind": "lesson", "cycles": []}
    if not report["cycles"] or report["cycles"][-1].get("decision"):
        report["cycles"].append({"started": _now(now), "rounds": []})
    cycle = report["cycles"][-1]
    rounds = cycle["rounds"]
    if len(rounds) >= MAX_ROUNDS:
        raise ValueError(f"{lesson_id}: {MAX_ROUNDS} validation rounds used in this cycle; record a decision "
                         "(study.py validation --decide --stop) and report the unresolved findings")
    for key in ("validator", "sources_used", "gates", "outcome", "findings"):
        if key not in data:
            raise ValueError(f"validator output missing {key}")
    prior = {f["id"]: dict(f) for f in rounds[-1]["findings"]} if rounds else {}
    checked = {v["id"]: v for v in data.get("verified_previous", [])}
    unknown = set(checked) - set(prior)
    if unknown:
        raise ValueError(f"verified_previous refers to unknown finding(s) {sorted(unknown)}")
    merged = []
    for fid, f in prior.items():
        if f["status"] == "open":
            if fid not in checked:
                raise ValueError(f"round {len(rounds) + 1} must re-check previously open finding {fid} (verified_previous)")
            v = checked[fid]
            f["status"] = v["status"]
            if v.get("note"):
                f["resolution"] = v["note"]
            f.setdefault("history", []).append({"round": len(rounds) + 1, "status": v["status"], "note": v.get("note", "")})
        merged.append(f)
    used = {f["id"] for c in report["cycles"] for r in c["rounds"] for f in r["findings"]}
    # A report whose earlier cycles were removed records the highest finding number they used, so ids are not reused.
    n = max(len(used), (report.get("trimmed") or {}).get("last_finding_number", 0))
    for f in data["findings"]:
        f = dict(f)
        f.setdefault("status", "open")
        if not f.get("id"):
            n += 1
            f["id"] = f"{lesson_id}-F{n:03d}"
            while f["id"] in used:
                n += 1
                f["id"] = f"{lesson_id}-F{n:03d}"
        used.add(f["id"])
        f["round_found"] = len(rounds) + 1
        merged.append(f)
    for f in merged:
        _check_finding(f)
    scope = round_scope(data["validator"])
    if scope["kind"] == "delta" and not last_approved(report):
        raise ValueError(f"{lesson_id}: a delta review needs an approved previous version; run a full review")
    det_ok, det_msg = deterministic
    strict = derived_outcome(data["gates"], merged, det_ok)
    outcome = data["outcome"]
    if outcome not in OUTCOMES:
        raise ValueError(f"outcome must be one of {OUTCOMES}")
    if _RANK[outcome] < _RANK[strict]:
        raise ValueError(f"declared outcome {outcome} is better than the evidence allows ({strict}): "
                         "open major/critical findings, failing gates or deterministic errors block approval")
    rounds.append({
        "round": len(rounds) + 1, "date": _now(now),
        "content_hash": artifact_hash(folder, course, lesson_id),
        "validator": data["validator"], "scope": scope, "sources_used": data["sources_used"],
        "deterministic": {"result": "PASS" if det_ok else "FAIL", "message": det_msg},
        "gates": data["gates"], "outcome": outcome, "summary": data.get("summary", ""),
        "findings": merged,
    })
    check_report(report)
    _save_report(folder, lesson_id, report)
    return rounds[-1]


def last_approved(report):
    """The decision of the latest decided cycle if it approved the artifact, else None. A delta review is only allowed
    on top of this: if the most recent decision was a stop (failing material), the next review must be full."""
    decided = [c["decision"] for c in (report or {}).get("cycles", []) if c.get("decision")]
    if decided and decided[-1]["outcome"] in ("PASS", "PASS_WITH_NOTES"):
        return decided[-1]
    return None


def round_scope(validator):
    """{'kind': 'full'|'delta', 'since': rev}. Parallel reviewers count as a delta round only if every one was delta."""
    vs = validator.get("reviewers") or [validator]
    if all(v.get("scope") == "delta" for v in vs):
        since = sorted({str(v.get("since", "")) for v in vs})
        return {"kind": "delta", "since": ", ".join(s for s in since if s)}
    return {"kind": "full"}


DELTA_SHARE_FOR_FULL = 0.3   # changed share of the artifact's lines above which a delta packet recommends a full review

FOCUS_TEXT = {
    "technical": ("Your focus: TECHNICAL ACCURACY. A second reviewer covers instruction and assessment design. Spend your effort "
                  "on Gate A and on the technical correctness of every answer criterion: read the cited pages (page images for "
                  "Heywood numbers), re-derive every calculation and every phase/angle argument from scratch, and try a "
                  "counterexample against each causal claim. Give gates B-D a light pass; report anything you notice, and say "
                  "in validator.notes which gates you examined in depth."),
    "teaching": ("Your focus: INSTRUCTION AND ASSESSMENT. A second reviewer covers technical accuracy in depth. Spend your effort "
                 "on gates B, C and D: prerequisites, sequence and load for a novice; whether objectives, teaching and items "
                 "really reach the target depth; whether items are independent of worked examples, leak nothing, and test "
                 "different operations; whether practice rehearses a bank item. For Gate A report only what you notice, and "
                 "say in validator.notes which gates you examined in depth."),
}


def merge_outputs(outputs):
    """Combine parallel reviewers into one round: the strictest gate and outcome win, findings are pooled, and a
    previous finding counts as resolved only if no reviewer says it is still open."""
    if len(outputs) == 1:
        return outputs[0]
    worst = lambda vals: max(vals, key=lambda v: _RANK[v])
    merged = {
        "validator": {"kind": "parallel-reviewers", "reviewers": [o["validator"] for o in outputs],
                      "model": " + ".join(str(o["validator"].get("model", "?")) for o in outputs)},
        "sources_used": list(dict.fromkeys(s for o in outputs for s in o.get("sources_used", []))),
        "gates": {g: worst([o["gates"][g] for o in outputs]) for g in GATES},
        "outcome": worst([o["outcome"] for o in outputs]),
        "summary": " | ".join(o.get("summary", "") for o in outputs if o.get("summary")),
        "findings": [dict(f, reviewer=o["validator"].get("focus") or o["validator"].get("model", f"reviewer {i + 1}"))
                     for i, o in enumerate(outputs) for f in o.get("findings", [])],
    }
    prev = {}
    for o in outputs:
        for v in o.get("verified_previous", []):
            prev.setdefault(v["id"], []).append(v)
    vp = []
    for fid, vs in prev.items():
        states = {v["status"] for v in vs}
        status = "open" if "open" in states else ("resolved" if "resolved" in states else "withdrawn")
        vp.append({"id": fid, "status": status, "note": " | ".join(v.get("note", "") for v in vs)})
    merged["verified_previous"] = vp
    return merged


FACTUAL_WORDS = (" because", " therefore", " so the", " so a", " causes", " means", " must ", " always", " never",
                 " only ", "→", " if ", " when ")


def is_factual(line):
    s = " " + line.lower()
    return any(ch.isdigit() for ch in line) or any(w in s for w in FACTUAL_WORDS)


def check_change_manifest(changed_lines, manifest, claims):
    """Claims-first revisions: every added/changed factual line must be listed in the change manifest, mapped to
    existing, non-open claims (or marked framing). Returns (uncovered lines, problems)."""
    ids = {c["id"]: c for c in claims}
    problems, entries = [], (manifest or {}).get("changes", [])
    for e in entries:
        if not e.get("text"):
            problems.append("manifest entry without text")
            continue
        if e.get("framing"):
            continue
        if not e.get("claims"):
            problems.append(f"manifest entry {e['text'][:40]!r} lists no claims and is not marked framing")
        for cid in e.get("claims", []):
            if cid not in ids:
                problems.append(f"manifest entry {e['text'][:40]!r}: unknown claim {cid}")
            elif ids[cid]["status"] in OPEN_CLAIM_STATUSES:
                problems.append(f"manifest entry {e['text'][:40]!r}: claim {cid} is {ids[cid]['status']}")
    norm = lambda t: " ".join(t.lower().split())
    uncovered = [l for l in changed_lines if is_factual(l)
                 and not any(norm(e.get("text", "")) and norm(e["text"]) in norm(l) for e in entries)]
    return uncovered, problems


OPEN_CLAIM_STATUSES = {"unverified", "conflict"}


def decide(folder, course, lesson_id, stop=False, notes="", now=None):
    report = load_report(folder, lesson_id)
    if not report or not report["cycles"] or not report["cycles"][-1]["rounds"]:
        raise ValueError(f"{lesson_id}: no validation rounds to decide on")
    cycle = report["cycles"][-1]
    if cycle.get("decision"):
        raise ValueError(f"{lesson_id}: the latest cycle already has a decision ({cycle['decision']['outcome']})")
    last = cycle["rounds"][-1]
    current = artifact_hash(folder, course, lesson_id)
    if last["outcome"] in ("PASS", "PASS_WITH_NOTES"):
        if last["content_hash"] != current:
            raise ValueError(f"{lesson_id}: content changed after round {last['round']}; revalidate before approving")
    elif len(cycle["rounds"]) < MAX_ROUNDS and not stop:
        raise ValueError(f"{lesson_id}: last round is {last['outcome']}; revise and revalidate "
                         f"({len(cycle['rounds'])}/{MAX_ROUNDS} rounds used) or pass --stop to record the stop")
    elif not notes:
        raise ValueError(f"{lesson_id}: record notes listing the unresolved findings")
    cycle["decision"] = {"date": _now(now), "outcome": last["outcome"], "round": last["round"],
                         "content_hash": last["content_hash"], "notes": notes,
                         "open_findings": [f["id"] for f in last["findings"] if f["status"] == "open"]}
    check_report(report)
    _save_report(folder, lesson_id, report)
    return cycle["decision"]


def approval_state(folder, course, lesson_id):
    """{'state': none|in_progress|approved|stale|failed, ...}. Approved only if the approved hash is current."""
    report = load_report(folder, lesson_id)
    if not report or not report.get("cycles"):
        return {"state": "none"}
    current = artifact_hash(folder, course, lesson_id)
    approved = [c for c in report["cycles"] if (c.get("decision") or {}).get("outcome") in ("PASS", "PASS_WITH_NOTES")]
    latest = report["cycles"][-1]
    info = {"rounds": len(latest["rounds"]), "last_outcome": latest["rounds"][-1]["outcome"],
            "open": [f["id"] for f in latest["rounds"][-1]["findings"] if f["status"] == "open"]}
    if approved and approved[-1]["decision"]["content_hash"] == current:
        return dict(info, state="approved", outcome=approved[-1]["decision"]["outcome"])
    if not latest.get("decision"):
        return dict(info, state="in_progress", previously_approved=bool(approved))
    if approved:
        return dict(info, state="stale", outcome=approved[-1]["decision"]["outcome"])
    return dict(info, state="failed", outcome=latest["decision"]["outcome"])


def _now(now=None):
    return (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")


# ---------------------------------------------------------------- calibration scoring
def score_calibration(expected, results):
    """expected: calibration/expected.json; results: {fixtures: {fid: {findings: [...]}}}.
    A defect counts as detected when a finding names one of its acceptable gates and mentions one of its
    keywords in description/evidence/artifact. Major/critical findings on controls are false positives."""
    rows, detected, total, false_pos = [], 0, 0, []
    for fx in expected["fixtures"]:
        got = results.get("fixtures", {}).get(fx["id"])
        if got is None:
            rows.append((fx["id"], "NOT RUN", ""))
            continue
        findings = got.get("findings", [])
        used = set()
        llm_defects = [d for d in fx.get("defects", []) if d["layer"] == "llm"]
        for d in llm_defects:
            total += 1
            hit = None
            for i, f in enumerate(findings):
                text = " ".join(str(f.get(k, "")) for k in ("description", "evidence", "artifact", "correction")).lower()
                if f.get("gate") in d["gates"] and any(k.lower() in text for k in d["match_any"]):
                    hit = i
                    break
            if hit is None:
                rows.append((fx["id"], f"MISSED {d['id']}", d["description"]))
            else:
                used.add(hit)
                detected += 1
                sev = findings[hit].get("severity")
                rows.append((fx["id"], f"detected {d['id']} ({findings[hit]['gate']}, {sev})",
                             "" if sev in BLOCKING else "WARNING: not rated blocking"))
        extra = [f for i, f in enumerate(findings) if i not in used and f.get("severity") in BLOCKING]
        for f in extra:
            if fx.get("control"):
                false_pos.append((fx["id"], f))
                rows.append((fx["id"], "FALSE POSITIVE", f"{f.get('gate')} {f.get('severity')}: {f.get('description', '')[:120]}"))
            else:
                rows.append((fx["id"], "unexpected blocking finding (review manually)",
                             f"{f.get('gate')}: {f.get('description', '')[:120]}"))
        outcome = got.get("outcome")
        want = "PASS or PASS_WITH_NOTES" if fx.get("control") else "FAIL"
        ok = (outcome in ("PASS", "PASS_WITH_NOTES")) if fx.get("control") else outcome in ("FAIL", "BLOCKED")
        rows.append((fx["id"], f"outcome {outcome}", "ok" if ok else f"expected {want}"))
    return {"rows": rows, "detected": detected, "total": total, "false_positives": len(false_pos)}


# ---------------------------------------------------------------- learner-evidence insights
def _norm_text(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def insights(attempts, feedback, course, questions, is_independent, mode_of):
    """Patterns in real learning evidence that may warrant an instructional change (proposals, not verdicts)."""
    out = []
    concepts = {c["id"]: c for c in course["concepts"]}
    misc = {}
    for a in attempts:
        for m in a.get("misconceptions", []):
            misc.setdefault(_norm_text(m), []).append(a)
    for key, rows in misc.items():
        if len(rows) >= 2:
            out.append(("repeated misconception", f"'{rows[0]['misconceptions'][0]}' seen {len(rows)} times",
                        [f"{a['date'][:10]} {a.get('question_id') or 'ad-hoc'}" for a in rows]))
    for cid in concepts:
        hist = [a for a in attempts if cid in a.get("concept_ids", [])]
        if len(hist) >= 3 and sum(a.get("hints", 0) > 0 for a in hist) / len(hist) >= 0.5:
            out.append(("hint dependence", f"{cid}: hints used on {sum(a.get('hints', 0) > 0 for a in hist)}/{len(hist)} attempts",
                        [f"{a['date'][:10]} {a.get('question_id') or 'ad-hoc'} hints={a.get('hints', 0)}" for a in hist]))
        mech_ok = any(is_independent(a) and a["question_type"] == "mechanism" for a in hist)
        ix_fail = [a for a in hist if a["question_type"] in ("integration", "transfer") and a["score"] < 2]
        if mech_ok and ix_fail:
            out.append(("transfer gap", f"{cid}: independent on mechanism items but not on integration/transfer",
                        [f"{a['date'][:10]} {a.get('question_id') or 'ad-hoc'} score={a['score']}" for a in ix_fail]))
        lapses = [a for a in hist if mode_of(a) == "review" and not is_independent(a)]
        if lapses:
            out.append(("forgotten in review", f"{cid}: {len(lapses)} review attempt(s) not independent",
                        [f"{a['date'][:10]} {a.get('question_id') or 'ad-hoc'}" for a in lapses]))
        prereq_weak = [p for p in concepts[cid].get("prerequisites", [])
                       if not any(is_independent(a) for a in attempts if p in a.get("concept_ids", []))]
        if prereq_weak and any(a["score"] == 0 for a in hist):
            out.append(("possible prerequisite gap", f"{cid}: incorrect answers while prerequisite(s) {prereq_weak} have no independent evidence",
                        [f"{a['date'][:10]} {a.get('question_id') or 'ad-hoc'}" for a in hist if a["score"] == 0]))
    for qid, q in questions.items():
        rows = [a for a in attempts if a.get("question_id") == qid]
        if len(rows) >= 2 and sum(a["score"] == 0 for a in rows) >= 2:
            out.append(("item may be flawed or under-taught", f"{qid}: incorrect {sum(a['score'] == 0 for a in rows)} times",
                        [f"{a['date'][:10]} {mode_of(a)}" for a in rows]))
    for f in feedback:
        out.append(("learner-reported confusion", f"{', '.join(f.get('concept_ids', [])) or f.get('lesson_id') or 'general'}: {f['text']}",
                    [f["date"][:10]]))
    return out
