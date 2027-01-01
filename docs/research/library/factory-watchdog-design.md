---
title: Factory watchdog design
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [monitoring, alerting, SRE, watchdog, "dead-man's switch", factory]
applies_to: [raven-factory, all-agents]
sources:
  - Google SRE Book and Workbook
  - Prometheus alerting docs
  - Healthchecks.io
  - PagerDuty alerting principles
superseded_by: null
---
# Factory watchdog design

- **Topic:** How to build a watchdog that notices when an automated pipeline stops making progress.
- **Last updated:** 2027-01-01
- **Source:** Rook watchdog redesign, Jan 1, 2027 (SRE research plus an audit of the Raven Factory stall watchdog), written after Matthew asked for watchdog research (t1793u).

## Summary

A watchdog should alert on broken outcomes, not on every low-level failure, and it should explain the likely cause and the fix inside the alert. It must also prove that it is itself still running, because a watchdog that crashed looks exactly like "all healthy". Confirming a problem across two samples removes most false alarms, and a fail-safe ceiling keeps a deep stall from waiting for confirmation.

## Key findings

1. **Alert on symptoms, diagnose with causes.** Page only when the outcome is broken, for example no merges and no completed reviews while work is waiting. Attach cause signals (a starved read loop, an auth error, a stale scheduled job, capped reviewers, a stale lock) as context in that alert instead of paging separately for each one.
2. **Monitor the monitor.** Every watchdog run writes a heartbeat, including runs that end in an error, with a consecutive-error count. An independent checker alerts when the heartbeat is older than the run period plus a grace period. A checker on the same machine cannot see that machine go down, so full coverage needs an out-of-band dead-man's switch (for example an external heartbeat service or a scheduled job on another platform).
3. **Confirm across windows.** A single check over a short window flaps; a single check over a long window detects late. Requiring two consecutive bad samples cuts false positives while keeping detection near the target (about 90 minutes for the factory).
4. **Use hysteresis.** Enter the alert state only after sustained badness, and emit "recovered" only after real progress (an actual merge or completed review), so the state does not oscillate around the threshold.
5. **Deduplicate, and make re-alerts say what changed.** Suppress repeats within a repeat window (120 minutes in the factory). A re-alert includes the alert count, the change in waiting work, and whether the cause changed.
6. **Make alerts actionable.** Each alert states the diagnosed cause, what was checked or fixed automatically, and the exact decision the owner needs to make.
7. **Self-heal within guardrails.** Automatic fixes are idempotent, rate-limited, limited to safe reversible actions, never bypass security gates or required approvals, and are verified afterwards.
8. **Measure real outcomes.** Check merges per hour and completed reviews, plus read-only health endpoints, rather than proxy signals alone.
9. **Keep thresholds configurable at runtime.** Thresholds that an owner may want to tune belong in a config file or dashboard setting, not hard-coded.

## Recommendations

- Give the watchdog a first-line result contract that the calling routine can read, with silent states for healthy, pending confirmation, and already-alerted, and waking states for a confirmed stall, recovery, and errors.
- Confirmation scheme that worked: start counting one window before the threshold so a sustained stall fires at the threshold on the second sample; a first sighting already past the threshold waits for one more sample; anything past threshold plus one window alerts immediately.
- Run the independent heartbeat checker offset from the watchdog (for example halfway between its runs).
- Keep a daily failure digest as a digest, never as a real-time pager, and include 24-hour throughput and any missed heartbeats.
- Show the same signals and thresholds on any health dashboard, so the dashboard and the watchdog never disagree.

## Applied-where

- Raven Factory stall watchdog (`/workspace/bin/factory-stall-watch.mjs`, v2.0.0): heartbeat file written on every run; two-sample confirmation with a new silent `STALL-PENDING` state and an overdue fail-safe; re-alert escalation line; cause-to-remediation table; stale merge-lock detection; more bridge `/health` fields; 24-hour merge throughput; thresholds loaded from flags, environment, then a config file, failing closed on bad config.
- New companion checker (`/workspace/bin/watchdog-heartbeat-check.mjs`): alerts if the stall watchdog heartbeat is missing or older than 45 minutes (for a 30-minute watchdog), if it has 2 or more consecutive errors, if the merge lock is stale, or if the bridge health or cron is stale.
- Routines: the 30-minute stall watchdog uses the new contract, and a heartbeat checker runs at :10 and :40. Local tests: 70/70 passing after the change.
- Planned: the `/dash` health panel in ravenpower-net/RavenPower-Website is specified to use the same threshold keys (`stall_minutes` 90, `dedup_minutes` 120, `confirm_samples` 2, `confirm_window_min` 30, `cron_stale_min` 15, `board_stale_min` 90, `webhook_quiet_min` 90, `lock_stale_min` 25).

## Sources

- Google SRE Book, Ch. 6, Monitoring Distributed Systems: https://sre.google/sre-book/monitoring-distributed-systems/
- Google SRE Workbook, Ch. 5, Alerting on SLOs: https://sre.google/workbook/alerting-on-slos/
- Google SRE Book, Production Services Best Practices: https://sre.google/sre-book/service-best-practices/
- Prometheus, Alerting Rules: https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
- Prometheus, Alertmanager configuration: https://prometheus.io/docs/alerting/latest/configuration/
- PromLabs, End-to-End Watchdog Alerts: https://training.promlabs.com/training/monitoring-and-debugging-prometheus/metrics-based-meta-monitoring/end-to-end-watchdog-alerts/
- Healthchecks.io, Monitoring cron jobs: https://healthchecks.io/docs/monitoring_cron_jobs/
- PagerDuty, Alerting Principles: https://response.pagerduty.com/oncall/alerting_principles/
- PagerDuty, How to Reduce Noise: https://www.pagerduty.com/ops-guides/ops-practices/reduce-noise/
- PagerDuty, Automated Incident Handling Best Practices: https://www.pagerduty.com/resources/automation/learn/best-practices-automated-incident-handling/
- Internal write-up: `/workspace/cli-out/watchdog-redesign-2027-01-01.md` (box-local)

## Open questions

- The heartbeat checker runs on the same box as the watchdog, so a box outage silences both. An out-of-band dead-man's switch is still to be chosen.
- Whether to run the stall watchdog every 15 minutes instead of every 30, which would halve the two-sample confirmation delay.
