# E-003 Reference
Product term: Reference · Parent: E-001 · Status: inferred-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | uuid | yes | - | PK | [inf] Q-002 |
| study_id | uuid | no | null | FK -> E-004.id (studification) | [doc SRC-006] |
| import_batch_id | uuid | yes | - | FK -> E-002.id | [doc SRC-005] |
| title | text | yes | - | bibliographic title | [doc SRC-004] |
| abstract | text | no | null | abstract text | [doc SRC-005] |
| doi | text | no | null | normalized DOI | [doc SRC-005] |
| stage | enum | yes | title_abstract | import \| ineligible_non_rct \| dup \| title_abstract \| irrelevant \| full_text \| excluded \| included | [doc SRC-003] |
| rct_tag | enum | no | null | possible_rct \| not_rct | [doc SRC-009] |
| pdf_attachment_key | text | no | null | uploaded or OA PDF path | [doc SRC-005] |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-002 ImportBatch | N:1 | cascade | [doc SRC-005] |
| belongs_to | E-004 Study | N:1 | set_null | [doc SRC-006] |
| has_many | E-005 ScreeningVote | 1:N | cascade | [doc SRC-003] |

## Lifecycle
Created and mutated via web session workflows; trial data purged 7 days post-expiration. `[doc SRC-002]`

## Rules
- R-002, R-006, R-009

## Not tested
- Exact SQL column types and indexes on `app.covidence.org` (L4 observe-only).
