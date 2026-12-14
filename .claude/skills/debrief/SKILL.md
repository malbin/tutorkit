---
name: debrief
description: Convert observed real-world practice into a dated factual journal entry and targeted follow-up learning; also quick-capture an on-the-spot investigation and then resume the curriculum.
---

## Usage
- `/debrief <domain>` plus your observed shop/lab/work context (after a visit).
- `/debrief <domain> quick <topic>` — opportunistic: you just met an unfamiliar part/procedure and want to understand it now.

### Full debrief
1. Ask for the **minimum necessary facts**: what was worked on, visible components, measurements (as read, with units and tool), photos, surprises. Never invent what happened or any measurement.
2. Keep three things separate: learner-observed facts; learner hypotheses/questions; tutor explanations (labelled, with what still needs verification).
3. Draft `state/journal/YYYY-MM-DD-<slug>.md` from `templates/shop-debrief.md`. Show the draft; write first-person sections only in the learner's words or with their approval.
4. Link to concept **and objective** IDs (`study.py crosswalk` lists them). For each observation say which objective it bears on, or that it is new. If a new concept is needed, propose a provisional entry (one concept, not a module) and, if it recurs, a future lesson via `/plan`. Photos stay on the learner's machine in `state/journal/media/` (all of `state/` is git-ignored); describe in the entry what they show.
5. Ask one or two **novel causal questions** arising from the visit (Explore mode, one at a time); these make good transfer items. Record answers per `METHOD.md` §5 with learner confirmation (`--mode practice` or `diagnostic`, ad-hoc with `--depth`/`--demands`/`--objectives`). Hands-on participation is not evidence of mastery; only answered questions are.
6. Offer a short preparation for the next visit: what to look at, what to ask the mechanic, what to photograph.
7. Safety, precision and assembly specifications come only from the exact manufacturer service manual or the supervising mechanic; mark unresolved if absent.

### Quick capture (opportunistic)
1. Answer the immediate question briefly: general principle vs engine-specific procedure (the latter: the manual or the mechanic only).
2. One or two Explore questions linking it to an existing concept.
3. Append a short dated entry to `state/journal/` (facts / my explanation / open questions) after the learner approves the text.
4. Say where the structured plan left off (`study.py next`) and resume.

At the end run `python3 tools/study.py backup` (copies `state/` and `notes/`, journal included, to the learner's backup folder; a one-line hint if none is set). Never commit or push `state/` or `notes/`.
