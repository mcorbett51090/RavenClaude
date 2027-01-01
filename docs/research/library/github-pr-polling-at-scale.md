---
title: Polling GitHub pull requests at scale
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [GitHub, GraphQL, REST, ETag, time budget, polling, factory]
applies_to: [github, ci-pipelines, review-automation]
sources:
  - https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api
  - https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
  - https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
  - https://developers.cloudflare.com/workers/platform/limits/
superseded_by: null
---
# Polling GitHub pull requests at scale

- **Topic:** How a scheduled reconcile loop can observe every open pull request when there are hundreds of them.
- **Last updated:** 2027-01-01
- **Source:** Analysis of a scheduled reconcile loop that observes a few hundred open pull requests (Jan 2027), plus GitHub API documentation.

## Summary

Yes, one pass can observe every open PR, but not by reading each one in full. A shallow GraphQL snapshot of all open PRs costs a few requests and a few tens of seconds. Full per-PR reads are then limited to PRs that changed, plus a periodic safety refresh. The binding limit was wall-clock time, not the GitHub rate limit.

## Key findings

1. **The limit was time, not rate limit.** A reconcile pass with a fixed wall-clock budget for all GitHub calls stops starting reads before the budget ends, so later steps still have time. A full read of one PR takes several seconds and many API calls, so a pass could read only a fraction of a few hundred open PRs, and a fixed newest-first order deferred the same tail on consecutive passes. Reading every PR in full would have taken several times the available window. At the end of those passes most of the hourly core rate limit was still unused.
2. **The ETag lesson.** Conditional requests were already in use, and most calls returned 304. A 304 does not count against the primary rate limit, but it is still a network round trip, so ETags save quota, not time. They do not fix a time-bound loop.
3. **The time-budget lesson.** Budget reserved for later steps (review briefs and post-review work) shrinks the read window. Any design must fit reads plus the reserved work inside the run budget, and should report how many PRs it skipped.
4. **A shallow GraphQL snapshot is cheap.** Measured: 100 PRs cost 4 points and about 7.7 seconds; 50 PRs cost 2 points and about 4 to 5 seconds. A few hundred open PRs take a handful of requests and a few tens of seconds, and return head, checks, reviews, merge state and last update.
5. **Order matters when reads are capped.** Reading non-drafts newest-first with no rotation means the same front of the list is read every pass. Rotation with stuck PRs last is a good stopgap until the shallow snapshot lands.
6. **Parallel deep reads do not solve it.** Parallel readers shorten the full sweep, but the cost still grows with the PR count and can still exceed the read window.
7. **Platform limits can rule out moving the loop.** A Worker on the Cloudflare Workers Free plan has a much lower external-subrequest limit per invocation than the Paid plan, so a per-PR loop may not fit inside the Worker on the smaller plan. Check the current limits before moving a loop.
8. **Webhooks are a hint, not the source of truth.** Signed GitHub webhooks for PR updates, checks and statuses can mark PRs as changed, but the sweep stays the backstop for missed deliveries.
9. **Related bug: a placeholder head blocks re-reviews.** Single-PR evaluate and review-recovery paths called the merge-order gate with a placeholder PR number (such as `-1`) and `inQueue: true`. Because the placeholder never matches the PR, any PR that already had an approval at an older head lost its fresh review, and the log named the placeholder as the next PR to merge. This affected only manually requested reviews, not the regular loop.

## Recommendations

- Each pass: take one shallow GraphQL snapshot of every open PR, and compare it with the previous pass's shallow records.
- Deep-read only PRs whose head, update time, checks, reviews or comment count changed, plus any PR not deep-read within a runtime refresh interval.
- Treat unchanged PRs as observed using their shallow record and last deep result, but never let a shallow record alone authorize a review or merge.
- Keep the rotation order for the deep queue as the fallback when deep work exceeds the time left.
- Report `prs_total`, `prs_shallow_read`, `prs_deep_read` and `deferred` every pass; `deferred` should be 0. Alert if it stays above 0 for two passes.
- Size the design so shallow reads plus the expected deep reads fit the read window, and re-measure how many PRs change per pass.
- For the placeholder bug: resolve the real queue head and pass the real PR number to the merge-order gate. Never skip or bypass the merge-order gate, and never relax a protected-branch rule to fix throughput. Before any mutation, keep the separate, base-bound protected status checks and re-check fresh exact-head authorization and queue position.

## Applied-where

- Generic stopgap: rotate through every open PR across passes and put stuck PRs last, so no PR is deferred forever.
- Generic fix: shallow snapshot of all open PRs, deep reads only for changed PRs, and a real queue head for single-PR evaluation.
- Related finding: see [factory-time-budget-and-false-success.md](./factory-time-budget-and-false-success.md).

## Sources

- GitHub Docs, GraphQL rate limits and node limits: https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api
- GitHub Docs, REST API rate limits (conditional requests and 304): https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- GitHub Docs, REST API best practices: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- Cloudflare Docs, Workers limits (subrequests): https://developers.cloudflare.com/workers/platform/limits/

## Open questions

- How many PRs actually change per pass in steady state, which decides how many deep reads a pass must budget for.
- Whether the refresh interval and read floor should be runtime settings an owner can change without a code change.
