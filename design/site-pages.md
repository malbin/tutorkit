# The pages around the lessons

The course index, the About page and the names practice pages. They are built by `tools/build_site.py` (`index_page`, `about_page`, `practice_page`) and use the same foundations as the lesson pages: `tools/page/lesson.css` for the tokens and the frame, and `tools/page/site.css` for the few rules of their own. Nothing in `site.css` holds a raw colour, size, space or radius (the check fails on one).

## What they are for
- **Index:** two readers. Someone new needs to know what this is and how to start; someone coming back wants the next lesson. So: what the course is, then how to start, then the lessons. The second way to study (Claude Code, six steps) is a closed box, so the lessons stay near the top. On a wide screen the contents beside the page jump to Getting started, the lessons and each module.
- **About:** said once for the whole course. One text, an amber heading for each subject, contents beside it.
- **Names practice:** a lesson's practice sets without the lesson text. The figures sit where a lesson page has them (`#lesson`) and look the same; the practice itself is unchanged.

## Rules settled
- The same frame as a lesson page: contents column on the left, one reading column, one left edge. The title is where a lesson's title is, so moving between pages nothing jumps.
- Course name and place ("Lesson 2 of 9") at the top of the left column, as on a lesson page; no other line above the title.
- Large ink titles for the index's two sections, each over a grey line. Amber headings for modules and for the subjects of About and the practice sections, as for ideas in a lesson.
- A lesson in the list: its number in amber, its title as a link (blue, a light underline), then its time and the practice link in grey. Material not written yet is grey text with "Not written yet", no number and no link.
- No labels in capitals or in the code font; the code font only for commands and file names.
- Below 1180px the contents beside the page are left out; the light and dark button stays above the title.

## Light and dark
One choice for every page, the old-layout lesson pages included: `tools/page/theme.js`, inlined in the head of each page before any style, so that no page shows the other theme first. It keeps the choice in this browser (`localStorage`, key `lesson-theme`), follows the system setting while nothing is chosen, and still switches the page it is on when storage is not available. Every page with a dark rule for the system setting has the same colours for a forced `data-theme`, its figures included (the tests check both).
