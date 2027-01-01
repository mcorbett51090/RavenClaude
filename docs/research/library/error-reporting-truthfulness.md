---
title: Truthful error reporting
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [errors, status, diagnosis, RFC 9457, OpenTelemetry, health checks, fail closed, factory]
applies_to: [ci-pipelines, review-automation, all-agents]
sources:
  - https://www.rfc-editor.org/rfc/rfc9457.html
  - https://opentelemetry.io/docs/specs/semconv/general/recording-errors/
  - https://sre.google/sre-book/monitoring-distributed-systems/
superseded_by: null
---
# Truthful error reporting

- **Topic:** Making errors and status reports say what actually happened, so a failure can be diagnosed and cannot silently stall an automated pipeline.
- **Last updated:** 2027-01-01
- **Source:** Public error-reporting and health-check guidance, plus lessons from auditing status reporting in an automated pull-request pipeline (Jan 2027).

## Summary

Errors should carry the real cause: a stable machine code, the upstream status, and a redacted upstream message. Health and readiness must never default to "ok" or "ready" when a dependency could not be read, when capacity is unconfigured, or when a cap is reached. Unknown is its own state, distinct from healthy and failing. Pipeline stalls last longer when a status hides the real cause, reports ready when it is not, or clears a stall on an unrelated signal.

## Key findings

### Best practice

1. **Structured errors with stable codes (RFC 9457, Problem Details for HTTP APIs).** Do not collapse distinct failure modes into one free-text string. Carry a stable machine identifier (`type` or `code`), the upstream status, a human-readable `detail`, and typed extensions such as `cause_class`, `remediation`, `first_seen` and `last_seen`.
2. **Preserve the upstream cause (OpenTelemetry error recording; JavaScript `Error` `cause`).** Record a low-cardinality error type or cause class together with the raw upstream status and a redacted upstream message. Context matters: a 404 on a required config or PR is a failure, while a 404 on an optional cache entry is a miss. Do not handle both with the same silent `catch { return null }`. Chain the original error with `new Error(message, { cause })` instead of dropping it.
3. **Fail closed (AWS Builders' Library, Implementing Health Checks).** A health probe that cannot read its backing store (a key-value store, Durable Object or external API) must not report `ok: true` or `ready: true`. Missing or unconfigured capacity, such as an unset spare account, must be marked `unconfigured`, never defaulted to ready.
4. **Unknown is a first-class state (Google SRE Book, Monitoring Distributed Systems).** Treat unreadable, stale or never-initialized as `unknown`, distinct from ok and failing. Statuses and alerts should keep what actually failed and the concrete fix. A recovery check must verify that the signal that stalled actually recovered, not an unrelated signal.
5. **Sentinel values must not leak.** Use explicit discriminated states (for example `{ mode: "single_pr_no_queue_snapshot" }`) instead of magic numbers like `-1` that can be formatted into misleading text.
6. **Redact before surfacing.** Upstream provider messages must pass through a central redactor that strips tokens, bearer strings, API keys and query credentials before they are stored or shown on health or dashboard pages.

### General failure patterns

7. **A placeholder became a reason string.** A single-item path passed a placeholder value into a queue-order check, which printed the placeholder as the next item and dropped fresh reviews for items approved at an older head. See [github-pr-polling-at-scale.md](./github-pr-polling-at-scale.md).
8. **Health defaulted to ok.** A health endpoint that always returns ok, and turns failed dependency reads into `null`, can report ok while dependent work is stuck or a lane is held.
9. **Ready ignored caps and billing.** A readiness check built only from "enabled, key present, usage readable" misses daily or monthly caps, a depleted balance and auth failures, and can drop the upstream error message for non-billing errors.
10. **A generic status hid the real error.** A status such as "all accounts out" hides the specific upstream code, and an unset spare account can be counted as ready. See [grok-build-api-and-billing.md](./grok-build-api-and-billing.md).
11. **Recovery fired on the wrong signal.** A stall watchdog can emit "recovered" after an unrelated merge while completed reviews are still stale and items still wait.
12. **Missing data was treated as "nothing to judge".** A missing or unreadable scheduled-job heartbeat that makes the check skip judgment lets a dead job stop failing health checks. Collapsing several stale causes (job stopped, pass crashed, write quota exhausted) into one string hides which one happened.
13. **A comparison against the wrong base produced false holds.** A guard that compares a pull request against a branch other than its own base can report protected-file changes that the pull request does not contain.
14. **Swallowed errors dropped context.** Catch paths that return `null` discard the HTTP status and message, so pending states have no visible cause. A generic "last run failed" status hides whether the cause was an auth error, an upstream 5xx, a crash or a timeout.
15. **Cursors advanced before the work succeeded.** Advancing an event cursor before fetching the delivery drops the event permanently if the fetch fails, and a failed rate-limit read that leaves the budget check open fails open.
16. **Transient unknown looked like a verdict.** A provider state that means "still computing" must be distinguished from a real conflict or a ready state.

## Recommendations

- Return structured errors: `code`, `cause_class`, `upstream_status`, redacted `upstream_message`, and `remediation`.
- Never catch and return `null` without recording why. If a fallback is used, log the original failure.
- Compute health from dependencies: `ok` is false or `unknown` when a required read fails, and readiness accounts for caps, billing holds, auth failures and unconfigured accounts.
- Represent `unknown` and `unconfigured` explicitly in health output and dashboards.
- Replace sentinel values with named states, and never format a sentinel into user-facing text.
- Declare recovery only when the stalled signal itself recovers.
- Advance cursors only after the event is fetched and handled successfully.
- Compare a pull request against its own base branch when deciding whether it touches guarded files.
- Before any mutation, keep separate, base-bound protected status checks and fresh exact-head authorization and queue checks. Do not relax a protected-branch gate to fix throughput.

## Applied-where

- Generic pattern for a stall watchdog: a merge alone does not emit "recovered" while reviews are still stalled and items wait; it reports partial recovery. Diagnosis reads the real hold code and flags an unknown scheduled-job age.
- Generic pattern for a heartbeat checker: distinguish an uninitialized heartbeat after an upgrade from a missing one, and fail closed when dependency health is not ok, a job age is unknown, or the JSON is invalid.
- Generic pattern for a merge loop: a failed rate-limit read counts as low budget, and an event cursor advances only after a successful fetch.

## Sources

- RFC 9457, Problem Details for HTTP APIs: https://www.rfc-editor.org/rfc/rfc9457.html
- OpenTelemetry, Recording errors: https://opentelemetry.io/docs/specs/semconv/general/recording-errors/
- AWS Builders' Library, Implementing Health Checks: https://aws.amazon.com/builders-library/implementing-health-checks/
- Google SRE Book, Ch. 6, Monitoring Distributed Systems: https://sre.google/sre-book/monitoring-distributed-systems/

## Open questions

- Which health fields should be required before a dashboard may show a pipeline as healthy.
