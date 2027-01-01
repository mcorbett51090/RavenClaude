---
title: Durable publishing of external side effects
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [idempotency, outbox, leases, fencing, reconciliation, Cloudflare Durable Objects]
applies_to: [raven-factory, cloudflare-workers]
sources:
  - Brandur Leach on idempotency keys
  - "AWS Builders' Library retries"
  - Transactional outbox pattern
  - Cloudflare Workflows rules
  - Martin Kleppmann on distributed locking
superseded_by: null
---
# Durable publishing of external side effects

- **Topic:** Making commits, PR comments and chat notices happen effectively once when a worker can crash or retry.
- **Last updated:** 2027-01-01
- **Source:** Research for ravenpower-net/RavenPower-Website PR #2799 (bridge commits job output to a branch), Dec 31, 2026. PR #2799 merged to dev on Dec 31, 2026 at 9:57 PM ET.

## Summary

Any service that turns a job's output into Git commits, GitHub comments or chat posts and can be retried will sometimes run a step more than once. Exactly-once execution is not available across an external call and a local state write. Effectively-once outcomes come from idempotent receivers, write-ahead intent, read-back reconciliation, and leases with fencing.

## Key findings

1. **At-least-once is unavoidable.** No engine (Cloudflare Workflows, Temporal, Durable Objects) makes an external HTTP call and a local checkpoint atomic. There is always a crash window between "the remote side accepted it" and "we recorded that". Cloudflare Workflows `step.do` is at-least-once, and its rules say steps should be idempotent and non-idempotent calls should first check whether the operation is still needed.
2. **Write-ahead intent.** Persist that an external call may be in flight (a `dispatching` state) before sending it. On retry, a `dispatching` state forces a read-back before any second attempt.
3. **Uncertain outcome rule.** A timeout, 5xx or moved head only means the outcome is unknown. Never compensate or mark the step failed while the outcome is uncertain. Move to reconciliation until there is positive proof it landed, or positive proof it did not and no attempt can still land.
4. **Leases and fencing tokens.** A re-entrant claim lets two ticks race, and a stalled worker can still write after another has taken over. Pair a bounded lease with a monotonically increasing fencing token, and check both on every state mutation.
5. **Git compare-and-swap.** Updating a ref with `force: false` and a commit whose parent is the expected base succeeds only if the ref is still at that base, which acts as a compare-and-swap.
6. **Prove landing by ancestry.** A moved branch head does not prove a commit failed to land, because a later commit may sit on top of it. The compare API answers it: `identical`, or `ahead` with `behind_by: 0`, means landed; `behind` or `diverged` means not an ancestor; HTTP 0, 404, 422, 429 or 5xx means uncertain and must defer, not reject.
7. **Keep external I/O outside concurrency locks.** In a Durable Object, hold `blockConcurrencyWhile` only around local storage operations, never around GitHub or Slack calls. Once a job expires or is cancelled, it may only observe and settle writes already attempted, never start new ones.
8. **Deduplicate notifications by read-back.** Slack `chat.postMessage` has no documented client idempotency key. Attach message metadata, record `dispatching` first, and on retry search `conversations.history` with metadata included before posting again. For GitHub comments, embed a deterministic HTML marker and scan recent comments before re-posting.
9. **Test with fault injection.** Inject failures immediately before and after each external call, and assert exact side-effect counts (for example at most one ref update, exactly one comment, exactly one chat post). Stateful property tests over random ticks, overlapping leases and faults catch what final-state assertions miss.

## Recommendations

- Prefer hardening an existing single-writer Durable Object state machine over moving to a workflow engine mid-fix: the engine still retries at least once, so the same reconciliation work is needed.
- Reserve subrequest budget for read-back calls, and defer cleanly when the budget runs out.
- Handle a permanently deleted branch explicitly (confirmed non-landing or a bounded reconcile deadline) so a job cannot defer forever on a permanent 404.
- Set the lease slightly longer than the request timeout on the external write, so an expired lease means the earlier request has finished or timed out.

## Applied-where

- ravenpower-net/RavenPower-Website PR #2799 (bridge job publishing), merged to dev Dec 31, 2026.

## Sources

- Brandur Leach, Implementing Stripe-like Idempotency Keys in Postgres: https://brandur.org/idempotency-keys
- AWS Builders' Library, Making retries safe with idempotent APIs: https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-apis/
- Transactional outbox: https://microservices.io/patterns/data/transactional-outbox.html
- Cloudflare, Rules of Workflows: https://developers.cloudflare.com/workflows/build/rules-of-workflows/
- Cloudflare, Durable Objects: https://blog.cloudflare.com/durable-objects-easy-fast-correct-choose-three/
- Temporal, Error handling: https://docs.temporal.io/best-practices/error-handling
- Martin Kleppmann, How to do distributed locking: https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html
- GitHub, Compare two commits: https://docs.github.com/en/rest/commits/commits#compare-two-commits
- Slack, chat.postMessage: https://api.slack.com/methods/chat.postMessage ; message metadata: https://api.slack.com/metadata/publishing
- Internal write-up: `/workspace/cli-out/research-2799-durable-publish.md` (box-local)

## Open questions

- Whether the factory-wide 10-minute poller should later move to Workflows or Durable Object alarms, as a separate change.
