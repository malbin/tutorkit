# L09 figure spec (for the figure builder)

Figure set: **FIG-L09** (lesson L09, `lessons/L09.md`), to be built in `visuals/figures.json` and a new `visuals/l09-figures.js`, with its claims (`claims/FIG-L09.json`) and its validation as its own artifact, the way FIG-L05 to FIG-L08 were built. Written 2026-12-15 with the blueprint `plans/L09.md`, before the lesson text or the bank exists. Nothing here is built yet. Titles, placements and "never show" lists must be checked against the lesson page and bank once they are written; the bank items are referred to by their blueprint letters A to F (planned ids Q51 to Q56).

**Updated 2026-12-15 after the lesson page and bank were written** (text author). The bank is Q51 (A) to Q56 (F). The page names every figure by the exact title below, at the place given under Placement; the twelve titles and placements are unchanged. What changed: the "never show" lists for A, B, C, E and F now name the bank's own numbers and parts (bank item C moved to other causes, see below); F6's readouts are solved; F8's note cites pp. 196-197. The page also leaves some facts to the bank that the blueprint had put on the page (no octane-gain statement, no "retard does not cure preignition", no "knock mainly at wide-open throttle", no diesel-knock direction with compression ratio, no backflow at overlap); no figure may state them either.

The lesson page will refer to each figure by the exact title below, in quotes. There are twelve: eight drawn figures and charts the lesson teaches from, and four folded "as the manual draws it" figures. All drawn figures are static or have a toggle; one chart (F6) has a slider, because a source gives its model (Heywood p. 390). No animation is proposed.

| # | Title (exact) | Section heading | Kind |
|---|---|---|---|
| F1 | "Where the fuel meets the air" | Core definitions | drawn, toggle |
| F1b | "Gasoline and diesel intake strokes, as the manual draws them" | Core definitions | folded manual drawing |
| F2 | "The spark lights a flame that travels" | Core mechanism | drawn, four panels |
| F3 | "Less power: close the throttle, or cut the fuel" | Core mechanism, continued: the throttle and part load | drawn, toggle |
| F3b | "Power control, as the manual draws it" | Core mechanism, continued: the throttle and part load | folded manual drawing |
| F4 | "The work of pulling against the throttle" | Core mechanism, continued: the throttle and part load | drawn chart, toggle |
| F5 | "Normal burning, knock and preignition" | Core mechanism, continued: knock and the compression-ratio limit | drawn, three panels |
| F5b | "Normal combustion, detonation and preignition, as the manual draws them" | Core mechanism, continued: knock and the compression-ratio limit | folded manual drawing |
| F6 | "How much has burned, crank degree by crank degree" | Core mechanism, continued: spark timing | drawn chart, slider |
| F7 | "Spark too early, best, too late" | Core mechanism, continued: spark timing | drawn chart, static |
| F7b | "Spark timing, as the manual draws it" | Core mechanism, continued: spark timing | folded manual drawing |
| F8 | "Squeeze more, get more work: compression ratio and ideal efficiency" | Worked examples, continued: knock and spark timing | drawn chart, static |

F1b and F3b come from one manual page; the builder may merge them into one folded figure.

## Rules for every figure

