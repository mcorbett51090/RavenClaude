---
title: Truthful error reporting
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [errors, status, diagnosis, RFC 9457, OpenTelemetry, health checks, fail closed, factory]
applies_to: [raven-factory, all-agents]
sources:
  - RFC 9457
  - OpenTelemetry recording errors
  - "AWS Builders' Library health checks"
  - Google SRE Book monitoring
superseded_by: null
---
# Truthful error reporting

- **Topic:** Making errors and status reports say what actually happened, so a failure can be diagnosed and cannot silently stall an automated pipeline.
- **Last updated:** 2027-01-01
- **Source:** Raven Factory error-truth and status-integrity audit, Jan 1, 2027 (ravenpower-net/RavenPower-Website at `1714d29f`), written after Matthew asked that errors report what actually occurred, for every process where an error or misread status can stall the factory (t1797u).

## Summary

Errors should carry the real cause: a stable machine code, the upstream status, and a redacted upstream message. Health and readiness must never default to "ok" or "ready" when a dependency could not be read, when capacity is unconfigured, or when a cap is reached. Unknown is its own state, distinct from healthy and failing. Several factory stalls were prolonged because a status hid the real cause, reported ready when it was not, or cleared a stall on an unrelated signal.

## Key findings

### Best practice

1. **Structured errors with stable codes (RFC 9457, Problem Details for HTTP APIs).** Do not collapse distinct failure modes into one free-text string. Carry a stable machine identifier (`type` or `code`), the upstream status, a human-readable `detail`, and typed extensions such as `cause_class`, `remediation`, `first_seen` and `last_seen`.
2. **Preserve the upstream cause (OpenTelemetry error recording; JavaScript `Error` `cause`).** Record a low-cardinality error type or cause class together with the raw upstream status and a redacted upstream message. Context matters: a 404 on a required config or PR is a failure, while a 404 on an optional cache entry is a miss. Do not handle both with the same silent `catch { return null }`. Chain the original error with `new Error(message, { cause })` instead of dropping it.
3. **Fail closed (AWS Builders' Library, Implementing Health Checks).** A health probe that cannot read its backing store (KV, Durable Object, GitHub API) must not report `ok: true` or `ready: true`. Missing or unconfigured capacity, such as an unset spare account, must be marked `unconfigured`, never defaulted to ready.
4. **Unknown is a first-class state (Google SRE Book, Monitoring Distributed Systems).** Treat unreadable, stale or never-initialized as `unknown`, distinct from ok and failing. Statuses and alerts should keep what actually failed and the concrete fix. A recovery check must verify that the signal that stalled actually recovered, not an unrelated signal.
5. **Sentinel values must not leak.** Use explicit discriminated states (for example `{ mode: "single_pr_no_queue_snapshot" }`) instead of magic numbers like `-1` that can be formatted into misleading text.
6. **Redact before surfacing.** Upstream provider messages must pass through a central redactor that strips tokens, bearer strings, API keys and query credentials before they are stored or shown on health or dashboard pages.

### Audit lessons from the Raven Factory

7. **A placeholder became a reason string.** Single-PR evaluate passed `headNumber: -1` into the merge-order gate, which printed "PR #-1 is next to merge" and dropped fresh reviews for PRs approved at an older head. See [github-pr-polling-at-scale.md](./github-pr-polling-at-scale.md).
8. **Health hardcoded `ok: true`.** The bridge `GET /health` always returned `ok: true`, and failed KV reads were returned as `null`. On Jan 1 it reported ok while the job board verdict was stuck and the Grok Build lane was held for `usage_limit_exceeded`.
9. **Ready ignored caps and billing.** The Claude API review lane reported `ready: true` from "enabled, key present, spend readable" without checking daily or monthly spend caps, a depleted credit balance, or auth failures, and dropped the upstream error message for some non-billing errors. The Codex lane likewise ignored spend caps and swallowed status errors.
10. **A generic status hid the real error.** Grok Build showed "waiting: both accounts out", hiding `usage_limit_exceeded` (prepaid balance used up), and an unset spare account counted as ready. See [grok-build-api-and-billing.md](./grok-build-api-and-billing.md).
11. **Recovery fired on the wrong signal.** The local stall watchdog emitted `RECOVERED` after a manual merge of a stall fix, while completed reviews were still about 324 minutes old and 79 PRs waited for review.
12. **Missing data was treated as "nothing to judge".** A missing or unreadable cron heartbeat made the cron check return `null` and skip judgment, so a dead cron could stop failing deep-health checks. When stale, three causes (cron stopped, pass crashed, KV write quota exhausted) were collapsed into one string.
13. **A comparison against the wrong base produced false holds.** The passkey check compared dev PRs against `main`, so after a guarded-path change on dev every updated dev PR appeared to touch protected files.
14. **Swallowed errors dropped context.** Several `.catch(() => null)` paths (AppSec status compare and advisory reads, lane status, active agent runs, branch head, model-registry reads) discarded the HTTP status and message, so pending states had no visible cause. Queue status `last_run_failed` likewise hid whether the cause was an auth error, a GitHub 5xx, a crash or a timeout.
15. **Cursors advanced before the work succeeded.** The local merge loop advanced its webhook cursor before fetching the delivery, so a failed fetch dropped the event permanently, and a failed rate-limit read left the budget check open.
16. **Transient unknown looked like a verdict.** GitHub's `mergeable_state: "unknown"` (still computing) was not distinguished from a real conflict or ready state in several checks.

## Recommendations

- Return structured errors: `code`, `cause_class`, `upstream_status`, redacted `upstream_message`, and `remediation`.
- Never catch and return `null` without recording why. If a fallback is used, log the original failure.
- Compute health from dependencies: `ok` is false or `unknown` when a required read fails, and readiness accounts for caps, billing holds, auth failures and unconfigured accounts.
- Represent `unknown` and `unconfigured` explicitly in health output and dashboards.
- Replace sentinel values with named states, and never format a sentinel into user-facing text.
- Declare recovery only when the stalled signal itself recovers.
- Advance cursors only after the event is fetched and handled successfully.
- Compare a PR against its own base branch when deciding whether it touches guarded files.

## Applied-where

- Local scripts, fixed and verified on Jan 1, 2027 (72/72 local tests passing):
  - Stall watchdog: a merge alone no longer emits `RECOVERED` while reviews are still stalled and PRs wait; it reports partial recovery. Diagnosis reads the real Grok Build hold code and flags an unknown cron age.
  - Heartbeat checker: distinguishes an uninitialized heartbeat after an upgrade from a missing one, and fails closed when bridge health is not ok, cron age is unknown, or the JSON is invalid.
  - Merge loop: a failed rate-limit read now counts as low budget, and the webhook cursor advances only after a successful fetch.
- Factory code findings (items 7 to 10, 12 to 14, 16) were recorded for a fix brief; they were not changed by the audit.

## Sources

- RFC 9457, Problem Details for HTTP APIs: https://www.rfc-editor.org/rfc/rfc9457.html
- OpenTelemetry, Recording errors: https://opentelemetry.io/docs/specs/semconv/general/recording-errors/
- MDN, Error: cause: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Error/cause
- AWS Builders' Library, Implementing health checks: https://aws.amazon.com/builders-library/implementing-health-checks/
- Google SRE Book, Monitoring Distributed Systems: https://sre.google/sre-book/monitoring-distributed-systems/
- Internal write-up: `/workspace/cli-out/factory-error-truth-audit-2027-01-01.md` (box-local)

## Open questions

- Which structured error fields the bridge `/health` and `/dash` should expose, and under what names.
- Whether legacy status strings matched by existing workflows can be changed without a separate owner decision.
