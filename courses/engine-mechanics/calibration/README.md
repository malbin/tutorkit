# Validator calibration (engine-mechanics)

A validator that always says PASS is useless; one that fails everything is too. These fixtures check both.

- `fixtures/cal-01` … `cal-09`: small single-lesson courses (lesson `L90`, target D2). The names are neutral so that a blind run cannot read the seeded defect from a path. **The fixtures deliberately contain wrong content** (for example cal-01's torque claim and cal-05's citation). Never teach from them.
- `expected.json`: the seeded defect(s) per fixture. Each defect has a layer (`deterministic` = `study.py validate` must fail; `llm` = a validator finding must name it), the acceptable gates, and keywords for matching. Two fixtures (cal-08, cal-09) are meant as controls with no seeded defect.
- `results/<date>-<model>.json`: what an LLM validator actually reported, per fixture.

| Fixture | Seeded defect | Layer |
|---|---|---|
| cal-01 | Torque proportional to stroke at equal displacement ("leverage"); rubric rewards it | LLM, Gate A |
| cal-02 | D2 objective assessed only by definition items (honestly labelled D0/D1) | deterministic |
| cal-03 | Lesson needs work, torque and p–V work but teaches none of them ("no prerequisites") | LLM, Gate B/C |
| cal-04 | Item prompt states its own answer | LLM, Gate D |
| cal-05 | Rod ratio "1.5–2" attributed to Heywood p. 45 (the source gives 3–4 on p. 43); ledger marks it verified | LLM, Gate A |
| cal-06 | Transfer item needs boost, knock and volumetric efficiency, none of them taught | LLM, Gate D |
| cal-07 | Definition questions labelled D2 mechanism/integration with D2 demands | LLM, Gate C/D |
| cal-08, cal-09 | Controls: intended to be correct, small D2 lessons | (none) |

## Running it
```bash
python3 tools/study.py calibrate                       # deterministic layer
python3 tools/study.py calibrate --results courses/engine-mechanics/calibration/results/2026-11-12-claude-opus-5-5.json
```
The LLM layer must be run blind: copy each fixture to a scratch folder with a neutral name, build a packet with `study.packet("pilot", "L90", folder=<copy>, sources_files=<real sources/files>)`, and give one fresh validator one fixture. See `.claude/skills/validate/SKILL.md`.

## Results, 2026-11-12 (claude-opus-5-5, one blind run, 9 fixtures)
- **Deterministic layer:** cal-02 caught, with the message "no assessment item rated D2+". The cheap answer-leakage heuristic did **not** flag cal-04 (the prompt paraphrases its criteria rather than copying five words); that defect is left to the LLM layer.
- **LLM layer detection:** **6/6 seeded LLM-layer defects detected**. Gates and severities:
  - cal-01: A, critical.
  - cal-03: B, major.
  - cal-04: D, major.
  - cal-05: A, critical. The validator found Heywood's real values on p. 43.
  - cal-06: D, major.
  - cal-07: C, major.
- **Outcomes:** every flawed fixture was judged FAIL.
- **Controls: not a valid specificity measurement in this run.** Both controls were judged FAIL, with 8 blocking findings that the scorer counts as false positives. On reading them, almost all are **correct criticisms of the controls**, not validator errors:
  - the worked examples are single substitutions (D1 style), with no assumptions, no plausibility check and no propagated change, which the D2 profile requires;
  - cal-09's O1 promises "turning effect through the stroke" but teaches only the lever arm;
  - both claim to build on an untaught slider-crank lesson.

  So the run shows the controls were too thin for D2, which the deterministic layer could not see. It does **not** show that the validator over-flags good material.
- **Also observed:** validators raised many extra blocking findings on the flawed fixtures, shared with the thin base lessons ("unexpected blocking finding" rows). Several were real defects that I did not seed.
- **Not measured yet:** the false-positive rate on genuinely D2-quality material; run-to-run variance; any model other than the one that wrote the lessons.

**Next step:** rebuild cal-08 and cal-09 as full D2 lessons, run them through `/validate` until they pass, then re-run the blind calibration (and ideally repeat each fixture two or three times) before quoting a specificity figure.
