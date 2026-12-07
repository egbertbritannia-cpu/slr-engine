# E-002 ImportBatch
Product term: Import · Parent: E-001 · Status: inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | PK | [inf] Q-002 |
| review_id | uuid | yes | - | FK -> E-001.id | [doc SRC-005] |
| format | enum | yes | ris | ris \| csv \| pubmed_xml \| endnote_xml | [doc SRC-005] |
| is_snowballed | boolean | yes | false | PRISMA snowball tag | [doc SRC-007] |
| imported_count | integer | yes | 0 | >= 0 | [doc SRC-005] |
| duplicates_removed | integer | yes | 0 | >= 0 | [doc SRC-004] |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | [doc SRC-005] |
| has_many | E-003 Reference | 1:N | cascade | [doc SRC-005] |

## Lifecycle
Created and mutated via web session workflows; trial data purged 7 days post-expiration. `[doc SRC-002]`

## Rules
- R-002, R-003

## Not tested
- Exact SQL column types and indexes on `app.covidence.org` (L4 observe-only).
