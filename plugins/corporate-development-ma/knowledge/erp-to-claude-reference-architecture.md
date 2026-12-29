# ERP → Claude: "sit directly on the ERP" vs "consolidated layer" — decision guide and reference architecture

> **Question this answers.** For gold-standard consolidated reporting across project-based ERPs (Deltek Vantagepoint/Costpoint) and Oracle (Fusion, NetSuite, EPM), should Claude query the ERPs directly (MCP servers / read-only API connectors), or should data land in a governed consolidation layer (Fabric/OneLake, Snowflake, Databricks or a SQL warehouse + semantic model) that Claude reads through MCP?
>
> **Short answer.** Both, with different jobs. **Reported numbers come from the consolidation layer; Claude reads the semantic model.** Direct ERP access is for drill-to-source questions and operational lookups, through **read-only, least-privilege** connectors. Rationale and evidence below. Legend: **[verified]** vendor doc confirms · **[inferred]** our engineering judgment. Retrieved 2026-12-16.

---

## 1. The two patterns

### Pattern A — Claude directly on the ERP
Claude → MCP server or API connector → ERP (Vantagepoint REST / Dela MCP, NetSuite AI Connector, Fusion REST / OIC-generated MCP tools, SQLcl MCP on an EBS/JDE replica).

### Pattern B — Consolidated layer + semantic model
ERPs → scheduled extracts (Costpoint Cloud ODBC, Vantagepoint replica/API, Fusion BICC, NetSuite Connect/SuiteQL) → warehouse (bronze → silver → gold) → mapping, translation, eliminations, ownership, reconciliation facts → semantic model (Power BI/Fabric, or Snowflake/Databricks semantic layer) → Claude via MCP (Power BI/Fabric MCP, Snowflake-managed MCP, Databricks MCPs).

## 2. Comparison

