# Lesson build pipeline (template)

How to build a new lesson with coordinated agents: who does what, on which model and effort, and what each brief must contain. It is the setup that produced lessons L05 to L08 of the first course, with the changes that run taught us. The record of that run, with numbers, is in `courses/<domain>/plans/pipeline-retrospective-2026-12.md` of that course.

This is a working recipe, not a measured result. It comes from one run of four lessons. Nothing here was compared against an alternative under controlled conditions.

The validation rules themselves (packets, rounds, gates, approval) are in `.claude/skills/validate/SKILL.md` and METHOD.md. This page only covers how to staff and order the work.

## Roles

One coordinating session runs the whole thing. It writes briefs, generates review packets, records rounds, approves, merges, pushes and publishes. It does not write lesson content, and it never passes its own opinion of the material to a reviewer.

Every other stage is a separate agent with a fresh context.

## Stages

| # | Stage | Model, effort | Where | Output |
|---|---|---|---|---|
| 1 | Plan a module (2 lessons) | Opus, high | main checkout, read-only on lessons | blueprints `plans/<lesson>.md`, concepts, order from the source texts |
| 2 | Write text, question bank first | Opus, high | own worktree, merged from the previous lesson's branch | lesson, bank, claims, glossary entries, curriculum block, figure specification |
| 2a | English review (`/english-review`) | editor Opus, medium; blind judge Opus, medium; question writer and fact check Sonnet, medium; cold readers Sonnet, low | read-only agents; the coordinator applies accepted rewrites in the lesson's worktree | rewrites that passed every check, applied; change manifest; gaps and dropped rewrites, reported |
| 3 | Build figures | Opus, high for drawings of mechanisms; Sonnet, high for charts and photo figures | the lesson's worktree | figure code, figure claims, figure tests |
| 3a | Lay out the lesson page (`/lesson-page`) | Opus, medium; one agent per lesson | the lesson's worktree; edits only `courses/<domain>/pages/<id>.html` | the hand-laid page, passing `tools/lesson_page.py check`; deviations with reasons; screenshots at 1440px and 390px; problems for others |
| 3a | Lay out the lesson page (`/lesson-page`) | Opus, medium; one agent per lesson | the lesson's worktree; edits only `courses/<domain>/pages/<id>.html` | the hand-laid page, passing `tools/lesson_page.py check`; deviations with reasons; screenshots at 1440px and 390px; problems for others |
| 4 | Pre-review pass | Opus, medium | the lesson's worktree | fixes; a list of doubts for reviewers |
| 5 | Review round 1 | Opus, high; three reviewers | read-only | one report per packet |
| 6 | Fix | Opus, high; one agent for text and figures | the lesson's worktree | fixes, change manifests |
| 7 | Review round 2 | Opus, medium for a focus that passed round 1, high for one that failed | read-only | reports |
| 8 | Narrow fix | Opus, medium | the lesson's worktree | a numbered list of changes, each ticked |
| 9 | Review round 3 (last) | Opus, medium; two reviewers, each doing both focuses for one target | read-only | reports |
| 10 | Approve, merge, test, push, publish | coordinator | main checkout | |
| 11 | Touch-up after approval, if round 3 left small findings | Opus, medium, then one reviewer | own worktree | a new delta cycle |

Stage 3a runs once the figures exist and before stage 4, so the pre-review pass reads the page as learners will. A later change to the lesson's words makes the page check fail and name the sentence; the page is then brought back in line (skill, "Later changes"). Its size is a choice, not a measurement.

Stage 3a runs once the figures exist and before stage 4, so the pre-review pass reads the page as learners will. A later change to the lesson's words makes the page check fail and name the sentence; the page is then brought back in line (skill, "Later changes"). Its size is a choice, not a measurement.

Stage 2a runs after stage 2 and may run alongside stage 3, since it touches only the lesson text and never figure captions; its rewrites must be applied before stage 4 starts. Run it again whenever a lesson's prose is substantially rewritten, including on an approved lesson (the approval then goes stale and the applied rewrites go to review as wording changes). The 2a sizes were used in a pilot on one lesson (`courses/<domain>/plans/english-review-pilot.md` of the first course); which Sonnet roles get low effort is a choice, not a measurement.

Overlap the lessons: start stage 2 of the next lesson while the previous one is in stage 7. Lessons share the glossary and curriculum files, so the next author's worktree first merges the previous lesson's branch.

The three round 1 reviewers are: technical (lesson and glossary delta), teaching (lesson), figures (both focuses). Use two reviewers only when the lesson has few figures and few new terms.

Approve a target as soon as it passes (the glossary delta usually passes at round 2), and tell later fix agents not to touch it.

## What every brief must contain

For all agents:
- The worktree to use, the commit to start from, and exactly which files it may edit. Shared code is off limits unless named.
- "Stop and report" conditions: a merge conflict, a need to change shared code, a missing fact.
- Where the sources are (read-only, never copied or committed, render and delete), and the short-phrase quoting limit.
- What "done" means: validate passes, the full unit tests pass with the count reported, the built page was looked at in a browser at phone and desktop width.
- A numbered checklist to tick in the final report, for any agent on a cheaper model or lower effort. Without it, instructions get skipped.
- No pushes, no recorded review rounds or decisions. Only the coordinator does those.

