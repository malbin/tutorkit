# Design system: foundations

The design system has three layers. Each one uses only what the layer above it defines.

1. **Foundations** (this file): colour, type, space, icons, layout.
2. **Components and page rules**: `design/lesson-pages.md`.
3. **Pages**: `courses/<d>/pages/<id>.html`. The index, About and names practice pages follow the same foundations: `design/site-pages.md`.

`tools/page/lesson.css` holds the values, once, as named tokens at the top of the file. Below that block no rule may contain a raw colour, font size, spacing value or radius (the check fails on one). The style guide page, built by `python3 tools/lesson_page.py guide --out <folder>`, shows every token, icon and component as the real stylesheet draws them, in both themes. If this file and the style guide disagree, fix one of them.

To change the look of every lesson, change a token. To add a token, icon or component: show that nothing existing does the job, then add it here and to the style guide. A single page may deviate from any default, with a reason ("Deviating" in `design/lesson-pages.md`); what two pages need belongs here.

## Colour
Every colour has a job and is named for it.

| Token | Light | Dark | Job |
|---|---|---|---|
| `--ground` | #eef0ee | #161b1d | the page |
| `--surface` | #f8f9f7 | #1e2427 | figure plates, stop boxes |
| `--ink` | #1c2326 | #e4e8e6 | headings, questions, key sentences |
| `--body` | #353c3e | #cbcfce | running text |
| `--muted` | #5b676b | #9aa6aa | notes that can be skipped, labels |
| `--line` | #c9cfcc | #343d41 | borders |
| `--hair` | #dde1de | #2a3235 | light dividers |
| `--amber` | #7f5416 | #e0ad62 | place and structure: parts, ideas, examples, what to do next |
| `--amber-mark` | #a8752a | #d39a45 | amber shapes: rules, bullets, buttons in dark. Not text |
| `--blue` | #17608a | #85cdf0 | a word being defined |
| `--link` | #1d5872 | #8cc6de | links, always underlined, so they are never confused with a definition |
| `--green` | #23694a | #7fcfa2 | in the shop |
| `--red` | #a63c1c | #f0916c | caution, and nothing else |

- Text is at least 4.5:1 against what it sits on, in both themes (the check measures it).
- A box is its colour at 9% over the ground. Caution also has a 2px border.
- Colour never carries a meaning alone: there is always a word or an icon with it.
- **Drawings have their own colours** (`visuals/figures.css`): blue for intake, orange-red for exhaust, yellow for fuel, greys for metal. Page colours are never used to mean something inside a drawing, and drawing colours never appear in the text.

## Type
IBM Plex Sans for everything read. IBM Plex Mono only for labels inside drawings and the tutor message. Barlow Condensed only inside drawings. Weights: 400, 600, and 700 for the two largest titles.

| Token | Desktop | Phone | Line height | Use |
|---|---|---|---|---|
| `--t-title` | 50 | 34 | 1.1 | lesson title |
| `--t-part` | 42 | 32 | 1.15 | part title |
| `--t-idea` | 25 | 22 | 1.3 | idea heading, example title |
| `--t-lead` | 21 | 19 | 1.45 | opening paragraph, a term in a word list, figure title |
| `--t-body` | 18 | 17 | 1.65 | reading text, questions, button text |
| `--t-note` | 16 | 16 | 1.55 | boxes, notes, labels such as "Part 2", table cells |
| `--t-small` | 14 | 14 | 1.5 | contents list, figure notes, sources |

Seven sizes. Nothing on the page is smaller than 14px except the raised source numbers.

## Space
`--s1` 4, `--s2` 8, `--s3` 12, `--s4` 16, `--s5` 24, `--s6` 32, `--s7` 48, `--s8` 64, `--s9` 96.

Distance shows what belongs together:
- a heading and its text: `s2`;
- between paragraphs, or a sentence and its list: `s4` or less;
- around a box or figure: `s6`;
- before a new idea: `s7`;
- before a new example: `s8`;
- before a new part: `s9`.

The space above a heading is always at least three times the space below it. Corners: `--r1` 8px for buttons and small boxes, `--r2` 12px for plates and stop boxes.

## Icons
One family, in `tools/page/icons.json`: a 24 by 24 grid, 1.8 line, round ends, at most one filled detail, drawn in the current colour. Shown at 25px, always beside its word, hidden from screen readers.

| Icon | Word beside it |
|---|---|
| steps | Worked example |
| pencil | Practice with your tutor, On your own |
| split drop | Gasoline vs diesel |
| wrench | In the shop |
| triangle | Caution |
| speech bubble | End of part, End of the lesson |

An icon marks a kind of content the reader meets again and again. One-off content gets no icon. Headings get none.

## Layout
- Reading column 700px, about 75 characters. Figures up to 900px, from the same left edge.
- Contents list 216px on the left, `72px` from the column. Below 1180px it becomes a closed box above the title. Below 740px phone sizes apply.
- The contents list stays in view; nothing else does.
- Light and dark are equal. The page starts as the reader's system is set and remembers a change, on every page of the site (`tools/page/theme.js`).
- Motion: only drawings move, and only when asked or when in view with motion allowed. Small state changes take 150ms.
- Print: every step open, controls hidden.
