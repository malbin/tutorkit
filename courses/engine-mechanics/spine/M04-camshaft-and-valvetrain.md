# Supplemental module M04 "Camshaft and valvetrain" (target D2): no spine unit

The web-course spine (How Engines Work Academy, Car Engines) is a short gasoline-car survey with no valvetrain unit. It touches valves only in its four-stroke unit (hew-02, section "Valves keep the time"), which L01 already maps. M04 is therefore supplemental (deviation DEV-06) and is placed right after M03 in the order of the mechanics' manual TM 9-8000 chosen by the course owner on 2026-12-13 (deviation DEV-04). This file records the analysis that a spine unit file would hold, using TM 9-8000, DOE-HDBK-1018 and Heywood as the framing sources. It paraphrases them and does not reproduce them.

## 1. What the framing sources do (preparation steps 1-2)
- **Spine (hew-02, "Valves keep the time"):** from the 2026-11-12 inventory only (the page could not be re-read on 2026-12-13): valves open and close in step with the strokes. Recognition level; no construction, layouts, angles or lash.
- **TM 9-8000** (mechanics' manual, 1985/1988): classification by valve arrangement (para 2-18: flathead, overhead valve, single and double overhead camshaft), valve timing (para 2-26: opening and closing points, duration, overlap, piston dwell near the dead centres), valves and seats (para 3-12), camshafts and tappets (para 3-13: support, drives, tensioners, timing marks, auxiliary functions, mechanical and hydraulic tappets, lobe-to-tappet contact), valve operating mechanism (para 3-14: pushrods, rocker arms, adjusting clearance).
- **DOE-HDBK-1018 ME-01:** camshaft, followers, pushrods, rockers, lash and camshaft location on diesels (pp. 10-11); a generic four-stroke diesel's valve and injection timing (pp. 22-25) and a two-stroke example in which the lash takes up 9 crank degrees (p. 25).
- **Heywood:** valve and valvetrain basics (p. 15), valve timing ranges, lift definitions and maximum lift (pp. 221-224), valvetrain configurations and loads (pp. 737-739).
- **Intended outcomes for the course:** name and explain the valve assembly; compare layouts and drives; trace lobe-to-valve motion; compute timing angles and lobe positions; predict lash effects; know which specs exist and that the manual gives them.

## 2. Gaps, prerequisites and doubtful statements (steps 3-4)
| # | Statement or gap | Assessment | Internal treatment |
|---|---|---|---|
| V1 | Spine and L01 never show what a valve looks like | A newcomer may picture a flap such as a carburetor butterfly; L01 has since gained valve head, stem and seat | L07-O1 builds on it with the full assembly |
| V2 | L01 gives little on how the cam works the valves | Learner request (2026-12-13) | L08-O1 (link by link), L08-O2 (angles) |
| V3 | Learner reasoned the intake and exhaust lobes of one cylinder are a quarter turn apart (one hint) | Right for textbook timing; real timing gives about 100 cam degrees (DOE numbers) or 109 (TM Fig. 2-55); reasoning from sourced numbers | L08 worked example 2, guided example 3 |
| V4 | TM para 3-12 a: each cylinder must have one intake and one exhaust valve | A minimum: Heywood p. 222 and its diesel examples show four-valve heads | L07 counterexample |
| V5 | TM para 2-26 e: piston fastest halfway through the stroke | Contradicted by Heywood p. 45 and DOE p. 25 (63 degrees before TDC in its example); not taught (already noted for U03 S3) | L08 section 4.4 note |
| V6 | TM Fig. 2-55 timing (intake closes 71 after BDC, exhaust opens 78 before BDC) | Outside Heywood's typical ranges (p. 224: 40-60 and 50-60); a different example engine, not an error. Shows that timing varies | L08 counterexample; guided example |
| V7 | TM para 2-18 b: cam-in-block "most popular" for gasoline and diesel | Dated (1985); flag as such | L07 section 4.3 |
| V8 | "Rocker ratio", "lobe separation angle", "valve float", "base circle", "harmonic balancer" | Common shop terms not found in the catalogued sources (base circle already pending in the glossary) | Plain descriptions; open questions |
| — | Lash effects on timing | Supported by DOE p. 25 (lash takes up crank degrees before the valve moves) and Heywood p. 221 (timing points defined at a lift plus the lash) | L08-O3 |

**Prerequisites assumed and where they come from:** L01 (valve-states, cam-crank-timing), L02 (lever arm), L04 (leak direction from pressure), L03 (speed-squared scaling), L05 (firing order and each cylinder's stroke). M04 follows M03 so that L08 can use L05: deciding which valves can be checked at one crank position needs the firing order.

## 3. Expansion into internal lessons (steps 5-8)
| Internal lesson | Objectives (depth) | Why separate |
|---|---|---|
| **L07** Valves and valvetrains: the parts and how they are laid out | O1 (D1 foundation), **O2, O3 (D2)** | About fifteen new part names (valve assembly, lifter types, drive parts), each needing names practice on a drawing and a photo; plus leak and heat reasoning and the layout comparison |
| **L08** How the cam opens the valve: lift, timing angles and lash | **O1-O3 (D2)** | Quantitative and phase reasoning (lever, speed squared, crank and cam degrees, lobe angles, lash), which needs L07's parts and L05's firing order. One lesson for both would be six objectives and four new concepts plus the names load |

Crosswalk: M04 (supplemental, no spine unit) → L07 → L07-O1..O3; L08 → L08-O1..O3; blueprints `plans/L07.md`, `plans/L08.md`.

## 4. Depth differentiation (D1 vs D2)
| | D1 | D2, as planned |
|---|---|---|
| Objectives | Name the parts and say what each does; say that lash is a gap that lets parts expand | Predict leak direction from pressures, including under boost; compare layouts by mass, lash location and access; compute lift through the rocker lever, timing angles, lobe angles and spacing; predict lash and spring effects at speed; decide which valves can be checked and which need the manual |
| Assessment | Single-mechanism explain or predict | Integration (lobe angles with firing order; which valves at one crank position) and transfer (boosted-engine leak claim; tight-lash diagnosis) |

## 5. Source coverage (step 9 input)
- **Covered:** TM 9-8000 paras 2-9, 2-14, 2-18, 2-26, 3-12 to 3-14 and Figs. 2-9, 2-36 to 2-39, 2-53 to 2-56, 3-46 to 3-60, Definition of Terms; DOE ME-01 pp. 10-11, 22-26; Heywood pp. 15, 19, 45, 220-224, 737-739.
- **Reasoning only:** the rocker arm as a lever; spring force needed rising with speed squared; lobe angles from the middles of the open periods (symmetric lobes assumed); lash effects on opening, closing, lift and seating; which valves are free at a crank position; leak direction at a worn guide under boost.
- **Not covered; flagged:** cam profile design, ramps and asymmetric lobes; valve spring surge; noise from excess lash; seat and face angle practice beyond naming that angles exist; variable valve timing (modern; MIT 2.61 would be the authority).
- **Engine manual only:** the learner's engine's layout, lash values and method, crank positions for setting lash, valve timing data, guide and seat limits, spring checks.

## 6. Validation history
None yet: L07 and L08 are `draft_outline` blueprints (2026-12-13).
