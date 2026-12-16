# English review pilot: Lesson 1 (December 2026)

A short record of the trial that produced the English review stage (`.claude/skills/english-review/SKILL.md`, prompts in `templates/english-review/`). Worked examples from it are in `english-review-examples.md`.

## What was run

All on `lessons/L01.md`, read-only; nothing in the lesson was changed.

- A question writer read the original lesson and wrote, per passage, the questions a learner should be able to answer from that passage alone, and listed passages where it found no point.
- A cold reader answered those questions from the original passages, and other cold readers answered them from rewritten passages, each seeing one version only.
- Editors proposed rewrites of individual passages. The brief went through several versions; each fixed a failure seen in the version before (the rules and the failures behind them are in the brief and the examples file). The last two versions were run side by side: one with the skilled-teacher framing at the top of the brief, one without.
- A fact checker read the whole lesson and classed every difference between each rewrite and its original.
- A blind judge ranked unlabelled, shuffled versions of each passage: the original and the rewrites.

Models: editor Opus, medium effort; question writer, fact check and cold readers Sonnet, medium or low effort; blind judge Opus, medium effort.

## Results (measured on one lesson)

- In the blind three-way comparison (original, framed editor, unframed editor), the framed editor ranked first or equal first on 7 of its 8 passages, the unframed editor on 2. The original came last on 8 of 9 passages.
- The fact check then failed 2 of the framed editor's 8 rewrites (a standing fact turned conditional; a symmetric statement made one-sided) and 0 of the unframed editor's 7.
- So the framing stays, and the checks are not optional: the editor whose text read best was also the one that bent facts.
- Run afterwards over the pilot's editor reports, `tools/english_review.py check` (written after the pilot) refuses the rewrite of the "Interference." paragraph that grew from 117 to 139 words and four other over-budget rewrites from the same brief version, and three rewrites with line citations in their text from the next. It finds nothing in the first report or the last two. The budget allowance it uses (5 words for a split sentence) was chosen after seeing these reports, so this is a consistency check, not a test.

## Gaps found in Lesson 1

Reasons or terms the lesson needs and gives nowhere. None was filled; they are for a writer working from the sources.

- What valve lash is for.
- Why engines have valve overlap.
- Why gear mesh alone does not time a gear-driven injection pump.
- "Intensifier", "common rail", "wet-liner", "port" and "liner" are used without explanation.
- What a cold-start aid is for.

## Limits

- One lesson.
- Every judge was a model. Nothing here measures an effect on a learner.
- No rewrite has been applied to any lesson yet; the full stage (questions, edit, three checks, one repair, apply) has not been run end to end.
