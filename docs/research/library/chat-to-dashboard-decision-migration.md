---
title: Moving owner decisions from chat to a web dashboard
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [dashboard, migration, approvals, passkeys, chat notifications, Cloudflare]
applies_to: [dashboards, review-automation, all-agents]
sources:
  - Internal planning notes for moving decision cards from a chat tool to a web dashboard (Dec 2026), distilled here.
superseded_by: null
---
# Moving owner decisions from chat to a web dashboard

- **Topic:** How to move owner decision cards and approvals from a chat tool to a web dashboard without changing what a decision does or weakening its approval checks.
- **Last updated:** 2027-01-01
- **Source:** Distilled from internal migration plans. Private details stay in the private operations notes.

## Summary

Moving owner decisions from chat to a web dashboard works best in phases that reuse the existing action handler, so a dashboard press produces exactly the same result as a chat press. Start with low-risk decisions and check-offs, keep the chat path working during the migration, and bind each approval to the specific card, action and question version with a short-lived, single-use challenge.

## Key findings

1. **Reuse stored card records.** If notifications are already stored with their buttons, the dashboard can show the same cards and actions instead of building a second source of truth. Read-only views often drop the card key and buttons, which is the first thing to add.
2. **Call the same action handler.** Routing dashboard presses through the handler that chat presses already use keeps behavior identical, including the rule that a settled card cannot be pressed again and that an action is claimed once.
3. **Bind approvals tightly.** A passkey or step-up challenge should be bound to the card, the chosen action and the version of the decision question, expire quickly, and be usable once. Before acting, reload the record and refuse if it is settled, if the action is not on the card, or if the question changed.
4. **Phase by risk.** Allow decisions, "done" and hold actions first. Keep higher-impact actions such as approving merges, shipping to production or retries on the existing path until a later phase decides how they should work.
5. **Keep the old channel working.** Leave existing chat paths unchanged and add no new chat writes during the first phase, so nothing breaks while the dashboard is adopted.
6. **Watch for leftover wording.** Messages written by the shared handler may still name the old channel. Record the real source in the claim record and logs, and fix user-facing wording deliberately.
7. **Mind read costs.** Showing option text or pending relayed decisions may need extra API reads per refresh; cache them briefly.
8. **Verify refusals and the UI.** Mutation-check each refusal branch so removing a guard makes a test fail, and check the dashboard in a real browser at phone and desktop widths, in light and dark mode.

## Recommendations

- Migrate in phases: read-only view, then low-risk decisions and check-offs, then higher-impact actions.
- Reuse the existing action handler and claim logic.
- Bind each approval challenge to card, action and question version, with a short expiry and single use.
- Test that a dashboard press produces the same downstream result as a chat press.
- Keep guarded backend paths under the normal independent review and security review before merge, and keep deployment a separate step.

## Applied-where

- Moving approvals, decision cards or to-do check-offs from chat notifications to a web dashboard.
- Any second interface added on top of an existing approval flow.

## Sources

- Internal planning notes for moving decision cards from a chat tool to a web dashboard (Dec 2026), distilled here. The raw notes are private.

## Open questions

- Which higher-impact actions, if any, should stay limited to a single approval channel?
