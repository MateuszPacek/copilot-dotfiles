# <Product name>: variants

Template for `prd/PP-<product>/variants.md`, only if the product has variants (for example modes, plans or tiers) that share most behaviour. Delete these instructions.
Each variant is a combination of policies, one per axis, named by feature ID. A variant never inherits from another variant. Add AC here only when they exist because of one combination; if a variant collects many, make it a composite feature. Rules: `~/.copilot/workflows/feature-workflow.md`.

| Variant | <Axis 1> | <Axis 2> | <Axis 3> |
|---|---|---|---|
| <Variant name> | <PRD-F-NNNN> | <PRD-F-NNNN> | <PRD-F-NNNN> |

## <Variant name>
- **Combination AC:**
  - AC1: Given <combination context>, when <action>, then <observable result>
