# Consolidation & eliminations — the rules and the arithmetic

> **Scope.** Who gets consolidated and how (ASC 810 / IFRS 10), noncontrolling interests (NCI), equity-method investees (ASC 323), intercompany eliminations, foreign-currency translation (ASC 830 / IAS 21), mid-period acquisitions, partial ownership and multi-level hierarchies. Pairs with the runnable engine in the finance plugin (`finance/consolidate-entities`, `finance/multi-currency-translation`) — this file is the reference those engines and your dashboards must agree with.
>
> Retrieved 2026-12-16. Worked numbers are **illustrative**. Standards conclusions for a real entity route to technical accounting and the auditor.

---

## 1. Who is consolidated — two US GAAP models

ASC 810 has two consolidation models: the **variable interest entity (VIE)** model and the **voting interest entity** model; you first determine whether the legal entity is a VIE, and only if it is not do you apply the voting model ([Deloitte — Roadmap: Consolidation, 1.1 Which consolidation model to apply](https://dart.deloitte.com/USDART/home/codification/broad-transactions/asc810-10/roadmap-consolidation/chapter-1-overview-consolidation-models/1-1-which-consolidation-model-apply); [Deloitte — A Roadmap to Consolidation](https://www.deloitte.com/us/en/services/audit/articles/a-roadmap-to-consolidation-identifying-a-controlling-financial-interest)).

- **Voting interest model:** control generally = majority voting interest (subject to substantive participating rights of others).
- **VIE model:** the primary beneficiary (power over the most significant activities + obligation to absorb losses / right to receive benefits that could be significant) consolidates — which can be an entity with **less than 50%** or no equity.
- **IFRS 10** uses a single control model: power, exposure to variable returns, and the ability to use power to affect returns ([ICAEW — IFRS 10 tracker](https://www.icaew.com/technical/corporate-reporting/ifrs/ifrs-accounting-standards-tracker/ifrs-10-consolidated-financial-statements)).

**Joint ventures in engineering/consulting** (project JVs, teaming entities) are common VIE and equity-method candidates. Never let a dashboard assume "≥ 50% = consolidate, < 50% = ignore" — the entity dimension must carry the **conclusion** (Full / Equity method / Proportionate where permitted / Cost / Not consolidated) and the memo that supports it.

## 2. Equity method (ASC 323)

An investor holding **20% or more** of voting stock is presumed to have significant influence (and below 20% presumed not to), absent predominant evidence to the contrary — these are guidelines, not bright lines ([PwC Viewpoint EM 2.1](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/equity_method_of_accounting/Equity_method_account/chapter_2/21_significant_influence_presumption.html); [EM 2.2 other indicators](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/equity_method_of_accounting/Equity_method_account/chapter_2/22_other_indicators_of_significant_influence.html); [KPMG Handbook: Equity method](https://kpmg.com/kpmg-us/content/dam/kpmg/frv/pdf/2026/equity-method-accounting-handbook.pdf)).

**Reporting consequence:** an equity-method investee is **one line** on the balance sheet (investment) and one line in the P&L (share of earnings). It is **not** summed line-by-line. Model it as an entity with `ConsolidationMethod = "Equity"` whose trial balance is excluded from the line-item sum, plus a separate fact for the investment rollforward (opening, share of earnings, dividends received, basis-difference amortization, impairment, closing).

## 3. Noncontrolling interest (NCI)

NCI is the equity in a subsidiary not attributable to the parent. It is presented in equity, separately from parent equity, and net income and comprehensive income are attributed between the parent and NCI ([Deloitte — Roadmap: Noncontrolling Interests](https://dart.deloitte.com/USDART/home/codification/broad-transactions/asc810-10/roadmap-noncontrolling-interests); [Deloitte — Accounting for NCI](https://www.deloitte.com/us/en/services/audit/articles/a-roadmap-to-accounting-for-noncontrolling-interests)).

### 3.1 Worked example — 80% acquisition (ILLUSTRATIVE)
$ millions. Parent P buys 80% of S for cash 80.0. Fair value of the 20% NCI = 18.0. Fair value of S's identifiable net assets = 75.0.

| | US GAAP (NCI at fair value) | IFRS 3 option: NCI at proportionate share |
|---|---:|---:|
| Consideration | 80.0 | 80.0 |
| NCI | 18.0 | 15.0 (20% × 75.0) |
| Less net identifiable assets | (75.0) | (75.0) |
| **Goodwill** | **23.0** | **20.0** |

Year-1 (simplified — ignores step-up amortization, which in reality reduces S's consolidated profit before attribution): S net income 10.0 → **NCI share 2.0**, parent share 8.0. S pays a 5.0 dividend → P records 4.0 dividend income (eliminated), NCI is reduced by 1.0.
NCI rollforward: 18.0 + 2.0 − 1.0 = **19.0** closing.

## 4. Intercompany eliminations — the entry library

Consolidated statements present the group as a single economic entity, so balances and transactions between in-scope entities are removed; transactions with entities outside the consolidation scope are not ([Oracle FCCS — Intercompany eliminations overview](https://docs.oracle.com/en/cloud/saas/financial-consolidation-cloud/agfcc/intercompany_eliminations.html)). Full journal templates live in [`../templates/consolidation-templates.md#part-a-elimination-entry-templates-consolidation`](../templates/consolidation-templates.md#part-a-elimination-entry-templates-consolidation); the arithmetic below is illustrative.

| # | Pair | Elimination (Dr / Cr) | Must tie to |
|---|---|---|---|
| E1 | IC receivable / IC payable | Dr IC payable / Cr IC receivable | Matched balances by counterparty pair after the IC reconciliation |
| E2 | IC revenue / IC cost (service or goods) | Dr IC revenue / Cr IC COGS or expense | Same pair, same period |
| E3 | Unrealized profit in ending inventory or WIP | Dr COGS / Cr Inventory (or WIP) | Margin × % still held at period end |
| E4 | IC loan receivable / payable | Dr IC loan payable / Cr IC loan receivable | Loan agreements; FX-revalued consistently |
| E5 | IC interest income / expense | Dr IC interest income / Cr IC interest expense | Loan schedule |
| E6 | IC dividends | Dr Dividend income (parent) / Cr Dividends declared (sub) — NCI portion to NCI | Board resolutions |
| E7 | Investment in subsidiary vs sub equity at acquisition | Dr Sub share capital, APIC, pre-acq retained earnings, PPA step-ups, goodwill / Cr Investment in sub, NCI | PPA |
| E8 | IC management fees / recharges / cost allocations | Dr IC fee income / Cr IC fee expense | Allocation methodology doc |

### 4.1 Worked examples (ILLUSTRATIVE)
**E1 with a mismatch.** P shows IC receivable from S = 500. S shows IC payable to P = 480. Difference 20 = an invoice P issued on the last day that S has not booked. **Do not eliminate 480 and plug 20.** Resolve first: S accrues 20 (Dr expense or asset / Cr IC payable 20), then eliminate Dr IC payable 500 / Cr IC receivable 500. If policy allows a residual within tolerance, post it to a visible "IC suspense / unreconciled" account with an owner — never into equity or a P&L plug.

**E3 unrealized profit (downstream).** P sells inventory costing 100 to S for 120. At period end S still holds 30% of it. Unrealized profit = 20 × 30% = **6**.
- Dr IC revenue 120 / Cr IC COGS 120 (E2)
- Dr COGS 6 / Cr Inventory 6 (E3)
Next period, when S sells the inventory externally, the 6 reverses into consolidated profit.
**Upstream sales from a partly owned sub:** how the eliminated profit is attributed between parent and NCI is a policy/standards point — read [Deloitte — Roadmap: NCI, ch. 6](https://dart.deloitte.com/USDART/home/codification/broad-transactions/asc810-10/roadmap-noncontrolling-interests) before building the rule `[verify for the entity's policy]`.

**For project-based firms (engineering/consulting):** the "inventory" is usually **unbilled WIP / contract assets** created when one entity subcontracts labor to another at a markup. The markup sitting in the buying entity's unbilled WIP at period end is the unrealized profit to eliminate.

**E4/E5 loans.** P lends S 1,000 at 5%. Annual interest 50. Eliminate Dr IC loan payable 1,000 / Cr IC loan receivable 1,000; Dr IC interest income 50 / Cr IC interest expense 50. If the loan is in a currency different from one party's functional currency, each side revalues — the FX differences do **not** automatically cancel; route to [`finance/multi-currency-translation`] logic and the FX section below.

### 4.2 The non-negotiable checks
1. **Every elimination journal balances** (Σ Dr = Σ Cr).
2. **IC accounts net to zero after eliminations** at the group level, per counterparty pair.
3. **Eliminations are generated from rules and matched data**, not typed in — and every manual top-side has a preparer, reviewer, reason and attachment.
4. The **elimination entity** (or elimination "company") is a first-class member of the entity dimension so you can show Entity columns + Eliminations + Consolidated.

## 5. Foreign-currency translation (ASC 830 / IAS 21)

- **Functional currency first.** Determine each entity's functional currency; translation (functional → reporting) is different from remeasurement (non-functional → functional) ([PwC Viewpoint FX 1.3 — framework for ASC 830](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/foreign_currency/foreign_currency__2_US/chapter_1_framework__US/13_framework_for_the_US.html)).
- **Translation rates.** Assets and liabilities at the **closing rate**; income and expenses at transaction-date rates, with an **average rate** commonly used where it approximates them ([ICAEW — IAS 21 tracker](https://www.icaew.com/technical/corporate-reporting/ifrs/ifrs-accounting-standards-tracker/ias-21-the-effects-of-changes-in-foreign-exchange-rates); [PwC FX 5.3](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/foreign_currency/foreign_currency__2_US/chapter_5_translatin_US/53_translation_when__US.html)). Equity (share capital, pre-acquisition reserves) is carried at **historical** rates.
- **CTA.** The translation difference goes to the cumulative translation adjustment in OCI (ASC 830-30-45-12 per [PwC FX 5.6](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/foreign_currency/foreign_currency__2_US/chapter_5_translatin_US/56_cumulative_transl_US.html)).

### 5.1 Worked example — translating a EUR subsidiary (ILLUSTRATIVE)
Rates: closing 1.10 USD/EUR, average 1.08, historical rate for share capital 1.05. Opening retained earnings were translated in prior periods at 104 USD (carried forward, never re-translated).

| | EUR | Rate | USD |
|---|---:|---|---:|
| Assets | 1,100 | closing 1.10 | 1,210 |
| Liabilities | (600) | closing 1.10 | (660) |
| Share capital | (300) | historical 1.05 | (315) |
| Opening retained earnings | (100) | carried | (104) |
| Net income | (100) | average 1.08 | (108) |
| **CTA (balancing)** | — | — | **(23)** |

Check: 1,210 − 660 = 550 = 315 + 104 + 108 + 23. Build a **CTA rollforward** (opening CTA + current-period translation difference ± reclassifications = closing) and reconcile it every period; an unexplained CTA movement is usually a rate-table or mapping error.

**Mid-period acquisition + FX:** goodwill and PPA step-ups of a foreign sub are generally treated as assets of the foreign operation and translated at the closing rate `[verify for the entity's policy and framework]`.

## 6. Mid-period acquisitions and disposals
- Consolidate the acquiree's results **from the acquisition date** (control date), not from the start of the period or fiscal year ([Deloitte Roadmap: Business Combinations](https://dart.deloitte.com/USDART/home/publications/roadmap/business-combinations)). In the data model: `DimEntity.ConsolidatedFrom` / `ConsolidatedTo` dates, and every consolidation measure filters fact rows to that window.
- Pre-acquisition results of the acquiree may be needed separately for pro-forma disclosures — keep them, but in a separate scenario, never in "Actual".

## 7. Partial ownership and multi-level hierarchies
- **Direct vs effective ownership.** If P owns 80% of A and A owns 60% of B, P's **effective** interest in B is 48%, and NCI in B (from the group's view) is 52%. Compute effective ownership in the data layer by walking the ownership path (product of percentages), **effective-dated**.
- **Hierarchy shape.** Legal-entity ownership trees are ragged parent-child structures; reporting rollups (region, segment, reporting unit) are separate hierarchies. Keep them as separate dimensions or separate hierarchy tables; do not overload one parent column.
- **Changes in ownership** without loss of control are equity transactions; loss of control triggers deconsolidation with a gain/loss — see [PwC BCG 5.2](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_5_partial_ac_US/5_2-Accounting-for-changes-in-ownership-interest.html).

## 8. Goodwill impairment hooks in consolidation
Goodwill is tested by **reporting unit** (ASC 350); see [`deal-finance-and-purchase-accounting.md`](deal-finance-and-purchase-accounting.md) §2.9. Consolidation output must therefore be sliceable by reporting unit, including allocated goodwill and the reporting unit's carrying amount.

## 9. How the ERP-native consolidation tools compare (summary; detail in the ERP files)

| Tool | What it does well | Watch-outs (verified unless marked) |
|---|---|---|
| **Business Central** consolidation | Business units with different CoAs, fiscal years and currencies; percentage of balances; per-account translation method (Average, Closing, Historical, Composite, Equity); other environments ([Microsoft Learn — consolidation](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-consolidated-company-reporting); [setup](https://learn.microsoft.com/en-us/dynamics365/business-central/finance-consolidated-company-reporting-setup)) | **Eliminations are a manual process** (general journal lines + the G/L Consolidation Eliminations report) per Microsoft Learn. Percentage-of-balance is proportionate inclusion, not an NCI attribution engine — NCI and equity-method entries are top-sides `[inferred from the documented feature set]` |
| **Deltek Vantagepoint** multicompany | Consolidation groups; automatic elimination of intercompany-only accounts; extra elimination accounts; currency translation ([Deltek — Consolidated reporting](https://help.deltek.com/product/Vantagepoint/7.2/mcomp_consolidated_reporting_and_multicompany.html)) | Multicompany enablement is permanent; up to five org levels, 14-character org code ([Deltek — Multicompany setup](https://help.deltek.com/product/Vantagepoint/2025.2/mcomp_multicompany_config_overview_1.html)) |
| **Deltek Costpoint** Consolidations | Transfers summary balances to a consolidation ledger, internal or external database, ITD/YTD methods, historical/weighted-average rates for equity ([Deltek — Consolidations](https://help.deltek.com/Products/Costpoint/8.2/GA/Consolidations_Overview.html)) | Elimination entries are created after the transfer as journal entries |
| **Oracle FCCS** | Purpose-built consolidation: intercompany eliminations, ownership management, consolidation rules ([FCCS eliminations](https://docs.oracle.com/en/cloud/saas/financial-consolidation-cloud/agfcc/intercompany_eliminations.html); [advanced consolidation rules](https://docs.oracle.com/en/cloud/saas/financial-consolidation-cloud/agfcc/consolidation_rules.html)) | Separate EPM subscription and application to administer |

For a **cross-ERP** group (e.g., Deltek in one region, Oracle at group), no single ERP's native consolidation sees all the entities — that is the main argument for a consolidation layer (see [`erp-to-claude-reference-architecture.md`](erp-to-claude-reference-architecture.md)).
