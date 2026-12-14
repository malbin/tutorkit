> **Historical.** This was the original bootstrap prompt. It was superseded on 2026-11-12 by the integration of the Socratic-tutor method. See README.md and METHOD.md for current behaviour.

# Prompt to give Claude Code after unzipping (optional)

You are working in a Git-backed, subject-agnostic LLM-paired learning project. Read README.md, DESIGN.md, CLAUDE.md, all tutoring skills, and the included engine-mechanics sample. Treat this repo as an MVP to *run*, not as a software project to rewrite.

Please:

1. Execute `python3 tools/study.py validate` and `python3 -m unittest discover -s tools -v`.
2. Audit L01's technical claims, prerequisites, objectives, model answers and scoring rubrics against authoritative general engine sources. Report uncertain claims and suggested corrections; do NOT pretend this sample has already been independently reviewed.
3. Check the subject-agnostic architecture for the smallest necessary improvements. Do not build a UI, API, database, automated agent swarm or flashcard application.
4. Make only essential fixes after explaining what you propose, rerun tests, and commit the accepted changes.
5. Then invite me to run `/teach engine-mechanics L01` and begin with a short diagnostic question rather than a lecture.

I am preparing to help rebuild a backhoe diesel engine with an experienced friend. I want to develop mechanical intuition, not pass a vocabulary quiz. My own notes stay my own; your responsibility is teaching, assessments, review scheduling and durable progress evidence. Any engine-specific procedures or tolerances must come from the exact engine's service documentation.
