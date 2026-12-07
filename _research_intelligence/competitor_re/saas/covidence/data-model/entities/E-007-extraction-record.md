# E-007 ExtractionRecord
Product term: Extraction / QA record · Parent: E-004 · Status: inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | PK | [inf] Q-002 |
| study_id | uuid | yes | - | FK -> E-004.id | [doc SRC-013] |
| reviewer_id | uuid | no | null | null when role = consensus | [doc SRC-014] |
| role | enum | yes | reviewer_1 | reviewer_1 \| reviewer_2 \| consensus | [doc SRC-014] |
| form_payload_json | json | yes | {} | structured Extraction 1/2 + RoB values | [doc SRC-013] |
| ai_quotes_json | json | no | null | LLM suggested values + PDF quotes | [doc SRC-011] |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-004 Study | N:1 | cascade | [doc SRC-013] |

## Lifecycle
Created and mutated via web session workflows; trial data purged 7 days post-expiration. `[doc SRC-002]`

## Rules
- R-010, R-011, R-012

## Not tested
- Exact SQL column types and indexes on `app.covidence.org` (L4 observe-only).
