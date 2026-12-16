# Mappings, ownership and rates are versioned, effective-dated data (§3 #11)

**Rule.** Chart-of-accounts and entity mappings, ownership percentages, consolidation methods and FX rates live in tables with `ValidFrom/ValidTo`, a version and an approver. Nothing is overwritten; a closed period re-runs to the published number.

**Why.** Acquisitions, reorganizations and policy conformity change mappings and ownership mid-year. Overwriting them silently restates history; the audit trail breaks and nobody can reproduce last quarter's pack. Measurement-period PPA adjustments have the same need for a dated log ([PwC BCG 2.9](https://viewpoint.pwc.com/dt/us/en/pwc/accounting_guides/business_combination/business_combination__28_US/chapter_2_acquisitio_US/29_measurement_perio_US.html)).

**Do**
- Use the spec in [`../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp`](../templates/consolidation-templates.md#part-d-coa--entity-mapping-specification-cross-erp); compute effective ownership from the dated ownership table.
- Record every mapping change with reason, affected periods and a restatement decision.

**Don't**
- Keep the mapping in a personal spreadsheet.
- Hard-code ownership or rates in DAX measures.
