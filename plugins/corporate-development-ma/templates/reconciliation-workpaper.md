# Account reconciliation workpaper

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

## Balances
| | Amount | Source & timestamp |
|---|---:|---|
| GL balance (per TB) | <x> | <ERP report / extract LoadId> |
| Supporting balance | <y> | <statement / subledger / schedule> |
| **Difference** | <x − y> | |

## Reconciling items
| # | Category (timing / error / unrecorded / investigating) | Description | Amount | Opened | Expected clear | Owner |
|---|---|---|---:|---|---|---|
| 1 | | | | | | |
| **Total** | | | <Σ> | | | |

**Unexplained difference** = Difference − Σ reconciling items = <must be 0 or within tolerance (absolute **and** %): <policy>>

## Sign-off
- [ ] Support attached and dated on/before certification.
- [ ] Items > 90 days escalated with decision.
- [ ] Prior-period timing items cleared or re-categorized.
- [ ] GL balance equals the entity TB for the same period.
