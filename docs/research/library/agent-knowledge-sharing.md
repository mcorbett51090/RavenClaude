---
title: Sharing research and institutional knowledge with coding agents
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [research-library, agent-knowledge, AGENTS.md, agent-skills, plugins, MCP, llms.txt, frontmatter, freshness, file-budget]
applies_to: [ravenclaude, grok-bots, claude-code, claude-ai, rivet-chatgpt, codex, grok-build]
sources:
  - https://agents.md/
  - https://agentskills.io/specification
  - https://code.claude.com/docs/en/plugins
  - https://code.claude.com/docs/en/skills
  - https://code.claude.com/docs/en/memory
  - https://developers.openai.com/codex/guides/agents-md
  - https://developers.openai.com/codex/skills
  - https://cursor.com/docs/rules
  - https://llmstxt.org/
  - https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
  - https://diataxis.fr/
  - https://adr.github.io/
superseded_by: null
---

# Sharing research and institutional knowledge with coding agents

- **Topic:** How to make one shared research library easy for every coding agent to find, read and add to, and whether it should be packaged as a plugin.
- **Last updated:** 2027-01-01 (last verified 2027-01-01)
- **Source:** Research for the RavenClaude shared research library (draft PR mcorbett51090/RavenClaude#1472), Jan 1, 2027, written after Matthew asked whether the library should go in a plugin and how to make sure future agents can easily use it.

## Summary

Keep the library as plain Markdown in the repository, with an index, and make it discoverable through the instruction files each agent already loads (`AGENTS.md`, `CLAUDE.md`, Grok Build/Cursor rules) plus the Grok Bot shared skill. A plugin is not the right primary home: a Claude Code plugin only loads where it is installed, it does not reach browser agents or agents working in other repositories by itself, and it costs several files in a repository that is at its tracked-file cap. An MCP server adds hosting and per-agent configuration without adding reach, because every agent here can already read a public GitHub file. `llms.txt` is a website convention and only helps agents that browse a published site.

## Key findings

### What each agent actually loads

1. **`AGENTS.md` is the widest common instruction file.** It is an open format described as "a README for agents", and its site lists Codex, Cursor, Jules, Factory, Aider, goose, opencode, Zed, Warp, VS Code, Devin, Amp, RooCode and others as compatible ([agents.md](https://agents.md/)).
2. **Codex reads `AGENTS.md` from the project root down to the working directory and caps the combined size at 32 KiB by default** (`project_doc_max_bytes`). Codex "stops adding files once the combined size reaches the limit" ([Codex AGENTS.md guide](https://developers.openai.com/codex/guides/agents-md)). A pointer placed late in a very large `AGENTS.md` may never be loaded, so library pointers belong near the top.
3. **Codex loads skills from `.agents/skills`** in the working directory, parent directories and the repository root, and uses progressive disclosure: it starts from the list of skills and reads the full `SKILL.md` only when it picks one ([Codex skills](https://developers.openai.com/codex/skills)).
4. **Claude Code can read `AGENTS.md`, but by default only when no `CLAUDE.md` exists** in the working directory or above it ([Claude Code memory docs](https://code.claude.com/docs/en/memory)). Repositories that keep a `CLAUDE.md` must point to the library from `CLAUDE.md` (directly or through an `@AGENTS.md` import). The same page recommends keeping a `CLAUDE.md` under about 200 lines, and notes that imported files load together with the file that imports them.
5. **Grok Build (formerly Cursor) supports project rules in `.cursor/rules/*.mdc` and `AGENTS.md` as "a simple alternative"** to those rules ([Cursor/Grok Build rules docs](https://cursor.com/docs/rules)). An `alwaysApply: true` rule is included in every session.
6. **Agent Skills are an open, cross-tool format**: a folder with a `SKILL.md` holding YAML frontmatter (`name`, `description`, optional `license`, `compatibility`, `metadata`, `allowed-tools`) and Markdown instructions, loaded by progressive disclosure ([Agent Skills specification](https://agentskills.io/specification)). Claude Code skills follow this standard ([Claude Code skills](https://code.claude.com/docs/en/skills)).
7. **A Claude Code plugin packages skills, agents, hooks and MCP servers so they install as one unit** from a marketplace. The docs say skills and MCP servers also work standalone, and a plugin is for sharing a setup across projects or publishing versioned releases ([Claude Code plugins](https://code.claude.com/docs/en/plugins)). A plugin therefore helps Claude Code sessions that have it installed; it does nothing for an agent that never installs it.
8. **`llms.txt` is a proposal for websites**: a Markdown file at a site path that lists LLM-friendly pages, which agents are expected to view or search before following links ([llms.txt v2.1](https://llmstxt.org/)). Coding agents working inside a git checkout do not look for it.
9. **Browser agents (for example a ChatGPT agent that opens pull requests) follow their brief and whatever repository files they open.** They do not auto-load repository instruction files or installed plugins, so they need the library link in the brief or a habit of opening the index. Whether a given browser agent reads `AGENTS.md` on its own is unverified.

### How to organise knowledge agents will reuse

10. **Index first, load on demand.** Anthropic's context-engineering guidance recommends "just in time" retrieval: keep lightweight identifiers (file paths, links) and load content only when needed, which enables progressive disclosure ([Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). For a library this means a short index with one-line takeaways, then one topic file per question.
11. **One topic per file, with a fixed shape.** Diátaxis separates documentation by user need (tutorial, how-to, reference, explanation) ([Diátaxis](https://diataxis.fr/)). A research library is mostly reference plus explanation, so a fixed section order (Summary, Key findings, Recommendations, Applied-where, Sources, Open questions) lets an agent jump straight to the part it needs.
12. **Record status and supersession.** Architecture decision records keep a decision log where each record has a status and superseded records point to their replacement ([ADR](https://adr.github.io/)). The same idea keeps a library from serving outdated findings as current.
13. **Date what was verified, and say what triggers a re-check.** RavenClaude's own knowledge files already carry a "Last verified" date and a "Refresh trigger" line, and the repository runs staleness sweeps on a schedule rather than as a pull-request gate (scheduled freshness workflows are deliberately not required checks).
14. **Keep the canonical copy in one place.** Copies in plugins, skills or project files drift. Pointers should link to the canonical path, and any generated index should be rebuilt from the topic files and checked in CI.

### Constraints specific to RavenClaude (checked 2027-01-01)

15. The library lives at `docs/research/library/` because `.repo-layout.json` allows `docs/**` but no new top-level directory.
16. The tracked-file budget gate (`scripts/check-repo-file-budget.py`) fails at 9,990 tracked files; `main` held 9,989 when checked; the archived plans were then packed (draft PR #1473) to make room. Every new file needs an existing file packed or removed first, using the repository's own packing method. Plain Markdown topic files should stay unpacked so agents and the GitHub web view can read them directly.
17. A new plugin needs at least `.claude-plugin/plugin.json`, `README.md`, `CLAUDE.md` and one `skills/<name>/SKILL.md`, plus a `marketplace.json` entry: four or more files. A skill added to the existing `ravenclaude-core` plugin needs one file.
18. RavenClaude already ships cross-host projections (Codex install wires skills into `.agents/skills`; Copilot and Gemini lanes exist) and knowledge-freshness skills (`knowledge-health`, `knowledge-file-staleness-sweep`, `contribute-finding`). A library should reuse these conventions rather than add a parallel system.
19. The root `AGENTS.md` is about 52 KB, above Codex's 32 KiB default, so a pointer added at the end would be unreliable for Codex. Put it in the first few KB.
20. Required checks on `main` include layout validation, Conventional-Commits PR titles and a TruffleHog secret scan. A library check should join an existing required workflow (for example `validate-marketplace`, which runs `scripts/audit-gates.sh`) rather than become a new required workflow.

## Recommendations

1. **Do not make a plugin the home of the library.** Keep the content as Markdown in `docs/research/library/`.
2. **Use pointers in auto-loaded instruction files** as the discovery layer:
   - RavenClaude root `AGENTS.md`, near the top (within the first 32 KiB), with `CLAUDE.md` importing it.
   - Each working repository's `AGENTS.md` (and `CLAUDE.md` where Claude Code would otherwise skip `AGENTS.md`), with a link to the public index.
   - A short `alwaysApply: true` rule under `.cursor/rules/` in repositories where Grok Build agents work, if `AGENTS.md` is not reliably loaded there.
   - The Grok Bot shared skill library, which already has a "Shared research library" skill.
   - Coding-agent briefs for browser agents: one line telling the agent to read the index before researching and to propose additions afterwards.
3. **Add frontmatter to every topic file** so the index can be generated and checked: `title`, `date`, `last_verified`, `status` (`current`, `stale`, `superseded`), `tags`, `applies_to`, `sources`, and `superseded_by` when superseded.
4. **Generate `INDEX.md` from frontmatter** with a small script, and fail CI when the committed index differs, when frontmatter is invalid, when required sections are missing or out of order, or when secret-like or personal-data patterns appear.
5. **Optionally, later, add one `research-library` skill to `ravenclaude-core`** (lookup and contribute) so Claude Code and Codex sessions that install RavenClaude get the procedure automatically. Do this only after the pointers work and the file budget allows it. It is an enhancement, not the discovery layer.
6. **Revisit an MCP server only if** the library grows large enough that index-plus-file reads are slow, or agents without GitHub access need it. A read-only GitHub fetch is enough today.
7. **Batch contributions** into few pull requests, update an existing topic file instead of adding a near-duplicate, and mark replaced findings `superseded` instead of deleting the history.

## Applied-where

- Applied in mcorbett51090/RavenClaude draft PR #1472: frontmatter on every topic doc, `scripts/research-library.py` generating and checking `INDEX.md` (wired into `scripts/audit-gates.sh`), and a pointer near the top of the root `AGENTS.md`. No plugin was added.
- The Grok Bot shared skill "Shared research library" already tells Grok Bots to check the index before research and add findings afterwards.

## Sources

- AGENTS.md open format: https://agents.md/
- Agent Skills specification (frontmatter, progressive disclosure): https://agentskills.io/specification
- Claude Code plugins overview: https://code.claude.com/docs/en/plugins
- Claude Code skills: https://code.claude.com/docs/en/skills
- Claude Code memory, including when Claude Code reads AGENTS.md: https://code.claude.com/docs/en/memory
- Claude Code plugin marketplaces: https://code.claude.com/docs/en/plugin-marketplaces
- OpenAI Codex AGENTS.md guide (discovery order, 32 KiB default cap): https://developers.openai.com/codex/guides/agents-md
- OpenAI Codex skills (locations, progressive disclosure): https://developers.openai.com/codex/skills
- Cursor / Grok Build rules (project rules, AGENTS.md alternative): https://cursor.com/docs/rules
- llms.txt proposal v2.1: https://llmstxt.org/
- Anthropic, Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Diátaxis documentation framework: https://diataxis.fr/
- Architectural Decision Records: https://adr.github.io/
- GitHub Copilot repository custom instructions: https://docs.github.com/en/copilot/customizing-copilot/adding-repository-custom-instructions-for-github-copilot
- RavenClaude repository files inspected on 2027-01-01: `.repo-layout.json`, `AGENTS.md`, `CLAUDE.md`, `scripts/check-repo-file-budget.py`, `.claude-plugin/marketplace.json`, `plugins/ravenclaude-core/knowledge/`.

## Open questions

- Does Codex truncate a single `AGENTS.md` larger than 32 KiB, or only stop adding further files? Unverified; placing the pointer near the top avoids the question.
- Do Grok Build cloud agents load a repository's `AGENTS.md` in every mode? The rules docs call `AGENTS.md` a supported alternative, but mode-by-mode behaviour was not tested.
- Does the ChatGPT browser agent read a repository's `AGENTS.md` without being told? Unverified; briefs should carry the link regardless.
- Whether the Claude Directory counts folders toward its 10,000 "files and folders" limit is unverified in the repository's own budget script; only tracked files are gated.
