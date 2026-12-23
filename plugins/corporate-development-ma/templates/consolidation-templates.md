# Consolidation & reconciliation templates

> Four fill-in templates for post-close finance work, combined in one file to keep the repo under its file budget: **A** elimination entries, **B** consolidation close checklist, **C** reconciliation workpaper, **D** chart-of-accounts and entity mapping spec. Each part keeps its original content.

## Part A. Elimination entry templates (consolidation)

> Fill-in templates for rule-based eliminations. Amounts in **group currency** after translation unless noted. Each entry must balance and carry a rule ID, preparer, reviewer, and the matched-data reference it was generated from. Background and illustrative numbers: [`../knowledge/consolidation-and-eliminations.md`](../knowledge/consolidation-and-eliminations.md) §4. Not accounting advice — confirm policy elections (e.g., NCI attribution of upstream profit) with technical accounting.

| Field | Value |
|---|---|
| Period | <YYYY-MM> |
| Consolidation group | <group code> |
| Elimination entity | <ELIM-xxx> |
| Prepared by / date | <name> / <date> |
| Reviewed by / date | <name> / <date> |

---

### E1 — Intercompany receivable / payable
Precondition: IC reconciliation for pair <A>↔<B> shows difference = 0 (or within documented tolerance posted to IC suspense with owner).

| Account | Entity | Counterparty | Dr | Cr |
|---|---|---|---:|---:|
| IC payable | <B> | <A> | <amount> | |
| IC receivable | <A> | <B> | | <amount> |

### E2 — Intercompany revenue / cost (services, goods, subcontracted labor)
| Account | Entity | Counterparty | Dr | Cr |
|---|---|---|---:|---:|
| IC revenue | <seller> | <buyer> | <amount> | |
| IC cost of sales / subcontract expense | <buyer> | <seller> | | <amount> |

### E3 — Unrealized profit in ending inventory / unbilled WIP
Unrealized profit = (IC sale price − seller cost) × share still held by buyer at period end.
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| Cost of sales (consolidation) | <seller> | <UPI> | |
| Inventory / contract asset (unbilled WIP) | <buyer> | | <UPI> |
Reverse prior-period UPI when the goods/WIP are sold or billed externally. Attribution to NCI for upstream sales: policy `[verify]`.

### E4 — Intercompany loan
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| IC loan payable | <borrower> | <principal> | |
| IC loan receivable | <lender> | | <principal> |
FX check: both sides translated at the same closing rate; residual FX differences explained (not plugged).

### E5 — Intercompany interest
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| IC interest income | <lender> | <interest> | |
| IC interest expense | <borrower> | | <interest> |

### E6 — Intercompany dividends
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| Dividend income | <parent> | <parent share> | |
| NCI (equity) | <sub> | <NCI share> | |
| Dividends declared / retained earnings | <sub> | | <total dividend> |

