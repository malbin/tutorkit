---
name: validate
description: Orchestrate the bounded Generate -> Validate -> Revise -> Revalidate -> Approve loop for one lesson, with an independent fresh-context validator and machine-checked reports (max 3 rounds).
---

## Usage
`/validate <domain> <lesson-id>`. Roles: **generator** (whoever wrote or revises the lesson), **validator** (a fresh-context subagent that sees only the packet), **orchestrator** (you: runs the tools, applies targeted fixes, stops the loop, records the decision). Never let the generator's rationale reach the validator.

`<id>` is a lesson id, a figure-set id (for example `FIG-L01`) or `GLOSSARY`. The glossary is reviewed like any artifact: in full the first time, then with delta reviews of the changed entries. Lesson packets list the approved glossary entries a lesson uses, so reviewers check usage, not the definitions again.

1. **Deterministic first:** `python3 tools/study.py validate --domain <d>` must pass. Fix structural errors before spending a validator round.
2. **Generator self-check before every round** (first draft and every revision). Do this yourself; it is not a substitute for the validator:
   - **Claims first.** Every factual sentence is backed by a claim in the ledger (verified at a cited page, or `reasoning` with the chain written out) *before* it goes into the text. No claim, no sentence. Mark anything illustrative as illustrative.
   - **Counterexample pass.** For each causal claim, try one counterexample or edge case. Redo every angle, phase and ratio argument from scratch, not from memory of the last version.
   - **Overlap pass.** Compare every worked example, practice item and figure against every bank item. Practice may share the principle, but must not rehearse an item's scenario, cue or answer.
   - **Withheld content.** Check the lesson's tutor notes for things deliberately left for Explore or transfer items, and keep them out of explanations and figures.
   - **Language and visuals.** Use the standard terms in `courses/<d>/glossary.json` and plain words otherwise; a new term goes into the glossary, with a source, before it goes into the text (an unsourced term is added as `needs-source`). `validate` warns about wording on the glossary's avoid list, defined terms missing from it, and text diagrams. Mechanisms get drawn figures, never text art.
3. **Revisions are claims-first too.** After revising, write `courses/<d>/validation/<id>.changes.json`: `{"changes": [{"text": "<distinctive excerpt of the new or changed sentence>", "claims": ["<claim id>", ...]} | {"text": "...", "framing": true}]}`. Then run `python3 tools/study.py changes --domain <d> --lesson <id> [--since <git rev of the last recorded round>]`. It must report every factual change as mapped. It refuses unmapped changed lines and mappings to unknown, unverified or conflicting claims. The manifest is included in the next packet so the validator checks the mapping. Commit after each recorded round, so `--since HEAD` covers exactly the revision.
4. **Choose the review scope, then the reviewers** (fresh context each; give them only the packet path, practical notes and an output path).
   - **Full review** for new material, a substantial rewrite, a revision whose delta packet says more than 30% changed, or when the latest decision was not an approval (the tool enforces the last one).
   - **Delta review** for a revision of approved material: add `--delta [REV]` to the packet command. REV is the commit holding the approved version; it defaults to the manifest's `since`. The tool refuses unless the content at REV hashes to the current approval. The packet gives the diff, the new or changed claims, the manifest and the leftover findings, and tells the reviewer to check only the changes and what they touch. If a delta reviewer reports wider effects, run a full review next.
   - **Who reviews:**

     | Change | Reviewers |
     |---|---|
     | Any factual change (the manifest maps a line to a claim, or the claims ledger changed) | Technical (`--focus technical`) and Teaching (`--focus teaching`) |
     | Layout, wording or interaction only (every manifest entry is framing, no claim changed) | Teaching only, with no `--focus` |
     | Confirmation round (round 2 or 3) whose revision only addresses one reviewer's findings | That reviewer only; both if the revision changes facts or claims beyond those findings |

     The two reviewers catch different mistakes (technical: facts, citations, rubrics; teaching: layout, labels, ordering, overlap with bank items), so keep both for new material and factual changes. Measured on 2026-11-18/20: of 5 major findings, 4 were caught by only one of the two.
   - **Model and effort:** model `opus` for both. Effort:

     | Reviewer | Full review | Delta review |
     |---|---|---|
     | Technical | `high` (`xhigh` on the final round and for safety-critical material: timing, assembly, anything a mistake could damage) | `medium` (`high` if safety-critical) |
     | Teaching | `medium` | `medium` |

   - **Figure packets:** the generator runs its own rendering checks before review (headless browser: leaders crossing leaders or labels, overlapping labels, label size, light and dark screenshots of every state) and lists the results and screenshot paths in the practical notes. Reviewers then read drawing-code hunks that the manifest marks as framing only where the checker or screenshots raise a question, and spend their effort on asserted facts, part names and descriptions, assembly paths, label placement and bank leakage.
   - **Carried notes:** reviewers carry forward previous `note`-severity findings on material the revision did not touch by id with "unchanged, not re-checked", without re-reading the evidence. A first-round delta packet prints this rule itself, so the brief need not repeat it. Re-check minor and major findings, and any note whose material changed. Each reviewer carries every leftover note, whatever its gate, unless the brief names another reviewer for the same artifact in the same round; only then do they split by focus (technical: Gate A; teaching: Gates B, C and D). Name the other reviewer in the brief whenever two review one artifact in one round.
   - Ask reviewers to re-do calculations within their scope, check numbers on page images, put every open finding in `verified_previous`, and not invent defects. Change these defaults only on calibration evidence (`calibration/README.md`); model agreement is not evidence. Delta review is a cost measure, not a stronger check: it has not been calibrated separately.
   - A reviewer from another model vendor is a useful extra on the final round when available. It cannot be started from a Claude Code subagent.
