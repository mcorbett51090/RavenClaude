# Deal finance & purchase accounting — what finance agents need from signing to the measurement period

> **Scope.** The finance-side mechanics of an acquisition: diligence and quality of earnings (QoE), the net-working-capital (NWC) peg and closing true-up, earnouts and escrow, and the business-combination accounting (ASC 805 / IFRS 3) that lands the deal on the books. It **extends** — does not replace — the decision trees in [`../../finance/knowledge/m-and-a-purchase-accounting-asc805.md`](../../finance/knowledge/m-and-a-purchase-accounting-asc805.md) (screen test, earnout classification). Read both.
>
> **Not advice.** Decision support for a finance/reporting lead. Classification, fair-value and tax conclusions route to the technical-accounting team, valuation specialists, tax, and the auditor (CLAUDE.md §9). Every standards claim below carries a source; anything marked `[verify]` was not confirmed against a primary source at retrieval time. Retrieved 2026-12-16.

---

## 1. The deal lifecycle as it hits finance

| Phase | What finance owns | Artifacts a dashboard / agent should hold |
|---|---|---|
| **Diligence** | QoE: normalize EBITDA (one-time vs recurring), revenue quality, NWC trend, debt-like items, cut-off and rev-rec issues | QoE bridge (reported → adjusted EBITDA), monthly NWC series (TTM), debt-like item register |
| **Signing (SPA/APA)** | NWC peg definition, accounting-principles schedule, earnout definitions, escrow/holdback terms | A machine-readable "definitions sheet": which accounts are in NWC, peg value, collar, earnout metric definitions |
| **Close (Day 1)** | Estimated closing statement, funds flow, opening balance sheet | Closing-statement model; funds-flow tie-out to bank |
| **Post-close** (window set by the SPA) | Final closing statement, NWC true-up, dispute window | True-up calc vs peg with account-level drill-down |
| **Measurement period (≤ 1 year)** | Purchase price allocation (PPA) finalized; provisional amounts adjusted | PPA rollforward with dated adjustment log |
| **Earnout period** | Track earnout metric vs definition; remeasure liability-classified earnouts | Earnout metric tracker reconciled to the SPA definition, not to management reporting |

