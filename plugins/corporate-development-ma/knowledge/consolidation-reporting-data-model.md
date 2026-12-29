# Consolidation & reconciliation reporting — data model, DAX patterns, security, KPIs

> **Scope.** A tool-agnostic star schema for consolidated P&L / balance sheet / cash flow and reconciliation status, with Power BI (DAX) implementations because that is the likeliest front end. Works on any warehouse (Fabric/OneLake, Snowflake, Databricks, SQL Server). For Fabric-specific shaping see `microsoft-fabric/direct-lake-gold-shaping` and `microsoft-fabric/medallion-layer-design`; for general Power BI practice see `power-platform/power-bi`; for a runnable dbt close mart with RLS tests see `finance/warehouse-dashboard`.
>
> **Design stance (house opinion §3 #12):** do the accounting in the data layer (mapping, translation, eliminations, ownership) and keep DAX for aggregation and presentation. Accounting logic in DAX is hard to audit and easy to break. Retrieved 2026-12-16.

---

## 1. The star schema

### Dimensions
| Table | Grain | Key columns |
|---|---|---|
| `DimEntity` | Legal entity (+ one row per elimination/adjustment entity) | EntityKey, EntityCode, LegalName, SourceSystem, SourceCompanyId, FunctionalCurrency, ParentEntityCode, DirectOwnershipPct, EffectiveOwnershipPct, ConsolidationMethod (Full / Equity / Not consolidated), ConsolidatedFrom, ConsolidatedTo, EntityType (Operating / Elimination / Consolidation adjustments), ReportingUnit, Segment, Region |
| `DimEntityOwnership` | Entity × effective date range | EntityKey, ParentEntityKey, OwnershipPct, ValidFrom, ValidTo (source for effective %) |
| `DimAccount` | Group (reporting) account | GroupAccount, Name, FSStatement (BS/PL/CF), FSLine, Section, NormalSign, RateType (Closing / Average / Historical), IsIntercompany, CashFlowCategory, SortOrder |
| `MapAccount` | Source account → group account, versioned | SourceSystem, SourceCompanyId, SourceAccount, SourceSegment2 (org/dept, optional), GroupAccount, ValidFrom, ValidTo, MappingVersion, ApprovedBy |
| `DimPeriod` / `DimDate` | Fiscal period / day | PeriodKey, FiscalYear, FiscalPeriod, PeriodStart, PeriodEnd, IsClosed |
| `DimCounterparty` | Role-playing copy of entity for IC | CounterpartyKey → EntityKey |
| `DimProject` (project-based firms) | Project / WBS node | ProjectKey, SourceProjectId, WBS level 1/2/3, ProjectType, OwningOrg, ChargeType (billable / overhead / G&A), ContractType |
| `DimScenario` | Actual / Budget / Forecast / Pro forma | ScenarioKey |

### Facts
| Table | Grain | Notes |
|---|---|---|
| `FactGLBalance` | Period × entity × group account × counterparty (× project, optional) × source | AmountLocal, AmountGroupCcy, RateType, RateUsed, Source (ERP / Mapping adj / Translation / Elimination / Top-side / PPA), JournalRef, LoadId |
| `FactElimination` | Elimination line | RuleId, PairFrom, PairTo, Amount, Status (Proposed / Posted), PreparedBy, ApprovedBy — also written into FactGLBalance under the elimination entity |
| `FxRate` | Period × from-ccy × to-ccy × rate type | Rate, Source, LoadedAt (Closing, Average, Historical by entity/equity account where needed) |
| `FactRecon` | Account × entity × period | GLBalance, SupportedBalance, Difference, Status (Not started / Prepared / Reviewed / Certified / Reopened), Preparer, PreparedAt, Reviewer, ReviewedAt, RiskRating, DueDate, EvidenceUrl |
| `FactReconItem` | Open reconciling item | ReconKey, Category, Amount, OpenedDate, ExpectedClearDate, Owner |
| `FactICMatch` | IC pair × period × currency | AmountFromSide, AmountToSide, Difference, MatchStatus |
| `AuditLoad` | Each load/run | LoadId, Source, ExtractedAt, RowCount, ControlTotal, Hash, Status |

**Rules.** (1) `FactGLBalance` is **periodic net change plus opening balance** or **period-end balance** — pick one and document it; mixing them breaks cash flow and YTD math. (2) The **translation, elimination and PPA rows are data**, so the consolidated number = SUM over all entities including the elimination entity. (3) Every row carries `LoadId` so any number drills to its extract.

## 2. Currency translation — compute in the data layer
Translate in SQL/notebooks: `AmountGroupCcy = AmountLocal × rate(period, FunctionalCurrency, RateType of the group account)`, with historical-rate equity rows carried, and **CTA as a computed balancing row** per entity per period (see the worked example in [`consolidation-and-eliminations.md`](consolidation-and-eliminations.md) §5.1). Business Central exposes the same idea per account (Average, Closing, Historical, Composite, Equity translation methods — [Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-consolidated-company-reporting-setup)).

If you must translate in DAX (e.g., a "what-if at another rate" view), keep it as a **presentation** measure over already-mapped data:

```dax
Amount (What-if Ccy) =
SUMX (
    SUMMARIZE ( FactGLBalance, DimPeriod[PeriodKey], DimEntity[FunctionalCurrency], DimAccount[RateType] ),
    VAR _p    = DimPeriod[PeriodKey]
    VAR _ccy  = DimEntity[FunctionalCurrency]
    VAR _type = DimAccount[RateType]
    VAR _rate =
        CALCULATE (
            MAX ( FxRate[Rate] ),
            REMOVEFILTERS ( FxRate ),
            FxRate[PeriodKey] = _p,
            FxRate[FromCcy] = _ccy,
            FxRate[ToCcy] = SELECTEDVALUE ( WhatIfCcy[Ccy], "USD" ),
            FxRate[RateType] = _type
        )
    RETURN CALCULATE ( SUM ( FactGLBalance[AmountLocal] ) ) * _rate
)
```
(`FxRate` and `WhatIfCcy` are disconnected tables. A missing rate returns blank — surface it with a "missing rate" check measure rather than letting totals silently shrink.)

## 3. Core measures

```dax
-- Consolidated amount: operating entities + eliminations + consolidation adjustments,
-- only for entities consolidated in the period window, only full-consolidation entities.
Amount (Consolidated) =
CALCULATE (
    SUM ( FactGLBalance[AmountGroupCcy] ),
    DimEntity[ConsolidationMethod] IN { "Full", "Elimination", "Adjustment" }
)

-- Eliminations must net to zero (per period, across the elimination entity)
Elimination Net Check =
CALCULATE ( SUM ( FactGLBalance[AmountGroupCcy] ), DimEntity[EntityType] = "Elimination" )

-- Intercompany accounts must net to zero after eliminations
IC Residual After Elims =
CALCULATE ( [Amount (Consolidated)], DimAccount[IsIntercompany] = TRUE () )

-- Trial balance must balance (debits-positive convention)
TB Out Of Balance =
CALCULATE ( SUM ( FactGLBalance[AmountLocal] ), REMOVEFILTERS ( DimAccount ) )

-- NCI share of a subsidiary's profit: requires EffectiveOwnershipPct computed upstream.
NCI Share of Net Income =
SUMX (
    VALUES ( DimEntity[EntityKey] ),
    VAR _own = CALCULATE ( MAX ( DimEntity[EffectiveOwnershipPct] ) )
    RETURN [Net Income (Consolidated)] * ( 1 - _own )
)
```
**Caveat on NCI:** the measure above is a presentation approximation that ignores items attributed 100% to the parent (e.g., certain elimination and PPA rows) — for reported numbers, compute NCI in the data layer as its own rows (`Source = "NCI attribution"`) and reconcile to the NCI rollforward.

**Ownership in a multi-level tree.** Compute `EffectiveOwnershipPct` upstream by multiplying ownership down each path (P→A 80%, A→B 60% ⇒ B effective 48%). Walking a ragged tree in DAX is possible with the parent-child functions below, but do it in SQL with a recursive CTE so the result is a stored, testable column.

## 4. Parent-child hierarchies (entities, accounts, orgs)
DAX provides **PATH**, **PATHITEM**, **PATHLENGTH** and **PATHCONTAINS** to flatten parent-child hierarchies into level columns ([Microsoft Learn — parent-child functions](https://learn.microsoft.com/en-us/dax/understanding-functions-for-parent-child-hierarchies-in-dax); [SQLBI — DAX Patterns: Parent-child hierarchies](https://www.sqlbi.com/p/dax-patterns-parent-child-hierarchies/)).

```dax
EntityPath  = PATH ( DimEntity[EntityCode], DimEntity[ParentEntityCode] )
Level1      = LOOKUPVALUE ( DimEntity[LegalName], DimEntity[EntityCode], PATHITEM ( DimEntity[EntityPath], 1, TEXT ) )
Level2      = LOOKUPVALUE ( DimEntity[LegalName], DimEntity[EntityCode], PATHITEM ( DimEntity[EntityPath], 2, TEXT ) )
EntityDepth = PATHLENGTH ( DimEntity[EntityPath] )
```
Ragged trees need the SQLBI "hide empty levels" pattern so a level-2 leaf doesn't show blank children.

## 5. Row-level security by entity
Dynamic RLS with a user-to-entity mapping table:

```dax
-- Role filter on DimEntity
DimEntity[EntityCode]
    IN CALCULATETABLE (
        VALUES ( SecurityUserEntity[EntityCode] ),
        SecurityUserEntity[UserPrincipalName] = USERPRINCIPALNAME ()
    )
```
Power BI RLS **only restricts users with Viewer permissions; it does not apply to workspace Admin, Member or Contributor roles** ([Microsoft Learn — RLS with Power BI](https://learn.microsoft.com/en-us/power-bi/service-admin-rls); [dynamic RLS training module](https://learn.microsoft.com/en-us/training/modules/row-level-security-power-bi/3-dynamic-method)). Distribute consolidated reports through an app/audience to Viewers, and test as each role. **Consolidated totals and RLS conflict:** an entity-restricted user summing "Consolidated" sees operating entities without the eliminations that relate to other entities. Either grant the elimination entity to consolidated-report audiences only, or publish separate entity-level and group-level models.

## 6. Statements
- **P&L / BS:** a `DimAccount` hierarchy (FSStatement → FSLine → GroupAccount) with SortOrder and presentation sign. Show columns: each entity, Eliminations, Consolidation adjustments, Consolidated.
- **Cash flow (indirect):** derived from balance-sheet movements by `CashFlowCategory`, with non-cash items (FX translation, acquisitions — acquired balances are not operating cash flows) reclassified. Build an **acquisition column** in the cash-flow bridge: opening + acquired balances + movements + FX = closing. Without it, the period of an acquisition shows a false operating cash swing.
- **CTA rollforward** and **NCI rollforward** as their own visuals; both must tie to the balance sheet.

## 7. Reconciliation & close dashboards — measures

```dax
Recs Due        = CALCULATE ( COUNTROWS ( FactRecon ), FactRecon[DueDate] <= MAX ( DimDate[Date] ) )
Recs On Time    =
CALCULATE (
    COUNTROWS ( FactRecon ),
    FILTER ( FactRecon, FactRecon[Status] = "Certified" && FactRecon[ReviewedAt] <= FactRecon[DueDate] )
)
On-Time Cert %  = DIVIDE ( [Recs On Time], [Recs Due] )
Unreconciled $  = SUMX ( FactRecon, ABS ( FactRecon[Difference] ) )
Aged Items >90  =
CALCULATE (
    SUM ( FactReconItem[Amount] ),
    FILTER ( FactReconItem, DATEDIFF ( FactReconItem[OpenedDate], MAX ( DimDate[Date] ), DAY ) > 90 )
)
Same Preparer Reviewer = CALCULATE ( COUNTROWS ( FactRecon ), FILTER ( FactRecon, FactRecon[Preparer] = FactRecon[Reviewer] ) )
```
(Comparisons between two columns of the same row go inside `FILTER`, as above.)

KPI definitions: [`account-reconciliation-and-controls.md`](account-reconciliation-and-controls.md) §6.

## 8. Audit trail requirements
- Every consolidated number drills: statement line → group account → entity → source account (via `MapAccount` version) → journal / extract (`LoadId`).
- Store extract control totals (row count, sum of debits, sum of credits) and compare to the ERP's own trial balance for the same entity/period. A mismatch blocks publication.
- Keep mapping, ownership and FX tables **effective-dated and versioned**; a re-run of a closed period must reproduce the published number.
- Log every top-side and elimination with preparer, approver, timestamp, reason and attachment.

## 9. Business Central specifics (if BC is a source)
- BC's built-in consolidation copies business-unit balances into a consolidation company, supports different CoAs/fiscal years/currencies, a percentage per business unit, per-account translation methods, and consolidation across environments; **eliminations are manual general-journal lines**, previewed with the G/L Consolidation Eliminations report ([Microsoft Learn — Consolidate data from multiple companies](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-consolidated-company-reporting); [Set up company consolidation](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-consolidated-company-reporting-setup)).
- Extraction: the API v2.0 `generalLedgerEntries` resource ([Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/api-reference/v2.0/resources/dynamics_generalledgerentry)) and Microsoft's Finance Power BI app ([Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-powerbi-app)).
- Use BC consolidation for a simple wholly owned, single-ERP group. Use a consolidation layer when you have NCI, equity-method investees, multiple ERPs, or need rule-based eliminations and reconciliation evidence.
