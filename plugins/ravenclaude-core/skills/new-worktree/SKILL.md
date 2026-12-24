---
name: new-worktree
description: Create an isolated git worktree under .claude/worktrees/ for a sub-agent to work in. Use this before dispatching any coder agent so that parallel work cannot collide.
---

# Skill: new-worktree

> **Labeling (Sleipnir):** in user-facing prose, call this "sending **Sleipnir** to that branch" — the worktree-traversal labeling convention (see `ravenclaude-core/CLAUDE.md` → "Sleipnir"). Labeling only; the mechanics below (`git worktree`) are unchanged.

## Inputs
- `role` — one of: `architect`, `backend-coder`, `frontend-coder`, `fullstack-coder`, `tester`.
- `slug` — plain-language task outcome, using short lowercase hyphenated words (e.g. `issue-123-fix-auth-refresh`). Use the real issue number if one exists; no date-only names, random suffixes or private details.
- `base` — branch to fork from. Default: `main`.

## Procedure
1. **Validate inputs.** Slug must be 2–41 characters and match `^[a-z0-9]+(-[a-z0-9]+)*$`. Reject otherwise.
2. **Resolve paths.**
   - Path: `.claude/worktrees/<role>-<slug>/`
   - Branch: `agent/<role>/<slug>`
3. **Refuse if either exists.** If the path or branch already exists, surface it — do not silently reuse. The Team Lead must decide whether to clean up the old one or pick a new slug.
4. **Sync base.** `git fetch origin <base>` so the worktree starts from current upstream.
5. **Create the worktree.**
   ```bash
   git worktree add -b agent/<role>/<slug> .claude/worktrees/<role>-<slug> origin/<base>
   ```
6. **Install dependencies if needed.** If the project requires a per-tree install (e.g. `pnpm install`), run it once in the new worktree before handing off.
7. **Report the exact path, branch, base, and task summary back to the Team Lead.** The Team Lead then briefs the agent and points it at this directory.

## Peer-process / IDE

For interactive or Copilot work, prefer `rcwt new issue-123-fix-auth-refresh main`: branch `forge/issue-123-fix-auth-refresh`, directory `issue-123-fix-auth-refresh` under the selected worktree root. Never silently adopt an existing branch or directory.

After create, write the lane stamp (`plugins/ravenclaude-core/scripts/write-lane-stamp.sh <dest> <task> <branch> <created_by>`) and open a **dedicated** VS Code window (`rcwt new` / `code -n <path>`). Never add the new worktree as a second folder in an existing window — multi-root pools Chat context. Do not restyle the sub-agent procedure above.

## Cleanup
Worktrees are NOT auto-removed. Use [`cleanup-worktrees`](../cleanup-worktrees/SKILL.md) when the task is integrated.


## Codex managed worktrees (DOC adapt 2026-09-20 — UNVERIFIED)
This skill creates RavenClaude / Sleipnir agent worktrees under `.claude/worktrees/`. Codex 0.155 **managed** worktrees are owned by the Codex agents overview / app-server daemon lane — different product, different delete path. Do not treat overview-managed trees as Sleipnir stables; prefer overview confirmed-delete for Codex-managed trees (see `knowledge/codex-cli-customization.md`).

## Why this exists
Two parallel coder agents on the same working tree will silently corrupt each other's diffs. Worktrees are cheap; recovery from a stomped diff is not.

## Why a skill, when the Agent tool has built-in `isolation: "worktree"`?
The Agent tool's native worktree isolation is a one-off, ephemeral worktree that gets cleaned up automatically when the sub-agent makes no changes. This skill is for the Team Lead's *managed* worktrees that persist across sub-agent runs: predictable paths under `.claude/worktrees/<role>-<slug>/`, predictable branch names `agent/<role>/<slug>`, and tracked by [`cleanup-worktrees`](../cleanup-worktrees/SKILL.md) so they don't accumulate silently. Use the native isolation for fire-and-forget exploration; use this skill when the worktree is part of a multi-step Team Lead workflow that needs to be visible to subsequent agents.
