# Account reconciliation & close controls — framework, matching, intercompany, certification

> **Scope.** Balance-sheet reconciliation programs, transaction matching rules and tolerances, intercompany reconciliation and netting, aging of reconciling items, materiality, certification workflow and SOX-style controls — and the BlackLine / FloQast / Oracle ARCS patterns agents should mimic. The runnable GL↔subledger matcher is `finance/reconciliation-automatch`; this file is the program design around it.
>
> Items marked **practitioner convention** are common practice, not a standard — set them in a written policy. Retrieved 2026-12-16.

---

## 1. The program, not the spreadsheet

A reconciliation proves that a general-ledger balance is supported by independent evidence (bank statement, subledger, counterparty confirmation, schedule) and that every difference is explained, owned and dated. A program needs five things:

1. **Account inventory & risk rating.** Every balance-sheet account (per entity) is in scope, owned, and rated High / Medium / Low on balance size, volatility, judgment, transaction volume and history of errors. *Practitioner convention:* High = monthly with review; Medium = monthly or quarterly; Low = quarterly with an automated "no activity" check.
2. **Reconciliation type per account.** Bank/cash (statement match), subledger tie-out (AR, AP, fixed assets, project WIP), schedule/rollforward (prepaids, accruals, deferred revenue, debt), intercompany (counterparty match), and analytical (for low-risk accounts).
3. **Matching rules & tolerances.** Written per reconciliation type (§2).
4. **Workflow & certification.** Preparer → reviewer (→ approver for High risk), with segregation of duties, due dates on the close calendar, and a locked record once certified (§5).
5. **Exception management.** Every reconciling item is categorized, aged and assigned, with an expected clearing date (§4).

