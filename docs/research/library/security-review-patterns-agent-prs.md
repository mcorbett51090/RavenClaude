---
title: Security review patterns for agent-authored pull requests
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [AppSec, security review, merge resolution, exact head, ship gate, review checklist]
applies_to: [review-automation, security-review, all-agents]
sources:
  - Internal security review records from an automated pull-request pipeline (Dec 2026 - Jan 2027), distilled here.
superseded_by: null
---
# Security review patterns for agent-authored pull requests

- **Topic:** Reusable patterns for independent security review of agent-authored pull requests, including stacked changes and hand-resolved merge conflicts.
- **Last updated:** 2027-01-01
- **Source:** Distilled from internal security review records. The raw verdicts are private.

## Summary

A security review of an agent-authored pull request should be bound to the exact head commit, review the right delta, and check the properties that gates rely on: exact commit matching, trusted authorship of verdicts, separation between pull requests, and safe behavior when a step fails. Hand-resolved merge conflicts need their own resolution review, because the merge commit can contain choices that neither parent had.

## Key findings

1. **Bind every verdict to the exact head.** Record the live head at the start and check it again before writing the verdict. A verdict on an earlier head does not cover a new one.
2. **Review the right delta for stacked changes.** When a pull request is stacked on another open pull request, review the delta over its parent as well as the full change against the base, and read the touched functions and their callers in full.
3. **Check guarded paths explicitly.** Determine which changed files are guarded with the same rule the pipeline uses, and require the full security check when guarded files change.
4. **Reviewing a hand-resolved merge:**
   - Compare the automatic merge result with the committed head to find which files were resolved by hand.
   - Use the merge's remerge diff to see exactly what the resolution kept or dropped.
   - Rebuild each conflicted file from one side and compare it byte for byte with the head, to show whether the resolution simply kept one side.
   - Check that the net diff from the new base equals the previously reviewed delta, so nothing extra slipped in.
   - If the base has moved again, a further merge creates a new head that needs its own check.
5. **Check that priority hints only reorder work.** A hint that deprioritizes an item must never skip it, remove it from evaluation, or feed a gate decision. Check what invalidates the hint, and whether status-only changes that do not update the item's timestamp are covered.
6. **Prove fairness of rotation with simulation.** Drive the real ordering code through scenarios with many items, few reads per pass, hinted items and slow items, and measure whether any item is never read and the worst gap between reads.
7. **Keep public health output free of details.** An unauthenticated health endpoint should expose counts, not item numbers, titles, commits or tokens.
8. **Checklist for review and ship gates:**
   - Require the full commit id when matching a verdict to a head; a short prefix is ambiguous.
   - Key an approval to the pull request as well as the commit, because two pull requests can share a head commit.
   - Make every component that decides whether a verdict counts use the same reviewer facts.
   - Authenticate who last edited a verdict comment, not only who first posted it.
   - Make sure edits or deletions that invalidate an approval trigger a re-evaluation.
   - Serialize or compare-and-set status writes so an older worker cannot overwrite a newer result.
   - Treat a failed run as a reason to clear or fail an existing success, not to leave it in place.
   - When skipping a status write because an identical status exists, check that the existing status came from the required issuer.
   - Give periodic backstop scans rotation or a durable cursor so later items are not missed every pass.
   - Do not evaluate repository-controlled expressions as code in tests.

## Recommendations

- Write verdicts with the exact head, the delta reviewed, guarded-file status, findings by severity, and test results.
- For merge commits, include the merge-resolution checks above before re-signing.
- Keep draft pre-reviews clearly marked as unsigned and not formal verdicts.
- Turn recurring findings into regression tests and gate checks rather than relying on reviewers to remember them.

## Applied-where

- Independent security review of pull requests written by coding agents.
- Pipelines that gate merges on review verdicts and commit statuses.

## Sources

- Internal security review records from an automated pull-request pipeline (Dec 2026 - Jan 2027), distilled here. The raw verdicts are private.

## Open questions

- Should merge-resolution reviews be required automatically whenever a merge commit's tree differs from the automatic merge result?
