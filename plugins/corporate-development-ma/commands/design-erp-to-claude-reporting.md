---
description: "Choose and design how Claude reaches ERP data for gold-standard reporting, direct read-only MCP or API on Deltek and Oracle versus a consolidated warehouse and semantic model, with security, freshness, cost and a phased plan. Reach for this before connecting any agent to an ERP."
argument-hint: "[the ERPs / reporting goal in question]"
---

# Design ERP-to-Claude reporting

You are running `/corporate-development-ma:design-erp-to-claude-reporting` for `$ARGUMENTS`. Run it the way the team's specialists would — applying the house opinions in [`../CLAUDE.md`](../CLAUDE.md) §3.

## Steps (traverse top-to-bottom; do not skip)
1. Inventory the estate.
2. Walk the decision tree.
3. Pick extraction paths.
4. Apply the security baseline.
5. Plan the phases.
6. Label evidence.

## Output
An estate inventory, the chosen pattern with rationale, an extraction-path table per ERP, a security checklist, and a phased plan with exit tests. See [`../skills/design-erp-to-claude-reporting/SKILL.md`](../skills/design-erp-to-claude-reporting/SKILL.md).

## Guardrails
- Never connect a write-capable role for reporting.
- Vendor features change quarterly — date every claim.
- Licensing and cost figures are verify-at-use.
