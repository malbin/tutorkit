---
name: english-review
description: Automatic clear, concise English review of a lesson's text, with independent fact, blind and cold-reader checks on every proposed rewrite; applies only rewrites that pass, reports only failures and gaps. Runs as a stage of the lesson pipeline without stopping to ask.
---

## Usage
`/english-review <domain> <lesson-id>`. It is a stage of `templates/lesson-pipeline.md` (after the text is written, before the pre-review pass and the technical and teaching reviews), and it also applies whenever a lesson's prose is substantially rewritten. Nobody needs to invoke it by hand; this file exists so the stage's agents have their instructions and so it can be run over an existing lesson.

**Goal:** clear, concise English. Clarity first: the reader gets what each passage is for. Then nothing is said twice.

Roles: **coordinator** (you: runs the tools, starts the agents, passes each agent only what is listed below, applies accepted rewrites, writes the change manifest, reports), **editor**, **question writer**, **fact checker**, **blind judge**, **cold readers**. Every agent is a fresh context. The coordinator never passes its own opinion of a rewrite, or the editor's reasoning, to a checker.

It runs without stopping to ask. The person is told only of failures: rewrites dropped after their repair attempt, and gaps.

**Scope: learner-visible text only.** The review exists to improve what the learner reads. Agents read the whole lesson for context, but write questions and rewrites only for lines the learner page shows. Sections and notes that the page leaves out (for the tutor, the reviewers or the authors) are not reviewed. Which lines those are is decided by the page builder's own rule: `python3 tools/english_review.py scope <lesson>` prints the visible line ranges, and the coordinator gives them to the question writer and the editor. `check` fails a rewrite of a passage the page does not show, and `cold` leaves such passages out and says how many.

## Inputs
- the lesson file `courses/<d>/lessons/<id>.md`, read-only for every agent;
- the course glossary;
- the course's examples file `courses/<d>/plans/english-review-examples.md`, if one exists (editor only);
- the prompts in `templates/english-review/`.

Working files go in a scratch folder outside the repository, one per run, with the blind key in a separate folder the blind judge is not given. Nothing from the scratch folder is committed.

## Agents: what each sees, what it must not see

| Step | Agent | Prompt | Sees | Must not see | Model, effort |
|---|---|---|---|---|---|
| 1 | Question writer | `question-writer.md` | the lesson and the learner-visible line ranges from `english_review.py scope` | anything from the editor | Sonnet, medium |
| 2 | Cold reader, originals | `cold-reader.md` | the file from `english_review.py cold` (original passages and questions) | the answers the question writer wrote; any rewrite | Sonnet, low |
| 3 | Editor | `editor.md` | the lesson, the learner-visible line ranges from `english_review.py scope`, glossary, examples file, and leads: the question writer's `no_point` list and the questions the cold reader answered only `partly` or `could not` | the questions' expected answers | Opus, medium |
| 4a | Fact checker | `fact-check.md` | the lesson; per rewrite: line, original, rewrite, role, and the pointers `restated_from`, `repeated_at`, `loosened` | the editor's `problem`, `role_note`, faults and job | Sonnet, medium |
| 4b | Blind judge | `blind-judge.md` | the file from `english_review.py blind` (two unlabelled versions per passage) | the key, the lesson's other passages, any report | Opus, medium |
| 4c | Cold reader, rewrites | `cold-reader.md` | the file from `english_review.py cold --report` (rewrites only, with the same questions) | the originals, the other cold reader's answers | Sonnet, low |

These were the sizes used in the pilot (Sonnet was run at medium or low effort for the question writer, fact check and cold readers; which of those three gets low is a choice made here, not a measured result). Steps 4a, 4b and 4c run in parallel.

