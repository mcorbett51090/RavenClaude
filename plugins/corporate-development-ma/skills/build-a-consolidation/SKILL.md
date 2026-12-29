---
name: build-a-consolidation
description: "Design or review a multi-entity consolidation covering scope and methods, ownership and NCI, equity-method investees, intercompany eliminations, FX translation with CTA, and mid-period acquisitions, with the checks that prove it right. Reach for this when building consolidated statements or a consolidation dashboard."
---

# Skill: Build a consolidation

Consolidation is mostly elimination and evidence, not addition (§3 #9, #10). The runnable engine is `finance/consolidate-entities`; this skill designs the program and reviews the result.

## Step 1 — Fix the scope
For each entity record the conclusion (Full / Equity / Not consolidated), the model applied (VIE vs voting interest), ownership (direct and effective), functional currency and consolidated-from/to dates. See [`../../knowledge/consolidation-and-eliminations.md`](../../knowledge/consolidation-and-eliminations.md) §1–§3, §6–§7.

## Step 2 — Gate the inputs
Entity TB ties to ERP TB, mapping complete, IC confirmed by pair (§3 #10).

## Step 3 — Translate
Closing rate for assets/liabilities, average for P&L where it approximates, historical for equity; compute CTA and its rollforward (§5).

## Step 4 — Eliminate
Apply the entry library in [`../../templates/consolidation-templates.md#part-a-elimination-entry-templates-consolidation`](../../templates/consolidation-templates.md#part-a-elimination-entry-templates-consolidation) from matched data; run the post-run checks.

## Step 5 — Attribute and finish
NCI share of income and equity, equity-method pickups, PPA amortization, measurement-period adjustments.

## Step 6 — Prove it
Elimination net = 0, IC residual = 0, TB balances, CTA and NCI rollforwards tie, consolidated vs CPM tool/prior pack variance explained.

## Output
An entity scope table, input-gate results, translation and CTA rollforward, elimination journal with checks, NCI rollforward, and consolidated statements with entity / eliminations / consolidated columns.

## Guardrails
- Never plug an IC difference (§3 #9).
- Policy elections and framework questions route to technical accounting.
- Every number drills to its extract and mapping version (§3 #11).
