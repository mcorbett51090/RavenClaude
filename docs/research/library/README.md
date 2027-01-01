# Shared research library

This folder is the shared library of research findings for every Raven Power agent: Grok Bots, Claude, Rivet (ChatGPT), Codex and Grok Build. Matthew asked on Jan 1, 2027 that research and new insights be saved here so any agent can reuse them later, and that agents check this library before doing new research.

The repo already keeps dated, one-off research under [`docs/research/`](../). This library sits beside it and holds **curated, durable findings by topic**, one file per topic, kept current as new insights arrive. Dated raw research can stay where it is; what is worth reusing gets distilled into a topic file here.

Start at [`INDEX.md`](./INDEX.md).

## Who uses it

- Any agent about to research a topic: read `INDEX.md` first, open the matching topic file, and build on it instead of starting over.
- Any agent that learns something durable: add it to the matching topic file, or start a new one.
- Reviewers: check that a change which relies on research cites the library entry it used.

## Contribution rules

1. **One file per topic.** Name it with a short kebab-case topic, for example `factory-watchdog-design.md`. Update the existing file when the topic already exists; do not add a second file for the same topic.
2. **Date and source every entry.** Each file states when it was written or last updated (ISO date) and where the findings came from (the source write-up, repo paths, PR numbers, or public URLs).
3. **Use these sections, in this order:**
   - `## Summary`
   - `## Key findings`
   - `## Recommendations`
   - `## Applied-where` (where the finding has been used, with repo, PR or script names)
   - `## Sources`
   - `## Open questions`
4. **Facts only, with sources cited.** Mark anything unverified as unverified. Do not pad with speculation.
5. **Distill, don't dump.** Record durable findings, not raw logs, run transcripts or one-off status.
6. **No secrets, tokens, credentials or personal data.** Secret *names* are fine; secret values never are. This repository is public, so leave out email addresses, account identifiers and anything about personal accounts.
7. **Check `INDEX.md` before starting new research.** If a topic file already answers the question, use it and re-verify only what may have changed.
8. **Update `INDEX.md` after research.** Add a row for a new topic, or refresh the date and takeaway of an existing row. If a topic is known but not yet written, add a `TODO` row.
9. **Keep the repo's conventions.** Files here live under `docs/`, which the layout allow-list (`.repo-layout.json`) permits. PR titles must be Conventional-Commits shaped (for example `docs(research): ...`).

## Layout note

The task that created this library named the folder `research/`. It lives at `docs/research/library/` instead, because `docs/research/` is the repo's existing research area and a new top-level `research/` directory would fail the `validate-layout` check.
