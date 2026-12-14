# How the lesson-building setup worked: L05 to L08 (December 2026)

A record of building four lessons (L05 many cylinders, L06 balance and the vibration damper, L07 valves and valve train, L08 cam, timing and lash) with coordinated agents. The reusable recipe drawn from it is `templates/lesson-pipeline.md`.

Limits of this record: it is one run. Token and time figures are what the agent tool reported per agent, rounded; some stages were not logged completely. Nothing was compared against a different setup, so "worked" means "the problem did not come back in the next lesson", not a measured effect.

## Outcome

All four lessons and their figure sets were approved with notes within the three-round limit, merged, and published. Unit tests grew from about 200 to 310. No lesson needed the most expensive model for building.

| Lesson | Round 1 | Round 2 | Round 3 | Serious findings in round 1 |
|---|---|---|---|---|
| L05 | lesson FAIL; figures pass with notes | pass with notes | pass with notes | a transfer question the page answered; a statement about the learner's engine that no file recorded |
| L06 | lesson pass with notes; figures FAIL | pass with notes | pass with notes | a damper animation with an invented friction model |
| L07 | teaching FAIL; figures FAIL | pass with notes | pass with notes | 15 names listed two sections before they were pictured; the valve drawn upside down in six figures; a rocker layout that could not open the valve |
| L08 | technical pass with notes; teaching FAIL; figures FAIL | pass with notes | pass with notes | a question repeating the page's worked steps; a page prompt rehearsing the transfer question; a question needing memorised numbers; a pushrod resting on nothing; a caption stating a false general rule |

L06 and L07 each needed a small touch-up after approval; L07's and L08's leftovers went into one shared touch-up.

## Cost

| Lesson | Approx. tokens, text to live | Wall time | Share spent on reviews | Share on fixes and pre-review |
|---|---|---|---|---|
| L05 | 2.2 M | about 4 h 10 min | 58% | 23% |
| L06 | 2.8 M | not logged end to end | 59% | 28% |
| L07 | about 3.9 M | not logged end to end | about 52% | about 32% |
| L08 | about 3.0 M | not logged end to end | about 63% | about 15% |

L07 and L08 totals are summed from the per-agent figures in the log and are rougher than the first two; L07's first figure build was not logged and is estimated at 250 k. L07 was the dearest because its figures were redrawn from scratch after round 1 (two fix agents and a reconciling pass).

Typical single stages: text author 110 to 330 k tokens, 22 to 46 min. Figures 190 to 350 k, 33 to 75 min. Pre-review pass 100 to 360 k, 21 to 28 min. One reviewer 150 to 370 k, 6 to 20 min. A fix 120 to 320 k, 12 to 48 min.

## What changed during the run, and whether the problem came back

| Problem seen | Change made | Did it recur? |
|---|---|---|
| L05: transfer question answerable by quoting the page | Author must test each item against the page text | Reduced, not gone. Each later lesson still had bank-design findings from the teaching reviewer |
| L05: "your engine is…" from a chat remark | No claims about the learner's engine unless recorded in the repository | One instance in L08, caught by the pre-review pass |
| L05, L06: sections with no reading stop | Builder gained "continued" sections; author told the allowed headings | No, from L07 on |
| L06: reviewers spent round 1 on known fault types | Pre-review pass added before round 1 | L06 lesson passed round 1; the pass caught real defects in L07 and L08 too |
| L06: invented physical model in an animation | Text author must specify any motion model | No invented models in L07 or L08 |
| L05, L06: a fix for one finding created the next | "List every neighbour" rule and coverage table in fix briefs | Fewer; round 2 and 3 findings stayed small |
| L07: merge conflict in the glossary manifest | Only the coordinator (or the pre-review pass, when told) edits it | No |
| L07: valve upside down, 270 tests passing | Figure specification must list physical facts; builder writes tests for them first; pre-review compares drawings with the source's; stronger model for mechanism drawings | No orientation or motion errors in L08. Two smaller drawing errors remained (a part resting on nothing; label dots off their part) |
| L07: 15 names before their figure | Names where pictured and used; sittings split by subject | No |
| L07: two parallel fix agents needed a reconciling pass | One fix agent for text and figures | L08's single fix took 38 min and cleared all five serious findings |
| Lower-effort agents skipped explicit instructions (photo search) | Numbered checklist ticked in the report | No, where the checklist was used |

## Model and effort: what the run suggests

- Planning and text: Opus at high effort was enough. Authors found source conflicts the plan had missed and applied the brief's rules themselves.
- Figures: Sonnet at high effort was good at process (licenses, tests, leak checks, tidy reporting) and at charts and photo figures. On L06 it invented a physical model, and on L07 it drew a basic mechanism wrong. Opus at high effort, with the facts-first brief, cost roughly twice as much and took about 75 minutes for eleven figures, and made no orientation or motion errors. The two changes were made together, so the run cannot say how much each one contributed.
- Reviews: high effort for round 1 and for any focus that failed; medium was enough for re-checks and the last round. Medium-effort reviewers still solved items independently and still found real small defects.
- Fixes: medium for narrow, listed changes; high when the bank or the lesson's structure is reworked.
- The coordinating session's own model did no building. Its direct edits were one phrase in four files and one merge conflict.

## What still goes wrong

- Question-bank design. In all four lessons the fresh teaching reviewer found items that rehearse the page, hint at their answer, or pack several questions into one part. The author's own check and the pre-review pass reduce this but do not remove it. An untried idea: a cheap bank-only review before any figure is built.
- Three rounds are just enough. Every lesson reached round 3 with small findings still open, and three of the four needed a touch-up afterwards.
- Photo and manual-drawing labels are too small at phone width on every lesson. It is in shared figure code and was deferred each time. It needs its own job and a re-review of the affected sets.
- Source gaps show up as wording limits: common shop words with no catalogued source could not be taught as terms.
- The learner has not yet studied any of these four lessons. Whether they teach well is not known; the reviews only show that they are accurate to the sources and consistent with the method.

## Things the coordinator should do differently

- Write learner-stated facts into the repository before briefing anyone.
- Regenerate change manifests before generating packets.
- Check the license of a source before naming it in a brief (one brief gave the wrong license; the agent caught it).
- Log wall time per lesson from the start; only L05's was recorded end to end.
