# Do the accounting in a governed layer; Claude reads it read-only (§3 #12)

**Rule.** Mapping, translation, eliminations, NCI and reconciliation evidence are computed in a governed data layer and exposed through a semantic model. Claude answers from that model. Direct ERP connections are **read-only, least-privilege, audit-logged**, and used for drill-to-source — not for producing reported consolidated numbers. Humans certify reconciliations and approve and post journals.

**Why.** A cross-ERP consolidation recomputed in an agent's context is not reproducible or auditable. Vendors warn against direct LLM access to production data: Oracle advises minimum permissions, read-only replicas and auditing for its SQLcl MCP server ([Oracle docs](https://docs.oracle.com/en/database/oracle/sql-developer-vscode/26.3/sqdnx/using-oracle-sqlcl-mcp-server.html)); NetSuite's standard MCP tools can create and update records under the connecting role ([NetSuite docs](https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/article_143403258.html)).

**Do**
- Follow the reference architecture in [`../knowledge/erp-to-claude-reference-architecture.md`](../knowledge/erp-to-claude-reference-architecture.md).
- Give every agent connection a dedicated read-only identity; log every query.

**Don't**
- Connect a write-capable ERP role to an agent for reporting work.
- Let an agent post journals, certify reconciliations, or present an uncertified number as reported.
