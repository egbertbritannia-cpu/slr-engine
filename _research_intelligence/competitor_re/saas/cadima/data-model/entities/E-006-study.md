# E-006 Study
Product term: Study (Unit of Research) · Parent: E-004 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-006] |
| record_id | integer | yes | - | FK -> E-004 (`1:N` article-to-study) | [doc SRC-002], [doc SRC-006] |
| study_label | string | yes | - | Distinguishes multiple studies per paper [inf] Q-007 | [inf] Q-007 |
| allocation_status | enum | yes | active | Assigned for extraction/appraisal | [doc SRC-007] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| extracted_from | E-004 | N:1 | restrict | Source paper | [doc SRC-006] |
| has_data | E-007 | 1:N | cascade | Extraction & appraisal | [doc SRC-006] |

## Lifecycle
Created and transitioned sequentially along the coordinator-gated review stages (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact MySQL column types, nullable constraints, and cascade rules (`Q-002`, `Q-007`, `Q-011`).
