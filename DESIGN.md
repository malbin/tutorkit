# Design decisions: LLM-paired, subject-agnostic learning

## North star
The goal is demonstrated ability to *explain, predict, discriminate, and troubleshoot* outside the exact example used in teaching. Do not optimize for page count, model output volume, quiz throughput or score aesthetics.

## Responsibilities (conceptual roles, not separate running agents)
| Role | Artifacts | Invoked by |
|---|---|---|
| Curriculum design | `curriculum.json` (objectives, concept prerequisite graph, lesson sequence), assessment blueprints | `/plan` |
| Content review | audit tables, the `reviews` log per lesson | `/audit`, ideally run in a fresh context such as a subagent |
| Tutoring | live session behaviour per `METHOD.md` | `/teach`, `/assess`, `/debrief` |
| State management | `state/attempts.jsonl`, `state/learner.md`, `state/journal/` (local only, not in git; `study.py backup` copies them), `tools/study.py` | all of the above, via the CLI |

Independent review is used when a module is created or substantially changed. Agreement between LLMs is not validation. Curriculum status (`draft_outline` → `review_candidate` → `reviewed`) is never inferred from learner evidence, and learner evidence is never inferred from curriculum status. `reviewed` is reserved for a review by a qualified human or a cited authoritative check of every substantive claim.

## Architecture
- **Content** lives in `courses/<domain>/`: `curriculum.json` holds modules, concepts with prerequisites, and lessons with `objectives[{id, text, concept_ids}]` and `reviews[]`. Lessons are in `lessons/*.md`. Banks are in `assessments/*.json`, and each item has `type`, `difficulty` 1–3, `concept_ids`, `objective_ids`, `prompt`, `answer_criteria` and `common_misconceptions`.
- **Validation** (`study.py validate`) checks:
  - unique IDs and an acyclic concept graph and lesson graph;
  - every concept's prerequisites are taught in the lesson or in its prerequisite lessons;
  - for teachable lessons: every objective is referenced in the lesson file and covered by at least one item, every lesson concept is covered, and items reference valid objectives;
  - the class mix: unit + mechanism + integration/transfer;
  - attempts-log integrity.
- **Evidence** is an append-only JSONL log. Each line records one learner-confirmed attempt:
  - `schema`, `date`, `domain`, `lesson_id`, `question_id` (null for ad-hoc), `source` (`bank`/`adhoc`);
  - `question_type`, `concept_ids`, `mode` (`diagnostic`/`practice`/`assess`/`review`);
  - `score` 0–2, `hints`, `confidence` (null unless the learner gave one);
  - `asked`, `criteria`, `response`, `misconceptions[]`, `note`, `learner_confirmed`.
  
  Schema-1 lines, which have no `mode`, are read as `assess`. Errors are data for remediation, not a grade on the learner.
- **Learner data stays local:** `state/` and `notes/` are git-ignored, so the repository can be shared without anyone's answers, profile or journal. The learner-facing commands create them on first use (`templates/learner.md` becomes the starting profile). `study.py backup` copies them to a folder set in `state/backup.json`; it never deletes at the destination and refuses, unless `--force`, when the local attempts log is empty or shorter than the backup's.
- **Derived state** is never stored: per-concept level, lapse flag and next review date are recomputed from the log, so the log alone is the source of truth and is portable.
- **Instructional behaviour:** `METHOD.md` is provider-neutral. The skills in `.claude/skills/` are thin Claude Code entry points to it.
- **Vendored upstream:** `vendor/janestreet-socratic-tutor/` is kept verbatim with its license and commit hash. It sits outside `.claude/skills/` so it cannot trigger as a competing skill. METHOD.md §10 records every difference.
- **Sources:** the tracked `courses/<domain>/sources/catalog.json` lists each source's role (engine-specific > theory > practice > physics), license, origin and file hashes. `sources/README.md` says how a reviewer must use them. The files sit in the git-ignored `sources/files/`, so copyrighted books stay local. `claims/<lesson>.json` records each substantive claim with a status (verified / reasoning / defers-to-manual / unverified / conflict) and citations by source id and page. `validate` checks that every citation points to a catalogued source with a location, and refuses `reviewed` status while any claim is still open.
- **Tooling** is standard-library Python. It never calls an LLM and never grades open responses.

