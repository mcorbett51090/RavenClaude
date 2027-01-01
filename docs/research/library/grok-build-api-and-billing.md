---
title: Grok Build API and billing
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [Grok Build, API, billing, prepaid balance, mentions]
applies_to: [raven-factory, grok-build]
sources:
  - Grok Build Cloud Agents API docs
  - Grok prepaid balance docs
  - raven-factory-bridge /health
superseded_by: null
---
# Grok Build API and billing

- **Topic:** What changed when Cursor was renamed Grok Build, and how to tell a billing hold from a stale key or endpoint.
- **Last updated:** 2027-01-01
- **Source:** Rook Grok Build lane diagnosis, Jan 1, 2027, for the Raven Factory lanes in ravenpower-net/RavenPower-Website, written after Matthew noted the rename (t1792u).

## Summary

Grok Build (formerly Cursor) was renamed on Nov 30, 2026. The Cloud Agents API host and paths did not change, and existing keys kept working. In the factory, the lane status "waiting: both accounts out" was caused by a real billing condition: the account's prepaid balance was used up. The API said so directly. The rename did leave stale logic behind, which made the status misleading.

## Key findings

1. **The endpoint is unchanged.** The factory calls `https://api.cursor.com` with `GET /v1/models`, `POST /v1/agents`, `GET /v1/agents/{id}/runs/{runId}` and `POST /v1/agents/{id}/runs/{runId}/cancel`, with `Authorization: Bearer <key>`. Current Grok Build docs still specify `https://api.cursor.com/v1/agents` and `https://api.cursor.com/v1/me`, so existing API and CLI automations keep working as written.
2. **Where keys and billing live now.** API keys are managed at https://grok.com/dashboard/api-keys and billing and prepaid top-ups at https://grok.com/dashboard/billing.
3. **Billing model.** Usage beyond the included pool, and third-party models, draws from prepaid credit. Cloud agent launches can return `usage_limit_exceeded` with the message "Your prepaid balance is used up. Add funds or enable auto top-up in your billing settings to keep going."
4. **`usage_limit_exceeded` means prepaid balance, not a dead key.** The live response authenticated cleanly. The factory's classifier does not set a usage hold for HTTP 401 (invalid key) or 429 (rate limit), and 404/410 responses do not carry this code or message. So this error rules out a stale key or moved endpoint.
5. **The hold is a periodic re-probe.** Every 3 hours the hold expires and the next cron re-probes the API. When the balance is still zero it records a new 3-hour hold. It is not a runaway timer.
6. **Mentions changed.** From Dec 7, 2026, GitHub, Slack, Linear and Jira mentions moved from `@Cursor` to `@Build`. Code that posts or parses only `@cursor` is stale.
7. **Stale logic found in the factory:**
   - It still posts and parses `@cursor` instead of `@Build`.
   - An unconfigured spare account is published with `held_until: null`. The health check reports the lane held only when every account is held, so the missing spare makes the lane look ready while the configured account is held.
   - The status says "both accounts out" even when only one account is configured, and several status labels still say the old product name.
   - The hold timers (3 hours, 24 hours maximum) are hard-coded instead of being `/dash` runtime settings, and there is no `/dash` action to clear a hold right after a top-up.

## Recommendations

- When a lane reports "out", read the actual API error code and message before assuming a stale key, endpoint or rename problem. Report that real cause in the status text.
- Count only configured accounts when deciding whether a lane is held.
- Post `@Build` in new comments, and accept both `@build` and `@cursor` when parsing older comments.
- Make hold durations `/dash` runtime settings, and add a `/dash` action to clear a hold after funds are added.
- Always call the product Grok Build in messages and UI labels.

## Applied-where

- Diagnosis of the Raven Factory `factory-ci` and review lanes, Jan 1, 2027. The owner decided to leave the prepaid balance as it is for now, so the lane stays paused; only a small number of PRs waited on it.
- Fix brief for Rivet covering the four stale-logic items (`/workspace/cli-out/rivet-brief-grok-build-lanes.md`, box-local).

## Sources

- Grok Build Cloud Agents API endpoints: https://docs.grok.com/build/agents-window/cloud-agent/api/endpoints.md
- Cursor API docs (same API): https://cursor.com/docs/api.md
- Prepaid balance: https://docs.grok.com/x-subscription/prepaid-balance
- Factory bridge health endpoint (public status JSON): https://raven-factory-bridge.matt-769.workers.dev/health
- Internal write-up: `/workspace/cli-out/grok-build-lane-diagnosis-2027-01-01.md` (box-local)

## Open questions

- When the internal JSON keys and secret names that still use the old product name will be renamed, and how readers stay compatible during the change.
