# Post-merger finance integration — CoA mapping, Day-1/Day-100 reporting, close alignment, policy conformity, systems

> **Scope.** The finance workstream of integration: what has to be true on Day 1, what lands by Day 100, and the data foundations (chart-of-accounts and entity mapping) that every consolidated dashboard depends on. Complements the synergy and operating-model work in [`../skills/plan-post-merger-integration/SKILL.md`](../skills/plan-post-merger-integration/SKILL.md).
>
> This file is mostly **practitioner method**, not standards; standards references are linked where they bite. Retrieved 2026-12-16.

---

## 1. Day 1 — the non-negotiables (finance)
- **Legal-entity list and ownership** effective on the closing date (feeds the entity dimension and consolidation scope).
- **Cash control:** bank accounts, signatories, payment approval limits.
- **Opening balance sheet** for the acquiree at the acquisition date (provisional PPA — see [`deal-finance-and-purchase-accounting.md`](deal-finance-and-purchase-accounting.md)).
- **Reporting bridge:** the acquiree keeps closing in its own ERP; a **mapping table** (acquiree accounts → group accounts) produces group-format trial balances for the first close. You do not need a migrated ERP on Day 1; you need a mapped, reconciled TB.
- **Close calendar** for the first group close, including the acquiree's submission deadline.
- **Intercompany:** any new IC relationships (shared services, recharges, loans) have a documented pricing method and counterparty codes from Day 1.

## 2. Day 100 — what "integrated reporting" means
- Acquiree inside the group close calendar (same day-N deadlines).
- CoA mapping approved, versioned and loaded; the first two or three closes reconciled through it.
- Accounting policies conformed or a documented list of differences with quantified impact (§4).
- Reconciliation program extended to acquiree accounts (risk-rated, owned).
- Management reporting (segments, reporting units, KPIs) live with the acquiree included.
- A decision on target-state systems and the migration timeline (§5).

## 3. Chart-of-accounts mapping and harmonization

**Pattern: map to a group CoA, don't force-migrate on Day 1.**

1. **Define the group (reporting) CoA** — financial-statement lines, sections, normal balance, translation rate type (closing / average / historical), cash-flow category, intercompany flag.
2. **Build the mapping table** — one row per (source system, source company, source account [, source sub-account / org / department]) → group account, with **ValidFrom / ValidTo**, **MappingVersion**, **ApprovedBy**. Spec: [`../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp`](../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp).
3. **Mapping completeness test** — every source account with a non-zero balance or activity in the period maps to exactly one group account. Unmapped = close blocker.
4. **Many-to-one is fine; one-to-many needs a rule.** If one source account must split across group accounts, split on a second attribute (department, project type) — never on a hard-coded percentage without documentation.
5. **Sign conventions** — store amounts as signed debits-positive in the fact table and derive presentation sign from the group account's section; don't map by "normal balance" alone (the finance plugin's `finance/produce-gaap-statements` handles this for single entities).
6. **Version, don't overwrite.** A mapping change re-states history only when someone decides it should; keep the old version for reproducing reported numbers.

Business Central's consolidation explicitly supports business units whose CoA differs from the consolidated company's, by mapping accounts ([Microsoft Learn — consolidation setup](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-consolidated-company-reporting-setup)); Costpoint consolidations use mapping tables too ([Deltek — Consolidations](https://help.deltek.com/Products/Costpoint/8.2/GA/Consolidations_Overview.html)).

**Project-based ERPs add a second axis.** Deltek (Vantagepoint/Costpoint) and Oracle Project Financials carry revenue, labor and cost by **project / WBS** and **organization**. Map **organizations** to the group entity/segment structure and **project types / account groups** to the group revenue-and-cost lines, or project-level margin won't reconcile to the GL (see [`erp-deltek-data-and-integration.md`](erp-deltek-data-and-integration.md)).

## 4. Accounting-policy conformity
Typical differences to inventory and quantify: revenue-recognition method for contracts (percent complete vs billings-based vs milestone), capitalization thresholds and useful lives, bonus/PTO accruals, bad-debt reserves, lease accounting elections, and goodwill policy (private-company amortization alternative vs impairment-only — [FASB in Focus](https://storage.fasb.org/FASB%20in%20Focus_PCC-Goodwill_Interest%20Rate%20swaps%201-14.pdf)). Each difference becomes either (a) a change in the acquiree ledger from a date, or (b) a consolidation adjustment with a rule and an owner. Document which.

For engineering/consulting acquirees on Deltek, revenue is often produced by the ERP's **revenue methods** (e.g., Vantagepoint B = job-to-date billings, M = labor × multiplier + reimbursables, P = percent complete × compensation, N = journal entries only) ([Deltek — Vantagepoint revenue methods](https://help.deltek.com/product/Vantagepoint/7.2/rev_concept_standard_revenue_methods.html)). A billings-based method is a **policy conformity flag** against an ASC 606 over-time policy — quantify the difference.

## 5. Close-calendar alignment and systems consolidation
- **Calendar:** day-N milestones for subledger close, IC cut-off, IC confirmation, entity TB submission, FX rates published, eliminations, consolidation, review, lock. Template: [`../templates/consolidation-templates.md#part-b-consolidation-close-checklist-group--acquired-entities`](../templates/consolidation-templates.md#part-b-consolidation-close-checklist-group--acquired-entities).
- **Fiscal-year mismatch:** consolidation tools can handle different fiscal years (Business Central supports it — [Microsoft Learn](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-consolidated-company-reporting)), but group reporting needs a policy on the lag/alignment `[verify policy with auditor]`.
- **Systems path:** (1) Day 1: map and load TBs; (2) months 1–6: automate the extract into a consolidation layer; (3) later: migrate the acquiree to the group ERP if the business case holds. Never let the ERP migration be the critical path for consolidated reporting.

## 6. Red flags for agents
- Group dashboard built directly on raw source accounts with no mapping table.
- Mapping maintained in someone's spreadsheet with no version or approval.
- The acquiree's first close consolidated without a TB-to-mapping completeness check.
- Policy differences "noted" but not quantified.
- Project margin in the dashboard doesn't reconcile to GL revenue and cost for the same entity/period.
