# The pages around the lessons

The course index, the About page and the names practice pages. They are built by `tools/build_site.py` (`index_page`, `about_page`, `practice_page`). All share the colours, the typeface and the light and dark button of `tools/page/lesson.css`. About and the practice pages also share the lesson frame, with a few rules of their own in `tools/page/site.css`. The index does not: it has its own layout in `tools/page/index.css`.

## The index
An index is not a lesson. It is looked at, not read through, so the lesson frame (one narrow column, contents beside it, a large title for each part) works against it: tried once, it hid the lessons a screen down. Judge the index by eye and by its job; the lesson rules do not bind it.

Its job: say what this is, start you off, show the whole course at a glance.
- **The opening:** the title large, what the course is, one button to Lesson 1 and a link to how to study. Beside it one of the course's own drawings, `courses/<domain>/visuals/cover.svg`, saved from a lesson figure by `tools/export_cover.py` with its labels left out and nothing else changed. A course without one gets the text alone.
- **The picture moving:** a course may also have `visuals/cover.js`, which draws the same parts again and moves them. For the engine course: the crank turns slowly, eases to a stop with the crankpin at the top, the parts come out along the dashed lines in the order a person would take them out, hold as the still picture, go back together and run again (about 21 s a loop). The view is a little closer while the parts are together. It starts from the still picture, so nothing jumps and the page does not move.
- **Pause:** a small round button by the drawing's lower corner pauses and plays it. The loop also stops while the picture is out of view or the tab is hidden. With reduced motion asked for, the still picture stays and the button offers Play. Without scripts there is only the still picture. The drawing stays hidden from screen readers; the button is not.
- **The lessons:** straight after the opening and across the full width. Modules on the left, their lessons on the right, times lined up at the edge. Material not written yet is grey, "Not written yet", with no number and no link.
- **Two ways to study:** side by side after the lessons, both open.
- Sizes and spaces are set in `index.css` for this page; they need not come from the lesson scale.

## About and the names practice
- **About:** said once for the whole course. One text, an amber heading for each subject, contents beside it.
- **Names practice:** a lesson's practice sets without the lesson text. The figures sit where a lesson page has them (`#lesson`) and look the same; the practice itself is unchanged.
- The same frame as a lesson page, so moving between them nothing jumps. Course name and place ("Lesson 2 of 9") at the top of the left column; no other line above the title.
- No labels in capitals or in the code font; the code font only for commands and file names.
- Below 1180px the contents beside the page are left out; the light and dark button stays above the title.

## Light and dark
One choice for every page, the old-layout lesson pages included: `tools/page/theme.js`, inlined in the head of each page before any style, so that no page shows the other theme first. It keeps the choice in this browser (`localStorage`, key `lesson-theme`), follows the system setting while nothing is chosen, and still switches the page it is on when storage is not available. Every page with a dark rule for the system setting has the same colours for a forced `data-theme`, its figures included (the tests check both).
