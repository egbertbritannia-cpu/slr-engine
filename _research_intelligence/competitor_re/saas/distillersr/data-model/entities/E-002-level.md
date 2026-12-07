# E-002 Level
Product term: Review Level (`LevelSettings`) · Parent: E-001 Project · Status: documented-L4

## Fields

| Field | Type | Required | Default | Constraints or enum | Source |
|---|---|---|---|---|---|
| id | integer | yes | - | PK (`levels/{levelId}`) | `[doc SRC-005]` |
| project_id | integer | yes | - | FK -> E-001.id | `[doc SRC-005]` |
| name | text | yes | - | level label | `[doc SRC-005]` |
| type | text | yes | - | screening / extraction level type | `[doc SRC-005]` |
| agreement_level | text | no | null | quorum consensus threshold | `[doc SRC-005]` |
| disagreement_result | text | no | null | conflict outcome routing | `[doc SRC-005]` |
| users_to_process | integer | yes | 1 | required reviewer count | `[doc SRC-005]` |
| enable_qc | boolean | yes | false | QC audit toggle | `[doc SRC-005]` |
| enable_continuous_qc | boolean | yes | false | continuous QC toggle | `[doc SRC-005]` |
| enable_rerank | boolean | yes | false | AI Re-Rank prioritization | `[doc SRC-005]` |
| smart_pico_highlighting | boolean | yes | false | PICO token highlight toggle | `[doc SRC-005]` |
| ai_evidence | boolean | yes | false | SEE AI evidence linking | `[doc SRC-005]` |

## Relations

| Relation | Target | Cardinality | On delete | Source |
|---|---|---|---|---|
| belongs_to | E-001 Project | N:1 | cascade | `[doc SRC-005]` |
| has_many | E-003 LevelForm | 1:N | cascade | `[doc SRC-005]` |

## Lifecycle
Retrieved via `GET /projects/{id}/levels` and `GET /levels/{levelId}` (`[doc SRC-005]`).

## Rules
- `R-003`, `R-004`, `R-008`
