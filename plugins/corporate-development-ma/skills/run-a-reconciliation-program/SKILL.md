---
name: run-a-reconciliation-program
description: "Stand up or audit balance-sheet and intercompany reconciliations with risk ratings, matching rules and tolerances, aging of reconciling items, preparer and reviewer certification, and KPIs a dashboard can show. Reach for this when recs are late, plugged, or must extend to an acquired entity."
---

# Skill: Run a reconciliation program

A reconciliation is evidence that a balance is supported and every difference is owned. The GL↔subledger matcher is `finance/reconciliation-automatch`; this skill designs the program around it.

## Step 1 — Inventory and rate
Every balance-sheet account per entity, owner, risk rating and frequency. See [`../../knowledge/account-reconciliation-and-controls.md`](../../knowledge/account-reconciliation-and-controls.md) §1.

## Step 2 — Write the matching cascade
Strict-to-loose rules with absolute and % tolerances; only tiers 1–3 auto-confirm (§2).

## Step 3 — Reconcile intercompany by pair
Both sides, transaction currency first, before eliminations (§3).

## Step 4 — Age and categorize items
Timing / error / unrecorded / investigating; 0–30, 31–60, 61–90, over 90 days (§4).

## Step 5 — Certify
Preparer ≠ reviewer, evidence attached and dated, lock on certification (§5). Workpaper: [`../../templates/consolidation-templates.md#part-c-account-reconciliation-workpaper`](../../templates/consolidation-templates.md#part-c-account-reconciliation-workpaper).

## Step 6 — Report
KPIs from §6 into `FactRecon` measures ([`../../knowledge/consolidation-reporting-data-model.md`](../../knowledge/consolidation-reporting-data-model.md) §7).

## Output
An account inventory with risk ratings, matching rule cascade, IC rec by pair, aged item list, certification status and a KPI set.

## Guardrails
- Agents prepare; humans certify (§3 #12).
- Tolerances are policy — state them, never assume them.
- Flag same-preparer-reviewer and growing suspense balances.