- **Placement.** Each figure goes after the paragraph that names it and before the list or steps it illustrates. The learner reads a whole section, figures included, before the chat about it, so no figure may show anything a practice step or bank item asks.
- **Labels** use only glossary terms or plain words. New for this lesson (all to be added to the glossary with sources first, see the blueprint): spark plug, intake manifold, carburetor, port fuel injection, air-fuel ratio, rich mixture, lean mixture, manifold vacuum, flame front, knock (detonation), preignition, octane rating, ignition timing, spark advance, pumping work. Older terms: throttle, injector, intake valve, exhaust valve, combustion chamber, piston, cylinder head, TDC, BDC, compression stroke, crank angle, compression ratio, clearance volume, valve overlap.
- **Never write on a figure:** "end gas" (write "unburned mixture ahead of the flame"), "MBT", "stoichiometric", "equivalence ratio", "flame speed", "Wiebe", "explosion", "rapping", "hammering" (open question 4 of the blueprint), "direct port injection", "heat range", "dieseling", any brand, any octane number other than TM's reference scale ends (0 and 100), and "your engine".
- **Gasoline against diesel** is shown by layout (two columns, gasoline left, diesel right, the same in every figure that compares them) and by outline style as well as colour, for the dark theme. Mixture (fuel already in the air) is drawn with a stipple; air alone is left plain; burned gas is hatched. Say this in each key.
- **Valves open downward.** Any valve drawn follows FIG-L07's and FIG-L08's shape and orientation: valve head at the bottom against its seat, opening down into the chamber. Reuse FIG-L07's valve shape; changing shared code means coordinating with FIG-L07's review, so ask first.
- **Numbers** only from the named sources or the lesson's own worked examples, with the source in the caption: Heywood's 30-90 crank degrees for the burn (p. 374) and about 16 degrees after TDC for peak pressure (p. 375); TM para 4-12's 9:1 to 17:1 and about 15:1; Heywood's compression ratios 8-12 and 12-24 (p. 10); the worked examples' illustrative pressures (0.40, 0.70, 0.95 and 1.05 bar absolute) and 0.5 L cylinder; gamma = 1.3 (Heywood p. 197). Everything else is drawn without numbers and called illustrative.
- **Captions** say when a drawing is a general example. The engines in the sources are of the 1980s; captions that describe a "typical" engine say so.
- **Parts lists.** Every drawn figure has a folded, keyboard-reachable list "List of the parts drawn, with what each does", worded as the lesson teaches it, giving no bank or practice answer.
- **Never show (bank answers, items A-F), on the figure, in hovers, in parts lists or in captions:**
  - A (Q51): a spark timing written as an angle with a speed beside it, or any milliseconds readout; the bank's 18° BTDC, 750 and 3000 rpm, 4.0 and 1.0 ms; a crank drawn at TDC with both valves open and labelled as the timing point.
  - B (Q52): a gasoline engine with the throttle wide open and less fuel; a mixture labelled "too lean to burn" or any ratio leaner than TM's 17:1 (the bank's 45:1); why a diesel can burn lean overall (a spray burning where it finds air, drawn as an explanation); the bank's pumping-work numbers (39 J and 12 J, 0.6 L, 1.03 bar, 0.38 and 0.83 bar).
  - C (Q53): any cause of knock other than the compression ratio labelled as a cause: no spark-advance, cooling or radiator, coolant or wall temperature, mixture strength, or intake-air temperature arrows on F5 or F8; nothing on diesel knock and the compression ratio (the page says only that diesel knock is a different event).
  - D (Q54): one engine shown at full and part throttle together with its spark timing or knock risk; a timing control on F3 or a throttle control on F6 or F7; "knock mainly at full throttle" in any caption.
  - E (Q55): a machined cylinder head; a clearance-volume control; points on F8 at compression ratios other than 8, 10 and 16 (the bank uses 9 and 11, from 480 cm³ with 60 and 48 cm³); any fuel-saving percentage.
  - F (Q56): a noise symbol; any "advance to cure ping" or "retard to cure ping" text, or that retarding does not stop preignition; a hot spot drawn together with a spark-timing control; "more octane, more power" or its denial, or that octane is not energy.
