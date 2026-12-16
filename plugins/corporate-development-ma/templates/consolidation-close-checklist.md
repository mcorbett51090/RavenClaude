# Consolidation close checklist (group + acquired entities)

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
