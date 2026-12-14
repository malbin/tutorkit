---
name: plan
description: Plan small prerequisite-based lesson slices, define objectives and assessment coverage, avoid curriculum inflation.
---

## Usage
`/plan <domain>` optionally with desired subject and available context.

1. Read learner goals, `python3 tools/study.py status`, recent observed misconceptions, shop journal entries (`state/journal/`), the curriculum graph and current assessments.
2. Check prerequisite coherence. Don't equate prior exposure or lesson completion with mastery.
3. Propose a **small** next slice (usually one or two lessons): observable objectives, prerequisite concepts, authentic task, examples, assessment blueprint. Get learner/owner acceptance before writing.
4. Write assessments **before** polishing prose. Each lesson needs (validator-enforced for `review_candidate`/`reviewed`):
   - `objectives` in `curriculum.json` with IDs (`L0X-On`) and `concept_ids`; each ID mentioned in the lesson file.
   - Lesson file sections: objectives, prerequisites/warm-up, core definitions, mechanism (with a drawn figure where useful, never text art), worked → partially guided → independent example, counterexamples/boundary conditions, common misconceptions, shop/real-world connection, advancement criteria, connections to other lessons, references.
   - Bank items with `type` (unit/mechanism/integration/transfer), `difficulty` 1–3, `concept_ids`, `objective_ids`, `prompt`, `answer_criteria` (the essential causal steps), `common_misconceptions`. Every objective and lesson concept covered; at least unit + mechanism + integration/transfer. Prompts must not reuse the lesson's example wording.
   - Every concept's prerequisites taught in the lesson or its prerequisite lessons.
   - A figure that introduces more than three part names the learner must be able to say gets a names practice (METHOD §14; data only, in `figures.json`), and a second one on a photo of the real part if there is one.
   - Every definition or mechanism step that depends on physical layout or a spatial relationship gets a picture-before-measurement breakdown (METHOD §13) and a drawn figure or a pointer to one; scaling claims get a pieces-style figure.
5. **From a curriculum spine** (`courses/<d>/spine/*.json`; `study.py spine`), for the next spine unit:
   1. read the source unit (titles, sections, activities; never copy its prose);
   2. extract its central ideas and intended outcomes;
   3. list missing prerequisites;
   4. flag superficial, misleading or unsupported claims and check them against the catalogued sources;
   5. decide the internal lessons from objectives and prerequisites (not a fixed ratio);
   6. write explicit instruction and worked examples;
   7. write guided practice;
   8. write independent items;
   9. hand to `/validate`.
   Record the analysis in `spine/<unit>.md`, record any reorder/split/merge/expand/supplement in the spine file's `deviations` with a rationale, and map modules and lessons with `spine_refs`.
6. **Depth:** objectives carry `version`, `depth` (D0–D4), `role` (`core` at the target depth, `foundation` for taught prerequisites), `taught_in` (lesson headings), `references` (claim ids) and optional `requires` (objective ids). Items carry `version`, `depth` and `demands` (`depth-profiles.json`). A deeper target changes required sections, item classes and demands, not length.
   - **Changing an objective's text or depth after evidence exists:** bump its `version` and move the old text/depth into `history`. Bump an item's `version` when its prompt or criteria change.
   - **Raising a unit from D2 to D3:** new objective versions, new D3 items and sections, then `/validate`. Old evidence stays valid at its old depth.
7. **Learner-outcome feedback:** run `study.py insights`. If a pattern suggests the material, not the learner, is at fault, write a proposal from `templates/improvement-proposal.md` (evidence, possible causes, change, affected objectives and items). Get approval, revise, and revalidate before it replaces approved material.
8. Write from the course's catalogued sources (`sources/README.md`) and cite them by source id and page. Label anything unverified. Respect the learner's stated scope in `state/learner.md`. Never invent manufacturer specifications or procedures.
9. Mark new material `review_candidate`, never `reviewed`; run `/validate` before routine teaching. `python3 tools/study.py validate` must pass.
10. Do not generate the full curriculum. A rough module graph + next 1–2 concrete lessons is enough.
