---
name: audit
description: Skeptically review curriculum and assessment items against sources, prerequisites, validity, and difficulty.
---

## Usage
`/audit <domain> <lesson-id>`. This is the **validator's** checklist for one round. `/validate` orchestrates the full loop and records results. When you are the validator, work from `python3 tools/study.py packet --lesson <id>` and write its JSON output schema. Gates: A = items 1–2 and 7, B = items 3, 6 and 8, C = depth and objective alignment (`depth-profiles.json`), D = items 4–5.

Prefer an independent reviewer with fresh context (e.g. a subagent given only the file paths and this checklist) and web/source access. Do *not* make the authoring agent's self-review sound independent; if only one context is available, disclose that it is a self-review. Agreement between LLMs is not validation.

Before reviewing, read `courses/<domain>/sources/README.md` (order of authority and citation rules) and run `python3 tools/study.py sources --domain <domain>`.

Review without altering the lesson files unless asked:
1. **Accuracy:** check each substantive claim against the course's catalogued sources, not memory and not the web unless nothing in the catalog covers it. Write or refresh the claims ledger `courses/<domain>/claims/<lesson>.json`: each claim has an id, text, status, citations ({source, loc}) and a note. Confirm numbers and formulas on the page itself. Flag invented measurements or procedures, and anything that should come from the service manual.
2. **Physical premises:** is every scenario in a prompt physically possible as described?
3. **Prerequisites:** hidden dependencies, circular prerequisites, concepts used before they are taught.
4. **Assessment validity:** do items require the stated performance (prediction, explanation, transfer) rather than recognizing the lesson's wording? Are criteria correct, complete, and derivable from what was taught? Realistic misconceptions?
5. **Coverage and linkage:** each objective and concept has items; mix of unit + mechanism + integration/transfer (`python3 tools/study.py validate` checks the structure, not the quality).
6. **Cognitive load and scaffolding:** worked → partially guided → independent present; not too many new concepts for the time.
7. **Safety:** does anything substitute for qualified supervision or the manufacturer's manual?
8. **Spatial clarity:** does every definition or mechanism step that depends on physical layout or a spatial relationship have a picture-before-measurement breakdown (METHOD §13) and a drawn figure or a pointer to one? Do scaling claims have a pieces-style figure? Do items give away the answer's shape (METHOD §3)?

Output the packet's JSON (gates A–D, outcome, findings with gate, severity, artifact, description, evidence, correction). Record it with `study.py validation --add`. Do not hand-edit `curriculum.json` reviews. Never silently rewrite; never claim external or human review without one.
