# E-001 Review
Product term: Review · Parent: none · Status: inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | PK | [inf] Q-002 |
| title | text | yes | - | non-empty | [doc SRC-003] |
| screeners_required | integer | yes | 2 | 1 or 2 | [doc SRC-003] |
| extraction_tool | enum | yes | extraction_2 | extraction_1 \| extraction_2 | [doc SRC-013] |
| rct_auto_exclude | boolean | yes | false | health reviews only | [doc SRC-009] |
| plan_tier | enum | yes | trial | trial \| single \| package \| institutional | [doc SRC-001] |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_many | E-002 ImportBatch | 1:N | cascade | [doc SRC-005] |
| has_many | E-004 Study | 1:N | cascade | [doc SRC-006] |

## Lifecycle
Created and mutated via web session workflows; trial data purged 7 days post-expiration. `[doc SRC-002]`

## Rules
- R-001, R-006, R-010

## Not tested
- Exact SQL column types and indexes on `app.covidence.org` (L4 observe-only).
