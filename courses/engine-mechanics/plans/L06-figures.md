# L06 figure spec (for the figure builder)

Figure set: **FIG-L06** (lesson L06, `lessons/L06.md`). It has since been built from this spec, in `visuals/figures.json` and `visuals/l06-figures.js`, and approved by validation; where this spec and the built figures differ, the figures and their claims are the record. Build the set, its claims (`claims/FIG-L06.json`) and its validation as its own artifact, the way FIG-L05 was built.

The lesson page refers to each figure by the exact title below, in quotes. Keep the titles word for word, or change the lesson text in the same commit.

## Rules for every figure

- Labels use only glossary terms (`glossary.json`) or plain words. New glossary terms for this lesson: primary inertia force, secondary inertia force, rocking moment, torsional vibration, vibration damper, hub, rubber isolator, friction clutch. Never write "harmonic balancer", "balancer", "inertia ring", "shaking force", "balance shaft", "node", "resonance" or "natural frequency" anywhere on a figure. Where a label is needed for the force on the engine, say "force on the engine" (and "away from the crankshaft" / "toward the crankshaft" for its direction).
- Describe and distinguish parts by shape, place, outline style, hatching or line pattern, never by colour or shade alone: figures are inverted in dark theme. Arrows for the once-per-turn part and the twice-per-turn part must differ by line style (for example solid and dashed) as well as by label.
- Directions on the engine follow the lesson: counted positive away from the crankshaft, toward the cylinder head. At TDC both waves point away from the crankshaft; at BDC the once-per-turn wave points toward it and the twice-per-turn wave away from it.
- Degrees: show the ° sign. Crank angle is counted from cylinder 1 at TDC.
- Use relative sizes (units of the once-per-turn peak, or of m·r·ω²), never kN for a particular engine, so that no figure shows a bank item's numbers. The lesson's example rod ratio for arrow lengths is 4 (twice-per-turn arrow a quarter of the once-per-turn arrow); say so on the figure.
- Cylinder numbers only as TM 9-8000 numbers its throws (in-line four: 1 and 4 against 2 and 3; in-line six: pairs 1 and 6, 2 and 5, 3 and 4). A caption that shows cylinder numbers says they are TM 9-8000's example, not the learner's engine.
- **Never show (bank answers, Q31-Q36):** an engine with one piston heavier or lighter than the others, or any "unmatched" or "not weight-matched" mode (Q33, Q36); a single cylinder compared with a four, or any engine at a stated rpm with forces in kN (Q34); a longer-rod comparison with numbers in kN (Q32); a damper with hardened, cracked, torn, separated, slipping-loose or seized rubber or clutch, or any "damaged damper" mode (Q35, Q36); anything about how vibration changes with load (Q36); inspection marks, limits or procedures (engine manual only).
- **Never show (practice answers):** an in-line three (independent practice); the totals for the in-line four at 45° and 90° or for the in-line six before the learner asks (see F3).
- Do not draw resonance, natural frequencies, balance shafts or V-engine crankshafts: our sources do not cover them, and the V-6 appears only in words.
- Manual drawings are hard to read at phone width: the photo figures below are folded extras. No drawn figure may depend on reading a manual drawing's small print.

## F0 "Arrows that add up, and the wave a turning arrow makes" (drawn, interactive)

