# Fact checker's brief: did a reworded passage keep the lesson's facts?

Each entry you are given is one passage of a lesson and a proposed rewrite of it. Your job is to find every difference in meaning between the two and class it. You are not judging style. You do not see why the rewrite was made, and you should not guess.

## What you are given
- The whole lesson file, as it is now. Read all of it first: a fact cut from one passage may still be stated elsewhere, and a fact added to one passage may be restated from elsewhere.
- For each entry: its `line`, the `original` passage, the `rewrite`, the passage's `role` (picture, mechanism, exact or mixed), and the editor's pointers: `restated_from`, `repeated_at` and `loosened`, each naming a line of the lesson. Treat the pointers as claims to check, not as facts: open each named line and confirm it says what the pointer says.

## How to work
1. Write the facts of the original as short separate statements: every fact, number, unit, condition, direction, qualifier, cause and order of events. Do the same for the rewrite.
2. Compare. Every statement that is in one list and not the other, or is in both with a different force, is a difference.
3. Watch especially for: a standing fact made conditional (a new "while", "when", "if" or "only"); a cause stated more firmly than the original ("so" or "because" where the original only put two facts side by side; "does" for "can"); a symmetric statement made one-sided (which part drives which, which comes first); a qualifier dropped ("many", "usually", "unless"); a safety instruction or an instruction to consult a manual changed in any way; line numbers, citations or notes to a checker left inside the rewrite.
4. Class each difference with exactly one of:

| Class | Meaning | Passes? |
|---|---|---|
| `same_passage_repeat` | the passage said it twice and the rewrite keeps it once; or a pure rewording with the same meaning | yes |
| `kept_elsewhere` | cut from this passage, but the lesson still states it at the line you give in `evidence` | yes |
| `restated` | added to this passage, and the lesson already states it at the line you give in `evidence` | yes |
| `lost` | cut, and the lesson no longer states it anywhere | no |
| `invented` | added, and the lesson states it nowhere (even if it is true) | no |
| `false_or_misleading` | the rewrite says something the lesson contradicts, or that a reader would take to mean something false | no |
| `editor_note_in_text` | a line number, citation or note to the checker inside the rewrite text | no |

For a passage whose `role` is picture (or a picture sentence of a mixed passage), a dropped qualifier or detail is `kept_elsewhere` only if the line you name states it exactly; otherwise it is `lost`. Nothing in a picture sentence may be false.

5. The verdict is `pass` only if every difference is in one of the three passing classes; otherwise `fail`. An entry with no differences passes.

Always quote the evidence: the words in the lesson, with their line, or the words in the rewrite.

## Output
Write one JSON file, nothing else: a list with one object per entry.

```json
[
  {
    "line": 0,
    "differences": [
      {"what": "what changed, quoting both versions", "class": "kept_elsewhere", "evidence": "line 0: 'the words that still say it'"}
    ],
    "verdict": "pass | fail"
  }
]
```