### 1.1 Quality of earnings (QoE)
A QoE report tests how much of reported earnings is recurring, cash-backed and sustainable: normalization adjustments, revenue and customer concentration, NWC analysis, and debt-like items. It is a diligence product, not an audit opinion. Practitioner overviews: [CFI — QoE report](https://corporatefinanceinstitute.com/resources/valuation/quality-of-earnings-report/), [System Six — QoE guide](https://systemsix.com/quality-of-earnings-report-guide/).

**Agent rules.** (a) Every add-back needs evidence (invoice, contract, payroll record) and a "recurring?" flag. (b) Reconcile the QoE EBITDA bridge to the target's trial balance before using it in a model. (c) Revenue recognized under a policy the buyer won't adopt is a policy-conformity item (see [`post-merger-finance-integration.md`](post-merger-finance-integration.md)).

### 1.2 Net working capital peg and the closing true-up
The peg is the "normal" level of NWC the buyer expects to receive; the closing statement compares actual closing NWC to the peg and the price moves dollar-for-dollar (often outside a collar). A common practitioner method sets the peg at the **average normalized monthly NWC over the trailing twelve months**, then adjusts for seasonality and growth ([System Six — setting a NWC peg](https://systemsix.com/how-to-set-a-net-working-capital-peg/); [Pease Bell — NWC peg](https://www.peasebell.com/insights/net-working-capital-peg-m-and-a/)). The peg mechanism is a **contract term** — the SPA definitions govern, not GAAP.

**What breaks true-ups (catch these):**
- NWC accounts defined differently in the peg calculation and the closing statement (e.g., accrued bonuses, deferred revenue, cash, income-tax items in or out).
- Closing statement prepared under a different accounting policy than the peg period (the SPA's accounting-principles schedule decides).
- Cut-off: invoices or accruals pushed across the closing date.
- Debt-like items (customer deposits, deferred revenue, unpaid capex) counted in NWC *and* in net debt.

### 1.3 Earnouts (contingent consideration) and escrow
- **Consideration vs compensation.** Payments that are, in substance, for post-combination services are **compensation expense**, not purchase consideration. Continuing employment is a persuasive indicator: a contingent payment forfeited if a seller leaves is generally compensation ([Crowe — Consideration or compensation? Applying ASC 805, Feb 2026](https://www.crowe.com/insights/take-into-account/consideration-or-compensation-applying-asc-805)).
- **Classification drives P&L volatility.** Contingent consideration is classified as a liability or equity; the classification determines whether later changes hit earnings ([Plante Moran — Contingent consideration in M&A](https://www.plantemoran.com/explore-our-thinking/insight/2024/07/contingent-consideration-in-ma)). Changes in the fair value of contingent consideration from **events after the acquisition date** (e.g., probability of hitting a target) are **not** measurement-period adjustments and go to current-period earnings ([PwC Viewpoint BCG 2.9](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_2_acquisitio_US/29_measurement_perio_US.html)).
- **Escrow / holdbacks** are contract mechanics (indemnity security, NWC true-up security). Whether an escrowed amount is consideration, contingent consideration or compensation is a facts-and-circumstances judgment — route to technical accounting `[verify per deal]`.

**Dashboard rule.** Track the earnout metric **exactly as the SPA defines it** (often an adjusted EBITDA or revenue with carve-outs) in a separate measure from management EBITDA, and show the bridge between them.

---

## 2. Business combination accounting — ASC 805 and IFRS 3

Primary guides: [Deloitte Roadmap: Business Combinations](https://dart.deloitte.com/USDART/home/publications/roadmap/business-combinations) · [PwC Business combinations and noncontrolling interests guide (PDF)](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/assets/pwcbuscombguide0626.pdf) · [KPMG Handbook: Business combinations](https://kpmg.com/us/en/frv/reference-library/2025/handbook-business-combinations.html) · [IFRS 3 illustrative examples (IFRS Foundation)](https://www.ifrs.org/content/dam/ifrs/publications/html-standards/english/2026/issued/ifrs3-ie.html) · [ICAEW IFRS 3 tracker](https://www.icaew.com/technical/corporate-reporting/ifrs/ifrs-accounting-standards-tracker/ifrs-3-business-combinations).

### 2.1 Is it a business? (business vs asset acquisition)
ASU 2017-01 added a **screen**: when substantially all of the fair value of the gross assets acquired is concentrated in a single identifiable asset or group of similar identifiable assets, the set is **not a business** ([ASU 2017-01, FASB](https://storage.fasb.org/ASU_2017-01.pdf)). Asset acquisitions follow different rules (no goodwill) — see [KPMG Handbook: Asset acquisitions (PDF)](https://kpmg.com/kpmg-us/content/dam/kpmg/frv/pdf/2025/handbook-asset-acquisitions.pdf) and the decision tree in the finance plugin's ASC 805 file.

### 2.2 The acquisition method in one picture
1. Identify the acquirer. 2. Determine the acquisition date (the date control transfers — the acquiree's results consolidate **from** this date). 3. Recognize and measure identifiable assets, liabilities and any noncontrolling interest (NCI). 4. Recognize goodwill or a bargain-purchase gain. ([Deloitte Roadmap](https://dart.deloitte.com/USDART/home/publications/roadmap/business-combinations), [PwC BCG](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/assets/pwcbuscombguide0626.pdf).)

**Goodwill** = consideration transferred + fair value of NCI + acquisition-date fair value of any previously held equity interest − net identifiable assets (ASC 805-30-30-1, quoted in [PwC BCG 5.3](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_5_partial_ac_US/5_3_accounting_for_partial_and_step_acquisitions.html)). A negative result is a **bargain purchase** — reassess identification and measurement before recognizing a gain ([Deloitte Roadmap](https://dart.deloitte.com/USDART/home/publications/roadmap/business-combinations)).

### 2.3 Intangibles that usually show up (professional services / engineering targets)
Customer relationships, contract backlog, trade names, non-competes, developed technology/software. Each needs a valuation method, a useful life and an amortization profile that the reporting model carries as its own rows (not buried in "other"). Valuation is a specialist deliverable; the agent's job is to make sure each intangible is **in the PPA, in the intangible subledger, and amortizing in the P&L**.

**Acquired revenue contracts.** Under ASU 2021-08, an acquirer recognizes and measures contract assets and contract liabilities from acquired customer contracts using **ASC 606**, rather than at fair value ([Grant Thornton — ASU 2021-08](https://www.grantthornton.com/insights/articles/audit/2021/snapshot/november/asu-provides-guidance-revenue-contract-assets-liabilities-acquired-business-combination); [PwC — US GAAP vs IFRS 13.18](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/ifrs_and_us_gaap_sim/ifrs_and_us_gaap_sim_US/chapter_13_business__US/1318_acquired_contract.html)). For project-based targets (engineering, consulting) this directly affects unbilled/deferred revenue on the opening balance sheet.

### 2.4 Measurement period
Provisional amounts are allowed while information about facts that existed at the acquisition date is obtained; **the measurement period cannot exceed one year from the acquisition date**, and adjustments are recognized in the reporting period in which they are determined (ASC 805-10-25-13/-17 per [PwC BCG 2.9](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_2_acquisitio_US/29_measurement_perio_US.html)). Events **after** the acquisition date are not measurement-period adjustments.

**Data-model consequence:** keep a `PPA_Adjustment` log (date determined, account, amount, reason, "existed at acquisition date?" flag, approver). A dashboard that changes PPA balances without that log cannot be audited.

### 2.5 Partial and step acquisitions
- In a business combination achieved in stages, the acquirer **remeasures its previously held equity interest at acquisition-date fair value and recognizes the gain or loss in earnings**; amounts previously in OCI for that interest are reclassified into the gain/loss ([PwC BCG 5.3](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_5_partial_ac_US/5_3_accounting_for_partial_and_step_acquisitions.html)).
- Changes in ownership **after** control is obtained (buying more, or selling some without losing control) are treated differently from the initial combination — see [PwC BCG 5.2](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_5_partial_ac_US/5_2-Accounting-for-changes-in-ownership-interest.html) and [Deloitte Roadmap: Noncontrolling Interests](https://dart.deloitte.com/USDART/home/codification/broad-transactions/asc810-10/roadmap-noncontrolling-interests).
- **NCI measurement differs:** US GAAP measures NCI at fair value (full goodwill); IFRS 3 lets the acquirer choose, per acquisition, fair value **or** the proportionate share of identifiable net assets (partial goodwill) ([Taxbakers — IFRS 3 NCI](https://taxbakers.com/ifrs/ifrs-3-non-controlling-interest/); [ACCA — IFRS 3](https://www.accaglobal.com/pk/en/student/exam-support-resources/dipifr-study-resources/technical-articles/ifrs3.html)).

### 2.6 Pushdown accounting
ASU 2014-17 gives an acquired entity the **option** to apply pushdown accounting in its **separate** financial statements when an acquirer obtains control ([Journal of Accountancy, Nov 2014](https://www.journalofaccountancy.com/news/2014/nov/201411388/); [Deloitte Roadmap App. A](https://dart.deloitte.com/USDART/home/codification/broad-transactions/asc805-10/roadmap-business-combinations/appendix-a-pushdown-accounting/a-1-overview-pushdown-accounting)).
**Why it matters for reporting:** if pushdown is **not** elected, the subsidiary ledger stays on historical cost and the PPA step-ups, goodwill and their amortization live **only** at consolidation (a "consolidation-adjustments" entity in the model). If it **is** elected, they live in the sub's ledger. The model must know which — otherwise amortization is double-counted or missing.

### 2.7 Asset deal vs stock deal (the reporting-relevant difference)
In a **stock** deal the target's tax basis usually carries over, so book step-ups create **deferred tax liabilities** in the PPA; in an **asset** deal (or certain tax elections) tax basis is generally stepped up, so fewer book-tax differences arise. Confirm with tax every time `[verify per deal]`. Practitioner overview: [Macabacus — asset and stock deals](https://macabacus.com/learn/accounting-types-of-acquisitions). An asset deal often also means new legal entities, new bank accounts and a new ledger from Day 1.

### 2.8 Common-control transactions
Transfers between entities under common control are **outside** the ASC 805 acquisition method; the receiving entity generally uses the transferor's **carrying amounts** (carryover basis), and they can raise pushdown questions ([Deloitte Roadmap 1.3](https://dart.deloitte.com/USDART/home/codification/broad-transactions/asc805-10/roadmap-business-combinations/chapter-1-overview-accounting-for-business/1-3-common-control-transactions); [App. B](https://dart.deloitte.com/USDART/home/codification/broad-transactions/asc805-10/roadmap-business-combinations/appendix-b-accounting-for-common-control/b-1-overview-scope); [App. A.4](https://dart.deloitte.com/USDART/home/codification/broad-transactions/asc805-10/roadmap-business-combinations/appendix-a-pushdown-accounting/a-4-common-control-transactions-may)). Internal legal-entity reorganizations after a deal are the usual trigger — flag them before anyone books a "gain".

### 2.9 Goodwill after the deal (ASC 350)
- Goodwill is assigned to **reporting units** and tested at least annually and between tests if a triggering event makes it more likely than not (> 50%) that a reporting unit's fair value is below carrying amount; if fair value exceeds carrying amount, no impairment ([PwC BCG 9.5](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_9_accounting_US/95_impairment_model_US.html); [PwC BCG 9.3 — assigning to reporting units](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_9_accounting_US/93_assigning_assets__US.html)).
- ASU 2017-04 removed "Step 2" (the hypothetical PPA) from the test ([Stout — Eliminating Step II](https://www.stout.com/en/insights/article/eliminating-step-ii-streamlining-goodwill-impairment-testing); [KPMG — ASU 2017-04 effective date](https://kpmg.com/us/en/frv/reference-library/2017/important-clarification-about-effective-date.html)).
- **Private-company alternative:** ASU 2014-02 lets a private company amortize goodwill straight-line over **ten years or less** and use a simplified impairment model ([FASB in Focus — PCC goodwill (PDF)](https://storage.fasb.org/FASB%20in%20Focus_PCC-Goodwill_Interest%20Rate%20swaps%201-14.pdf)). Whether the group elected it changes the P&L — the model must carry the policy as a parameter.

**Data-model consequence:** goodwill needs a **reporting-unit** dimension that may not equal legal entity or segment. Keep a `GoodwillByReportingUnit` table (acquisition, reporting unit, amount, impairments, currency if foreign).

---

## 3. Worked example — purchase price allocation (ILLUSTRATIVE ONLY)

> All numbers are invented to show mechanics; the 25% tax rate is a placeholder, not any jurisdiction's rate. US GAAP, 100% acquisition, $ millions.

| Line | Stock deal | Asset deal |
|---|---:|---:|
| Cash paid at close | 90.00 | 90.00 |
| Earnout — acquisition-date fair value (liability-classified) | 8.00 | 8.00 |
| **Consideration transferred** | **98.00** | **98.00** |
| Target book net assets | 40.00 | 40.00 |
| Step-up: customer relationships | 20.00 | 20.00 |
| Step-up: trade name | 6.00 | 6.00 |
| Step-up: contract backlog | 4.00 | 4.00 |
| Step-up: PP&E | 3.00 | 3.00 |
| Deferred tax liability on step-ups (33.00 × 25%, stock deal only) | (8.25) | — |
| **Fair value of identifiable net assets** | **64.75** | **73.00** |
| **Goodwill** | **33.25** | **25.00** |

**Measurement-period adjustment (month 5):** a legal claim that existed at close is measured at 2.00 → Dr Goodwill 2.00 / Cr Accrued liabilities 2.00, recognized in the period determined (tax effect ignored for simplicity).
**Earnout remeasurement (Q2):** fair value rises to 11.00 because performance after close improved → Dr Change in fair value of contingent consideration (P&L) 3.00 / Cr Earnout liability 3.00. Not a goodwill adjustment (PwC BCG 2.9).

**Tie-out checks an agent must run:** consideration in the PPA = funds flow + earnout fair value + any other consideration; goodwill in the PPA = goodwill on the consolidated balance sheet (by reporting unit); intangible amortization in the P&L = the amortization schedule.

---

## 4. Red flags for agents (deal finance)
- An earnout tracked off management EBITDA instead of the SPA definition.
- Retention-linked "earnout" booked as consideration (likely compensation — Crowe).
- Measurement-period adjustments still being booked more than a year after close.
- PPA intangibles not amortizing, or amortizing in both the sub ledger and consolidation (pushdown confusion).
- NWC true-up computed on different account definitions than the peg.
- A common-control reorganization booked at fair value with a gain.
