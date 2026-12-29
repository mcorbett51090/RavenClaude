---
name: map-a-chart-of-accounts
description: "Map one or more source ERPs into a group chart of accounts and entity list with versioned, effective-dated mapping tables, completeness and tie-out tests, and policy-conformity flags. Reach for this on Day 1 of an acquisition or before any cross-ERP dashboard."
---

# Skill: Map a chart of accounts

Every consolidated number passes through the mapping. Make it data, version it, and test it every load (§3 #11).

## Step 1 — Define the group CoA
Statement line, section, sign, translation rate type, cash-flow category, IC flag. See [`../../knowledge/post-merger-finance-integration.md`](../../knowledge/post-merger-finance-integration.md) §3.

## Step 2 — Inventory source keys
Per ERP, the entity key, natural account and any second segment (org, department, project type). ERP specifics: [`../../knowledge/erp-deltek-data-and-integration.md`](../../knowledge/erp-deltek-data-and-integration.md), [`../../knowledge/erp-oracle-data-and-integration.md`](../../knowledge/erp-oracle-data-and-integration.md).

## Step 3 — Build MapEntity and MapAccount
Per [`../../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp`](../../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp), effective-dated and approved.

## Step 4 — Test
Completeness, uniqueness, referential integrity, TB tie-out, IC flag consistency, sign sanity.

## Step 5 — Flag policy differences
Revenue methods, capitalization, accruals; quantify each and decide ledger change vs consolidation adjustment.

## Output
Group CoA, MapEntity and MapAccount tables, test results, and a quantified policy-difference list.

## Guardrails
- Unmapped balances block the close.
- No one-to-many split without a documented rule.
- Version, never overwrite.