| Criterion | A — Direct on ERP | B — Consolidated layer |
|---|---|---|
| **Cross-ERP consolidation** (Deltek + Oracle) | ✗ Each connector sees one ERP; Claude would have to map, translate and eliminate in-context, every time — non-reproducible **[inferred]** | ✓ Mapping, FX, eliminations, NCI computed once, versioned, testable |
| **Reproducibility / audit** | Weak — answers depend on prompt and live data at query time **[inferred]** | Strong — every number drills to `LoadId`, mapping version, rate table |
| **Freshness** | Real-time | Batch (hourly/daily; close-time on demand). Acceptable for close and management reporting **[inferred]** |
| **Security surface** | ERP credentials exposed to an agent path; NetSuite's standard MCP tools can **create/update records** if the role allows **[verified]** ([NetSuite MCP Standard Tools](https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_143403258.html)) | Agent reads a curated, read-only model; ERP credentials stay in the pipeline |
| **Load on production** | Agent queries hit the ERP; rate limits/concurrency apply (NetSuite governance — [docs](https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_1500275531.html)) | Bulk extracts on schedule; replicas where available |
| **Semantic correctness** | Agent must know each ERP's data model (WBS nodes, revenue methods, balancing segments) | Business definitions encoded once in the semantic model (measures, hierarchies) |
| **Row-level security** | ERP role security (Dela inherits Vantagepoint security **[verified]**; SuiteQL enforces role restrictions **[verified]**) | Semantic-model RLS by entity (Power BI RLS applies to Viewers only **[verified]** — [Microsoft Learn](https://learn.microsoft.com/en-us/power-bi/service-admin-rls)) |
| **Cost** | Low build cost; per-query cost and ERP licensing for API/AI features `[verify licensing]` | Warehouse + pipeline + BI capacity; more build effort; cheaper per question at scale **[inferred]** |
| **Time to first value** | Days | Weeks (phase 1 in §5 gets a mapped TB in weeks) |

**Oracle's own guidance points the same way for databases:** don't give LLMs direct production access; use a sanitized read-only replica, minimum permissions, and audit LLM activity **[verified]** ([Oracle — SQLcl MCP Server](https://docs.oracle.com/en/database/oracle/sql-developer-vscode/26.3/sqdnx/using-oracle-sqlcl-mcp-server.html)).

## 3. Decision tree

```mermaid
flowchart TD
    Q1{More than one ERP or\nNCI / equity-method entities?} -->|Yes| B[Pattern B: consolidation layer is the book of record for consolidated reporting]
    Q1 -->|No| Q2{Group CPM tool already\nconsolidates? FCCS / Tagetik}
    Q2 -->|Yes| C[Read consolidated results from the CPM tool; reconcile warehouse to it]
    Q2 -->|No| Q3{Single ERP, wholly owned,\nnative consolidation adequate?}
    Q3 -->|Yes| D[Native ERP consolidation + semantic model; Claude on the model]
    Q3 -->|No| B
    B --> E{Need drill-to-source or\noperational lookups?}
    C --> E
    D --> E
    E -->|Yes| A[Add Pattern A: read-only ERP MCP / API, least-privilege role, audit logged]
    E -->|No| F[Claude on semantic model only]
```

## 4. Security baseline (applies to both patterns)
1. **Dedicated service identities, read-only.** Vantagepoint: API authorization with Scopes honoring a read-only role **[verified controls]** ([Deltek — API Authorization form](https://help.deltek.com/product/vantagepoint/2025.2/st_util_int_and_imp_api_tab_1.html)). NetSuite: a separate role with *MCP Server Connection* and only view permissions **[verified recommendation]**. Costpoint Cloud: read-only ODBC account with IP allow-list **[verified]** ([Deltek — HDP ODBC/JDBC](https://help.deltek.com/product/costpoint/8.2/GA/CCHJSCG_Costpoint_Cloud_HDPODBC_and_JDBC_Setup_and_Configuration_Guide.html)). Warehouse: a reader role on gold/semantic objects only.
2. **No write tools in reporting contexts.** Remove or disable create/update tools; if an MCP server can't be made read-only, don't connect it to production for reporting **[inferred]**.
3. **PII minimization.** Payroll, employee rates and personal data in labor tables: exclude or aggregate before the semantic layer; apply RLS/OLS **[inferred]**. The finance plugin's secrets/PII gate applies to generated artifacts.
4. **MCP-specific threats.** The MCP spec documents confused-deputy and token-passthrough risks and requires mitigations such as per-client consent **[verified]** ([MCP security best practices](https://modelcontextprotocol.io/specification/2025-06-18/basic/security_best_practices); [OWASP MCP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html)). Claude custom connectors can reach services not verified by Anthropic — review each server before connecting **[verified]** ([Claude Help — custom connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)).
5. **Audit logs.** Log every agent query (who, tool, query text, rows returned) at the MCP server or warehouse; Autonomous AI Database's MCP server integrates with database auditing **[verified]** ([Oracle — About MCP Server](https://docs.oracle.com/en-us/iaas/autonomous-database-serverless/doc/about-mcp-server.html)).
6. **SOX boundary.** Agents may **prepare** analyses and draft reconciliations; certification, journal approval and posting stay with humans in the system of record (house opinion §3 #12). An agent-generated number in a filing needs the same evidence chain as any other.
7. **Rate limits and concurrency.** Bulk loads on a schedule; agents query the warehouse, not the ERP, for anything that scans.

## 5. Reference architecture and phases

```text
 Deltek Vantagepoint ─┐  (replica DB or Accounting Transactions API)
 Deltek Costpoint ────┤  (Cloud read-only ODBC via Hybrid Data Pipeline)
 Oracle Fusion ERP ───┼──► Landing / bronze ──► Silver (typed, deduped, control totals)
 NetSuite ────────────┤  (BICC; SuiteAnalytics Connect / SuiteQL)
 Oracle FCCS / ARCS ──┘  (EPM exports, for reconciliation to the CPM tool)
                                   │
                                   ▼
            Gold: DimEntity / DimAccount / MapAccount (versioned) / FxRate
                  FactGLBalance (+ translation, elimination, PPA, NCI rows)
                  FactRecon / FactReconItem / FactICMatch / AuditLoad
                                   │
                                   ▼
            Semantic model (Power BI / Fabric; or Snowflake / Databricks)
              measures, hierarchies, RLS by entity, certified datasets
                                   │
             ┌─────────────────────┼───────────────────────┐
             ▼                     ▼                       ▼
     Dashboards (P&L/BS/CF,   Claude via MCP over      Read-only ERP MCP for
     recs, IC, close status)  the semantic layer       drill-to-source (Dela MCP,
                                                       NetSuite read-only role,
                                                       curated OIC tools)
```

**MCP options over the layer [verified]:** Power BI Authoring MCP server (hosted preview / local GA) for building models, plus Fabric IQ MCP for questions over data ([Power BI MCP docs](https://learn.microsoft.com/en-us/power-bi/developer/mcp/); [Authoring MCP](https://learn.microsoft.com/en-us/power-bi/developer/mcp/power-bi-authoring-mcp)); OneLake MCP (hosted and local) ([Microsoft Learn — local Fabric MCP with OneLake](https://learn.microsoft.com/en-us/fabric/onelake/onelake-local-mcp)); Snowflake-managed MCP server (Cortex Analyst, Cortex Search, Cortex Agents, SQL execution) ([Snowflake docs](https://docs.snowflake.com/user-guide/snowflake-cortex/cortex-agents-mcp)); Databricks-provided MCPs governed through Unity Catalog, incl. Genie ([Databricks docs](https://docs.databricks.com/aws/en/agents/mcp/managed-mcp)).

| Phase | Weeks (indicative) | Deliverable | Exit test |
|---|---|---|---|
| **0. Discover** | 1–2 | ERP inventory per entity, consolidation scope & methods, current close calendar, access requests (read-only accounts, IP allow-lists) | Signed scope + access granted |
| **1. Mapped TB** | 2–6 | Extract GL balances from every ERP → mapped group TB by entity/period; control-total reconciliation to each ERP | Σ mapped TB = ERP TB, every entity, last 3 closes |
| **2. Consolidate** | 4–10 | FX translation + CTA, IC matching, rule-based eliminations, NCI/equity method, consolidated statements; variance to FCCS/legacy pack | Eliminations net to zero; consolidated = prior reported (or explained) |
| **3. Recs & controls** | 6–12 | FactRecon program, IC rec, aging, certification workflow, close dashboard | On-time cert %, aged items, IC mismatch live |
| **4. Claude on the model** | parallel from phase 2 | Semantic-model MCP for Q&A + narrative variance commentary; read-only ERP MCP for drill-down | Answer key: 30 benchmark questions matched to certified numbers |
| **5. Harden** | ongoing | Mapping change control, schema-drift alerts (Oracle quarterly updates), access reviews, query audit | Quarterly access review evidence |

(Week ranges are planning placeholders, not benchmarks.)

## 6. Cross-ERP entity & CoA mapping (Deltek + Oracle)
- **Entity key:** Vantagepoint company (org level 1) · Costpoint `company_id` · Fusion legal entity / ledger / primary balancing segment value · NetSuite subsidiary → one `DimEntity.EntityCode`.
- **Account key:** Deltek account number (+ org for P&L) · Fusion natural account segment · NetSuite account → `MapAccount` → group account.
- **Project key:** Vantagepoint WBS1/2/3 · Costpoint project node (revenue-formula level) · Oracle Project Financials project/task → `DimProject` with source-system prefix.
- **Counterparty key for IC:** standardize IC partner codes across ERPs on Day 1; without a shared counterparty code, cross-ERP IC matching degrades to fuzzy matching.
- **Calendars and currencies:** align fiscal periods in `DimPeriod`; one rate table for the group, sourced once.

## 7. What is verified vs inferred (summary)
- **Verified (vendor docs):** extraction mechanisms and auth models listed in the Deltek and Oracle files; NetSuite MCP endpoint and its write-capable tools; Dela-in-Vantagepoint MCP availability (product page); SQLcl MCP safety guidance; Autonomous DB MCP; Power BI/Fabric/Snowflake/Databricks MCP servers; Power BI RLS scope.
- **Inferred (judgment):** the recommendation itself (B as book of record + A for drill-down), phase durations, cost comparison, that Fusion REST is unsuitable as a bulk extractor, that third-party MCP servers need security review.
- **Not found / verify:** Dela MCP setup, licensing, tool list and read-only mode; Costpoint MCP; Vantagepoint cloud direct-DB entitlement by tier; Fusion REST throttling limits per pod; licensing costs for each AI feature.
