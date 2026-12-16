# LLM-paired learning system

A small, Git-backed, subject-agnostic system for learning with an LLM tutor. The tutor teaches, asks, assesses and keeps the evidence. The learner thinks, writes their own notes, and does the real-world work. The first course is `engine-mechanics`: how a four-stroke engine works mechanically, diesel first, for anyone who will work on one alongside an experienced mechanic or from a service manual.

Success means the learner reasons better about real systems. A bigger curriculum or a longer quiz log does not count.

**To study the course, you do not need to build anything.** Its lesson pages are published at <https://bertha.necromancr.com/engine>. There are two ways to study them:

- **Try it right away in any chat app** (ChatGPT, Claude or another). Nothing to install: at the end of each part of a lesson, press "Copy a message for your tutor", choose "ChatGPT or another chat app", and paste the message into the chat. The chat does not keep a record between conversations; at the end it gives you a short summary of your progress to paste in next time.
- **For a tutor that remembers what you have shown you know across sessions**, use Claude Code with a copy of this repository: sign up for Claude (Claude Code comes with the paid plans), install Claude Code (or the Claude desktop app and its Code tab) and Python, clone or download this repository, open the folder in Claude Code, and type `/teach engine-mechanics`. Your record stays on your own computer (see below).

The build instructions further down are for those who want their own copy of the pages.

## Layout
```
CLAUDE.md          rules for the agent (Claude Code loads this automatically)
METHOD.md          the tutoring protocol: modes, questioning, evidence, levels, review, learner commands
DESIGN.md          architecture and the reasons behind it
.claude/skills/    /teach /assess /plan /debrief /audit /validate (thin checklists that point to METHOD.md and the tools)
vendor/janestreet-socratic-tutor/   upstream skill, unmodified, MIT, with commit provenance
courses/<domain>/  curriculum.json (modules, concepts + prerequisites, lessons + objectives),
                   lessons/*.md, assessments/*.json   ← all subject-specific content lives here
                   sources/catalog.json + README.md (reference books and how to use them)
                   sources/files/   ← the PDFs themselves: local only, git-ignored
                   visuals/photos/  ← ready-made images for photo figures, only freely licensed ones, with credits
                   claims/<lesson>.json   claim-by-claim source checks
                   plans/   lesson blueprints and figure specs for the lesson builder, and the record of a lesson-building run
                   spine/   external curriculum inventory + mapping rationale (spine/U03-*.md)
                   validation/<lesson>.json   validator rounds, findings, approval (content-hashed)
                   calibration/   flawed fixtures + controls for testing the validator
depth-profiles.json  D0–D4 instructional depth definitions (requirements, not length)
state/             ← the learner's own record: local only, git-ignored, created on first use
state/learner.md   goals, preferences, approved observed misconceptions
state/attempts.jsonl  append-only, learner-confirmed attempt log (the evidence)
state/feedback.jsonl  learner-reported confusion (input to `insights`)
state/journal/     dated shop/lab debriefs
notes/             optional learner-owned notes (the agent doesn't rewrite them); local only, git-ignored
templates/         starting learner profile, shop debrief, improvement proposal, lesson-building pipeline
tools/study.py     stdlib-only CLI (see below); tools/quality.py: depth, spine, validation, calibration logic
tools/scan/       optional helpers to OCR image-only scanned PDFs (Windows built-in OCR)
```

## Use
In Claude Code, from the repo root:
- `/teach engine-mechanics L01` starts a tutoring session. It begins with a short diagnostic, one question at a time, unless the evidence already places you.
- `/assess engine-mechanics L01` runs independent checks. `/assess engine-mechanics` runs due reviews.
- `/debrief engine-mechanics` records what happened at the shop. `/debrief engine-mechanics quick <topic>` handles something you just ran into, then picks the curriculum back up.
- `/plan engine-mechanics` builds the next lesson slice from the spine. `/validate engine-mechanics L03` runs the bounded validation loop (independent validator, at most 3 rounds, recorded approval); `/audit` is the validator's checklist for one round.

At any time you can say: "teach the next lesson", "explain this directly", "go deeper", "show a diagram", "give me another example", "ask me a question", "give me a hint", "test my understanding", "review what I'm struggling with", "show progress", "record what I learned in the shop", "increase this unit from D2 to D3", or "what should I study next?" (METHOD.md §8).

