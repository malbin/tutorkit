# Design language for lesson pages

Every lesson page is laid out by hand: someone reads the lesson, decides what belongs beside what, and writes the page. This file holds what stays the same from page to page. `.claude/skills/lesson-page/SKILL.md` says how to do the work, and `tools/lesson_page.py` checks it. The reference page is `courses/engine-mechanics/pages/L01.html`.

Two kinds of rule:
- **Fixed:** protects the reader: what is true, what is safe, what is hidden, what works. The check fails the page. There are no exceptions.
- **Default:** a design decision that has worked. Follow it unless this lesson is better served another way. Then deviate, and write down why (see "Deviating"). The check lists deviations; it never fails one that has a reason.

Everything not mentioned is decided by reading the lesson.

**Fixed, all of it:** the words (below). Nothing meant for the tutor shows. Every figure and source number works. Text contrast. Usable at phone width, by keyboard, in both themes. Red and the triangle mean caution and nothing else, and a caution is never shown more quietly than its default. A look that has a meaning is never used for another one. Everything else in these files is a default.

## Deviating
Deviate when a default makes this passage harder to read, follow or find. "It looks better" is enough only if you can say what the reader gains.

Put the reason where the deviation is, on the element: `data-why="the two tables are compared row by row, so they sit side by side"`. Styles a page needs for itself go in one `<style data-why="...">` block in that page, using the tokens where a token fits.

- A deviation is judged by reading the page, with the default as the comparison: if the difference does not help, go back.
- Report each one. The coordinator keeps the list in `design/deviations.md`: lesson, what, why, kept or not.
- The second lesson that needs the same deviation is a sign that the system is missing something. Propose it as a component or a changed default, for every page.
- Many deviations in one page mean the page or the system is wrong. Say which.

## What the page is for
Someone reads one part, stops, and talks it over with a tutor. The page should read like a good textbook: calm, one thing at a time, easy to find your place in, easy to skim back through.

