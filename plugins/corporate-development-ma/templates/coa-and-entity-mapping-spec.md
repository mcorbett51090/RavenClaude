# CoA & entity mapping specification (cross-ERP)

> Spec for the mapping tables that turn source-ERP data into the group view. Background: [`../knowledge/post-merger-finance-integration.md`](../knowledge/post-merger-finance-integration.md) §3 and [`../knowledge/erp-to-claude-reference-architecture.md`](../knowledge/erp-to-claude-reference-architecture.md) §6.

## 1. `MapEntity`
| Column | Type | Rule |
|---|---|---|
| SourceSystem | text | `VANTAGEPOINT` / `COSTPOINT` / `FUSION` / `NETSUITE` / `BC` / … |
| SourceEntityId | text | Vantagepoint company (org level 1) · Costpoint company_id · Fusion legal entity / ledger / balancing segment value · NetSuite subsidiary id · BC company |
| EntityCode | text | Group entity key (`DimEntity`) |
| FunctionalCurrency | ISO 4217 | From the entity's books |
| ValidFrom / ValidTo | date | Effective dating — never overwrite |
| ApprovedBy / ApprovedAt | text / datetime | Required |

## 2. `MapAccount`
| Column | Type | Rule |
|---|---|---|
| SourceSystem, SourceEntityId | text | As above (account maps can differ by company) |
| SourceAccount | text | Natural account |
| SourceSegment2 | text, nullable | Org / department / project type where a split is required |
| GroupAccount | text | Must exist in `DimAccount` |
| MappingVersion | int | Increment on any change |
| ValidFrom / ValidTo | date | |
| ChangeReason / ApprovedBy | text | Required |

## 3. Tests (run every load; any failure blocks publication)
1. **Completeness:** every source account with non-zero balance or activity in the period maps to exactly one group account for that date.
2. **Uniqueness:** no overlapping ValidFrom/ValidTo ranges for the same source key.
3. **Referential:** every GroupAccount exists in `DimAccount`; every EntityCode in `DimEntity`.
4. **TB tie-out:** Σ mapped amounts by entity/period = Σ source TB by entity/period.
5. **IC flag consistency:** source accounts used for IC map to group accounts with `IsIntercompany = TRUE`.
6. **Sign sanity:** sections' signed totals match expectations (e.g., assets positive under debits-positive convention) — flag, don't auto-flip.

## 4. Change control
- Mapping changes go through a ticket with before/after, affected periods, restatement decision, and approver.
- Re-running a closed period must reproduce the published number using that period's mapping version.
