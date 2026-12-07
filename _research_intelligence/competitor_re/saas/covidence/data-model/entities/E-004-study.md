# E-004 Study
Product term: Study · Parent: E-001 · Status: inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | PK (merged canonical trial) | [doc SRC-006] |
| review_id | uuid | yes | - | FK -> E-001.id | [doc SRC-006] |
| study_label | text | yes | - | e.g. AuthorLastName Year | [doc SRC-013] |
| extraction_status | enum | yes | not_started | not_started \| in_progress \| ready_for_consensus \| completed | [doc SRC-014] |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Review | N:1 | cascade | [doc SRC-006] |
| has_many | E-003 Reference | 1:N | set_null | [doc SRC-006] |
| has_many | E-007 ExtractionRecord | 1:N | cascade | [doc SRC-013] |

## Lifecycle
Created and mutated via web session workflows; trial data purged 7 days post-expiration. `[doc SRC-002]`

## Rules
- R-009, R-010, R-011

## Not tested
- Exact SQL column types and indexes on `app.covidence.org` (L4 observe-only).
