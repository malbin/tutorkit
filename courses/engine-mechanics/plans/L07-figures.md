# L07 figure spec (for the figure builder)

Figure set: **FIG-L07** (lesson L07, `lessons/L07.md`), built in `visuals/figures.json` and `visuals/l07-figures.js`, with its claims (`claims/FIG-L07.json`) and its validation as its own artifact, the way FIG-L05 and FIG-L06 were built. Updated 2026-12-13, before review round 2, to describe the figures as built after the round-1 fixes (the shared valve geometry, panel 2 of F5, the parts lists, the labels on F7b, the real-engine photos); where this spec and the built figures differ, the figures and their claims are the record.

The lesson page refers to each figure by the exact title below, in quotes. Keep the titles word for word, or change the lesson text in the same commit. There are fourteen: nine drawn or photo figures the lesson teaches from, and five folded "as the manual draws it" or reuse figures.

## Rules for every figure

- **Labels** use only glossary terms (`glossary.json`) or plain words. Terms new for this lesson, all in the glossary with sources: poppet valve, valve face, valve seat insert, interference fit, valve guide, valve stem seal, valve spring retainer (retainer), valve keepers, valve rotator, sodium-filled valve, hard facing, overhead valve engine (OHV), overhead camshaft (OHC, SOHC, DOHC), camshaft bearing, thrust plate, sprocket, timing chain, timing belt, tensioner, mechanical lifter, mushroom lifter, roller lifter, hydraulic lifter, adjusting screw, valve shim, valve cover, throttle. Older terms used here: valve head, valve stem, valve seat, valve spring, port, cylinder head, combustion chamber, camshaft, cam lobe, lifter, pushrod, rocker arm, rocker shaft, timing gears, timing mark, idler gear, crankcase.
- **Never write on a figure** (no source, or not standard in this course): "valve bridge", "crosshead", "bucket" or "bucket tappet", "collets", "cotters", "valve float", "rocker ratio", "lash adjuster" (except where it is printed inside a manual drawing), "boost", "vacuum" (except quoting TM 9-8000's "high vacuum" in a caption), "harmonic balancer", "base circle" as a label (the glossary entry still needs a source; plain "round part of the cam" is fine), "smoke". Where a part has no glossary name, leave it unlabelled or describe it in plain words in the caption.
- **Distinguish** parts by shape, outline style, hatching or line pattern, never by colour alone: figures are inverted in dark theme. The seat insert, where shown, gets its own hatching distinct from the head's.
- **Directions and states as the lesson teaches them:** a valve opens by moving along its stem into the cylinder; the spring closes it; the cam opens it. Show valves closed unless a state control says otherwise.
- **No numbers for a particular engine:** no clearances, angles, temperatures (except TM 9-8000's "over 1300 °F (704.4 °C)" in a caption, attributed), tooth counts presented as an engine's, lash values, spring data. A drawn tooth count is "as drawn".
- **Captions** say when a drawing is a general example and not the learner's engine. Where a photo shows a gasoline engine or an overhead-camshaft engine, say so.
- **Never show (bank answers, Q37-Q42):**
  - Q38: any intake-guide leak with a choice of engine, throttle position, idle or load; any comparison of intake-port pressure between a gasoline engine and a diesel; oil being drawn down a worn intake guide in an animation; a missing stem seal.
  - Q39: sodium filling the whole hollow, or any "fill level" control; a loose, cracked, shifted or gapped seat insert; any heat arrow that changes with how well the insert fits; a valve not closing fully together with heat or temperature; a rotator "fixing" anything.
  - Q40: head-removal or camshaft-removal sequences; a camshaft-in-block engine beside a chain-driven double overhead camshaft engine; a recut seat or ground face, or a valve sitting higher in its seat; a shim being changed or shims of different thickness compared; any "parts moving with each valve" count or mass comparison between two engines.
  - Q41: a turbocharger, raised intake pressure or any leak running up an intake guide; a thrust plate removed or missing, or a camshaft moving endwise.
  - Q42: a flat lifter that cannot turn, or wear tracks on a lifter face; a roller whose axle is turned away from the camshaft's line, or a roller skidding.
  - Q37: the lifter types are named in "Lifter types" (they are taught), but no figure may set the four descriptions of Q37(c) beside blank answer boxes.
- **Never show (practice answers):** the parts list, lash places and what comes off for the end-pivot layout until the learner asks (see F8); which spaces a seat that does not seal joins, or the effect of a tipped valve (partly guided and independent practice).
- Manual drawings are hard to read at phone width: they are folded extras. No drawn figure may depend on reading a manual drawing's small print.
- **One valve geometry** (as built, round 1): every drawing of a valve (F1, F3, F4 with its sodium-filled valve, F5, F8) is made from one shared valve-and-seat geometry (`valveGeom`, `headGeom` in `l07-figures.js`; claim FIG-L07-C24), so the drawings cannot disagree. Its invariants, after TM 9-8000 Figs. 3-46, 3-49 and 2-38 view A: the valve head is at the bottom, in the combustion chamber, widest at its lower (cylinder-side) face, with a short straight edge there; above that the face slopes inward going up, toward the stem; the seat is the matching slope in the head at the lower end of the port, wider than the valve head at the fire deck and narrowing going up to the port's opening, which is narrower than the valve head. So the valve can leave its seat only by moving down, into the cylinder, and the spring holds it up, shut. `tools/test_fig_l07.py` checks these from the geometry's own numbers and checks that every valve, face, seat ring and head-metal shape drawn in the five figures is one of the shared shapes.
- **Parts lists** (as built, round 1): every drawn figure has a folded, keyboard-reachable list under it, "List of the parts drawn, with what each does", with one entry for each part drawn in the figure's current state (F8's list appears only after "Show the names"). Each entry says what the part is or does, as the lesson teaches it; none may give a bank item's answer (see "Never show" above): for example the roller lifter's entry says only where its roller is, not why rollers are used.

## F1 "A valve and its parts" (drawn, interactive, names practice)

- Placement: Core definitions, after the paragraph that begins "The figure "A valve and its parts"".
- Left: an installed valve in a cut-away cylinder head, seen from the side, valve closed. From the bottom up: the combustion chamber (open space below), the valve head with its angled face resting on the valve seat; the port curving away to one side above the head; the valve guide, a tube pressed into the head, its lower end opening into the port; the valve stem running up through the guide; the valve stem seal on the stem just above the guide; the valve spring above, seated on the head; the valve spring retainer on top of the spring; the two valve keepers between retainer and stem at the top of the stem.
- Right (below on a phone), under the heading "The same parts, pulled apart": the same parts moved apart along the stem's line, in the same order (as TM 9-8000's Fig. 3-50 does, plus seat and guide). The left panel's heading is "Installed, valve closed"; the caption names the pulled-apart drawing by its heading, not by side.
- Control: toggle "Seat: cut in the head / separate insert". With "separate insert", draw the seat as a ring with its own hatching set into the head (TM 9-8000 Fig. 3-48, image 3). Do not draw any gap round it.
- Control: toggle "Pulled apart" (shows or hides the right-hand view, for narrow screens). As built, the three controls are "Seat: Cut in the head / Separate insert", "Pulled-apart view: Shown / Hidden" and "Retainer: Plain retainer / Some heavy-duty exhaust valves".
- Optional inset, off by default, button "Some heavy-duty exhaust valves": the plain retainer replaced by a rotator drawn as a two-piece retainer (outline only, labelled "valve rotator"; no balls or ramps drawn, as our drawings of its inside are not clear enough to redraw).
- Labels (glossary terms): Valve head, Valve face, Valve stem, Valve seat (Valve seat insert when that toggle is on), Valve guide, Valve stem seal, Valve spring, Valve spring retainer, Valve keepers, Port, Cylinder head, Combustion chamber.
- Source drawings for shapes and positions: TM 9-8000 Fig. 3-46 (PDF page 102), Fig. 3-48 (page 103, images 2-3), Figs. 3-49 and 3-50 (page 104, images 1 and 2), Fig. 3-51 (page 105). Redraw; do not trace. Claim L07-C53 records the positions.
- Caption: "A poppet valve and the parts that hold and seal it, from the cylinder up. The face closes on the seat; the stem slides in the guide; the stem seal, spring, retainer and keepers sit at the top of the stem. A general example, not any engine's parts."
- **Names practice** (METHOD §14; more than three new names). Groups in physical order from the cylinder up:
  - Group "The valve": Valve head (a tap on the face also counts, since the face is part of the head); Valve face; Valve stem.
  - Group "In the cylinder head": Valve seat (also: valve seat insert; ask_also false); Valve guide.
  - Group "At the top of the stem": Valve stem seal; Valve spring; Valve spring retainer (also: retainer; ask_also false); Valve keepers.
  - `where` texts in plain words of shape and position, for example: valve face, "the angled band round the edge of the valve head"; valve guide, "the tube in the head that the stem slides through"; valve stem seal, "the small cap on the stem just above the guide"; valve keepers, "the two small pieces at the very top of the stem, inside the retainer".
  - Closing line: "These are the parts of a valve assembly. Next: what each one keeps apart."
  - Not practice items: the rotator, port, combustion chamber, cylinder head.
  - While the practice runs, the figure's own switch rows and live caption are hidden by the lesson's figure style (they print 'seat' and 'retainer' beside the drawing); they come back when the practice ends (round 2 revision).