For the text author (stage 2):
1. Write the question bank first.
2. The page builder makes reading stops only at fixed heading prefixes, plus "<prefix>, continued: …". Name them. Keep 300 to 800 words between stops.
3. Introduce each name in the section that pictures and uses it, figure before list. If the lesson needs two sittings, split them by subject.
4. For each mechanism, integration and transfer item, name the passage, worked example, caption or figure readout on the page that performs the same operation. If there is one, change the item. Report the result per item.
5. Every lettered part is one question that can be asked in one message. No prompt hints at the shape of its answer. Every item states the numbers it needs.
6. A table: every part of every objective against the criterion that makes it essential.
7. Numeric items are solved by script, with the arithmetic in the criteria.
8. State assumptions as assumptions and reasoning as reasoning. Keep the sources' qualifiers. Nothing about the learner's own equipment unless the repository records it.
9. The figure specification gives, for every drawing of a mechanism, a list of physical facts the drawing must satisfy (which way up, what touches what, which way each part moves, what is wider than what) and the source drawing to compare with. For anything that moves or is plotted, it gives the exact rule and says where a shape is only illustrative.
10. Curriculum fields for the lesson are the author's job. The glossary change manifest is the coordinator's.

For the English review (stage 2a), the coordinator follows `.claude/skills/english-review/SKILL.md`; each agent's brief is its prompt file in `templates/english-review/` plus:
- The lesson path, read-only, and an output path in a scratch folder outside the repository. The blind key goes in a folder the blind judge is not given.
- For the editor: the glossary, the course's examples file if one exists, and the leads (passages where the question writer found no point; questions the cold reader could only partly answer). Never the questions' expected answers.
- For the fact checker: only the fields `tools/english_review.py facts` writes. Never the editor's stated problem or reasoning.
- For the blind judge and cold readers: only the files the tool builds. A cold reader sees one version of a passage, never both.
- For a repair: the original passage, the rejected rewrite and its failures, and nothing else. One attempt.
- No agent fills a gap. Gaps go to the stage 4 brief as items to fix from the sources.

For the figure builder (stage 3):
- Order of work for each mechanism: write the physical facts down, write a test for each from the drawing's own coordinates, then draw.
- Test readouts across the whole range of every control, including wrap-around.
- A list of what must never be shown, taken from the bank.
- If the specification lacks a fact or a rule, stop and ask. Never invent a motion, a curve or a number.
- Verify each photograph's license, author and file hash at its source before export.

For the page layout (stage 3a), the agent follows `.claude/skills/lesson-page/SKILL.md`; its brief adds:
- The lesson, its figures and the bank are read-only. A sentence that only a change to the lesson would fix is reported, not edited.
- Read `design/lesson-pages.md` and `design/foundations.md` first; a departure from a default carries a `data-why` reason.
- Done means `python3 tools/lesson_page.py check <id>` reports no failures, and the page was read in a browser at both widths, in light and dark.

For the page layout (stage 3a), the agent follows `.claude/skills/lesson-page/SKILL.md`; its brief adds:
- The lesson, its figures and the bank are read-only. A sentence that only a change to the lesson would fix is reported, not edited.
- Read `design/lesson-pages.md` and `design/foundations.md` first; a departure from a default carries a `data-why` reason.
- Done means `python3 tools/lesson_page.py check <id>` reports no failures, and the page was read in a browser at both widths, in light and dark.

For the pre-review pass (stage 4):
- Look at the rendered page. The text author usually has not.
- Compare every mechanism drawing by eye with the source's own drawing. Do not trust the tests for this.
- Solve every bank item before reading its criteria.
- Repeat step 4 of the author's list (same-operation check) as an outsider.
- Open the page images behind claims marked verified.
- Fill the gaps the English review reported, from the sources, claims first; or list a gap as a doubt for reviewers if no source covers it.
- Regenerate the glossary change manifest.

For reviewers:
- The packet, a short practical notes file (paths, commands, what was already run, what is known and deliberately left open), and nothing about what the coordinator thinks.
- Solve bank items from the prompts before reading criteria.
- For figures: judge mechanics from the rendered drawing, not from the code's attributes or the set's tests.
- From round 2 on: do not take a fix on trust.

For fix agents (stages 6 and 8):
- When you change one thing, list every neighbouring thing that states the same fact (lesson sentence, tutor note, criterion, coverage list, claim, figure text, test) and make them agree.
- After any change to the bank, re-make the objective-coverage table.
- Write the change manifests so the changes check reports every factual change mapped.
- For the narrow fix before the last round: exactly the listed changes and nothing else.

## Rules of thumb from the run

- Building is the cheap part. Reviews and the fixes they trigger were about 80 to 85 percent of the tokens. The way to save is fewer or smaller review rounds, which means better briefs and the pre-review pass.
- Round 2 found no serious problems in any lesson. It found side effects of round 1 fixes. A careful fix brief matters more than a heavy round 2.
- A fresh teaching reviewer found question-bank design problems every time, even after the author and the pre-review pass applied a written rule against them. Do not skip that reviewer.
- A drawing of a mechanism with no test of its physical facts can be wrong in the most basic way while every test passes.
- An animation whose physical model no source gives is the most expensive thing a lesson can contain. Have the text author specify the model, or leave the animation out.
- One fix agent for text and figures is simpler than two in parallel plus a pass to reconcile them. Split only when the figure redraw is large.
- Facts the learner states in conversation must be written into the repository before a brief relies on them.
- Changes to shared code (page builder, shared figure code) are their own job with their own review, and reviewers must then look at other lessons' pages too.
- Small leftovers after the last round go into one touch-up with one reviewer. That works well.
