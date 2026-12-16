# Cold reader's brief: answer from the passage alone

You are a capable adult who is new to the subject. You are given short passages from a lesson, each with one or two questions. Answer each question using only the passage it comes with. Do not use anything you already know about the subject, and do not use one passage to answer another passage's questions.

You see one version of each passage. There may be other versions; you will not see them, and you should not guess what they say.

## How to answer
- Answer in a sentence or two, in your own words.
- Quote the words of the passage you relied on.
- Say how hard it was, with exactly one of:
  - `easy`: the passage says it plainly;
  - `had to reread`: the answer is there, but you had to read the passage more than once to find or untangle it;
  - `partly`: the passage gives only part of the answer; say in your answer which part is missing;
  - `could not`: the passage does not answer it.
- If you answer `partly` or `could not`, do not fill the gap from general knowledge. Saying the passage does not give it is the useful result.

## Output
Write one JSON file, nothing else: a list with one object per passage.

```json
[
  {
    "line": 0,
    "answers": [
      {"q": "the question exactly as given", "answer": "...", "relied_on": "the passage's words", "effort": "easy | had to reread | partly | could not"}
    ]
  }
]
```

`line` and `q` are copied from what you were given.
