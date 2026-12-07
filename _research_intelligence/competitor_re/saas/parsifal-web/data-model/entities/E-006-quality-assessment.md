# E-006 QualityAssessment
Product term: QA Score / Answer · Parent: E-003 · Status: draft

## Fields
| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | auto | PK | [doc SRC-005] |
| article_id | integer | yes | - | FK -> E-003 | [doc SRC-005] |
| question_id | integer | yes | - | FK -> E-004 | [doc SRC-005] |
| answer_weight | float | yes | 0.0 | E.g. `1.0`, `0.5`, `0.0` | [doc SRC-005] |

## Relations
| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| evaluates | E-003 | N:1 | cascade | Target article | [doc SRC-005] |

## Lifecycle
Created in Planning (`E-002`, `E-004`, `E-005`) and populated in Conducting (`E-003`, `E-006`, `E-007`) (`[doc SRC-002]`, `[doc SRC-007]`).

## Not tested
- Exact Django column types and foreign-key constraints in production Postgres/DB (`Q-002`, `Q-006`).