## Curriculum spines (external curricula as backbone)
A course may adopt one or more **spines** (`courses/<d>/spine/<id>.json`). A spine can be a website, a textbook, a syllabus or a hand-written outline (`kind`). It gives the *topical structure and introductory framing*, never technical authority.
- **Inventory:** each unit has a stable `id`, `seq`, canonical `title` and `url`, `sections`, `activities` and an own-words `outcome_summary`. Each unit is `access`-checked (inaccessible units must record the limitation) and has a `disposition` (mapped / planned / not_adopted, the latter two with a rationale).
- **Mapping:** modules (= internal units) and lessons carry `spine_refs`. One source unit may expand into several lessons, and supplemental modules (no spine ref) must say why they exist.
- **Deviations:** every reorder, split, merge, expansion, supplement or replacement is a `deviations[]` entry with a rationale. `validate` refuses unexplained ones: a split without `expand`/`split`, a lesson merging units without `merge`, or module order that contradicts source order without `reorder`.
- **Change detection without constant access:** a `headings-v1` fingerprint per unit (sha256 of normalized h1–h3 text). `study.py spine --check` re-fetches and reports unchanged / CHANGED / unreachable. A change triggers human review of the mapped lessons, never automatic edits.
- **Copyright:** only titles, headings, counts and own-words summaries are stored; per-unit analyses (`spine/U03-*.md`) paraphrase.

## Depth profiles (D0–D4)
`depth-profiles.json` (subject-agnostic) defines, per level:
- capabilities;
- the minimum item class per objective;
- required item classes per lesson;
- the number of distinct depth-level *demands* (cognitive operations such as explain, quantify, predict-change, tradeoff, diagnose, evaluate-claim);
- required lesson sections;
- the expected instruction and worked-example style;
- the `applied` rule.

Courses set `target_depth` (engine-mechanics: D2). Lessons and concepts may override it with a `depth_rationale`.

`validate` enforces:
- core objectives at the target;
- foundation objectives (taught prerequisites) allowed below it;
- every objective covered by an item rated at its depth and class;
- an item's depth no greater than its deepest demand;
- the required sections and the lesson-level class and demand mix.

So raising a target **changes requirements, not length**: a D2 lesson fails D3 until it has D3 sections and items. The repo's D1 variant of L03 (`spine/U03-L03-D1-variant.json`) passes D1 and fails D2 in the tests.

Depth, proficiency and scaffolding are tracked separately (METHOD §11):
- target depth is curriculum;
- the level is computed *at* the target from items rated at or above it (D1 evidence never establishes D2), and `applied@` keeps earlier achievements visible after a target change;
- scaffolding is a heuristic from recent hints and modes.

## Crosswalk and versioned evidence
Each objective has an id, a `version`, its unit and lesson (from structure), `requires` (objective prerequisites, acyclic, reachable through prerequisite lessons), concept prerequisites, `depth`, `role`, its observable competency (`text`), `taught_in` (lesson headings, checked), `references` (claim ids, checked), assessments (from the bank) and advancement (the profile rule unless overridden).

`study.py crosswalk` prints spine unit → module → lesson → objective → sections → items → evidence.

Attempt-log schema 3 records the question version, item depth and demands, and objective refs `{id, version, depth, hash}`. `validate` rejects evidence whose objective changed without a version bump. Old versions live in the objective's `history`, so historical evidence keeps its meaning across depth changes.

