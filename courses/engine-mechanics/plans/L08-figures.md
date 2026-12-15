# L08 figure spec (for the figure builder)

Figure set: **FIG-L08** (lesson L08, `lessons/L08.md`), to be built in `visuals/figures.json` and a new `visuals/l08-figures.js`, with its claims (`claims/FIG-L08.json`) and its validation as its own artifact, the way FIG-L05 to FIG-L07 were built. Written 2026-12-13 with the lesson text, before any review. The set has since been built from it and approved by validation; where this spec and the built figures differ, the figures and their claims are the record.

The lesson page refers to each figure by the exact title below, in quotes. Keep the titles word for word, or change the lesson text in the same commit. There are eleven: eight drawn figures the lesson teaches from, one photograph and two folded "as the manual draws it" figures.

| # | Title (exact) | Section heading | Kind |
|---|---|---|---|
| F1 | "One turn of the cam, one lift of the valve" | Core definitions | drawn, animated |
| F2 | "The rocker arm as a lever" | Core mechanism | drawn, slider |
| F3 | "What the spring must do, slow and fast" | Core mechanism, continued: the spring and engine speed | drawn, toggle |
| F4 | "Valve timing on a circle" | Worked examples and practice | drawn, toggle |
| F5 | "Two lobes for one cylinder" | Core mechanism, continued: where each lobe points | drawn, toggle |
| F5b | "Lobes on real camshafts" | Core mechanism, continued: where each lobe points | photo |
| F5c | "Valve timing, as the manual draws it" | Worked examples, continued: which valves can be checked (moved in round 1) | folded manual drawing |
| F6 | "What lash does to the valve's lift" | Core mechanism, continued: what lash changes | drawn chart, toggle |
| F7 | "Inside a hydraulic lifter" | Core mechanism, continued: the hydraulic lifter | drawn, two states |
| F7b | "The hydraulic lifter, as the manual draws it" | Core mechanism, continued: the hydraulic lifter | folded manual drawing |
| F8 | "Which valves are closed? Cylinder 1 at TDC on the compression stroke" | Worked examples, continued: which valves can be checked | drawn chart |

## Rules for every figure

- **Placement.** Each figure goes after the paragraph that names it and before the list or numbered steps it illustrates (the anchor sentences are given per figure). The learner reads a whole section, figures included, before the chat about it, so a figure must not show anything the section's practice or a bank item asks.
- **Labels** use only glossary terms (`glossary.json`) or plain words. New for this lesson, all in the glossary with sources: valve lift, opening point, closing point, duration, lifter body, plunger, check valve. Older terms used here: camshaft, cam lobe, lifter (also cam follower), pushrod, rocker arm, rocker shaft, valve, valve spring, valve seat, valve stem, valve head, cylinder head, valve lash (gap), valve overlap, valve timing, crank angle, TDC, BDC, firing order, hydraulic lifter.
- **Never write on a figure** (no catalogued source, or not standard in this course): "base circle" as a label (the entry still needs a source; write "round part of the cam"), "nose", "flank", "ramp", "heel", "lobe centreline", "lobe separation angle", "lobe separation", "rocker ratio", "valve float", "valve bounce", "pump-up", "leak-down", "bucket" or "bucket tappet", "lash adjuster" (except where printed inside a manual drawing), "plunger spring", "push rod cup" (except where printed inside a manual drawing), "IVO", "IVC", "EVO", "EVC" (the lesson does not teach the abbreviations).
- **Distinguish** intake from exhaust, and one part from another, by outline style, hatching or line pattern as well as colour: figures are inverted in dark theme. Use one convention throughout the set, for example intake solid outline and exhaust dashed outline, and say it in each key.
- **Numbers** only from the named source examples below, with the source in the caption: the DOE handbook's generic four-stroke diesel (ME-01 pp. 22-23, 25: intake opens 28° before TDC, fully closed 43° after BDC; exhaust opens 48° before BDC, fully closed 23° after TDC; overlap 51°) and the lesson's own made-up rocker example (30 mm and 45 mm, lifter rise up to 8 mm). Lift curve shapes, forces and spring sizes are illustrative and the caption says so. No lash values, clearances, spring data, speeds or timing for any real engine.
- **Captions** say when a drawing is a general example and not the learner's engine. The course does not know which engine the learner will work on: no caption may say "your engine".
- **Valves open downward.** Every drawing of an overhead-valve or overhead-camshaft engine has the valve head at the bottom, in the combustion chamber, held up against its seat by the spring; opening moves the head down, away from the seat, into the cylinder (Heywood Fig. 6-12, p. 220, page image checked; DOE ME-01 p. 22, "pushes the intake valve downward"; TM 9-8000 Definition of Terms "Rocker Arm"). **Do not copy the orientation of TM 9-8000 Figs. 2-9, 2-53 or 2-54** (PDF pages 37, 65, 66): they draw flathead engines whose valve sits beside the cylinder with the cam below and opens upward. Use them only for the cam's shape and the words "valve begins to open" and "valve finishes closing".
- **One valve geometry.** Any valve and seat drawn (F1, F2, F7 if it shows the valve) must have the same shape as FIG-L07's valves, so drawings across the two lessons cannot disagree: valve head at the bottom, widest at its cylinder-side face with a short straight edge there; the face sloping inward going up toward the stem; the seat the matching slope in the head, narrowing going up to the port. FIG-L07 already has this shape in one place in `visuals/l07-figures.js`, with tests in `tools/test_fig_l07.py`. How to reuse it (calling it, or moving it to a shared module) is the builder's choice; changing shared code means coordinating with FIG-L07's review, so ask first.
- **Parts lists.** Every drawn figure has a folded, keyboard-reachable list under it, "List of the parts drawn, with what each does", one entry per part drawn in the current state, worded as the lesson teaches it, and none giving a bank or practice answer (see "Never show").
- **Never show (bank answers, Q44-Q50), on the figure, in hovers, in parts lists or in captions:**
  - Q44: Heywood's Fig. 6-14 timing (16, 48, 52, 12), any duration of 244, overlap of 28 or 122 cam degrees; any timing of a gasoline engine.
  - Q45: a rocker arm with a gap at either end; any comparison of a gap at the pushrod end with one at the valve end; a control for the arm lengths or their ratio; the numbers 1.6, 5 mm, 0.4 mm, 7.6, 0.25 or 7.36.
  - Q46: any engine speed other than "slow" and "twice as fast"; 1.5 times, 2.25 times, a spring margin of 1.8; a stiffer or stronger spring option; friction.
  - Q47: TM 9-8000's timing worked into lobe positions (218 crank or 109 cam degrees); an exhaust period shifted later (208, 104, overlap 83); the lobe spacing of a four-cylinder engine (180 crank, 90 cam degrees between cylinders); any TM or Heywood option in F5.
  - Q48: any four-cylinder valve chart, the firing order 1-3-4-2 with valve timing, or the DOE timing on a four.
  - Q49: a lash size control or a "more lash" state; overlap changing with lash; a hydraulic lifter with no oil under the plunger, a plunger sunk in its body, or a check valve that does not seal; any noise symbol.
  - Q50: a valve held off its seat when hot; parts growing with heat; a gap that closes as the engine warms; a burnt valve; gas leaking past a valve face; "tight" against "loose" lash.