Other LLMs: with file and shell access, give the model `CLAUDE.md`, `METHOD.md` and the relevant skill file as instructions. A chat app that can only read the repository on the web follows `TUTOR.md` (on each lesson page, the "Copy a message for your tutor" button with "ChatGPT or another chat app" chosen gives it a ready message). Everything is plain Markdown and JSON.

**Glossary.** `courses/<d>/glossary.json` holds the course's verified terms (plain definition, other names, wording to avoid, sources). It is reviewed once and reused; `validate` flags avoided wording and missing terms, and lesson pages show definitions on hover.

**Lesson pages.** `tools/build_site.py` turns each teachable lesson into one self-contained web page: the validated lesson text (rendered as-is, except that lesson ids are shown as lesson numbers in study order), its interactive figures (`courses/<d>/visuals/`) placed in the right sections, and a "stop and chat" box after each reading part. The page leaves out what serves only the tutor or the planner: the review-status, duration and lesson-link lines at the top, and the "Where it connects" line in the orientation; it shows no validation badges. Tutor notes, Explore questions and the sections that would give away answers are left out of the page, its source included; the "Common misconceptions" section is one of them (the tutor raises those after the learner has answered). Each box's button, "Copy a message for your tutor" (the "Tie it together" box at the end has one for the end-of-lesson session, and a section outside the reading parts other than the references has one beside its heading), opens one dialog with a choice of two messages for the same place: for "Claude Code (keeps your progress)", a one-line prompt naming the part just read and the lesson id, for a tutor that has the repository open, such as `/teach`; for "ChatGPT or another chat app", a fuller prompt that points the chat at the public repository (its URL is `REPO_URL` in `tools/build_site.py`) and at `TUTOR.md`, which tells a tutor with no file or shell access how to teach from it and to end with a progress summary instead of records, and names the same part. The dialog keeps the reader's choice for the other buttons until the page is closed or reloaded; nothing is stored. None of these prompts holds a command or any learner state, since a tutor with the repository finds the resume point and the record in the learner's local `state/`. The course index adds a getting-started guide with both ways to study, and lists every module in order, with a plain "Not written yet" entry for each planned topic (`planned_topics` in `curriculum.json`), each lesson without a page, and each module with nothing under it yet. An About page (`about.html`) says once how the lessons were made and checked, that no human expert has reviewed them, where values for a real engine come from, how to study with a tutor, and the credits and licences; the index and every page link to it. A one-lesson build (`--lesson`) writes no index or About page, so its pages link to them only if both are already in the output folder. Pages contain no learner state, so they can be served by any static web server (for example nginx). Photo figures (real photos and scanned manual drawings with our labels) use the ready-made images in `courses/<d>/visuals/photos/`, so a fresh clone builds complete pages with only Python 3. A photo figure with no image there is made from the local, git-ignored `sources/files/` (in a git worktree, pass `--sources <main checkout>/courses/<d>/sources/files`); without that file the page shows a "photo not available" placeholder. A figure can also carry a "Practice the names" exercise, which is only data in `figures.json` (METHOD.md §14); it records nothing. A lesson with such exercises also gets a practice page, `site/<d>/<lesson>-practice.html`: only its practice sets, each with its own link and ready to start, for a spare moment without the lesson text; the lesson page and the course index link to it. After adding or changing a photo figure, run `tools/export_photos.py`: it keeps only images whose license allows redistribution, and writes their credits.

**Adding a course.** Put it in `courses/<domain>/` with the layout above and plan it with `/plan`. Start from what the learner must be able to do in the real world, not from a topic list; keep the concept graph shallow until real sessions show the gaps; set the sources and evidence standards that suit the subject (`sources/catalog.json`, `sources/README.md`); and pilot one lesson, revising it for the learner's difficulties and errors rather than the author's taste.

