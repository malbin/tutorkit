# Plan: "On a gasoline engine" notes in the existing lessons

**Status:** plan only (2026-12-15), written with `plans/L09.md`. Nothing here is in a lesson yet. Each note is a short paragraph, set off with the bold lead "On a gasoline engine.", added only where the sources show a real difference that the lesson's own subject touches. Where nothing differs, or where L09 is the better place, there is no note.

**Aim:** no note changes a figure, an objective, an assessment item or a criterion. Each note added is a substantial change to an approved lesson, so it goes through `/validate` as a delta round on that lesson (open question at the end).

**Standing limits for every note:**
- Never say that a gasoline engine with worn rings still starts because it has a spark: that is the answer to L01 Q03 (b).
- Never describe fuel mixed into a diesel's intake, or call knock "hammering" or "rapping": L01 Q18.
- Never discuss oil drawn past an intake valve guide, or the pressure in the intake at idle beside a guide: L07 Q38.
- Never say that a gasoline engine's rod sees a bigger share of its load from inertia because its gas pressure is lower: L03 guided practice "a tractor-type diesel", step 4.
- Plain words; every new term in the glossary with a source before the note uses it.

## Summary
| Lesson | Note? | Where | Items, objectives, figures touched |
|---|---|---|---|
| L01 | yes | Core mechanism, after the paragraph "Spark ignition vs compression ignition" | none (see below) |
| L02 | no | | |
| L03 | no | | |
| L04 | yes | Core mechanism, after point 4 "Blowby costs power and dirties the oil" | none; Q25 checked (low risk) |
| L05 | no (already there) | | |
| L06 | no (already there) | | |
| L07 | no | | |
| L08 | no | | |

## L01: note

- **Place:** `lessons/L01.md`, section "Core mechanism", directly after the paragraph that begins "**Spark ignition vs compression ignition.**" (the last paragraph before "## Worked examples and practice"). It follows "Two things are timed to the crank on a diesel" and "Picturing the alignment", so it reads as the gasoline engine's answer to the same question.
- **Draft:**
  > **On a gasoline engine.** The second thing timed to the crank is the spark, not the injection. Ignition timing is the crank position at which the spark plug fires, counted in degrees before or after TDC on the compression stroke; the TDC at the end of the exhaust stroke has nothing to do with it. On older engines a distributor driven from the camshaft sends each spark to its cylinder; later engines use a computer. L09 explains why the spark fires before TDC; the timing for any engine comes from its manual.
- **Sources:** ignition timing and which TDC: TM 9-8000 para 2-25 a-b (pp. 2-32 to 2-33), Definition of Terms "Ignition Timing". Distributor driven off the camshaft: Heywood p. 17 (OCR places it on p. 17; check on the page image). Computer control of the timing: TM 9-8000 para 15-8 d (p. 15-16). Manual for values: course rule (defers-to-manual).
- **Affected:** no figure, objective, item or criterion. Checked against L01 Q04 and Q19 (cam gear and pump or unit-injector timing: the note says nothing about a gear installed off its mark, and gives no rule that would carry to them), Q03 (no cold-start statement) and Q18 (no knock). L01-O3 stays at D1; the note adds a fact to its contrast, not a demand. L01-O5 (telling the two TDCs apart): the note names the compression TDC as the spark's zero but gives no way to identify it, so it adds no new evidence for O5's items.
- **Claims entries needed (`claims/L01.json`):** (1) ignition timing is the crank position of the spark, counted from TDC on the compression stroke, and the exhaust-stroke TDC has nothing to do with it (TM para 2-25 a-b; principle/hardware-practice); (2) on older engines a distributor driven from the camshaft sends the spark (Heywood p. 17; hardware-practice, dated); (3) later engines set the timing by computer (TM para 15-8 d; hardware-practice, dated 1985).
- **Glossary:** "Ignition timing" and "Ignition distributor" get `first_lesson` L01 instead of L09 (the entries are planned in `plans/L09.md`). "Spark plug" too, if the glossary requires every term on the page to have an entry; L01 already says "spark" without one.
- **Optional shorter form,** if the reviewer finds the distributor sentence out of place in a diesel lesson: drop the third sentence and the distributor entry.

## L02: no note

