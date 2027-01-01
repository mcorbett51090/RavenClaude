---
title: Durable publishing of external side effects
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [idempotency, outbox, leases, fencing, reconciliation, Cloudflare Durable Objects]
applies_to: [cloudflare-workers, github, automation]
sources:
  - https://brandur.org/idempotency-keys
  - https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-apis/
  - https://microservices.io/patterns/data/transactional-outbox.html
  - https://developers.cloudflare.com/workflows/build/rules-of-workflows/
  - https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html
  - https://docs.github.com/en/rest/git/refs#update-a-reference
superseded_by: null
---
# Durable publishing of external side effects

- **Topic:** Making commits, PR comments and chat notices happen effectively once when a worker can crash or retry.
- **Last updated:** 2027-01-01
- **Source:** Research on publishing a job's output to a Git branch, GitHub comments and chat from a retryable worker (Dec 2026), plus public idempotency and locking references.

## Summary

Any service that turns a job's output into Git commits, GitHub comments or chat posts and can be retried will sometimes run a step more than once. Exactly-once execution is not available across an external call and a local state write. Effectively-once outcomes come from idempotent receivers, write-ahead intent, read-back reconciliation, and leases with fencing.

## Key findings

1. **At-least-once is unavoidable.** No engine (Cloudflare Workflows, Temporal, Durable Objects) makes an external HTTP call and a local checkpoint atomic. There is always a crash window between "the remote side accepted it" and "we recorded that". Cloudflare Workflows `step.do` is at-least-once, and its rules say steps should be idempotent and non-idempotent calls should first check whether the operation is still needed.
2. **Write-ahead intent.** Persist that an external call may be in flight (a `dispatching` state) before sending it. On retry, a `dispatching` state forces a read-back before any second attempt.
3. **Uncertain outcome rule.** A timeout, 5xx or moved head only means the outcome is unknown. Never compensate or mark the step failed while the outcome is uncertain. Move to reconciliation until there is positive, durable and authenticated evidence that it landed, or positive evidence that it did not and no attempt can still land. Keep an unresolved outcome recorded as unknown rather than treating it as confirmed non-landing.
4. **Leases and fencing tokens.** A re-entrant claim lets two ticks race, and a stalled worker can still write after another has taken over. Pair a bounded lease with a monotonically increasing fencing token, and check both on every state mutation. An expired lease does not by itself prove that an earlier request finished or failed.
5. **Fast-forward updates are not compare-and-swap.** Updating a GitHub ref with `force: false` only guarantees that the update is a fast-forward. It can succeed when the ref has moved forward from the expected base to a descendant, so it does not prove the ref was exactly at the expected SHA. A real compare-and-swap needs an expected-SHA precondition (for example an `If-Match` style condition, or a Git push with an explicit expected old value such as `--force-with-lease=<ref>:<expected-sha>`). Where the API offers no such precondition, read the ref immediately before and after the write and reconcile by ancestry, and treat any gap as uncertain.
6. **Prove landing by ancestry.** A moved branch head does not prove a commit failed to land, because a later commit may sit on top of it. The compare API answers whether a commit is an ancestor: `identical`, or `ahead` with `behind_by: 0`, means landed; `behind` or `diverged` means not an ancestor; HTTP 0, 404, 422, 429 or 5xx means uncertain and must defer, not reject. Ancestry shows the commit is present now; it does not identify which attempt wrote it.
7. **Keep external I/O outside concurrency locks.** In a Durable Object, hold `blockConcurrencyWhile` only around local storage operations, never around GitHub or Slack calls. Once a job expires or is cancelled, it may only observe and settle writes already attempted, never start new ones.
8. **Deduplicate notifications by read-back.** Slack `chat.postMessage` has no documented client idempotency key. Attach message metadata, record `dispatching` first, and on retry search `conversations.history` with metadata included before posting again. For GitHub comments, embed a deterministic HTML marker and scan recent comments before re-posting.
9. **Test with fault injection.** Inject failures immediately before and after each external call, and assert exact side-effect counts (for example at most one ref update, exactly one comment, exactly one chat post). Stateful property tests over random ticks, overlapping leases and faults catch what final-state assertions miss.

## Recommendations

- Prefer hardening an existing single-writer Durable Object state machine over moving to a workflow engine mid-fix: the engine still retries at least once, so the same reconciliation work is needed.
- Reserve subrequest budget for read-back calls, and defer cleanly when the budget runs out.
- Handle a permanently deleted branch explicitly (confirmed non-landing or a bounded reconcile deadline) so a job cannot defer forever on a permanent 404.
- Set the lease slightly longer than the request timeout on the external write, so an expired lease usually means the earlier request has finished or timed out, and still read back before retrying.
- Use an expected-SHA precondition when the write must happen only if the ref is exactly at the expected base.

## Applied-where

- Generic pattern: a single-writer state machine that records intent before each external write, reconciles uncertain outcomes by read-back, and deduplicates comments and chat posts with a deterministic marker.

## Sources

- Brandur Leach, Implementing Stripe-like Idempotency Keys in Postgres: https://brandur.org/idempotency-keys
- AWS Builders' Library, Making retries safe with idempotent APIs: https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-apis/
- Transactional outbox: https://microservices.io/patterns/data/transactional-outbox.html
- Cloudflare, Rules of Workflows: https://developers.cloudflare.com/workflows/build/rules-of-workflows/
- Cloudflare, Durable Objects: https://blog.cloudflare.com/durable-objects-easy-fast-correct-choose-three/
- Temporal, Error handling: https://docs.temporal.io/best-practices/error-handling
- Martin Kleppmann, How to do distributed locking: https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html
- GitHub, Update a reference (`force` false requires a fast-forward): https://docs.github.com/en/rest/git/refs#update-a-reference
- GitHub, Compare two commits: https://docs.github.com/en/rest/commits/commits#compare-two-commits
- Git, force-with-lease expected value: https://git-scm.com/docs/git-push#Documentation/git-push.txt---force-with-leaseltrefnamegt
- Slack, chat.postMessage: https://api.slack.com/methods/chat.postMessage ; message metadata: https://api.slack.com/metadata/publishing

## Open questions

- Whether a periodic poller should later move to Workflows or Durable Object alarms, as a separate change.