## F1b "The valve assembly, as the manual draws it" (photo figure from a drawing)

- Placement: Core definitions, directly after F1. Fold it.
- Source: TM 9-8000 Fig. 3-50 "Valve Springs, Retainers, and Seals", printed p. 3-29, PDF page 104, image 2 (704 x 1191 px; the whole image is the figure). US government work. Export with `tools/export_photos.py`.
- Caption: "TM 9-8000's drawing of a valve with its seal, spring, retainer and keepers, pulled apart. Its labels say 'valve retainer' and 'valve seal' for the valve spring retainer and the valve stem seal."
- No names practice (F1 has it).

## F2 "Lifter types" (drawn)

- Placement: Core mechanism, continued: the lifters and the lash, after the big-picture paragraph, which holds "The figure "Lifter types" draws the four lifters side by side", and before the list of lifter names (moved in round 1, 2026-12-13: each group of names now sits at the top of the section that draws and explains it, with its figure before its list).
- Four lifters side by side, each standing on a short section of cam lobe: a mechanical lifter (plain barrel), a mushroom lifter (foot wider than the body), a roller lifter (roller on an axle at the foot, the axle drawn parallel to the camshaft), a hydraulic lifter drawn in outline only, with a note "inside: Lesson 8" (the page says L08; write the study-order name the builder uses elsewhere).
- Inset, for the mechanical lifter: the lobe drawn with a slight taper (exaggerated, and said to be exaggerated) meeting a slightly crowned lifter face, with the contact point off the face's center and a curved arrow showing the lifter turning (TM 9-8000 para 3-13 i, Fig. 3-57). Optional slow animation of the lifter turning a little each time the lobe passes. Nothing else moves.
- Labels: Mechanical lifter, Mushroom lifter, Roller lifter, Hydraulic lifter, Cam lobe; in the inset "slight taper on the lobe", "crowned face", "contact off center".
- Source drawings: TM 9-8000 Fig. 3-55 (PDF page 107, image 1), Fig. 3-57 (page 108, image 2). Redraw.
- Caption: "Four kinds of lifter. A flat-faced lifter meets a slightly tapered lobe off its center, so it turns as it works (TM 9-8000); a roller lifter rolls along the lobe. The hydraulic lifter's inside is in Lesson 8."
- Never show: a lifter that does not turn, a worn face, a roller turned across the lobe (Q42).
- No names practice: these are types told apart by comparison (METHOD §14).

