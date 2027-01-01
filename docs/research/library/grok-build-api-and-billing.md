---
title: Grok Build API and billing
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [Grok Build, API, billing, usage limits, mentions]
applies_to: [grok-build, review-automation]
sources:
  - https://docs.grok.com/build/agents-window/cloud-agent/api/endpoints.md
  - https://docs.grok.com/build/agents-window/cloud-agent
  - https://cursor.com/docs/api.md
  - https://docs.grok.com/x-subscription/prepaid-balance
superseded_by: null
---
# Grok Build API and billing

- **Topic:** What changed when Cursor was renamed Grok Build, and how to tell a billing or usage hold from a stale key or endpoint.
- **Last updated:** 2027-01-01
- **Source:** Grok Build API and billing documentation, plus lessons from diagnosing a review lane that reported itself "out" (Jan 2027).

## Summary

Grok Build (formerly Cursor) was renamed on Nov 30, 2026. The Cloud Agents API host and paths did not change, and existing keys kept working. A lane status that says an account is "out" can be caused by a usage or billing condition that the API reports directly, so read the API error before blaming the rename. The rename did leave stale mention and label logic behind, which can make a status misleading.

## Key findings

1. **The endpoint is unchanged.** Automations that call `https://api.cursor.com` with `GET /v1/models`, `POST /v1/agents`, `GET /v1/agents/{id}/runs/{runId}` and `POST /v1/agents/{id}/runs/{runId}/cancel`, with `Authorization: Bearer <key>`, keep working. Current Grok Build docs still specify `https://api.cursor.com/v1/agents` and `https://api.cursor.com/v1/me`.
2. **Where keys and billing live now.** API keys are managed at https://grok.com/dashboard/api-keys and billing at https://grok.com/dashboard/billing.
3. **Billing model.** Usage beyond the included pool, and third-party models, draws from prepaid credit. Cloud agent launches can return `usage_limit_exceeded` with a message saying the prepaid balance is used up and funds or auto top-up are needed.
4. **`usage_limit_exceeded` means a usage or billing limit, not a dead key.** A response that authenticated cleanly and then returned this code rules out a stale key. HTTP 401 means an invalid key, and 429 means a rate limit. Read the code and message rather than inferring the cause from a generic "out" label.
5. **A hold can be a periodic re-probe.** A lane may record a hold that expires after a fixed interval, then re-probe the API and record a new hold if the limit is still in force. That is a retry schedule, not a runaway timer.
6. **Mentions changed, and the change is channel-specific.** The official cloud-agent documentation describes trigger behavior by integration. From Dec 7, 2026, mentions on GitHub, Slack, Linear and Jira moved from the old product mention to `@Build`. Code that posts or parses only the old mention is stale for those channels; confirm the contract for the channel you use before treating the change as universal.
7. **Stale logic patterns to look for after a rename:**
   - Posting or parsing only the old mention instead of `@Build`.
   - An unconfigured spare account published as not held. If a health check reports the lane held only when every listed account is held, the missing spare makes the lane look ready while the configured account is held.
   - A status that says every account is out even when only one account is configured, and labels that still use the old product name.
   - Hold timers hard-coded instead of being runtime settings, and no runtime action to clear a hold right after the limit is lifted.

## Recommendations

- When a lane reports "out", read the actual API error code and message before assuming a stale key, endpoint or rename problem. Report that real cause in the status text.
- Count only configured accounts when deciding whether a lane is held.
- Post `@Build` in new comments on channels that adopted it, and accept both the new and old mentions when parsing older comments.
- Make hold durations runtime settings, and add a runtime action to clear a hold after the limit is lifted.
- Always call the product Grok Build in messages and UI labels.

## Applied-where

- Generic pattern: a lane classifier maps API error codes to distinct states (invalid key, rate limit, usage limit, unknown) and shows the real code in the status.
- Generic pattern: readiness ignores accounts that are not configured, and a held configured account makes the lane not ready.

## Sources

- Grok Build Cloud Agents API endpoints: https://docs.grok.com/build/agents-window/cloud-agent/api/endpoints.md
- Grok Build cloud agent documentation (trigger behavior by integration): https://docs.grok.com/build/agents-window/cloud-agent
- Cursor API docs (same API): https://cursor.com/docs/api.md
- Prepaid balance: https://docs.grok.com/x-subscription/prepaid-balance

## Open questions

- When internal JSON keys and secret names that still use the old product name will be renamed, and how readers stay compatible during the change.
