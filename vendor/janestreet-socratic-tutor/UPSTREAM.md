# Upstream: Jane Street `socratic-tutor` skill

`SKILL.md` and `LICENSE.md` in this folder are **unmodified copies** of the upstream files.
Do not edit them; all adaptations live in [`METHOD.md`](../../METHOD.md) and the skills under
`.claude/skills/`. This folder is deliberately *not* under `.claude/skills/` so the agent does
not load the upstream skill as a competing, standalone behaviour.

- Repository: https://github.com/janestreet/agent_skills
- File: `socratic-tutor/SKILL.md`
- Commit: `7c6715c29548a3b39d4a9545c698ee4fd17a7213` (committed 2026-11-03)
- Retrieved: 2026-11-12
- License: MIT, Copyright (c) 2026 Jane Street Group, LLC (see `LICENSE.md`)
- Checked 2026-12-14: upstream master's `socratic-tutor/SKILL.md` is unchanged since the commit above; only repository admin text changed upstream.

## Updating
```bash
git clone --depth 1 https://github.com/janestreet/agent_skills.git /tmp/js
diff /tmp/js/socratic-tutor/SKILL.md vendor/janestreet-socratic-tutor/SKILL.md
```
If upstream changed, copy the new files in, update the commit hash above, and review whether
`METHOD.md` (section "Mapping to the upstream skill") still describes the differences correctly.