## F2b "Lifters, as the manual draws them" (photo figure from a drawing)

- Placement: directly after F2. Fold it.
- Source: TM 9-8000 Fig. 3-55 "Mechanical Tappets", printed p. 3-32, PDF page 107, image 1 (2176 x 1279 px, whole image). Export with `tools/export_photos.py`; check that "CAM FACE" and "ROLLER" are readable at phone width, and if not, say in the caption that the labels are small.
- Caption: "TM 9-8000's drawing of mechanical lifters: an adjustable one with an adjusting screw and locknut (for engines with the valves in the block), a mushroom lifter, a plain one with a socket for the pushrod, and a roller lifter. 'Cam face' is the manual's label for the surface that meets the lobe."
- No names practice.

## F3 "Three spaces at a valve" (drawn, interactive)

- Placement: Core mechanism, after the paragraph that begins "The figure "Three spaces at a valve"".
- The installed valve of F1, simplified, valve closed, with the three spaces shaded by three different patterns: the cylinder (below the valve head), the port, and the space under the valve cover (above the head, round the spring), labelled "cylinder", "port", "space under the valve cover (the crankcase area)".
- Controls: three buttons, one at a time: "Face on seat", "Guide's close fit", "Stem seal". Each outlines that boundary heavily and says in a short line under the drawing what it keeps apart. As built: "Face on seat: separates the cylinder from the port."; "Guide's close fit: separates the port from the space under the valve cover."; "Stem seal: keeps most of the oil running down the stem away from the guide; it does not hold the cylinder's pressure."
- Optional fourth button "Worked example: worn exhaust guide": the guide drawn with exaggerated clearance (and said to be exaggerated), the valve closed, the label "exhaust stroke", and arrows of exhaust gas going up from the port past the stem into the space under the valve cover. As built after round 2: the arrows stop just under the stem seal and go on from its top, since the seal does not stop the gas, and the caption says 'past the stem and its seal'; in this view the guide is drawn narrower outside (inside the spring's coils) and the seal sits on its top end with its skirt round the guide. After approval (round 3 note): only the bore is worn; the stem is drawn as in every other state, with the seal's inner edge on it. This is the page's worked example and may be shown. No other leak case: no intake stroke, no throttle, no turbocharger, no seat leak, no tipped valve.
- Caption: "Three spaces meet at every valve. Each part either separates two of them or holds the others in place."

## F4 "Where an exhaust valve's heat goes" (drawn)

- Placement: Core mechanism, continued: why exhaust valves are built differently, after the paragraph "The figure "Where an exhaust valve's heat goes" draws the paths." (round 1: the section was split off from Core mechanism).
- An exhaust valve, closed, in a cut-away head with coolant passages drawn in the head near the seat and guide (TM 9-8000 para 3-2 e(2): liquid-cooled heads have coolant passages). Hot gas below the valve head (wavy lines, "burnt gas").
- Heat arrows (dashed, one line style): in from the cylinder side of the head; out through the face into the seat and on into the head toward the coolant passages; up the stem into the guide. Labels: "heat through the face into the seat", "heat up the stem into the guide".
- Beside it: a sodium-filled exhaust valve cut lengthwise, the hollow head and stem with sodium filling part of the hollow (TM 9-8000 Fig. 3-47 B shows "partially filled"); a two-headed arrow in the hollow labelled "sodium carries heat from head to stem". Draw one fill level only, about as TM draws it; no control changes it.
- Static. No "valve open" state (the Explore question asks which path stops while the valve is open).
- Caption: "An exhaust valve gets rid of its heat by conduction: through the face into the seat when it is closed, and up the stem into the guide. A sodium-filled valve carries more of its head's heat to the stem (TM 9-8000; Heywood). TM 9-8000 gives the exhaust valve's temperature as possibly over 1300 °F (704.4 °C)."
- Never show: a seat insert, a gap round a seat, any fit or wear state, a full hollow, numbers other than TM's temperature (Q39).

## F4b "Exhaust valves, as the manual draws them" (photo figure from a drawing)

- Placement: Core mechanism, continued: why exhaust valves are built differently, after the paragraph that begins ""Exhaust valves, as the manual draws them" is TM 9-8000's drawing", before the list it illustrates (round 1). Fold it.
- Source: TM 9-8000 Fig. 3-47 "Exhaust Valve Configurations", printed p. 3-28, PDF page 103, image 1 (1024 x 758 px, whole image). Export with `tools/export_photos.py`.
- Caption: "TM 9-8000's drawing of two exhaust valves: A, a hard-faced valve; B, a sodium-filled valve with a hollow head and stem partly filled with sodium."
- No names practice.

## F5 "Three ways from cam to valve" (drawn)

- Placement: Core mechanism, continued: how the cam reaches the valve, after the paragraph that begins "The figure "Three ways from cam to valve"".
- Three side-by-side drawings, the same valve, spring and head section in each, valve closed and lobe pointing away (the round part of the cam under the lifter or rocker):
  1. "Camshaft in the block": camshaft low in the block, lifter, pushrod, rocker arm on a rocker shaft, valve. The rocker shaft is between the pushrod end and the valve end. Adjusting screw at the rocker arm's pushrod end, labelled "Adjusting screw: sets the lash"; the gap, labelled "gap (lash)", is drawn at the valve end.
  2. "Overhead camshaft, through rocker arms" (as built in round 1, after Heywood Fig. 13-23 type III): camshaft in the head, UNDER one end of a rocker arm that turns on a rocker shaft in its middle; the other end, over the valve, carries the adjusting screw ("Adjusting screw: sets the lash"), with the gap ("gap (lash)") under the screw, over the stem. The head reaches out under the camshaft, so the head carries it. (The first build had the camshaft above the arm's far end, which would have lifted the valve.) TM 9-8000 has no drawing of this arrangement; its Fig. 2-38 view B is the end-pivot layout of F8.
  3. "Overhead camshaft, acting directly": camshaft in the head directly over the valve, a lifter over the valve stem with a thin shim between lobe and lifter, labelled "Valve shim: sets the lash"; the gap ("gap (lash)") is between the lobe and the shim.
- In every panel the valve is closed and the round part of each cam faces the part it works; when the lobe's nose comes round, each layout pushes the valve down, into the cylinder (the figure's note says so). Each drawn cam, follower, pivot and valve axis carries its drawn position, and `tools/test_fig_l07.py` works out the valve's direction from them (claim FIG-L07-C25).
- A dashed line in each marks where the cylinder head meets the block, labelled "cylinder head / block", so the learner can see which parts the head carries. No removal sequence and no "lift off the head" animation (Q40).
- Labels: Camshaft, Cam lobe, Lifter, Pushrod, Rocker arm, Rocker shaft, Adjusting screw, Valve shim, gap (lash), Valve spring, Valve, Cylinder head, Block. (Use "cylinder block" if the label fits.)
- Source drawings for arrangement: TM 9-8000 Fig. 2-37 (PDF page 55, image 3), Fig. 2-38 (page 56, image 1), Fig. 3-60 (page 110, image 1); Heywood Fig. 13-23 (p. 737) as reference for the set of types only: do not copy or trace Heywood (non-commercial license).
- Caption: "Three ways the push gets from cam to valve. The farther the camshaft is from the valve, the more parts move with it. Where the lash is set varies; the engine's manual shows where."
- Never show: a chain or belt on these drawings, a turbocharger, a second engine to compare, any count of moving parts or mass (Q40), the end-pivot rocker layout (F8, practice).
- No names practice (a comparison of designs, METHOD §14).

## F5b "An overhead camshaft, as the manual draws it" (photo figure from a drawing)

- Placement: Core mechanism, continued: how the cam reaches the valve, after the paragraph that begins ""An overhead camshaft, as the manual draws it" is TM 9-8000's drawing", near the end of the section (round 1). Fold it.
- Source: TM 9-8000 Fig. 2-38 "Single Overhead Camshaft Configurations" (the number printed on the page; the manual's list of figures numbers these drawings differently), printed p. 2-25, PDF page 56, image 1 (1760 x 1197 px), cropped to view A only (crop [0, 0, 800, 1197]). Changed 2026-12-13 before review: view B is the end-pivot layout that F8's layout practice asks the learner to work out, drawn with the manual's own words CAMSHAFT, ROCKER ARM and LIFTER, so showing it first would give the practice away. Export with `tools/export_photos.py`. Optional second photo figure under the same title only if the builder's format allows two images: Fig. 2-37 ("I-Head Engine", PDF page 55, image 3, 864 x 999 px), the camshaft-in-block valve train; otherwise leave it out.
- Caption (as built, round 1): "TM 9-8000's drawing of a single overhead camshaft working the valve directly through a lifter (the manual's view A; the figure's other view is not shown here)." It no longer says why view B is left out, so as not to point at the layout practice.
- No names practice.

## F6 "Valve gear on real engines" (photo figure, names practice)

- Placement: Core mechanism, continued: how the cam reaches the valve, directly after F5b (the paragraph that mentions it is the same one). As built (reconciled before round 2): only the old diesel photo has a names practice, and it reviews three Lesson 1 names (pushrod, rocker arm, valve spring); the truck photo has labels and no practice. No usable photo of a valve's small parts has been found, so this lesson's new names are practised on F1 only. Open: a licensed photo of a valve assembly or of lifters, for a later revision.
- Two photo sets. Confirm every part on the cropped image at full resolution before adding it; leave out anything not certainly identified.
  1. **"On an old stationary diesel"**: `Werkspoor_diesel_valve_train.jpg` (2309 x 1732). Crop about x 380-1480, y 480-1380 (original pixels; check), which holds the front cylinder's rocker arms, coil springs and vertical rods. Names: Rocker arm (the blue forked levers); Pushrod (the plain vertical rod whose top meets the end of a rocker arm); Valve spring (the exposed coil springs). Rocker shaft only if the builder can confirm that the horizontal bronze-coloured tube through the rocker arms is the shaft they pivot on (for example from the Commons description or a second photo); adjusting screw only if the threaded stud with a nut on the rocker arm's end over the spring is confirmed as one. Do not name the large bronze columns with hexagon bases or the brass fittings with handles. Caption: "An old Werkspoor stationary diesel with its valve gear open. Camshaft in the block; the pushrods come up to the rocker arms." (Confirm "camshaft in the block" from the pushrods before writing it.)
  2. **"On a truck diesel"** (titled "On a truck diesel with an overhead camshaft" until round 2): `Diesel_engine_valve_train.JPG` (2032 x 1524; Volvo D13A per its metadata). Crop about x 380-1080, y 620-1180. Planned names: Rocker arm; Rocker shaft (the shaft the rocker arms sit on); Valve spring (the pairs of coil springs). Do not name the T-shaped pieces that join two valves (no glossary term) or the camshaft (not identified in the photo). The first planned caption called it an overhead camshaft engine; that was never supported by a course source and is withdrawn (see "As built").
     As built: labels Rocker arm and Valve spring only, and no names practice. The rocker shaft was not labelled (not certainly identified). The caption says the course's only source for the photo is its Commons description ("camshaft and valve train"), and that which shaft is the camshaft and where it runs is not labelled: the photo alone does not settle it. Round 2 revision: the earlier statements that it is an overhead camshaft engine and that the camshaft runs above the rocker arms were removed (a description naming a camshaft does not make an engine overhead-cam, and the photo seems to show a shaft under the rollers). A cylinder head label and, later, an adjusting screw label (the nut on a stud at the lower end of a rocker arm) were tried and dropped: the photo does not settle either identification, and two names are too few for a practice (three are needed).
  - Optional third set, review: reuse FIG-L01's photo `Distribuzione_ad_aste_e_bilancieri_motore_Simca_1300_anni_70.jpg` (CC BY-SA 4.0, already tracked) only if FIG-L01 does not already practise the same names on it; caption "a gasoline engine".
- Closing line, on the old diesel's practice (as built): "The same parts on drawings and on a real, oily engine. A photo is harder to read than a drawing: look for the shapes, not the colours."
- Not practice items: anything in the "never write" list.

## F7 "Gears, chain and belt" (drawn, animated)

- Placement: Core mechanism, continued: driving and holding the camshaft, after the big-picture paragraph, which holds "The figure "Gears, chain and belt" draws the three drives", and before the names list (round 1).
- Three panels, front view, crankshaft gear or sprocket at the bottom, camshaft gear or sprocket above:
  1. Gear drive: crankshaft gear meshing with a camshaft gear twice its size; timing marks on both, lined up; teeth drawn slanted, with the note "helical: teeth cut at a slant". Optional idler gear variant (button "With an idler gear"), as in L01.
  2. Chain drive: two sprockets linked by a chain; a tensioner (a rubbing block) pressing on one run, its face touching the chain's rollers; timing marks.
  3. Belt drive: two sprockets linked by a toothed belt; a tensioner (an idler wheel) pressing on one run, touching the belt; timing marks; note "used on overhead camshaft engines" (as built, the panel heading "Belt (overhead camshaft engines)"; this states Q43 (c)'s answer, which is acceptable for a recall item).
- Model for the animation (exact, by construction): the camshaft gear or sprocket has twice the teeth of the crankshaft's (draw 20 and 40, "as drawn"), so the camshaft angle is the crankshaft angle divided by 2 (TM 9-8000 para 3-13 f; L01). One control "Turn the crankshaft" (slider 0° to 720°, and play): all three drives turn together; the timing marks line up again only at 0° and 720°.
- Direction: the crankshaft turns clockwise as seen in the drawing. In the gear panel the camshaft gear turns the other way (anticlockwise), because two gears that mesh directly turn opposite ways; in the chain and belt panels both sprockets turn clockwise, because a chain or belt wrapped round both carries them the same way. (Corrected 2026-12-13 before review: this line first said both shafts turn clockwise in every panel, which is wrong for meshing gears; the builder drew the gears correctly.) With the driving sprocket at the bottom turning clockwise, the run on the right is pulled down into it and is the pulling run; the run on the left comes back loose, and the tensioner presses on the left run. Label the runs "pulling side" and "loose side" (the lesson states that a chain or belt can only pull; claim L07-C30).
- Inset, under the gear panel: a side view of the front end of an in-block camshaft: the block's front face, the thrust plate bolted to it, the camshaft gear bolted to the camshaft's front with its rear face against the plate, and an arrow "helical gears push the camshaft rearward; the plate takes the push" (TM 9-8000 para 3-13 c, d(1), Fig. 3-52). Static.
- Labels: Timing gears, Idler gear (variant only), Sprocket, Timing chain, Timing belt, Tensioner, Timing mark, Thrust plate, Camshaft, Crankshaft.
- Caption: "Three ways to drive the camshaft at half the crankshaft's speed. Two gears that mesh turn opposite ways; two sprockets linked by a chain or belt turn the same way. A chain or belt can only pull, so one side carries the drive and the other is mostly loose; the tensioner keeps it tight (TM 9-8000). The tooth counts are chosen for the drawing." (round 1: "comes back loose" became "is mostly loose", as in the lesson; changed 2026-12-13 before review: the first wording said the turning direction was only "as drawn" and put the TM citation after a sentence that is the course's reasoning.)
- Never show: a chain or belt slipping, jumping a tooth or stretched; a missing tensioner; the thrust plate removed or the camshaft moving endwise (Q41); a cylinder head being lifted with the drive on (Q40).

## F7b "Camshaft drives, as the manual draws them" (photo figure from a drawing)

- Placement: Core mechanism, continued: driving and holding the camshaft, after the paragraph that begins ""Camshaft drives, as the manual draws them" is TM 9-8000's drawing", near the end of the section (round 1). Fold it.
- Source: TM 9-8000 Fig. 3-53 "Driving the Camshaft", printed p. 3-31, PDF page 106, image 1 (2080 x 981 px, whole image). Export with `tools/export_photos.py`.
- Caption: "TM 9-8000's drawing of a gear drive, a chain drive and a belt drive, with timing marks and tensioners. The manual's labels are small on a phone: turn the phone sideways, or open the picture larger."
- Labels (as built, round 1): Timing gears and Timing mark on the gear drive (left); Sprocket (the belt drive's upper sprocket, on the camshaft), Tensioner and Timing belt on the belt drive (right). The middle view, the chain drive, has no labels of ours: every leader from it had to cross a neighbouring view, and the manual prints TENSIONER and the chain there itself; the Sprocket hover says a chain runs over sprockets too, as in the middle drawing.
- No names practice.

## F7c "Timing gears on a real engine" (photo, reuse)

- Placement: directly after F7b.
- Reuse FIG-L01's photo `Valmet361jakopää.jpg` (CC BY-SA 3.0; already tracked in `visuals/photos/`). Use the same crop and credit as FIG-L01. If FIG-L01 already has a names practice on it, do not add another; otherwise no names practice here.
- Caption: take FIG-L01's wording for what the photo shows (engine and gears), adding only "timing gears with the front cover off". Confirm from FIG-L01's entry which gear is which before naming any.

## F8 "An overhead camshaft with end-pivot rockers" (drawn, labels on request)

- Placement: Core mechanism, continued: the lifters and the lash, at "Layout practice", after the paragraph that holds "The figure "An overhead camshaft with end-pivot rockers"", before the practice's numbered steps (round 1: the practice moved from Worked examples and practice to the end of the lifters section, after the lash places it asks about).
- Side view: camshaft in the cylinder head; under it a rocker arm that pivots at one end on a post, its middle pushed down by the lobe, its other end pushing the valve stem; valve, spring, retainer and keepers as in F1; valve closed.
- Labels hidden at first. Button "Show the names" reveals: Camshaft, Cam lobe, Rocker arm, Valve, Valve spring, and "post the arm turns on" (a plain description; changed 2026-12-13 before review from "pivot post", which reads like a part name and has no source). Do not mark any lash place, and do not label the post "lifter" or "hydraulic lifter" (the learner's answer may say either; the tutor note handles it).
- Redraw from Heywood Fig. 13-23 type II (p. 737) as a reference only, not copied or traced, and TM 9-8000 Fig. 3-60 image 2 (PDF page 110) for an end-pivot rocker. Keep it general.
- Caption: "An overhead camshaft working the valve through a rocker arm that pivots at one end. A general example."
- No names practice; no animation.

## Real photos: what each candidate is for, and what to verify

Every candidate's metadata in `sources/files/commons-photos/_meta.json` is unverified. Before using any photo: open its Commons page, confirm the license and author, compute the local file's SHA-256 and record it in the figure's `credit` and `sha256`, add it to `visuals/photos/CREDITS.md` through `tools/export_photos.py`, and confirm that the license is one that `sources/README.md` allows (CC BY-SA 3.0, CC BY-SA 4.0, public domain).

| File | License (unverified) | Use | Notes |
|---|---|---|---|
| `Werkspoor_diesel_valve_train.jpg` | CC BY-SA 3.0 | F6 set 1 (names practice) | Clear rocker arms, pushrods, springs. Confirm which parts are which at full resolution. |
| `Diesel_engine_valve_train.JPG` | CC BY-SA 3.0 | F6 set 2 (names practice) | Volvo D13A per metadata: rocker arms on a shaft, springs; pieces joining two valves that the course does not name. Do not say where the camshaft is: no course source says, and the photo does not settle it. |
| `1953-1960_Perkins_R6_4-stroke_Diesel_engine_photo1.JPG` | Public domain | Not recommended | The sectioned head (about x 1060-1420, y 380-840) is small and low in detail at 1920 px; springs and rocker arms are visible but too small for reliable names practice. Possible later as context. |
| `1953-1960_Perkins_R6_4-stroke_Diesel_engine_photo2.JPG` | Public domain | Not used | Front of the engine; nothing for this lesson. |
| `Cylinder_head_of_a_small_Kubota_indirect_injection_diesel_engine.jpg` | CC BY-SA 3.0 | Optional, not specified | Underside of a head: valve heads seated in the head, two per cylinder. Faces and seats are not distinguishable. Could later carry "valve head" and "cylinder head"; not needed now. |
| `Detail_part_of_a_ship_engine_(4214986269).jpg` | **CC BY-SA 2.0: not in the README's allowed list** | Do not use | Springs with retainers and rocker ends are visible, but the license is not one the README allows. Ask the owner before any use. |
| `Honda_GX_160_Nockenwelle.jpg` | **CC0: not in the README's allowed list** (public-domain dedication, likely acceptable, owner to decide) | L08, not L07 | Camshaft out of the engine; German labels baked into the image, which would contradict "glossary terms only". Crop them out or do not use. |
| `Nockenwelle1.jpg` | CC BY-SA 3.0 | Not used in L07 | Sectioned gasoline overhead-camshaft head; the lifters are the kind the metadata calls bucket tappets, a word without a source here. Possible in L08. |
| `Cylinder_head_of_1KD-FTV.JPG` | CC BY-SA 3.0 | L08 | Double overhead camshafts with lobes; better for lobe and timing work. |
| `Distribuzione_ad_aste_e_bilancieri_motore_Simca_1300_anni_70.jpg` | CC BY-SA 4.0 (already tracked, FIG-L01) | F6 optional review set | Gasoline pushrod engine; say so. |
| `Valmet361jakopää.jpg` | CC BY-SA 3.0 (already tracked, FIG-L01) | F7c | Timing gears, cover off. |

## Manual drawings (US government works)

TM 9-8000 drawings used as folded photo figures: Fig. 3-50 (PDF page 104, image 2), Fig. 3-55 (page 107, image 1), Fig. 3-47 (page 103, image 1), Fig. 2-38 (page 56, image 1), Fig. 3-53 (page 106, image 1); optionally Fig. 2-37 (page 55, image 3). Whole images, no crop needed; check each reads at phone width. Export with `tools/export_photos.py`.

DOE-HDBK-1018 ME-01 Figs. 8-10 (diesel valve, camshaft and drive gear, valve train; pp. 10-11): `sources/README.md` now allows DOE drawings that the handbook does not credit to a third party, but `tools/scan/pdf_figure.py --list` finds no extractable images on PDF pages 30-31, and the figures were not viewed or checked for a third-party credit. Not specified here; if wanted, someone must first find a way to extract them and check the credit on the page.
