# Spine unit 04 "Many cylinders" → internal M03 (target D2)

Source: How Engines Work Academy, Car Engines, lesson 04, https://www.howengineswork.com/academy/car-engines/layouts (inventory and fingerprint in `howengineswork-car-engines.json`, retrieved 2026-11-12). The spine sets **topics and framing only**; every technical claim taught internally is checked against `sources/catalog.json`. This file paraphrases the source and does not reproduce it.

**Limitation (2026-12-13):** the unit page could not be re-read for this analysis (automated fetching of the site was blocked in this session). Section 1 is built from the 2026-11-12 inventory only: section headings, activities, outcome summary. Re-read the page (`study.py spine --check`, then a manual read) and complete section 1 before the lessons are validated; the internal plan does not depend on it, because its content comes from the catalogued sources.

## 1. What the source unit does (preparation steps 1-2)
- **Format:** about a 6-minute read in two sections ("The layouts", "Why engines shake"), a cylinder configuration simulator and an optional 5-question multiple-choice self-check (recognition level, about D0).
- **Central ideas (from the inventory):** the common cylinder layouts; firing order; why some engines shake.
- **Intended outcomes (inferred; to confirm on re-reading):** name the layouts; say what a firing order is; say why some layouts shake more than others.
- **Self-check topics:** not inventoried by topic on 2026-11-12; record them on re-reading (topics only, never the questions).

## 2. Gaps, prerequisites and doubtful simplifications (steps 3-4)
| # | Idea | Assessment | Internal treatment |
|---|---|---|---|
| S1 | Layout names and how cylinders share the crank | Covered by TM 9-8000 para 2-19 and para 3-9 c; Heywood p. 20 | L05-O1 |
| S2 | Firing order | Defined in TM 9-8000 Definition of Terms and DOE ME-01 p. 17; example orders in TM Fig. 2-26 (1-3-4-2, 1-5-3-6-2-4, 1-8-4-3-6-5-7-2) | L05-O3 |
| S3 | "More cylinders, smoother" | Sound as far as it goes (TM para 2-15; Heywood p. 19-20), but "smooth" mixes power-stroke spacing, shaking forces and crankshaft twist. TM para 2-19 b calls V engines smoother than in-line ones because of the shorter crank (torsional vibration), while Heywood p. 20 calls the V-6 less well balanced than the in-line six (secondary rocking moment). Different kinds of vibration; both hold. | L05-O2, L06-O2 (evaluate-claim) |
| S4 | Why engines shake | Needs primary and secondary inertia forces, which need L03's TDC/BDC asymmetry (Heywood p. 20, eq. 13.17 p. 732) | L06-O1, L06-O2 |
| S5 | Power-stroke length | TM para 2-15 b: about 145 crank degrees of useful push (exhaust opens early), so a four has 35-degree gaps, a six 25 degrees of overlap, an eight 55 (TM Fig. 2-26). A simulator that treats the power stroke as 180 degrees would hide this; check on re-reading. | L05-O2 |
| — | **Likely omitted by a car survey:** counterweights, torsional vibration and the vibration damper, working out every cylinder's stroke from the firing order and the throw pairs, the link to TDC on the compression or exhaust stroke | Needed for timing and valve-lash work on a diesel rebuild | L05-O3, L06-O3 (deviation DEV-08) |

**Foundational material the unit assumes or skips, taught in M03:** measuring crank rotation in degrees; adding forces as arrows; a wave that repeats once per turn and one that repeats twice; the L03 refresher (acceleration larger at TDC than at BDC). Taught in the prerequisite sections of L05 and L06; this does not lower the D2 core objectives.

## 3. Expansion into internal lessons (steps 5-8)
| Internal lesson | Objectives (depth) | Why separate |
|---|---|---|
| **L05** Many cylinders: layouts, power strokes and firing order | O1 (D1 foundation), **O2, O3 (D2)** | Needs L01's TDC on the compression or exhaust stroke (valve-states, a prerequisite that is often shaky: check it first) and L02's throws; it is the basis of every timing and lash job |
| **L06** Shaking and twisting: balance, counterweights and the vibration damper | **O1-O3 (D2)** | Needs L03's inertia force and its asymmetry, which L05 does not; two new concepts with a new kind of reasoning (adding arrows, splitting a wave). One lesson for both would be five objectives and four new concepts, over the four-concept limit seen with L03 |

Crosswalk (machine-readable via `python3 tools/study.py crosswalk`):
- hew-car-engines/hew-04 "Many cylinders" → M03 Many cylinders: layouts, firing order and balance
  - L05 → L05-O1..O3 → sections (taught_in) → items to be written (blueprint `plans/L05.md`)
  - L06 → L06-O1..O3 → sections (taught_in) → items to be written (blueprint `plans/L06.md`)

## 4. Depth differentiation (D1 vs D2)
| | D1 (Foundations) | D2 (Introductory college), as planned |
|---|---|---|
| Objectives | Say that more cylinders give more frequent power strokes; say that counterweights balance the crank; name the damper | Compute power-stroke spacing and compare it with the real power-stroke length; work out every cylinder's stroke from a firing order and throw pairs; size the primary and secondary forces and predict which cancel by adding arrows; evaluate "smoother" claims; explain the damper and predict a failed one's effects |
| Assessment | Explain or predict one mechanism at a time | Integration (strokes from firing order plus valve evidence; secondary shake at two speeds) and transfer (shop claims about which cylinder is on compression; layout trade-off claim; post-rebuild vibration diagnosis) |

## 5. Source coverage (step 9 input)
- **Covered by catalogued sources:** layouts (TM 9-8000 para 2-19, Fig. 2-41; Heywood p. 20); power-stroke spacing and overlap (TM para 2-15, Fig. 2-26); throw arrangements (TM para 3-9 c, Fig. 3-35); firing order (TM Definition of Terms, Fig. 2-26; DOE ME-01 p. 17); counterweights, deflection, torsional vibration and dampers (TM para 3-9 d, Figs. 3-36, 3-37); primary and secondary balance, rocking moment, in-line four vs six vs V-6 (Heywood pp. 19-20); piston acceleration (Heywood eq. 13.17, p. 732).
- **Reasoning only:** the half-cycle partner rule for paired throws; arrow sums for the in-line four and six; mirror symmetry and rocking; the two-wave approximation of eq. 13.17; the in-line three transfer case.
- **Not covered; flagged rather than taught:** flywheel sizing and speed variation; resonance and natural frequencies of the crankshaft; balance shafts; uneven-firing V engines; the term "firing interval" (needs a source).
- **Engine manual only:** the learner's engine's firing order and cylinder numbering; damper inspection and replacement; weight-matching tolerances.

## 6. Validation history
None yet: L05 and L06 are `draft_outline` blueprints (2026-12-13).
