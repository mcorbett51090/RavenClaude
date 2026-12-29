# Consolidation & reconciliation red flags — what agents must catch

> One-page index of the pitfalls collected across this knowledge bank. Each links to the file that explains it. Use it as a review checklist on any consolidated pack, reconciliation set or ERP-integration design.

## Inputs and mapping
- Entity TB extracted ≠ ERP TB for the same period (stale or partial extract) → [reporting data model §8](consolidation-reporting-data-model.md)
- Source accounts with balances but no mapping; mapping edited in place with no version → [mapping spec](../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp)
- Project margin doesn't reconcile to GL revenue/cost → [post-merger integration §3](post-merger-finance-integration.md)

## Consolidation arithmetic
- Elimination journal doesn't balance, or IC accounts don't net to zero → [consolidation §4.2](consolidation-and-eliminations.md)
- IC difference plugged to equity / rounding / unowned suspense → [best practice §3 #9](../best-practices/eliminations-net-to-zero-or-the-consolidation-is-wrong.md)
- Equity-method investee summed line by line; "≥ 50% = consolidate" assumed without a VIE assessment → [consolidation §1–§2](consolidation-and-eliminations.md)
- Acquiree results included before the acquisition date → [consolidation §6](consolidation-and-eliminations.md)
- Unexplained CTA movement; equity translated at closing rate → [consolidation §5](consolidation-and-eliminations.md)
- Effective ownership in a multi-level tree computed as direct ownership → [consolidation §7](consolidation-and-eliminations.md)
- NCI computed in a DAX measure and used as a reported number → [reporting data model §3](consolidation-reporting-data-model.md)

## Deal accounting
- Earnout tracked off management EBITDA; retention-linked payments booked as consideration → [deal finance §1.3](deal-finance-and-purchase-accounting.md)
- Measurement-period adjustments after one year; PPA amortization doubled or missing (pushdown confusion) → [deal finance §2.4, §2.6](deal-finance-and-purchase-accounting.md)
- Common-control reorganization booked at fair value with a gain → [deal finance §2.8](deal-finance-and-purchase-accounting.md)

## Reconciliations and controls
- Same preparer and reviewer; certification without dated evidence; items aging past 90 days unchanged → [recs §5, §7](account-reconciliation-and-controls.md)
- Power BI RLS assumed to restrict workspace Members/Contributors (it doesn't) → [reporting data model §5](consolidation-reporting-data-model.md)

## ERP and agent access
- Write-capable ERP role connected to an agent for reporting (e.g., NetSuite MCP standard tools) → [Oracle §2](erp-oracle-data-and-integration.md)
- Agent querying production ERP databases instead of a read-only replica → [architecture §4](erp-to-claude-reference-architecture.md)
- Vantagepoint intercompany suspense not cleared; billings-based revenue method treated as ASC 606 over-time → [Deltek §2](erp-deltek-data-and-integration.md)
- Two "official" consolidated numbers (warehouse and FCCS/Tagetik) with no variance report → [Oracle §5](erp-oracle-data-and-integration.md)
