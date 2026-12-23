# Changelog — corporate-development-ma

All notable changes to this plugin are documented here. Versioning is semver, bumped
on every user-visible change (mirrored in `.claude-plugin/plugin.json` and the
marketplace catalog entry).

## 0.1.0 — 2026-07-18

Initial release. The buy-side deal team.

- 3 agents: `corpdev-lead`, `ma-diligence-lead`, `integration-pmi-strategist`.
- 4 skills + 4 mirrored commands: `frame-a-deal-thesis`, `triangulate-a-valuation`,
  `run-a-diligence-plan`, `plan-post-merger-integration`.
- 3-file knowledge bank: M&A KPI glossary, valuation & deal economics, and a Mermaid
  decision-tree file (skill/agent router, buy-vs-build/partner, valuation-method
  weighting, go/no-go gate).
- 7 best-practice rules + a best-practices README.
- 2 templates: deal-thesis / IC memo, 100-day integration plan.
- 1 advisory `PostToolUse` hook (`CORPORATE_DEVELOPMENT_MA_STRICT=1` makes it blocking).
- 8 house opinions anchored on thesis-before-model, valuation triangulation, owner/date
  synergies, and pricing integration risk pre-signing.

## [0.1.1] — 2026-08-14

### Changed

- Dropped hand-maintained artifact-count literals from the plugin description (D1). The roster enumerates itself; Gate 206 forbids the digit.

## [0.2.0] — 2026-12-16

### Added

- **Post-close finance lane** for `integration-pmi-strategist`: booking the acquisition, CoA and entity mapping, consolidation, reconciliation programs, and ERP-to-Claude reporting architecture.
- Five skills with mirrored commands: `book-the-acquisition`, `map-a-chart-of-accounts`, `build-a-consolidation`, `run-a-reconciliation-program`, `design-erp-to-claude-reporting`.
- Knowledge files, each source-linked and retrieval-dated: deal finance and purchase accounting (QoE, NWC peg, earnouts, ASC 805 / IFRS 3, ASC 350); consolidation and eliminations (ASC 810 / IFRS 10, ASC 323, NCI, ASC 830 / IAS 21, worked examples); account reconciliation and controls; post-merger finance integration; consolidation reporting data model (star schema, DAX, RLS, KPIs, Business Central); Deltek (Vantagepoint, Costpoint, Maconomy) data and integration; Oracle (Fusion, NetSuite, EBS, JDE, SQLcl / Autonomous DB MCP, FCCS, ARCS) data and integration; ERP-to-Claude reference architecture (direct on ERP vs consolidated layer); a red-flag index.
- Templates: `templates/consolidation-templates.md`, one file holding the elimination entry library (Part A), consolidation close checklist (Part B), reconciliation workpaper (Part C) and CoA and entity mapping spec (Part D).
- House opinions §3 #9–#12 with matching best-practice rules: eliminations net to zero; reconcile before you consolidate; mappings, ownership and rates are versioned data; do the accounting in a governed layer and give Claude read-only access.
- Two `integration-pmi-strategist` scenarios and five router rows in `ma-decision-trees.md`.

### Changed

- Plugin description, keywords, README and CLAUDE.md (roster, scope, seams, knowledge, skills, templates, guardrails) cover the post-close finance lane.

### Consumer impact

- Additive only. Existing skills, commands and agent names are unchanged; `integration-pmi-strategist` now also routes consolidation, reconciliation and ERP-integration asks.
