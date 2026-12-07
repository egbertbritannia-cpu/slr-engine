# E-007 ExtractionAndAppraisal
Product term: Data Extraction / Appraisal · Parent: E-006 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-006] |
| study_id | integer | yes | - | FK -> E-006 | [doc SRC-006] |
| column_name | string | yes | - | Custom extraction column | [doc SRC-007] |
| extracted_value | text | no | null | Online or `.xlsx` offline upload | [doc SRC-006], [doc SRC-007] |
| informs_appraisal | boolean | yes | false | Co-displayed in `S-012` | [doc SRC-006], [doc SRC-007] |
| appraisal_judgement | enum | no | null | `low` \| `medium` \| `high` \| `unclear` | [doc SRC-006] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-006 | N:1 | cascade | Parent study | [doc SRC-006] |

## Lifecycle
Created and transitioned sequentially along the coordinator-gated review stages (`[doc SRC-006]`, `[doc SRC-007]`).

## Not tested
- Exact MySQL column types, nullable constraints, and cascade rules (`Q-002`, `Q-007`, `Q-011`).