- **Never show (practice and Explore answers):**
  - Session-1 partly guided practice: TM 9-8000's durations and overlap (279, 303, 73, 36.5). F4 shows the DOE example only. TM's own ring drawing (F5c) is placed in session 2.
  - Session-1 on your own: the DOE two-stroke exhaust valve (82°, 91°, 53° after BDC, 142).
  - Session-2 partly guided: TM's timing on the six-cylinder chart (F8 has no timing choice).
  - Session-2 on your own: the second crank position (F8 has no "turn one turn" control and no cylinder 6 at TDC on compression).
  - Explore questions: moving the rocker shaft so the pushrod side is longer (F2 has no pivot control); which part stops the valve and which stops the lifter at the end of the falling side (F3 does not draw the landing); a lifter whose oil has drained while standing (F7).
- Manual drawings are hard to read at phone width: they are folded extras, and no drawn figure may depend on reading a manual drawing's small print.

## F1 "One turn of the cam, one lift of the valve" (drawn, animated)

- **Placement:** Core definitions, after the paragraph that begins "The figure "One turn of the cam, one lift of the valve"", before the list of definitions.
- **Left panel, the mechanism:** an overhead camshaft acting directly on the valve (the simplest layout, so the valve lift is the lobe's own lift; the lesson's Core mechanism says so). From the top: the camshaft with one cam lobe; under it a lifter sitting on the top of the valve stem; the valve spring between the cylinder head and a retainer at the top of the stem; the valve stem going down through the head; the valve head at the bottom against its seat; the combustion chamber below. Drawn with no lash gap; the caption says the gap comes later in the lesson.
- **Right panel, the lift chart:** valve lift (up the chart) against camshaft degrees (along the bottom, 0 to 360), with a second scale under it in crankshaft degrees (0 to 720: each camshaft degree is two crankshaft degrees). A moving dot and a vertical line follow the current angle.
- **Control:** slider "Turn the camshaft", 0° to 360°, with play and pause; readouts "Camshaft: N°" and "Crankshaft: 2N°". Round 1: both angles start where the slider starts, an arbitrary point, not TDC, and the note and the chart's description say so (the lesson's count makes 360 the TDC between exhaust and intake, where this chart puts the lobe's top).
- **Rule (exact for the drawing, illustrative shape):** lift L(θ) = Lmax × (1 + cos(π(θ − θc) / h)) / 2 for |θ − θc| < h, else 0, where θ is the camshaft angle, θc the angle at which the lobe's top is under the lifter, and h half the open period in camshaft degrees. Use h = 62.75 (so the open period is 125.5 camshaft degrees = 251 crankshaft degrees, the DOE example's duration; say so in the caption) and draw Lmax at any convenient size: no lift number is shown. The lobe outline is drawn so that the lifter's displacement equals L(θ) when the camshaft is turned to θ (the builder can make the lobe's outline from L by placing the lifter's flat face at distance r0 + L(θ) from the camshaft's center along the lifter's line; flat-faced follower). The shape is a smooth hump, the same on both sides; the caption says it is not any engine's lobe.
- **Labels:** Camshaft, Cam lobe, "round part of the cam", Lifter, Valve spring, Valve, Valve seat, Cylinder head. On the chart: Valve lift, maximum valve lift (at the hump's top), Opening point and Closing point (where the hump leaves and returns to zero), and Duration (a span arrow between them).
- **Physical facts to check against the drawing:**
  1. The camshaft is above the lifter; the lifter rests on the top of the valve stem; the valve head is at the bottom, inside the combustion chamber, against its seat.
  2. When the lobe turns toward the lifter, the lifter and the valve move **down**; the valve head moves down, away from its seat, into the combustion chamber. When the round part of the cam is under the lifter, the valve is closed and does not move.
  3. The spring is squeezed more as the valve opens (it gets shorter) and pushes the valve back up to its seat as the lobe turns away.
  4. The valve head is wider than the opening of the port above the seat (it cannot pass up through it). The valve stem is narrower than the lifter.
  5. The camshaft turns one way only (clockwise as drawn; say "as drawn": the direction is not a fact about engines); the lifter moves straight up and down only, never sideways.
  6. The chart's hump is at its top exactly when the top of the lobe points at the lifter; the dot's height equals the valve's drawn displacement.
  7. The crankshaft readout is always twice the camshaft readout (four-stroke; TM 9-8000 para 2-9).
  Compare against: TM 9-8000 Fig. 2-38 view A (PDF page 56, image 1: overhead camshaft acting through a lifter on the valve; correct orientation) and Heywood Fig. 13-23 type I (p. 737, reference only; do not copy or trace Heywood). Use TM Fig. 2-54 right panel (PDF page 66) only for where "valve begins to open" and "valve finishes closing" sit on the lobe, not for orientation (flathead).
- **Caption:** "One valve opened directly by an overhead camshaft. The valve's lift follows the lobe's shape: zero while the round part of the cam is under the lifter, most at the top of the lobe. The open period is drawn as 125.5 camshaft degrees, which is 251 crankshaft degrees, the duration in the DOE handbook's example; the shape of the hump is illustrative. Drawn without the lash gap, which comes later in the lesson."
- **Never show:** two valves, overlap, TDC or BDC marks (timing against the piston is F4's job), any numbers of lift.
- No names practice (the names are L01's and L07's; the four chart names are taught by the list under the figure).

## F2 "The rocker arm as a lever" (drawn, slider)

- **Placement:** Core mechanism, after the paragraph that begins "From the lobe to the valve, link by link." and before the numbered steps "Follow one opening on a pushrod engine".
- **Drawing:** side view of a pushrod engine's rocker arm (camshaft in the block, as L07's figure "Three ways from cam to valve", panel 1). The rocker shaft is between the two ends. On one side, the pushrod's top end pushes **up** on the rocker arm; on the other side, the rocker arm's end pushes **down** on the top of the valve stem. Under the pushrod (drawn shortened, with a break line), the lifter on the cam lobe. The valve, spring and head section below the valve end, valve closed at rest.
- **Lengths (the lesson's made-up example):** pushrod side 30 mm and valve side 45 mm from the rocker shaft's center, drawn to scale with each other; a small dimension line on each side, labelled "30 mm" and "45 mm" with "made-up lengths" in the caption.
- **Control:** slider "Lifter rise", 0 to 8 mm; readouts "Lifter rise: x mm" and "Valve lift: 1.5x mm" (rounded to 0.1 mm). No other control.
- **Rule (exact for the drawing):** the arm turns by φ = asin(x / 30) about the rocker shaft's center; the pushrod end rises x; the valve end goes down 45 sin φ = 1.5x. Draw both ends moving along their arcs (the arm is rigid). The readout uses 1.5x, the lesson's formula.
- **Labels:** Rocker arm, Rocker shaft, Pushrod, Lifter, Cam lobe, Valve, Valve spring; "pushrod side" and "valve side" (plain words) on the two arm lengths.
- **Physical facts to check:**
  1. The rocker shaft is between the pushrod end and the valve end (a centre-pivot rocker, as TM 9-8000's "Rocker Arm" definition and Fig. 3-60 image 2, PDF page 110, show for pushrod engines).
  2. When the lifter rises, the pushrod moves **up**, the pushrod end of the arm moves **up**, the arm turns about the shaft, and the valve end moves **down**, pushing the valve **down** into the cylinder (DOE ME-01 p. 22).
  3. Both ends turn through the same angle; the valve end, farther from the shaft, moves farther: at every slider position the valve lift is exactly 1.5 times the lifter rise.
  4. The valve side is drawn longer than the pushrod side (45 against 30), as in the lesson's example; the caption says real lengths come from the maker.
  5. The spring gets shorter as the valve opens.
  6. The lifter is above the camshaft and moves straight up.
  Compare against: TM 9-8000 Fig. 2-37 (PDF page 55, image 3: camshaft in block with pushrod and rocker) and Fig. 3-60 image 2 (PDF page 110). Heywood Fig. 13-23 type V (p. 737) for the arrangement only, not to copy.
- **Caption:** "A rocker arm turns on its shaft, so both ends turn through the same angle and the end farther from the shaft moves farther. With the made-up lengths of the lesson's example (30 mm and 45 mm), the valve moves 1.5 times as far as the lifter. Real rocker arms' lengths come from their maker."
- **Never show:** a gap anywhere (Q45); a control for the lengths or the shaft's position (Q45; Explore); any lifter rise of 5 mm being singled out.
- No names practice.

## F3 "What the spring must do, slow and fast" (drawn, toggle)

- **Placement:** Core mechanism, continued: the spring and engine speed, after the paragraph that begins "The figure "What the spring must do, slow and fast"", before "Why a force is needed at all".
- **Left, a small sketch:** a cam lobe a little before its top (as built: 12 camshaft degrees before, still rising; changed from 'just past the top' because there the parts are already coming back, which would make 'still moving away from the cam' false) under a lifter (pushrod engine, lifter above the camshaft), the pushrod and rocker arm above, the valve and spring. A hollow arrow on the moving parts labelled "still moving away from the cam"; a solid arrow from the spring labelled "spring pushes them back". Static.
- **Right, two bars** at one moment near the top of the lobe: "force the spring gives" and "force needed to turn the parts back". No numbers on the axis.
- **Control:** toggle "Engine speed: slow / twice as fast".
  - Slow: the needed bar is drawn at 1 unit, the spring bar at 2 units (illustrative; the spring comfortably exceeds the need).
  - Twice as fast: the needed bar grows to exactly 4 units (4 = 2 × 2, the lesson's rule); the spring bar is unchanged at 2 units. The part of the needed bar above the spring bar is hatched, with the note "more than the spring gives: the lifter would leave the lobe".
- **Rule:** needed force ∝ (engine speed)², drawn exactly as 1 and 4; spring force independent of speed (Hooke's law: depends on how far the spring is squeezed, OpenStax sec. 5.3, p. 211). The sizes 1 and 2 are illustrative; say so.
- **Labels:** Cam lobe, Lifter, Pushrod, Rocker arm, Valve, Valve spring.
- **Physical facts to check:**
  1. The lifter is near the top of the lobe, a little before it, where the parts are still moving away from the cam but are being slowed (for a smooth symmetric lift the slowing runs from the middle of the rising side to the middle of the falling side).
  2. The spring's arrow points toward closing the valve (up on the valve, so down through the train onto the lobe). Round 1: drawn under the retainer, outside the coils, its tip on the retainer's underside. The pushrod's round end touches the rocker arm (F2 and F3).
  3. The spring bar is the same height in both states; only the needed bar changes, by exactly four times.
  4. The valve is open in the sketch (the lobe is near its top), head down from its seat.
- **Caption:** "Near the top of the lobe the parts are still moving away from the cam, and only the spring can turn them back. At twice the speed the same lobe asks for four times the force; the spring gives the same force as before. Bar sizes are illustrative."
- **Never show:** any other speed ratio (Q46); a stiffer spring (Q46); the valve landing on its seat (Explore); what happens to the valve's timing when the lifter leaves the lobe.
- No names practice.

## F4 "Valve timing on a circle" (drawn, toggle)

- **Placement:** Worked examples and practice, after the paragraph that begins "The figure first." and before "Worked example: the DOE handbook's diesel".
- **Drawing:** a circle for the crankshaft's position, TDC at the top and BDC at the bottom, with an arrow round it showing clockwise turning (as TM 9-8000 Fig. 2-55 draws it). Two arcs at different radii: the intake's open period (one outline style) and the exhaust's (another), each with its opening point and closing point marked and numbered in degrees. The overlap is shaded where the two arcs cover the same angle near TDC.
- **Numbers (DOE ME-01 pp. 22-23, 25):** intake opens 28° before TDC, fully closed 43° after BDC; exhaust opens 48° before BDC, fully closed 23° after TDC; overlap 51°. Show the durations 251° and 251° and the overlap 51° in a small key (the worked example states them).
- **Control:** toggle "DOE example / Intake opens 10° earlier" (worked example step 5). In the second state the intake's opening point is 38° before TDC, the intake duration 261° and the overlap 61°; the exhaust arc is unchanged.
- **Rule (exact):** angles measured round the circle from TDC, clockwise positive. With clockwise turning, "before TDC" lies to the left of the top and "after TDC" to the right; "before BDC" lies on the right just above the bottom and "after BDC" on the left just above the bottom. Intake arc: from −28° (left of TDC) clockwise through TDC and BDC to 180° + 43° = 223° (left, above BDC): 251° of arc. Exhaust arc: from 180° − 48° = 132° (right, above BDC) clockwise through BDC and round the left side, through TDC, to 360° + 23° (right of TDC): 251° of arc. Overlap: from −28° to +23° about TDC.
- **Physical facts to check against TM 9-8000 Fig. 2-55 (PDF page 67, image 1, page image checked):** the intake opens left of TDC and the exhaust closes right of TDC; the exhaust opens on the lower right; the intake closes on the lower left; the arrow turns clockwise; each arc passes through one dead centre on the way (intake through TDC then BDC; exhaust through BDC then TDC).
- **Labels:** TDC, BDC, Opening point, Closing point, Duration, Valve overlap; "intake" and "exhaust" in plain words in the key. Round 1: each number has a thin arc from the dead centre it counts from (as TM's drawing has); no dotted inner circle.
- **Caption:** "The DOE handbook's generic four-stroke diesel example: when each valve opens and closes, as crankshaft positions round a circle. The handbook says its timing marks vary from engine to engine; every engine's own timing comes from its manual."
- **Never show:** TM 9-8000's numbers (session-1 partly guided practice), Heywood's (Q44), a two-stroke engine (on your own), lobe angles (session 2).
- No names practice.

## F5 "Two lobes for one cylinder" (drawn, toggle)

- **Placement:** Core mechanism, continued: where each lobe points, after the big-picture paragraph's figure paragraph, before "The method". F5b follows it at the same place; F5c moved in round 1 (see F5c).
- **Panel 1, one cylinder:** the camshaft drawn end-on, with the intake lobe and the exhaust lobe of one cylinder drawn over each other in their two outline styles (as if looking along the shaft). A line from the camshaft's center through each lobe's top, and the angle between the lines marked in camshaft degrees. Two lifters above the camshaft (pushrod engine), drawn as small blocks, so "the lobe's top under the lifter" can be seen.
- **Control:** three states, "Valves at the dead centres (90°)" (round 1: was "Textbook cycle"), "DOE example (100°)", "DOE, intake opening 10° earlier (97.5°)". A second control, slider "Turn the camshaft in the left drawing", turns both lobes together and shows which lifter is being lifted; the note says the six-cylinder drawing stays still.
- **Rule (exact, from the lesson's method):** the angle between the lobe tops in camshaft degrees is half the distance between the middles of the two open periods in crankshaft degrees: textbook (450 − 270)/2 = 90; DOE (457.5 − 257.5)/2 = 100; DOE changed (452.5 − 257.5)/2 = 97.5. The lobes are assumed symmetric (say so in the caption). The lobe outline is F1's.
- **Panel 2, six cylinders:** the intake lobes of TM 9-8000's example six-cylinder engine (firing order 1-5-3-6-2-4, TM Fig. 2-26), end-on, each a short line from the center to its lobe's top, labelled with its cylinder number. Each cylinder's lobe is 60 camshaft degrees round from the one before it in the firing order (720 / 6 = 120 crankshaft degrees, halved). Static.
- **Physical facts to check:**
  1. With the camshaft turning clockwise as drawn, the exhaust lobe reaches its lifter first; the intake lobe sits the stated angle behind it, against the direction of turning (the exhaust's middle comes 200 crankshaft degrees before the intake's in the DOE example).
  2. In panel 2, going against the direction of turning from cylinder 1, the labels read 1, 5, 3, 6, 2, 4, 60° apart; cylinder 6 is opposite cylinder 1 (half a turn).
  3. Both lifters move only up and down; a lifter rises only when its own lobe is under it.
  4. The angle shown in each state equals the rule above exactly.
- **Labels:** Camshaft, Cam lobe, Lifter; "intake lobe" and "exhaust lobe" in plain words; the angle.
- **Caption:** "Where one cylinder's two lobes point, from its valve timing, assuming each lobe is symmetric so that its top meets the lifter at the middle of the valve's open period. A quarter turn for valves that open and close exactly at the dead centres; 100 camshaft degrees for the DOE handbook's example. Below: the intake lobes of TM 9-8000's example six, 60 camshaft degrees apart in the firing order. Not any engine's camshaft."
- **Never show:** TM's or Heywood's timing as an option (Q47; the partly guided practice on Heywood's typical timing); the whole camshaft turned against the crankshaft (Q47, since round 1); a four-cylinder engine (Q44, Q48); lobe angles in crankshaft degrees beside the camshaft ones for TM's timing.
- No names practice.

## F5b "Lobes on real camshafts" (photo)

- **Placement:** after F5, same anchor.
- **Photo:** `Cylinder_head_of_1KD-FTV.JPG` (1920 × 1280) from `sources/files/commons-photos/`. Its `_meta.json` entry says CC BY-SA 3.0, author Игоревич (Commons user), description "Toyota 1KD-FTV diesel head on the engine, cam cover off: two camshafts with lobes, journals, bearing caps and drive gears". **Before export, open its Commons page (https://commons.wikimedia.org/wiki/File:Cylinder_head_of_1KD-FTV.JPG) and confirm the license, the author's attribution and the file's SHA-1 against the local file**; record the SHA-256 in the figure's `sha256` and export with `tools/export_photos.py`. Do not use it if any of these does not match.
- **Crop:** the two camshafts, about x 0-1920, y 230-900 of the original (check at full resolution), leaving out the exhaust manifold studs at the bottom.
- **Labels (only parts positively identified on the photo):** Camshaft (one label on each of the two shafts), Cam lobe (two or three lobes, chosen where the lobe's raised side is clearly visible). Do not name intake or exhaust camshafts, the bearing caps, the gears at the right-hand end, the injector pipes or anything else unless the builder can identify it with certainty from the Commons description and the image; a caption phrase is enough for context.
- **Caption:** "A Toyota 1KD-FTV diesel's cylinder head with its cam cover off, according to the photo's description: two overhead camshafts, with their lobes pointing in different directions. Photo: Игоревич, CC BY-SA 3.0, via Wikimedia Commons." (Confirm the engine and fuel from the Commons description before keeping them in the caption.)
- No names practice (two names).
- **Other candidates, not recommended:** `Honda_GX_160_Nockenwelle.jpg` (CC0, single-cylinder gasoline engine's camshaft with its two lobes: ideal for "two lobes for one cylinder"), but CC0 is not among `quality.PHOTO_LICENSES`, and German labels with arrows are baked into the image over the lobes and cannot be cropped out; use only if the owner approves the license and a clean version exists. `Nockenwelle1.jpg` (CC BY-SA 3.0, sectioned gasoline overhead-camshaft head): its lifters are the kind called bucket tappets, a word without a source here; not needed.

## F5c "Valve timing, as the manual draws it" (folded manual drawing)

- **Placement:** (round 1) Worked examples, continued: which valves can be checked, after the paragraph that introduces the partly guided problem on TM's timing, which it serves; still after all of session 1. Folded.
- **Source:** TM 9-8000 Fig. 2-55 "Valve Timing Diagram Showing Valve Overlap", printed p. 2-36, PDF page 67, image 1 (1472 × 910 px, whole image). US government work: license "Public domain (US government work)". Export with `tools/export_photos.py`.
- **Why here and not in session 1:** the drawing prints TM's durations (279, 303) and overlap (73), which are the answers to session 1's partly guided practice. In session 2 that practice is done.
- **Caption:** "TM 9-8000's drawing of its example valve timing on a circle, the example you worked in the first session and use again here: intake 28° before TDC to 71° after BDC, exhaust 78° before BDC to 45° after TDC, 73° of overlap."
- **Labels:** none of ours, or at most TDC and BDC if the manual's print is too small.
- No names practice.

## F6 "What lash does to the valve's lift" (drawn chart, toggle)

- **Placement:** Core mechanism, continued: what lash changes, after the paragraph that begins "The figure "What lash does to the valve's lift"", before "What the gap changes".
- **Chart:** lift against crankshaft degrees (along the bottom; axis title as built "crankshaft degrees (arbitrary start)"). Two curves: "lifter rise, passed on" (the movement that would reach the valve with no gap: the lifter's rise times the rocker arm's lever, as in F2) as a thin dashed line, and "valve lift" as a thick solid line.
- **Control:** toggle "No gap / With a gap". With no gap the two curves are the same. With a gap, the valve lift curve is the dashed curve lowered by the gap and cut off at zero.
- **Rule (exact for the drawing, illustrative shape):** passed-on rise P(θ) = F1's hump in crankshaft degrees; valve lift V(θ) = max(0, P(θ) − g), with g one fixed illustrative gap, drawn at about one tenth of the hump's height so the effect is visible (say in the caption that it is drawn far too large). Mark on the "With a gap" state: the point where P starts rising and the later point where V starts ("opening point"); the point where V returns to zero and the later point where P does ("closing point"); the lift lost at the top (a short arrow of length g).
- **Physical facts to check:**
  1. With the gap, the valve starts to open later than the lifter starts to rise, and finishes closing earlier than the lifter finishes coming down (DOE ME-01 p. 25: the follower starts rising 9 crankshaft degrees before the valve leaves its seat in its two-stroke example).
  2. The valve's maximum lift is lower than the passed-on rise by exactly the gap as it is measured at the valve (the drawing's one gap); both peaks are at the same crankshaft angle. Round 1: no figure text states this as a rule for a gap anywhere in the valve train (Q45(e)).
  3. The valve lift is never negative and never above the dashed curve.
  4. Both curves are symmetric about the peak.
- **Labels:** Valve lift, Opening point, Closing point, valve lash (gap).
- **Caption:** "The lifter must take up the gap before the valve moves, so the valve opens later, closes earlier and lifts less than the lobe alone would make it. Drawn with one gap at the valve, far larger than real; shapes illustrative; the crankshaft degrees count from an arbitrary start. The lash value, where it is set and whether hot or cold come from the engine's manual."
- **Never show:** a gap-size control, a second gap size or "more lash" (Q49); a second valve or the overlap (Q49); anything about heat or growth (Q50); a gap at the pushrod end compared with the valve end (Q45).
- No names practice.

## F7 "Inside a hydraulic lifter" (drawn, two states)

- **Placement:** Core mechanism, continued: the hydraulic lifter (its own section since round 1), after the big-picture paragraph and before the names list (Lifter body, Plunger, Check valve).
- **Drawing:** a hydraulic lifter cut in half lengthwise, standing on a cam lobe, with the round bottom end of a pushrod resting in a seat that closes the top of the plunger (TM's Fig. 3-56 draws a cup there; round 1: the rod hung free in an open cup before), in both states. The plunger is cut and hatched like the body. Inside the hollow lifter body: the plunger, a close sliding fit; at the bottom of the plunger a small check valve drawn as a ball over a hole; the space under the plunger; an oil feed hole in the side of the body lined up with an oil passage in the engine; a passage into the plunger. Oil drawn with one fill pattern.
- **States (buttons):**
  1. "Filling: round part of the cam under the lifter": oil arrows from the engine's passage into the body, into the plunger, through the hole pushing the check valve (a ball here) off its seat, into the space under the plunger; the plunger is up against the pushrod; no gap anywhere.
  2. "Lifting: the lobe pushes the body up": the check valve (a ball here) is on its seat; the oil under the plunger is trapped (pattern darker), marked "trapped oil: a solid link"; the whole lifter, plunger and pushrod move up together; the oil feed hole has moved up off the engine's passage (only if TM's drawing shows this; otherwise do not draw the feed hole moving).
- **Labels:** Lifter body, Plunger, Check valve, Pushrod, Cam lobe; "oil from the engine's lubrication system", "trapped oil" in plain words.
- **Physical facts to check against TM 9-8000 Fig. 3-56 (PDF page 108, image 1, page image checked) and para 3-13 h(2):**
  1. The lobe is below the lifter; the lifter body touches the lobe; the plunger is inside the body, above the space; the pushrod sits on the plunger at the top.
  2. The check valve is between the inside of the plunger and the space under it; oil reaches the space only through it.
  3. In "Filling", the check valve's ball is off its seat and oil moves into the space; in "Lifting", it is on its seat and the space's oil cannot leave.
  4. The plunger is narrower than the inside of the body and slides in it; the ball is smaller than the plunger's bore.
  5. When the lobe lifts the body, the plunger and pushrod rise by the same amount as the body (solid link).
  6. Do not draw the spring TM labels "plunger spring" (TM does not say what it does); leave the space under the plunger open.
- **Caption:** "A hydraulic lifter, after TM 9-8000's description: oil from the engine fills the space under the plunger through a check valve; when the lobe lifts the lifter, the check valve closes and the trapped oil makes the lifter one solid piece. The pushrod rests in a seat closing the plunger's top. The steady oil supply keeps the clearance at zero. A general example."
- **Never show:** a lifter without oil, a plunger sunk into its body, oil leaking out, a check valve that does not seat (Q49, Explore); noise symbols (Q49).
- No names practice (three names; the lesson checks them in passing).

## F7b "The hydraulic lifter, as the manual draws it" (folded manual drawing)

- **Placement:** directly after F7. Folded.
- **Source:** TM 9-8000 Fig. 3-56 "Hydraulic Tappets", printed p. 3-33 (check the printed number on the page), PDF page 108, image 1 (2112 × 1385 px, whole image). US government work. Export with `tools/export_photos.py`. The drawing shows two views, "VALVE OPEN" and "VALVE CLOSED", with numbered oil passages 1 to 3 and the labels LIFTER BODY, PLUNGER, PUSH ROD CUP, CHECK VALVE, CHECK VALVE RETAINER, PLUNGER SPRING.
- **Caption:** "TM 9-8000's drawing of a hydraulic lifter, open and closed. Oil enters through passages 1, 2 and 3. Its labels include parts this lesson does not name; the three the lesson uses are the lifter body, the plunger and the check valve."
- **Labels of ours:** none, or Lifter body, Plunger and Check valve hovers on the manual's own labels.
- No names practice.

## F8 "Which valves are closed? Cylinder 1 at TDC on the compression stroke" (drawn chart)

- **Placement:** Worked examples, continued: which valves can be checked, after the paragraph that ends "with each valve's open period from the DOE timing", before "Worked example: the DOE timing on the six".
- **Chart:** six rows, one per cylinder, in the firing order 1, 5, 3, 6, 2, 4 (TM 9-8000 Fig. 2-26). Along the bottom, crankshaft degrees (as built −300 to +300, narrowed from −360 to +360 so that the second crank position, one turn on, cannot be read off the chart), 0 where cylinder 1 is at TDC on its compression stroke, with "now" a vertical line at 0 (at +20 with the toggle), where cylinder 1 is at TDC on its compression stroke. In each row, two bars for the times its intake valve and its exhaust valve are open (two outline styles), repeating every 720°.
- **At the "now" line, for each valve:** "open", or, for a closed valve, "closed N° ago, opens in M°" (crankshaft degrees since it finished closing and until it next begins to open). No threshold and no "safe" or "unsafe" marks: the lesson leaves close calls to the manual, and the figure must not invent a margin.
- **Optional control:** toggle "Now / Crank turned 20° too far" (worked example step 5): the "now" line moves 20° to the right; cylinder 4's exhaust then shows "open". As built after approval: the 20° state's caption begins "The crank turned 20° too far: every cylinder's position (crank degrees after its own TDC on the compression stroke) grows by 20", and the key's line reads "now: where the crankshaft is (0° is cylinder 1 at TDC on its compression stroke)", true in both states.
- **Rule (exact):** cylinder k places after cylinder 1 in the firing order (k = 0 to 5) is at θk = (−120 k) mod 720 crankshaft degrees after its own TDC on the compression stroke (L05). On that count the DOE intake is open from 332 to 583 and the exhaust from 132 to 383 (open strictly between the two numbers). An event at count E for that cylinder is drawn at ((E − θk + 360) mod 720) − 360 on the chart's scale. For a closed valve, "closed (θk − close) mod 720 ago, opens in (open − θk) mod 720". With the 20° toggle, use θk + 20.
- **Readouts to check (solved by script):**

  | Cylinder (θ) | Intake | Exhaust |
  |---|---|---|
  | 1 (0) | closed 137° ago, opens in 332° | closed 337° ago, opens in 132° |
  | 5 (600) | closed 17° ago, opens in 452° | closed 217° ago, opens in 252° |
  | 3 (480) | open | closed 97° ago, opens in 372° |
  | 6 (360) | open | open |
  | 2 (240) | closed 377° ago, opens in 92° | open |
  | 4 (120) | closed 257° ago, opens in 212° | closed 457° ago, opens in 12° |

  With the crank 20° too far: every "ago" grows by 20 and every "opens in" shrinks by 20, cylinder 4's exhaust is open, and cylinder 6's exhaust is still open (it closes at 383; cylinder 6 is at 380).
- **Physical facts to check:** each row's bars are the row above's pattern shifted 120° to the right (a cylinder later in the firing order reaches each event later); every intake bar and every exhaust bar is 251° long; within a row the intake bar starts 28° before that cylinder's TDC between its exhaust and intake strokes and the exhaust bar ends 23° after it, so they overlap by 51° there; cylinder 6's row has both bars crossing the "now" line.
- **Labels:** TDC, Firing order, Valve overlap; "intake open" and "exhaust open" in the key.
- **Caption:** "TM 9-8000's example six (firing order 1-5-3-6-2-4) with the DOE handbook's example timing on every cylinder, cylinder 1 at TDC on its compression stroke. A valve's lash can be checked only with its lifter on the round part of the cam; how close to an opening or closing is too close, and which valves to check at which position, come from the engine's manual."
- **Never show:** TM's timing (partly guided practice); the crank one turn on, or cylinder 6 at TDC on compression (on your own); a four-cylinder engine (Q48).
- No names practice.

## Real photos: what each candidate is for, and what to verify

Every candidate's metadata in `sources/files/commons-photos/_meta.json` is unverified for this use. Before using any photo: open its Commons page, confirm the license and author, compare the local file's SHA-1 with the one Commons shows, record the SHA-256 in the figure's `sha256`, and add it through `tools/export_photos.py`. The license must be one of `quality.PHOTO_LICENSES` (CC BY-SA 3.0, CC BY-SA 4.0, Public domain, Public domain (US government work)). Name on a photo only parts that can be positively identified on it.

| File | License (per `_meta.json`, unverified) | Use | Notes |
|---|---|---|---|
| `Cylinder_head_of_1KD-FTV.JPG` | CC BY-SA 3.0 | F5b | Two overhead camshafts with lobes, cam cover off. Label camshafts and lobes only. |
| `Honda_GX_160_Nockenwelle.jpg` | CC0 (not in the allowed list) | Not used unless the owner approves | One camshaft, two lobes, gear; German labels and arrows baked in over the lobes. |
| `Nockenwelle1.jpg` | CC BY-SA 3.0 | Not used | Sectioned gasoline overhead-camshaft head; lifter kind has no sourced name here. |

No licensed photo of a hydraulic lifter, a feeler gauge in a valve gap or a camshaft out of a diesel was found among the catalogued photos; F7 and F7b do without one.

## Manual drawings (US government works)

- TM 9-8000 Fig. 2-55 (PDF page 67, image 1, 1472 × 910): F5c, session 2 only.
- TM 9-8000 Fig. 3-56 (PDF page 108, image 1, 2112 × 1385): F7b.
- Not used, and why: Figs. 2-9, 2-53 and 2-54 (PDF pages 37, 65, 66) draw flathead engines with the valve opening upward, which would contradict every other valve drawing in the course; Fig. 2-54 also prints the duration 279, a session-1 practice answer. Fig. 2-56 (PDF page 67, image 2: the periods of little piston movement near the dead centres) belongs with L01's rocking-the-crank example, not here.
- DOE-HDBK-1018 figures (ME-01 Figs. 10, 16-23): viewed on the page images in the pre-review pass (no timing numbers on them; Fig. 10 is a pushrod valve train like F2's); not used; `tools/scan/pdf_figure.py --list` found no extractable images on the valve-train pages for FIG-L07. Not specified.
