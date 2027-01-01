# Research library index

Check this index before starting new research. After research, add or update a row. Rules: [`README.md`](./README.md).

| Topic | File | Date | Tags | Takeaway |
|---|---|---|---|---|
| Factory watchdog design | [factory-watchdog-design.md](./factory-watchdog-design.md) | 2027-01-01 | monitoring, alerting, SRE, watchdog, dead-man's switch, factory | Alert on outcomes, confirm across two samples, heartbeat every run and watch the watchdog, and put the cause plus the fix in every alert. |
| Polling GitHub PRs at scale | [github-pr-polling-at-scale.md](./github-pr-polling-at-scale.md) | 2027-01-01 | GitHub, GraphQL, REST, ETag, time budget, polling, factory | One shallow GraphQL snapshot covers every open PR in seconds; deep-read only changed PRs. ETags save quota, not time. |
| Grok Build API and billing | [grok-build-api-and-billing.md](./grok-build-api-and-billing.md) | 2027-01-01 | Grok Build, API, billing, prepaid balance, mentions | The rename did not move the API host; `usage_limit_exceeded` means the prepaid balance is used up; mentions are now `@Build`. |
| Durable publishing of external side effects | [durable-side-effect-publishing.md](./durable-side-effect-publishing.md) | 2027-01-01 | idempotency, outbox, leases, fencing, reconciliation, Cloudflare Durable Objects | Retries are at-least-once: write intent first, never treat an uncertain outcome as failure, fence overlapping workers, and read back before re-posting. |
| Factory run time budgets and false success | [factory-time-budget-and-false-success.md](./factory-time-budget-and-false-success.md) | 2027-01-01 | time budget, starvation, false success, review lanes, factory | A run can exit `success` while doing none of its work; reserve budget for the steps that matter and judge runs by outcomes. |
| Truthful error reporting in factory processes | [error-reporting-truthfulness.md](./error-reporting-truthfulness.md) | 2027-01-01 | errors, status, diagnosis, RFC 9457, OpenTelemetry, health checks, fail closed, factory | Errors should carry the real cause, health must never hardcode ok, and unknown or unconfigured must not default to ready. |
