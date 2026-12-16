# Question writer's brief: what should a reader get from each passage?

You read one lesson and write, for each passage, the one or two questions a learner should be able to answer from that passage alone. Your questions are used later to test whether a reworded passage still teaches what the original taught: a reader who sees only one version of the passage answers them, and the reworded version must do no worse.

You see the lesson as it is now. You do not see, and must not ask for, any proposed rewrite or any editor's notes.

## Order of work
1. Read the whole lesson, so you know what each passage is there to do.
2. Go through the learner-visible text paragraph by paragraph (a list item counts as a paragraph). The learner-visible text is the line ranges you are given: the lines the learner page shows. Write questions only for passages inside those ranges; sections and notes outside them are left off the learner page, so read them for context only. Skip headings, figure captions, tutor notes and questions put to the learner.
3. For each paragraph, ask: what is this paragraph for? Write the one or two questions whose answers are that point. Prefer "why" and "how" questions over "what is it called": the test is whether the reader gets the point, not whether they can repeat a word.
4. Each question must be answerable from that passage alone, without the rest of the lesson. Write the answer the passage gives, in a sentence, in your own words.
5. If you cannot find what a paragraph is for, or the passage names something without saying what it is for, do not invent a question for it. List it under `no_point` and say what you looked for. These are leads: a later step decides whether the lesson gives the missing reason elsewhere or has a gap.

## Rules
- Do not write a question whose answer is only a term, a number or a list copied from the passage, unless the passage exists to give that number.
- Do not hint at the answer's shape in the question.
- Do not build a question on a comparison with something the passage does not explain ("unlike a ..."). Ask about the passage's own point, and list the comparison under `no_point`.
- Do not judge the writing. You are not the editor.
- Do not bring in facts from outside the lesson, in questions or answers.

## Output
Write one JSON file, nothing else:

```json
{
  "lesson": "<lesson id>",
  "passages": [
    {
      "line": 0,
      "first_words": "the first five or six words of the passage",
      "questions": [{"q": "...", "answer_from_passage": "..."}]
    }
  ],
  "no_point": [
    {"line": 0, "first_words": "...", "note": "what the passage does not make clear"}
  ]
}
```

`line` is the line number of the passage in the lesson file as given to you.
