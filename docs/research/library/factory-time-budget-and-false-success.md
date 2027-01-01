---
title: Factory run time budgets and false success
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [time budget, starvation, false success, review lanes, factory]
applies_to: [raven-factory]
sources:
  - "Raven Factory stall diagnosis, Dec 31, 2026"
  - GitHub Actions workflow run conclusions
superseded_by: null
---
# Factory run time budgets and false success

- **Topic:** Why a scheduled pipeline run can finish "successfully" while doing none of its real work, and how to prevent it.
- **Last updated:** 2027-01-01
- **Source:** Raven Factory stall diagnosis, Dec 31, 2026 (two rounds), ravenpower-net/RavenPower-Website.

## Summary

On Dec 31, 2026 the factory stopped posting review briefs even though both paid review lanes were healthy and had budget. The reconcile run spent its whole GitHub time budget reading PRs and doing housekeeping, so the decision and posting steps ran with no time left. The workflow still reported `success`. Judging a run by its conclusion hid the stall.

## Key findings

1. **Budget starvation before the useful work.** The run has a 6-minute budget for GitHub calls. The read loop used about 5.5 minutes on 65 to 74 PRs. Three housekeeping steps then ran before decide and apply (Dependabot alert triage, which failed with 403 every pass; an auto-pickup dry run; a default-branch re-send). Decide and apply then had 0 ms left, and all 19 ready review briefs failed with "not sent: the run's time budget for GitHub calls is spent".
2. **A green conclusion is not proof of work.** Those runs exited with conclusion `success` while posting nothing. Progress must be measured by outcomes, such as review briefs posted and reviews completed.
3. **A single-item request ran the full sweep.** The manual `action=evaluate` for one PR called the full hourly sweep first, spent the budget there, and failed when it tried to re-read that one PR.
4. **A refusal was read as "still waiting".** The repost-review path treated a handoff as unanswered because the lane's reply was a cap refusal marker (`factory:laneout`), and only signed verdicts counted as answers. So a capped request blocked a repost.
5. **Misleading log text.** The read loop logged that it kept 60 seconds of budget while the non-draft floor was actually 30 seconds.
6. **Later, separate blockers looked like the same stall.** After the budget fix, reviews still lagged for other reasons: large diffs above per-review cost caps, and failed or timed-out review calls charged at worst-case cost against the daily cap. Diagnose each symptom separately rather than assuming one cause.
7. **Ruled out at the time:** spend-cap reset timing, poster configuration, GitHub rate limits, and runner availability.

## Recommendations

- Reserve budget explicitly for the steps that produce outcomes (review briefs, posting), and make housekeeping respect that reserve.
- Make a run that skipped its outcome steps because of budget report a non-success result or a clear counter, so watchdogs see it.
- Make single-item actions operate on that item only, not the full sweep.
- Treat terminal lane replies, including refusals and cap notices, as answers that close a handoff.
- Keep log messages consistent with the thresholds actually used.
- Watchdogs should track time since the last completed review and last merge, not workflow conclusions. See [factory-watchdog-design.md](./factory-watchdog-design.md).

## Applied-where

- ravenpower-net/RavenPower-Website PR #2793 added a review-brief reserve so ordinary pre-decide calls cannot starve review briefs; merged Dec 31, 2026.
- Later read-loop starvation (the same PRs re-read every pass) is covered in [github-pr-polling-at-scale.md](./github-pr-polling-at-scale.md).

## Sources

- Internal write-up: `/workspace/cli-out/factory-stall-diagnosis-2026-12-31.md` (box-local), with evidence from Factory Events runs on Dec 31, 2026.
- GitHub Actions workflow run conclusions: https://docs.github.com/en/actions/using-workflows/about-workflows

## Open questions

- Whether failed review calls that may still be billed should count toward daily and monthly caps; the owner chose to add a `/dash` dollar ceiling as a follow-up.
