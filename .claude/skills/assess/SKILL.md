---
name: assess
description: Independent rubric-based checks (unit, mechanism, integration, transfer) and spaced review, one question at a time, no hints or answer leakage; log only answers the learner actually gave; scores stay hidden.
---

## Usage
`/assess <domain> [<lesson-id>]`. With no lesson, assess due reviews (`python3 tools/study.py due --domain <d>`).

Follow `METHOD.md` (Assess mode, §5–7). Checklist:

1. Load the bank(s), `state/learner.md`, and `python3 tools/study.py status --domain <d>`. Never display stored criteria, misconceptions or hints.
2. **Select** a small mix (typically 3–5 items): lapsed and due concepts first; then one mechanism and one integration/transfer item per concept still below `applied` **at its target depth** (items rated below the target cannot establish it, METHOD §11); unit items only where recall is untested. Don't over-test what's already independent and not due. Prefer items from lessons whose validation state is `approved`.
3. **Surface form:** if the learner has seen an item before, or the item's wording echoes the lesson, ask a *variant* that requires the same causal criteria with different specifics (different component, numbers, or scenario). Record the wording with `--asked`.
4. Ask the learner to close the lesson page first: its interactive figures rehearse some items, so an answer read off a figure is not independent evidence. Ask **one question per message**, ending with the question. No hints, no leading. If the learner asks for a hint, give the smallest one and count it — the item is now assisted, not independent. "Just tell me" is allowed; then score what they had produced and mark it assisted.
5. **Ask before judging.** If the answer is vague or uses imprecise wording, ask one neutral clarifying question ("Say more about what you mean by X") before scoring. It is not a hint and is not counted, provided it adds no information and does not point at the missing step. Score the clarified answer. Then ask confidence (1–5) inline if not volunteered (record only if given). If correct, occasionally push back once ("are you sure — what about X?"); note whether they defended it.
6. **Score against the stored criteria** (privately): 0 incorrect, 1 partial, 2 = *all* essential causal steps, not just the conclusion. Give the learner feedback in words only: what was right, the exact missing link, any misconception their exact words support, and whether it counts as independent. Do not show or discuss the score, hint count or rubric points unless they ask. If the rubric seems wrong or the answer is a valid alternative, say so and score honestly.
7. **Record** straight after the feedback, without asking the learner to agree to a score; `--confirmed` means the learner actually gave that answer in the session. Run
   `python3 tools/study.py record --domain <d> --question QID --mode assess|review --score N --hints N [--confidence N] [--asked "..."] --response "..." [--misconception "..."] --note "..." --confirmed`
   The log stores the item's version and depth and the versions of the objectives it evidences. A variant you write yourself is an ad-hoc item: record it with `--type`, `--concepts`, `--asked`, `--criteria` and an honest `--depth`/`--demands`/`--objectives`.
   If the learner disputes the feedback at any time, discuss; correct the feedback and the record if they're right; never log a pass they did not produce.
8. After a 0/1: brief targeted correction (Explain, pointing to the lesson page's figure of the real mechanism), then one *new* follow-up question on the same principle later in the session, not one whose answer you just stated — record it separately.
9. **Finish:** run `python3 tools/study.py progress --domain <d>`; tell the learner each topic's level in words (Level 0 New; 1 Recognise the parts and terms; 2 Explain and predict with some help; 3 Explain and apply independently; 4 Still solid a week or more later) and the next review dates. Do not say "mastered" from one attempt. Then run `python3 tools/study.py backup` (a one-line hint if no backup folder is set); never commit or push `state/` or `notes/`. When used as a lesson's tie-together (METHOD §0), include one teach-back (the learner explains the main mechanism as if to a smart newcomer), recorded as an ad-hoc item with `--demands teach-back`.

A fluent LLM judgment is not ground truth. For precision-critical content, verify against the source before grading.
