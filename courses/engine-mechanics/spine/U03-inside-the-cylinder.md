# Spine unit 03 "Inside the cylinder" → internal M02 (target D2)

Source: How Engines Work Academy, Car Engines, lesson 03, https://www.howengineswork.com/academy/car-engines/cylinder (retrieved 2026-11-12; inventory and fingerprint in `howengineswork-car-engines.json`). The spine sets **topics and framing only**. Every technical claim taught internally is checked against `sources/catalog.json` (see `claims/L02.json`, `claims/L03.json`). This file paraphrases the source and does not reproduce it.

## 1. What the source unit does (preparation steps 1–2)
- **Format:** about a 5-minute read in three sections ("The piston's hard life", "Straight push, round output", "Bore, stroke, character"). It has a labelled crank-slider diagram (bore, TDC/BDC, rod length l, throw r, crank angle θ, stroke = 2r), a collapsible maths panel on the crank-slider position equation, a crank-geometry simulator, and an optional 5-question multiple-choice self-check.
- **Central ideas:**
  - Piston, rod and crank convert a straight push into rotation.
  - The piston works under high pressure, temperature and reversal rates.
  - Rings seal the piston against the bore.
  - Piston motion is not sinusoidal because the rod has finite length.
  - Bore and stroke set an engine's "character".
- **Intended outcomes (inferred; the page states none):**
  - name the slider-crank parts and what they do;
  - say why piston motion is not a pure sine wave;
  - relate the bore/stroke ratio to low-rpm pull versus high-rpm capability.
- **Self-check topics (5 items, recognition level about D0):**
  - what the mechanism converts;
  - what rings do;
  - why motion is not sinusoidal;
  - what a long stroke tends to do;
  - reversal rate at a given rpm.

## 2. Gaps, prerequisites and doubtful simplifications (steps 3–4)
| # | Source idea (paraphrased) | Assessment | Internal treatment |
|---|---|---|---|
| S1 | Long stroke gives leverage, hence low-rpm torque | **Misleading simplification.** At equal displacement and bmep, torque is equal (Heywood p. 57, eq. 2.40). A long stroke adds torque only by adding displacement. | L02-O4, L03-O4; Q11, Q15, Q16 |
| S2 | Big bore with short stroke keeps piston speed manageable at high rpm and leaves room for big valves | Speed part **confirmed** (Ū = 2LN; 8–15 m/s envelope, Heywood p. 45). The valve-room part is plausible but **not checked** in our library and is not taught. | L03-O4 |
| S3 | Finite rod length makes the piston faster near the top of the stroke and slower near the bottom | **Confirmed.** Fig. 2-2 shows peak speed before 90° (p. 45); eq. 13.17 gives a larger acceleration at TDC than at BDC (p. 732). An automated fetch summary flagged this as "likely reversed", which was itself wrong. | L02 go-deeper; L03 Core mechanism 3 |
| S4 | At 6000 rpm a piston reverses about 200 times per second and sees over 2000 g | Reversal count **confirmed** by arithmetic. The 2000 g figure is **conditionally plausible**: it needs a stroke of about 78 mm with R = 3.5, and the page gives no dimensions. | L03 worked example "how hard does a piston reverse, and is a website's claim right?" |
| S5 | An engine "pedals four hundred times a second" | **Incorrect as arithmetic:** 6000 rpm is 100 rev/s. Rhetorical; not taught. | none |
| S6 | Combustion up to about 100 bar; about 2000 °C flame on the crown | **Not checked.** Our library gives no typical peak-pressure value. The flame temperature is a gas temperature, not the crown's surface temperature. Not taught as fact; L03 labels its pressures as illustrative. | L03 (illustrative pressures) |
| S7 | Three rings seal the piston; worn rings cause power loss and oil burning | Partly covered by L01 Q03 (worn rings and cold start). Detailed treatment deferred. | L04 (outline) |
| S8 | The piston is cooled from below by oil spray | **Not checked;** deferred. | L04 / M06 |
| — | **Omitted by the source:** displacement, compression ratio, force = pressure × area, torque from work per cycle, inertia force and its rpm² scaling, rod tension, the mean-piston-speed limit, power per piston area, liners, wear | Needed for D2 and for a diesel rebuild | L02, L03, L04 (deviations DEV-01, DEV-02, DEV-03) |

**Foundational material a D2 novice needs that the spine assumes or skips:**
- pressure = force / area, with SI units;
- the circle-area formula;
- F = m·a;
- rpm → rad/s;
- torque as force × perpendicular distance;
- work = torque × angle.

These are taught explicitly in the prerequisite sections of L02 and L03 (L03-O1 is a D1 *foundation* objective). That does not lower the D2 core objectives.

## 3. Expansion into internal lessons (step 5–8)
The number of lessons follows from the objectives and their prerequisites (about 35–40 minutes each for a novice), not from a fixed ratio:

| Internal lesson | Objectives (depth) | Why separate |
|---|---|---|
| **L02** Piston, rod and crank: geometry, displacement, compression ratio | O1 (D1 foundation), O2 (D1 foundation), O3 (D1 foundation), **O4 (D2)** | Geometry and the torque-from-work argument are prerequisites for forces |
| **L03** Forces in the running engine: gas load, inertia, bore/stroke trade-off | O1 (D1 foundation), **O2–O4 (D2)** | Needs L02's geometry and torque; four new concepts are the limit for one session |
| **L04** Liners, rings, sealing and wear (outline) | not yet written | Needs the side thrust (L03) and the shop context (engine identification, photos) |

