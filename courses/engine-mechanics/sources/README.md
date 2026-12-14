# Sources for engine-mechanics: how to use them

These instructions are for the reviewer (`/audit`), lesson author (`/plan`) and tutor. The catalog of sources is `catalog.json`. The files themselves are in `files/<source-id>/`, which git does not track. Purchased books must never be committed or quoted at length.

**The one exception: `../visuals/photos/`.** Nothing in `files/` is ever committed. Git does track ready-made copies of the images that photo figures show (cropped and resized, not the originals), so the lesson pages build from a fresh clone. This covers only images whose license allows redistribution: the `commons-photos` images (CC BY-SA 3.0, CC BY-SA 4.0, public domain) and single drawings from US government manuals (`tm-9-8000`, and `doe-hdbk-1018-v1`, which is DOE-HDBK-1018 and is marked "Distribution Statement A. Approved for public release; distribution is unlimited", on the same terms as `tm-9-8000`). A figure that the handbook credits to a third party must not be used; check the figure's page before adding it. Never add a figure or page image from `heywood-1e`, `mit-2-61` or `openstax-college-physics-2e` (CC BY-NC-SA 4.0, non-commercial only), or anything whose license is unclear. Author, license, source link and changes for each image are in `../visuals/photos/CREDITS.md`.

## Course scope: what the sources must support
"Gas and diesel engine 101": concepts, causal mechanisms, typical ranges, and the *kinds* of specification that exist and why they matter. The learner looks up specs; they never memorize them. Lessons and assessments must not ask for engine-specific numbers.

## Authority depends on the claim
No source outranks every other on every question. Classify each claim (`category` in the claims ledger), then use the sources that have authority for that category (`authority_for` in `catalog.json`; `study.py validate` refuses a `verified` claim whose citations lack it).
| Claim category | Authoritative sources | Notes |
|---|---|---|
| `engine-specific` (this engine's specs, procedures, clearances, torque values) | `engine-manual`, or the supervising mechanic | Wins over anything general *for this engine*. Not acquired until the engine is identified, so such claims are `defers-to-manual`. |
| `principle` (mechanisms, definitions, formulas, causal relations) | `heywood-1e`, `mit-2-61`; `tm-9-8000` and `doe-hdbk-1018-v1` for 101-level statements | Heywood is the default for equations; confirm them on the page image. |
| `typical-range` (ranges across engines) | `heywood-1e`, `mit-2-61` | MIT 2017 may update Heywood 1988 where technology changed: record that as a conflict note, not a silent override. |
| `hardware-practice` (how parts are arranged, driven, handled) | `tm-9-8000`, `doe-hdbk-1018-v1`, `navedtra-14264c`, `heywood-1e` | The practice manuals are 1985–2018; flag what is dated for modern engines (common rail, electronic controls). |
| `technology-status` (what is current) | `mit-2-61` | Heywood 1988 cannot settle present-day questions. |
| `physics` (general mechanics, units, vibration: force, mass, acceleration, vectors, work, power, torque, angular speed, pressure, density, simple harmonic motion) | `openstax-college-physics-2e` | Authority for general physics and units. The engine texts stay the authority for anything about engines (an engine's torque, power or pressure figures, how a part works); this book says only what the physical quantity is and how it is calculated. Cite chapter and section plus the PRINTED page (printed = PDF page - 18); page finder: `openstax-college-physics-2e-index.md`. Algebra-level only. `openstax-university-physics` (calculus-based) stays catalogued as a placeholder, not downloaded. |
| `curriculum-framing` | the curriculum spine (`spine/`) | Topic and sequence only; never makes a technical claim `verified`. |

Web or secondary sources are a last resort: say so explicitly, and they can never make a claim `verified` on their own.

## How a reviewer checks a lesson
1. Run `python3 tools/study.py sources` to see which files are present. If any text-layer PDF lacks its text file, run `python3 tools/study.py sources --extract`.
2. List the lesson's substantive claims in `courses/engine-mechanics/claims/<lesson>.json`: facts, numbers, formulas, how hardware is arranged or driven, and safety statements. Skip definitions the lesson itself introduces.
3. Search the text files (for example `grep -n -i "compression ratio" files/*/*.txt`), then read the surrounding passage. Cite a **printed** page or section, plus the scan or PDF page if that helps.
4. **Check every number, symbol and formula against the page itself**, not just the extracted or OCR text. For Heywood, render the page image with `tools/scan/` and use `-KeepPng -Only <scan>`.
5. Give each claim a `kind` (sourced-fact, simplified-model, illustrative-assumption, instructor-example, safety), a `category` (table above), the `objective_ids` it supports, and one status:
   - `verified`: a tier 1–4 source supports it at the cited location.
   - `reasoning`: no source states it directly, but it follows from cited principles. Write out the chain.
   - `defers-to-manual`: the lesson deliberately gives no value and points to the engine manual.
   - `unverified`: no adequate source found yet.
   - `conflict`: the sources disagree. Describe the disagreement and resolve it with the authority table above, or leave it open (an open conflict blocks `reviewed`).
6. Record a paraphrase, not a long quotation (one short phrase at most).
7. A lesson can become `reviewed` only when it has no `unverified` or `conflict` claims and `python3 tools/study.py validate` passes. An LLM checking sources is still not a human expert review. Record who checked each claim.

## Adding a source
Put the file in `files/<new-id>/`, add an entry to `catalog.json` (role, license, origin, use_for, caveats), then run `python3 tools/study.py sources --extract --record-hashes`. For image-only scans, see `tools/scan/README.md`.

## Adding or changing a photo figure
Confirm the image's license on its source page and record it in `catalog.json` and in the figure's `credit` (`visuals/figures.json`), with the source file's `sha256`. Then run `python3 tools/export_photos.py --domain engine-mechanics` on the computer that has `files/`, and commit what it writes in `visuals/photos/`. `study.py validate` refuses unlisted, changed, uncredited or wrongly licensed images there, and warns when an image no longer matches its figure's entry.
