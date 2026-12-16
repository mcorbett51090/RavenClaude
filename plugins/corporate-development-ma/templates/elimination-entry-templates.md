# Elimination entry templates (consolidation)

> Fill-in templates for rule-based eliminations. Amounts in **group currency** after translation unless noted. Each entry must balance and carry a rule ID, preparer, reviewer, and the matched-data reference it was generated from. Background and illustrative numbers: [`../knowledge/consolidation-and-eliminations.md`](../knowledge/consolidation-and-eliminations.md) §4. Not accounting advice — confirm policy elections (e.g., NCI attribution of upstream profit) with technical accounting.

| Field | Value |
|---|---|
| Period | <YYYY-MM> |
| Consolidation group | <group code> |
| Elimination entity | <ELIM-xxx> |
| Prepared by / date | <name> / <date> |
| Reviewed by / date | <name> / <date> |

---

## E1 — Intercompany receivable / payable
Precondition: IC reconciliation for pair <A>↔<B> shows difference = 0 (or within documented tolerance posted to IC suspense with owner).

| Account | Entity | Counterparty | Dr | Cr |
|---|---|---|---:|---:|
| IC payable | <B> | <A> | <amount> | |
| IC receivable | <A> | <B> | | <amount> |

## E2 — Intercompany revenue / cost (services, goods, subcontracted labor)
| Account | Entity | Counterparty | Dr | Cr |
|---|---|---|---:|---:|
| IC revenue | <seller> | <buyer> | <amount> | |
| IC cost of sales / subcontract expense | <buyer> | <seller> | | <amount> |

## E3 — Unrealized profit in ending inventory / unbilled WIP
Unrealized profit = (IC sale price − seller cost) × share still held by buyer at period end.
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| Cost of sales (consolidation) | <seller> | <UPI> | |
| Inventory / contract asset (unbilled WIP) | <buyer> | | <UPI> |
Reverse prior-period UPI when the goods/WIP are sold or billed externally. Attribution to NCI for upstream sales: policy `[verify]`.

## E4 — Intercompany loan
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| IC loan payable | <borrower> | <principal> | |
| IC loan receivable | <lender> | | <principal> |
FX check: both sides translated at the same closing rate; residual FX differences explained (not plugged).

## E5 — Intercompany interest
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| IC interest income | <lender> | <interest> | |
| IC interest expense | <borrower> | | <interest> |

## E6 — Intercompany dividends
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| Dividend income | <parent> | <parent share> | |
| NCI (equity) | <sub> | <NCI share> | |
| Dividends declared / retained earnings | <sub> | | <total dividend> |

## E7 — Investment in subsidiary vs acquisition-date equity (with PPA)
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| Share capital / APIC (sub) | <sub> | <x> | |
| Retained earnings at acquisition (sub) | <sub> | <x> | |
| PPA step-ups (intangibles, PP&E), net of deferred tax | <consol adj> | <x> | |
| Goodwill | <consol adj> | <x> | |
| Investment in subsidiary | <parent> | | <x> |
| NCI at acquisition-date fair value (US GAAP) | <consol adj> | | <x> |
Skip the step-up/goodwill lines if pushdown accounting was elected (they already sit in the sub's ledger).

## E8 — Management fees / recharges / cost allocations
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| IC fee income | <provider> | <amount> | |
| IC fee expense | <recipient> | | <amount> |

---

## Post-run checks (all must pass before publishing)
- [ ] Every entry balances (Σ Dr = Σ Cr).
- [ ] IC accounts net to zero by pair after eliminations.
- [ ] Elimination entity total = 0 for the period.
- [ ] UPI reversal from prior period posted.
- [ ] Any manual top-side has reason + attachment + independent reviewer.
