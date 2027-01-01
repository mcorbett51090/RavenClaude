---
title: Factory watchdog design
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [monitoring, alerting, SRE, watchdog, "dead-man's switch", factory]
applies_to: [ci-pipelines, review-automation, all-agents]
sources:
  - https://sre.google/sre-book/monitoring-distributed-systems/
  - https://sre.google/workbook/alerting-on-slos/
  - https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
  - https://healthchecks.io/docs/monitoring_cron_jobs/
  - https://response.pagerduty.com/oncall/alerting_principles/
superseded_by: null
---
# Factory watchdog design

- **Topic:** How to build a watchdog that notices when an automated pipeline stops making progress.
- **Last updated:** 2027-01-01
- **Source:** SRE and alerting research, combined with lessons from operating a stall watchdog for an automated pull-request pipeline (Jan 2027).

## Summary

A watchdog should alert on broken outcomes, not on every low-level failure, and it should explain the likely cause and the fix inside the alert. It must also prove that it is itself still running, because a watchdog that crashed looks exactly like "all healthy". Confirming a problem across two samples removes most false alarms, and a fail-safe ceiling keeps a deep stall from waiting for confirmation.

## Key findings

1. **Alert on symptoms, diagnose with causes.** Page only when the outcome is broken, for example no merges and no completed reviews while work is waiting. Attach cause signals (a starved read loop, an auth error, a stale scheduled job, capped reviewers, a stale lock) as context in that alert instead of paging separately for each one.
2. **Monitor the monitor.** Every watchdog run writes a heartbeat, including runs that end in an error, with a consecutive-error count. An independent checker alerts when the heartbeat is older than the run period plus a grace period. A checker on the same machine cannot see that machine go down, so full coverage needs an out-of-band dead-man's switch (for example an external heartbeat service or a scheduled job on another platform).
3. **Confirm across windows.** A single check over a short window flaps; a single check over a long window detects late. Requiring two consecutive bad samples cuts false positives while keeping detection near the target stall threshold.
4. **Use hysteresis.** Enter the alert state only after sustained badness, and emit "recovered" only after real progress (an actual merge or completed review), so the state does not oscillate around the threshold.
5. **Deduplicate, and make re-alerts say what changed.** Suppress repeats within a repeat window. A re-alert includes the alert count, the change in waiting work, and whether the cause changed.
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

- Generic pattern for a scheduled stall watchdog:
  - write a heartbeat on every run, including failed runs, with a consecutive-error count;
  - confirm a stall across two samples, with a silent pending state and an overdue fail-safe;
  - add a re-alert line that says what changed since the last alert;
  - map each diagnosed cause to a remediation;
  - detect a stale merge lock;
  - report 24-hour merge throughput;
  - load thresholds from flags, then environment, then a config file, and fail closed on bad config.
- Generic pattern for a companion heartbeat checker: alert when the watchdog heartbeat is missing or older than about 1.5 run periods, when consecutive errors reach a small limit, when a merge lock is stale, or when a dependency's health or scheduled job is stale.
- A health dashboard should read the same threshold keys as the watchdog (stall window, dedup window, confirmation samples, stale-job limits, stale-lock limit).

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

## Open questions

- A heartbeat checker that runs on the same machine as the watchdog is silenced by a machine outage. Which out-of-band dead-man's switch to use depends on the platform.
- Whether a shorter watchdog interval is worth the extra runs, since it halves the two-sample confirmation delay.
