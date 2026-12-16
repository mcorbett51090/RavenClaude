---
description: "Map one or more source ERPs into a group chart of accounts and entity list with versioned, effective-dated mapping tables, completeness and tie-out tests, and policy-conformity flags. Reach for this on Day 1 of an acquisition or before any cross-ERP dashboard."
argument-hint: "[the source ERPs / entities to map]"
---

# Map a chart of accounts

You are running `/corporate-development-ma:map-a-chart-of-accounts` for `$ARGUMENTS`. Run it the way the team's specialists would — applying the house opinions in [`../CLAUDE.md`](../CLAUDE.md) §3.

## Steps (traverse top-to-bottom; do not skip)
1. Define the group CoA.
2. Inventory source keys.
3. Build MapEntity and MapAccount.
4. Test.
5. Flag policy differences.

## Output
Group CoA, MapEntity and MapAccount tables, test results, and a quantified policy-difference list. See [`../skills/map-a-chart-of-accounts/SKILL.md`](../skills/map-a-chart-of-accounts/SKILL.md).

## Guardrails
- Unmapped balances block the close.
- No one-to-many split without a documented rule.
- Version, never overwrite.