## Validation loop (Generate → Validate → Revise → Revalidate → Approve)
Roles:
- **generator:** the author or reviser;
- **validator:** a fresh-context subagent that sees only `study.py packet`: the artifact, objectives and depth, profile, prerequisites, sources, gate criteria, and open findings from the last round, but not the generator's rationale;
- **orchestrator:** the `/validate` skill, which runs the tools, applies targeted fixes, stops the loop and records the decision.

Gates:
- A: technical accuracy;
- B: instructional quality;
- C: depth and objective alignment;
- D: assessment validity.

**Generator discipline:** claims first (no factual sentence without a ledger claim), a counterexample and overlap self-check before every round, and a change manifest for every revision (`validation/<id>.changes.json`, checked by `study.py changes` against git). The manifest goes into the next packet so reviewers verify the mapping. These were added after round-1 data showed that most new majors in rounds 2–3 had been introduced by the generator's own fixes.

**Two reviewers per round:** a technical reviewer (Opus, high effort; xhigh on final or safety-critical rounds) and a teaching/assessment reviewer (Opus, medium effort) work in parallel from focused packets (`packet --focus`). Their outputs merge into one round, strictest wins. Defaults change only on calibration evidence. **Delta reviews** cut the cost of revising approved material: `packet --delta [REV]` scopes the reviewers to the diff since the approved version (the tool checks that REV hashes to the current approval), the new or changed claims, the change manifest and the leftover findings. Layout-only revisions get the teaching reviewer alone; any factual change keeps both. A delta round is recorded with `scope: delta`; it is a cost measure, not a stronger check, and is refused when the latest decision was not an approval. An artifact whose id changed (for example lessons renumbered to study order) records it in its validation report, `"renamed": [{"from": <old id>, "last_rev": <last commit that used it>}]`; at that commit and before it, the hash check, `changes` and the delta diff read the artifact under its old id, so it is compared with its own approved content and not with the file that holds its old name.

**Reports** (`courses/<d>/validation/<lesson>.json`, checked by `validate`):
- **Structure:** cycles of at most 3 rounds.
- **Round contents:** each round records the date, the content hash (lesson file, curriculum entry without status/reviews, bank, claims ledger), the validator identity, the sources used, the deterministic result, gate outcomes and findings. A finding has a stable id, gate, severity, artifact, description, evidence, correction, status and history.
- **Rules enforced:**
  - a round may not drop a previously open finding;
  - an outcome may not be better than the open findings and gates allow;
  - major or critical findings cannot be "accepted";
  - a 4th round is refused;
  - a decision must match the last round.
- **Approval:** a PASS or PASS_WITH_NOTES decision whose hash matches the current content. Editing approved content makes it `stale`. A `reviewed` lesson must have a current approval, so approved material cannot be silently replaced by an unvalidated revision. Revalidation opens a new cycle, and git keeps the prior versions.

## Glossary
Each course keeps a verified glossary (`courses/<d>/glossary.json`): the standard terms the learner needs to read the service manual and talk to mechanics, each with a plain definition, other names, wording to avoid, and source citations (`needs-source` until one is found). It is validated as its own artifact (`GLOSSARY`), so approved terms are reused by every lesson, figure and quiz item without being re-verified, and only new or changed entries need a (delta) review. `validate` warns about avoided wording, defined terms missing from the glossary, and text diagrams; lesson packets list the glossary entries a lesson uses; lesson pages show each term's definition on hover or tap.

## Lesson pages, figures and the resume point
- **Pages** are generated by `tools/build_site.py`: the lesson Markdown is embedded unchanged and rendered in the browser, so a page can never drift from the validated text. No learner state is included. The output is a plain static site for any web server: by default `site/<domain>/` (git-ignored); `--out DIR` writes the course's pages straight into DIR.
- **Interactive figures** live in `courses/<d>/visuals/`.
  - They are registered in `figures.json` as one **figure set per lesson**, with placement by lesson heading.
  - A figure set is its own validation artifact: it has its own report, claims ledger (`artifact_id`) and content hash, and a figure-specific packet whose gates cover geometry, labels and captions, teaching value in place, and not giving away bank answers.
  - Placing or editing figures therefore never invalidates the lesson text, and the lesson never invalidates its figures.
