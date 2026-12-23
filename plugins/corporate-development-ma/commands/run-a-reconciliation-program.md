---
description: "Stand up or audit balance-sheet and intercompany reconciliations with risk ratings, matching rules and tolerances, aging of reconciling items, preparer and reviewer certification, and KPIs a dashboard can show. Reach for this when recs are late, plugged, or must extend to an acquired entity."
argument-hint: "[the entity / account set in question]"
---

# Run a reconciliation program

You are running `/corporate-development-ma:run-a-reconciliation-program` for `$ARGUMENTS`. Run it the way the team's specialists would — applying the house opinions in [`../CLAUDE.md`](../CLAUDE.md) §3.

## Steps (traverse top-to-bottom; do not skip)
1. Inventory and rate.
2. Write the matching cascade.
3. Reconcile intercompany by pair.
4. Age and categorize items.
5. Certify.
6. Report.

## Output
An account inventory with risk ratings, matching rule cascade, IC rec by pair, aged item list, certification status and a KPI set. See [`../skills/run-a-reconciliation-program/SKILL.md`](../skills/run-a-reconciliation-program/SKILL.md).

## Guardrails
- Agents prepare; humans certify (§3 #12).
- Tolerances are policy — state them, never assume them.
- Flag same-preparer-reviewer and growing suspense balances.
