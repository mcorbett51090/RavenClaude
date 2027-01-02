---
title: Self-heal mechanism failure modes in automated PR factories
date: 2027-01-02
last_verified: 2027-01-02
status: current
tags: [self-heal, automation, health-checks, dependabot, conflict-resolution, runners, factory]
applies_to: [all-agents, ci-pipelines, review-automation]
sources:
  - https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/about-self-hosted-runners
  - https://docs.github.com/en/code-security/dependabot/working-with-dependabot/managing-pull-requests-for-dependency-updates
  - https://sre.google/sre-book/monitoring-distributed-systems/
superseded_by: null
---
# Self-heal mechanism failure modes in automated PR factories

- **Topic:** Common ways automated recovery mechanisms silently stop acting during an outage, and how to design them so the whole class of failure heals itself.
- **Last updated:** 2027-01-02
- **Source:** Root-cause analysis of five stalled self-heal loops in an automated pull-request pipeline, combined with GitHub Actions, Dependabot, and SRE monitoring guidance.

## Summary

Automated self-heal mechanisms often fail silently during compound outages because health endpoints report process liveness instead of effective eligibility, downstream housekeeping steps starve behind unbounded read loops, and one-shot escalation markers permanently stop retries even after a provider recovers.

## Key findings

1. **Silent hand-off drops plus permanent escalation dead-end conflict resolution.** When a conflict-resolution orchestrator hands a pull request to a secondary resolver that declines or fails to start without posting a deduplicated outcome comment, the orchestrator waits until its escalation timeout fires. If the escalation marker then blocks further automatic attempts at that commit head, the pull request stays permanently stalled even after a previously unavailable resolver comes back online. Hardcoded small-file caps (for example rejecting any pull request with more than three changed files regardless of how many files actually conflict) amplify this starvation.
2. **Housekeeping passes placed after unbounded read loops starve during backlogs.** When a scheduled pipeline runs its dependency-update keep-fresh pass (such as posting rebase commands on behind-base dependency pull requests) after a full pull-request read loop that shares the same time or API budget, read-loop starvation silently skips the keep-fresh pass across dozens of consecutive ticks.
3. **Strict non-agent commit attribution breaks on verified platform catch-up merges.** An automated security-gate attribution check that requires every commit on a dependency-updater pull request to be authored by the updater bot fails closed when a verified platform merge commit brings the base branch into the pull-request branch. Without authenticated tree or patch-delta verification proving the merge introduced no extra changes, valid independent security approvals are rejected as having unknown author families.
4. **Health endpoints that report liveness instead of effective eligibility mislead watchdogs.** A lane health flag that checks only whether a worker is configured and reachable—while ignoring daily spend plus unsettled timeout reservations against spend caps, open circuit breakers, or independent-family reviewer exclusions—causes a stall watchdog to misclassify a "no eligible reviewer" outage as read starvation. Hardcoding specific pull-request numbers into watchdog remediation tables compounds the error by repeatedly recommending already-merged pull requests.
5. **Runner health alerts need reference awareness and ghost-run filtering.** Alerting on every offline self-hosted runner without checking whether any active workflow or routing variable selects that runner's labels creates noise for standby or unreferenced machines. Conversely, legacy zero-job queued workflow runs older than a day can masquerade as stuck queues unless filtered out.
6. **Wrapped AI workflow steps swallow failure reasons when error payloads live in temp files.** When a CI workflow invokes an AI coding action whose failure details (such as an account usage limit) are written to a temporary JSON file rather than stdout, a downstream fallback step that only sees a failed job status posts a generic fallback notice with no actionable reason.

## Recommendations

- **Separate effective eligibility from process liveness in health endpoints.** Compute lane readiness against spend caps (including unsettled timeout reservations), circuit breakers, config disables, and authoring-family compatibility, and always expose an explicit refusal reason field.
- **Never hardcode pull-request numbers in watchdog remediation tables.** Verify live pull-request state before citing any pull request in an alert, or keep remediation guidance state-driven and generic.
- **Require deduplicated outcome reporting and recoverable escalations.** Every resolver hand-off should post a single outcome comment per head when its outcome or reason changes; a decline should trigger immediate fallthrough, and provider recovery should allow bounded re-dispatch with backoff instead of permanent stop.
- **Reserve budget for lightweight housekeeping passes.** Run dependency-updater keep-fresh checks before heavy pull-request read loops (or on an isolated budget) and surface skipped passes as health metrics.
- **Verify clean platform catch-up merges in non-agent attribution checks.** Allow verified two-parent platform merge commits from the base branch on dependency-updater pull requests only when authenticated tree or delta checks prove zero non-base hunks were added; stay fail-closed on any manual edit.
- **Capture structured error artifacts from AI workflow steps.** Add an `if: always()` step that parses and redacts the runner's execution output JSON, logs the real reason, passes it to the fallback summary step, and feeds usage-limit reset times back into provider-outage tracking.
- **Classify offline runners by active reference.** Distinguish offline runners whose label pool is targeted by active workflows from unreferenced standby runners in health endpoints and digests.

## Applied-where

- Automated pull-request orchestration pipelines (event loops, merge queues, conflict-resolution lanes, and dependency-updater routing).
- Stall watchdogs, health endpoints, and operator dashboards monitoring multi-provider AI review and build lanes.
- CI workflows invoking external AI coding actions with fallback reporting paths.

## Sources

- [About self-hosted runners (GitHub Docs)](https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/about-self-hosted-runners)
- [Managing pull requests for dependency updates (GitHub Docs)](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/managing-pull-requests-for-dependency-updates)
- [Monitoring Distributed Systems (Google SRE Book)](https://sre.google/sre-book/monitoring-distributed-systems/)
- Related library entries: [Factory watchdog design](./factory-watchdog-design.md), [Factory run time budgets and false success](./factory-time-budget-and-false-success.md), [Error reporting truthfulness](./error-reporting-truthfulness.md).

## Open questions

- Should conflict-resolver size limits be based on actual conflicted-file counts from a dry-run merge tree rather than total changed files on the pull request?
- What is the cleanest shared contract for AI workflow actions to emit machine-readable outage/reset metadata without risking secret leakage?