### E7 — Investment in subsidiary vs acquisition-date equity (with PPA)
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| Share capital / APIC (sub) | <sub> | <x> | |
| Retained earnings at acquisition (sub) | <sub> | <x> | |
| PPA step-ups (intangibles, PP&E), net of deferred tax | <consol adj> | <x> | |
| Goodwill | <consol adj> | <x> | |
| Investment in subsidiary | <parent> | | <x> |
| NCI at acquisition-date fair value (US GAAP) | <consol adj> | | <x> |
Skip the step-up/goodwill lines if pushdown accounting was elected (they already sit in the sub's ledger).

### E8 — Management fees / recharges / cost allocations
| Account | Entity | Dr | Cr |
|---|---|---:|---:|
| IC fee income | <provider> | <amount> | |
| IC fee expense | <recipient> | | <amount> |

---

### Post-run checks (all must pass before publishing)
- [ ] Every entry balances (Σ Dr = Σ Cr).
- [ ] IC accounts net to zero by pair after eliminations.
- [ ] Elimination entity total = 0 for the period.
- [ ] UPI reversal from prior period posted.
- [ ] Any manual top-side has reason + attachment + independent reviewer.

---

## Part B. Consolidation close checklist (group + acquired entities)

> Day-N template for a monthly group close that includes recently acquired entities. Adjust N to your calendar. Owners are roles, not names. See [`../knowledge/post-merger-finance-integration.md`](../knowledge/post-merger-finance-integration.md) and [`../knowledge/account-reconciliation-and-controls.md`](../knowledge/account-reconciliation-and-controls.md).

| Day | Step | Owner | Evidence / exit test |
|---|---|---|---|
| N−5 | Confirm consolidation scope: entities, methods (Full / Equity), ownership %, acquisition/disposal dates effective this period | Group reporting | `DimEntity` + ownership table approved |
| N−3 | IC cut-off reminder; IC partner codes current; new IC agreements documented | Group reporting | Notice sent; IC partner list |
| N−1 | Publish FX rates (closing, average, historical where needed) | Treasury | `FxRate` loaded, approved |
| N+1 | Subledgers closed (AP, AR, payroll/labor, projects) per entity | Entity controllers | Subledger close sign-off |
| N+2 | Bank and cash reconciliations (High risk) | Entity accounting | Certified recs |
| N+2 | IC confirmations exchanged; IC mismatch report by pair | Entity controllers | Mismatch = 0 or itemized with owner |
| N+3 | Entity TB final in each ERP; extracts loaded; control totals match ERP TB | Data / entity controllers | `AuditLoad` status = matched |
| N+3 | Mapping completeness check (no unmapped accounts with balance/activity) | Group reporting | Report shows 0 unmapped |
| N+4 | Translation run; CTA rollforward | Group reporting | CTA rollforward ties to BS |
| N+4 | Elimination run (rule-based); top-sides with reviewer | Group reporting | Post-run checks pass |
| N+4 | NCI and equity-method entries; PPA amortization; measurement-period adjustments logged | Group reporting | NCI rollforward; PPA log |
| N+5 | Consolidated statements; flux review vs prior period/budget with commentary | Group reporting / FP&A | Commentary for every line over threshold |
| N+5 | Balance-sheet recs certified (Medium/Low per policy) | Entity accounting | On-time cert % |
| N+6 | Variance to CPM tool (FCCS/Tagetik) or prior pack, if applicable | Group reporting | Variance = 0 or explained |
| N+6 | Lock period; publish certified dataset | Controller | Lock recorded; dataset certified |

**Acquired-entity extras (first three closes after a deal):**
- [ ] Opening balance sheet at acquisition date loaded as a separate scenario/journal.
- [ ] Results included only from the acquisition date.
- [ ] Policy-difference adjustments posted with rule and owner.
- [ ] Acquiree accounts added to the reconciliation inventory with risk ratings.
- [ ] Earnout metric computed per SPA definition and reconciled to management EBITDA.

---

## Part C. Account reconciliation workpaper

> One per account × entity × period. Fields mirror `FactRecon` / `FactReconItem` in [`../knowledge/consolidation-reporting-data-model.md`](../knowledge/consolidation-reporting-data-model.md) so the workpaper and the dashboard never disagree.

| Field | Value |
|---|---|
| Entity / account | <entity> / <group account> (source: <system> <account>) |
| Period / as-of | <YYYY-MM> / <date> |
| Risk rating / frequency | <High / Medium / Low> / <monthly / quarterly> |
| Reconciliation type | <bank / subledger / schedule / intercompany / analytical> |
| Preparer / date | <name> / <date> |
| Reviewer / date | <name> / <date> (must differ from preparer) |
| Status | <Not started / Prepared / Reviewed / Certified / Reopened> |

### Balances
| | Amount | Source & timestamp |
|---|---:|---|
| GL balance (per TB) | <x> | <ERP report / extract LoadId> |
| Supporting balance | <y> | <statement / subledger / schedule> |
| **Difference** | <x − y> | |

### Reconciling items
| # | Category (timing / error / unrecorded / investigating) | Description | Amount | Opened | Expected clear | Owner |
|---|---|---|---:|---|---|---|
| 1 | | | | | | |
| **Total** | | | <Σ> | | | |

**Unexplained difference** = Difference − Σ reconciling items = <must be 0 or within tolerance (absolute **and** %): <policy>>

### Sign-off
- [ ] Support attached and dated on/before certification.
- [ ] Items > 90 days escalated with decision.
- [ ] Prior-period timing items cleared or re-categorized.
- [ ] GL balance equals the entity TB for the same period.

---

## Part D. CoA & entity mapping specification (cross-ERP)

> Spec for the mapping tables that turn source-ERP data into the group view. Background: [`../knowledge/post-merger-finance-integration.md`](../knowledge/post-merger-finance-integration.md) §3 and [`../knowledge/erp-to-claude-reference-architecture.md`](../knowledge/erp-to-claude-reference-architecture.md) §6.

### 1. `MapEntity`
| Column | Type | Rule |
|---|---|---|
| SourceSystem | text | `VANTAGEPOINT` / `COSTPOINT` / `FUSION` / `NETSUITE` / `BC` / … |
| SourceEntityId | text | Vantagepoint company (org level 1) · Costpoint company_id · Fusion legal entity / ledger / balancing segment value · NetSuite subsidiary id · BC company |
| EntityCode | text | Group entity key (`DimEntity`) |
| FunctionalCurrency | ISO 4217 | From the entity's books |
| ValidFrom / ValidTo | date | Effective dating — never overwrite |
| ApprovedBy / ApprovedAt | text / datetime | Required |

### 2. `MapAccount`
| Column | Type | Rule |
|---|---|---|
| SourceSystem, SourceEntityId | text | As above (account maps can differ by company) |
| SourceAccount | text | Natural account |
| SourceSegment2 | text, nullable | Org / department / project type where a split is required |
| GroupAccount | text | Must exist in `DimAccount` |
| MappingVersion | int | Increment on any change |
| ValidFrom / ValidTo | date | |
| ChangeReason / ApprovedBy | text | Required |

### 3. Tests (run every load; any failure blocks publication)
1. **Completeness:** every source account with non-zero balance or activity in the period maps to exactly one group account for that date.
2. **Uniqueness:** no overlapping ValidFrom/ValidTo ranges for the same source key.
3. **Referential:** every GroupAccount exists in `DimAccount`; every EntityCode in `DimEntity`.
4. **TB tie-out:** Σ mapped amounts by entity/period = Σ source TB by entity/period.
5. **IC flag consistency:** source accounts used for IC map to group accounts with `IsIntercompany = TRUE`.
6. **Sign sanity:** sections' signed totals match expectations (e.g., assets positive under debits-positive convention) — flag, don't auto-flip.

### 4. Change control
- Mapping changes go through a ticket with before/after, affected periods, restatement decision, and approver.
- Re-running a closed period must reproduce the published number using that period's mapping version.