5. **Record the round:** `python3 tools/study.py validation --domain <d> --lesson <id> --add <technical.json> --add <teaching.json>`. Parallel outputs are merged into one round: the strictest gate and outcome win, findings are pooled with their reviewer, and a previous finding counts as resolved only if no reviewer says it is still open. The tool:
   - computes the content hash and records the date, validator, sources and the deterministic result;
   - assigns stable finding ids and refuses a round that drops a previously open finding;
   - refuses an outcome better than the evidence allows (open major/critical findings, failing gates or deterministic errors mean FAIL);
   - refuses a 4th round in a cycle.
6. **Revise (generator):** targeted fixes only, one per finding, no regeneration. Bump item and objective versions where their meaning changed. Repeat the self-check (step 2) on the changed parts, write the change manifest (step 3), and re-run `validate`. Do not edit while a validator is reading the files.
7. **Revalidate:** new packets, new fresh reviewers, record the round. Repeat while FAIL and rounds < 3. Rounds inside a delta cycle stay delta: run `--delta` with no REV. The tool keeps the approved base from round 1 and shows only the changes since the previous round, which is the manifest's `since`, so commit each recorded round and set `since` to that commit.
8. **Decide:**
   - PASS or PASS_WITH_NOTES → `python3 tools/study.py validation --lesson <id> --decide`. Approval is tied to the content hash; any later edit makes it `stale`.
   - FAIL or BLOCKED after round 3, or a decision to stop early → `--decide --stop --note "<unresolved findings>"` and report the unresolved issues to the learner. Never approve failing material.
9. **Status:** `reviewed` needs a current approval *and* a claims ledger with no unverified or conflict claims (enforced by `validate`). Disclose that LLM validation is not human expert review.

## Calibration (validating the validator)
`python3 tools/study.py calibrate --domain <d>` runs the deterministic layer on `courses/<d>/calibration/fixtures`. For the LLM layer:
- copy each fixture to a neutral scratch folder;
- generate a packet with `study.packet(..., folder=..., sources_files=...)`;
- run one blind validator per fixture;
- collect the outputs into `calibration/results/<date>-<model>.json` and score them with `calibrate --results <file>`.
Report misses and false positives. Never claim validator effectiveness that was not measured.
