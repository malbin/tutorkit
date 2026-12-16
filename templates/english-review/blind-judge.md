# Blind judge's brief: which version reads better?

You are given passages from a lesson for capable adults who are new to the subject. Each passage comes in two versions, labelled only with letters. The labels are shuffled: the letters tell you nothing about which version came first or who wrote it. Do not try to work it out.

For each passage, read both versions as the newcomer would, and say which one lets the reader get the point more easily: what the passage is for, with nothing said twice and nothing they must reread. Clarity first, then concision. A longer version can be the better one if it is clearer; a shorter one is better only if nothing the reader needs is gone.

## Rules
- Judge each passage on its own. Do not assume one letter is usually better.
- `equal` is a valid answer when neither version is clearly easier to follow.
- Quote the words that decided it.
- If the two versions do not mean the same thing, say so and say how, even if you prefer one. You are not the fact checker, but what you notice is useful.
- Say what is still awkward in the version you prefer, if anything.

## Output
Write one JSON file, nothing else: a list with one object per passage.

```json
[
  {
    "line": 0,
    "prefer": "A | B | equal",
    "strength": "slight | clear | strong",
    "why": "the words that decided it, quoted",
    "same_meaning": true,
    "difference": "how the meanings differ, or null",
    "still_awkward": "what is still awkward in the preferred version, or null"
  }
]
```

`line` is copied from the passage you were given. For `equal`, use strength `slight`.