The lesson's worked example and items are about a diesel's displacement and compression ratio. The only gasoline difference in its subject is the knock limit on compression ratio; L01 already gives the ranges (Heywood p. 10) and the one-line reason, and L09 teaches it in full. A note would also lean on L02 Q10 (c) (machining a diesel's deck raises its compression ratio): a learner who read "on a gasoline engine this risks knock" could carry knock to the diesel wrongly.

## L03: no note

Two sourced differences exist, and neither earns a note:
- Maximum bmep: naturally aspirated spark-ignition engines 850-1050 kPa against naturally aspirated four-stroke diesels 700-900 kPa (Heywood pp. 50-51), because smoke limits how much fuel a diesel can burn per cycle (Heywood p. 492 item 4). It is a 1988 typical-range figure that changes none of L03's reasoning (its worked examples and Q15 fix bmep as given), and the diesel's lower figure would invite the wrong conclusion that the gas load on a diesel's rod is lower.
- Peak gas pressure and inertia: the obvious contrast ("a gasoline engine has lower pressures, so inertia takes a bigger share") is the answer to guided practice 3 (4) and must not be stated.
Bore and stroke choice: no spark-ignition-specific difference in the sources (Heywood p. 43 gives ranges for both together). If the owner wants the bmep fact taught, L09 is the better place (with the throttle and part load).

## L04: note

- **Place:** `lessons/L04.md`, section "Core mechanism", directly after point 4, the paragraph that begins "**Blowby costs power and dirties the oil.**" and ends "less than one percent of the gas in the cylinder." Set it as an indented paragraph under point 4, before point 5.
- **Draft:**
  > **On a gasoline engine.** What is pushed past the rings during the compression stroke is fuel and air already mixed, not air alone. On a cold engine, some fuel that has not yet turned to vapor also leaks past the rings and thins the oil; normally it boils off as the engine warms up. A crankcase ventilation system then draws these fumes into the intake after the throttle, where the pressure is low, so that they are burned.
- **Sources:** mixture or air in the ring crevices and blowby, "depending on engine type": Heywood p. 361 (sec. 8.6); existing glossary entry "Blowby" (TM Definition: compressed mixture or burned gases). Unvaporized fuel past the rings thins the oil, vaporizes as the engine warms, and is purged by crankcase ventilation: TM 9-8000 para 4-37 b (p. 4-53). Fumes drawn into the intake by manifold vacuum and reburned, the hose tapped in between the throttle and the intake manifold: TM 9-8000 para 7-7 b and b(1) (pp. 7-5 to 7-6).
- **Affected:** no figure, objective, item or criterion. Checked against:
  - Q25 (two wet-liner diesels; machine B's oil level rises while coolant is lost): low risk. The note is about a gasoline engine and about fuel, and machine B's coolant loss is not explained by fuel; the rubric's (b) credits taught coolant paths. Flag it for the delta reviewer.
  - Q03 (b) in L01 and L04's point 9 (cold starts): the note says nothing about starting.
  - L04's point 4 says blowby "must be vented": the note adds where gasoline engines send it, without saying where a diesel sends it (our sources do not say for the course's engine).
- **Claims entries needed (`claims/L04.json`):** (1) in a gasoline engine the gas forced past the rings on compression is fuel-air mixture (Heywood p. 361; principle); (2) unvaporized fuel leaks past the rings on a cold engine, thins the oil and vaporizes out as the engine warms (TM para 4-37 b; hardware-practice); (3) a positive crankcase ventilation system uses the low pressure after the throttle to draw the fumes into the intake to be burned (TM para 7-7 b; hardware-practice, dated 1985).
- **Glossary:** none new if the note keeps the plain words above ("crankcase ventilation system", "intake", "throttle": throttle exists, first lesson L01). If the reviewer wants the standard name, add "Positive crankcase ventilation (PCV)" from TM para 7-7 b with `first_lesson` L04.
- **Not in the note, on purpose:** oil dilution from an over-rich choke or misfiring plugs (TM para 8-4: ignition and fuel-system faults, later modules); emissions from crankcase blowby (Heywood p. 6, Table 1.2 note: emissions module).

## L05: no note (already there)

Core mechanism point 5 already says that the firing-order reasoning does not depend on the fuel, and that in a gasoline engine of TM 9-8000's time the ignition system hands the spark to each cylinder in firing order (TM ch. 15). Nothing to add.

## L06: no note (already there)

Balance depends on the cylinder layout, the moving masses and the speed, not on how the fuel is lit; the lesson already compares a slow diesel with a high-revving gasoline engine where speed matters. No sourced gasoline-specific difference in balance or crankshaft twist was found.

## L07: no note

TM 9-8000 para 2-13 a (p. 2-10): gasoline and diesel four-strokes "share in the same system for intake and exhaust valves". The one place the lesson needs the gasoline engine, the throttle and the low pressure after it, is already in its "Prerequisites taught here" and is tested by Q38, so a note would add nothing and risks cueing Q38. Preignition from an overheated exhaust valve head (TM para 4-40 e(2)) is taught in L09, which points back to L07 instead.

## L08: no note

L08 already says that Heywood's typical timing figures come from passages on spark-ignition engines (Counterexamples) and its Q44 uses a spark-ignition engine's timing. The one gasoline-specific effect in its subject, burned gas flowing back into the intake during overlap when the engine is throttled (Heywood p. 19, p. 224), needs the throttle and part load, which L09 teaches; L09's on-your-own practice 4 uses it.

## Open question for the owner

Each of the two notes is a change to a lesson that has been through review. Recommendation: add both notes in one commit with their claims and glossary entries, and run `/validate` on L01 and L04 as one delta round each, scoped to the note, its claims and the items listed above. If only one is wanted, the L01 note is the more useful (it is the gasoline half of L01's own "what is timed to the crank" question).
