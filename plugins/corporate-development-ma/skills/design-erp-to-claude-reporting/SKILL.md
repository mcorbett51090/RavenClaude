---
name: design-erp-to-claude-reporting
description: "Choose and design how Claude reaches ERP data for gold-standard reporting, direct read-only MCP or API on Deltek and Oracle versus a consolidated warehouse and semantic model, with security, freshness, cost and a phased plan. Reach for this before connecting any agent to an ERP."
---

# Skill: Design ERP-to-Claude reporting

Reported numbers come from a governed layer; Claude reads it. Direct ERP access is read-only drill-down (§3 #12).

## Step 1 — Inventory the estate
Each entity's ERP (Vantagepoint, Costpoint, Maconomy, Fusion, NetSuite, EBS, JDE), any CPM tool (FCCS, Tagetik), and the access each allows. See the Deltek and Oracle knowledge files.

## Step 2 — Walk the decision tree
[`../../knowledge/erp-to-claude-reference-architecture.md`](../../knowledge/erp-to-claude-reference-architecture.md) §3 — multi-ERP or NCI/equity method points to a consolidation layer.

## Step 3 — Pick extraction paths
Bulk (Costpoint Cloud ODBC, Vantagepoint replica/API, Fusion BICC, NetSuite Connect/SuiteQL) and drill-down (Dela MCP, NetSuite read-only role, curated OIC tools).

## Step 4 — Apply the security baseline
Dedicated read-only identities, no write tools, PII minimization, MCP threat mitigations, query audit, SOX boundary (§4).

## Step 5 — Plan the phases
Mapped TB → consolidate → recs → Claude on the model → harden, each with an exit test (§5).

## Step 6 — Label evidence
Mark every capability claim verified, inferred or to-verify, with the vendor link.

## Output
An estate inventory, the chosen pattern with rationale, an extraction-path table per ERP, a security checklist, and a phased plan with exit tests.

## Guardrails
- Never connect a write-capable role for reporting.
- Vendor features change quarterly — date every claim.
- Licensing and cost figures are verify-at-use.
