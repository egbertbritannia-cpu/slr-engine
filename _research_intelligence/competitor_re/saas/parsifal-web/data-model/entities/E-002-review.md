# E-002 Review
Product term: Systematic Literature Review · Parent: none · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-002] |
| owner_id | integer | yes | - | FK -> E-001 (transferable) | [doc SRC-007] |
| title | string | yes | - | Review title | [doc SRC-002] |
| objective | text | no | null | Planning objective | [doc SRC-002] |
| picoc_json | text | no | null | Population/Intervention/Comparison/Outcome/Context | [doc SRC-004] |
| search_string | text | no | null | Boolean query string | [doc SRC-008] |
| qa_cutoff_score | float | no | null | Minimum QA inclusion threshold | [doc SRC-005] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| has_sources | E-003 | 1:N | cascade | Search sources | [doc SRC-007] |
| has_qa_questions | E-004 | 1:N | cascade | QA checklist | [doc SRC-005] |
| has_extraction_fields | E-005 | 1:N | cascade | Extraction schema | [doc SRC-006] |

## Lifecycle
Created in Planning (`E-002`, `E-004`, `E-005`) and populated in Conducting (`E-003`, `E-006`, `E-007`) (`[doc SRC-002]`, `[doc SRC-007]`).

## Not tested
- Exact Django column types and foreign-key constraints in production Postgres/DB (`Q-002`, `Q-006`).