## CLI
```bash
python3 tools/study.py validate                 # all courses + attempts log
python3 tools/study.py status                   # curriculum state + per-concept evidence and level
python3 tools/study.py next                     # what to study next (lapsed → due → current lesson)
python3 tools/study.py due                      # due concepts and questions
python3 tools/study.py record --question Q02 --mode assess --score 2 --hints 0 \
    --confidence 4 --response "..." --note "..." --confirmed
python3 tools/study.py sources --extract        # which reference files are present; build text files
python3 tools/study.py spine [--check]          # spine units, mapping, deviations; re-fetch and compare fingerprints
python3 tools/study.py crosswalk [--json]       # spine -> module -> lesson -> objective -> items -> evidence
python3 tools/study.py packet --lesson L03      # the independent validator's brief
python3 tools/study.py packet --lesson L03 --delta [REV]   # brief scoped to the changes since the approved version
python3 tools/study.py validation --lesson L03 [--add out.json | --decide [--stop --note ...]]
python3 tools/study.py calibrate [--results calibration/results/<file>.json]
python3 tools/study.py insights                 # learner-outcome patterns -> improvement proposals
python3 tools/study.py feedback --text "..." --concepts a,b   # learner-reported confusion
python3 tools/study.py position [--lesson L01 --section "Core mechanism" --next "..."]   # resume point for any tutor
python3 tools/study.py backup [--dest DIR] [--force]   # copy state/ and notes/ to your backup folder (see below)
python3 tools/build_site.py [--domain D] [--lesson L] [--out DIR] [--bare] [--sources DIR]   # lesson and practice pages -> DIR (default site/<domain>/, git-ignored)
python3 tools/export_photos.py --domain D [--sources DIR]   # refresh the tracked photo-figure images (needs sources/files)
python3 tools/run_tests.py          # every test; add "pages", or part of a test file's name, for fewer
```

**Sources:** each course lists its reference material in `courses/<domain>/sources/catalog.json`, along with instructions for how reviewers use it and which source wins when they disagree. The files themselves stay on your machine in `sources/files/` and are never committed (the only images taken from them into git are the freely licensed ones in `visuals/photos/`). After a fresh clone, put the files back in place and run `study.py sources` to check them against the recorded hashes.

`build_site.py --out DIR` puts the course's pages (index.html, L01.html, ...) directly in DIR. Only when the repository holds several courses and `--domain` is not given does one run build them all, each into `DIR/<domain>/`.

**Your learning record stays on your machine.** `state/` and `notes/` are not tracked in git, so a clone or a fork never carries anyone's answers, profile or journal. On a fresh clone, the first `study.py status`, `next`, `position` or `record` creates them, with an empty attempts log, no saved position, and a blank profile copied from `templates/learner.md` for you and the tutor to fill in. Because git no longer keeps them, back them up: run `python3 tools/study.py backup --dest <folder>` once (for example a synced folder such as Dropbox); the folder is saved in `state/backup.json`, and the tutor runs `study.py backup` after each session. It copies `state/` and `notes/` to `<folder>/state` and `<folder>/notes` and prints what it copied. It never deletes anything in the backup folder, and it refuses, unless you add `--force`, when your local attempts log is empty or shorter than the backup's, so a wiped folder cannot overwrite a good backup. To restore, copy the two folders back.

`--domain` can be omitted when only one course exists. `record` refuses to run without `--confirmed`, which means the learner actually gave that answer in the session; the tutor records it without asking the learner to agree to a score (METHOD.md §5). For an ad-hoc (diagnostic or Socratic) item, pass `--type`, `--concepts` and `--asked` (plus `--criteria`) instead of `--question`.

## Responsibilities
- **Learner:** keeps their own notes; draws and explains; attempts problems independently; reports uncertainty; records real-world observations.
- **Agent:** maintains the curriculum and prerequisite map; chooses the instruction; builds and gives assessments; tracks misconceptions; schedules reviews; keeps the evidence; recommends what to study next.
- **Service manual / supervising mechanic:** the only source for engine-specific specs and procedures.

## Licence and credits
- The code (`tools/`, `.claude/skills/`, `templates/`) is under the MIT licence: see [LICENSE](LICENSE).
- The course content and the documentation (`courses/`, `METHOD.md`, this README, `DESIGN.md` and the other documents) are under CC BY-SA 4.0, with exceptions for the photo-figure images and the vendored upstream skill: see [LICENSE-CONTENT.md](LICENSE-CONTENT.md).
- `METHOD.md` is adapted from Jane Street's socratic-tutor skill (MIT), kept unmodified in `vendor/janestreet-socratic-tutor/`.
- The lesson pages load, at view time, the fonts Barlow Condensed, IBM Plex Sans and IBM Plex Mono from Google Fonts (SIL Open Font License) and the Markdown library marked (MIT) from cdnjs; none of them is included in this repository.
