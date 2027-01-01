---
title: Factory run time budgets and false success
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [time budget, starvation, false success, review lanes, factory]
applies_to: [ci-pipelines, review-automation]
sources:
  - https://docs.github.com/en/actions/using-workflows/about-workflows
superseded_by: null
---
# Factory run time budgets and false success

- **Topic:** Why a scheduled pipeline run can finish "successfully" while doing none of its real work, and how to prevent it.
- **Last updated:** 2027-01-01
- **Source:** Diagnosis of a scheduled review pipeline that stopped posting review briefs while its run conclusions stayed green (Dec 2026).

## Summary

A scheduled pipeline can stop producing its real output even though its workers are healthy and have capacity. The run spends its whole time budget on reading and housekeeping, so the decision and posting steps run with no time left. The workflow can still report `success`. Judging a run by its conclusion hides the stall.

## Key findings

1. **Budget starvation before the useful work.** A run with a fixed budget for external calls can spend almost all of it in the read loop. Housekeeping steps that run before decide and apply then consume the rest, so the outcome steps have no time left and every ready item fails with a "time budget spent" error.
2. **A green conclusion is not proof of work.** Such runs can exit with conclusion `success` while posting nothing. Progress must be measured by outcomes, such as review briefs posted and reviews completed.
3. **A single-item request can run the full sweep.** A manual evaluate action for one item that first runs the full periodic sweep can spend the budget there and fail when it tries to re-read that one item.
4. **A refusal can be read as "still waiting".** A repost path that counts only signed verdicts as answers treats a lane's refusal or cap notice as unanswered, so a capped request blocks a repost.
5. **Misleading log text.** A log line can state a reserved budget that differs from the threshold the code actually uses.
6. **Later, separate blockers can look like the same stall.** After a budget fix, output can still lag for other reasons, such as items above a per-item cost cap, or failed or timed-out calls charged at worst-case cost against a daily cap. Diagnose each symptom separately rather than assuming one cause.
7. **Rule causes out explicitly.** Check reset timing, poster configuration, API rate limits and runner availability, and record which ones were ruled out.

## Recommendations

- Reserve budget explicitly for the steps that produce outcomes (review briefs, posting), and make housekeeping respect that reserve.
- Make a run that skipped its outcome steps because of budget report a non-success result or a clear counter, so watchdogs see it.
- Make single-item actions operate on that item only, not the full sweep.
- Treat terminal lane replies, including refusals and cap notices, as answers that close a handoff.
- Keep log messages consistent with the thresholds actually used.
- Watchdogs should track time since the last completed review and last merge, not workflow conclusions. See [factory-watchdog-design.md](./factory-watchdog-design.md).

## Applied-where

- Generic pattern: reserve part of the run budget for outcome steps, so ordinary work before the decision step cannot starve them.
- Related later starvation (the same items re-read every pass) is covered in [github-pr-polling-at-scale.md](./github-pr-polling-at-scale.md).

## Sources

- GitHub Actions workflow run conclusions: https://docs.github.com/en/actions/using-workflows/about-workflows

## Open questions

- Whether failed calls that may still be billed should count toward daily and monthly caps, and whether a separate spend ceiling should cap them.