- Placement: Prerequisites taught here, after the paragraph that begins "The figure "Arrows that add up".
- Panel A, adding arrows: a dot standing for the object pulled. Three preset buttons: "Two pulls, opposite", "Two pulls, the same way", "Three pulls, 120° apart". Each shows the arrows from the dot, then (button "Put them tip to tail") moves them tip to tail and draws the total from the first tail to the last tip, labelled "total"; for opposite pulls and for the three at 120° the path closes and the label reads "total: zero". For the three, the closed path is a triangle; label one angle between arrows "120°".
- Panel B, a turning arrow and its wave: a hand turning about a center, with a horizontal line through the center ("level"). Beside it, a graph of the height of the hand's tip against the angle turned (0° to 360°), traced as the hand turns. Control: "Turn" slider 0° to 360° (and a play button). Toggle "Add a hand turning twice as fast": a second, shorter hand (dashed) that turns through twice the angle; its height traced as a second, dashed wave that repeats twice in 0° to 360°. Labels: "once per turn", "twice per turn", "height of the tip".
- No cylinders, throws or engine labels on this figure: it only teaches the two ways of drawing.
- Caption: "Arrows add tip to tail; equal arrows that close a loop add to zero. The height of a turning hand's tip rises and falls once per turn; a hand turning twice as fast gives a wave that repeats twice per turn." As built, the second hand is half as long; since the pre-review self-check (2026-12-13) the caption says that this length is only for telling the two apart, and that in an engine the twice-per-turn part is the once-per-turn part divided by the rod ratio, a quarter at 4.
- No names practice.

## F1 "Parts that go round and parts that go up and down" (drawn, interactive)

- Placement: Core definitions, after the paragraph that begins "The figure "Parts that go round and parts that go up and down"".
- One throw seen looking along the crankshaft (end view): the crankshaft's center (main journal) as a circle at the middle, the crank throw reaching out to the crankpin, the connecting rod's big end round the crankpin, the rod up to the piston pin and piston in a cylinder above. The counterweight drawn on the opposite side of the center from the crankpin, 180° away.
- Two groups marked by drawing style, not colour: the parts that go round (crankpin, throw, big end, counterweight) with a dotted circle showing the crankpin's path; the parts that go up and down (piston, rings, piston pin, upper end of the rod) with a double-headed arrow along the cylinder. Legend: "goes round with the crankshaft", "goes up and down". The connecting rod is drawn so that its big end is in the first group and its upper end in the second (a note: "the rod belongs to both").
- Control: "Turn the crankshaft" slider (0° to 360°, crank angle shown). Toggle "Show the pulls" (off at first): an arrow from the center outward along the throw labelled "pull of the parts that go round", and an equal arrow outward through the counterweight, opposite, labelled "pull of the counterweight"; both turn with the crankshaft. Optional second toggle "Heavier counterweight": the counterweight's arrow grows; a small diagram shows its up-and-down part and its sideways part, with the sideways part labelled "sideways force: nothing to cancel it" (Core mechanism 1, "The limit").
- Labels (glossary terms): Crankshaft, Main journal, Crank throw, Crankpin, Big end, Connecting rod, Counterweight, Piston, Piston pin, Cylinder, TDC, BDC.
- Source drawing for shapes: TM 9-8000 Fig. 3-36, printed p. 3-22, PDF page 97, image 1 (redraw; do not trace).
- Caption: "The counterweight sits 180° from its throw, so its pull is always opposite the throw's. The piston and pin only go up and down; the rod belongs to both groups."
- No names practice (no new part names beyond counterweight).

## F1b "Counterweights, as the manual draws them" (photo figure from a drawing)

- Placement: Core definitions, directly after F1. Fold it.
- Source: TM 9-8000 Fig. 3-36 "Crankshaft Counterweights", printed p. 3-22, PDF page 97, image 1 (US government work; the whole image is the figure, 960 x 1097 px). Export with `tools/export_photos.py`.
- Caption: "TM 9-8000's drawing: a piston and rod on one throw, with the crankshaft counterweights. The manual's label says the counterweights counterbalance the weight of the piston and rod assembly; the lesson explains why that can only be partly true for the piston."
- No names practice.

## F2 "One curve, two waves" (drawn chart, interactive)

