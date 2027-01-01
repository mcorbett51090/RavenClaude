# Shared research library

This folder is the shared library of research findings for every Raven Power agent: Grok Bots, Claude, Rivet (ChatGPT), Codex and Grok Build. The repository owner asked on Jan 1, 2027 that research and new insights be saved here so any agent can reuse them later, and that agents check this library before doing new research.

The repo already keeps dated, one-off research under [`docs/research/`](../). This library sits beside it and holds **curated, durable findings by topic**, one file per topic, kept current as new insights arrive. Dated raw research can stay where it is; what is worth reusing gets distilled into a topic file here.

Start at [`INDEX.md`](./INDEX.md).

## Who uses it

- Any agent about to research a topic: read `INDEX.md` first, open the matching topic file, and build on it instead of starting over.
- Any agent that learns something durable: add it to the matching topic file, or start a new one.
- Reviewers: check that a change which relies on research cites the library entry it used.

## Frontmatter

Every topic doc starts with YAML frontmatter:

```yaml
---
title: Short topic title
date: 2027-01-01          # when the doc was first written (YYYY-MM-DD)
last_verified: 2027-01-01 # when its facts were last checked (YYYY-MM-DD)
status: current           # current | stale | superseded
tags: [tag-one, tag-two]
applies_to: [all-agents]  # repos, products or agent kinds this applies to
sources:
  - https://example.com/source
superseded_by: null       # file name of the replacement when status is superseded
---
```

`INDEX.md` is generated from this frontmatter. Do not edit it by hand.

## Contribution rules

1. **One file per topic.** Name it with a short kebab-case topic, for example `factory-watchdog-design.md`. Update the existing file when the topic already exists; do not add a second file for the same topic.
2. **Date and source every entry.** Fill in the frontmatter (`date`, `last_verified`, `sources`) and keep the short header lines under the title.
3. **Use these sections, in this order:**
   - `## Summary` (its first sentence becomes the index takeaway)
   - `## Key findings`
   - `## Recommendations`
   - `## Applied-where` (where the finding applies, written as a generic pattern)
   - `## Sources`
   - `## Open questions`
4. **Facts only, with sources cited.** Mark anything unverified as unverified. Do not pad with speculation.
5. **Distill, don't dump.** Record durable findings, not raw logs, run transcripts or one-off status.
6. **No secrets, tokens, credentials or personal data.** Secret *names* are fine; secret values never are. This repository is public, so leave out email addresses, account identifiers and anything about personal accounts. Also leave out internal hostnames (including hosted worker domains and account subdomains), chat or message ids, private decisions, unfixed weaknesses in private systems, private repository pull-request or commit references, private repository URLs, and local filesystem paths from an agent machine. The check enforces the machine-detectable parts of this rule, including normalized Unicode, percent-encoded text, and common invisible formatting characters. Automated checks do not replace a public-scope content review.
7. **Check `INDEX.md` before starting new research.** If a topic file already answers the question, use it and re-verify only what may have changed. Treat a doc whose status is `stale` or `superseded` with care, and follow `superseded_by`.
8. **Regenerate the index after research.** Run `python3 scripts/research-library.py --write`, then `python3 scripts/research-library.py --check`. The check fails when the index is out of sync, frontmatter is invalid, dates are not ISO, the status is unknown, required sections are missing or out of order, a relative link does not resolve, a secret-like string or email address appears, a date is in the future, or a private detail listed in rule 6 appears. A `last_verified` date older than 180 days is a warning to re-verify, not a failure.
9. **Mark replaced findings, don't delete them.** Set `status: superseded` and `superseded_by` to the replacement file.
10. **Keep the repo's conventions.** Files here live under `docs/`, which the layout allow-list (`.repo-layout.json`) permits. PR titles must be Conventional-Commits shaped (for example `docs(research): ...`). The repo is close to its tracked-file limit, so batch additions and check `python3 scripts/check-repo-file-budget.py` before adding files.

## Layout note

The task that created this library named the folder `research/`. It lives at `docs/research/library/` instead, because `docs/research/` is the repo's existing research area and a new top-level `research/` directory would fail the `validate-layout` check.
