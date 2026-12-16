# Reconcile before you consolidate (§3 #10)

**Rule.** No entity enters a consolidation until its extracted trial balance ties to its ERP trial balance, its mapping is complete, and its intercompany balances are confirmed. Consolidated numbers built on unreconciled inputs are unreliable by construction.

**Why.** Most consolidation errors are input errors — stale extracts, unmapped accounts, one-sided IC entries — that are cheap to catch per entity and expensive to find in a consolidated total. The accounting-bookkeeping plugin's rule ("un-reconciled means unreliable") applies one level up.

**Do**
- Gate the consolidation run on: extract control totals = ERP TB; mapping completeness = 100%; IC mismatch = 0 or itemized ([`../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp`](../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp) §3).
- Keep High-risk balance-sheet reconciliations certified before the consolidated pack is published.

**Don't**
- Publish a consolidated dashboard whose entity TBs don't tie to source.
- Treat "the ERP's native consolidation ran" as evidence the inputs were right.
