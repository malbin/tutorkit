# Instructional improvement proposal: <short title>

Save as `courses/<domain>/proposals/YYYY-MM-DD-<slug>.md`. This comes from real learning outcomes (`python3 tools/study.py insights`), not from pre-publication review. Learner difficulty is a *signal*, not proof that the material is defective.

## Observed difficulty
<What happened, in one or two sentences.>

## Evidence
<Attempt dates, item ids, scores and hints, misconceptions recorded, learner-reported confusion (`state/feedback.jsonl`), review lapses. Quote the learner only with permission.>

## Possible causes (weigh each; see METHOD.md §12)
- Missing prerequisite:
- Inadequate explanation or representation:
- Misconception the lesson does not confront:
- Cognitive load (too many new ideas at once):
- Insufficient practice before assessment:
- Poorly constructed item (ambiguous, leaks, untaught requirement):
- Learner-side factors that are *not* material defects (time since study, fatigue):

## Proposed change
<A targeted edit to the lesson, items or sequence. The smallest change that addresses the most likely cause.>

## Objectives and items affected
<Objective ids and versions; item ids and versions. Note any version bumps and history entries the change needs.>

## Approval and validation
- [ ] Learner/owner approved the proposal
- [ ] Revision made; objective/item versions bumped where meaning changed
- [ ] `python3 tools/study.py validate` passes
- [ ] `/validate` run; approval recorded (`study.py validation --lesson <id>`)
- [ ] Prior learner evidence untouched (append-only log)
