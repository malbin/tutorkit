---
name: lesson-page
description: Lay out one lesson's web page by hand in the shared design language, check its words against the reviewed lesson, and read it in a browser as a learner would. A stage of the lesson pipeline; also used when a lesson's text or figures change.
---

## Usage
`/lesson-page <domain> <lesson-id>`. Stage 3a of `templates/lesson-pipeline.md`: after the figures exist, before the pre-review pass.

Read first: `design/lesson-pages.md` (all of it), the lesson file, its entries in `visuals/figures.json`, and the reference page `courses/engine-mechanics/pages/L01.html` with its built result.

You may edit only `courses/<d>/pages/<id>.html`. You do not change the lesson's words, the figures or the shared styles. Report what needs changing there.

## Work
1. **Read the lesson as a learner.** Write down, in a line each: what each part is for, which idea each figure explains, what is hard, where a reader would stop.
2. **Start the page:** `python3 tools/lesson_page.py new <id>`. It writes every learner sentence as plain HTML in lesson order, so nothing is retyped. Then compose: parts, headings, breaks, where figures go, which passages are lists, steps or boxes.
3. **Check:** `python3 tools/lesson_page.py check <id>`. Fix every failure in the page. If only a change to the lesson would fix one, stop and report it. Deviations are listed, not failed: read the list and ask of each whether the reader gains.
4. **Build and read it:** `python3 tools/lesson_page.py build <id> --out <scratch folder>`. Open it in a browser and read from top to bottom, every word, at 1440px and 390px wide, in light and dark. Use each figure control, open every step, hover a part, a glossary word and a source number. If no browser tools are available, take screenshots with a headless browser instead, and report that hovering and clicking were not checked.
5. **Write down what bothers you**, as a reader: where you lost your place, reread something, or could not tell what belonged to what. Fix it. Once more through steps 3 and 4, then stop: two rounds, not more.

Passing the checks is not the goal. They catch lost words and broken structure; they cannot tell whether the page reads well.

## Report
- The main choices you made, one line each.
- Each deviation: what, why, and what the default looked like there. If you made none, say which passage came closest to needing one.
- What bothered you and what you did about it. What still does.
- Problems for others, each with the exact change you propose: sentences that are vague or wrong, sentences that belong in another part, references to section names the reader never sees, sources in running text, figures without `look` and `about`, a figure title or label that misleads, a component the language lacks.
- The check's output, and screenshots at both widths.

## Later changes
A changed sentence in the lesson makes the check fail and names the sentence: put the new words in the page and read that part again. A page changes no reviewed words, so a change to layout alone needs no technical or teaching review, only steps 3 to 5.

**Size:** Opus, medium. One agent for each lesson. This is a choice, not a measurement.
