# L05 figure spec (for the figure builder)

Figure set: **FIG-L05** (lesson L05, `lessons/L05.md`). It has since been built from this spec, in `visuals/figures.json` and `visuals/l05-figures.js`, and approved by validation; where this spec and the built figures differ, the figures and their claims are the record. Build the set, its claims (`claims/FIG-L05.json`) and its validation as its own artifact, the way FIG-L01, FIG-L02 and FIG-L04 were built.

The lesson page refers to each figure by the exact title below, in quotes. Keep the titles word for word, or change the lesson text in the same commit.

## Rules for every figure

- Labels use only glossary terms (`glossary.json`) or plain words. Never "firing interval", "boxer", "flat engine", "firing TDC", "throw plane" or "cylinder numbering" as a label. Say "crank angle from the start of one power stroke to the next" where a label is needed for the spacing.
- Write cylinder numbers only as TM 9-8000 prints them on its own figures. Every caption that shows cylinder numbers or a firing order says they are TM 9-8000's example, not the learner's engine (whose firing order and numbering come from its manual).
- Never combine TM 9-8000's eight-cylinder V throw labels (Fig. 3-35: throws 1-5, 3-7, 2-6, 4-8) with its eight-cylinder V firing order (Fig. 2-26: 1-8-4-3-6-5-7-2). They use different cylinder numberings (claims L05-C24). No figure shows which V-8 cylinders share a crankpin together with that firing order.
- No figure may show an answer to a bank item (Q26-Q30) before the learner has tried it. In particular: no 130° or 150° push, no three-cylinder or twelve-cylinder power-stroke ring, no firing order 1-4-2-6-3-5, no "one cylinder not firing" mode.
- Degrees: show the ° sign; one cycle of a four-stroke is 720°. A ring that stands for 720° must say so on the figure.
- Strokes are drawn as exactly 180° each (the lesson's simplification), except the 145° useful push in "Power strokes around the 720° cycle".
- Colors for the four strokes and for the useful push: reuse L01's `cycle720` colors so the learner sees the same code.

## F0 "Measuring crank rotation, as the manual draws it" (photo figure, optional)

- Placement: Prerequisites taught here, after the paragraph that begins "This measure is the **crank angle**." Fold it (`fold`), as it repeats the clock-hand picture in the text.
- Source: TM 9-8000 Fig. 2-24, printed p. 2-18, PDF page 49, image 1 (US government work). Export with `tools/export_photos.py`; crop to the drawing of one throw at 0°, 90°, 180°, 270°, 360°.
- Caption (plain): one crank throw drawn at each quarter turn, with the degrees of crankshaft rotation counted from TDC. TM 9-8000 Fig. 2-24.
- No names practice.

## F1 "Three ways to line up the cylinders" (drawn, static comparison)

- Placement: Core definitions, after the paragraph that begins "**The big picture first.**"
- Shows three end views (looking along the crankshaft), side by side on a wide screen and stacked on a phone:
  1. In-line engine: one cylinder above the crankshaft, its connecting rod down to a crankpin. Note under it: "all cylinders in one row; each has its own crank throw".
  2. V-type engine: two cylinders leaning apart in a V (draw the angle 90°, labelled "90°" and "TM 9-8000's usual angle"), two connecting rods side by side on one crankpin. Label "bank" on each side.
  3. Horizontally opposed engine: two cylinders lying flat, 180° apart, on opposite sides of the crankshaft.
- Labels (all glossary terms): In-line engine, V-type engine, Bank, Horizontally opposed engine, Cylinder, Piston, Connecting rod, Crankpin, Crankshaft.
- Do not draw how the horizontally opposed engine's throws are arranged (our sources do not say; lesson says so). Draw only one cylinder pair on it.
- Radial engine is not drawn (lesson mentions it once and drops it).
- Source drawing for shapes: TM 9-8000 Fig. 2-41, printed p. 2-26, PDF page 57, images 2 (A in-line, C opposed) and 3 (B V-type, D radial). Redraw; no photo needed.
- No names practice: these designs are told apart by comparison (METHOD §14).
- Caption: "Each drawing looks along the crankshaft from one end. In a V-type engine two connecting rods share one crankpin, one from each bank."

## F3 "An in-line six crankshaft, from the side and from the end" (drawn, interactive)

- Placement: Core definitions, after the list of throw arrangements (the item beginning "*Twelve-cylinder V-type:*").
- Two linked views:
  - Side view: a six-throw crankshaft with main journals between throws; above each throw its piston and connecting rod in a cylinder, numbered 1 to 6 from left to right (TM 9-8000's numbering on its Fig. 3-35; caption says the learner's engine numbering comes from its manual).
  - End view: the crankshaft seen from the end as a clock face, with three hands 120° apart; each hand labelled with its two throws: "1 and 6", "2 and 5", "3 and 4". Label the angle between two hands "120°".
- Control: a slider or drag handle "Turn the crankshaft" (0° to 720°, with the crank angle shown in degrees). Both views move together: pistons rise and fall in the side view; the hands turn in the end view.
- Toggle: "Show pairs" colors each pair (1 and 6, 2 and 5, 3 and 4) in its own color in both views. Off by default, so the learner can find the pairs first.
- Do NOT show strokes, valves or the firing order on this figure. It shows only which pistons are at the same height; which one is about to fire is the lesson's reasoning point (Core mechanism, point 3), and showing strokes here would give away the partly guided practice.
- Labels: Crankshaft, Crank throw, Crankpin, Main journal, Piston, Connecting rod, TDC, BDC, crank angle (in degrees).
- Caption: "Throws 1 and 6 point the same way, so pistons 1 and 6 reach TDC together. So do 2 and 5, and 3 and 4. Cylinder numbers are TM 9-8000's example."

## F3b "Crank throws, as the manual draws them" (photo figure from a drawing, with names practice)

- Placement: Core definitions, directly after F3. Fold it.
- Source: TM 9-8000 Fig. 3-35, printed p. 3-21, PDF page 96, image 1 (US government work). Shows four-cylinder and six-cylinder in-line, V-6, V-8 and V-12 crankshafts with end views. Export with `tools/export_photos.py` (crop to the drawing; check it reads at phone width; if not, crop to the in-line four and six only and say so in the caption).
- Caption: "TM 9-8000's drawing of crankshafts for several engines, each with its end view. The V-8's throw labels use the manual's own cylinder numbering for this figure, which is not the one in its firing-order figure." Do not explain the V-6 (the lesson does not teach it).
- Names practice (a review set; names from Lesson 2, on a harder drawing):
  - Group: "On the manual's drawing"
  - Crank throw (also: throw)
  - Crankpin (also: rod journal; ask_also true)
  - Main journal
  - Flywheel, only if the drawing shows a flywheel or its mounting clearly; otherwise leave it out. Counterweight only if the drawing clearly shows one.
  - `where` texts in plain words of shape and position (as in FIG-L02's photo sets); confirm every part on the cropped image before adding it.
  - Closing line: "These are the parts from Lesson 2. Count the throws on the six-cylinder crankshaft, and find which ones point the same way."
- Not a names practice item: the end-view hands, the throw labels, the V-8.

## F2 "Power strokes around the 720° cycle" (drawn, interactive)

- Placement: Core mechanism, after the bullet list under "**What this does to the flywheel's job.**", before the paragraph that names the figure.
- One ring standing for 720° (label "one cycle: 720° of crank rotation, two turns"), 0° at the top. For the chosen number of cylinders, draw each cylinder's useful push as an arc of 145°, starting every 720 ÷ n degrees.
- Control: four buttons, "1 cylinder", "4 cylinders", "6 cylinders", "8 cylinders". Nothing else (no free number entry: other counts are bank items).
- Readout for the chosen count, in words and numbers, matching the lesson table:
  - 1: a power stroke every 720°; push 145°; gap 575°.
  - 4: every 180°; push 145°; gap 35°, four times per cycle.
  - 6: every 120°; push 145°; power overlap 25°.
  - 8: every 90°; push 145°; power overlap 55°.
- Gaps drawn as empty ring (label "no push"); overlaps drawn where two arcs lie side by side (label "power overlap", glossary term). Optionally a strip under the ring counting how many cylinders are pushing at each crank angle (0, 1 or 2).
- Arcs labelled by order of firing (first, second, ...), not by cylinder number, so this figure says nothing about any firing order.
- Caption: "Each colored arc is one cylinder's useful push, about 145° in TM 9-8000's example. The ring is the whole 720° cycle."
- No names practice.

## F2b "Power strokes, as the manual draws them" (photo figure from a drawing)

- Placement: Core mechanism, directly after F2. Fold it.
- Source: TM 9-8000 Fig. 2-26, printed p. 2-19, PDF page 50, image 1 (US government work). Shows concentric rings marked POWER 145°, the 25° and 55° overlaps and the firing orders 1-3-4-2, 1-5-3-6-2-4 and 1-8-4-3-6-5-7-2. Export with `tools/export_photos.py`.
- Caption: "TM 9-8000's drawing. Each circle stands for the whole 720° cycle, not one turn. The firing orders are the manual's examples."
- No names practice.

## F4 "Which stroke is each cylinder on?" (drawn, interactive chart)

- Placement: Worked examples and practice, after the paragraph beginning "Use the figure "Which stroke is each cylinder on?"" (in the partly guided in-line six).
- Six rows, top to bottom in firing order 1, 5, 3, 6, 2, 4 (TM 9-8000's six). Each row is a 720° bar divided into the four strokes (intake, compression, power, exhaust, 180° each, L01 colors), shifted 120° per place in the firing order. Row labels: "Cylinder 1", "Cylinder 5", and so on.
- A vertical pointer marks "now": cylinder 1 at TDC on the compression stroke. Readout per row: the stroke and how far the cylinder is from its own TDC on the compression stroke (for example "compression, 120° before its TDC on the compression stroke").
- Rows for cylinders 1, 5 and 6 are shown filled in. Rows for 3, 2 and 4 are covered; each has its own button "Uncover cylinder 3" (and so on). Uncovering one does not uncover the others.
- Optional, after all three rows are uncovered: a "Move the pointer" control (0° to 720°), and a marker for the 145° useful push on each row so the learner can count how many cylinders are pushing just after cylinder 1 passes TDC. Before all three rows are uncovered, the pointer is fixed and the push markers are hidden (the push count is a practice question).
- Do not offer an eight-cylinder mode: the V-8 is the learner's independent practice.
- Labels: Intake stroke, Compression stroke, Power stroke, Exhaust stroke, TDC on the compression stroke, TDC on the exhaust stroke, BDC, firing order, crank angle (in degrees).
- Caption: "TM 9-8000's six-cylinder example, firing order 1-5-3-6-2-4, with cylinder 1 at TDC on the compression stroke. Each stroke is drawn as 180°."

## Real photos

None of the photos already tracked under `visuals/photos/` shows a countable multi-throw crankshaft for this lesson. Wish list (not downloaded, not tracked; the owner decides):

- A six-throw crankshaft, side view, where all six throws can be counted and the pairs 1-6, 2-5, 3-4 seen. The local file `Albero_motore_6L_diesel_di_gruppo_elettrogeno.jpg` (public domain per its Commons page, not re-checked) is a candidate, but count the throws on the image before using it.
- An in-line and a V-type engine block seen from the end, to follow F1.