## Words (fixed)
- The lesson file is the source. Every sentence the learner should see is on the page, word for word, once. Order within a part may change. Moving a sentence to another part changes the lesson, because the tutor's stops follow the lesson: report it, with where it should go.
- The page adds only labels: headings, part names, button text, box names. Up to 12 words each. A longer sentence belongs in the lesson file first, where it is reviewed.
- Lessons assume basic algebra and basic geometry: reading a formula, rearranging it, squares, percentages, the area of a circle. Do not explain them. Say what each letter stands for, and explain only what goes beyond that (an integral, for example). Where a lesson explains more, that is a change to the lesson: report it.
- Plain words first, then the formula, and both are the lesson. A relation that an objective, a question or a later lesson uses is never marked optional or "you do not need this". Optional is for a derivation or a side topic that nothing else leans on.
- Text that lists parts shown in a drawing next to it is repetition. Let the drawing carry it, and keep in the text only what the drawing cannot say.
- Nothing meant for the tutor, the reviewers or the authors appears. What the site leaves out of a lesson (the objectives' codes, the "Where it connects" line, the check-for-understanding and later sections) stays out.
- How the check compares (`tools/lesson_page.py check`): both sides are cut into sentences after markup, spacing, quote style, lesson ids (L02 becomes Lesson 2) and objective codes are evened out, and a bold lead that became a heading is set aside. Then each lesson sentence must be on the page exactly once, and the page may hold nothing else outside headings, part names, `summary` and `dt` labels of up to 12 words. It does not check order, or a change of capital letters only.
- Figure text comes from `figures.json`: `look` (one or two sentences above the drawing: what to do or watch for) and `about` (below it: only what the reader would otherwise get wrong, such as a gap drawn larger than real or a part left out, and what a photo shows; it may carry source numbers `[^4]` from the lesson's notes). How the figure was made, what was computed and where a photo's name came from stay out: they go in `caption` and the claims record, which reviewers read. Many figures need no `about`. A figure without them shows its `caption` below the drawing, as the generated pages do.
- The sources at the foot of the page are the lesson's References that the course catalogue knows, shown as the catalogue entry's `link` (Markdown, public links only) or else its authors, title and year.

## Layout
All defaults.

| Default | Why |
|---|---|
| One reading column, 700px. Headings, text, lists and boxes share its left edge. Figures may run to 900px. Nothing hangs in a margin. | The eye returns to one place. Text far from its heading was the first complaint. |
| Contents list on the left, a closed box above the title on narrow screens. | Finding your place. |
| The lesson is 3 to 6 parts (more for a long one). Each part ends with one stop box. The last has a single "End of the lesson" box that covers the last part and the end-of-lesson questions. | One clear thing to do at each stop. |
| 300 to 800 words of reading between stops, following the stops the tutor uses. | About what a reader can talk over at once. The tutor's stops decide the parts, so a part outside this range is reported as a point about the lesson, not fixed on the page. |
| Part titles say what the part is about in plain words: "The words you need", not "Core definitions". | The contents list should make sense before the lesson does. |
| A heading for each idea, so a part can be skimmed from its headings. | Skimming and looking back. |
| A paragraph is at most about 90 words. Break where the thought turns. | Dense paragraphs were reread or skipped. |
| A list that belongs to a sentence sits directly under it, indented. | Otherwise it reads as a new topic. |
| A figure sits with the idea it explains, next to the text that refers to it, not collected at the end. Reread any "below" or "further down" in the text after placing it. | Looking and reading at the same time. |

## What each look means
A look has one meaning on every page. Do not borrow one for decoration.

| Look | Means |
|---|---|
| Amber rule, "Part 2", large title | a new part |
| Amber heading | a new idea within a part |
| Blue word (`<dfn>`) | a word being defined here, once per page |
| Dotted underline | a glossary word (added by the script) |
| Bold in running text | the sentence or words to remember from the passage. Comes from the lesson; do not add any |
| Amber box, split drop | a gasoline and diesel difference |
| Green box, wrench | shop advice, placed where the reader would need it |
| Red outlined box, triangle | caution: risk of injury or damage. Never for emphasis. Rare |
| Small raised number | a source. Page numbers and titles of sources are never in the running text |
| Grey smaller text | a note that can be skipped |

## Parts to build with
Write plain HTML with these. They cover most passages. Try them first, then combine them, then deviate. No scripts in a page.

```html
<p class="lead">…</p>                                        <!-- the lesson's opening paragraph, before part 1 -->
<section id="words" data-part="2" data-covers="Core definitions">  <!-- data-covers: the lesson headings this part holds, "|" between
                                                             them, without bracketed notes; the parts follow the tutor's stops in order -->
<h2>The words you need</h2>                              <!-- the build adds "Part 2" and the amber rule -->
<h3 id="half" data-toc="Camshaft at half speed">Why the camshaft turns at half speed</h3>  <!-- data-toc: a shorter label for the contents list -->

<dl class="defs"><div><dt>Stroke</dt><dd>…</dd></div></dl>   <!-- vocabulary -->
<dl class="kinds"><div><dt>Common rail</dt><dd>…</dd></div></dl>  <!-- the kinds of one thing, under the sentence that introduces them -->
<ol class="grid">…<li><h4>Intake</h4><p>…</p></li></ol>      <!-- 2 to 4 short parallel items, numbered, in two columns -->
<ol class="seq"><li>…</li></ol>                              <!-- steps or a chain of reasoning, in order -->
<ul><li>…</li></ul>
<div class="table"><table>…</table></div>
<p class="formula">V<sub>s</sub> = (π/4) · B² · S</p>         <!-- after the idea has been said in words -->
<p class="aside">…</p>                                       <!-- a note that can be skipped -->
<details class="optional"><summary>The same in symbols</summary>…</details>  <!-- only what the lesson calls optional -->

<aside class="box compare"><p>…</p></aside>                  <!-- the build adds symbol and name -->
<aside class="box shop"><p>…</p></aside>
<aside class="box caution"><p>…</p></aside>

<figure-slot id="strokes"></figure-slot>
<a class="fn" href="#note-1"></a>                            <!-- note 1 of the lesson file; empty: the build writes the number -->

<article class="ex worked">
  <h3>Which stroke is this?</h3>
  <p class="ask">the situation and the question</p>
  <details class="step"><summary>Which upstroke has both valves closed?</summary><p>…</p></details>
  <details class="keep"><summary>The idea to keep</summary><p>…</p></details>
</article>
</section>
```
The build (`tools/lesson_page.py build`) numbers the examples, adds the stop boxes, the contents list, the notes list and the sources, and removes every `data-why`; the page's own script adds "Show all steps" and the glossary words.

## Choosing
- **Vocabulary list:** only words the main text needs. A word used in one place is defined in that place.
- **A light mention early, depth later:** keep it where its context is, and point to the later lesson.
- **Two or more `kinds`, `grid` or boxes in a row** usually means the text needs rethinking, not more components. More than two boxes in a row is rarely right.
- **Numbers in a chain of working** go in `seq`, one step each, not in a paragraph.
- **An example worked in stages** has one `step` for each stage, with a `seq` inside it. A stage is called a stage: "part" means a part of the lesson.
- **Several photographs of the same things** share a `fold` text in `figures.json`. The build puts neighbours with the same text in one closed box.
- **A formula** keeps the words the lesson gives it, such as "In symbols,", on its line.
- **Questions on the page have their steps on the page.** One without (guided practice, "on your own") is for the tutor to ask: in the lesson file it goes in the section "Practice questions the tutor asks", which the page leaves out. Make it a worked example instead only if it teaches something the page does not already show, and no item in the question bank tests the same reasoning. Moving it is a change to the lesson: report it.
- **Titles of examples** come from the lesson. Where it gives none, write a short label that says what the question is about and gives nothing away.
- **No source notes in the lesson, but sources named in its text:** that is a change to the lesson. Report it.
- **A gasoline and diesel difference** gets a box when the reader could otherwise carry away the wrong fact. A passage that is about the comparison stays as text.
- **Figures** are never restyled, recoloured or redrawn to suit the page.
- **A figure with a play button** starts by itself when it comes into view and pauses when it leaves. The build leaves it still when the words beside it ask for a prediction.
- **Look for a move that proves the point.** For each main idea, ask whether the reader could watch it or do it instead of taking it on trust: lay one area on the other, count how many times one volume fits in another, shift a gear by one tooth and watch the valve. The model is "Lay one rectangle on the other" in Lesson 2. It is worth building when the movement *is* the argument, not decoration, and when it shows something the words only assert. One press plays it through; it stays long enough to compare, fades out, and the button comes back. No button to undo it. With reduced motion it shows the end state, then clears.
- Propose these when a page is laid out, with the idea each one proves. A new one is figure work: it goes to the figure stage, and its facts need claims.

## What went wrong before
Check your page against these; each was a real complaint from a reader.
- Headings in a left column, far from their text.
- A list that did not look as if it belonged to its paragraph.
- Dense paragraphs with natural breaks nobody used.
- The same kind of thing looking different because one title was longer.
- Two markers on one line; the same instruction repeated in every example.
- A safety warning at the end of a paragraph. Shop tips collected in a section of their own.
- Two "end" boxes, one after the other.
- A heading that says the same as the sentence under it, or as the figure title next to it.
- A figure titled for one detail when it shows the whole mechanism.
- A vague closing sentence. If a sentence does not say something definite, report it; do not reword it on the page.