- **Resume point:** `state/position.json` records lesson, section, next step and the update time per course. Tutors save it at breaks (with the learner's OK) and read it at the start, so any session or model can pick up. Each page section offers a copyable prompt carrying the same information for tutors outside the repo; a tutor without file access lists proposed records for the learner to run.

## Validator calibration
`courses/<d>/calibration/`:
- deliberately flawed fixtures plus controls, with seeded defects in `expected.json`;
- the deterministic layer runs in tests;
- the LLM layer is run blind (neutral copies, one fixture per validator) and scored from stored results with `calibrate --results`.

Results and their limits are recorded in the calibration README. Effectiveness is claimed only for what was run.

## Learner-outcome feedback loop
`study.py insights` reads the attempts log and `state/feedback.jsonl` (learner-reported confusion, `study.py feedback`). It reports:
- repeated misconceptions;
- hint dependence;
- transfer gaps;
- review lapses;
- possible prerequisite gaps;
- items failed repeatedly;
- learner-reported confusion.

These are signals for an improvement proposal (`templates/improvement-proposal.md`), never proof of defective material. A substantial revision goes back through the validation gates before it replaces approved content.

## Proficiency model
The model is descriptive and evidence-derived (thresholds in METHOD.md §6):
`unseen → attempted → recognition → developing → applied → retained`, plus a lapse cap. It maps approximately onto Jane Street's 0–5 scale. Level 5 is reported only with cited evidence and is not computed. There is no single scalar and no percentage. Per-class evidence counts (unit, mechanism, integration, transfer) are shown alongside each level, so "strong on definitions, weak on transfer" stays visible.

Why these thresholds: "applied" requires two *different* independent mechanism-or-higher items, one of them integration or transfer, and one not scaffolded. This follows the upstream "2+ independent checks, one unprompted" rule while preserving our item classes. Repeating the same item, or getting it right only right after scaffolding, does not count. The 7-day retention gap and the 1/3/7/14/30/60-day review ladder are heuristics to revisit once real data exists.

## Lesson construction and adaptation
See `/plan` for the required lesson sections and METHOD.md for mode switching, scaffold fading, and adaptation to struggle or ease. Lessons follow one concept, one worked example, then progressively harder exercises, rather than long lectures.

## Scope
### Implemented
- Spines, depth profiles, crosswalk, versioned evidence, validation reports with bounded rounds, calibration fixtures, learner-outcome insights. The reference unit is spine unit 03 (`spine/U03-inside-the-cylinder.md`: L02, L03, L04).
- The `engine-mechanics` course: lessons L01-L08, a figure set for each, and the glossary, all approved through the validation loop; static lesson and practice pages (`tools/build_site.py`).
- Claude Code, or any file-capable LLM, reads METHOD.md and the skills; a chat app without file access follows `TUTOR.md`. The tutor scores against the item's criteria and records only answers the learner actually gave (METHOD.md §5); deterministic Python validates and schedules.

### Later, only if friction justifies it
- Anki export for isolated facts, or better scheduling such as FSRS.
- Reviewer-checked auto-generated item variants.
- Multi-user support.

None of this is built: there is no server-side web app, database, flashcard clone or agent framework.

## Guardrails
- The domain-specific service manual outranks general text for torque specs, clearances and assembly instructions. Never invent them.
- Never merge student observations with inferred explanations without labelling which is which.
- Record misconception notes only when a specific answer backs them, and update `learner.md` only with learner approval.
- Assume LLM feedback can be wrong. Preserve the rubric, the raw evidence, confidence and hint usage.
- During a genuine assessment, ask the learner to explain before giving the answer.