- **Never show (practice answers):** session 1 partly guided 3 (17.5 J; F4's toggle has only the 0.40 and 0.95 bar states); session 1 on your own 4 (gas flowing back through the intake valve during overlap: no figure draws the overlap); session 2 partly guided 6 (any burn at 4000 rpm, 60 degrees or 44 degrees before TDC); session 2 on your own 8 (a central plug or two plugs).
- Manual drawings are hard to read at phone width: they are folded extras, and no drawn figure depends on reading their small print.

## F1 "Where the fuel meets the air" (drawn, toggle)

- **Placement:** Core definitions, after the paragraph that introduces the carburetor and port fuel injection, before the list of definitions.
- **Drawing:** one cylinder in section on the intake stroke (piston moving down, intake valve open, exhaust valve closed), with the intake path from the air entrance through the throttle (gasoline states only) and the intake manifold to the intake port. Three states:
  1. "Carburetor": the fuel enters the air at the carburetor, above the throttle; the whole path after it carries mixture (stipple).
  2. "Port fuel injection": air alone through the throttle and the manifold; an injector sprays into the port just before the intake valve; mixture only from there on.
  3. "Diesel": air alone all the way into the cylinder; no throttle; the injector is in the cylinder head and is drawn closed (fuel arrives later, near the end of compression; caption says so).
- **Labels:** Throttle, Intake manifold, Carburetor, Injector, Intake valve, Exhaust valve, Spark plug (gasoline states, drawn but not firing), Piston, "fuel and air mixed" and "air only" in the key.
- **Physical facts to check:**
  1. In both gasoline states the cylinder fills with mixture on the intake stroke; in the diesel state with air only (TM para 2-13 a(3), Fig. 2-17).
  2. The carburetor sits before the throttle, so mixture passes the throttle (Heywood p. 16, Fig. 1-6: throttle valve below the venturi); in port injection the injector is "near the intake valve" (TM para 4-25), after the throttle (Heywood p. 17).
  3. The diesel has no throttle plate in its intake (TM para 2-13 a(4); Heywood p. 25: air flow essentially unchanged with load).
  4. The diesel injector is in the head, pointing into the combustion chamber; the spark plug's electrodes are inside the combustion chamber (TM Definition "Spark Plug": a spark gap in the cylinder).
  5. One valve geometry as in FIG-L07.
  Compare against: TM 9-8000 Fig. 2-17 (PDF page 43, image 1); Heywood Fig. 1-6 (p. 16, reference only, do not copy).
- **Caption:** "Where the fuel joins the air. In a gasoline engine the cylinder takes in fuel and air already mixed, whether the fuel is added at a carburetor or sprayed into the intake port. A diesel takes in air only and sprays its fuel into the cylinder near the end of the compression stroke. General drawings, not any one engine."
- **Never show:** how a carburetor meters fuel (no float, jets or venturi detail: later module); direct injection into the cylinder of a gasoline engine (a boundary case in the text only).

## F1b "Gasoline and diesel intake strokes, as the manual draws them" (folded manual drawing)

- **Source:** TM 9-8000 Fig. 2-17, PDF page 43, image 1 (2112 x 1476 px), printed p. 2-12 (check the printed number on the page). US government work; check the page for any third-party credit line before export; export with `tools/export_photos.py`.
- **Caption:** "TM 9-8000's drawing of the intake stroke of a gasoline engine (fuel and air mixed before the cylinder) and of a diesel (air only)."

## F2 "The spark lights a flame that travels" (drawn, four panels)

- **Placement:** Core mechanism, after the paragraph that begins with the flame started at one point, before the numbered points.
- **Drawing:** the same combustion chamber in four panels at increasing crank angle after the spark: (1) the spark at the plug; (2) a small flame kernel at the plug; (3) the flame front about halfway across the chamber, burned gas behind it, unburned mixture ahead; (4) the flame front reaching the far wall. The piston is drawn near TDC in all four, at the height its crank angle gives (the spark panel, further before TDC, is a little lower than panel 2; panels 3 and 4, after TDC, are lower again), with a crank angle mark per panel ("spark", then later angles labelled only as "later", "later still": no numbers).
- **Labels:** Spark plug, Flame front, "burned gas", "unburned mixture", Combustion chamber, Piston.
- **Physical facts to check:**
  1. The flame grows outward from the plug as a roughly spherical front cut off by the walls, piston and head (Heywood p. 394).
  2. The burned gas is behind the front (plug side) and the unburned mixture ahead of it; the last mixture to burn is the part farthest from the plug (TM para 4-40 c; Heywood p. 375).
  3. The spark panel has the piston still rising, before TDC; panels 3 and 4 have it past TDC and going down (burning starts before TDC and ends after it: Heywood p. 374). The parts list says so.
  4. No part of the unburned mixture lights by itself in this figure (that is F5's job).
  Compare against: TM 9-8000 Fig. 4-76 (PDF page 163, image 1); Heywood Fig. 9-16 (p. 393, reference only).
- **Caption:** "Normal burning in a gasoline engine: the spark starts a flame at the plug, and the flame front sweeps across the chamber through the mixture. From the spark to the end of burning the crankshaft turns some 30 to 90 degrees (Heywood, 1988). Drawing illustrative."
- **Never show:** a self-igniting pocket (F5); a central plug compared with a side plug, or two plugs (practice 8).

## F3 "Less power: close the throttle, or cut the fuel" (drawn, toggle)

- **Placement:** Core mechanism, continued: the throttle and part load, after the paragraph "So less power means less mixture", before the pumping-work paragraph.
- **Drawing:** two columns. Left, gasoline: the throttle plate in the intake, the intake manifold, one cylinder at the end of its intake stroke, with the amount of mixture shown as how densely the stipple fills the cylinder, and a pressure readout "after the throttle". Right, diesel: no throttle; the same cylinder full of air (the same density in all states), and the fuel per cycle shown as the size of a spray drawn at the injector, with the caption saying the spray comes near the end of compression.
- **Toggle:** "Idle / Part load / Full load". Gasoline: throttle almost closed / partly open / wide open; the pressure after the throttle "well below atmospheric" / "below atmospheric" / "near atmospheric" (words, not numbers); the stipple density low / medium / full; the air-fuel ratio label stays "about 15:1" in all three. Diesel: air the same in all three; spray small / medium / large; no ratio label (the text gives the diesel's lean ratios).
- **Physical facts to check:**
  1. The gasoline engine's air-fuel ratio stays about the same while the amount of mixture changes (Heywood p. 16; TM para 4-12).
  2. The diesel's air per cycle is about the same at every load at a given speed; only the fuel changes (Heywood p. 25; TM para 2-13 a(4)).
  3. At idle the throttle is almost closed and the pressure after it is far below atmospheric (TM para 4-16 b(1)); at wide-open throttle near atmospheric.
  4. The throttle plate is a flat round plate tilting on a shaft (TM para 4-13).
  Compare against: TM 9-8000 Fig. 2-18 (PDF page 43, image 2).
- **Caption:** "How each engine makes less power. The gasoline engine closes its throttle, so less mixture enters, with fuel and air in about the same proportion. The diesel takes in the same air and injects less fuel. General drawings."
- **Never show:** a gasoline state with the throttle open and less fuel (item B); spark timing or knock (item D).

## F3b "Power control, as the manual draws it" (folded manual drawing)

- **Source:** TM 9-8000 Fig. 2-18, PDF page 43, image 2 (1920 x 1106 px), printed p. 2-12 (check). US government work; same checks and export as F1b.
- **Caption:** "TM 9-8000's drawing of power control: a throttle valve in the gasoline engine's intake, and the fuel control of a diesel injection system."

## F4 "The work of pulling against the throttle" (drawn chart, toggle)

- **Placement:** Core mechanism, continued: the throttle and part load, after the pumping-work paragraph, before worked example 2.
- **Chart:** cylinder pressure (up) against cylinder volume (along), for the exhaust and intake strokes only, as two horizontal lines across the swept volume: the exhaust stroke at 1.05 bar absolute, the intake stroke at the pressure after the throttle. The rectangle between them is shaded and labelled "pumping work = pressure difference x swept volume". Swept volume 0.5 L.
- **Toggle:** "Part throttle (0.40 bar)" / "Unthrottled diesel (0.95 bar)". Readout: the work per cycle, 32.5 J and 5 J.
- **Rule (exact for the model):** W = (p_exhaust - p_intake) x V_swept, with p in pascals and V in cubic metres (Heywood pp. 168-169, ideal cycle). 32.5 J = (1.05 - 0.40) x 100 000 x 0.000 5; 5 J = (1.05 - 0.95) x 100 000 x 0.000 5.
- **Physical facts to check:** the intake line is below the exhaust line in both states (naturally aspirated: Heywood p. 47); the shaded area is the product shown; arrows show the exhaust stroke going from large to small volume and the intake stroke back.
  Compare against: Heywood Fig. 2-4 c (p. 47, the pumping loop at part load; reference only).
- **Caption:** "The ideal-cycle picture of pumping work: on the intake stroke the piston pulls against the low pressure after the throttle, on the exhaust stroke it pushes against about atmospheric. The shaded area is work taken from the crankshaft every cycle. Pressures illustrative; real pressures vary through each stroke (Heywood, 1988)."
- **Never show:** a 0.70 bar state or 17.5 J (partly guided 3); the numbers chosen for item B.

## F5 "Normal burning, knock and preignition" (drawn, three panels)

- **Placement:** Core mechanism, continued: knock and the compression-ratio limit, after the paragraph "A race inside the cylinder", before the numbered points.
- **Drawing:** the same chamber as F2, three panels side by side, each with a short strip of crank angle under it marking when burning started (spark mark or not):
  1. "Normal burning": one flame front from the plug, unburned mixture ahead of it, the front reaching the far wall.
  2. "Knock": the flame front from the plug partway across; in the unburned mixture ahead of it, at the far side, a second burning region that started by itself; label "unburned mixture lights by itself before the flame arrives".
  3. "Preignition": a flame starting at a hot spot (drawn on the exhaust valve head) before the spark; the plug not yet fired; the crank strip shows burning beginning before the spark mark.
- **Labels:** Spark plug, Flame front, "burned gas", "unburned mixture", Exhaust valve (panel 3), Knock, Preignition.
- **Physical facts to check:**
  1. In knock, the self-ignition is in the unburned mixture ahead of the flame, farthest from the plug, after a normal spark (TM para 4-40 c, Fig. 4-77; Heywood p. 375).
  2. In preignition the burning starts before the spark, from a hot surface (TM para 4-40 e(2), Fig. 4-78; Heywood p. 375); the source drawn is one TM names (overheated exhaust valve head; also spark plug or glowing carbon).
  3. Panel 1 is identical to F2's last panel except for crank angle labels.
  Compare against: TM 9-8000 Figs. 4-76, 4-77 and 4-78 (PDF pages 163, 164, 165, image 1 each).
- **Caption:** "Three ways the mixture can burn. Normally the flame from the spark plug burns it all. In knock, the last of the unburned mixture, squeezed and heated by the burning gas behind the flame, lights by itself before the flame reaches it. In preignition a hot spot lights the mixture before the spark. Drawings illustrative."
- **Never show:** any cause of knock (item C); any spark-timing control or "advance" or "retard" text (items D and F); a noise symbol (item F); the word "explosion" in panel 2's label or the caption (the lesson avoids it, glossary entry knock).

## F5b "Normal combustion, detonation and preignition, as the manual draws them" (folded manual drawing)

- **Source:** TM 9-8000 Figs. 4-76, 4-77, 4-78: PDF pages 163, 164, 165, image 1 each (800 x 781, 800 x 830, 800 x 860 px), printed pp. 4-53 to 4-55 (check). US government work; same checks and export as F1b. Viewed in the planning pass: each is a cut-away chamber with an overhead valve opening downward and a spark plug; the detonation drawing shows a second flame centre at the far side.
- **Caption:** "TM 9-8000's drawings of normal combustion, detonation (knock) and preignition."

## F6 "How much has burned, crank degree by crank degree" (drawn chart, slider)

- **Placement:** Core mechanism, continued: spark timing, after the paragraph "Why before TDC", before "Why there is a best timing".
- **Chart:** fraction of the mixture burned (0 to 1, up) against crank angle (-60 to +80 degrees, along), with TDC on the compression stroke marked as 0. A shaded band left of TDC marks "piston still rising"; right of it "piston going down".
- **Control:** slider "Spark at N degrees before TDC", N from 0 to 40 (Heywood p. 17's range is 10-40; 0 is included to show TM's "spark at TDC" case). Readout: "burned before TDC: x percent" and "half burned at y degrees after TDC".
- **Rule (exact for the model, from Heywood p. 390):** burned fraction x(theta) = 1 - exp(-a ((theta - theta_s) / dtheta)^(m + 1)) for theta > theta_s, else 0, with a = 5 and m = 2 (Heywood: fitted to measured engines), theta_s the spark angle (= -N), and dtheta = 60 crank degrees (inside Heywood's 30-90, p. 374; say "chosen for the drawing"). The model's start of burning is put at the spark; the caption says that real burning has a short delay after the spark (Heywood p. 390, flame development).
- **Readouts to check (solved by script before building):** the burned fraction at TDC and the angle of half burned, for N = 0, 10, 20, 30, 40. Solved by the text author's script (2026-12-15): N = 0: 0 % burned at TDC, half burned at 31.1° ATDC; N = 10: 2.3 %, 21.1° ATDC; N = 20: 16.9 %, 11.1° ATDC; N = 30: 46.5 %, 1.1° ATDC; N = 40: 77.3 %, half burned 8.9° before TDC. Half burned always comes 31.05° after the spark (60 × (ln 2 / 5)^(1/3)). The page's tutor note uses the slider at 20° and 30° BTDC (more burns before TDC); that is consistent with these readouts.
- **Physical facts to check:** the curve is S-shaped, starts at the spark and ends at 1 about dtheta later; moving the spark earlier moves the whole curve left without changing its shape; the curve never decreases.
- **Caption:** "How much of the mixture has burned at each crank angle, for a spark at the angle you choose. The S-shaped curve is a formula fitted to measured engines (Heywood, 1988), with the burn drawn as 60 crankshaft degrees. Illustrative; the spark timing for any engine comes from its manual."
- **Never show:** any speed, milliseconds or time readout (items A and partly guided 6); any throttle control or knock warning (item D); a pressure curve (F7 does that, static).

## F7 "Spark too early, best, too late" (drawn chart, static)

- **Placement:** Core mechanism, continued: spark timing, after the paragraph "Why there is a best timing".
- **Chart, left panel:** cylinder pressure (no scale) against crank angle (-60 to +100 degrees), three curves for three spark timings, distinguished by line style: "too early" (peak highest and earliest, near or before TDC), "best" (peak about 16 degrees after TDC), "too late" (peak low and late). The compression-only pressure (no burning) drawn dashed. Spark marks on each curve.
- **Right panel:** torque (no scale) against spark advance, a smooth curve with a broad, flat top marked "best timing", falling on both sides.
- **Physical facts to check:**
  1. The best curve peaks at about 16 degrees after TDC (Heywood p. 375; MIT 2.61 lecture 1 p. 3: 14-17).
  2. The too-early curve rises steeply before TDC (work spent pushing the piston up against burning gas); the too-late curve peaks late and lower (Heywood p. 374).
  3. All three curves follow the compression-only curve until their spark, and lie above it after.
  4. The torque curve's maximum is flat (Heywood p. 374, "quite flat").
  Compare against: Heywood Fig. 9-3 a and b (p. 374, reference shape only; do not copy or trace; do not use its 50, 30 and 10 degree labels).
- **Caption:** "Why there is a best spark timing. Too early, the piston pushes up against gas that is already burning; too late, the peak pressure comes late and lower. At the best timing the pressure peaks some degrees after TDC, about 16 in Heywood's rule (1988), and the torque changes little near it. Curve shapes illustrative."
- **Never show:** a "knock" label on the too-early curve (item C, D and F answers); any speed or throttle state (items A, D).

## F7b "Spark timing, as the manual draws it" (folded manual drawing)

- **Source:** TM 9-8000 Fig. 2-51, PDF page 64, image 1 (1856 x 975 px), printed p. 2-33 (check). US government work; same checks and export as F1b. Viewed in the planning pass: three views of piston and crank labelled 10 degrees BTDC, TDC and 10 degrees ATDC, with arrows for the direction of motion.
- **Caption:** "TM 9-8000's drawing of how spark timing is stated: the crank angle before or after TDC on the compression stroke at which the spark fires."
- **Not used:** TM Fig. 2-52 (PDF page 64, images 2 and 3): it says "explosion" and its text puts the peak pressure at TDC, which the lesson does not teach.

## F8 "Squeeze more, get more work: compression ratio and ideal efficiency" (drawn chart, static)

- **Placement:** Worked examples, continued: knock and spark timing, after worked example 7's first paragraph.
- **Chart:** ideal efficiency (0 to 0.7, up) against compression ratio (4 to 24, along), the curve 1 - r^(-0.3). Two horizontal bands under the axis: "gasoline engines, about 8 to 12" and "diesels, about 12 to 24" (Heywood p. 10). Points marked at r = 8, 10 and 16 with their values 0.464, 0.499 and 0.565 (worked example 7, solved by script). A note at r = 14: "real engines: little further gain above about 14 (Heywood pp. 196-197)". (The sentence is on p. 196, page image checked, and runs on to p. 197.)
- **Physical facts to check:** the curve rises steeply at low ratios and flattens; it passes through the three points; the bands match Heywood's ranges.
- **Caption:** "The ideal-cycle efficiency rises with compression ratio, fast at first and then more slowly (gamma = 1.3, Heywood, 1988). Real engines reach less. Knock holds a gasoline engine's compression ratio down; a diesel has no such limit."
- **Never show:** any other marked point (item E); a knock line, octane labels or a clearance-volume control (items C and E).

## Real photos

None of the catalogued photos (`sources/files/commons-photos/_meta.json`) shows a spark plug, a carburetor, a throttle body or a gasoline engine's ignition parts. Optional, not needed for the lesson: a licensed photo of a spark plug. If wanted, find one on Wikimedia Commons, confirm the license (one of `quality.PHOTO_LICENSES`) and author on its Commons page, compare its SHA-1, record the SHA-256, add it through `tools/export_photos.py`, and label only the parts certainly visible (insulator, threads, electrodes). Not downloaded in this planning pass.

## Manual drawings (US government works)

- TM 9-8000 Fig. 2-17 (PDF page 43, image 1): F1b.
- TM 9-8000 Fig. 2-18 (PDF page 43, image 2): F3b.
- TM 9-8000 Figs. 4-76 to 4-78 (PDF pages 163-165, image 1 each): F5b.
- TM 9-8000 Fig. 2-51 (PDF page 64, image 1): F7b.
- Considered, not used: Fig. 2-16 (PDF page 42, image 1: 8:1 against 20:1 cylinders; L01 already gives the ranges and item E must not be cued); Fig. 2-52 (see F7b); Fig. 15-7 (PDF page 349: spark plug construction with heat-range descriptions; not viewed; heat range belongs to the ignition module).
- Before export, check each page for a third-party credit line; TM's own "TA" drawing numbers are not credits.
