---
title: Polling GitHub pull requests at scale
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [GitHub, GraphQL, REST, ETag, time budget, polling, factory]
applies_to: [raven-factory, github]
sources:
  - GitHub GraphQL and REST rate-limit docs
  - Cloudflare Workers limits
  - ravenpower-net/RavenPower-Website factory/events/run.mjs
superseded_by: null
---
# Polling GitHub pull requests at scale

- **Topic:** How a scheduled reconcile loop can observe every open pull request when there are hundreds of them.
- **Last updated:** 2027-01-01
- **Source:** Rook read-loop analysis, Jan 1, 2027, for ravenpower-net/RavenPower-Website (about 234 open PRs), written after Matthew asked whether the 10-minute loop could read all PRs (t1794u).

## Summary

Yes, one pass can observe every open PR, but not by reading each one in full. A shallow GraphQL snapshot of all open PRs costs a few requests and about 20 to 25 seconds. Full per-PR reads are then limited to PRs that changed, plus a periodic safety refresh. The binding limit was wall-clock time, not the GitHub rate limit.

## Key findings

1. **The limit was time, not rate limit.** The factory reconcile pass (`factory/events/run.mjs`) has a 6-minute budget for all GitHub calls and stops starting reads when about 90 seconds remain, leaving roughly 4.5 minutes for reads. A full read of one PR takes about 4.5 to 5 seconds and 10 to 14 API calls, so only about 54 to 63 of ~232 PRs were read per pass, and the same ~169 were deferred in four consecutive passes. Reading all 234 in full would take about 19 minutes. At the end of those passes the token still had about 4,500 to 4,900 of 5,000 core requests left.
2. **The ETag lesson.** Conditional requests were already in use, and 70 to 85% of calls returned 304. A 304 does not count against the primary rate limit, but it is still a network round trip, so ETags save quota, not time. They do not fix a time-bound loop.
3. **The time-budget lesson.** Budget reserved for later steps (review briefs and post-review work) shrinks the read window. Any design must fit reads plus the reserved work inside the run budget, and should report how many PRs it skipped.
4. **A shallow GraphQL snapshot is cheap.** Measured: 100 PRs cost 4 points and about 7.7 seconds; 50 PRs cost 2 points and about 4 to 5 seconds. All 234 open PRs take 3 requests, about 12 points and about 20 to 25 seconds, and return head, checks, reviews, merge state and last update.
5. **Order matters when reads are capped.** Reading non-drafts newest-first with no rotation means the same front of the list is read every pass. Rotation with stuck PRs last is a good stopgap until the shallow snapshot lands.
6. **Parallel deep reads do not solve it.** With 4 parallel readers, 234 full reads still take about 5 minutes, more than the ~4.5 minutes available, and the cost grows with the PR count.
7. **Platform limits can rule out moving the loop.** The bridge Worker is on the Workers Free plan, which allows 50 external subrequests per invocation (10,000 on Paid), so the per-PR loop cannot move into the Worker on the current plan.
8. **Webhooks are a hint, not the source of truth.** The bridge already receives signed GitHub webhooks for PR updates, checks and statuses. Use them to mark PRs as changed, and keep the sweep as the backstop for missed deliveries.
9. **Related bug: a placeholder head blocks re-reviews.** Single-PR evaluate and review-recovery paths called the merge-order gate with `headNumber: -1` and `inQueue: true`. Because -1 never matches the PR, any PR that already had an approval at an older head lost its fresh review, and the log said "PR #-1 is next to merge". This affected only manually requested reviews, not the regular loop.

## Recommendations

- Each pass: take one shallow GraphQL snapshot of every open PR, and compare it with the previous pass's shallow records.
- Deep-read only PRs whose head, update time, checks, reviews or comment count changed, plus any PR not deep-read within a runtime refresh interval (default 60 minutes).
- Treat unchanged PRs as observed using their shallow record and last deep result, but never let a shallow record alone authorize a review or merge.
- Keep the rotation order for the deep queue as the fallback when deep work exceeds the time left.
- Report `prs_total`, `prs_shallow_read`, `prs_deep_read` and `deferred` every pass; `deferred` should be 0. Alert if it stays above 0 for two passes.
- Expected steady state: about 25 seconds of shallow reads plus about 5 seconds per deep read fits the ~270-second window while fewer than about 45 PRs need a deep read per pass.
- For the placeholder bug: pass the real PR number, or skip the merge-order gate, when a single PR is evaluated by hand.

## Applied-where

- Stopgap: ravenpower-net/RavenPower-Website PR #2803 rotates through every PR and puts stuck PRs last.
- Proposed fix and the "#-1" fix: brief for Rivet (`/workspace/cli-out/rivet-brief-read-loop-all-prs.md`, box-local), not yet implemented as of Jan 1, 2027.
- Related earlier finding: see [factory-time-budget-and-false-success.md](./factory-time-budget-and-false-success.md).

## Sources

- GitHub Docs, GraphQL rate limits and node limits: https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api
- GitHub Docs, REST API rate limits (conditional requests and 304): https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- GitHub Docs, REST API best practices: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- Cloudflare Docs, Workers limits (subrequests): https://developers.cloudflare.com/workers/platform/limits/
- Internal write-up: `/workspace/cli-out/read-loop-analysis-2027-01-01.md` (box-local), with live run evidence from Factory Events runs on Jan 1, 2027.

## Open questions

- How many PRs actually change per 10-minute pass in steady state, which decides whether the ~45 deep reads per pass estimate holds.
- Whether the refresh interval and read floor should be `/dash` runtime settings.