Vendor patterns that implement this: [BlackLine — account reconciliation](https://www.blackline.com/resources/how-to-perform-an-account-reconciliation/) · [FloQast — account reconciliations](https://www.floqast.com/close-management/products/account-reconciliations) and [close checklist](https://www.floqast.com/close-management/products/close-checklist) · [Oracle ARCS — transaction matching](https://docs.oracle.com/en/cloud/saas/account-reconcile-cloud/adarc/transaction_matching_about.html).

## 2. Transaction matching — rules and tolerances

Oracle ARCS describes the canonical setup: **match types, data sources, match rules, formats and profiles**; users then load data, run auto-match, confirm suggested matches, create manual matches and run balancing reports ([Oracle ARCS — About transaction matching](https://docs.oracle.com/en/cloud/saas/account-reconcile-cloud/adarc/transaction_matching_about.html); [match rules](https://docs.oracle.com/en/cloud/saas/account-reconcile-cloud/raarc/admin_trans_match_about_match_rules.html)).

Design rules in a cascade, strictest first:

| Tier | Rule (example) | Auto-confirm? |
|---|---|---|
| 1 | One-to-one: exact amount + exact reference (invoice/document no.) + same date | Yes |
| 2 | One-to-one: exact amount + reference, date within ± N days | Yes |
| 3 | One-to-many / many-to-one: sum of group = amount, same reference | Yes, if group size ≤ policy limit |
| 4 | Amount within tolerance (absolute **and** %) + fuzzy reference | **Suggest only** — human confirms |
| 5 | Unmatched | Exception queue |

**Tolerance policy (practitioner convention):** set both an absolute and a relative threshold (e.g., "≤ $X and ≤ Y%"), never only a percentage (tiny % of a large balance can hide material items). Tolerance differences post to a **named** account with an owner — never silently written off. Record which rule matched each pair (audit trail).

## 3. Intercompany reconciliation and netting

- Reconcile **by counterparty pair and currency**, both sides, **before** eliminations run. A one-sided IC posting is the most common consolidation error.
- **Matching keys:** IC invoice number / IC reference, counterparty entity code, transaction currency, amount in transaction currency (compare in transaction currency first — differences in functional currency are often FX, not errors).
- **Netting / settlement:** periodic netting of IC payables and receivables reduces cash movement; netting is a treasury process and needs agreed cut-off and FX rates. BlackLine's intercompany module and glossary describe the pattern ([BlackLine — Intercompany reconciliation](https://www.blackline.com/resources/glossaries/intercompany-reconciliation/); [Intercompany Balance & Resolve](https://www.blackline.com/products/intercompany/balance-and-resolve/)).
- **ERP features that help:** Business Central's intercompany feature exchanges IC documents/journals between companies with IC partners and an IC chart of accounts ([Microsoft Learn — Manage intercompany transactions](https://learn.microsoft.com/en-us/dynamics365/business-central/intercompany-manage); [setup](https://learn.microsoft.com/en-us/dynamics365/business-central/intercompany-how-setup)); Vantagepoint splits multi-company charges through an intercompany suspense account cleared by intercompany billing ([Deltek — Intercompany transactions](https://learning.deltek.com/bundle/Vantagepoint/page/mcomp_intercompany_transactions.html)).
- **IC mismatch KPI:** |Σ pair A→B − Σ pair B→A| in reporting currency, by pair, by age. Target zero before the elimination run; anything left is a documented reconciling item with an owner.

## 4. Reconciling items — categories and aging

| Category | Example | Expected action |
|---|---|---|
| Timing | Deposit in transit, IC invoice in transit | Clears next period — verify it does |
| Error | Mis-posting, wrong entity/account | Correcting journal this period |
| Unrecorded | Bank fee not booked, missing accrual | Journal this period |
| Under investigation | Unknown difference | Owner + due date; escalate if aged |

**Aging buckets:** 0–30, 31–60, 61–90, > 90 days. *Practitioner convention:* anything > 90 days needs controller sign-off and a write-off/escalation decision; a timing item that doesn't clear the next period gets re-categorized.

## 5. Certification workflow and SOX-style controls

- **Preparer / reviewer segregation** — the same person may not prepare and review the same reconciliation; enforce in the tool and test it. (Runnable pattern: `finance/close-approval-workflow` and `finance/idp-segregation`.)
- **Evidence** — attach the support; the reconciliation states the source system and the as-of timestamp of the support.
- **Lock after certification** — changes after sign-off reopen the reconciliation and are logged (who, when, what, why).
- **Materiality & review depth** — set thresholds above which a reconciling item needs reviewer comment or controller approval (policy, not a standard).
- **ICFR context.** For SEC registrants, management assesses and (for many filers) the auditor attests to internal control over financial reporting under PCAOB **AS 2201**; reconciliations are typical key controls ([PCAOB AS 2201 overview — SmartSuite](https://www.smartsuite.com/frameworks/pcaob-as-2201-audit-of-internal-control-over-financial-reporting)). Read the standard itself on pcaobus.org before quoting it `[verify — primary text not fetched]`.
- **Report on the controls, not just the balances:** a dashboard that shows "reconciled" without preparer, reviewer, timestamps and evidence links is not evidence of a control.

## 6. KPIs (definitions held constant)

| KPI | Definition | Window / baseline |
|---|---|---|
| On-time certification % | Reconciliations certified by due date ÷ reconciliations due | Per close; trend over 6 closes |
| Auto-match rate | Transactions matched by tiers 1–3 ÷ total transactions loaded | Per reconciliation type; per period |
| Unreconciled difference ($) | Σ |GL balance − supported balance| not explained by categorized items | Per account / entity; target 0 |
| Aged reconciling items | Count and $ of open items by aging bucket | > 90 days is the headline |
| IC mismatch ($) | See §3 | Per pair, before elimination run |
| Reopened after certification | Count of reconciliations changed after sign-off | Per close; should trend to 0 |
| Days to close | Business days from period end to final consolidated TB lock | Per close |
| Top-side journal count / $ | Manual consolidation-level entries | Rising trend = upstream data problem |

## 7. Red flags for agents
- Reconciliation "certified" with no attachment or with support dated after the certification.
- Same user as preparer and reviewer.
- A plug to a suspense or rounding account that grows period over period.
- Reconciling items that roll forward unchanged for three or more periods.
- IC differences explained as "FX" without a computation.
- GL balance on the reconciliation doesn't equal the trial balance for the same entity/period (stale extract).