- Placement: Core mechanism, after the paragraph that ends "That is L03's harder reversal at the top." (the line beginning "At TDC the two add").
- Axes: crank angle from TDC, 0° to 360° (marks at 0° TDC, 90°, 180° BDC, 270°, 360° TDC); force on the engine in units of m·r·ω² (reciprocating mass × crank radius × angular speed squared), positive up = "away from the crankshaft", negative = "toward the crankshaft".
- Three curves: "once-per-turn wave" (solid, peaks +1 at TDC, −1 at BDC), "twice-per-turn wave" (dashed, peaks +1/R at TDC and at BDC, −1/R at 90° and 270°), and their sum "total" (thick). Optionally a thin dotted curve "exact (Heywood eq. 13.17)" to show how close the sum is; if drawn, say in the caption that the two differ by less than 1% at a rod ratio of 4.
- Control: "Rod ratio" slider from 3 to 6 in steps of 0.5 (starting at 4). Readout: "at TDC: 1 + 1 ÷ R = …", "at BDC: 1 − 1 ÷ R = …" (as multiples of m·r·ω²), and "twice-per-turn peak: 1 ÷ R = …".
- Pieces view for the scaling (METHOD §13): beside the chart, two bars at TDC: the once-per-turn bar (length 1) with the twice-per-turn piece (length 1/R) stacked on it; at BDC the twice-per-turn piece taken off the once-per-turn bar. The pieces change with the slider.
- No speeds, masses or kN; no stroke values.
- Caption: "The inertia force over one turn (thick) is the sum of a once-per-turn wave and a smaller twice-per-turn wave. At TDC they add; at BDC they subtract. A longer rod (larger rod ratio) makes the twice-per-turn wave smaller."
- No names practice.

## F3 "Adding the arrows" (drawn, interactive)