Crosswalk (machine-readable via `python3 tools/study.py crosswalk`):
```
hew-car-engines/hew-03 "Inside the cylinder"
  └─ M02 Inside the cylinder (internal unit)
       ├─ L02 → L02-O1..O4 → sections (taught_in) → Q07–Q11 → attempts (objective_refs)
       ├─ L03 → L03-O1..O4 → sections (taught_in) → Q12–Q17 → attempts (objective_refs)
       └─ L04 (draft_outline)
```

## 4. Depth differentiation for L03 (D1 vs D2)
The D1 variant is stored as data in `U03-L03-D1-variant.json`. The tests show it passes the D1 profile and fails the D2 profile. That is the deterministic proof that a deeper target changes requirements rather than length.

| | **D1 (Foundations)** | **D2 (Introductory college), as built** |
|---|---|---|
| Objectives | Explain *that* the piston must stop and reverse, so the rod feels a force that grows with speed. Explain that a bigger piston feels more force at the same pressure. Describe a long stroke as giving a lower rpm limit. | **Estimate** acceleration and inertia force from r, R, N and m. **Predict** rpm² and stroke scaling. **Combine** gas and inertia loads at three cycle points. **Evaluate** bore/stroke choices with three governing relations and judge "long stroke = torque". |
| Instruction | One mechanism at a time, in words and a diagram: reversal needs force; pressure acts on area. No formulas beyond F = p·A. | Governing relations with assumptions stated (dead centres only, friction neglected, illustrative masses); the scaling laws; where each relation breaks (boundary conditions); source-checked typical ranges. |
| Worked examples | "A heavier piston at the same rpm needs a bigger force to reverse it. Why?", worked verbally. | Multi-step estimates with units, plausibility checks, and testing a spine claim (2000 g) against stated assumptions. Equal-displacement A/B design comparison with a cross-check. |
| Assessment | Explain or predict single mechanisms: "Why does the rod load rise with rpm?" (mechanism, demands explain/predict). | Quantify plus predict-change plus trade-off plus evaluate-claim, in unfamiliar but bounded cases: overspeed with the fuel cut and a stretched cap bolt (Q14), a backhoe design choice at fixed rpm (Q15), a stroked engine at a fixed piston-speed limit (Q16), rod force and its sign at three cycle points and at 25% more speed (Q17). |
| Advancement | D1 rule: 2 independent mechanism+ items rated D1+. | D2 rule: 2 independent mechanism+ items rated D2+, including integration or transfer, one outside practice. **D1-rated evidence cannot establish D2.** |

## 5. Source coverage for the unit (step 9 input)
- **Covered by catalogued sources** (Heywood 1e, confirmed on page images):
  - geometry and typical ratios (p. 43);
  - Ū and its envelope (pp. 44–45);
  - work per cycle (pp. 46–47);
  - torque, mep and specific power (p. 57);
  - design trends (p. 59);
  - diesel peak-pressure timing (p. 195);
  - piston force balance, side thrust and acceleration (pp. 731–732).
- **Reasoning only:**
  - SI definitions and F = m·a (`openstax-university-physics` is catalogued but not downloaded);
  - dead-centre rod load and tension;
  - big-end cap loading;
  - all worked arithmetic.
- **Not covered; flagged rather than taught:**
  - typical peak cylinder pressures;
  - piston crown temperature;
  - valve area versus bore;
  - modern (post-1988) piston-speed ranges.
- **Engine manual only:** masses, governed speed, rod-bolt procedures, weight-matching tolerances, all clearances.

## 6. Validation history (step 9)
Machine-readable record: `validation/L02.json`, `validation/L03.json` (and `validation/L01.json` for the prerequisite lesson); `python3 tools/study.py validation --lesson <id>` summarises them.
- **Round 1 (independent fresh-context validators, 2026-11-12):** every lesson came back FAIL, and the major findings were real.
  - L03: the rod-loading concept had only one item (Q14), so it could never reach "applied". Q14 also partly echoed the lesson. A minor finding: Q15 used an untaught "ceiling envelope" idea.
  - L02: the piston-protrusion practice was asserted without any source.
  - L01: objective O5 (compression vs overlap TDC) was assessed but never taught.
- **Revision (generator):** targeted fixes per finding.
  - L03: a new item Q17; Q14 rewritten as diagnose/evaluate; the TDC/BDC asymmetry mechanism explained; the diesel load simplification labelled; a split point marked.
  - L02: the diagram redrawn; the protrusion practice reworded as a question for the mechanic; the worked example extended with propagation and a plausibility check.
  - L01: worked examples for "which TDC" and the half-turn error; Q02 and Q04 rebuilt; Q18 and Q19 added.
  - Items whose meaning changed got new versions.
- **Outcome:**
  - **L03:** round 2 PASS_WITH_NOTES, approved. Open: practice 5 mirrors Q15; Q14 criterion 6 is unprompted; the split point is unclear.
  - **L02:** round 2 FAIL, because my revision added an unsourced claim ("plausible resurfacing cut"). Round 3 PASS_WITH_NOTES, approved. A one-phrase technical slip found in round 3 was fixed afterwards, which made the approval stale. Cycle 2 revalidated it: PASS_WITH_NOTES, approved. Open: Q11(a)–(d) mirror the worked propagation; diagram label placement.
  - **L01** (prerequisite lesson, outside U03): round 2 caught a long-standing error that survived every earlier review. A cam gear "half a cam turn off" is not a valve-timing fault at all; the real fault is a pump one revolution off the cam. My reframing in round 3 still contradicted itself, so the loop **stopped at FAIL after 3 rounds** (decision recorded). Targeted fixes followed; cycle 2 (2026-11-13) passed with notes at round 2 and L01 is approved. Open notes concern only the assessment bank (Q18 repeats Q03(b), example 3 previews Q06, Q19(a) repeats Q04(a)).