## Order of work
1. **Questions.** Run `python3 tools/english_review.py scope <lesson>` and keep its line ranges; they go to the question writer here and to the editor in step 2. Start the question writer on the lesson with those ranges. Then build the cold reader's file: `python3 tools/english_review.py cold <questions.json> <lesson> --out <cold-original.json>` (it refuses if a line number does not match the passage the question writer named, and leaves out, with a count, any passage the learner page does not show), and start the cold reader on it.
2. **Edit.** Start the editor with the leads from step 1 and the line ranges from `scope`. Then: `python3 tools/english_review.py check <lesson> <editor.json> --out <check.json>`. It flags rewrites whose original is not found exactly once, that carry a line citation, that break the word budget, or whose passage the learner page does not show. These count as failures in step 4; do not drop them silently.
3. **Checks.** For the rewrites in the editor's report:
   - fact check: `python3 tools/english_review.py facts <editor.json> --out <facts.json>` (the fields in the table only); give the checker the lesson and `facts.json`;
   - blind judge: `python3 tools/english_review.py blind <editor.json> --out <blind.json> --key <keydir>/key.json`; give the judge `blind.json` only;
   - cold reader on rewrites: `python3 tools/english_review.py cold <questions.json> <lesson> --report <editor.json> --out <cold-rewrite.json>`; a fresh cold reader, never the one from step 1.
4. **Decide.** `python3 tools/english_review.py decide --report <editor.json> --check <check.json> --factcheck <fc.json> --blind <blind-result.json> --key <key.json> --cold-original <cold-original-result.json> --cold-rewrite <cold-rewrite-result.json> --out <decisions-1.json>`.

   **Acceptance rule.** A rewrite is applied only if all of these hold:
   - it passes `check`;
   - the fact check passes: every difference is `same_passage_repeat`, `kept_elsewhere` or `restated` (a `fail` verdict, or any other class, fails it, whatever verdict the checker wrote);
   - the blind judge does not prefer the original (`equal` passes);
   - the cold reader does no worse on the rewrite than on the original, question by question, on the scale easy, had to reread, partly, could not (a missing answer counts as could not). A passage with no questions has nothing to compare.
5. **One repair attempt.** For each failed rewrite, start the editor again in repair mode (see the end of `editor.md`) with the original passage, its rejected rewrite and the failures from `decisions-1.json`, and nothing else. Run `check` and all three checks again on the repaired rewrites, each by a fresh agent, reusing the cold reader's answers on the originals, and decide into `decisions-2.json`. A rewrite that fails again is dropped and the original text stays. There is no third attempt. An editor that answers `leave` drops the rewrite.
6. **Apply.** `python3 tools/english_review.py apply <lesson> <decisions-1.json> <decisions-2.json>` (`--dry-run` first). The later file wins for a line. It replaces exact text only, refuses if any original is not found exactly once or two overlap, and then changes nothing.
7. **Record.** Write `courses/<d>/validation/<id>.changes.json` with one entry per applied rewrite (a distinctive excerpt of the new text and a `why` naming it as an English review change). `decide` marks each result `framing` or `factual`: a rewrite that brought in a fact restated from elsewhere now asserts something that line did not assert before, so it is factual and its entry lists the claims that back the source line; every other entry is `"framing": true`. Run `python3 tools/study.py changes --domain <d> --lesson <id>` and `python3 tools/study.py validate --domain <d>`; both must pass. Commit the lesson and manifest together.
8. **Review.** The applied rewrites go on to the normal lesson review as wording changes (`/validate`). For a lesson that was already approved, its approval is now stale: a manifest with only framing entries needs the teaching reviewer only; any factual entry needs both reviewers.

## Gaps
A gap is a reason or a term the lesson needs at some spot and gives nowhere. The editor never fills a gap, and neither does the coordinator: a reason supplied from general knowledge has not been checked against the course's sources. Gaps go to a writer working from the sources (in the pipeline, the pre-review pass; otherwise the next revision of the lesson), and they are reported.

## Report
Tell the person only:
- rewrites dropped after their repair attempt: the line, the first words, and the failure in one sentence each;
- gaps: the line and what is missing;
- if anything refused to run (a tool error, an agent that did not return its file), what and where.

Say nothing about the rewrites that were applied; they are visible in the commit and the manifest.

## Limits
- Measured on one lesson. In a blind three-way comparison on that lesson, the editor with the teacher framing at the top of `editor.md` ranked first or equal first on 7 of its 8 passages and an editor without it on 2; the original came last on 8 of 9. The fact check then failed 2 of the framed editor's 8 rewrites and 0 of the unframed editor's 7. That is why the framing stays and why the checks are not optional.
- Every judge is a model. Agreement between models is not a measured effect on learners.
- The cold reader grades its own effort; nobody checks its answers against the question writer's expected answers. A rewrite that leads the reader to a confident wrong answer would not be caught by this check, only by the fact check.