- Placement: Core mechanism, continued: adding the arrows to see which forces cancel, after the paragraph that begins "The figure "Adding the arrows" lets you" (the section's last paragraph).
- Selector: "In-line four" / "In-line six" (nothing else: no three, no V-6, no single cylinder).
- Slider "Turn the crankshaft" 0° to 360° (crank angle of cylinder 1 from TDC), with a play button.
- Two end views side by side (stacked on a phone), each a clock face:
  - "Once per turn": one arrow per cylinder along its throw, labelled with its cylinder number, all the same length (solid lines).
  - "Twice per turn (a drawing aid: no part turns twice as fast)": one dashed arrow per cylinder, a quarter as long (rod ratio 4, stated), at twice its throw's angle; it turns twice as fast as the slider.
- Under each end view, a tip-to-tail panel that chains that view's arrows and draws the total, and a vertical bar "force on the engine" showing the height of the total (away from / toward the crankshaft). These two panels start covered, with a button "Show the sums" for each engine; the learner fills in the partly guided table (four at 45° and 90°) and the on-your-own six first. Covering is per engine and resets when the engine is switched.
- Side view strip: the cylinders in a row (1 at the front), each with a small up or down arrow for its force at the current angle (choice of "once per turn" or "twice per turn" arrows), and a plank-like indicator under the row labelled "rocking: none" (both engines rock nowhere; the indicator is there so the learner sees the mirror pairs). Mark the mirror pairs (four: 1 with 4, 2 with 3; six: 1 with 6, 2 with 5, 3 with 4) by matching outline patterns, not colour.
- Labels: crank angle, cylinder numbers, "once per turn" (primary inertia force), "twice per turn" (secondary inertia force), "total", "force on the engine", "rocking moment" (in the side strip's legend).
- Caption: "Each cylinder's force is the height of its arrow. For the in-line four the once-per-turn arrows cancel and the twice-per-turn arrows all point the same way; for the in-line six both sets close into triangles. Cylinder numbers are TM 9-8000's example."
- No names practice.

## F4 "A crankshaft twisting and springing back" (drawn, animated)

- Placement: Core mechanism, continued: twisting (torsional vibration) and the vibration damper, after the paragraph that begins "The figures "A crankshaft twisting and springing back"" (put F4, then F5, then F5b, in that order).
- Side view of a long six-throw crankshaft. At the rear end a flywheel, labelled "Flywheel (output end)"; at the front end a vibration damper, labelled "Vibration damper". A straight reference line painted along the shaft's surface from end to end.
- Animation (play / pause, and "One power stroke" button): a push arrow on a front crankpin; the painted line winds into a slight spiral (exaggerated, labelled "twist exaggerated many times"), the front end turning a little ahead of the flywheel end; then it unwinds and swings back past straight and settles. A small dial at each end shows how far that end is ahead of or behind steady turning: large at the front, almost none at the flywheel.
- Buttons "Push from a front cylinder" / "Push from a rear cylinder": the same push winds up more shaft (bigger twist) when it comes from the front cylinder (TM 9-8000: the cylinders furthest from the output cause it).
- No damper-failure mode; the damper is drawn as a part, not animated differently.
- Labels: Crankshaft, Crankpin, Main journal, Flywheel, Vibration damper, front, rear, torsional vibration.
- Source drawing for shape: the crankshaft with damper in TM 9-8000 Fig. 3-37 (left part), printed p. 3-23, PDF page 98, image 1 (redraw).
- Caption: "Each power stroke twists the crankshaft a little, and it springs back. The front end, furthest from the flywheel, swings most; that is where the vibration damper is fitted."
- No names practice.

## F5 "Inside a vibration damper" (drawn, animated)

- Placement: directly after F4.
- Two cross-sections, cut through the crankshaft's axis (half sections, hatched where cut), selectable "Rubber type" / "Friction type":
  - Rubber type (TM's bonded-rubber type): the hub fixed on the crankshaft's front end; a ring of rubber; the outer ring. Labels: Hub, Rubber isolator, Outer ring, Crankshaft (front end).
  - Friction type: the hub; the outer ring; the friction clutch between them, pressed by springs on adjusting screws. Labels: Hub, Friction clutch, Outer ring, Adjusting screw, Crankshaft (front end).
- Below each section, an end view of the same damper with a radial reference mark on the hub and one on the outer ring, lined up at rest.
- Control: "Sudden speed-up, then unwind" button. Rubber type: the hub's mark moves ahead, the outer ring's mark lags, the rubber between them drawn squeezed (sheared sector), then the hub falls back and the rubber gives back its stretch; label at the peak "rubber compressed: energy stored", then "energy given back". Friction type: the hub's mark moves ahead and the clutch surfaces slide past each other, label "clutch slips: the outer ring tends to keep its speed"; the marks end slightly offset.
- Show nothing about wear, damage, separation or inspection.
- Source drawing: TM 9-8000 Fig. 3-37, printed p. 3-23, PDF page 98, image 1 (bonded-rubber and friction-clutch types; redraw). TM labels the outer ring "damper"; this figure says "Outer ring" (plain words) to avoid naming a part after the whole device.
- Caption: "Two pieces, a hub on the crankshaft and an outer ring, joined by rubber or by a friction clutch. When the crankshaft's front end suddenly speeds up, the outer ring tends to keep its speed; the rubber is squeezed, or the clutch slips, and that absorbs the twisting."
- No names practice (three new part names).

## F5b "Vibration dampers, as the manual draws them" (photo figure from a drawing)

- Placement: directly after F5. Fold it.
- Source: TM 9-8000 Fig. 3-37 "Vibration Damper", printed p. 3-23, PDF page 98, image 1 (2112 x 2760 px). The same image also holds Fig. 3-38 (crankshaft lubrication passages) below; crop to the top part, about the first 1 640 px of height (the friction-clutch type's "FRICTION CLUTCH TYPE" label ends near y = 1 590), and check that no part of Fig. 3-38 is left in. Export with `tools/export_photos.py`.
- Caption: "TM 9-8000's drawing of three dampers on the front end of a crankshaft: riveted rubber, bonded rubber, and friction clutch. Its label 'damper' points to the outer ring."
- No names practice. The long labels of the riveted-rubber type are small at phone width; nothing in the lesson depends on reading them.

## Real photos

None available and none downloaded (owner's decision, 2026-12-13). Wish list, not acted on: the front of an in-line diesel engine with its vibration damper visible, from a source whose license allows redistribution.
