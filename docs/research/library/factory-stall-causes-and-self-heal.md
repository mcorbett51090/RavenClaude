---
title: Factory stall causes and self-heal patterns
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [factory, stall, self-heal, reviewer eligibility, CI status, watchdog, rate limits]
applies_to: [ci-pipelines, review-automation, all-agents]
sources:
  - Internal operating notes from diagnosing automated pull-request pipeline stalls (Dec 2026 - Jan 2027), distilled here.
superseded_by: null
---
# Factory stall causes and self-heal patterns

- **Topic:** Why an automated pull-request pipeline can stop merging for hours, and how self-heal should detect and repair each cause.
- **Last updated:** 2027-01-01
- **Source:** Distilled from internal stall diagnoses and self-heal designs. Private details stay in the private operations notes.

## Summary

A factory stall usually has more than one cause at once, and the causes are often in the plumbing between steps rather than in the code under review: read loops that run out of time budget, reviewers that are capped or excluded by the model rule, status copies that depend on an unrelated account being available, and status text that reports the wrong reason. Self-heal should classify each stall by its real cause, repair that cause, retrigger the stalled step, and confirm progress on later runs.

## Key findings

1. **Reviewer deadlock is its own failure class.** When every eligible reviewer for a head is out of quota, capped for the day, or excluded because it shares the author's model family, the head waits indefinitely. If nothing records this as a distinct class, the queue looks like it is merely waiting for review.
2. **Author identity gaps deadlock reviews.** Three patterns were found:
   - An agent author recorded only as an unverified identity, with no model family, made the model rule refuse reviewers that would otherwise be eligible.
   - A failed build attempt by another agent was counted as that agent's contribution, which excluded its family and left no eligible reviewer.
   - Pull requests from non-agent authors (for example dependency bots) had an unknown model family, so their security approval never counted.
   Only commits that actually land at the head should set author families, and a non-agent author should not block a security approval from counting.
3. **Copying a passed CI result must not depend on unrelated capacity.** A passed CI gate stayed uncopied into the pipeline's own status for hours because the copy path was gated on CI account availability, and records in a "waiting" state were never re-polled. Re-running the passed job copied it, which showed the result itself was fine. A periodic repair sweep that finds passed gates without the copied status, revalidates them, and reads back the written status closes this gap.
4. **Misleading status and cause labels send people to the wrong fix.** A gate message said a verdict "answers no review request" for every uncounted approval, including ones refused by the model rule. A stall watchdog labelled a run "reviewers ready, no briefs" when the real cause was read starvation, apparently because the log it classified from was unavailable. When the evidence is missing, report "cause unknown" instead of a fallback label.
5. **Read starvation and budget exhaustion.** A periodic pass can spend its time budget reading pull requests and defer most of them, so ready work is never evaluated. See [factory-time-budget-and-false-success.md](./factory-time-budget-and-false-success.md) and [github-pr-polling-at-scale.md](./github-pr-polling-at-scale.md).
6. **Shared rate-limit pools.** When automation reads and a person's actions share one API rate-limit bucket, heavy polling can starve everything else. Moving eligible read-only requests to a separate app installation token with its own bucket helps, provided writes and identity checks keep their existing credentials, and fallback to the shared token never happens on a rate-limit response.
7. **Recovery signals can be partial.** One completed review does not mean the stall is over if nothing has merged and most pull requests are still waiting. Judge recovery by merges and completed reviews together with the size of the waiting queue.

## Recommendations

- Keep a fix registry keyed by failure class, with symptoms, root cause, a confirming check, the repair action, how to retrigger the stalled step, and how to verify after the fix.
- Make self-heal close the loop: classify, reproduce, repair, retrigger, confirm over later runs. Re-read live state and guards right before any write, and suppress stale attempts.
- Detect reviewer deadlock explicitly, record the per-reviewer reasons, and post one outcome on the pull request. A last-resort reviewer lane, if allowed, should be a runtime switch, must not review its own model family's work, and must not count as the security review.
- Make status copying independent of provider account availability, and add a repair sweep for passed checks whose copied status is missing.
- Make every status and watchdog label state the real cause, and say "unknown" when the evidence could not be read.
- Keep limits such as spend caps and lane switches as runtime settings an owner can change, not values fixed in code.

## Applied-where

- Automated pull-request pipelines where coding agents from several model families open pull requests and review capacity is limited.
- Pipelines that copy CI results between status contexts, or that share API rate limits across automation and people.

## Sources

- Internal operating notes from diagnosing automated pull-request pipeline stalls (Dec 2026 - Jan 2027), distilled here. The raw notes are private.
- Related library entries: [factory-watchdog-design.md](./factory-watchdog-design.md), [error-reporting-truthfulness.md](./error-reporting-truthfulness.md).

## Open questions

- How long should a reviewer deadlock last before a last-resort lane is offered, and should that threshold be a runtime setting?
- Can author-family detection be made reliable from verified app identity alone, without relying on trailers in the pull request body?
