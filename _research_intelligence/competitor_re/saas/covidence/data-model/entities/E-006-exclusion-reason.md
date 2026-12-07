# E-006 ExclusionReason
Product term: Exclusion reason · Parent: E-001 · Status: inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | PK | [inf] Q-002 |
| review_id | uuid | yes | - | FK -> E-001.id | [doc SRC-003] |
| label | text | yes | - | PRISMA exclusion reason label | [doc SRC-003] |
| sort_order | integer | yes | 0 | display order | [doc SRC-003] |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | [doc SRC-003] |

## Lifecycle
Created and mutated via web session workflows; trial data purged 7 days post-expiration. `[doc SRC-002]`

## Rules
- R-008

## Not tested
- Exact SQL column types and indexes on `app.covidence.org` (L4 observe-only).
